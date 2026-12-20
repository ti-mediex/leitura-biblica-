'use strict';
// Sobe o servidor fora da Vercel (no computador, no Docker ou numa VPS).
// Com DATABASE_URL usa o Postgres (Supabase); sem ela, o PGlite na pasta DB_PATH.
const path = require('node:path');
const { createApp } = require('./app');

const PORT = Number(process.env.PORT) || 3000;
const DATABASE_URL = process.env.DATABASE_URL || process.env.POSTGRES_URL;
const DB_PATH = process.env.DB_PATH || path.join(__dirname, '..', 'var', 'pgdata');

const app = createApp({ databaseUrl: DATABASE_URL, dataDir: DATABASE_URL ? undefined : DB_PATH });
const server = app.listen(PORT, async () => {
  const where = DATABASE_URL ? 'Postgres (DATABASE_URL)' : `PGlite em ${DB_PATH}`;
  console.log(`Conhecendo Jesus rodando em http://localhost:${PORT} (banco: ${where})`);
  try { await app.locals.ready(); } catch (err) { console.error('Não foi possível abrir o banco:', err.message); }
});

function shutdown() {
  server.close(async () => { await app.locals.close(); process.exit(0); });
}
process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
