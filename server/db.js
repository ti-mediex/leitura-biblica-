'use strict';
// Banco de dados Postgres: usuários, sessões, progresso (leituras e encontros), anotações
// e limite de tentativas.
//
// Em produção (Vercel) o app usa o Postgres do Supabase pela variável DATABASE_URL.
// Sem DATABASE_URL, usa o PGlite (Postgres embutido): em memória nos testes ou numa
// pasta do disco (DB_PATH) para rodar localmente sem instalar nada.
//
// Todas as tabelas ficam no esquema `cj`, que não é exposto pela API pública do Supabase.
const fs = require('node:fs');

const SCHEMA = 'cj';
const MIGRATION_LOCK = 4747052; // chave do pg_advisory_xact_lock: duas instâncias não migram ao mesmo tempo

// Cada item é uma migração. Mudanças novas entram no FIM do array; nunca altere uma que já existe.
const MIGRATIONS = [
  `CREATE TABLE cj.users (
     id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
     username    TEXT NOT NULL UNIQUE,
     name        TEXT NOT NULL DEFAULT '',
     pass        TEXT NOT NULL,
     role        TEXT NOT NULL DEFAULT 'casal',
     settings    TEXT NOT NULL DEFAULT '{}',
     created_at  BIGINT NOT NULL,
     updated_at  BIGINT NOT NULL
   );
   CREATE TABLE cj.sessions (
     token_hash  TEXT PRIMARY KEY,
     user_id     BIGINT NOT NULL REFERENCES cj.users(id) ON DELETE CASCADE,
     created_at  BIGINT NOT NULL,
     expires_at  BIGINT NOT NULL,
     user_agent  TEXT NOT NULL DEFAULT ''
   );
   CREATE INDEX sessions_user ON cj.sessions(user_id);
   CREATE INDEX sessions_expires ON cj.sessions(expires_at);
   CREATE TABLE cj.progress (
     user_id     BIGINT NOT NULL REFERENCES cj.users(id) ON DELETE CASCADE,
     key         TEXT NOT NULL,
     done        BOOLEAN NOT NULL,
     updated_at  BIGINT NOT NULL,
     PRIMARY KEY (user_id, key)
   );
   CREATE TABLE cj.notes (
     user_id     BIGINT NOT NULL REFERENCES cj.users(id) ON DELETE CASCADE,
     key         TEXT NOT NULL,
     body        TEXT NOT NULL,
     updated_at  BIGINT NOT NULL,
     PRIMARY KEY (user_id, key)
   );
   CREATE TABLE cj.rate_limits (
     key          TEXT PRIMARY KEY,
     window_start BIGINT NOT NULL,
     count        INTEGER NOT NULL
   );`,
];

const INT8 = 20;
const parseInt8 = (v) => (v == null ? v : Number(v));

// ---- drivers: os dois oferecem query(sql, params), exec(sql), tx(fn) e close() ----

function wrap(conn, countOf) {
  return {
    async query(sql, params = []) {
      const r = await conn.query(sql, params);
      return { rows: r.rows, count: countOf(r) };
    },
    async exec(sql) { await (conn.exec ? conn.exec(sql) : conn.query(sql)); },
  };
}

function sslFor(url) {
  const host = url.hostname;
  if (host === 'localhost' || host === '127.0.0.1' || host === '::1') return false;
  // DATABASE_CA (opcional): certificado raiz do Supabase, para verificar o servidor por completo.
  const ca = process.env.DATABASE_CA;
  return ca ? { ca, rejectUnauthorized: true } : { rejectUnauthorized: false };
}

function pgDriver(connectionString) {
  const pg = require('pg');
  const url = new URL(connectionString);
  url.searchParams.delete('sslmode'); // o SSL é configurado abaixo
  const pool = new pg.Pool({
    connectionString: url.toString(),
    ssl: sslFor(url),
    max: Number(process.env.DATABASE_POOL_MAX) || 3,
    idleTimeoutMillis: 10000,
    connectionTimeoutMillis: 10000,
    types: { getTypeParser: (oid, fmt) => (oid === INT8 ? parseInt8 : pg.types.getTypeParser(oid, fmt)) },
  });
  pool.on('error', (err) => console.error('Erro na conexão com o banco:', err.code || err.message));
  const countOf = (r) => r.rowCount ?? 0;
  const base = wrap(pool, countOf);
  return {
    kind: 'postgres',
    ...base,
    async tx(fn) {
      const client = await pool.connect();
      try {
        await client.query('BEGIN');
        const out = await fn(wrap(client, countOf));
        await client.query('COMMIT');
        return out;
      } catch (err) {
        await client.query('ROLLBACK').catch(() => {});
        throw err;
      } finally {
        client.release();
      }
    },
    close: () => pool.end(),
  };
}

async function pgliteDriver(dataDir) {
  const { PGlite } = require('@electric-sql/pglite');
  if (dataDir) fs.mkdirSync(dataDir, { recursive: true });
  const db = new PGlite(dataDir || undefined, { parsers: { [INT8]: parseInt8 } });
  await db.waitReady;
  const countOf = (r) => r.affectedRows ?? 0;
  return {
    kind: 'pglite',
    ...wrap(db, countOf),
    tx: (fn) => db.transaction((t) => fn(wrap(t, countOf))),
    close: () => db.close(),
  };
}

async function migrate(db) {
  await db.tx(async (t) => {
    await t.query('SELECT pg_advisory_xact_lock($1)', [MIGRATION_LOCK]);
    const { rows } = await t.query('SELECT 1 FROM pg_namespace WHERE nspname = $1', [SCHEMA]);
    if (!rows.length) await t.exec(`CREATE SCHEMA ${SCHEMA}`);
    await t.exec(`CREATE TABLE IF NOT EXISTS ${SCHEMA}.schema_migrations (
      version INTEGER PRIMARY KEY, applied_at BIGINT NOT NULL)`);
    const cur = (await t.query(`SELECT COALESCE(MAX(version), 0) AS v FROM ${SCHEMA}.schema_migrations`)).rows[0].v;
    for (let i = cur; i < MIGRATIONS.length; i++) {
      await t.exec(MIGRATIONS[i]);
      await t.query(`INSERT INTO ${SCHEMA}.schema_migrations (version, applied_at) VALUES ($1, $2)`, [i + 1, Date.now()]);
    }
  });
}

// Abre o banco e aplica as migrações pendentes.
// { url }: Postgres (Supabase). { dataDir }: PGlite numa pasta. Nenhum dos dois: PGlite em memória.
async function openDb({ url, dataDir } = {}) {
  const db = url ? pgDriver(url) : await pgliteDriver(dataDir);
  try {
    await migrate(db);
  } catch (err) {
    await Promise.resolve(db.close()).catch(() => {});
    throw err;
  }
  return db;
}

module.exports = { openDb, MIGRATIONS, SCHEMA };
