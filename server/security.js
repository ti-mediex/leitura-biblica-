'use strict';
// Senhas (scrypt), tokens de sessão e validação.
const crypto = require('node:crypto');

const SCRYPT = { N: 16384, r: 8, p: 1, keylen: 64 };

function hashPassword(password) {
  const salt = crypto.randomBytes(16);
  const hash = crypto.scryptSync(password, salt, SCRYPT.keylen, { N: SCRYPT.N, r: SCRYPT.r, p: SCRYPT.p });
  return ['scrypt', SCRYPT.N, SCRYPT.r, SCRYPT.p, salt.toString('base64'), hash.toString('base64')].join('$');
}

function verifyPassword(password, stored) {
  const [alg, N, r, p, salt, hash] = String(stored).split('$');
  if (alg !== 'scrypt') return false;
  const expected = Buffer.from(hash, 'base64');
  const got = crypto.scryptSync(password, Buffer.from(salt, 'base64'), expected.length, { N: +N, r: +r, p: +p });
  return crypto.timingSafeEqual(expected, got);
}

// Hash usado quando o usuário não existe, para o tempo de resposta não revelar quem tem conta.
const DUMMY_HASH = hashPassword('nao-existe-' + crypto.randomBytes(8).toString('hex'));

const newToken = () => crypto.randomBytes(32).toString('base64url');
const tokenHash = (t) => crypto.createHash('sha256').update(String(t)).digest('hex');

// ---- validação ----
const USERNAME_RE = /^[a-z0-9][a-z0-9._-]{2,31}$/;
const NOTE_KEY_RE = /^s([1-9]|[1-4]\d|5[0-2])_(d[1-7]_(meditacao|nt)|encontro|notas_[0-3])$/;
const CHECK_KEY_RE = /^((d|nt)([1-9]\d{0,2})|enc([1-9]|[1-4]\d|5[0-2]))$/;
const ROUTE_RE = /^[a-z0-9-]{1,40}$/;
const ROLES = ['casal', 'discipulador', 'discipulo', 'sozinho'];
const FONT_SCALES = [0.9, 1, 1.15, 1.3];
const LIMITS = { noteChars: 20000, nameChars: 60, passwordMin: 8, passwordMax: 200, keysPerRequest: 1000 };

function validCheckKey(k) {
  if (!CHECK_KEY_RE.test(k)) return false;
  const n = parseInt(k.replace(/^\D+/, ''), 10);
  return k.startsWith('enc') ? n <= 52 : n <= 364;
}

function normalizeUsername(u) {
  return String(u ?? '').trim().toLowerCase();
}

module.exports = {
  hashPassword, verifyPassword, DUMMY_HASH, newToken, tokenHash,
  USERNAME_RE, NOTE_KEY_RE, ROUTE_RE, ROLES, FONT_SCALES, LIMITS,
  validCheckKey, normalizeUsername,
};
