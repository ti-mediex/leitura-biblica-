'use strict';
// Limite de tentativas guardado no banco: vale para todas as cópias do servidor e não zera
// quando uma delas reinicia. A chave é um hash: a tabela não guarda IP, e-mail nem telefone.
const { tokenHash } = require('./security');

class RateLimiter {
  constructor(db, name, { max, windowMs }) {
    Object.assign(this, { db, name, max, windowMs });
  }
  key(id) { return tokenHash(`${this.name}|${id}`); }
  // Conta uma tentativa e diz se ela passou do limite. É um comando só, então pedidos
  // simultâneos não escapam da contagem.
  async hit(id) {
    const { rows } = await this.db.query(`INSERT INTO cj.rate_limits AS r (key, count, expires_at)
      VALUES ($1, 1, now() + make_interval(secs => $2))
      ON CONFLICT (key) DO UPDATE SET
        count = CASE WHEN r.expires_at <= now() THEN 1 ELSE r.count + 1 END,
        expires_at = CASE WHEN r.expires_at <= now() THEN excluded.expires_at ELSE r.expires_at END
      RETURNING count, ceil(extract(epoch FROM expires_at - now()))::int AS wait`, [this.key(id), this.windowMs / 1000]);
    return { blocked: rows[0].count > this.max, retryAfter: Math.max(1, rows[0].wait) };
  }
  async reset(id) { await this.db.query('DELETE FROM cj.rate_limits WHERE key = $1', [this.key(id)]); }
}

module.exports = { RateLimiter };
