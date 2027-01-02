'use strict';
// Testes da API de login e salvamento (node --test).
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { createApp } = require('../server/app');
const { openDb, pgConfig } = require('../server/db');
const { normalizeLogin } = require('../server/security');
const { setAdmin, resetPassword } = require('../server/accounts');

// Sem TEST_DATABASE_URL os testes usam o Postgres embutido. Com ela, um servidor Postgres
// de teste, que é ESVAZIADO no começo: por isso só aceitamos um endereço local.
const TEST_URL = process.env.TEST_DATABASE_URL;
let server, base, app, db;

before(async () => {
  if (TEST_URL && !['localhost', '127.0.0.1'].includes(new URL(TEST_URL).hostname)) throw new Error('TEST_DATABASE_URL precisa ser local.');
  db = await openDb({ url: TEST_URL });
  if (TEST_URL) await db.query('TRUNCATE cj.users, cj.rate_limits CASCADE');
  app = await createApp({ db, loginMax: 5, registerMax: 100 });
  await new Promise((r) => { server = app.listen(0, r); });
  base = `http://127.0.0.1:${server.address().port}`;
});
after(async () => { server.close(); await app.locals.close(); });

const email = (name) => `${name}@exemplo.com`;
const count = async (sql, params) => Number((await db.query(sql, params)).rows[0].n);

// Cliente simples que guarda o cookie de sessão, como um navegador.
function client() {
  let cookie = '';
  return async function req(method, path, body, headers = {}) {
    const r = await fetch(base + path, {
      method,
      headers: { ...(body !== undefined ? { 'content-type': 'application/json' } : {}), ...(cookie ? { cookie } : {}), ...headers },
      body: body === undefined ? undefined : typeof body === 'string' ? body : JSON.stringify(body),
    });
    const set = r.headers.get('set-cookie');
    if (set) {
      const m = set.match(/cj_sess=([^;]*)/);
      if (m) cookie = m[1] ? `cj_sess=${m[1]}` : '';
    }
    let data = null;
    try { data = await r.json(); } catch { data = null; }
    return { status: r.status, data, headers: r.headers, setCookie: set };
  };
}

async function newUser(name, password = 'senha-forte-1') {
  const c = client();
  const r = await c('POST', '/api/auth/register', { username: email(name), password, name: 'Teste ' + name });
  assert.equal(r.status, 201, JSON.stringify(r.data));
  return c;
}

test('usuário precisa ser um e-mail ou um telefone válido', async () => {
  const c = client();
  for (const username of ['maria', 'maria@', 'maria@exemplo', 'Maria Silva', '98765-4321', '(11) 1234-567', '+55 11 123', 'x11987654321', '']) {
    assert.equal((await c('POST', '/api/auth/register', { username, password: 'senha-forte-1' })).status, 400, username);
  }
  assert.equal((await c('POST', '/api/auth/register', { username: email('maria'), password: 'curta' })).status, 400);
});

test('telefone e e-mail são guardados numa forma única', () => {
  for (const t of ['(11) 98765-4321', '11987654321', '011 98765 4321', '+55 11 98765-4321', '55 (11) 98765.4321']) {
    assert.equal(normalizeLogin(t), '+5511987654321', t);
  }
  assert.equal(normalizeLogin('(55) 99999-1234'), '+5555999991234', 'DDD 55 não é confundido com o código do país');
  assert.equal(normalizeLogin('1134567890'), '+551134567890', 'telefone fixo');
  assert.equal(normalizeLogin('+351 912 345 678'), '+351912345678', 'outro país');
  assert.equal(normalizeLogin('  Ana.Souza+livro@Exemplo.COM.br '), 'ana.souza+livro@exemplo.com.br');
  assert.equal(normalizeLogin(undefined), null);
});

test('cadastro por e-mail cria sessão com cookie seguro e devolve o usuário', async () => {
  const c = client();
  const r = await c('POST', '/api/auth/register', { username: 'Joao.Silva@Exemplo.com', password: 'senha-forte-1', name: 'João', role: 'discipulo' });
  assert.equal(r.status, 201);
  assert.equal(r.data.user.username, 'joao.silva@exemplo.com');
  assert.equal(r.data.user.role, 'discipulo');
  assert.match(r.setCookie, /HttpOnly/i);
  assert.match(r.setCookie, /SameSite=Lax/i);
  assert.equal(r.data.user.pass, undefined, 'nunca devolve o hash da senha');
  const me = await c('GET', '/api/me');
  assert.equal(me.status, 200);
  assert.equal(me.data.user.name, 'João');
});

test('cadastro por telefone entra com qualquer forma de escrever o número', async () => {
  const r = await client()('POST', '/api/auth/register', { username: '(21) 99876-5432', password: 'senha-do-fone' });
  assert.equal(r.status, 201, JSON.stringify(r.data));
  assert.equal(r.data.user.username, '+5521998765432');
  for (const username of ['21998765432', '+55 21 99876-5432', '(21) 99876 5432']) {
    const c = client();
    assert.equal((await c('POST', '/api/auth/login', { username, password: 'senha-do-fone' })).status, 200, username);
    assert.equal((await c('GET', '/api/me')).data.user.username, '+5521998765432');
  }
  const again = await client()('POST', '/api/auth/register', { username: '+5521998765432', password: 'outra-senha-1' });
  assert.equal(again.status, 409, 'o mesmo número não cria duas contas');
});

test('e-mail repetido é recusado, mesmo com outras maiúsculas', async () => {
  await newUser('repetido');
  const r = await client()('POST', '/api/auth/register', { username: 'REPETIDO@exemplo.com', password: 'outra-senha-1' });
  assert.equal(r.status, 409);
});

test('sem sessão não acessa dados', async () => {
  const c = client();
  assert.equal((await c('GET', '/api/me')).status, 401);
  assert.equal((await c('GET', '/api/state')).status, 401);
  assert.equal((await c('PATCH', '/api/state', { checks: { d1: true } })).status, 401);
});

test('login com senha errada falha; com senha certa entra', async () => {
  await newUser('ana', 'senha-da-ana');
  const c = client();
  const bad = await c('POST', '/api/auth/login', { username: email('ana'), password: 'errada-123' });
  assert.equal(bad.status, 401);
  assert.equal(bad.data.error, 'E-mail, telefone ou senha incorretos.');
  const nobody = await c('POST', '/api/auth/login', { username: email('ninguem'), password: 'qualquer-1' });
  assert.equal(nobody.data.error, bad.data.error, 'mesma mensagem para usuário inexistente');
  const ok = await c('POST', '/api/auth/login', { username: ' Ana@Exemplo.com ', password: 'senha-da-ana' });
  assert.equal(ok.status, 200);
  assert.equal((await c('GET', '/api/me')).data.user.username, email('ana'));
});

test('muitas tentativas erradas bloqueiam temporariamente', async () => {
  await newUser('bloqueio', 'senha-certa-1');
  const c = client();
  for (let i = 0; i < 5; i++) assert.equal((await c('POST', '/api/auth/login', { username: email('bloqueio'), password: 'x' + i + 'errada' })).status, 401);
  const r = await c('POST', '/api/auth/login', { username: email('bloqueio'), password: 'senha-certa-1' });
  assert.equal(r.status, 429);
  assert.ok(Number(r.headers.get('retry-after')) > 0);
});

test('salva leituras, anotações, perfil e etapa em andamento; tudo volta em novo login', async () => {
  const c = await newUser('pedro', 'senha-do-pedro');
  const patch = await c('PATCH', '/api/state', {
    checks: { d1: true, nt1: true, d2: true, enc1: true },
    notes: { s1_d1_meditacao: 'Jesus é o Verbo eterno.', s1_notas_1: 'Dúvida: o que é "Verbo"?', s1_encontro: 'Combinamos orar juntos.' },
    profile: { name: 'Pedro Lima', role: 'casal' },
    settings: { fs: 1.15, lastRoute: 'semana-1-dia-2', lastAt: 1766000000000 },
  });
  assert.equal(patch.status, 200, JSON.stringify(patch.data));
  // desmarca uma leitura e apaga uma anotação
  await c('PATCH', '/api/state', { checks: { d2: false }, notes: { s1_notas_1: '' } });

  const c2 = client(); // outro aparelho
  assert.equal((await c2('POST', '/api/auth/login', { username: email('pedro'), password: 'senha-do-pedro' })).status, 200);
  const st = (await c2('GET', '/api/state')).data;
  assert.deepEqual(st.checks, { d1: true, nt1: true, enc1: true });
  assert.deepEqual(st.notes, { s1_d1_meditacao: 'Jesus é o Verbo eterno.', s1_encontro: 'Combinamos orar juntos.' });
  assert.deepEqual(st.profile, { name: 'Pedro Lima', role: 'casal' });
  assert.equal(st.settings.fs, 1.15);
  assert.equal(st.settings.lastRoute, 'semana-1-dia-2');
});

test('cada usuário só vê os próprios dados', async () => {
  const a = await newUser('usuario-a');
  const b = await newUser('usuario-b');
  await a('PATCH', '/api/state', { notes: { s2_notas_0: 'segredo da A' }, checks: { d8: true } });
  const sb = (await b('GET', '/api/state')).data;
  assert.deepEqual(sb.notes, {});
  assert.deepEqual(sb.checks, {});
});

test('cada pessoa guarda o próprio plano de estudos', async () => {
  const a = await newUser('plano-a');
  const b = await newUser('plano-b');
  assert.equal((await a('PATCH', '/api/state', { settings: { start: '2027-01-02', reading: 'encontro' }, profile: { role: 'sozinho' } })).status, 200);
  const sa = (await a('GET', '/api/state')).data;
  assert.equal(sa.settings.start, '2027-01-02');
  assert.equal(sa.settings.reading, 'encontro');
  assert.equal(sa.profile.role, 'sozinho');
  assert.deepEqual((await b('GET', '/api/state')).data.settings, {});
  for (const start of ['2027-02-30', '02/01/2027', '1999-01-01', 20270102, '2027-01-02T00:00:00Z']) {
    assert.equal((await a('PATCH', '/api/state', { settings: { start } })).status, 400, String(start));
  }
  assert.equal((await a('PATCH', '/api/state', { settings: { reading: 'tudo' } })).status, 400);
});

test('rejeita chaves e valores inválidos', async () => {
  const c = await newUser('validacao');
  assert.equal((await c('PATCH', '/api/state', { checks: { d365: true } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', { checks: { enc53: true } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', { checks: { d1: 'sim' } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', { notes: { s53_notas_0: 'x' } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', '{"notes":{"__proto__":"x"}}')).status, 400);
  assert.equal((await c('PATCH', '/api/state', '{nao é json')).status, 400);
  assert.equal((await c('PATCH', '/api/state', { notes: { s1_notas_0: 'x'.repeat(20001) } })).status, 413);
  assert.equal((await c('PATCH', '/api/state', { settings: { fs: 3 } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', { settings: { lastRoute: '<script>' } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', { profile: { role: 'admin' } })).status, 400);
  assert.equal((await c('PATCH', '/api/state', { checks: { d364: true, nt364: true, enc52: true } })).status, 200);
});

test('importar dados do aparelho não apaga o que está na conta', async () => {
  const c = await newUser('importa');
  await c('PATCH', '/api/state', { notes: { s1_notas_0: 'na conta' }, checks: { d1: true } });
  const r = await c('POST', '/api/state/import', {
    app: 'conhecendo-jesus-52', version: 1,
    data: { checks: { d2: true, d3: false }, notes: { s1_notas_0: 'do aparelho', s1_notas_3: 'oração', s1_encontro: '' }, profile: { name: 'x' } },
  });
  assert.equal(r.status, 200);
  assert.equal(r.data.imported, 3);
  assert.deepEqual(r.data.state.checks, { d1: true, d2: true });
  assert.match(r.data.state.notes.s1_notas_0, /^na conta\n\n— importado deste aparelho —\ndo aparelho$/);
  assert.equal(r.data.state.notes.s1_notas_3, 'oração');
  // importar de novo não duplica
  const again = await c('POST', '/api/state/import', { data: { notes: { s1_notas_0: 'do aparelho' } } });
  assert.equal(again.data.imported, 0);
});

test('sair encerra a sessão', async () => {
  const c = await newUser('sair');
  assert.equal((await c('POST', '/api/auth/logout', {})).status, 200);
  assert.equal((await c('GET', '/api/me')).status, 401);
});

test('trocar senha exige a atual e desconecta os outros aparelhos', async () => {
  const c1 = await newUser('troca', 'senha-antiga-1');
  const c2 = client();
  await c2('POST', '/api/auth/login', { username: email('troca'), password: 'senha-antiga-1' });
  assert.equal((await c1('PUT', '/api/auth/password', { current: 'errada-000', next: 'senha-nova-22' })).status, 401);
  assert.equal((await c1('PUT', '/api/auth/password', { current: 'senha-antiga-1', next: 'curta' })).status, 400);
  assert.equal((await c1('PUT', '/api/auth/password', { current: 'senha-antiga-1', next: 'senha-nova-22' })).status, 200);
  assert.equal((await c1('GET', '/api/me')).status, 200, 'o aparelho atual continua conectado');
  assert.equal((await c2('GET', '/api/me')).status, 401, 'o outro aparelho sai');
  assert.equal((await client()('POST', '/api/auth/login', { username: email('troca'), password: 'senha-antiga-1' })).status, 401);
  assert.equal((await client()('POST', '/api/auth/login', { username: email('troca'), password: 'senha-nova-22' })).status, 200);
});

test('apagar conta exige senha e remove todos os dados', async () => {
  const c = await newUser('apagar', 'senha-apagar-1');
  await c('PATCH', '/api/state', { notes: { s1_notas_0: 'x' }, checks: { d1: true } });
  assert.equal((await c('DELETE', '/api/account', { password: 'errada-123' })).status, 401);
  assert.equal((await c('DELETE', '/api/account', { password: 'senha-apagar-1' })).status, 200);
  assert.equal((await c('GET', '/api/me')).status, 401);
  assert.equal(await count('SELECT count(*) AS n FROM cj.users WHERE username = $1', [email('apagar')]), 0);
  assert.equal(await count('SELECT count(*) AS n FROM cj.notes x LEFT JOIN cj.users u ON u.id = x.user_id WHERE u.id IS NULL'), 0);
  assert.equal(await count('SELECT count(*) AS n FROM cj.progress x LEFT JOIN cj.users u ON u.id = x.user_id WHERE u.id IS NULL'), 0);
});

test('senhas são guardadas com hash (scrypt), nunca em texto', async () => {
  await newUser('hash', 'minha-senha-secreta');
  const row = (await db.query('SELECT pass FROM cj.users WHERE username = $1', [email('hash')])).rows[0];
  assert.match(row.pass, /^scrypt\$/);
  assert.ok(!row.pass.includes('minha-senha-secreta'));
});

test('o próprio banco recusa um usuário que não seja e-mail nem telefone', async () => {
  await assert.rejects(db.query("INSERT INTO cj.users (username, pass) VALUES ('maria', 'x')"), /users_username_email_ou_telefone/);
});

test('o caractere nulo é removido em vez de causar erro', async () => {
  const c = await newUser('nulo');
  assert.equal((await c('PATCH', '/api/state', { notes: { s1_notas_0: 'a\u0000b' }, profile: { name: 'N\u0000ome' } })).status, 200);
  const st = (await c('GET', '/api/state')).data;
  assert.equal(st.notes.s1_notas_0, 'ab');
  assert.equal(st.profile.name, 'Nome');
});

test('grava muitas chaves de uma vez e muda só o ajuste enviado', async () => {
  const c = await newUser('muitas');
  const checks = Object.fromEntries(Array.from({ length: 364 }, (_, i) => ['d' + (i + 1), true]));
  assert.equal((await c('PATCH', '/api/state', { checks, settings: { fs: 1.3 } })).status, 200);
  assert.equal((await c('PATCH', '/api/state', { settings: { lastRoute: 'semana-2' } })).status, 200);
  const st = (await c('GET', '/api/state')).data;
  assert.equal(Object.keys(st.checks).length, 364);
  assert.deepEqual(st.settings, { fs: 1.3, lastRoute: 'semana-2' });
});

test('sessão vencida é recusada', async () => {
  const c = await newUser('vencida');
  await db.query("UPDATE cj.sessions SET expires_at = now() - interval '1 minute' WHERE user_id = (SELECT id FROM cj.users WHERE username = $1)", [email('vencida')]);
  assert.equal((await c('GET', '/api/state')).status, 401);
});

test('os dados continuam lá depois de reiniciar o banco local', async () => {
  const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'cj-'));
  try {
    const first = await openDb({ dataDir });
    await first.query('INSERT INTO cj.users (username, pass) VALUES ($1, $2)', ['fica@exemplo.com', 'x']);
    await first.close();
    const second = await openDb({ dataDir });
    assert.equal((await second.query('SELECT count(*)::int AS n FROM cj.users')).rows[0].n, 1);
    await second.close();
  } finally {
    fs.rmSync(dataDir, { recursive: true, force: true });
  }
});

test('conexão remota sempre verifica o certificado do servidor', () => {
  const url = 'postgresql://cj_app.ref:s@aws-0-sa-east-1.pooler.supabase.com:5432/postgres?sslmode=require';
  assert.equal(pgConfig(url).ssl, true);
  assert.equal(pgConfig(url).connectionString.includes('sslmode'), false);
  assert.deepEqual(pgConfig(url, '-----BEGIN CERTIFICATE-----\\nabc').ssl, { ca: '-----BEGIN CERTIFICATE-----\nabc' });
  assert.equal(pgConfig('postgresql://a:b@localhost:5432/x').ssl, false);
});

test('bloqueia pedidos de outra origem (CSRF) e que não sejam JSON', async () => {
  const c = await newUser('csrf');
  assert.equal((await c('PATCH', '/api/state', { checks: { d1: true } }, { origin: 'https://site-malicioso.com' })).status, 403);
  const r = await fetch(base + '/api/auth/login', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: 'username=a&password=b' });
  assert.equal(r.status, 415);
});

test('serve o app com cabeçalhos de segurança', async () => {
  const r = await fetch(base + '/');
  assert.equal(r.status, 200);
  assert.match(await r.text(), /Conhecendo Jesus/);
  assert.match(r.headers.get('content-security-policy'), /default-src 'self'/);
  assert.equal(r.headers.get('x-frame-options'), 'DENY');
  const j = await fetch(base + '/data/content.json');
  assert.equal(j.status, 200);
  assert.equal(j.headers.get('cache-control'), 'no-cache', 'quem abre o link precisa receber o conteúdo novo');
  const content = await j.json();
  assert.equal(content.weeks.length, 52);
  const links = content.weeks.flatMap((w) => [w.music.open, w.music.close, ...w.music.week, ...w.videos].map((x) => x.url));
  const youtube = /^https:\/\/www\.youtube\.com\/(watch\?v=[\w-]{11}|results\?search_query=[^&\s]+)$/;
  assert.deepEqual(links.filter((u) => !youtube.test(u)), [], 'louvores e vídeos abrem no YouTube');
});

test('o cadastro limita também as tentativas com e-mail já usado', async () => {
  await newUser('conhecida');
  await db.query('DELETE FROM cj.rate_limits'); // a contagem dos outros testes vem do mesmo endereço
  const limited = await createApp({ db, registerMax: 2 });
  const srv = await new Promise((r) => { const x = limited.listen(0, () => r(x)); });
  const call = (username) => fetch(`http://127.0.0.1:${srv.address().port}/api/auth/register`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ username, password: 'senha-forte-1' }),
  }).then((r) => r.status);
  assert.equal(await call(email('conhecida')), 409);
  assert.equal(await call(email('conhecida')), 409);
  assert.equal(await call(email('conhecida')), 429);
  srv.close(); // o banco é o mesmo dos outros testes: não fecha aqui
});

// ---- recuperação de senha ----
async function newAdmin(name) {
  const c = await newUser(name);
  assert.equal(await setAdmin(db, email(name)), true);
  return c;
}
const login = (c, name, password) => c('POST', '/api/auth/login', { username: email(name), password });

test('usuário comum não acessa a administração, nem sem login', async () => {
  const comum = await newUser('comum');
  await newUser('vitima');
  for (const path of ['/api/admin/find-user', '/api/admin/reset-password']) {
    assert.equal((await comum('POST', path, { username: email('vitima') })).status, 403, path);
    assert.equal((await client()('POST', path, { username: email('vitima') })).status, 401, path);
  }
  assert.equal((await login(client(), 'vitima', 'senha-forte-1')).status, 200, 'a senha continua a mesma');
  assert.equal((await comum('GET', '/api/me')).data.user.isAdmin, false);
});

test('administração valida o pedido e não redefine a própria conta', async () => {
  const admin = await newAdmin('admin1');
  assert.equal((await admin('GET', '/api/me')).data.user.isAdmin, true);
  for (const path of ['/api/admin/find-user', '/api/admin/reset-password']) {
    assert.equal((await admin('POST', path, {})).status, 400, path);
    assert.equal((await admin('POST', path, { username: 'nao é login' })).status, 400, path);
    assert.equal((await admin('POST', path, { username: email('ninguem') })).status, 404, path);
  }
  assert.equal((await admin('POST', '/api/admin/reset-password', { username: email('admin1') })).status, 400);
});

test('senha temporária: desconecta, funciona uma vez e obriga a criar outra', async () => {
  const admin = await newAdmin('admin2');
  const ana = await newUser('esquecida');
  const outro = await newUser('vizinho');
  await ana('PATCH', '/api/state', { notes: { s1_encontro: 'só minha' } });

  const found = await admin('POST', '/api/admin/find-user', { username: email('esquecida') });
  assert.deepEqual(found.data, { username: email('esquecida'), name: 'Teste esquecida' });
  const r = await admin('POST', '/api/admin/reset-password', { username: email('esquecida') });
  assert.equal(r.status, 200);
  assert.match(r.data.password, /^[a-hjkmnp-z2-9]{10}$/);
  assert.equal(JSON.stringify(r.data).includes('só minha'), false);

  assert.equal((await ana('GET', '/api/state')).status, 401, 'aparelhos desconectados');
  assert.equal((await login(client(), 'esquecida', 'senha-forte-1')).status, 401, 'a senha antiga não vale mais');
  assert.equal((await outro('GET', '/api/state')).status, 200, 'os outros usuários não são afetados');

  const temp = client();
  const first = await login(temp, 'esquecida', r.data.password);
  assert.equal(first.status, 200);
  assert.equal(first.data.user.mustChangePassword, true);
  assert.equal((await login(client(), 'esquecida', r.data.password)).status, 401, 'uso único');
  for (const [method, path, body] of [['GET', '/api/state'], ['PATCH', '/api/state', { checks: { d1: true } }], ['DELETE', '/api/account', { password: r.data.password }]]) {
    const blocked = await temp(method, path, body);
    assert.equal(blocked.status, 403, method + path);
    assert.equal(blocked.data.mustChangePassword, true);
  }
  assert.equal((await temp('PUT', '/api/auth/password', { next: 'curta' })).status, 400);
  assert.equal((await temp('PUT', '/api/auth/password', { next: r.data.password })).status, 400, 'não pode repetir a temporária');
  assert.equal((await temp('PUT', '/api/auth/password', { next: 'minha-senha-nova' })).status, 200);
  assert.equal((await temp('GET', '/api/state')).data.notes.s1_encontro, 'só minha');
  assert.equal((await login(client(), 'esquecida', 'minha-senha-nova')).data.user.mustChangePassword, false);
  assert.equal((await temp('PUT', '/api/auth/password', { next: 'outra-senha-qualquer' })).status, 401, 'depois volta a exigir a senha atual');
});

test('senha temporária vencida é recusada', async () => {
  await newUser('atrasado');
  const out = await resetPassword(db, email('atrasado'));
  await db.query("UPDATE cj.users SET temp_password_expires_at = now() - interval '1 minute' WHERE username = $1", [email('atrasado')]);
  assert.equal((await login(client(), 'atrasado', out.password)).status, 401);
  assert.equal(await resetPassword(db, email('ninguem')), null);
});

// ---- limite de tentativas ----
// Sobe outra cópia do servidor sobre o mesmo banco; devolve um cliente de login com endereço de visitante.
async function otherServer(opts) {
  const copy = await createApp({ db, ...opts });
  const srv = await new Promise((r) => { const x = copy.listen(0, () => r(x)); });
  const tryLogin = (name, password, ip) => fetch(`http://127.0.0.1:${srv.address().port}/api/auth/login`, {
    method: 'POST', headers: { 'content-type': 'application/json', ...(ip ? { 'x-forwarded-for': ip } : {}) },
    body: JSON.stringify({ username: email(name), password }),
  }).then((r) => r.status);
  return { tryLogin, close: () => srv.close() };
}

test('o limite vale para todas as cópias do servidor e termina com o tempo', async () => {
  await newUser('insistente', 'senha-certa-1');
  await db.query('DELETE FROM cj.rate_limits');
  const a = await otherServer({ loginMax: 3 }), b = await otherServer({ loginMax: 3 });
  for (const server of [a, b, a]) assert.equal(await server.tryLogin('insistente', 'errada-errada'), 401);
  assert.equal(await b.tryLogin('insistente', 'senha-certa-1'), 429, 'a outra cópia também sabe das tentativas');
  const { rows } = await db.query('SELECT key FROM cj.rate_limits');
  assert.equal(rows.length, 1);
  assert.match(rows[0].key, /^[0-9a-f]{64}$/, 'a tabela não guarda o e-mail nem o endereço');
  await db.query("UPDATE cj.rate_limits SET expires_at = now() - interval '1 second'");
  assert.equal(await a.tryLogin('insistente', 'senha-certa-1'), 200);
  assert.equal((await db.query('SELECT key FROM cj.rate_limits')).rows.length, 0, 'acertar a senha zera a contagem');
  a.close(); b.close();
});

test('tentativas ao mesmo tempo não passam do limite', async () => {
  await newUser('rajada');
  await db.query('DELETE FROM cj.rate_limits');
  const s = await otherServer({ loginMax: 3 });
  const codes = await Promise.all(Array.from({ length: 10 }, () => s.tryLogin('rajada', 'errada-errada')));
  assert.equal(codes.filter((c) => c === 401).length, 3);
  assert.equal(codes.filter((c) => c === 429).length, 7);
  s.close();
});

test('com TRUST_PROXY=1 cada visitante tem a própria contagem', async () => {
  await newUser('visitada', 'senha-certa-1');
  await db.query('DELETE FROM cj.rate_limits');
  const s = await otherServer({ loginMax: 2, trustProxy: '1' }); // texto, como vem do ambiente
  for (let i = 0; i < 2; i++) assert.equal(await s.tryLogin('visitada', 'errada-errada', '203.0.113.7'), 401);
  assert.equal(await s.tryLogin('visitada', 'errada-errada', '203.0.113.7'), 429);
  assert.equal(await s.tryLogin('visitada', 'senha-certa-1', '198.51.100.20'), 200, 'quem vem de outro lugar não fica bloqueado');
  s.close();
});
