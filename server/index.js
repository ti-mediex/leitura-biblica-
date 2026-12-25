'use strict';
const path = require('node:path');
const { createApp } = require('./app');

const PORT = Number(process.env.PORT) || 3000;
const { DATABASE_URL, DATABASE_CA_CERT } = process.env;
const DATA_DIR = process.env.PGLITE_DIR || path.join(__dirname, '..', 'var', 'pgdata');

async function main() {
  // Em produção, sem o banco configurado, é melhor não subir do que gravar num lugar temporário.
  if (!DATABASE_URL && process.env.NODE_ENV === 'production') throw new Error('Defina DATABASE_URL com a conexão do Postgres (veja o README).');
  const app = await createApp({ databaseUrl: DATABASE_URL, databaseCaCert: DATABASE_CA_CERT, dataDir: DATA_DIR });
  const server = app.listen(PORT, () => {
    console.log(`Conhecendo Jesus rodando em http://localhost:${PORT} (banco: ${DATABASE_URL ? 'Postgres' : `local em ${DATA_DIR}`})`);
  });
  const shutdown = () => server.close(async () => { await app.locals.close(); process.exit(0); });
  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);
}

main().catch((err) => {
  console.error('Não foi possível iniciar:', err.message);
  process.exit(1);
});
