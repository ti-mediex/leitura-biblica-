'use strict';
// Banco de dados SQLite: usuários, sessões, progresso (leituras e encontros) e anotações.
const fs = require('node:fs');
const path = require('node:path');
const Database = require('better-sqlite3');

const MIGRATIONS = [
  `CREATE TABLE users (
     id          INTEGER PRIMARY KEY,
     username    TEXT NOT NULL UNIQUE,
     name        TEXT NOT NULL DEFAULT '',
     pass        TEXT NOT NULL,
     role        TEXT NOT NULL DEFAULT 'casal',
     settings    TEXT NOT NULL DEFAULT '{}',
     created_at  INTEGER NOT NULL,
     updated_at  INTEGER NOT NULL
   );
   CREATE TABLE sessions (
     token_hash  TEXT PRIMARY KEY,
     user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
     created_at  INTEGER NOT NULL,
     expires_at  INTEGER NOT NULL,
     user_agent  TEXT NOT NULL DEFAULT ''
   );
   CREATE INDEX sessions_user ON sessions(user_id);
   CREATE TABLE progress (
     user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
     key         TEXT NOT NULL,
     done        INTEGER NOT NULL,
     updated_at  INTEGER NOT NULL,
     PRIMARY KEY (user_id, key)
   );
   CREATE TABLE notes (
     user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
     key         TEXT NOT NULL,
     body        TEXT NOT NULL,
     updated_at  INTEGER NOT NULL,
     PRIMARY KEY (user_id, key)
   );`,
];

function openDb(file) {
  if (file !== ':memory:') fs.mkdirSync(path.dirname(file), { recursive: true });
  const db = new Database(file);
  db.pragma('journal_mode = WAL');
  db.pragma('foreign_keys = ON');
  db.pragma('busy_timeout = 5000');
  const version = db.pragma('user_version', { simple: true });
  for (let i = version; i < MIGRATIONS.length; i++) {
    db.transaction(() => {
      db.exec(MIGRATIONS[i]);
      db.pragma(`user_version = ${i + 1}`);
    })();
  }
  return db;
}

module.exports = { openDb };
