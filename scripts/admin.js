'use strict';
// Administração pela linha de comando. Usa DATABASE_URL; sem ela, o banco local de desenvolvimento
// (pare o servidor local antes).
//   npm run create-admin -- <e-mail ou telefone>      dá o papel de administrador
//   npm run reset-password -- <e-mail ou telefone>    mostra uma senha temporária
const path = require('node:path');
const { openDb } = require('../server/db');
const { normalizeLogin } = require('../server/security');
const { resetPassword, setAdmin } = require('../server/accounts');

async function main() {
  const [action, login] = process.argv.slice(2);
  const username = normalizeLogin(login);
  if (!['admin', 'reset'].includes(action) || !username) throw new Error('Informe um e-mail ou um telefone com DDD.');
  const { DATABASE_URL, DATABASE_CA_CERT, PGLITE_DIR } = process.env;
  const db = await openDb({ url: DATABASE_URL, caCert: DATABASE_CA_CERT, dataDir: PGLITE_DIR || path.join(__dirname, '..', 'var', 'pgdata') });
  try {
    console.log(`Banco: ${DATABASE_URL ? 'Postgres' : 'local'}`);
    if (action === 'admin') {
      if (!await setAdmin(db, username)) throw new Error('Não há conta com este e-mail ou telefone. Crie a conta no app primeiro.');
      console.log(`${username} agora administra o app.`);
    } else {
      const out = await resetPassword(db, username);
      if (!out) throw new Error('Não há conta com este e-mail ou telefone.');
      console.log(`Senha temporária de ${username}: ${out.password} (vale por ${out.hours} horas, uma única vez)`);
    }
  } finally {
    await db.close();
  }
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
