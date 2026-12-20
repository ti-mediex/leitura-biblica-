'use strict';
// Testes da API de login e salvamento (node --test).
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { createApp } = require('../server/app');

let server, base, app;

before(async () => {
  app = createApp({ dbPath: ':memory:', loginMax: 5, registerMax: 100 });
  await new Promise((r) => { server = app.listen(0, r); });
  base = `http://127.0.0.1:${server.address().port}`;
});
after(() => { server.close(); app.locals.close(); });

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

async function newUser(username, password = 'senha-forte-1') {
  const c = client();
  const r = await c('POST', '/api/auth/register', { username, password, name: 'Teste ' + username });
  assert.equal(r.status, 201, JSON.stringify(r.data));
  return c;
}

test('cadastro valida usuário e senha', async () => {
  const c = client();
  assert.equal((await c('POST', '/api/auth/register', { username: 'ab', password: 'senha-forte-1' })).status, 400);
  assert.equal((await c('POST', '/api/auth/register', { username: 'Maria Silva', password: 'senha-forte-1' })).status, 400);
  assert.equal((await c('POST', '/api/auth/register', { username: 'maria', password: 'curta' })).status, 400);
});

test('cadastro cria sessão com cookie seguro e devolve o usuário', async () => {
  const c = client();
  const r = await c('POST', '/api/auth/register', { username: 'Joao.Silva', password: 'senha-forte-1', name: 'João', role: 'discipulo' });
  assert.equal(r.status, 201);
  assert.equal(r.data.user.username, 'joao.silva');
  assert.equal(r.data.user.role, 'discipulo');
  assert.match(r.setCookie, /HttpOnly/i);
  assert.match(r.setCookie, /SameSite=Lax/i);
  assert.equal(r.data.user.pass, undefined, 'nunca devolve o hash da senha');
  const me = await c('GET', '/api/me');
  assert.equal(me.status, 200);
  assert.equal(me.data.user.name, 'João');
});

test('usuário repetido é recusado', async () => {
  await newUser('repetido');
  const r = await client()('POST', '/api/auth/register', { username: 'REPETIDO', password: 'outra-senha-1' });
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
  const bad = await c('POST', '/api/auth/login', { username: 'ana', password: 'errada-123' });
  assert.equal(bad.status, 401);
  assert.equal(bad.data.error, 'Usuário ou senha incorretos.');
  const nobody = await c('POST', '/api/auth/login', { username: 'ninguem', password: 'qualquer-1' });
  assert.equal(nobody.data.error, bad.data.error, 'mesma mensagem para usuário inexistente');
  const ok = await c('POST', '/api/auth/login', { username: ' Ana ', password: 'senha-da-ana' });
  assert.equal(ok.status, 200);
  assert.equal((await c('GET', '/api/me')).data.user.username, 'ana');
});

test('muitas tentativas erradas bloqueiam temporariamente', async () => {
  await newUser('bloqueio', 'senha-certa-1');
  const c = client();
  for (let i = 0; i < 5; i++) assert.equal((await c('POST', '/api/auth/login', { username: 'bloqueio', password: 'x' + i + 'errada' })).status, 401);
  const r = await c('POST', '/api/auth/login', { username: 'bloqueio', password: 'senha-certa-1' });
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
  assert.equal((await c2('POST', '/api/auth/login', { username: 'pedro', password: 'senha-do-pedro' })).status, 200);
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
  await c2('POST', '/api/auth/login', { username: 'troca', password: 'senha-antiga-1' });
  assert.equal((await c1('PUT', '/api/auth/password', { current: 'errada-000', next: 'senha-nova-22' })).status, 401);
  assert.equal((await c1('PUT', '/api/auth/password', { current: 'senha-antiga-1', next: 'curta' })).status, 400);
  assert.equal((await c1('PUT', '/api/auth/password', { current: 'senha-antiga-1', next: 'senha-nova-22' })).status, 200);
  assert.equal((await c1('GET', '/api/me')).status, 200, 'o aparelho atual continua conectado');
  assert.equal((await c2('GET', '/api/me')).status, 401, 'o outro aparelho sai');
  assert.equal((await client()('POST', '/api/auth/login', { username: 'troca', password: 'senha-antiga-1' })).status, 401);
  assert.equal((await client()('POST', '/api/auth/login', { username: 'troca', password: 'senha-nova-22' })).status, 200);
});

test('apagar conta exige senha e remove todos os dados', async () => {
  const c = await newUser('apagar', 'senha-apagar-1');
  await c('PATCH', '/api/state', { notes: { s1_notas_0: 'x' }, checks: { d1: true } });
  assert.equal((await c('DELETE', '/api/account', { password: 'errada-123' })).status, 401);
  assert.equal((await c('DELETE', '/api/account', { password: 'senha-apagar-1' })).status, 200);
  assert.equal((await c('GET', '/api/me')).status, 401);
  const db = app.locals.db;
  assert.equal(db.prepare("SELECT COUNT(*) n FROM users WHERE username='apagar'").get().n, 0);
  assert.equal(db.prepare('SELECT COUNT(*) n FROM notes n LEFT JOIN users u ON u.id=n.user_id WHERE u.id IS NULL').get().n, 0);
  assert.equal(db.prepare('SELECT COUNT(*) n FROM progress p LEFT JOIN users u ON u.id=p.user_id WHERE u.id IS NULL').get().n, 0);
});

test('senhas são guardadas com hash (scrypt), nunca em texto', async () => {
  await newUser('hash', 'minha-senha-secreta');
  const row = app.locals.db.prepare("SELECT pass FROM users WHERE username='hash'").get();
  assert.match(row.pass, /^scrypt\$/);
  assert.ok(!row.pass.includes('minha-senha-secreta'));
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
  const content = await j.json();
  assert.equal(content.weeks.length, 52);
});
