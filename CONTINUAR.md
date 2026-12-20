# Continuar no Claude Code: Conhecendo Jesus (52 semanas)

> Cole este arquivo, ou aponte para ele, no início de uma sessão do Claude Code neste repositório.
> Ele resume o que já foi feito, como o projeto funciona e o que vem a seguir, com prompts prontos.
> Regras permanentes do projeto: `CLAUDE.md`. Visão completa do produto: `SPEC.md`. Uso e API: `README.md`.

---

## 1. Contexto em 30 segundos

- **O que é:** um guia de discipulado de 52 semanas ("Conhecendo Jesus: 52 semanas a dois"), feito para casais, para um discipulador com seu discípulo, ou para quem faz sozinho.
  - Semana de sexta a quinta: 7 leituras diárias (texto do tema mais o Novo Testamento em um ano).
  - Toda sexta-feira: encontro da dupla.
- **Doutrina:** reformada, segundo a Confissão de Westminster e a Confissão Batista de 1689. A igreja do autor (A Ponte) tem ligação com as tradições batista e presbiteriana. Onde as duas divergem, como no batismo, o app apresenta as duas posições com equilíbrio. **Não altere conteúdo doutrinário sem pedido explícito.**
- **Origem:** o conteúdo nasceu como um livro em PDF de 822 páginas, gerado pelos scripts em `conteudo/`. O app usa o mesmo conteúdo, exportado para `web/data/content.json`.
- **Idioma:** tudo em português do Brasil. O usuário escreve em português e espera respostas em português.
- **Repositório:** `ti-mediex/leitura-biblica-`, branch `main`. O CI do GitHub Actions roda `npm test` a cada push.

## 2. Estado atual (commit inicial `f3bfe46`, 20/12/2026)

Pronto e testado:
- **Login com usuário e senha**:
  - cadastro, entrada, saída, troca de senha e exclusão de conta;
  - sessão de 30 dias em cookie HttpOnly e SameSite=Lax; o banco guarda só o hash do token;
  - senhas com scrypt;
  - limite de tentativas (8 a cada 15 min por IP e usuário) e limite de cadastros (20 por hora por IP);
  - proteção contra CSRF (verifica `Origin` e exige JSON) e CSP sem scripts inline.
- **Tudo salvo na conta**:
  - leituras do tema (`d1`–`d364`) e do Novo Testamento (`nt1`–`nt364`);
  - encontros realizados (`enc1`–`enc52`);
  - anotações (`s{semana}_d{dia}_meditacao | _nt`, `s{semana}_encontro`, `s{semana}_notas_{0-3}`);
  - nome, papel e tamanho da letra;
  - etapa em andamento (`settings.lastRoute` e `lastAt`), que alimenta o cartão "Continuar de onde parei" na tela Hoje.
- **Sem conexão**: as alterações vão para uma fila no aparelho (`localStorage cj52:pending:<usuário>`) e são enviadas quando a conexão volta. O indicador no topo mostra "✓ Salvo na sua conta", "Salvando…" ou "Sem conexão: salvo no aparelho".
- **Importação**: dados do protótipo antigo (`localStorage cj52:v1`) ou de um backup colado podem ser importados sem apagar o que já está na conta.
- **Navegação por toque**: compatível com o visualizador do iPhone (veja a seção 5).
- **Testes**:
  - 16 testes da API em `tests/api.test.js`;
  - E2E manual com Playwright no celular (390 px, toque) e no desktop, cobrindo cadastro, importação, anotação, marcação, outro aparelho, modo sem conexão, sair e entrar de novo, e isolamento entre usuários. Esse E2E **ainda não está no repositório** (é a tarefa A1).

Ainda não existe: recuperação de senha, pareamento da dupla, data de início por usuário, PWA, notificações, app nativo e hospedagem em produção.

## 3. Como rodar

```bash
npm install
npm start                 # http://localhost:3000  (banco em var/leitura.db)
npm test                  # 16 testes da API
PORT=3999 DB_PATH=/tmp/t.db npm start   # banco descartável para testes manuais
```
Requisito: Node 20 ou mais recente. `better-sqlite3` é um módulo nativo; se trocar a versão do Node, rode `npm rebuild`.

## 4. Mapa do código

| Arquivo | O que faz |
|---|---|
| `server/app.js` | `createApp(opts)`: rotas `/api/*`, cabeçalhos de segurança, arquivos estáticos de `web/`. Testável com `dbPath: ':memory:'`. |
| `server/security.js` | `hashPassword` e `verifyPassword` (scrypt), tokens, regex das chaves (`NOTE_KEY_RE`, `validCheckKey`), `LIMITS`, `RateLimiter`. |
| `server/db.js` | Abre o SQLite (WAL, foreign keys) e aplica as `MIGRATIONS` em sequência (`user_version`). |
| `server/index.js` | Sobe o servidor (variáveis `PORT`, `DB_PATH`, `NODE_ENV`, `TRUST_PROXY`). |
| `web/index.html` | Estrutura e CSS: tokens de cor, tema escuro e layout para celular e desktop. |
| `web/app.js` | Todo o front-end, sem frameworks e sem etapa de build. Seções: conta e sincronização (`api`, `queue`, `flush`, `startSession`, `showAuth`, `logout`); views (`viewHoje`, `viewEstudo`, `viewDia`, `viewEncontro`, `viewNotas`, `viewNT`, `APX`, `viewAjustes`); busca; roteador (`go`, `back`, `render`, `rememberRoute`); eventos (`act`, toque, `input`/`change`/`submit`); carregamento. |
| `web/data/content.json` | Conteúdo das 52 semanas (2,5 MB). **Gerado**: não edite à mão. Schema na seção 5.3 do SPEC. |
| `conteudo/*.py` | Fonte única do conteúdo. `export_json.py` gera o JSON e as imagens; `build2.py` gera o PDF. Precisa de `biblias/BLIVRE.json` (fora do git). |
| `tests/api.test.js` | Testes com `node:test` e `fetch`. O `client()` guarda o cookie como um navegador faria. |

## 5. Armadilhas já encontradas (não repita)

1. **iPhone (visualizador do WhatsApp ou do app Arquivos):**
   - O visualizador bloqueia a navegação por `href="#..."`. Toda navegação passa por `act()`, que intercepta clique e toque e chama `go()`.
   - Os toques são tratados em `touchend`, ignorando campos (`input`, `textarea`, `select`, `label`) e links externos (`target=_blank`).
2. **`<button>` sem `type` conta como `type="submit"`, mesmo fora de um formulário.** O `act()` só ignora botões de envio quando `b.type === "submit" && b.form`. Esse bug já deixou todos os botões do app sem resposta uma vez.
3. **CSP:** nada de `<script>` inline nem `onclick=`. Estilos inline em atributos são permitidos (`'unsafe-inline'` em `style-src`).
4. **`{'__proto__': 'x'}` em JavaScript não cria uma chave.** Para testar chaves maliciosas, envie o JSON cru como string (veja o teste "rejeita chaves e valores inválidos").
5. **Datas:** o plano usa `meta.start` (2026-12-18) para todos os usuários, e "hoje" é calculado com a data local. Nunca use `toISOString()` para obter o dia de hoje.
6. **Hospedagem:** o SQLite precisa de disco persistente. Na Vercel (serverless) os dados seriam perdidos; use Render, Railway, Fly ou uma VPS com volume.
7. **O artifact no claude.ai** (protótipo antigo) não consegue chamar o servidor, porque a CSP de lá bloqueia `fetch` para outros endereços. O login só funciona com o servidor deste repositório rodando.

## 6. Próximas tarefas (em ordem sugerida), com prompts prontos

### A1: Colocar o teste E2E no repositório
**Prompt:** "Adicione testes E2E com Playwright (`@playwright/test`) em `e2e/`. O teste sobe o servidor com `DB_PATH` temporário em `globalSetup` e cobre:
- no celular (390×844, `hasTouch`): cadastro com senhas diferentes (mensagem de erro) e depois correto; importar dados do `localStorage cj52:v1`; ler as leituras de hoje; escrever anotação e ver 'Salvo na sua conta'; marcar leitura; navegar por todas as abas da semana e por todos os itens de 'Mais' usando `tap()`;
- no desktop: entrar com senha errada e depois certa; ver o cartão 'Continuar de onde parei'; anotação feita no celular aparece aqui; `context.setOffline(true)`, escrever, voltar online e conferir no servidor; sair, entrar de novo e verificar o tamanho da letra salvo;
- isolamento: um segundo usuário não vê nada do primeiro.

Adicione `npm run e2e` e um job no CI."

**Aceite:** `npm run e2e` passa localmente e no CI.

### A2: Recuperação de senha
**Prompt:** "Implemente recuperação de senha sem depender de e-mail no primeiro momento:
1. Papel de administrador: coluna `is_admin` numa nova migração, e o primeiro usuário criado via `npm run create-admin -- <usuario>` (script CLI).
2. Rota `POST /api/admin/reset-password {username}`, só para admin. Ela gera uma senha temporária de 10 caracteres, marca `must_change_password = 1` e invalida as sessões do usuário.
3. No login, se `must_change_password` estiver marcado, o app pede uma nova senha antes de continuar.
4. Tela simples de administração em Mais › Administração (só para admin): buscar usuário e redefinir a senha.

Inclua testes: um usuário comum não acessa as rotas de admin; a senha temporária funciona uma única vez."

**Aceite:** testes passam; fluxo manual validado.

### A3: Data de início por pessoa
**Prompt:** "Hoje o plano usa `C.meta.start` para todos. Adicione `settings.startDate` (string `YYYY-MM-DD`, obrigatoriamente uma sexta-feira; valide no servidor). No cadastro, sugira a próxima sexta-feira (ou hoje, se for sexta). Em Ajustes, permita mudar a data, mostrando apenas sextas-feiras.

Recalcule todas as datas exibidas a partir de `dayOfYear` e da `startDate`, conforme a seção 4.3 do SPEC:
- `dayIndex()`;
- `fmt(d.date)`;
- `w.meeting`, `w.start` e `w.end`;
- as datas do plano do NT.

Nas semanas 15 e 16, mostre um aviso discreto se a data de início não for 18/12/2026: 'Este tema foi pensado para a Páscoa; vale em qualquer época'. Usuários existentes sem `startDate` continuam com 2026-12-18."

**Aceite:** um usuário que começa em outra sexta vê o dia 1 nessa data; os testes cobrem a validação da sexta-feira.

### A4: Dupla (casal ou discipulado)
**Prompt:** "Implemente o pareamento da seção 3 (v1.1) e 6.2 do SPEC, usando SQLite em vez de Supabase:
- tabelas `pairs` e `pair_members` (máximo de 2 membros);
- código de convite de 6 caracteres válido por 48 h;
- `POST /api/pairs` cria a dupla; `POST /api/pairs/join {code}` entra nela; `DELETE /api/pairs/me` sai dela;
- a anotação `s{n}_encontro` passa a ser compartilhada quando há dupla. Use uma nova tabela `pair_notes(pair_id, key, body, updated_at, updated_by)` e, ao detectar conflito (as duas versões mudaram desde a última leitura), devolva as duas para o app oferecer 'mesclar';
- o progresso do parceiro fica visível só se ele ativar `share_progress` (desligado por padrão);
- sair da dupla é imediato e unilateral.

Tela 'Dupla' em Mais. Testes: um terceiro membro é recusado; quem não é membro não lê `pair_notes`; depois de sair, perde o acesso."

**Aceite:** duas contas em navegadores diferentes editam a anotação do encontro e veem a mesma versão depois de recarregar.

### A5: PWA instalável e offline
**Prompt:** "Adicione `web/manifest.webmanifest` (nome, ícones em 192 e 512 px com as cores navy e creme e uma cruz simples) e um service worker `web/sw.js`. O service worker guarda em cache `index.html`, `app.js`, `data/content.json` e `img/*` com estratégia stale-while-revalidate, e **nunca** guarda `/api/*`. Ajuste a CSP se for preciso (`worker-src 'self'`). Mostre 'Instalar app' em Ajustes quando o navegador oferecer `beforeinstallprompt`."

**Aceite:** depois da primeira visita, com o modo avião ligado, o app abre e mostra a cópia local; o Lighthouse aprova a PWA como instalável.

### A6: Hospedagem
**Prompt:** "Prepare o deploy no Render: crie `render.yaml` com um web service Node, um Disk de 1 GB montado em `/data`, `DB_PATH=/data/leitura.db`, `NODE_ENV=production`, `TRUST_PROXY=1` e health check em `/api/health`. Documente no README os passos e o backup diário do arquivo `.db` (por exemplo, `sqlite3 .backup` num cron)."
Peça a confirmação do usuário antes de criar qualquer recurso pago.

### A7: Lembretes
**Prompt:** "Implemente lembretes locais pela Notification API (para a PWA), com o horário de leitura diária e o lembrete de encontro na sexta salvos em `settings`. Se o navegador não suportar notificações, explique de forma simples."

### B (mais adiante): app nativo
Siga as fases 0 a 5 do `SPEC.md` (Expo), consumindo **esta** API (`/api/auth/*`, `/api/state`) em vez do Supabase. Para isso será preciso suportar token Bearer além do cookie, para o app nativo: adicione `POST /api/auth/token`, que devolve o token, e aceite `Authorization: Bearer` em `requireAuth`, com testes.

## 7. Como validar qualquer mudança
1. `npm test`: tudo verde.
2. Teste manual no celular (ou no Playwright com `is_mobile` e `has_touch`): use **tap**, não só click.
3. Confira o isolamento: crie dois usuários e garanta que um não vê os dados do outro.
4. Commit em português, descrevendo o que mudou para o usuário, e push para `main`. O CI precisa ficar verde.

## 8. Preferências do usuário (dono do projeto)
- Respostas e interface em português do Brasil, com linguagem simples para leigos e conteúdo denso.
- Doutrina reformada consistente (Westminster e 1689), sem posições que essas confissões rejeitam.
- Tudo deve funcionar no celular, principalmente no iPhone, e no computador.
- Ele quer testar cada etapa antes de seguir. Entregue sempre algo que dê para abrir e usar.
