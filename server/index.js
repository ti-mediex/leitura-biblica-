'use strict';
const path = require('node:path');
const { createApp } = require('./app');

const PORT = Number(process.env.PORT) || 3000;
const DB_PATH = process.env.DB_PATH || path.join(__dirname, '..', 'var', 'leitura.db');

const app = createApp({ dbPath: DB_PATH });
const server = app.listen(PORT, () => {
  console.log(`Conhecendo Jesus rodando em http://localhost:${PORT} (banco: ${DB_PATH})`);
});

function shutdown() {
  server.close(() => { app.locals.close(); process.exit(0); });
}
process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
