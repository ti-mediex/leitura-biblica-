'use strict';
// Função da Vercel: atende todas as rotas /api/* (veja os rewrites no vercel.json).
// Os arquivos do app (web/) são servidos pela CDN da Vercel, não por esta função.
const { createApp } = require('../server/app');

module.exports = createApp({
  databaseUrl: process.env.DATABASE_URL || process.env.POSTGRES_URL,
  requireDatabase: true, // na Vercel não há disco: sem Postgres os dados se perderiam
  secureCookies: true,
  trustProxy: 1,
  serveStatic: false,
});
