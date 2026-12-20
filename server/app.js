'use strict';
// Servidor do app "Conhecendo Jesus: 52 semanas": login com usuário e senha e
// salvamento das leituras, estudos, encontros, anotações e da etapa em andamento.
const path = require('node:path');
const express = require('express');
const { openDb } = require('./db');
const S = require('./security');

const COOKIE = 'cj_sess';
const SESSION_DAYS = 30;
const DAY = 86400000;

function parseCookies(header) {
  const out = {};
  for (const part of String(header || '').split(';')) {
    const i = part.indexOf('=');
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  }
  return out;
}

function createApp(opts = {}) {
  const db = opts.db || openDb(opts.dbPath || ':memory:');
  const secureCookies = opts.secureCookies ?? process.env.NODE_ENV === 'production';
  const webDir = opts.webDir || path.join(__dirname, '..', 'web');
  const loginLimiter = new S.RateLimiter({ max: opts.loginMax ?? 8, windowMs: 15 * 60000 });
  const registerLimiter = new S.RateLimiter({ max: opts.registerMax ?? 20, windowMs: 60 * 60000 });
  const sweeper = setInterval(() => { loginLimiter.sweep(); registerLimiter.sweep(); purgeSessions(); }, 10 * 60000);
  sweeper.unref();

  const q = {
    userByName: db.prepare('SELECT * FROM users WHERE username = ?'),
    userById: db.prepare('SELECT * FROM users WHERE id = ?'),
    insertUser: db.prepare('INSERT INTO users (username, name, pass, role, settings, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)'),
    updateUser: db.prepare('UPDATE users SET name = ?, role = ?, settings = ?, updated_at = ? WHERE id = ?'),
    updatePass: db.prepare('UPDATE users SET pass = ?, updated_at = ? WHERE id = ?'),
    deleteUser: db.prepare('DELETE FROM users WHERE id = ?'),
    insertSession: db.prepare('INSERT INTO sessions (token_hash, user_id, created_at, expires_at, user_agent) VALUES (?, ?, ?, ?, ?)'),
    session: db.prepare('SELECT * FROM sessions WHERE token_hash = ?'),
    touchSession: db.prepare('UPDATE sessions SET expires_at = ? WHERE token_hash = ?'),
    deleteSession: db.prepare('DELETE FROM sessions WHERE token_hash = ?'),
    deleteOtherSessions: db.prepare('DELETE FROM sessions WHERE user_id = ? AND token_hash <> ?'),
    purge: db.prepare('DELETE FROM sessions WHERE expires_at < ?'),
    checks: db.prepare('SELECT key, done FROM progress WHERE user_id = ?'),
    notes: db.prepare('SELECT key, body FROM notes WHERE user_id = ?'),
    note: db.prepare('SELECT body FROM notes WHERE user_id = ? AND key = ?'),
    upsertCheck: db.prepare(`INSERT INTO progress (user_id, key, done, updated_at) VALUES (?, ?, ?, ?)
      ON CONFLICT(user_id, key) DO UPDATE SET done = excluded.done, updated_at = excluded.updated_at`),
    upsertNote: db.prepare(`INSERT INTO notes (user_id, key, body, updated_at) VALUES (?, ?, ?, ?)
      ON CONFLICT(user_id, key) DO UPDATE SET body = excluded.body, updated_at = excluded.updated_at`),
    deleteNote: db.prepare('DELETE FROM notes WHERE user_id = ? AND key = ?'),
  };

  function purgeSessions() { q.purge.run(Date.now()); }

  const app = express();
  app.disable('x-powered-by');
  if (opts.trustProxy ?? process.env.TRUST_PROXY) app.set('trust proxy', opts.trustProxy ?? process.env.TRUST_PROXY);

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
  function startSession(req, res, userId) {
    const token = S.newToken(), now = Date.now();
    q.insertSession.run(S.tokenHash(token), userId, now, now + SESSION_DAYS * DAY, String(req.get('user-agent') || '').slice(0, 200));
    setSessionCookie(res, token);
    return token;
  }
  function publicUser(u) {
    let settings = {};
    try { settings = JSON.parse(u.settings); } catch { settings = {}; }
    return { username: u.username, name: u.name, role: u.role, settings };
  }

  function requireAuth(req, res, next) {
    const token = parseCookies(req.get('cookie'))[COOKIE];
    if (!token) return res.status(401).json({ error: 'Faça login para continuar.' });
    const th = S.tokenHash(token), sess = q.session.get(th), now = Date.now();
    if (!sess || sess.expires_at < now) {
      if (sess) q.deleteSession.run(th);
      clearSessionCookie(res);
      return res.status(401).json({ error: 'Sua sessão expirou. Entre novamente.' });
    }
    const user = q.userById.get(sess.user_id);
    if (!user) return res.status(401).json({ error: 'Conta não encontrada.' });
    // Renova a sessão uma vez por dia enquanto a pessoa usa o app.
    if (sess.expires_at - now < (SESSION_DAYS - 1) * DAY) {
      q.touchSession.run(now + SESSION_DAYS * DAY, th);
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

  api.get('/health', (req, res) => res.json({ ok: true }));

  api.post('/auth/register', (req, res) => {
    const ip = req.ip;
    if (registerLimiter.blocked(ip)) return res.status(429).set('Retry-After', String(registerLimiter.retryAfter(ip))).json({ error: 'Muitas contas criadas a partir desta rede. Tente mais tarde.' });
    const username = S.normalizeUsername(req.body?.username);
    const { password } = req.body || {};
    const name = String(req.body?.name ?? '').trim().slice(0, S.LIMITS.nameChars);
    const role = S.ROLES.includes(req.body?.role) ? req.body.role : 'casal';
    if (!S.USERNAME_RE.test(username)) return res.status(400).json({ error: 'O usuário deve ter de 3 a 32 caracteres: letras minúsculas, números, ponto, hífen ou sublinhado, começando com letra ou número.' });
    const pErr = checkPassword(password);
    if (pErr) return res.status(400).json({ error: pErr });
    if (q.userByName.get(username)) return res.status(409).json({ error: 'Este usuário já existe. Escolha outro ou entre com ele.' });
    registerLimiter.hit(ip);
    const now = Date.now();
    const info = q.insertUser.run(username, name || username, S.hashPassword(password), role, '{}', now, now);
    startSession(req, res, info.lastInsertRowid);
    res.status(201).json({ user: publicUser(q.userById.get(info.lastInsertRowid)) });
  });

  api.post('/auth/login', (req, res) => {
    const username = S.normalizeUsername(req.body?.username);
    const password = String(req.body?.password ?? '');
    const key = `${req.ip}|${username}`;
    if (loginLimiter.blocked(key)) return res.status(429).set('Retry-After', String(loginLimiter.retryAfter(key))).json({ error: 'Muitas tentativas. Espere alguns minutos e tente de novo.' });
    const user = q.userByName.get(username);
    const ok = S.verifyPassword(password, user ? user.pass : S.DUMMY_HASH) && !!user;
    if (!ok) { loginLimiter.hit(key); return res.status(401).json({ error: 'Usuário ou senha incorretos.' }); }
    loginLimiter.reset(key);
    startSession(req, res, user.id);
    res.json({ user: publicUser(user) });
  });

  api.post('/auth/logout', (req, res) => {
    const token = parseCookies(req.get('cookie'))[COOKIE];
    if (token) q.deleteSession.run(S.tokenHash(token));
    clearSessionCookie(res);
    res.json({ ok: true });
  });

  api.get('/me', requireAuth, (req, res) => res.json({ user: publicUser(req.user) }));

  api.put('/auth/password', requireAuth, (req, res) => {
    const { current, next } = req.body || {};
    if (!S.verifyPassword(String(current ?? ''), req.user.pass)) return res.status(401).json({ error: 'A senha atual não confere.' });
    const pErr = checkPassword(next);
    if (pErr) return res.status(400).json({ error: pErr });
    q.updatePass.run(S.hashPassword(next), Date.now(), req.user.id);
    q.deleteOtherSessions.run(req.user.id, req.tokenHash); // sai dos outros aparelhos
    res.json({ ok: true });
  });

  api.delete('/account', requireAuth, (req, res) => {
    if (!S.verifyPassword(String(req.body?.password ?? ''), req.user.pass)) return res.status(401).json({ error: 'Senha incorreta.' });
    q.deleteUser.run(req.user.id); // apaga sessões, progresso e anotações em cascata
    clearSessionCookie(res);
    res.json({ ok: true });
  });

  function readState(userId) {
    const checks = {}, notes = {};
    for (const r of q.checks.all(userId)) if (r.done) checks[r.key] = true;
    for (const r of q.notes.all(userId)) notes[r.key] = r.body;
    const u = publicUser(q.userById.get(userId));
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
      out.notes.push([k, v]);
    }
    if (body?.profile != null) {
      const p = body.profile;
      if (typeof p !== 'object') return { error: 'Perfil inválido.' };
      if (p.role != null && !S.ROLES.includes(p.role)) return { error: 'Papel inválido.' };
      if (p.name != null && typeof p.name !== 'string') return { error: 'Nome inválido.' };
      out.profile = { name: p.name == null ? null : p.name.trim().slice(0, S.LIMITS.nameChars), role: p.role ?? null };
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

  function applyPatch(user, p, now) {
    for (const [k, v] of p.checks) q.upsertCheck.run(user.id, k, v ? 1 : 0, now);
    for (const [k, v] of p.notes) {
      if (v === '') q.deleteNote.run(user.id, k); else q.upsertNote.run(user.id, k, v, now);
    }
    if (p.profile || p.settings) {
      const cur = q.userById.get(user.id);
      let settings = {};
      try { settings = JSON.parse(cur.settings); } catch { settings = {}; }
      Object.assign(settings, p.settings || {});
      const name = p.profile?.name || cur.name;
      const role = p.profile?.role || cur.role;
      q.updateUser.run(name, role, JSON.stringify(settings), now, user.id);
    }
  }

  api.get('/state', requireAuth, (req, res) => res.json(readState(req.user.id)));

  api.patch('/state', requireAuth, (req, res) => {
    const p = validatePatch(req.body);
    if (p.error) return res.status(p.status || 400).json({ error: p.error });
    const now = Date.now();
    db.transaction(() => applyPatch(req.user, p, now))();
    res.json({ ok: true, savedAt: now });
  });

  // Importa dados guardados no aparelho (versão sem conta) sem apagar o que já está na conta.
  api.post('/state/import', requireAuth, (req, res) => {
    const body = req.body?.data || req.body;
    const p = validatePatch({ checks: body?.checks, notes: body?.notes });
    if (p.error) return res.status(p.status || 400).json({ error: p.error });
    const now = Date.now();
    let imported = 0;
    db.transaction(() => {
      for (const [k, v] of p.checks) if (v) { q.upsertCheck.run(req.user.id, k, 1, now); imported++; }
      for (const [k, v] of p.notes) {
        if (!v.trim()) continue;
        const cur = q.note.get(req.user.id, k)?.body || '';
        if (cur === v || cur.includes(v)) continue;
        const merged = cur ? `${cur}\n\n— importado deste aparelho —\n${v}` : v;
        q.upsertNote.run(req.user.id, k, merged.slice(0, S.LIMITS.noteChars), now);
        imported++;
      }
    })();
    res.json({ ok: true, imported, state: readState(req.user.id) });
  });

  api.use((req, res) => res.status(404).json({ error: 'Não encontrado.' }));
  // eslint-disable-next-line no-unused-vars
  api.use((err, req, res, next) => {
    if (err.type === 'entity.too.large') return res.status(413).json({ error: 'Dados grandes demais.' });
    if (err.type === 'entity.parse.failed') return res.status(400).json({ error: 'JSON inválido.' });
    console.error(err);
    res.status(500).json({ error: 'Erro no servidor.' });
  });

  app.use('/api', api);

  // ---------------- arquivos do app ----------------
  app.use(express.static(webDir, {
    index: 'index.html',
    setHeaders(res, file) {
      if (/[\\/](data|img)[\\/]/.test(file)) res.set('Cache-Control', 'public, max-age=86400');
      else res.set('Cache-Control', 'no-cache');
    },
  }));

  app.locals.db = db;
  app.locals.close = () => { clearInterval(sweeper); db.close(); };
  return app;
}

module.exports = { createApp, COOKIE };
