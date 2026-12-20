'use strict';
// Limite de tentativas guardado no banco, para valer entre todas as instâncias do servidor
// (na Vercel cada pedido pode cair numa instância diferente).
// A chave é guardada só como hash: o banco não registra IP nem usuário em texto.
const crypto = require('node:crypto');

class RateLimiter {
  constructor(db, { name, max, windowMs }) {
    this.db = db; this.name = name; this.max = max; this.windowMs = windowMs;
  }

  _key(key) {
    return crypto.createHash('sha256').update(`${this.name}|${key}`).digest('hex');
  }

  // Devolve 0 se pode seguir, ou os segundos que faltam para liberar.
  async retryAfter(key, now = Date.now()) {
    const { rows } = await this.db.query('SELECT window_start, count FROM cj.rate_limits WHERE key = $1', [this._key(key)]);
    const e = rows[0];
    if (!e || now - e.window_start > this.windowMs || e.count < this.max) return 0;
    return Math.max(1, Math.ceil((e.window_start + this.windowMs - now) / 1000));
  }

  async hit(key, now = Date.now()) {
    await this.db.query(
      `INSERT INTO cj.rate_limits (key, window_start, count) VALUES ($1, $2, 1)
       ON CONFLICT (key) DO UPDATE SET
         count = CASE WHEN $2 - cj.rate_limits.window_start > $3 THEN 1 ELSE cj.rate_limits.count + 1 END,
         window_start = CASE WHEN $2 - cj.rate_limits.window_start > $3 THEN $2 ELSE cj.rate_limits.window_start END`,
      [this._key(key), now, this.windowMs]);
  }

  async reset(key) {
    await this.db.query('DELETE FROM cj.rate_limits WHERE key = $1', [this._key(key)]);
  }
}

// Apaga janelas vencidas (a maior janela usada é de 1 hora).
async function sweepRateLimits(db, now = Date.now()) {
  await db.query('DELETE FROM cj.rate_limits WHERE window_start < $1', [now - 2 * 3600000]);
}

module.exports = { RateLimiter, sweepRateLimits };
