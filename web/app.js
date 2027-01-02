{
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const rich = s => esc(s).replace(/&lt;(\/?)(b|i|u)&gt;/g, "<$1$2>").replace(/&lt;br\/?&gt;/g, "<br>");
// ---------------------------------------------------------------- conta e sincronização
// Cada pessoa entra com usuário e senha. Leituras, encontros, anotações e a etapa em andamento
// ficam salvos na conta (servidor). O aparelho guarda uma cópia e uma fila de alterações para
// continuar funcionando sem internet; a fila é enviada assim que a conexão voltar.
const OLD_KEY = "cj52:v1";                       // dados da versão sem conta (protótipo)
const blank = () => ({checks:{}, notes:{}, profile:{name:"", role:"casal"}, settings:{fs:1}});
let C = null, USER = null, OFFLINE = false, S = blank();
const ls = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  del(k) { try { localStorage.removeItem(k); } catch (e) {} },
};
const cacheKey = () => "cj52:cache:" + USER.username, pendKey = () => "cj52:pending:" + USER.username;
const emptyPend = () => ({checks:{}, notes:{}, profile:null, settings:null});
const pendEmpty = p => !Object.keys(p.checks).length && !Object.keys(p.notes).length && !p.profile && !p.settings;
const mergePend = (a, b) => ({checks: {...a.checks, ...b.checks}, notes: {...a.notes, ...b.notes},
  profile: a.profile || b.profile ? {...a.profile, ...b.profile} : null, settings: a.settings || b.settings ? {...a.settings, ...b.settings} : null});
let PEND = emptyPend(), flushTimer = null, flushing = false, lastNote = null;

async function api(method, url, body) {
  const r = await fetch("/api" + url, {method, credentials: "same-origin", headers: body ? {"Content-Type": "application/json"} : {}, body: body ? JSON.stringify(body) : undefined});
  let data = {}; try { data = await r.json(); } catch (e) {}
  if (!r.ok) { const err = new Error(data.error || "Erro " + r.status); err.status = r.status; err.mustChange = !!data.mustChangePassword; throw err; }
  return data;
}

function setStatus(kind, msg) {
  const txt = {ok: "✓ Salvo na sua conta", saving: "Salvando…", offline: "Sem conexão: salvo no aparelho", error: msg || "Não foi possível salvar"}[kind] || "";
  const short = {ok: "✓", saving: "…", offline: "⚠ Sem rede", error: "⚠ Não salvo"}[kind] || "";
  const el = $("#sync"); if (el) { el.innerHTML = USER && txt ? `<span class="full">${esc(txt)}</span><span class="short" aria-hidden="true">${short}</span>` : ""; el.dataset.kind = kind; }
  if (lastNote) { const sv = document.getElementById("sv-" + lastNote); if (sv) sv.textContent = txt; }
}

function queue(part) {
  if (!USER) return;
  PEND = mergePend(PEND, {checks: part.checks || {}, notes: part.notes || {}, profile: part.profile || null, settings: part.settings || null});
  ls.set(pendKey(), PEND); ls.set(cacheKey(), S);
  setStatus("saving");
  clearTimeout(flushTimer); flushTimer = setTimeout(flush, 700);
}

async function flush() {
  if (flushing || !USER || pendEmpty(PEND)) { if (USER && pendEmpty(PEND) && !flushing) setStatus("ok"); return; }
  const body = PEND; PEND = emptyPend(); flushing = true;
  const send = {}; for (const k of ["checks", "notes", "profile", "settings"]) if (body[k] && (typeof body[k] !== "object" || Object.keys(body[k]).length)) send[k] = body[k];
  try {
    await api("PATCH", "/state", send);
    OFFLINE = false; ls.set(pendKey(), PEND); setStatus(pendEmpty(PEND) ? "ok" : "saving");
  } catch (e) {
    if (e.mustChange) { PEND = mergePend(body, PEND); ls.set(pendKey(), PEND); showNewPassword(USER); }
    else if (e.status && e.status >= 400 && e.status < 500 && e.status !== 401 && e.status !== 429) { setStatus("error", e.message); }
    else { if (e.status === 401) commitTyping(); PEND = mergePend(body, PEND); ls.set(pendKey(), PEND); OFFLINE = !e.status; setStatus(e.status === 401 ? "error" : "offline", e.status === 401 ? "Entre novamente para salvar" : ""); if (e.status === 401) { USER = null; showAuth("Sua sessão terminou. Entre novamente: suas alterações deste aparelho serão enviadas."); } }
  } finally {
    flushing = false;
    if (!pendEmpty(PEND) && USER) { clearTimeout(flushTimer); flushTimer = setTimeout(flush, OFFLINE ? 20000 : 700); }
  }
}
addEventListener("online", () => flush());
addEventListener("pagehide", () => { if (USER && !pendEmpty(PEND)) ls.set(pendKey(), PEND); });

const applyFs = () => document.documentElement.style.setProperty("--fs", S.settings.fs || 1);

async function startSession(user) {
  if (user.mustChangePassword) return showNewPassword(user);
  USER = user; AUTH_MODE = "login";
  ls.set("cj52:lastUser", user);
  const pend = ls.get(pendKey()); PEND = pend ? mergePend(emptyPend(), pend) : emptyPend();
  try {
    const st = await api("GET", "/state");
    S = {checks: st.checks, notes: st.notes, profile: st.profile, settings: {fs: 1, ...st.settings}};
    OFFLINE = false;
  } catch (e) {
    if (e.status === 401) { USER = null; return showAuth(); }
    if (e.mustChange) return showNewPassword(user);
    S = ls.get(cacheKey()) || blank(); OFFLINE = true;
  }
  // reaplica alterações que ainda não tinham chegado ao servidor
  Object.assign(S.checks, PEND.checks); Object.assign(S.notes, PEND.notes);
  if (PEND.profile) Object.assign(S.profile, PEND.profile); if (PEND.settings) Object.assign(S.settings, PEND.settings);
  ls.set(cacheKey(), S); applyFs(); IDX = null;
  document.body.classList.remove("auth"); resetSair(); $("#sair").hidden = false;
  CUR = (location.hash || "").slice(1) || "hoje"; if (CUR === "entrar") CUR = "hoje";
  render(); setStatus(OFFLINE ? "offline" : "ok");
  if (!S.settings.start && !OFFLINE && CUR !== "plano") openPlanPopup();
  if (!pendEmpty(PEND)) flush();
}

function oldLocalData() {
  if (ls.get("cj52:v1:handled")) return null;
  const d = ls.get(OLD_KEY); if (!d) return null;
  const n = Object.values(d.notes || {}).filter(v => v && String(v).trim()).length, c = Object.values(d.checks || {}).filter(Boolean).length;
  return n + c ? {d, n, c} : null;
}

// ---------------------------------------------------------------- tela de entrada
let AUTH_MODE = "login";
function showAuth(msg) {
  document.body.classList.add("auth"); resetSair(); closePopup(); $("#sair").hidden = true;
  const reg = AUTH_MODE === "register";
  const last = ls.get("cj52:lastUser");
  $("#app").innerHTML = `<div class="authwrap">
    <p class="kicker">52 semanas a dois</p><h1>Conhecendo Jesus</h1>
    <p class="sub">${reg ? "Crie sua conta. Cada pessoa tem a sua: assim suas leituras e anotações ficam guardadas e aparecem em qualquer aparelho." : "Entre com seu e-mail ou telefone e sua senha para continuar de onde parou."}</p>
    <div class="tabs" role="tablist"><button type="button" data-auth="login" class="${reg ? "" : "on"}">Entrar</button><button type="button" data-auth="register" class="${reg ? "on" : ""}">Criar conta</button></div>
    ${msg ? `<p class="note" role="status">${esc(msg)}</p>` : ""}
    <form id="authform" class="card" novalidate>
      ${reg ? `<label class="lbl" for="a-name">Seu nome</label><input type="text" id="a-name" autocomplete="name" maxlength="60" required>` : ""}
      <label class="lbl" for="a-user">E-mail ou telefone</label>
      <input type="text" id="a-user" autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false" maxlength="254" required value="${!reg && last ? esc(last.username) : ""}">
      ${reg ? `<p class="hint">Exemplo: nome@email.com ou (11) 98765-4321. Telefone sempre com DDD; de fora do Brasil, comece com + e o código do país.</p>` : ""}
      <label class="lbl" for="a-pass">Senha</label>
      <input type="password" id="a-pass" autocomplete="${reg ? "new-password" : "current-password"}" required>
      ${reg ? `<p class="hint">Pelo menos 8 caracteres.</p><label class="lbl" for="a-pass2">Repita a senha</label><input type="password" id="a-pass2" autocomplete="new-password" required>
      <label class="lbl" for="a-role">Como você vai usar</label><select id="a-role">${ROLE_OPTS.map(([v, l]) => `<option value="${v}">${l}</option>`).join("")}</select>` : ""}
      <label class="check"><input type="checkbox" id="a-show"> Mostrar senha</label>
      <p class="err" id="autherr" role="alert"></p>
      <button type="submit" class="pri wide" id="a-go">${reg ? "Criar conta e começar" : "Entrar"}</button>
    </form>
    <p class="hint">Esqueceu a senha? Peça uma senha temporária a quem administra o app. Entre com ela e crie a sua senha nova.</p></div>`;
  $("#back").hidden = true;
}
// Depois de entrar com a senha temporária: só segue quem criar a própria senha.
let FIRST_USER = null;
function showNewPassword(user) {
  FIRST_USER = user; USER = null; clearTimeout(flushTimer);
  document.body.classList.add("auth"); resetSair(); closePopup(); $("#sair").hidden = true; $("#back").hidden = true;
  $("#app").innerHTML = `<div class="authwrap">
    <p class="kicker">Quase lá</p><h1>Crie sua senha nova</h1>
    <p class="sub">Você entrou com uma senha temporária. Escolha agora uma senha só sua.</p>
    <form id="newpassform" class="card" novalidate>
      <input type="text" autocomplete="username" value="${esc(user.username)}" hidden>
      <label class="lbl" for="n-pass">Senha nova</label><input type="password" id="n-pass" autocomplete="new-password" required>
      <p class="hint">Pelo menos 8 caracteres.</p>
      <label class="lbl" for="n-pass2">Repita a senha nova</label><input type="password" id="n-pass2" autocomplete="new-password" required>
      <label class="check"><input type="checkbox" id="a-show"> Mostrar senha</label>
      <p class="err" id="autherr" role="alert"></p>
      <button type="submit" class="pri wide" id="a-go">Salvar e continuar</button>
    </form>
    <p><button type="button" id="np-cancel">Sair</button></p></div>`;
  window.scrollTo(0, 0);
}
async function submitNewPassword() {
  const err = $("#autherr"), btn = $("#a-go"), next = $("#n-pass").value;
  err.textContent = "";
  if (next.length < 8) return void (err.textContent = "A senha precisa ter pelo menos 8 caracteres.");
  if (next !== $("#n-pass2").value) return void (err.textContent = "As duas senhas não são iguais.");
  btn.disabled = true; btn.textContent = "Aguarde…";
  try {
    await api("PUT", "/auth/password", {next});
    await startSession({...FIRST_USER, mustChangePassword: false});
  } catch (e) {
    if (e.status === 401) return showAuth("Sua sessão terminou. Peça outra senha temporária.");
    err.textContent = e.status ? e.message : "Sem conexão. Tente de novo.";
    btn.disabled = false; btn.textContent = "Salvar e continuar";
  }
}
async function cancelNewPassword() {
  try { await api("POST", "/auth/logout", {}); } catch (e) {}
  showAuth("Você saiu. A senha temporária já foi usada: peça outra para entrar.");
}
// Mostra o telefone do jeito que a pessoa escreve; e-mail fica como está.
const showLogin = u => u.replace(/^\+55(\d{2})(\d{4,5})(\d{4})$/, "($1) $2-$3");
const ROLE_OPTS = [["casal", "Em casal"], ["discipulador", "Como discipulador(a)"], ["discipulo", "Como discípulo(a)"], ["sozinho", "Sozinho(a)"]];

async function submitAuth() {
  const reg = AUTH_MODE === "register", err = $("#autherr"), btn = $("#a-go");
  const username = $("#a-user").value.trim(), password = $("#a-pass").value;
  err.textContent = "";
  if (!username || !password) { err.textContent = "Preencha o e-mail ou telefone e a senha."; return; }
  if (reg) {
    if (password.length < 8) { err.textContent = "A senha precisa ter pelo menos 8 caracteres."; return; }
    if (password !== $("#a-pass2").value) { err.textContent = "As duas senhas não são iguais."; return; }
  }
  btn.disabled = true; btn.textContent = "Aguarde…";
  try {
    const r = reg ? await api("POST", "/auth/register", {username, password, name: $("#a-name").value.trim(), role: $("#a-role").value})
                  : await api("POST", "/auth/login", {username, password});
    await startSession(r.user);
  } catch (e) {
    err.textContent = e.status ? e.message : "Sem conexão com o servidor. Verifique a internet e tente de novo.";
    btn.disabled = false; btn.textContent = reg ? "Criar conta e começar" : "Entrar";
  }
}

// "Sair" no topo: o primeiro toque pede confirmação, para ninguém sair sem querer.
let sairTimer = null;
function resetSair() {
  clearTimeout(sairTimer);
  const b = $("#sair"); b.textContent = "Sair"; delete b.dataset.sure; delete b.dataset.force;
}
async function sair() {
  const b = $("#sair");
  if (!b.dataset.sure) { b.dataset.sure = "1"; b.textContent = "Confirmar"; sairTimer = setTimeout(resetSair, 5000); return; }
  clearTimeout(sairTimer);
  if (!b.dataset.force) {
    b.disabled = true;
    commitTyping();
    while (flushing) await new Promise(ok => setTimeout(ok, 100));
    await flush();
    b.disabled = false;
    if (!USER) return;                                   // a sessão acabou durante o envio
    if (!pendEmpty(PEND)) {
      b.dataset.force = "1"; b.textContent = "Sair assim mesmo"; sairTimer = setTimeout(resetSair, 10000);
      showError("Há alterações ainda não enviadas. Se sair agora, elas serão perdidas."); window.scrollTo(0, 0); return;
    }
  }
  await logout();
}
async function logout() {
  try { await api("POST", "/auth/logout", {}); } catch (e) {}
  ls.del(cacheKey()); ls.del(pendKey());
  USER = null; S = blank(); PEND = emptyPend(); IDX = null; STACK.length = 0; applyFs();
  try { history.replaceState(null, "", "#entrar"); } catch (e) {}
  AUTH_MODE = "login"; showAuth("Você saiu da sua conta.");
}

const pad = n => String(n).padStart(2, "0");
const WD = ["dom","seg","ter","qua","qui","sex","sáb"], MES = ["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"];
const parseD = x => { if (x instanceof Date) return x; const [y,m,d] = x.split("-").map(Number); return new Date(y, m-1, d); };
const addDays = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
const isoLocal = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
const fmt = iso => { const d = parseD(iso); return `${WD[d.getDay()]} ${pad(d.getDate())}/${pad(d.getMonth()+1)}`; };
const fmtLong = iso => { const d = parseD(iso); return `${d.getDate()} ${MES[d.getMonth()]} ${d.getFullYear()}`; };
const today = () => { const t = new Date(); return new Date(t.getFullYear(), t.getMonth(), t.getDate()); };
// ---------------------------------------------------------------- plano de cada pessoa
// Tudo é calculado a partir do dia de início escolhido; o dia da semana dele é o dia do encontro.
const DIAS = ["domingo", "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado"];
const READ_OPTS = [["completo", "Estudo e Novo Testamento"], ["estudo", "Só o estudo do dia"], ["encontro", "Só o encontro da semana"]];
const startDate = () => parseD(S.settings.start || C.meta.start);
const reading = () => S.settings.reading || "completo";
const dateOfDay = k => addDays(startDate(), k - 1);
const weekStart = n => addDays(startDate(), 7 * (n - 1)), weekEnd = n => addDays(startDate(), 7 * n - 1), meetingDate = n => addDays(startDate(), 7 * n);
const dayIndex = () => Math.round((today() - startDate()) / 864e5) + 1;
// A semana do próximo encontro; no próprio dia do encontro, ainda é a que termina hoje.
const meetingWeek = () => Math.max(1, Math.ceil((Math.min(Math.max(dayIndex(), 1), 364) - 1) / 7));

const verses = vs => { let last = null; return vs.map(([c,v,t]) => { const ch = c !== last && (v === 1 || last !== null) ? `<span class="ch">${c}</span>` : ""; last = c; return `${ch}<sup>${v}</sup>${esc(t)} `; }).join(""); };
const link = (ref, url) => url ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(ref)}</a>` : esc(ref);
// ▶ abre o vídeo certo no YouTube; ⌕ abre uma busca (quando não há um vídeo conferido).
const isSearch = url => url.includes("/results?");
const ytIcon = url => isSearch(url) ? "⌕" : "▶";
const song = (s, label) => `<a class="chip sp" href="${esc(s.url)}" target="_blank" rel="noopener">${ytIcon(s.url)} ${label ? esc(label)+": " : ""}${esc(s.title)}${s.artist ? " — " + esc(s.artist) : s.kind === "hino" ? " (hino)" : ""}</a>`;
const box = (cls, title, html) => `<div class="box ${cls}"><h4>${esc(title)}</h4>${html}</div>`;
const note = (id, label, rows=4) => `<label class="lbl" for="n-${id}">${esc(label)}</label><textarea id="n-${id}" data-note="${id}" rows="${rows}" placeholder="Escreva aqui…">${esc(S.notes[id] || "")}</textarea><div class="saved" id="sv-${id}"></div>`;
const chk = (id, label) => `<label class="check"><input type="checkbox" data-chk="${id}" ${S.checks[id] ? "checked" : ""}> ${esc(label)}</label>`;
const weekProg = w => {
  if (reading() === "encontro") return S.checks["enc" + w.n] ? 100 : 0;
  const nt = reading() === "completo"; let n = 0;
  w.days.forEach(d => { if (S.checks["d" + d.dayOfYear]) n++; if (nt && S.checks["nt" + d.dayOfYear]) n++; });
  return Math.round(n / (nt ? 14 : 7) * 100);
};
const totalDone = () => Object.keys(S.checks).filter(k => /^d\d+$/.test(k) && S.checks[k]).length;
const ntDone = () => Object.keys(S.checks).filter(k => /^nt\d+$/.test(k) && S.checks[k]).length;
const encDone = () => Object.keys(S.checks).filter(k => /^enc\d+$/.test(k) && S.checks[k]).length;
const figure = f => { const F = C.figures[f]; return F ? `<figure><img loading="lazy" src="${esc(F.file)}" alt="${esc(F.title)}"><figcaption>${esc(F.caption || F.title)}</figcaption></figure>` : ""; };

// ---------------------------------------------------------------- views
function viewHoje() {
  let i = dayIndex(); const before = i < 1, after = i > 364; i = Math.min(Math.max(i, 1), 364);
  const mode = reading(), mw = meetingWeek(), meetingToday = !before && !after && dayIndex() === 7 * mw + 1;
  const wn = Math.ceil(i / 7), d = C.weeks[wn - 1].days[(i - 1) % 7], w = C.weeks[(mode === "encontro" ? mw : wn) - 1];
  const pct = Math.round(mode === "encontro" ? encDone() / 52 * 100 : totalDone() / 364 * 100);
  const done = mode === "encontro" ? `${encDone()} de 52 encontros realizados` : `${totalDone()} de 364 leituras do tema` + (mode === "completo" ? ` · ${ntDone()} de 364 do Novo Testamento` : "");
  const old = oldLocalData(), last = S.settings.lastRoute;
  const first = (S.profile.name || "").split(" ")[0];
  return `<p class="kicker">${first ? "Olá, " + esc(first) + " · " : ""}${before ? "O plano começa em " + fmtLong(startDate()) : after ? "Plano concluído: louvado seja Deus!" : "Hoje · dia " + i + " de 364"}</p>
  ${S.settings.start ? "" : `<div class="box y"><h4>Seu plano de estudos</h4><p>Quando quiser, escolha o dia de começar e o dia do encontro.</p><div class="row"><button class="pri" id="pl-open">Montar meu plano</button></div></div>`}
  ${old ? `<div class="box y"><h4>Anotações deste aparelho</h4><p>Encontramos ${old.n} anotação(ões) e ${old.c} leitura(s) marcadas neste aparelho antes de você criar a conta. Quer levar tudo para a sua conta? Nada do que já está na conta será apagado.</p><div class="row"><button class="pri" id="imp-yes">Importar para minha conta</button><button id="imp-no">Agora não</button></div></div>` : ""}
  ${last && last !== "hoje" && routeLabel(last) ? `<a class="card cont" href="#${esc(last)}"><span class="kicker">Continuar de onde parei</span><strong>${esc(routeLabel(last))}</strong><span class="hint">${S.settings.lastAt ? "Última visita: " + new Date(S.settings.lastAt).toLocaleString("pt-BR", {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"}) : ""}</span></a>` : ""}
  <div class="hero"><div class="card">
    ${mode === "encontro" ? `<p class="kicker">Semana ${w.n}</p><h1>${esc(w.title)}</h1>
    <p class="sub">${esc(w.subtitle)}</p>
    <div class="row"><a href="#semana-${w.n}-encontro"><button class="pri">Preparar o encontro</button></a><a href="#semana-${w.n}"><button>Estudo da semana</button></a></div>`
    : `<p class="kicker">Semana ${w.n} · ${esc(w.title)}</p><h1>${esc(d.theme.title)}</h1>
    <p class="sub">${fmt(dateOfDay(i))} · ${esc(d.theme.ref)}${mode === "completo" ? " e " + esc(d.nt.ref) : ""}</p>
    <div class="row"><a href="#semana-${w.n}-dia-${d.index}"><button class="pri">Ler as leituras de hoje</button></a><a href="#semana-${w.n}"><button>Estudo da semana</button></a></div>`}
    ${box("n", "Versículo da semana", `<p class="verse">“${esc(w.keyVerse.text)}”</p><p class="ref">${esc(w.keyVerse.ref)}</p>`)}
  </div><div class="card">
    <p class="kicker">Seu caminho</p><div class="big">${pct}%</div><p>${done}</p>
    <div class="bar"><i style="width:${pct}%"></i></div>
    <p style="margin-top:14px"><b>${meetingToday ? "O encontro é hoje:" : "Próximo encontro:"}</b> ${DIAS[startDate().getDay()]}, ${fmtLong(meetingDate(mw))}</p>
    <div class="row"><a href="#semana-${mw}-encontro"><button>${meetingToday ? "Abrir o encontro de hoje" : "Preparar o encontro"}</button></a></div>
    ${box("g", "Louvor da semana", w.music.week.map(s => song(s)).join(""))}
  </div></div>
  ${box("o", "Para quem está começando", `<p>${rich(w.beginner)}</p>`)}`;
}

function viewSemanas() {
  return `<h1>As 52 semanas</h1><p class="sub">Toque em uma semana para abrir. A barra mostra ${reading() === "encontro" ? "os encontros realizados" : "as leituras marcadas"}.</p>` +
    C.units.map(u => `<h2>Unidade ${u.n} · ${esc(u.title)}</h2><p>${esc(u.description)}</p><div class="grid">` +
      C.weeks.filter(w => w.unit === u.n).map(w => `<a class="wk" href="#semana-${w.n}"><small>Semana ${w.n} · ${fmt(weekStart(w.n))} a ${fmt(weekEnd(w.n))}</small><strong>${esc(w.title)}</strong><span>${esc(w.subtitle)}</span><div class="bar"><i style="width:${weekProg(w)}%"></i></div></a>`).join("") + `</div>`).join("");
}

function weekHead(w, tab) {
  const tabs = [["", "Estudo"], ["dias", "Leituras"], ["encontro", "Encontro"], ["notas", "Anotações"]];
  return `<p class="kicker">Semana ${w.n} · Unidade ${w.unit}: ${esc(C.units[w.unit-1].title)}</p><h1>${esc(w.title)}</h1><p class="sub">${esc(w.subtitle)} · leituras ${fmt(weekStart(w.n))} a ${fmt(weekEnd(w.n))} · encontro ${fmtLong(meetingDate(w.n))}</p>
  <div class="tabs sect">${tabs.map(([k, l]) => `<a href="#semana-${w.n}${k ? "-" + k : ""}"><button class="${tab === k ? "on" : ""}">${l}</button></a>`).join("")}</div>
  <div class="row pager" style="justify-content:space-between">${w.n > 1 ? `<a href="#semana-${w.n-1}${tab ? "-" + tab : ""}">‹ Semana ${w.n-1}</a>` : "<span></span>"}${w.n < 52 ? `<a href="#semana-${w.n+1}${tab ? "-" + tab : ""}">Semana ${w.n+1} ›</a>` : ""}</div>`;
}

function viewEstudo(w) {
  const t = w.table ? `<h2>${esc(w.table.title)}</h2><div class="scroll"><table class="stack"><thead><tr>${w.table.header.map(h => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${w.table.rows.map(r => `<tr>${r.map((c, i) => `<td data-label="${esc(w.table.header[i])}">${rich(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` : "";
  const conn = w.connections.map(c => `<div class="card"><p><b>${link(c.ot, c.otUrl)}</b> → <b>${link(c.nt, c.ntUrl)}</b></p><p>${rich(c.note)}</p>
    ${[...c.otText, ...c.ntText].map(x => `<p class="scr" style="column-width:auto;font-size:.95em"><b>${esc(x.ref)}</b> ${verses(x.v)}${x.cut ? "[…]" : ""}</p>`).join("")}</div>`).join("");
  return weekHead(w, "") +
  box("y", "Versículo para memorizar", `<p class="verse mem" id="mem">“${esc(w.keyVerse.text)}”</p><p class="ref">${link(w.keyVerse.ref, w.keyVerse.url)}</p><div class="row" style="justify-content:center"><button id="memb">Treinar memorização</button></div>`) +
  box("g", "Louvor da semana", `<p>Para ouvir durante a semana:</p>${w.music.week.map(s => song(s)).join("")}<p>No encontro: abram com ${song(w.music.open)} e encerrem com ${song(w.music.close)}</p>`) +
  box("r", "Para assistir", w.videos.map(v => `<a class="chip yt" href="${esc(v.url)}" target="_blank" rel="noopener">${ytIcon(v.url)} ${esc(v.channel)}: ${esc(v.query.replace(v.channel, "").trim())}</a>`).join("") + (w.videos.some(v => isSearch(v.url)) ? `<p style="font-size:.85em;color:var(--mut)">Os itens com ⌕ abrem uma busca no YouTube: escolha o vídeo do canal indicado.</p>` : "")) +
  box("o", "Para quem está começando", `<p>${rich(w.beginner)}</p>`) +
  `<h2>Para começar</h2>${w.intro.map(p => `<p>${rich(p)}</p>`).join("")}` +
  box("p", "Vozes da Igreja", `<p class="verse" style="text-align:left">“${esc(w.quote.text)}”</p><p class="ui" style="font-size:.8125rem;color:var(--mut)">${esc(w.quote.author)}</p><p>${esc(w.quote.note)}</p>`) +
  (w.box ? box("w", w.box.title, `<p>${rich(w.box.text)}</p>`) : "") +
  box("", "Palavras para entender", w.terms.map(t => `<p><b>${esc(t.term)}:</b> ${rich(t.def)}</p>`).join("")) +
  box("y", "Uma ilustração do dia a dia", `<p>${rich(w.illustration)}</p>`) +
  w.figures.map(figure).join("") + t +
  (w.deeper.length ? box("n", "Para aprofundar (doutrina reformada)", w.deeper.map(p => `<p>${rich(p)}</p>`).join("")) : "") +
  (w.history ? box("p", "Da história da Igreja", `<p><b>${esc(w.history.title)}</b></p><p>${rich(w.history.text)}</p>`) : "") +
  `<h2>Conexões Antigo ↔ Novo Testamento</h2>${conn}` +
  `<div class="row"><a href="#semana-${w.n}-dias"><button class="pri">Ir para as leituras diárias</button></a></div>`;
}

function viewDia(w, d) {
  const k = d.dayOfYear;
  return `<div class="day"><p class="kicker">Dia ${d.index} · ${fmt(dateOfDay(k))} · dia ${k} de 364</p>
  <h3>Leitura do tema · ${link(d.theme.ref, d.theme.url)} — <i>${esc(d.theme.title)}</i></h3>
  <div class="scr">${verses(d.theme.verses)}</div>
  ${box("y", "Para entender o texto", `<p>${esc(d.theme.commentary)}</p>`)}
  <p style="color:var(--olive);font-weight:600">Para meditar: ${esc(d.theme.question)}</p>
  ${note(`s${w.n}_d${d.index}_meditacao`, "Minha resposta", 3)}
  ${chk("d" + k, "Concluí a leitura do tema")}
  ${ntBlock(w, d)}</div>`;
}
// No plano "completo" a leitura do Novo Testamento fica aberta; nos outros, fica recolhida (nada é retirado).
function ntBlock(w, d) {
  const k = d.dayOfYear;
  const body = `<div class="scr">${verses(d.nt.verses)}</div>
  ${note(`s${w.n}_d${d.index}_nt`, "Um versículo ou frase que marcou você hoje", 2)}
  ${chk("nt" + k, "Concluí a leitura do Novo Testamento")}`;
  return reading() === "completo" ? `<h3 style="color:var(--wine)">Novo Testamento em um ano · ${link(d.nt.ref, d.nt.url)}</h3>${body}`
    : `<details class="card"><summary>Novo Testamento (opcional) · ${esc(d.nt.ref)}</summary><p>${link(d.nt.ref, d.nt.url)}</p>${body}</details>`;
}

function viewDias(w, only) {
  const list = only ? [w.days[only - 1]] : w.days;
  return weekHead(w, "dias") + `<div class="tabs days">${w.days.map(d => `<a href="#semana-${w.n}-dia-${d.index}"><button class="${only === d.index ? "on" : ""}">${fmt(dateOfDay(d.dayOfYear))}</button></a>`).join("")}<a href="#semana-${w.n}-dias"><button class="${!only ? "on" : ""}">Todos</button></a></div>` + list.map(d => viewDia(w, d)).join("");
}

function viewEncontro(w) {
  return weekHead(w, "encontro") +
  box("g", "Louvor no encontro", `<p><b>Antes de começar</b> (logo depois da conversa de chegada): ${song(w.music.open)}</p><p><b>Para encerrar</b> (depois da oração): ${song(w.music.close)}</p>`) +
  `<h2>Roteiro (cerca de 1h20)</h2><div class="scroll"><table class="stack"><thead><tr><th>Tempo</th><th>Momento</th><th>Como fazer</th></tr></thead><tbody>${C.front.meetingScript.map(r => `<tr>${r.map((c, i) => `<td data-label="${["Tempo", "Momento", "Como fazer"][i]}">${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` +
  box("o", "O que Jesus faria?", `<p><b>Situação:</b> ${rich(w.jesus.situation)}</p><p>${rich(w.jesus.response)}</p>`) +
  box("n", "Doutrina em uma frase", `<p><b>${rich(w.doctrine)}</b></p>`) +
  box("n", `Breve Catecismo · pergunta ${w.catechism.n}`, `<p><b>${esc(w.catechism.q)}</b></p><p><i>${esc(w.catechism.a)}</i></p>`) +
  (w.hardQuestion ? box("", "Uma pergunta difícil que alguém pode fazer", `<p><b>“${rich(w.hardQuestion.q)}”</b></p><p>${rich(w.hardQuestion.a)}</p>`) : "") +
  `<h2>Perguntas para a conversa</h2><ol>${w.questions.map(q => `<li>${rich(q)}</li>`).join("")}</ol>` +
  box("w", "Para conversar a dois", `<p>${rich(w.couple.talk)}</p>`) +
  box("y", "Exercício prático (10 a 15 minutos)", `<p>${rich(w.couple.exercise)}</p>`) +
  box("o", "Desafio para os próximos dias", `<p>${rich(w.challenge)}</p>`) +
  `<h2>Oração (um modelo, não uma fórmula)</h2><p><i>${rich(w.prayer)}</i></p>` +
  note(`s${w.n}_encontro`, "Anotações do encontro (o que combinamos, o que cada um compartilhou)", 5) +
  chk("enc" + w.n, "Encontro realizado");
}

function viewNotas(w) {
  return weekHead(w, "notas") + `<p class="sub">Suas anotações ficam salvas na sua conta e aparecem em qualquer aparelho em que você entrar. Só você as vê.</p>` +
  note(`s${w.n}_notas_0`, "O que Deus me ensinou nesta semana", 6) + note(`s${w.n}_notas_1`, "Minhas dúvidas (para o encontro ou para o pastor)", 5) +
  note(`s${w.n}_notas_2`, "Ressalvas, discordâncias e o que quero aprofundar", 4) + note(`s${w.n}_notas_3`, "Pedidos e respostas de oração", 5);
}

function viewNT() {
  const i = dayIndex();
  return `<h1>Novo Testamento em 364 dias</h1><p class="sub">${ntDone()} de 364 leituras concluídas. Os Evangelhos vêm primeiro; o texto completo de cada dia está na leitura da semana.</p>` +
    Array.from({length: 52}, (_, k) => `<div class="card"><p class="kicker">Semana ${k+1} · ${esc(C.weeks[k].title)}</p>` +
      C.ntPlan.slice(k*7, k*7+7).map(p => `<div class="row" style="justify-content:space-between;border-bottom:1px solid var(--line)">${chk("nt" + p.day, `${fmt(dateOfDay(p.day))} · ${p.ref}${p.day === i ? "  (hoje)" : ""}`)}<a class="ler" href="#semana-${k+1}-dia-${(p.day-1)%7+1}">ler</a></div>`).join("") + `</div>`).join("");
}

// Descreve uma etapa (rota) para o cartão "Continuar de onde parei".
function routeLabel(r) {
  let m;
  if ((m = r.match(/^semana-(\d+)(?:-(dias|encontro|notas|dia-(\d)))?$/)) && C.weeks[m[1] - 1]) {
    const w = C.weeks[m[1] - 1];
    const part = !m[2] ? "Estudo" : m[2] === "dias" ? "Leituras" : m[2] === "encontro" ? "Encontro" : m[2] === "notas" ? "Anotações" : `Dia ${m[3]}: ${w.days[m[3] - 1].theme.ref}`;
    return `Semana ${w.n} · ${w.title} · ${part}`;
  }
  if ((m = r.match(/^apx-([a-z-]+)$/)) && APX[m[1]]) return APX[m[1]][0];
  return null;
}
const SAVE_ROUTE = /^(semana-|apx-)/;

function encontroAtual() { return "semana-" + meetingWeek() + "-encontro"; }

const APX = {
  "glossario": ["Glossário", a => a.glossary.map(g => `<p><b>${esc(g.term)}.</b> ${rich(g.def)}</p>`).join("")],
  "versiculos": ["Os 52 versículos para memorizar", () => C.weeks.map(w => `<p><a href="#semana-${w.n}">${w.n}.</a> <b>${link(w.keyVerse.ref, w.keyVerse.url)}</b> — <i>${esc(w.keyVerse.text)}</i></p>`).join("")],
  "profecias": ["Profecias cumpridas em Jesus", a => a.prophecies.map(p => `<div class="card"><b>${esc(p.prophecy)}</b><p>${link(p.ot, p.otUrl)} → ${link(p.nt, p.ntUrl)}</p>${p.otText.map(x => `<p class="scr" style="column-width:auto">${verses(x.v)}</p>`).join("")}</div>`).join("")],
  "eu-sou": ["Os “Eu Sou” de Jesus", a => a.iAm.map(x => `<p><b>${esc(x.saying)}</b> (${link(x.ref, x.url)}): ${esc(x.meaning)} <i>Raiz no AT: ${esc(x.otRoot)}</i></p>`).join("")],
  "parabolas": ["As parábolas de Jesus", a => a.parables.map(x => `<p><b>${esc(x.title)}</b> · ${esc(x.refs)} — ${esc(x.teaching)}</p>`).join("")],
  "milagres": ["Os milagres de Jesus", a => a.miracles.map(x => `<p><b>${esc(x.type)}:</b> ${esc(x.title)} · ${esc(x.refs)}</p>`).join("")],
  "playlist": ["Playlist do ano", () => C.weeks.map(w => `<div class="card"><p class="kicker">Semana ${w.n} · ${esc(w.title)}</p>${song(w.music.open, "Abrir")}${song(w.music.close, "Encerrar")}${w.music.week.map(s => song(s)).join("")}</div>`).join("")],
  "catecismo": ["Breve Catecismo (52 perguntas)", a => a.catechismAll.map(x => `<p><a href="#semana-${x.week}">Sem. ${x.week}</a> · <b>${x.n}. ${esc(x.q)}</b> <i>${esc(x.a)}</i></p>`).join("") + `<h2>Quem deve ser batizado?</h2><p><b>Westminster:</b> ${esc(a.baptismQuestion.westminster)}</p><p><b>Batista:</b> ${esc(a.baptismQuestion.baptist)}</p>`],
  "confissoes": ["Raízes reformadas", a => `<div class="scroll"><table class="stack"><thead><tr><th>Sola</th><th>Significado</th><th>Em uma frase</th><th>Texto</th></tr></thead><tbody>${a.solas.map(s => `<tr><td data-label="Sola">${esc(s.sola)}</td><td data-label="Significado">${esc(s.meaning)}</td><td data-label="Em uma frase">${esc(s.summary)}</td><td data-label="Texto">${esc(s.ref)}</td></tr>`).join("")}</tbody></table></div><h2>Temas nas confissões</h2><div class="scroll"><table class="stack"><thead><tr><th>Tema</th><th>Semanas</th><th>Westminster</th><th>1689</th></tr></thead><tbody>${a.confessions.map(c => `<tr><td data-label="Tema">${esc(c.theme)}</td><td data-label="Semanas">${esc(c.weeks)}</td><td data-label="Westminster">${esc(c.wcf)}</td><td data-label="1689">${esc(c.lbcf)}</td></tr>`).join("")}</tbody></table></div>`],
  "livros": ["Livros e recursos", a => a.books.map(b => `<p><b>${esc(b.title)}</b> — ${esc(b.author)}. ${esc(b.why)}</p>`).join("") + `<p><i>${esc(a.booksNote)}</i></p>` + a.resources.map(r => `<p><b>${esc(r.title)}:</b> ${esc(r.why)}</p>`).join("")],
  "mapas": ["Mapas e diagramas", () => Object.keys(C.figures).map(figure).join("")],
  "como-usar": ["Como usar", () => `<h2>Carta pastoral</h2>${C.front.letter.map(p => `<p>${rich(p)}</p>`).join("")}<h2>O caminho de Jesus</h2><p>${esc(C.front.method)}</p><h2>Combinados do casal</h2><ol>${C.front.agreements.map(a => `<li>${esc(a)}</li>`).join("")}</ol>`],
};

const MAIS = [
  ["Para estudar", ["como-usar", "versiculos", "catecismo", "confissoes", "glossario"]],
  ["A vida de Jesus", ["profecias", "eu-sou", "parabolas", "milagres", "mapas"]],
  ["Para ouvir e ler", ["playlist", "livros"]],
];

function viewMais() {
  const card = (href, title, sub) => `<a class="wk" href="#${href}"><strong>${esc(title)}</strong>${sub ? `<span class="hint">${esc(sub)}</span>` : ""}</a>`;
  return `<h1>Mais</h1>
  <h2>Minha conta</h2><div class="grid">${card("plano", "Meu plano de estudos", `Semana 1 em ${fmtLong(startDate())} · encontro: ${DIAS[startDate().getDay()]}`)}${card("ajustes", "Minha conta e ajustes", `${showLogin(USER.username)} · nome, letra, senha, backup`)}${USER.isAdmin ? card("admin", "Administração", "Ajudar quem esqueceu a senha") : ""}</div>
  ${MAIS.map(([title, keys]) => `<h2>${title}</h2><div class="grid menu">${keys.map(k => card("apx-" + k, APX[k][0])).join("")}</div>`).join("")}
  <p style="font-size:.85em;color:var(--mut);margin-top:24px">${esc(C.meta.bible)}. ${esc(C.meta.tradition)}. Louvores e vídeos abrem no YouTube.</p>`;
}

function planFields() {
  const start = S.settings.start ? startDate() : nextWeekday(today(), 5);
  const opts = (list, on) => list.map(([v, l]) => `<option value="${v}" ${String(on) === String(v) ? "selected" : ""}>${l}</option>`).join("");
  return `<label class="lbl" for="pl-role">Com quem você estuda</label><select id="pl-role">${opts(ROLE_OPTS, S.profile.role)}</select>
  <label class="lbl" for="pl-reading">Quanto ler por dia</label><select id="pl-reading">${opts(READ_OPTS, reading())}</select>
  <label class="lbl" for="pl-day">Dia do encontro</label><select id="pl-day">${opts(DIAS.map((d, n) => [n, d]), start.getDay())}</select>
  <label class="lbl" for="pl-start">Começar a semana 1 em</label><input type="date" id="pl-start" min="2020-01-01" max="2099-12-31" value="${isoLocal(start)}">
  <p class="note" id="pl-preview" role="status">${planText(start)}</p>
  <p class="hint plan-hint">Cada semana de leitura começa no dia do encontro e vai até a véspera do próximo. Natal e Páscoa podem cair fora da época.</p>
  <button class="pri wide" id="pl-save">Salvar meu plano</button>
  <button class="wide" id="pl-book">Seguir o calendário do livro (começa em ${fmtLong(C.meta.start)})</button>`;
}
function viewPlano() {
  return `<div class="narrow"><h1>Monte o seu plano</h1>
  <p class="sub">Escolha como e quando estudar. Dá para mudar depois, em Mais, e o que você já marcou continua marcado.</p>
  <div class="card">${planFields()}</div></div>`;
}
// Janela que convida a montar o plano. Não é obrigatória: enquanto não houver plano, volta no próximo acesso.
function openPlanPopup() {
  const d = $("#popup");
  d.innerHTML = `<div class="pop-head"><h2 id="pop-title">Monte o seu plano</h2><button data-pop="close" aria-label="Fechar">✕</button></div>
  <p class="hint">Escolha como e quando estudar. Se preferir, feche e faça depois.</p>
  ${planFields()}
  <button class="wide" data-pop="close">Agora não</button>`;
  if (d.showModal) d.showModal(); else d.setAttribute("open", "");
  d.scrollTop = 0;
}
function closePopup() {
  const d = $("#popup");
  if (d.open) { if (d.close) d.close(); else d.removeAttribute("open"); }
  d.innerHTML = "";          // os campos do plano não podem existir duas vezes na página
}
const nextWeekday = (d, wd) => addDays(d, (wd - d.getDay() + 7) % 7);
const planText = s => `Semana 1: ${fmt(s)} a ${fmt(addDays(s, 6))}. Primeiro encontro: ${fmt(addDays(s, 7))}. Último encontro: ${fmtLong(addDays(s, 364))}.`;
// A data escolhida avança até o dia da semana do encontro.
function planStart() {
  const v = $("#pl-start").value;
  if (!/^20[2-9]\d-\d{2}-\d{2}$/.test(v)) return null;
  return nextWeekday(parseD(v), +$("#pl-day").value);
}
function planPreview() {
  const s = planStart();
  $("#pl-preview").textContent = !s ? "Escolha a data de início." : (isoLocal(s) === $("#pl-start").value ? "" : `Ajustado para o seu dia de encontro. `) + planText(s);
}
function savePlan(start) {
  const role = $("#pl-role").value, mode = $("#pl-reading").value;
  S.profile.role = role; S.settings.start = start; S.settings.reading = mode;
  queue({profile: {role}, settings: {start, reading: mode}});
  STACK.length = 0; go("hoje", true);
}

function viewAjustes() {
  return `<div class="narrow"><a class="chip" href="#mais">‹ Mais</a>
  <h1>Minha conta e ajustes</h1>
  <div class="card"><h2 style="margin-top:0">Meus dados</h2><p class="kicker">Conectado como ${esc(showLogin(USER.username))}</p>
  <label class="lbl" for="pname">Seu nome</label><input type="text" id="pname" maxlength="60" value="${esc(S.profile.name)}">
  <label class="lbl" for="prole">Como você usa o livro</label><select id="prole">${ROLE_OPTS.map(([v,l]) => `<option value="${v}" ${S.profile.role === v ? "selected" : ""}>${l}</option>`).join("")}</select></div>

  <div class="card"><h2 style="margin-top:0">Tamanho da letra</h2><div class="row" role="group" aria-label="Tamanho da letra">${[["0.9","Menor"],["1","Normal"],["1.15","Maior"],["1.3","Muito grande"]].map(([v,l]) => `<button data-fs="${v}" class="${String(S.settings.fs) === v ? "pri" : ""}" aria-pressed="${String(S.settings.fs) === v}">${l}</button>`).join("")}</div></div>

  <details class="card"><summary>Trocar senha</summary>
  <label class="lbl" for="pw-cur">Senha atual</label><input type="password" id="pw-cur" autocomplete="current-password">
  <label class="lbl" for="pw-new">Nova senha (mínimo 8 caracteres)</label><input type="password" id="pw-new" autocomplete="new-password">
  <label class="lbl" for="pw-new2">Repita a nova senha</label><input type="password" id="pw-new2" autocomplete="new-password">
  <p class="err" id="pw-msg" role="status"></p><button class="pri" id="pw-go">Trocar senha</button>
  <p class="hint">Ao trocar a senha, você sai automaticamente dos outros aparelhos.</p></details>

  <details class="card"><summary>Cópia de segurança</summary><p>Tudo já fica salvo na sua conta. Se quiser uma cópia extra, copie o backup e guarde em lugar seguro. Para trazer anotações de um backup antigo, cole abaixo: nada do que está na conta será apagado.</p>
  <div class="row"><button class="pri" id="bkcopy">Copiar backup</button><span class="saved" id="bkmsg"></span></div>
  <label class="lbl" for="bkin">Backup para importar</label><textarea id="bkin" rows="4" placeholder="Cole aqui um backup para importar"></textarea><div class="row"><button id="bkload">Importar backup</button><input type="file" id="bkfile" accept=".json,.txt" aria-label="Arquivo de backup"></div></details>

  <details class="card danger"><summary>Apagar conta</summary><p>Apaga sua conta, suas leituras marcadas e todas as suas anotações, de forma definitiva. Não dá para desfazer.</p>
  <label class="lbl" for="del-pass">Digite sua senha para confirmar</label><input type="password" id="del-pass" autocomplete="current-password">
  <p class="err" id="del-msg" role="status"></p><button id="del-go">Apagar minha conta e meus dados</button></details>
  <p class="hint">Para sair da conta, use o botão <b>Sair</b> no alto da tela, à direita.</p></div>`;
}

function viewAdmin() {
  return `<div class="narrow"><a class="chip" href="#mais">‹ Mais</a><h1>Administração</h1>
  <div class="card"><h2 style="margin-top:0">Redefinir senha</h2>
  <p>Para quem esqueceu a senha. Faça isso só quando tiver certeza de que é a própria pessoa que está pedindo.</p>
  <form id="adminform" novalidate><label class="lbl" for="adm-user">E-mail ou telefone da pessoa</label>
  <input type="text" id="adm-user" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" maxlength="254" required>
  <button type="submit" class="pri wide">Procurar conta</button></form>
  <div id="adm-out" aria-live="polite"></div></div></div>`;
}
const admError = e => { const out = $("#adm-out"); if (out) out.innerHTML = `<p class="err" role="alert">${esc(e.status ? e.message : "Sem conexão. Tente de novo.")}</p>`; };
async function findAccount() {
  const username = $("#adm-user").value.trim(); if (!username) return admError({status: 400, message: "Digite o e-mail ou o telefone."});
  try {
    const u = await api("POST", "/admin/find-user", {username});
    const out = $("#adm-out"); if (!out) return;
    out.innerHTML = `<p class="note">Conta de <b>${esc(u.name || "(sem nome)")}</b><br>${esc(showLogin(u.username))}</p>
      <button type="button" class="pri wide" id="adm-reset" data-user="${esc(u.username)}">Gerar senha temporária</button>
      <p class="hint">A senha atual dessa pessoa deixa de valer e os aparelhos dela são desconectados.</p>`;
  } catch (e) { admError(e); }
}
async function resetAccount(btn) {
  btn.disabled = true;
  try {
    const r = await api("POST", "/admin/reset-password", {username: btn.dataset.user});
    const out = $("#adm-out"); if (!out) return;
    out.innerHTML = `<p class="note">Senha temporária de <b>${esc(r.name || showLogin(r.username))}</b>:</p>
      <p class="temp" id="adm-temp">${esc(r.password)}</p>
      <button type="button" class="wide" id="adm-copy">Copiar senha</button>
      <p class="hint">Envie só para a própria pessoa. Vale por ${r.hours} horas e funciona uma única vez. Ela não aparece de novo.</p>`;
  } catch (e) { admError(e); }
}

let IDX = null;
function buildIndex() {
  IDX = [];
  C.weeks.forEach(w => {
    IDX.push({t: `Semana ${w.n}: ${w.title}`, s: [w.subtitle, ...w.intro, w.doctrine].join(" "), h: `#semana-${w.n}`});
    w.terms.forEach(t => IDX.push({t: `${t.term} (semana ${w.n})`, s: t.def, h: `#semana-${w.n}`}));
    w.days.forEach(d => { IDX.push({t: `${d.theme.ref} · ${d.theme.title}`, s: d.theme.verses.map(v => v[2]).join(" ") + " " + d.theme.commentary, h: `#semana-${w.n}-dia-${d.index}`});
                         IDX.push({t: `${d.nt.ref} (NT em um ano)`, s: d.nt.verses.map(v => v[2]).join(" "), h: `#semana-${w.n}-dia-${d.index}`}); });
  });
  C.appendix.glossary.forEach(g => IDX.push({t: `Glossário: ${g.term}`, s: g.def, h: "#apx-glossario"}));
  Object.keys(S.notes).forEach(k => S.notes[k] && IDX.push({t: `Minha anotação (${k})`, s: S.notes[k], h: "#semana-" + (k.match(/^s(\d+)/) || [0, 1])[1] + (k.includes("notas") ? "-notas" : k.includes("encontro") ? "-encontro" : "-dias")}));
}
const norm = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
function viewBusca() {
  return `<h1>Buscar</h1><input type="search" id="q" placeholder="Palavra, tema, versículo ou anotação" autofocus><div id="res"></div>`;
}
function runSearch(q) {
  if (!IDX) buildIndex();
  const n = norm(q.trim()); if (n.length < 3) { $("#res").innerHTML = "<p class='sub'>Digite pelo menos 3 letras.</p>"; return; }
  const out = []; for (const r of IDX) { const s = norm(r.s), i = s.indexOf(n), ti = norm(r.t).indexOf(n); if (i >= 0 || ti >= 0) { out.push([r, i]); if (out.length >= 60) break; } }
  $("#res").innerHTML = out.length ? out.map(([r, i]) => { const st = Math.max(0, i - 60), snip = i >= 0 ? r.s.slice(st, st + 180) : r.s.slice(0, 160); return `<div class="res"><a href="${r.h}"><b>${esc(r.t)}</b></a><p>${esc(snip)}…</p></div>`; }).join("") : "<p class='sub'>Nada encontrado.</p>";
}

// ---------------------------------------------------------------- router
let CUR = (location.hash || "#hoje").slice(1) || "hoje";
const STACK = [];
function go(h, replace) {
  if (h === "encontro") h = encontroAtual();
  if (!replace && h !== CUR) STACK.push(CUR);
  CUR = h;
  try { history[replace ? "replaceState" : "pushState"](null, "", "#" + h); } catch (err) {}
  render();
  rememberRoute();
}
// Guarda a etapa em andamento (semana, dia, encontro, anotações ou apêndice) na conta.
function rememberRoute() {
  if (!USER || !SAVE_ROUTE.test(CUR) || S.settings.lastRoute === CUR) return;
  S.settings.lastRoute = CUR; S.settings.lastAt = Date.now();
  queue({settings: {lastRoute: CUR, lastAt: S.settings.lastAt}});
}
function back() {
  if (!STACK.length) return;
  CUR = STACK.pop();
  try { history.replaceState(null, "", "#" + CUR); } catch (err) {}
  render();
}
function render() {
  if (!C) return;
  if (!USER) return showAuth();
  if (CUR === "encontro") CUR = encontroAtual();
  closePopup();
  const h = CUR; let html = "";
  let m;
  if (h === "hoje") html = viewHoje();
  else if (h === "semanas") html = viewSemanas();
  else if (h === "nt") html = viewNT();
  else if (h === "mais") html = viewMais();
  else if (h === "ajustes") html = viewAjustes();
  else if (h === "plano") html = viewPlano();
  else if (h === "busca") html = viewBusca();
  else if (h === "admin") html = USER.isAdmin ? viewAdmin() : viewMais();
  else if ((m = h.match(/^apx-([a-z-]+)$/)) && APX[m[1]]) html = `<a class="chip" href="#mais">‹ Mais</a><h1>${esc(APX[m[1]][0])}</h1>` + APX[m[1]][1](C.appendix);
  else if ((m = h.match(/^semana-(\d+)(?:-(dias|encontro|notas|dia-(\d)))?$/)) && C.weeks[m[1] - 1]) {
    const w = C.weeks[m[1] - 1];
    html = !m[2] ? viewEstudo(w) : m[2] === "dias" ? viewDias(w) : m[2] === "encontro" ? viewEncontro(w) : m[2] === "notas" ? viewNotas(w) : viewDias(w, +m[3]);
  } else html = viewHoje();
  $("#app").innerHTML = html; window.scrollTo(0, 0);
  $("#back").hidden = !STACK.length;
  const base = h.endsWith("-encontro") ? "#encontro" : "#" + h.split("-")[0];
  document.querySelectorAll("#tnav a, #bnav a").forEach(a => a.classList.toggle("on", a.getAttribute("href") === base || ((base === "#plano" || base === "#ajustes" || base === "#admin") && a.getAttribute("href") === "#mais") || (base === "#semana" && a.getAttribute("href") === "#semanas") || (base === "#apx" && a.getAttribute("href") === "#mais")));
}

// ---------------------------------------------------------------- events
// O que acabou de ser digitado espera um instante antes de ir para a fila; commitTyping() não deixa nada para trás.
const timers = {}, typing = {};
const later = (key, ms, fn) => { clearTimeout(timers[key]); typing[key] = fn; timers[key] = setTimeout(() => { delete typing[key]; fn(); }, ms); };
const commitTyping = () => Object.keys(typing).forEach(k => { const fn = typing[k]; clearTimeout(timers[k]); delete typing[k]; fn(); });
document.addEventListener("input", e => {
  const t = e.target;
  if (t.dataset.note) {
    const k = t.dataset.note; S.notes[k] = t.value; IDX = null; lastNote = k;
    const sv = document.getElementById("sv-" + k); if (sv) sv.textContent = "Salvando…";
    later(k, 400, () => queue({notes: {[k]: S.notes[k]}}));
  }
  if (t.id === "q") runSearch(t.value);
  if (t.id === "adm-user") $("#adm-out").innerHTML = "";
  if (t.id === "pl-start") planPreview();
  if (t.id === "pname") { S.profile.name = t.value; later("pname", 600, () => { if (S.profile.name.trim()) queue({profile: {name: S.profile.name.trim()}}); }); }
});
document.addEventListener("change", e => {
  const t = e.target;
  if (t.dataset.chk) { S.checks[t.dataset.chk] = t.checked; if (!t.checked) delete S.checks[t.dataset.chk]; queue({checks: {[t.dataset.chk]: t.checked}}); }
  if (t.id === "pl-day" || t.id === "pl-start") planPreview();
  if (t.id === "prole") { S.profile.role = t.value; queue({profile: {role: t.value}}); }
  if (t.id === "bkfile" && t.files[0]) t.files[0].text().then(x => { $("#bkin").value = x; });
  if (t.id === "a-show") t.closest("form").querySelectorAll("input[type=password], input[data-pw]").forEach(i => { i.dataset.pw = 1; i.type = t.checked ? "text" : "password"; });
});
const FORMS = {authform: submitAuth, newpassform: submitNewPassword, adminform: findAccount};
document.addEventListener("submit", e => { if (FORMS[e.target.id]) { e.preventDefault(); FORMS[e.target.id](); } });

async function importData(d, msgEl) {
  const r = await api("POST", "/state/import", {checks: d.checks || {}, notes: d.notes || {}});
  S.checks = r.state.checks; S.notes = r.state.notes; IDX = null; ls.set(cacheKey(), S);
  if (msgEl) msgEl.textContent = r.imported ? `${r.imported} item(ns) importado(s).` : "Nada novo para importar.";
  return r;
}
async function changePassword() {
  const msg = $("#pw-msg"), cur = $("#pw-cur").value, n1 = $("#pw-new").value, n2 = $("#pw-new2").value;
  msg.textContent = "";
  if (n1.length < 8) return void (msg.textContent = "A nova senha precisa ter pelo menos 8 caracteres.");
  if (n1 !== n2) return void (msg.textContent = "As duas senhas novas não são iguais.");
  try { await api("PUT", "/auth/password", {current: cur, next: n1}); msg.textContent = "Senha trocada."; ["#pw-cur", "#pw-new", "#pw-new2"].forEach(s => $(s).value = ""); }
  catch (e) { msg.textContent = e.status ? e.message : "Sem conexão. Tente de novo."; }
}
async function deleteAccount() {
  const msg = $("#del-msg"), b = $("#del-go");
  if (!b.dataset.sure) { b.dataset.sure = "1"; b.textContent = "Tem certeza? Tocar de novo apaga tudo"; return; }
  try { await api("DELETE", "/account", {password: $("#del-pass").value}); ls.del(cacheKey()); ls.del(pendKey()); ls.del("cj52:lastUser"); USER = null; S = blank(); PEND = emptyPend(); AUTH_MODE = "login"; showAuth("Sua conta e seus dados foram apagados."); }
  catch (e) { msg.textContent = e.status ? e.message : "Sem conexão. Tente de novo."; delete b.dataset.sure; b.textContent = "Apagar minha conta e meus dados"; }
}
// Toques: o visualizador do iPhone bloqueia links internos, então o app trata cada toque.
function act(e) {
  const a = e.target.closest("a");
  if (a) {
    const href = a.getAttribute("href") || "";
    if (href.startsWith("#")) { e.preventDefault(); go(href.slice(1)); return true; }
    return false;
  }
  const b = e.target.closest("button"); if (!b || b.disabled) return false;
  if (b.type === "submit" && b.form) return false;           // botão de formulário: o envio cuida disso
  if (b.id === "back") { back(); return true; }
  if (b.dataset.go) { go(b.dataset.go); return true; }
  if (b.dataset.auth) { AUTH_MODE = b.dataset.auth; showAuth(); return true; }
  if (b.id === "sair") { sair(); return true; }
  if (b.id === "pl-open") { openPlanPopup(); return true; }
  if (b.dataset.pop === "close") { closePopup(); return true; }
  if (b.id === "pl-save") { const s = planStart(); if (s) savePlan(isoLocal(s)); else planPreview(); return true; }
  if (b.id === "pl-book") { savePlan(C.meta.start); return true; }
  if (b.id === "pw-go") { changePassword(); return true; }
  if (b.id === "np-cancel") { cancelNewPassword(); return true; }
  if (b.id === "adm-reset") { resetAccount(b); return true; }
  if (b.id === "adm-copy") { navigator.clipboard.writeText($("#adm-temp").textContent).then(() => { b.textContent = "Senha copiada"; }, () => { b.textContent = "Selecione a senha e copie"; }); return true; }
  if (b.id === "del-go") { deleteAccount(); return true; }
  if (b.id === "imp-yes") { const o = oldLocalData(); if (o) importData(o.d).then(() => { ls.set("cj52:v1:handled", true); render(); }, err => alertBox(err)); return true; }
  if (b.id === "imp-no") { ls.set("cj52:v1:handled", true); render(); return true; }
  if (b.dataset.fs) { S.settings.fs = +b.dataset.fs; applyFs(); queue({settings: {fs: S.settings.fs}}); render(); }
  if (b.id === "memb") { const p = $("#mem"); if (p.dataset.on) { p.innerHTML = p.dataset.orig; delete p.dataset.on; b.textContent = "Treinar memorização"; } else { p.dataset.orig = p.innerHTML; p.dataset.on = 1; let k = 0; p.innerHTML = p.textContent.split(" ").map(w => (k++ % 3 === 1) ? `<span class="h">${esc(w)}</span>` : esc(w)).join(" "); b.textContent = "Mostrar o versículo"; } }
  if (b.id === "bkcopy") { const txt = JSON.stringify({app: "conhecendo-jesus-52", version: 1, exported: new Date().toISOString(), data: S}); navigator.clipboard.writeText(txt).then(() => $("#bkmsg").textContent = "Backup copiado.", () => { $("#bkin").value = txt; $("#bkmsg").textContent = "Copie o texto da caixa abaixo."; }); }
  if (b.id === "bkload") {
    let d; try { const o = JSON.parse($("#bkin").value); d = o.data || o; } catch (err) { $("#bkmsg").textContent = "Backup inválido: confira se colou o texto inteiro."; return true; }
    importData(d, $("#bkmsg")).then(() => { $("#bkin").value = ""; }, err => { $("#bkmsg").textContent = err.status ? err.message : "Sem conexão. Tente de novo."; });
  }
  return true;
}
function showError(msg) { const el = document.createElement("p"); el.className = "err"; el.setAttribute("role", "alert"); el.textContent = msg; $("#app").prepend(el); }
const alertBox = err => showError(err.status ? err.message : "Sem conexão. Tente de novo.");
document.addEventListener("click", e => { act(e); });
let T0 = null;
document.addEventListener("touchstart", e => { const t = e.touches[0]; T0 = {x: t.clientX, y: t.clientY, el: e.target}; }, {passive: true});
document.addEventListener("touchend", e => {
  if (!T0) return; const t = e.changedTouches[0], moved = Math.abs(t.clientX - T0.x) + Math.abs(t.clientY - T0.y) > 12, el = T0.el; T0 = null;
  if (moved || el.closest("input,textarea,select,label") || (el.closest("a") && el.closest("a").target === "_blank")) return;
  if (act({target: el, preventDefault() {}})) e.preventDefault();
}, {passive: false});
addEventListener("popstate", () => { const h = (location.hash || "#hoje").slice(1); if (h !== CUR && USER) { CUR = h; render(); rememberRoute(); } });

// ---------------------------------------------------------------- load
async function loadContent() {
  // "no-cache": sempre confere se há conteúdo novo antes de usar a cópia do aparelho.
  const r = await fetch("data/content.json", {cache: "no-cache"}); const total = +r.headers.get("Content-Length") || 0;
  const rd = r.body.getReader(); const parts = []; let got = 0;
  for (;;) { const {done, value} = await rd.read(); if (done) break; parts.push(value); got += value.length; const p = $("#prog"); if (p) p.textContent = total ? Math.round(got / total * 100) + "%" : Math.round(got / 1024) + " KB"; }
  const buf = new Uint8Array(got); let o = 0; for (const p of parts) { buf.set(p, o); o += p.length; }
  return JSON.parse(new TextDecoder().decode(buf));
}
(async () => {
  const me = api("GET", "/me").then(r => r.user, e => e.status === 401 ? null : {offline: true});
  try { C = await loadContent(); }
  catch (err) { $("#app").innerHTML = `<div class="loading">Não foi possível carregar o conteúdo (${esc(err.message)}).</div>`; return; }
  const user = await me;
  if (user && !user.offline) return startSession(user);
  const last = ls.get("cj52:lastUser");
  if (user && user.offline && last) return startSession(last);   // sem internet: usa a cópia do aparelho
  showAuth(user && user.offline ? "Sem conexão com o servidor. Para entrar pela primeira vez neste aparelho é preciso internet." : "");
})();
}
