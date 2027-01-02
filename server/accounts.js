'use strict';
// Ações de administração sobre contas, usadas pela API e por scripts/admin.js.
const S = require('./security');

const TEMP_HOURS = 24;

// Troca a senha por uma temporária, desconecta todos os aparelhos e obriga a criar outra.
// Devolve null se a conta não existir.
async function resetPassword(db, username) {
  const password = S.tempPassword();
  return db.tx(async (t) => {
    const { rows } = await t.query(`UPDATE cj.users SET pass = $1, must_change_password = true,
      temp_password_expires_at = now() + make_interval(hours => $2), updated_at = now()
      WHERE username = $3 RETURNING id, username, name`, [S.hashPassword(password), TEMP_HOURS, username]);
    if (!rows[0]) return null;
    await t.query('DELETE FROM cj.sessions WHERE user_id = $1', [rows[0].id]);
    return { username: rows[0].username, name: rows[0].name, password, hours: TEMP_HOURS };
  });
}

async function setAdmin(db, username, value = true) {
  const { rows } = await db.query('UPDATE cj.users SET is_admin = $1, updated_at = now() WHERE username = $2 RETURNING id', [value, username]);
  return rows.length > 0;
}

module.exports = { resetPassword, setAdmin, TEMP_HOURS };
