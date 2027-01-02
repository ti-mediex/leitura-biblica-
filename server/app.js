'use strict';
// Servidor do app "Conhecendo Jesus: 52 semanas": login com e-mail ou telefone e senha e
// salvamento das leituras, estudos, encontros, anotações e da etapa em andamento.
const path = require('node:path');
const express = require('express');
const { openDb } = require('./db');
const S = require('./security');
const { resetPassword } = require('./accounts');
const { RateLimiter } = require('./ratelimit');

const COOKIE = 'cj_sess';
const SESSION_DAYS = 30;
const DAY = 86400000;
// O que uma sessão aberta com senha temporária pode fazer antes de criar a senha nova.
const FIRST_ACCESS = new Set(['GET /me', 'PUT /auth/password']);

function parseCookies(header) {
  const out = {};
  for (const part of String(header || '').split(';')) {
    const i = part.indexOf('=');
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  }
  return out;
}

// TRUST_PROXY=1 quer dizer "há um proxy na frente". Passado como texto, o Express leria "1" como
// um endereço, e todos os visitantes pareceriam vir do mesmo lugar.
const proxySetting = (v) => (/^\d+$/.test(String(v)) ? Number(v) : v);

async function createApp(opts = {}) {
  const db = opts.db || await openDb({ url: opts.databaseUrl, caCert: opts.databaseCaCert, dataDir: opts.dataDir });
  const secureCookies = opts.secureCookies ?? process.env.NODE_ENV === 'production';
  const webDir = opts.webDir || path.join(__dirname, '..', 'web');
  const loginLimiter = new RateLimiter(db, 'login', { max: opts.loginMax ?? 8, windowMs: 15 * 60000 });
  const registerLimiter = new RateLimiter(db, 'register', { max: opts.registerMax ?? 20, windowMs: 60 * 60000 });
  const purgeSessions = () => db.query('DELETE FROM cj.sessions WHERE expires_at < now()')
    .catch((err) => console.error('Não foi possível limpar sessões antigas:', err.code || err.name));
  const purgeLimits = () => db.query('DELETE FROM cj.rate_limits WHERE expires_at < now()')
    .catch((err) => console.error('Não foi possível limpar contagens antigas:', err.code || err.name));
  const sweeper = setInterval(() => { purgeLimits(); purgeSessions(); }, 10 * 60000);
  sweeper.unref();

  const one = async (sql, params) => (await db.query(sql, params)).rows[0];
  const userByName = (username) => one('SELECT * FROM cj.users WHERE username = $1', [username]);
  const deleteSession = (tokenHash) => db.query('DELETE FROM cj.sessions WHERE token_hash = $1', [tokenHash]);

  const app = express();
  app.disable('x-powered-by');
  const trustProxy = opts.trustProxy ?? process.env.TRUST_PROXY;
  if (trustProxy) app.set('trust proxy', proxySetting(trustProxy));

  // Cabeçalhos de segurança
  app.use((req, res, next) => {
    res.set({
      'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'no-referrer',
      'X-Frame-Options': 'DENY',
      'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
    });
    if (secureCookies) res.set('Strict-Transport-Security', 'max-age=31536000');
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

  function setSessionCookie(res, token) {
    res.cookie(COOKIE, token, { httpOnly: true, sameSite: 'lax', secure: secureCookies, path: '/', maxAge: SESSION_DAYS * DAY });
  }
  function clearSessionCookie(res) {
    res.clearCookie(COOKIE, { httpOnly: true, sameSite: 'lax', secure: secureCookies, path: '/' });
  }
  async function startSession(req, res, userId) {
    const token = S.newToken();
    await db.query('INSERT INTO cj.sessions (token_hash, user_id, expires_at, user_agent) VALUES ($1, $2, $3, $4)',
      [S.tokenHash(token), userId, new Date(Date.now() + SESSION_DAYS * DAY), String(req.get('user-agent') || '').slice(0, 200)]);
    setSessionCookie(res, token);
    return token;
  }
  function publicUser(u) {
    return { username: u.username, name: u.name, role: u.role, settings: u.settings || {},
      isAdmin: !!u.is_admin, mustChangePassword: !!u.must_change_password };
  }

  async function requireAuth(req, res, next) {
    const token = parseCookies(req.get('cookie'))[COOKIE];
    if (!token) return res.status(401).json({ error: 'Faça login para continuar.' });
    const th = S.tokenHash(token), now = Date.now();
    const user = await one('SELECT u.*, s.expires_at FROM cj.sessions s JOIN cj.users u ON u.id = s.user_id WHERE s.token_hash = $1', [th]);
    const expires = user ? user.expires_at.getTime() : 0;
    if (expires < now) {
      if (user) await deleteSession(th);
      clearSessionCookie(res);
      return res.status(401).json({ error: 'Sua sessão expirou. Entre novamente.' });
    }
    // Renova a sessão uma vez por dia enquanto a pessoa usa o app.
    if (expires - now < (SESSION_DAYS - 1) * DAY) {
      await db.query('UPDATE cj.sessions SET expires_at = $1 WHERE token_hash = $2', [new Date(now + SESSION_DAYS * DAY), th]);
      setSessionCookie(res, token);
    }
    req.user = user; req.tokenHash = th;
    if (user.must_change_password && !FIRST_ACCESS.has(`${req.method} ${req.path}`)) {
      return res.status(403).json({ error: 'Crie sua senha nova para continuar.', mustChangePassword: true });
    }
    next();
  }
  function requireAdmin(req, res, next) {
    if (!req.user.is_admin) return res.status(403).json({ error: 'Só quem administra o app pode fazer isso.' });
    next();
  }

  function checkPassword(p) {
    if (typeof p !== 'string' || p.length < S.LIMITS.passwordMin) return `A senha precisa ter pelo menos ${S.LIMITS.passwordMin} caracteres.`;
    if (p.length > S.LIMITS.passwordMax) return 'Senha longa demais.';
    return null;
  }

  api.get('/health', async (req, res) => { await db.query('SELECT 1'); res.json({ ok: true }); });

  api.post('/auth/register', async (req, res) => {
    const username = S.normalizeLogin(req.body?.username);
    const { password } = req.body || {};
    const name = S.cleanText(String(req.body?.name ?? '')).trim().slice(0, S.LIMITS.nameChars);
    const role = S.ROLES.includes(req.body?.role) ? req.body.role : 'casal';
    if (!username) return res.status(400).json({ error: 'Informe um e-mail válido ou um telefone com DDD, como (11) 98765-4321.' });
    const pErr = checkPassword(password);
    if (pErr) return res.status(400).json({ error: pErr });
    // Conta também as tentativas com e-mail ou telefone já cadastrado, para ninguém
    // usar o cadastro para descobrir em série quem tem conta.
    const attempt = await registerLimiter.hit(req.ip);
    if (attempt.blocked) return res.status(429).set('Retry-After', String(attempt.retryAfter)).json({ error: 'Muitas tentativas de cadastro a partir desta rede. Tente mais tarde.' });
    const user = await one(`INSERT INTO cj.users (username, name, pass, role) VALUES ($1, $2, $3, $4)
      ON CONFLICT (username) DO NOTHING RETURNING *`, [username, name, S.hashPassword(password), role]);
    if (!user) return res.status(409).json({ error: 'Já existe uma conta com este e-mail ou telefone. Entre com ela.' });
    await startSession(req, res, user.id);
    res.status(201).json({ user: publicUser(user) });
  });

  api.post('/auth/login', async (req, res) => {
    const username = S.normalizeLogin(req.body?.username);
    const password = String(req.body?.password ?? '');
    const key = `${req.ip}|${username}`;
    const attempt = await loginLimiter.hit(key); // contado antes da consulta da senha
    if (attempt.blocked) return res.status(429).set('Retry-After', String(attempt.retryAfter)).json({ error: 'Muitas tentativas. Espere alguns minutos e tente de novo.' });
    const user = username ? await userByName(username) : undefined;
    const ok = S.verifyPassword(password, user ? user.pass : S.DUMMY_HASH) && !!user;
    if (!ok) return res.status(401).json({ error: 'E-mail, telefone ou senha incorretos.' });
    if (user.must_change_password) {
      // A senha temporária abre uma única sessão, e só antes de vencer.
      const first = await one(`UPDATE cj.users SET temp_password_expires_at = NULL
        WHERE id = $1 AND pass = $2 AND temp_password_expires_at > now() RETURNING id`, [user.id, user.pass]);
      if (!first) return res.status(401).json({ error: 'Essa senha temporária já foi usada ou venceu. Peça outra a quem administra o app.' });
    }
    await loginLimiter.reset(key);
    await purgeLimits(); // em servidores que dormem entre os pedidos, o temporizador quase não roda
    await startSession(req, res, user.id);
    res.json({ user: publicUser(user) });
  });

  api.post('/auth/logout', async (req, res) => {
    const token = parseCookies(req.get('cookie'))[COOKIE];
    if (token) await deleteSession(S.tokenHash(token));
    clearSessionCookie(res);
    res.json({ ok: true });
  });

  api.get('/me', requireAuth, (req, res) => res.json({ user: publicUser(req.user) }));

  api.put('/auth/password', requireAuth, async (req, res) => {
    const { current, next } = req.body || {};
    // Quem entrou com a senha temporária já provou que a tem: não precisa digitá-la de novo.
    const first = req.user.must_change_password;
    if (!first && !S.verifyPassword(String(current ?? ''), req.user.pass)) return res.status(401).json({ error: 'A senha atual não confere.' });
    const pErr = checkPassword(next);
    if (pErr) return res.status(400).json({ error: pErr });
    if (first && S.verifyPassword(next, req.user.pass)) return res.status(400).json({ error: 'Escolha uma senha diferente da temporária.' });
    await db.tx(async (t) => {
      await t.query('UPDATE cj.users SET pass = $1, must_change_password = false, temp_password_expires_at = NULL, updated_at = now() WHERE id = $2', [S.hashPassword(next), req.user.id]);
      await t.query('DELETE FROM cj.sessions WHERE user_id = $1 AND token_hash <> $2', [req.user.id, req.tokenHash]); // sai dos outros aparelhos
    });
    res.json({ ok: true });
  });

  api.delete('/account', requireAuth, async (req, res) => {
    if (!S.verifyPassword(String(req.body?.password ?? ''), req.user.pass)) return res.status(401).json({ error: 'Senha incorreta.' });
    await db.query('DELETE FROM cj.users WHERE id = $1', [req.user.id]); // apaga sessões, progresso e anotações em cascata
    clearSessionCookie(res);
    res.json({ ok: true });
  });

  // ---- administração: redefinir a senha de quem esqueceu ----
  // O e-mail ou telefone vai no corpo do pedido, para não ficar em endereços e registros.
  api.post('/admin/find-user', requireAuth, requireAdmin, async (req, res) => {
    const username = S.normalizeLogin(req.body?.username);
    if (!username) return res.status(400).json({ error: 'Informe o e-mail ou o telefone com DDD.' });
    const user = await userByName(username);
    if (!user) return res.status(404).json({ error: 'Não há conta com este e-mail ou telefone.' });
    res.json({ username: user.username, name: user.name });
  });

  api.post('/admin/reset-password', requireAuth, requireAdmin, async (req, res) => {
    const username = S.normalizeLogin(req.body?.username);
    if (!username) return res.status(400).json({ error: 'Informe o e-mail ou o telefone com DDD.' });
    if (username === req.user.username) return res.status(400).json({ error: 'Para a sua própria conta, use “Trocar senha” em Minha conta.' });
    const out = await resetPassword(db, username);
    if (!out) return res.status(404).json({ error: 'Não há conta com este e-mail ou telefone.' });
    res.json(out);
  });

  async function readState(userId) {
    const [u, progress, saved] = await Promise.all([
      one('SELECT * FROM cj.users WHERE id = $1', [userId]),
      db.query('SELECT key FROM cj.progress WHERE user_id = $1 AND done', [userId]),
      db.query('SELECT key, body FROM cj.notes WHERE user_id = $1', [userId]),
    ]);
    const checks = {}, notes = {};
    for (const r of progress.rows) checks[r.key] = true;
    for (const r of saved.rows) notes[r.key] = r.body;
    const { name, role, settings } = publicUser(u);
    return { checks, notes, profile: { name, role }, settings };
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
      out.notes.push([k, S.cleanText(v)]);
    }
    if (body?.profile != null) {
      const p = body.profile;
      if (typeof p !== 'object') return { error: 'Perfil inválido.' };
      if (p.role != null && !S.ROLES.includes(p.role)) return { error: 'Papel inválido.' };
      if (p.name != null && typeof p.name !== 'string') return { error: 'Nome inválido.' };
      out.profile = { name: p.name == null ? null : S.cleanText(p.name).trim().slice(0, S.LIMITS.nameChars), role: p.role ?? null };
    }
    if (body?.settings != null) {
      const s = body.settings, clean = {};
      if (typeof s !== 'object') return { error: 'Ajustes inválidos.' };
      if (s.fs != null) { if (!S.FONT_SCALES.includes(s.fs)) return { error: 'Tamanho de letra inválido.' }; clean.fs = s.fs; }
      if (s.lastRoute != null) { if (!S.ROUTE_RE.test(s.lastRoute)) return { error: 'Etapa inválida.' }; clean.lastRoute = s.lastRoute; }
      if (s.lastAt != null) { if (!Number.isFinite(s.lastAt)) return { error: 'Data inválida.' }; clean.lastAt = Math.trunc(s.lastAt); }
      if (s.start != null) { if (!S.validDay(s.start)) return { error: 'Data de início inválida.' }; clean.start = s.start; }
      if (s.reading != null) { if (!S.READING_MODES.includes(s.reading)) return { error: 'Modo de leitura inválido.' }; clean.reading = s.reading; }
      out.settings = clean;
    }
    return out;
  }

  // Gravam várias chaves num só comando, para não fazer uma ida ao banco por chave.
  const saveChecks = (t, userId, entries) => entries.length && t.query(`INSERT INTO cj.progress (user_id, key, done)
    SELECT $1::integer, k, d FROM unnest($2::text[], $3::boolean[]) AS x(k, d)
    ON CONFLICT (user_id, key) DO UPDATE SET done = excluded.done, updated_at = now()`,
    [userId, entries.map((e) => e[0]), entries.map((e) => e[1])]);
  const saveNotes = (t, userId, entries) => entries.length && t.query(`INSERT INTO cj.notes (user_id, key, body)
    SELECT $1::integer, k, b FROM unnest($2::text[], $3::text[]) AS x(k, b)
    ON CONFLICT (user_id, key) DO UPDATE SET body = excluded.body, updated_at = now()`,
    [userId, entries.map((e) => e[0]), entries.map((e) => e[1])]);

  async function applyPatch(t, userId, p) {
    await saveChecks(t, userId, p.checks);
    await saveNotes(t, userId, p.notes.filter(([, v]) => v !== ''));
    const emptied = p.notes.filter(([, v]) => v === '').map(([k]) => k);
    if (emptied.length) await t.query('DELETE FROM cj.notes WHERE user_id = $1 AND key = ANY($2::text[])', [userId, emptied]);
    if (p.profile || p.settings) {
      await t.query(`UPDATE cj.users SET name = coalesce($2, name), role = coalesce($3, role),
        settings = settings || $4::jsonb, updated_at = now() WHERE id = $1`,
        [userId, p.profile?.name || null, p.profile?.role || null, JSON.stringify(p.settings || {})]);
    }
  }

  api.get('/state', requireAuth, async (req, res) => res.json(await readState(req.user.id)));

  api.patch('/state', requireAuth, async (req, res) => {
    const p = validatePatch(req.body);
    if (p.error) return res.status(p.status || 400).json({ error: p.error });
    await db.tx((t) => applyPatch(t, req.user.id, p));
    res.json({ ok: true, savedAt: Date.now() });
  });

  // Importa dados guardados no aparelho (versão sem conta) sem apagar o que já está na conta.
  api.post('/state/import', requireAuth, async (req, res) => {
    const body = req.body?.data || req.body;
    const p = validatePatch({ checks: body?.checks, notes: body?.notes });
    if (p.error) return res.status(p.status || 400).json({ error: p.error });
    const imported = await db.tx(async (t) => {
      const checks = p.checks.filter(([, v]) => v);
      const incoming = p.notes.filter(([, v]) => v.trim());
      const { rows } = await t.query('SELECT key, body FROM cj.notes WHERE user_id = $1 AND key = ANY($2::text[]) FOR UPDATE',
        [req.user.id, incoming.map(([k]) => k)]);
      const current = new Map(rows.map((r) => [r.key, r.body]));
      const notes = [];
      for (const [k, v] of incoming) {
        const cur = current.get(k) || '';
        if (cur === v || cur.includes(v)) continue;
        const merged = cur ? `${cur}\n\n— importado deste aparelho —\n${v}` : v;
        notes.push([k, merged.slice(0, S.LIMITS.noteChars)]);
      }
      await saveChecks(t, req.user.id, checks);
      await saveNotes(t, req.user.id, notes);
      return checks.length + notes.length;
    });
    res.json({ ok: true, imported, state: await readState(req.user.id) });
  });

  api.use((req, res) => res.status(404).json({ error: 'Não encontrado.' }));
  // eslint-disable-next-line no-unused-vars
  api.use((err, req, res, next) => {
    if (err.type === 'entity.too.large') return res.status(413).json({ error: 'Dados grandes demais.' });
    if (err.type === 'entity.parse.failed') return res.status(400).json({ error: 'JSON inválido.' });
    // Não registra o erro inteiro: erros do banco podem trazer o conteúdo das linhas (anotações).
    console.error('Erro na API:', req.method, req.path, err.code || err.name);
    if (!err.code) console.error(err.stack);
    res.status(500).json({ error: 'Erro no servidor.' });
  });

  app.use('/api', api);

  // ---------------- arquivos do app ----------------
  app.use(express.static(webDir, {
    index: 'index.html',
    setHeaders(res, file) {
      // O conteúdo (textos e links) é sempre conferido; só as figuras ficam guardadas.
      if (/[\\/]img[\\/]/.test(file)) res.set('Cache-Control', 'public, max-age=86400');
      else res.set('Cache-Control', 'no-cache');
    },
  }));

  app.locals.db = db;
  app.locals.close = () => { clearInterval(sweeper); return db.close(); };
  return app;
}

module.exports = { createApp, COOKIE };
