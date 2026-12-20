'use strict';
// Servidor do app "Conhecendo Jesus: 52 semanas": login com usuário e senha e
// salvamento das leituras, estudos, encontros, anotações e da etapa em andamento.
const path = require('node:path');
const express = require('express');
const { openDb } = require('./db');
const { RateLimiter, sweepRateLimits } = require('./ratelimit');
const { SECURITY_HEADERS, HSTS } = require('./headers');
const S = require('./security');

const COOKIE = 'cj_sess';
const SESSION_DAYS = 30;
const DAY = 86400000;
const MAINTENANCE_EVERY = 10 * 60000;

function parseCookies(header) {
  const out = {};
  for (const part of String(header || '').split(';')) {
    const i = part.indexOf('=');
    if (i > 0) {
      try { out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim()); } catch { /* cookie malformado */ }
    }
  }
  return out;
}

// SQL das operações do app. Tudo fica no esquema `cj` (veja server/db.js).
const SQL = {
  userByName: 'SELECT * FROM cj.users WHERE username = $1',
  userById: 'SELECT * FROM cj.users WHERE id = $1',
  insertUser: `INSERT INTO cj.users (username, name, pass, role, settings, created_at, updated_at)
    VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING *`,
  updateUser: 'UPDATE cj.users SET name = $1, role = $2, settings = $3, updated_at = $4 WHERE id = $5',
  updatePass: 'UPDATE cj.users SET pass = $1, updated_at = $2 WHERE id = $3',
  deleteUser: 'DELETE FROM cj.users WHERE id = $1',
  insertSession: 'INSERT INTO cj.sessions (token_hash, user_id, created_at, expires_at, user_agent) VALUES ($1, $2, $3, $4, $5)',
  session: 'SELECT * FROM cj.sessions WHERE token_hash = $1',
  touchSession: 'UPDATE cj.sessions SET expires_at = $1 WHERE token_hash = $2',
  deleteSession: 'DELETE FROM cj.sessions WHERE token_hash = $1',
  deleteOtherSessions: 'DELETE FROM cj.sessions WHERE user_id = $1 AND token_hash <> $2',
  purgeSessions: 'DELETE FROM cj.sessions WHERE expires_at < $1',
  checks: 'SELECT key, done FROM cj.progress WHERE user_id = $1',
  notes: 'SELECT key, body FROM cj.notes WHERE user_id = $1',
  note: 'SELECT body FROM cj.notes WHERE user_id = $1 AND key = $2',
  upsertCheck: `INSERT INTO cj.progress (user_id, key, done, updated_at) VALUES ($1, $2, $3, $4)
    ON CONFLICT (user_id, key) DO UPDATE SET done = excluded.done, updated_at = excluded.updated_at`,
  upsertNote: `INSERT INTO cj.notes (user_id, key, body, updated_at) VALUES ($1, $2, $3, $4)
    ON CONFLICT (user_id, key) DO UPDATE SET body = excluded.body, updated_at = excluded.updated_at`,
  deleteNote: 'DELETE FROM cj.notes WHERE user_id = $1 AND key = $2',
};

const one = async (db, sql, params) => (await db.query(sql, params)).rows[0];
// O Postgres não guarda o caractere nulo em texto; ele nunca tem significado numa anotação.
const noNul = (s) => s.replace(/\u0000/g, '');

// opts:
//   db           banco já aberto (opcional)
//   databaseUrl  Postgres (Supabase); dataDir: PGlite numa pasta; nenhum dos dois: PGlite em memória
//   requireDatabase  true: recusa abrir sem databaseUrl (evita perder dados em produção)
//   serveStatic  false quando os arquivos de web/ vêm de uma CDN (Vercel)
function createApp(opts = {}) {
  const secureCookies = opts.secureCookies ?? process.env.NODE_ENV === 'production';
  const webDir = opts.webDir || path.join(__dirname, '..', 'web');

  // O banco abre no primeiro pedido à API. Se falhar, o próximo pedido tenta de novo.
  let db = opts.db || null, opening = null, loginLimiter, registerLimiter;
  function setup(d) {
    db = d;
    loginLimiter = new RateLimiter(db, { name: 'login', max: opts.loginMax ?? 8, windowMs: 15 * 60000 });
    registerLimiter = new RateLimiter(db, { name: 'register', max: opts.registerMax ?? 20, windowMs: 60 * 60000 });
    app.locals.db = db;
    return db;
  }
  function ready() {
    if (db) return Promise.resolve(db);
    if (!opening) {
      opening = (async () => {
        if (opts.requireDatabase && !opts.databaseUrl) throw new Error('DATABASE_URL não configurada.');
        return setup(await openDb({ url: opts.databaseUrl, dataDir: opts.dataDir }));
      })().catch((err) => { opening = null; throw err; });
    }
    return opening;
  }

  // Limpeza periódica (sessões vencidas e limites antigos), feita durante um login,
  // no máximo uma vez a cada 10 minutos por instância. Sem timers: funciona em serverless.
  let lastMaintenance = 0;
  async function maintenance(now) {
    if (now - lastMaintenance < MAINTENANCE_EVERY) return;
    lastMaintenance = now;
    await db.query(SQL.purgeSessions, [now]);
    await sweepRateLimits(db, now);
  }

  const app = express();
  app.disable('x-powered-by');
  if (opts.trustProxy ?? process.env.TRUST_PROXY) app.set('trust proxy', opts.trustProxy ?? process.env.TRUST_PROXY);
  if (opts.db) setup(opts.db);

  // Cabeçalhos de segurança
  app.use((req, res, next) => {
    res.set(SECURITY_HEADERS);
    if (secureCookies) res.set('Strict-Transport-Security', HSTS);
    next();
  });

  // ---------------- API ----------------
  const api = express.Router();
  api.use(express.json({ limit: '2mb' }));
  api.use((req, res, next) => { res.set('Cache-Control', 'no-store'); next(); });

  // Proteção contra CSRF: pedidos que alteram dados precisam ser JSON e da mesma origem.
  api.use((req, res, next) => {
    if (['GET', 'HEAD', 'OPTIONS'].includes(req.method)) return next();
    if (!req.is('application/json')) return res.status(415).json({ error: 'Envie os dados em JSON.' });
    const origin = req.get('origin');
    if (origin) {
      let host;
      try { host = new URL(origin).host; } catch { host = null; }
      if (host !== req.get('host')) return res.status(403).json({ error: 'Origem não permitida.' });
    }
    next();
  });

  api.get('/health', (req, res) => res.json({ ok: true }));

  // Daqui em diante as rotas precisam do banco.
  api.use(async (req, res, next) => {
    try { await ready(); } catch (err) {
      console.error('Banco indisponível:', err.code || err.message);
      return res.status(503).json({ error: 'O servidor está sem conexão com o banco. Tente de novo em instantes.' });
    }
    next();
  });

  // Verifica também a conexão com o banco (usado depois de cada deploy).
  api.get('/health/db', async (req, res) => {
    await db.query('SELECT 1');
    res.json({ ok: true });
  });

  function setSessionCookie(res, token) {
    res.cookie(COOKIE, token, { httpOnly: true, sameSite: 'lax', secure: secureCookies, path: '/', maxAge: SESSION_DAYS * DAY });
  }
  function clearSessionCookie(res) {
    res.clearCookie(COOKIE, { httpOnly: true, sameSite: 'lax', secure: secureCookies, path: '/' });
  }
  async function startSession(req, res, userId) {
    const token = S.newToken(), now = Date.now();
    await db.query(SQL.insertSession, [S.tokenHash(token), userId, now, now + SESSION_DAYS * DAY, String(req.get('user-agent') || '').slice(0, 200)]);
    setSessionCookie(res, token);
    await maintenance(now);
    return token;
  }
  function publicUser(u) {
    let settings = {};
    try { settings = JSON.parse(u.settings); } catch { settings = {}; }
    return { username: u.username, name: u.name, role: u.role, settings };
  }

  async function requireAuth(req, res, next) {
    const token = parseCookies(req.get('cookie'))[COOKIE];
    if (!token) return res.status(401).json({ error: 'Faça login para continuar.' });
    const th = S.tokenHash(token), now = Date.now();
    const sess = await one(db, SQL.session, [th]);
    if (!sess || sess.expires_at < now) {
      if (sess) await db.query(SQL.deleteSession, [th]);
      clearSessionCookie(res);
      return res.status(401).json({ error: 'Sua sessão expirou. Entre novamente.' });
    }
    const user = await one(db, SQL.userById, [sess.user_id]);
    if (!user) return res.status(401).json({ error: 'Conta não encontrada.' });
    // Renova a sessão uma vez por dia enquanto a pessoa usa o app.
    if (sess.expires_at - now < (SESSION_DAYS - 1) * DAY) {
      await db.query(SQL.touchSession, [now + SESSION_DAYS * DAY, th]);
      setSessionCookie(res, token);
    }
    req.user = user; req.tokenHash = th;
    next();
  }

  function checkPassword(p) {
    if (typeof p !== 'string' || p.length < S.LIMITS.passwordMin) return `A senha precisa ter pelo menos ${S.LIMITS.passwordMin} caracteres.`;
    if (p.length > S.LIMITS.passwordMax) return 'Senha longa demais.';
    return null;
  }

  api.post('/auth/register', async (req, res) => {
    const ip = req.ip;
    const wait = await registerLimiter.retryAfter(ip);
    if (wait) return res.status(429).set('Retry-After', String(wait)).json({ error: 'Muitas contas criadas a partir desta rede. Tente mais tarde.' });
    const username = S.normalizeUsername(req.body?.username);
    const { password } = req.body || {};
    const name = noNul(String(req.body?.name ?? '')).trim().slice(0, S.LIMITS.nameChars);
    const role = S.ROLES.includes(req.body?.role) ? req.body.role : 'casal';
    if (!S.USERNAME_RE.test(username)) return res.status(400).json({ error: 'O usuário deve ter de 3 a 32 caracteres: letras minúsculas, números, ponto, hífen ou sublinhado, começando com letra ou número.' });
    const pErr = checkPassword(password);
    if (pErr) return res.status(400).json({ error: pErr });
    const taken = { status: 409, body: { error: 'Este usuário já existe. Escolha outro ou entre com ele.' } };
    if (await one(db, SQL.userByName, [username])) return res.status(taken.status).json(taken.body);
    await registerLimiter.hit(ip);
    const now = Date.now();
    let user;
    try {
      user = await one(db, SQL.insertUser, [username, name || username, S.hashPassword(password), role, '{}', now, now]);
    } catch (err) {
      if (err.code === '23505') return res.status(taken.status).json(taken.body); // cadastro simultâneo do mesmo usuário
      throw err;
    }
    await startSession(req, res, user.id);
    res.status(201).json({ user: publicUser(user) });
  });

  api.post('/auth/login', async (req, res) => {
    const username = S.normalizeUsername(req.body?.username);
    const password = String(req.body?.password ?? '');
    const key = `${req.ip}|${username}`;
    const wait = await loginLimiter.retryAfter(key);
    if (wait) return res.status(429).set('Retry-After', String(wait)).json({ error: 'Muitas tentativas. Espere alguns minutos e tente de novo.' });
    const user = await one(db, SQL.userByName, [username]);
    const ok = S.verifyPassword(password, user ? user.pass : S.DUMMY_HASH) && !!user;
    if (!ok) { await loginLimiter.hit(key); return res.status(401).json({ error: 'Usuário ou senha incorretos.' }); }
    await loginLimiter.reset(key);
    await startSession(req, res, user.id);
    res.json({ user: publicUser(user) });
  });

  api.post('/auth/logout', async (req, res) => {
    const token = parseCookies(req.get('cookie'))[COOKIE];
    if (token) await db.query(SQL.deleteSession, [S.tokenHash(token)]);
    clearSessionCookie(res);
    res.json({ ok: true });
  });

  api.get('/me', requireAuth, (req, res) => res.json({ user: publicUser(req.user) }));

  api.put('/auth/password', requireAuth, async (req, res) => {
    const { current, next } = req.body || {};
    if (!S.verifyPassword(String(current ?? ''), req.user.pass)) return res.status(401).json({ error: 'A senha atual não confere.' });
    const pErr = checkPassword(next);
    if (pErr) return res.status(400).json({ error: pErr });
    await db.tx(async (t) => {
      await t.query(SQL.updatePass, [S.hashPassword(next), Date.now(), req.user.id]);
      await t.query(SQL.deleteOtherSessions, [req.user.id, req.tokenHash]); // sai dos outros aparelhos
    });
    res.json({ ok: true });
  });

  api.delete('/account', requireAuth, async (req, res) => {
    if (!S.verifyPassword(String(req.body?.password ?? ''), req.user.pass)) return res.status(401).json({ error: 'Senha incorreta.' });
    await db.query(SQL.deleteUser, [req.user.id]); // apaga sessões, progresso e anotações em cascata
    clearSessionCookie(res);
    res.json({ ok: true });
  });

  async function readState(userId) {
    const checks = {}, notes = {};
    for (const r of (await db.query(SQL.checks, [userId])).rows) if (r.done) checks[r.key] = true;
    for (const r of (await db.query(SQL.notes, [userId])).rows) notes[r.key] = r.body;
    const u = publicUser(await one(db, SQL.userById, [userId]));
    return { checks, notes, profile: { name: u.name, role: u.role }, settings: u.settings };
  }

  // Valida um pedido de alteração; devolve { error } ou o pedido limpo.
  function validatePatch(body) {
    const out = { checks: [], notes: [], profile: null, settings: null };
    const checks = body?.checks ?? {}, notes = body?.notes ?? {};
    if (typeof checks !== 'object' || Array.isArray(checks) || typeof notes !== 'object' || Array.isArray(notes)) return { error: 'Formato inválido.' };
    if (Object.keys(checks).length + Object.keys(notes).length > S.LIMITS.keysPerRequest) return { error: 'Alterações demais de uma vez.' };
    for (const [k, v] of Object.entries(checks)) {
      if (!S.validCheckKey(k) || typeof v !== 'boolean') return { error: `Marcação inválida: ${k}` };
      out.checks.push([k, v]);
    }
    for (const [k, v] of Object.entries(notes)) {
      if (!S.NOTE_KEY_RE.test(k) || typeof v !== 'string') return { error: `Anotação inválida: ${k}` };
      if (v.length > S.LIMITS.noteChars) return { error: `Anotação longa demais (máximo ${S.LIMITS.noteChars} caracteres).`, status: 413 };
      out.notes.push([k, noNul(v)]);
    }
    if (body?.profile != null) {
      const p = body.profile;
      if (typeof p !== 'object') return { error: 'Perfil inválido.' };
      if (p.role != null && !S.ROLES.includes(p.role)) return { error: 'Papel inválido.' };
      if (p.name != null && typeof p.name !== 'string') return { error: 'Nome inválido.' };
      out.profile = { name: p.name == null ? null : noNul(p.name).trim().slice(0, S.LIMITS.nameChars), role: p.role ?? null };
    }
    if (body?.settings != null) {
      const s = body.settings, clean = {};
      if (typeof s !== 'object') return { error: 'Ajustes inválidos.' };
      if (s.fs != null) { if (!S.FONT_SCALES.includes(s.fs)) return { error: 'Tamanho de letra inválido.' }; clean.fs = s.fs; }
      if (s.lastRoute != null) { if (!S.ROUTE_RE.test(s.lastRoute)) return { error: 'Etapa inválida.' }; clean.lastRoute = s.lastRoute; }
      if (s.lastAt != null) { if (!Number.isFinite(s.lastAt)) return { error: 'Data inválida.' }; clean.lastAt = Math.trunc(s.lastAt); }
      out.settings = clean;
    }
    return out;
  }

  async function applyPatch(t, user, p, now) {
    for (const [k, v] of p.checks) await t.query(SQL.upsertCheck, [user.id, k, v, now]);
    for (const [k, v] of p.notes) {
      if (v === '') await t.query(SQL.deleteNote, [user.id, k]);
      else await t.query(SQL.upsertNote, [user.id, k, v, now]);
    }
    if (p.profile || p.settings) {
      const cur = await one(t, SQL.userById, [user.id]);
      let settings = {};
      try { settings = JSON.parse(cur.settings); } catch { settings = {}; }
      Object.assign(settings, p.settings || {});
      const name = p.profile?.name || cur.name;
      const role = p.profile?.role || cur.role;
      await t.query(SQL.updateUser, [name, role, JSON.stringify(settings), now, user.id]);
    }
  }

  api.get('/state', requireAuth, async (req, res) => res.json(await readState(req.user.id)));

  api.patch('/state', requireAuth, async (req, res) => {
    const p = validatePatch(req.body);
    if (p.error) return res.status(p.status || 400).json({ error: p.error });
    const now = Date.now();
    await db.tx((t) => applyPatch(t, req.user, p, now));
    res.json({ ok: true, savedAt: now });
  });

  // Importa dados guardados no aparelho (versão sem conta) sem apagar o que já está na conta.
  api.post('/state/import', requireAuth, async (req, res) => {
    const body = req.body?.data || req.body;
    const p = validatePatch({ checks: body?.checks, notes: body?.notes });
    if (p.error) return res.status(p.status || 400).json({ error: p.error });
    const now = Date.now();
    const imported = await db.tx(async (t) => {
      let n = 0;
      for (const [k, v] of p.checks) if (v) { await t.query(SQL.upsertCheck, [req.user.id, k, true, now]); n++; }
      for (const [k, v] of p.notes) {
        if (!v.trim()) continue;
        const cur = (await one(t, SQL.note, [req.user.id, k]))?.body || '';
        if (cur === v || cur.includes(v)) continue;
        const merged = cur ? `${cur}\n\n— importado deste aparelho —\n${v}` : v;
        await t.query(SQL.upsertNote, [req.user.id, k, merged.slice(0, S.LIMITS.noteChars), now]);
        n++;
      }
      return n;
    });
    res.json({ ok: true, imported, state: await readState(req.user.id) });
  });

  api.use((req, res) => res.status(404).json({ error: 'Não encontrado.' }));
  // eslint-disable-next-line no-unused-vars
  api.use((err, req, res, next) => {
    if (err.type === 'entity.too.large') return res.status(413).json({ error: 'Dados grandes demais.' });
    if (err.type === 'entity.parse.failed') return res.status(400).json({ error: 'JSON inválido.' });
    // Só o código e a mensagem: nunca o pedido, que pode conter anotações (privadas).
    console.error('Erro na API:', req.method, req.path, err.code || '', err.message);
    res.status(500).json({ error: 'Erro no servidor.' });
  });

  app.use('/api', api);

  // ---------------- arquivos do app ----------------
  if (opts.serveStatic !== false) {
    app.use(express.static(webDir, {
      index: 'index.html',
      setHeaders(res, file) {
        if (/[\\/](data|img)[\\/]/.test(file)) res.set('Cache-Control', 'public, max-age=86400');
        else res.set('Cache-Control', 'no-cache');
      },
    }));
  }

  app.locals.db = db;
  app.locals.ready = ready;
  app.locals.close = async () => { if (db) await db.close(); };
  return app;
}

module.exports = { createApp, COOKIE };
