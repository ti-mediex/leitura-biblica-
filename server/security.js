'use strict';
// Senhas (scrypt), tokens de sessão, validação e limite de tentativas.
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

// Senha temporária: só letras minúsculas e números que não se confundem (sem i, l, o, 0 e 1).
const TEMP_ALPHABET = 'abcdefghjkmnpqrstuvwxyz23456789';
const tempPassword = () => Array.from({ length: 10 }, () => TEMP_ALPHABET[crypto.randomInt(TEMP_ALPHABET.length)]).join('');

const newToken = () => crypto.randomBytes(32).toString('base64url');
const tokenHash = (t) => crypto.createHash('sha256').update(String(t)).digest('hex');

// ---- validação ----
const EMAIL_RE = /^[a-z0-9._%+'-]+@([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$/;
// Telefone do Brasil sem o 55: DDD mais celular (9 dígitos) ou fixo (8 dígitos).
const BR_PHONE_RE = /^[1-9][1-9](9\d{8}|[2-5]\d{7})$/;
const NOTE_KEY_RE = /^s([1-9]|[1-4]\d|5[0-2])_(d[1-7]_(meditacao|nt)|encontro|notas_[0-3])$/;
const CHECK_KEY_RE = /^((d|nt)([1-9]\d{0,2})|enc([1-9]|[1-4]\d|5[0-2]))$/;
const ROUTE_RE = /^[a-z0-9-]{1,40}$/;
const ROLES = ['casal', 'discipulador', 'discipulo', 'sozinho'];
const FONT_SCALES = [0.9, 1, 1.15, 1.3];
const READING_MODES = ['completo', 'estudo', 'encontro'];

// Data real no formato AAAA-MM-DD (o início do plano de cada pessoa).
function validDay(v) {
  if (typeof v !== 'string' || !/^20[2-9]\d-\d{2}-\d{2}$/.test(v)) return false;
  const [y, m, d] = v.split('-').map(Number);
  const t = new Date(Date.UTC(y, m - 1, d));
  return t.getUTCMonth() === m - 1 && t.getUTCDate() === d;
}
const LIMITS = { noteChars: 20000, nameChars: 60, passwordMin: 8, passwordMax: 200, keysPerRequest: 1000 };

function validCheckKey(k) {
  if (!CHECK_KEY_RE.test(k)) return false;
  const n = parseInt(k.replace(/^\D+/, ''), 10);
  return k.startsWith('enc') ? n <= 52 : n <= 364;
}

// O usuário é um e-mail ou um telefone. Devolve a forma única que vai para o banco
// (e-mail em minúsculas; telefone como +5511987654321) ou null se não for válido.
function normalizeLogin(raw) {
  const s = String(raw ?? '').trim();
  if (s.length > 254) return null;
  if (s.includes('@')) {
    const email = s.toLowerCase();
    return EMAIL_RE.test(email) ? email : null;
  }
  if (!/^\+?[\d\s().-]+$/.test(s)) return null;
  let d = s.replace(/\D/g, '');
  if (s.startsWith('+')) {
    if (d.startsWith('55')) return BR_PHONE_RE.test(d.slice(2)) ? `+${d}` : null;
    return /^[1-9]\d{7,14}$/.test(d) ? `+${d}` : null; // outros países
  }
  d = d.replace(/^0/, '');
  if ((d.length === 12 || d.length === 13) && d.startsWith('55')) d = d.slice(2);
  return BR_PHONE_RE.test(d) ? `+55${d}` : null;
}

// O Postgres não aceita o caractere nulo em texto.
const cleanText = (v) => v.replace(/\u0000/g, '');

// ---- limite de tentativas (memória do processo) ----
class RateLimiter {
  constructor({ max, windowMs }) { this.max = max; this.windowMs = windowMs; this.hits = new Map(); }
  _entry(key, now) {
    let e = this.hits.get(key);
    if (!e || now - e.start > this.windowMs) { e = { start: now, count: 0 }; this.hits.set(key, e); }
    return e;
  }
  blocked(key, now = Date.now()) { return this._entry(key, now).count >= this.max; }
  hit(key, now = Date.now()) { this._entry(key, now).count++; }
  reset(key) { this.hits.delete(key); }
  retryAfter(key, now = Date.now()) { const e = this.hits.get(key); return e ? Math.max(1, Math.ceil((e.start + this.windowMs - now) / 1000)) : 0; }
  sweep(now = Date.now()) { for (const [k, e] of this.hits) if (now - e.start > this.windowMs) this.hits.delete(k); }
}

module.exports = { tempPassword,
  hashPassword, verifyPassword, DUMMY_HASH, newToken, tokenHash,
  NOTE_KEY_RE, ROUTE_RE, ROLES, FONT_SCALES, READING_MODES, LIMITS,
  validCheckKey, validDay, normalizeLogin, cleanText, RateLimiter,
};
