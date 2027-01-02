'use strict';
// Banco de dados Postgres (Supabase), no esquema `cj`: usuários, sessões, progresso
// (leituras e encontros) e anotações.
// - Com DATABASE_URL: conecta ao Postgres (produção).
// - Sem DATABASE_URL: usa o PGlite, um Postgres embutido, para desenvolvimento e testes.
const fs = require('node:fs');

// Mudanças no banco entram como um novo item no fim da lista. Nunca altere um item existente.
const MIGRATIONS = [
  // O usuário é um e-mail (minúsculo) ou um telefone no formato internacional (+5511987654321).
  `CREATE TABLE cj.users (
     id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
     username    text NOT NULL UNIQUE,
     name        text NOT NULL DEFAULT '',
     pass        text NOT NULL,
     role        text NOT NULL DEFAULT 'casal' CHECK (role IN ('casal', 'discipulador', 'discipulo', 'sozinho')),
     settings    jsonb NOT NULL DEFAULT '{}',
     created_at  timestamptz NOT NULL DEFAULT now(),
     updated_at  timestamptz NOT NULL DEFAULT now(),
     CONSTRAINT users_username_email_ou_telefone
       CHECK (username ~ '^[^[:space:]@]+@[^[:space:]@]+[.][^[:space:]@]+$' OR username ~ '^[+][1-9][0-9]{7,14}$')
   );
   CREATE TABLE cj.sessions (
     token_hash  text PRIMARY KEY,
     user_id     integer NOT NULL REFERENCES cj.users(id) ON DELETE CASCADE,
     created_at  timestamptz NOT NULL DEFAULT now(),
     expires_at  timestamptz NOT NULL,
     user_agent  text NOT NULL DEFAULT ''
   );
   CREATE INDEX sessions_user ON cj.sessions(user_id);
   CREATE INDEX sessions_expires ON cj.sessions(expires_at);
   CREATE TABLE cj.progress (
     user_id     integer NOT NULL REFERENCES cj.users(id) ON DELETE CASCADE,
     key         text NOT NULL,
     done        boolean NOT NULL,
     updated_at  timestamptz NOT NULL DEFAULT now(),
     PRIMARY KEY (user_id, key)
   );
   CREATE TABLE cj.notes (
     user_id     integer NOT NULL REFERENCES cj.users(id) ON DELETE CASCADE,
     key         text NOT NULL,
     body        text NOT NULL,
     updated_at  timestamptz NOT NULL DEFAULT now(),
     PRIMARY KEY (user_id, key)
   );
   -- Ninguém além do dono das tabelas (o app) lê estas linhas, mesmo que receba acesso por engano.
   ALTER TABLE cj.users ENABLE ROW LEVEL SECURITY;
   ALTER TABLE cj.sessions ENABLE ROW LEVEL SECURITY;
   ALTER TABLE cj.progress ENABLE ROW LEVEL SECURITY;
   ALTER TABLE cj.notes ENABLE ROW LEVEL SECURITY;`,
  // Recuperação de senha: quem administra gera uma senha temporária, de uso único.
  `ALTER TABLE cj.users
     ADD COLUMN is_admin boolean NOT NULL DEFAULT false,
     ADD COLUMN must_change_password boolean NOT NULL DEFAULT false,
     ADD COLUMN temp_password_expires_at timestamptz;`,
  // Limite de tentativas de entrada e de cadastro, igual para todas as cópias do servidor.
  `CREATE TABLE cj.rate_limits (
     key         text PRIMARY KEY,
     count       integer NOT NULL,
     expires_at  timestamptz NOT NULL
   );
   CREATE INDEX rate_limits_expires ON cj.rate_limits(expires_at);
   ALTER TABLE cj.rate_limits ENABLE ROW LEVEL SECURITY;`,
];

async function migrate(db) {
  await db.tx(async (t) => {
    // Evita que duas cópias do servidor migrem ao mesmo tempo.
    await t.query("SELECT pg_advisory_xact_lock(hashtext('cj.migrate'))");
    await t.exec(`CREATE TABLE IF NOT EXISTS cj.schema_version (version integer PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now());
      ALTER TABLE cj.schema_version ENABLE ROW LEVEL SECURITY;`);
    const { rows } = await t.query('SELECT coalesce(max(version), 0) AS v FROM cj.schema_version');
    for (let i = Number(rows[0].v); i < MIGRATIONS.length; i++) {
      await t.exec(MIGRATIONS[i]);
      await t.query('INSERT INTO cj.schema_version (version) VALUES ($1)', [i + 1]);
    }
  });
}

// TLS com verificação do servidor. O Supabase usa uma autoridade certificadora própria:
// passe o certificado (conteúdo PEM ou caminho do arquivo) em DATABASE_CA_CERT.
function pgConfig(url, caCert) {
  const u = new URL(url);
  // Estes parâmetros da URL substituiriam a configuração de TLS abaixo.
  for (const p of ['sslmode', 'sslrootcert', 'uselibpqcompat']) u.searchParams.delete(p);
  const local = ['localhost', '127.0.0.1', '[::1]'].includes(u.hostname);
  let ssl = !local;
  if (!local && caCert) ssl = { ca: caCert.includes('-----BEGIN') ? caCert.replace(/\\n/g, '\n') : fs.readFileSync(caCert, 'utf8') };
  return { connectionString: u.toString(), ssl, max: 10, connectionTimeoutMillis: 10000, idleTimeoutMillis: 30000 };
}

function openPostgres(url, caCert) {
  const { Pool } = require('pg');
  const pool = new Pool(pgConfig(url, caCert));
  // Uma conexão ociosa que cai não pode derrubar o servidor.
  pool.on('error', (err) => console.error('Conexão com o banco perdida:', err.code || err.name));
  return {
    query: (sql, params) => pool.query(sql, params),
    async tx(fn) {
      const c = await pool.connect();
      let broken = false;
      try {
        await c.query('BEGIN');
        const out = await fn({ query: (sql, params) => c.query(sql, params), exec: (sql) => c.query(sql) });
        await c.query('COMMIT');
        return out;
      } catch (e) {
        await c.query('ROLLBACK').catch(() => { broken = true; });
        throw e;
      } finally {
        c.release(broken);
      }
    },
    close: () => pool.end(),
  };
}

// Postgres embutido, preparado como no Supabase: papel `cj_app`, que só usa o esquema `cj`.
async function openEmbedded(dataDir) {
  const { PGlite } = require('@electric-sql/pglite');
  if (dataDir) fs.mkdirSync(dataDir, { recursive: true });
  const pg = await PGlite.create(dataDir || undefined);
  await pg.exec(`CREATE SCHEMA IF NOT EXISTS cj;
    DO $$ BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'cj_app') THEN CREATE ROLE cj_app NOSUPERUSER NOBYPASSRLS; END IF;
    END $$;
    GRANT USAGE, CREATE ON SCHEMA cj TO cj_app;
    SET ROLE cj_app;`);
  return {
    query: (sql, params) => pg.query(sql, params),
    tx: (fn) => pg.transaction((t) => fn({ query: (sql, params) => t.query(sql, params), exec: (sql) => t.exec(sql) })),
    close: () => pg.close(),
  };
}

async function openDb({ url, caCert, dataDir } = {}) {
  const db = url ? openPostgres(url, caCert) : await openEmbedded(dataDir);
  try {
    await migrate(db);
  } catch (e) {
    await db.close().catch(() => {});
    throw e;
  }
  return db;
}

module.exports = { openDb, pgConfig, MIGRATIONS };
