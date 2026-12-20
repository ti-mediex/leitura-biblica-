# Conhecendo Jesus: 52 semanas a dois
## Especificação completa do aplicativo (para desenvolvimento com Claude Code)

Versão do documento: 1.0, de 18/12/2026
Conteúdo de origem: livro "Conhecendo Jesus: 52 semanas a dois", 2ª edição (PDF de 822 páginas)
Protótipo de referência: `prototipo/index.html`, que lê `prototipo/data/content.json` e `prototipo/img/*.webp`

> **Estado atual (20/12/2026):** a versão web com login por usuário e senha já está implementada neste repositório: `server/` (Node, Express e Postgres no Supabase, publicado na Vercel) e `web/`. As leituras, os encontros, as anotações e a etapa em andamento ficam salvos na conta de cada pessoa. Detalhes na seção 22. As fases abaixo continuam válidas para a versão nativa (Expo). A camada de contas da seção 6.2 pode reaproveitar a API atual em vez do Supabase.

---

## 0. Como usar este documento com o Claude Code

1. Crie um repositório vazio e copie para ele a pasta deste kit:
   - `SPEC.md`
   - `prototipo/`
   - `conteudo/` (scripts geradores e `content.json`)
2. Crie o arquivo `CLAUDE.md` na raiz do repositório com o conteúdo da seção 17.
3. Abra o Claude Code na pasta e execute as fases da seção 16, uma de cada vez. Cada fase tem um prompt pronto e critérios de aceite. Não avance de fase sem os testes da fase anterior passarem.
4. O protótipo HTML é a **referência de comportamento e de conteúdo**. Quando houver dúvida sobre como algo deve aparecer, abra o protótipo.

---

## 1. Visão do produto

Este app é um guia de discipulado de 52 semanas, que funciona totalmente offline e foi feito para ser usado **a dois**. Ele atende a três situações:
- um casal (namorados, noivos ou casados);
- um discipulador e um discípulo (sempre do mesmo sexo);
- uma pessoa sozinha.

O app substitui o livro impresso e a Bíblia física durante o plano. Todo o texto bíblico necessário já vem dentro dele.

Cada semana tem o mesmo ritmo:
- **sexta a quinta**: 7 leituras diárias, cada uma com:
  - o texto do tema, já impresso;
  - um comentário simples;
  - uma pergunta para meditar;
  - a leitura do Novo Testamento em um ano;
  - espaço para anotar.
- **sexta-feira**: o encontro da dupla, com:
  - louvor de abertura e de encerramento (links do Spotify);
  - roteiro de cerca de 1h20;
  - perguntas, conversa a dois, exercício prático, desafio e oração;
  - "O que Jesus faria?", doutrina em uma frase, Breve Catecismo e uma pergunta difícil.

O que nos diferencia:
1. **Doutrina reformada consistente.** O conteúdo segue a Confissão de Westminster (1647) e a Confissão Batista de 1689. Onde as duas divergem, como no batismo, o app apresenta as duas posições com equilíbrio.
2. **Bíblia dentro do app** (Bíblia Livre, licença CC BY 4.0), sem depender de rede.
3. **Feito para a dupla.** Há anotações privadas, anotações compartilhadas do encontro, progresso visível ao parceiro (se ele quiser) e lembretes do encontro.
4. **Linguagem densa, mas acessível ao leigo**, com glossário, ilustrações, mapas e diagramas.

### 1.1 Princípios de produto (não negociáveis)
- **Funciona sem internet.** Todo o conteúdo fica no aparelho. A rede serve apenas para sincronizar e para abrir links externos (Spotify, YouTube, bible.com).
- **Privacidade primeiro.** As anotações pessoais são privadas por padrão. Só se compartilha o que a pessoa marcar explicitamente como compartilhado.
- **Sem distração.** Não há feed, curtidas, ranking nem anúncios. Não há "sequência" que culpe quem perdeu um dia: o texto é sempre gracioso ("Recomece de onde parou").
- **Conteúdo é dado, não código.** Todo o texto vem de pacotes de conteúdo versionados (`content.json`). Corrigir um erro de digitação não exige nova versão nas lojas.
- **Acessível.** A letra pode ser aumentada até 130%, há modo escuro, o app funciona com leitor de tela e os botões têm área de toque de pelo menos 44 pt.

---

## 2. Personas e papéis

| Persona | Quem é | O que precisa |
|---|---|---|
| **Discípulo / iniciante** | Adulto de 25 a 45 anos que está conhecendo Jesus agora. Pouca familiaridade com a Bíblia. | Ler sem se perder; vocabulário explicado; poder registrar dúvidas sem medo; ritmo gentil. |
| **Discipulador** | Cristão maduro, membro de igreja, que acompanha 1 a 5 pessoas. | Preparar o encontro rapidamente; ver se o discípulo está lendo, se ele permitir; registrar combinados; acompanhar várias duplas. |
| **Casal** | Dois adultos (às vezes um mais maduro na fé que o outro). | Encontro semanal estruturado; anotações próprias e compartilhadas; lembretes; limites saudáveis (o livro já orienta sobre isso). |
| **Pastor / líder** (fase 3) | Supervisiona discipuladores. | Saber quantas duplas estão ativas e em que semana. **Nunca** lê anotações. |

Papéis técnicos:
- `owner`: dono da conta;
- `pair.member`: membro de uma dupla, com papel `discipulador`, `discipulo` ou `conjuge`;
- `mentor`: discipulador que pode ter várias duplas.

---

## 3. Escopo por versão

### MVP (v1.0): uso individual, offline, sem conta
- Todo o conteúdo das 52 semanas, apêndices, figuras e plano do NT.
- Data de início configurável. O padrão é a próxima sexta-feira. O plano original começa em 18/12/2026.
- Tela "Hoje" com a leitura do dia.
- Leitura diária com marcação de "concluído".
- Anotações locais: meditação do dia, NT do dia, encontro e 4 seções semanais.
- Encontro da semana com roteiro e links de louvor.
- Busca em todo o conteúdo e nas anotações.
- Versículos para memorizar, com modo de treino (palavras ocultas).
- Lembretes locais: leitura diária no horário escolhido e encontro de sexta.
- Exportar e importar anotações (arquivo JSON) e exportar anotações em PDF.
- Ajustes: nome, papel, tamanho da letra, tema claro/escuro/sistema.
- Plataformas: Android, iOS e Web (PWA instalável).

### v1.1: dupla e sincronização
- Conta com e-mail e link mágico, ou Apple / Google.
- **Parear dupla** por código de convite de 6 caracteres ou por link.
- Anotações do encontro **compartilhadas** (editadas pelos dois) e anotações pessoais (privadas).
- Progresso visível ao parceiro (opcional, desligado por padrão para o discípulo).
- Data de início comum à dupla.
- Sincronização entre aparelhos (o mesmo usuário no celular e no computador).
- Lista de pedidos de oração da dupla, com status "respondido".

### v1.2: discipulador
- Painel do discipulador com várias duplas: semana atual de cada uma, último encontro e próximos encontros.
- Registro de presença no encontro.
- Pré-visualização do próximo encontro em uma tela ("modo preparar").

### v2.0: comunidade e conteúdo
- Novos pacotes de conteúdo (ex.: "Conhecendo Jesus 2: a vida na igreja") baixados dentro do app.
- Áudio do texto bíblico (TTS no aparelho).
- Painel da igreja (líder vê números agregados, nunca o conteúdo).
- Tradução bíblica alternativa, se houver licença (NVI/NAA exigem acordo com a SBB ou a Biblica; por isso ficam como links externos).

### Fora de escopo (decisão consciente)
- Chat entre usuários: a conversa acontece pessoalmente ou no WhatsApp da dupla.
- Rede social, comentários públicos, gamificação com pontos.
- Hospedar músicas ou vídeos: o app só faz links para Spotify e YouTube.

---

## 4. Arquitetura recomendada

### 4.1 Stack
| Camada | Escolha | Por quê |
|---|---|---|
| App (iOS, Android, Web) | **Expo SDK (última estável) + React Native + TypeScript + Expo Router** | Um só código para as 3 plataformas; rotas por arquivo; deep links nativos. |
| Estilo | NativeWind (Tailwind para RN) ou StyleSheet com tokens | Reproduz os tokens do protótipo (seção 9). |
| Estado de UI | Zustand | Simples e sem boilerplate. |
| Banco local | **expo-sqlite** com Drizzle ORM (no nativo) e o mesmo schema via `expo-sqlite` web (wa-sqlite / OPFS) | Offline-first, consultas de busca, migrações versionadas. |
| Busca | Tabela virtual SQLite **FTS5** com `unicode61 remove_diacritics 2` | Busca sem acento ("graca" encontra "graça"). |
| Backend (v1.1+) | **Supabase**: Postgres, Auth, Row Level Security, Realtime, Edge Functions | Autenticação pronta; RLS garante a privacidade das anotações. |
| Sincronização | Padrão "outbox": fila local de mudanças com `updated_at` e `device_id`; conflitos resolvidos pela última gravação por campo; texto compartilhado com merge simples | Funciona offline e é suficiente para 2 editores. |
| Notificações | expo-notifications (agendamento local) | Sem servidor de push no MVP. |
| PDF das anotações | expo-print (HTML → PDF) | Exporta o caderno da dupla. |
| Fontes | Crimson Text (texto) e Poppins (títulos) via `@expo-google-fonts` | Iguais às do livro. Licença OFL. |
| Imagens | `.webp` embutidas no pacote de conteúdo | 1,2 MB no total. |
| Testes | Jest + React Native Testing Library; Playwright para a Web; Maestro para fluxos nativos (E2E) | |
| CI/CD | GitHub Actions + EAS Build + EAS Submit + EAS Update | Builds nas lojas e atualizações OTA. |
| Monitoramento | Sentry (sem dados pessoais nem texto de anotações) | |

**Alternativa enxuta, se quiserem lançar antes:** um PWA puro, evoluindo o protótipo com Vite, TypeScript, IndexedDB (Dexie) e Service Worker (Workbox). Com isso o app pode ser publicado em uma semana e enviado por link. As lojas ficam para depois.

### 4.2 Diagrama
```
┌──────────────────────── Aparelho ─────────────────────────┐
│  Expo Router (telas)                                      │
│     │                                                     │
│  Domínio: plano, progresso, anotações, busca              │
│     │                                                     │
│  ContentRepo (leitura)  ←  content pack (JSON + webp)     │
│  UserRepo (SQLite)  ──→  outbox  ──→  SyncService ────────┼──→ Supabase
│  NotificationsService (local)                             │     (Auth, Postgres+RLS,
│  Linking (Spotify / YouTube / bible.com)                  │      Realtime)
└───────────────────────────────────────────────────────────┘
```

### 4.3 Decisões importantes
1. **As datas são relativas.** O `content.json` traz datas absolutas do plano original (início em 2026-12-18), mas o app deve calcular tudo a partir de `dayOfYear` (1 a 364) e da `startDate` do usuário ou da dupla:
   `data(dia) = startDate + (dayOfYear - 1)`
   `encontro(semana) = startDate + 7 × semana`
   A `startDate` precisa ser uma sexta-feira. Se não for, o app oferece a próxima sexta.
2. **Datas litúrgicas.** No plano original a semana 15 ("A Cruz") e a semana 16 caem na Semana Santa e na Páscoa de 2027. Se a dupla começar em outra data, o app mostra um aviso discreto nessas semanas ("Este tema foi pensado para a Páscoa; ele vale em qualquer época"). Não há reordenação automática no MVP.
3. **O conteúdo não fica no banco.** O conteúdo fica em memória a partir do JSON, que é imutável e versionado. O SQLite guarda apenas dados do usuário e o índice de busca.
4. **IDs estáveis.** As chaves das anotações (`s{semana}_d{dia}_meditacao` etc.) são as mesmas do protótipo, para que backups do protótipo possam ser importados no app.

---

## 5. Pacote de conteúdo

### 5.1 Pipeline
```
conteudo/
  content1..4.py, extras.py, appendices.py, catecismo.py, musicas.py, vozes.py,
  dias_a..d.py, bible.py, ntplan.py, figures.py, figures2.py, reviews/*.md
  build2.py         → gera o PDF (livro)
  export_json.py    → gera content.json + img/*.webp (app)
```
- O **conteúdo tem uma única fonte**: os módulos Python. O PDF e o app são gerados a partir dela. Não edite o `content.json` à mão.
- O `export_json.py` precisa do arquivo `BLIVRE.json` (Bíblia Livre), disponível no release do repositório GitHub `damarals/biblias`.
- No repositório do app, crie `scripts/validate-content.ts`. Ele valida o JSON contra o schema da seção 5.3 (Zod) e falha no CI se faltar algo. Exemplos de falha:
  - uma semana sem 7 dias;
  - um dia sem versículos;
  - uma URL que não começa com https;
  - um `ntPlan` sem 364 entradas.

### 5.2 Versionamento e entrega
- `meta.version` segue SemVer (`2.0.0` hoje).
  - **patch**: correção de texto;
  - **minor**: conteúdo novo opcional;
  - **major**: mudança de estrutura.
- O pacote vai **embutido no app** (offline desde a instalação).
- Atualizações de texto chegam por EAS Update (OTA). Na v2.0 também poderão vir por download de `content-<versão>.json` assinado com hash SHA-256, a partir do Supabase Storage.
- As anotações não dependem da versão: as chaves são estáveis.

### 5.3 Schema (TypeScript)
```ts
type Verse = [chapter: number, verse: number, text: string];
type Passage = { ref: string; v: Verse[]; cut: boolean };          // cut=true: trecho truncado
type Song = { title: string; artist: string | null; kind: "hino" | "cântico" | "contemporânea" | string; url: string };

interface ContentPack {
  meta: { title: string; edition: string; version: string; start: string; end: string;
          generated: string; bible: string /* atribuição obrigatória */; tradition: string };
  front: { letter: string[]; method: string; meetingScript: [string, string, string][]; agreements: string[] };
  units: { n: number; title: string; subtitle: string; from: number; to: number; description: string }[];
  weeks: Week[];                         // exatamente 52
  figures: Record<string, { file: string; title: string; caption: string }>;
  appendix: {
    prophecies: { prophecy: string; ot: string; nt: string; otText: Passage[]; otUrl: string; ntUrl: string }[];
    iAm: { saying: string; ref: string; meaning: string; otRoot: string; url: string }[];
    parables: { title: string; refs: string; teaching: string }[];
    miracles: { type: string; title: string; refs: string }[];
    glossary: { term: string; def: string }[];
    books: { title: string; author: string; why: string }[]; booksNote: string;
    resources: { title: string; why: string }[];
    solas: { sola: string; meaning: string; summary: string; ref: string; weeks: string }[];
    catechismAll: { week: number; n: number; q: string; a: string }[];
    confessions: { theme: string; weeks: string; wcf: string; lbcf: string }[];
    baptismQuestion: { westminster: string; baptist: string };
  };
  ntPlan: { day: number; date: string; ref: string; book: string }[];   // 364 entradas
}

interface Week {
  n: number; unit: number; title: string; subtitle: string;
  start: string; end: string; meeting: string;                     // datas do plano original
  keyVerse: { ref: string; url: string; text: string };
  beginner: string;                                                // "Para quem está começando"
  intro: string[];                                                 // HTML restrito: <b> <i> <u> <br>
  box: { title: string; text: string } | null;                    // quadros especiais (ex.: divórcio)
  quote: { text: string; author: string; note: string };           // "Vozes da Igreja"
  terms: { term: string; def: string }[];
  illustration: string;
  figures: string[];                                               // chaves de ContentPack.figures
  table: { title: string; header: string[]; rows: string[][] } | null;
  deeper: string[];                                                // "Para aprofundar"
  history: { title: string; text: string } | null;
  connections: { ot: string; nt: string; note: string; otText: Passage[]; ntText: Passage[]; otUrl: string; ntUrl: string }[];
  days: {
    index: 1|2|3|4|5|6|7; date: string; dayOfYear: number;         // 1..364
    theme: { ref: string; title: string; question: string; url: string; verses: Verse[]; commentary: string };
    nt: { ref: string; url: string; verses: Verse[] };
  }[];
  jesus: { situation: string; response: string };
  doctrine: string;
  catechism: { n: number; q: string; a: string };
  hardQuestion: { q: string; a: string } | null;
  questions: string[];
  couple: { talk: string; exercise: string };
  challenge: string; prayer: string;
  music: { open: Song; close: Song; week: Song[] };
  videos: { channel: string; query: string; url: string }[];
}
```
**Segurança:** os campos de texto podem conter apenas `<b>`, `<i>`, `<u>` e `<br>`. No app nativo, converta-os para `<Text>` aninhados com um parser próprio, de no máximo 40 linhas; **não** use WebView para texto. Na Web, faça escape de tudo e reabra apenas essas 4 tags (veja a função `rich()` no protótipo).

---

## 6. Modelo de dados do usuário

### 6.1 Local (SQLite)
```sql
CREATE TABLE profile (id TEXT PRIMARY KEY, name TEXT, role TEXT CHECK(role IN ('casal','discipulador','discipulo','sozinho')),
  start_date TEXT NOT NULL, font_scale REAL DEFAULT 1, theme TEXT DEFAULT 'system',
  reminder_daily TEXT, reminder_meeting TEXT, content_version TEXT, updated_at INTEGER);

CREATE TABLE progress (key TEXT PRIMARY KEY,          -- 'd99' tema, 'nt99' NT, 'enc15' encontro
  done INTEGER NOT NULL, done_at INTEGER, updated_at INTEGER, device_id TEXT, synced INTEGER DEFAULT 0);

CREATE TABLE note (key TEXT PRIMARY KEY,               -- 's15_d1_meditacao', 's15_notas_0', 's15_encontro'
  body TEXT NOT NULL DEFAULT '', scope TEXT NOT NULL DEFAULT 'private' CHECK(scope IN ('private','pair')),
  pair_id TEXT, updated_at INTEGER, device_id TEXT, synced INTEGER DEFAULT 0);

CREATE TABLE prayer (id TEXT PRIMARY KEY, pair_id TEXT, week INTEGER, text TEXT, answered_at INTEGER,
  answer_note TEXT, scope TEXT DEFAULT 'private', updated_at INTEGER, synced INTEGER DEFAULT 0);

CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, table_name TEXT, row_key TEXT, op TEXT, payload TEXT, created_at INTEGER);

CREATE VIRTUAL TABLE search USING fts5(kind, title, body, href UNINDEXED, tokenize='unicode61 remove_diacritics 2');
```
Chaves das anotações (iguais às do protótipo):
- `s{n}_d{i}_meditacao`: resposta à pergunta do dia;
- `s{n}_d{i}_nt`: frase que marcou na leitura do NT;
- `s{n}_encontro`: anotações do encontro (padrão `scope='pair'` quando há dupla);
- `s{n}_notas_0..3`, as 4 seções semanais:
  - 0 = o que Deus me ensinou;
  - 1 = dúvidas;
  - 2 = ressalvas / aprofundar;
  - 3 = oração.

### 6.2 Servidor (Supabase, v1.1)
```sql
create table profiles (id uuid primary key references auth.users on delete cascade,
  name text, role text, created_at timestamptz default now());

create table pairs (id uuid primary key default gen_random_uuid(), kind text check (kind in ('casal','discipulado')),
  start_date date not null check (extract(isodow from start_date) = 5),   -- sexta-feira
  invite_code text unique, invite_expires_at timestamptz, created_by uuid references profiles, created_at timestamptz default now());

create table pair_members (pair_id uuid references pairs on delete cascade, user_id uuid references profiles on delete cascade,
  role text check (role in ('discipulador','discipulo','conjuge')), share_progress boolean default false,
  joined_at timestamptz default now(), primary key (pair_id, user_id));

create table progress (user_id uuid references profiles on delete cascade, key text, done boolean, done_at timestamptz,
  updated_at timestamptz default now(), primary key (user_id, key));

create table notes (id uuid primary key default gen_random_uuid(), owner_id uuid references profiles on delete cascade,
  pair_id uuid references pairs on delete cascade, key text not null, scope text check (scope in ('private','pair')),
  body text not null default '', updated_at timestamptz default now(), updated_by uuid,
  unique (owner_id, key, scope));

create table prayers (...);   -- mesmo padrão de notes
create table meetings (pair_id uuid references pairs on delete cascade, week int, held_at date, present uuid[],
  primary key (pair_id, week));
```
**Row Level Security (obrigatório; escreva testes):**
- `notes` com `scope='private'`: apenas `owner_id = auth.uid()` pode ler ou escrever.
- `notes` com `scope='pair'`: qualquer membro de `pair_members` daquele `pair_id` pode ler ou escrever.
- `progress`: o dono pode ler e escrever. O parceiro **só lê**, e apenas se `pair_members.share_progress = true` para o dono.
- `pairs`: leitura pelos membros. A entrada na dupla é feita pela Edge Function `join_pair(code)`, que valida o código e a validade (48 h) e limita a dupla a **2 membros**.
- Líder ou pastor (v2): apenas a view agregada `pair_stats` (semana atual, encontros realizados). **Nunca** tem acesso a `notes` ou `prayers`.

### 6.3 Sincronização
- Toda gravação local vai para o `outbox`. O `SyncService` envia a fila quando há rede e o usuário está logado, e recebe mudanças por `updated_at > last_pull`.
- Conflito em anotação privada: vence a última gravação.
- Conflito em anotação compartilhada: se as duas versões mudaram desde a base, o app guarda as duas e mostra "Há duas versões desta anotação" com a opção de mesclar. Não é preciso CRDT para 2 pessoas.
- Realtime do Supabase em `notes` com `scope='pair'`, para que o encontro seja editado ao vivo.

---

## 7. Telas e navegação

Navegação:
- no celular: abas inferiores **Hoje, Semanas, NT, Buscar, Mais**;
- no tablet e no desktop: barra lateral.

O Expo Router usa estas rotas:

| Rota | Tela | Conteúdo |
|---|---|---|
| `/` | **Hoje** | Dia N de 364; título e referências do dia; botão "Ler as leituras de hoje"; versículo da semana; % concluído; próximo encontro; louvor da semana; "Para quem está começando". Antes da data de início, mostra a contagem regressiva. Depois do dia 364, mostra a conclusão e o certificado. |
| `/semanas` | **Semanas** | 8 unidades com a descrição e cartões das semanas (título, datas, barra de progresso). |
| `/semana/[n]` | **Estudo** | Versículo para memorizar (com modo treino); louvor; vídeos; "Para quem está começando"; Para começar; Vozes da Igreja; quadro especial; Palavras para entender; Ilustração; figuras (com zoom); tabela; Para aprofundar; História; Conexões AT↔NT com o texto. |
| `/semana/[n]/dia/[i]` | **Leitura do dia** | Texto do tema (com números de versículo); "Para entender o texto"; pergunta e anotação; ✓ tema; texto do NT; anotação; ✓ NT. Deslize para o lado para ir ao dia anterior ou seguinte. |
| `/semana/[n]/encontro` | **Encontro** | Louvor (abrir/encerrar); roteiro (tabela); O que Jesus faria; Doutrina; Catecismo; Pergunta difícil; perguntas; conversa a dois; exercício; desafio; oração; anotação compartilhada; ✓ encontro realizado. Tem o botão **"Modo encontro"**: tela cheia, um bloco por vez, letra grande e cronômetro opcional por bloco. |
| `/semana/[n]/notas` | **Anotações** | As 4 seções, com o indicador "privado / compartilhado". |
| `/nt` | **NT em um ano** | 52 cartões de 7 itens com checkbox e "ler". |
| `/buscar` | **Busca** | Campo; filtros (Bíblia, comentários, glossário, minhas anotações); resultados com trecho destacado. |
| `/mais` | **Mais** | Apêndices, Dupla, Ajustes, Sobre/Créditos. |
| `/mais/[apendice]` | Apêndices | glossário, versículos, profecias, eu-sou, parábolas, milagres, playlist, catecismo, confissões, livros, mapas, como-usar. |
| `/dupla` | **Dupla** (v1.1) | Criar dupla; convidar (código + link + compartilhar no WhatsApp); entrar com código; ver o parceiro; compartilhar progresso (liga/desliga); sair da dupla. |
| `/ajustes` | Ajustes | Nome, papel, data de início (somente sextas), lembretes, tamanho da letra, tema, exportar/importar, exportar PDF, apagar dados, conta. |
| `/onboarding` | Boas-vindas (3 passos) | 1) carta pastoral resumida; 2) "como você vai usar?" (casal / discipulador / discípulo / sozinho); 3) data de início e horário do lembrete. Combinados do casal se o papel for casal. |

### 7.1 Componentes
- `ScriptureBlock`: renderiza `Verse[]` com número do capítulo em destaque, versículo sobrescrito e texto justificado. Em telas de 900 px ou mais, usa 2 colunas.
- `CalloutBox`: variantes `navy` (doutrina), `gold` (comentário), `olive` (iniciante / Jesus), `wine` (conversa a dois), `purple` (vozes / história), `spotify` (verde) e `youtube` (vermelho).
- `NoteField`: textarea com autosave (400 ms), indicador "Salvo", ícone de privacidade e contador discreto.
- `CheckRow`: checkbox de 44 pt com rótulo.
- `SongChip`: abre o Spotify (o app nativo, se estiver instalado).
- `VideoChip`: abre a busca no YouTube.
- `RefLink`: abre o bible.com (NVI) no navegador.
- `WeekTabs`: Estudo / Leituras / Encontro / Anotações.
- `DayStrip`: chips com os 7 dias.
- `FigureViewer`: imagem com pinça para zoom e legenda.
- `MemorizeVerse`: oculta 1 a cada 3 palavras e, depois, 2 a cada 3; tocar mostra a palavra.
- `ProgressRing` / `ProgressBar`.

### 7.2 Links externos
| Destino | Formato atual | Como abrir |
|---|---|---|
| Spotify | `https://open.spotify.com/search/<consulta>` | `Linking.openURL`. O sistema oferece o app do Spotify. Futuro: substituir por IDs de faixa verificados (`spotify:track:<id>`) quando forem conferidos manualmente. |
| YouTube | `https://www.youtube.com/results?search_query=<canal + tema>` | `Linking.openURL`. Futuro: curadoria manual de vídeos específicos por semana. |
| Bíblia (outra tradução) | `https://www.bible.com/pt/bible/129/{LIVRO}.{cap}.NVI` | Navegador in-app (expo-web-browser). |

Deep links do próprio app: `conhecendojesus://semana/15/dia/3` e, na web, `https://<dominio>/semana/15/dia/3`. Os convites de dupla usam `conhecendojesus://dupla/entrar?c=ABC123`.

---

## 8. Notificações (locais)
- **Leitura diária**: horário escolhido (padrão 07:00), todos os dias. O texto vem do dia, por exemplo: "Hoje: Mateus 27 · Sexta-feira da Paixão".
- **Encontro**: sexta-feira, no horário escolhido (padrão 19:00), com um lembrete de preparo na quinta às 20:00 ("Amanhã é dia de encontro: semana 15, A Cruz").
- Reagendar 64 notificações em janela móvel (é o limite do iOS) sempre que o app abrir.
- Não enviar nada de madrugada. As notificações podem ser desligadas por tipo.

---

## 9. Design

Os tokens vêm do livro e já estão no protótipo:

| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `bg` | #FBF6EC | #121A24 | fundo creme / noite |
| `card` | #FFFFFF | #1B2633 | cartões |
| `ink` | #2B2B2B | #ECE6D8 | texto |
| `navy` | #1F3A5F | #8FB3DF | títulos, primária |
| `gold` | #9C7A12 | #E0BD4F | rótulos, comentário |
| `wine` | #8C2F39 | #E58A94 | referências bíblicas |
| `olive` | #5E7F3E | #9FC77A | progresso, iniciante |
| `line` | #E4DCCB | #2C3A4A | bordas |

Tipografia:
- Crimson Text 17 px (corpo, ×escala do usuário);
- Poppins 600 (títulos de 20 a 44 px);
- rótulos em Poppins 12 px, sem caixa alta.

Outras regras:
- Raio dos cartões: 14 pt. Espaçamento em múltiplos de 4.
- Leitura confortável: no máximo 70 caracteres por linha e altura de linha 1,6.
- Animações: apenas transições de 150 a 200 ms. Respeitar "reduzir movimento".

---

## 10. Acessibilidade
- Todas as imagens têm `accessibilityLabel`, com o título e a legenda da figura.
- Os números de versículo são lidos como "versículo 27". O `ScriptureBlock` expõe um texto acessível por versículo.
- Contraste AA nos dois temas (verifique com o `axe` na web).
- A escala de fonte do sistema é respeitada **e** existe a escala própria do app (0,9 a 1,3).
- Navegação completa por teclado na web, com foco visível dourado.
- Teste com TalkBack e VoiceOver em: Hoje → Leitura → marcar concluído → anotar.

---

## 11. Privacidade, LGPD e segurança
- **Dados pessoais:** nome, e-mail, anotações e pedidos de oração. As anotações sobre fé são **dados sensíveis** (convicção religiosa, LGPD art. 5º, II). Por isso:
  - o consentimento é explícito no onboarding da conta: "suas anotações ficam no seu aparelho; se você criar conta, elas são guardadas criptografadas para sincronizar";
  - a base legal é o consentimento (art. 11, I);
  - a conta e todos os dados podem ser apagados em Ajustes (exclusão real no servidor, em até 30 dias nos backups);
  - os dados podem ser exportados a qualquer momento (portabilidade).
- O Supabase fica na região `sa-east-1` (São Paulo). Usar TLS e criptografia em repouso. A coluna `notes.body` deve ser criptografada no cliente com uma chave derivada da conta (v1.2; documentar a perda de acesso se a pessoa esquecer a senha). Para anotações compartilhadas, usar uma chave da dupla trocada no pareamento.
- Sem rastreamento publicitário e sem SDKs de anúncios. Para analytics, usar apenas eventos anônimos e agregados (por exemplo, "semana aberta"), opcionais e nunca com texto.
- No Sentry, desativar o envio de breadcrumbs com texto e remover qualquer `body` dos dados enviados.
- **Proteção da dupla:** sair da dupla é imediato e unilateral. O parceiro deixa de ver o progresso e as anotações compartilhadas futuras, e o app avisa: "As anotações já compartilhadas continuam com o outro". Há um link visível para "Precisa de ajuda?" com orientação pastoral. O livro já trata de abuso e de limites, então o app não deve facilitar controle de uma pessoa sobre a outra. Por isso o progresso do discípulo fica **desligado por padrão**.
- Bloqueio opcional do app com biometria (expo-local-authentication) para quem guarda anotações íntimas.

---

## 12. Licenças e créditos (tela "Sobre" obrigatória)
- **Bíblia Livre (BLIVRE)**, © Diego Santos, Mario Sérgio e Marco Teles, fev. 2018, licença **CC BY 4.0 Brasil**. A atribuição é obrigatória em "Sobre" e no rodapé de cada texto bíblico (a frase "Texto bíblico: Bíblia Livre (CC BY 4.0)" basta). Mudanças no texto (só normalização) devem ser indicadas.
- Breve Catecismo de Westminster: tradução própria. O original é de domínio público.
- Confissões de Westminster e de 1689: domínio público; o app só faz referências.
- Citações de "Vozes da Igreja": autores em domínio público (Agostinho, Lutero, Calvino, Spurgeon etc.).
- Figuras e mapas: produção própria (matplotlib), com os mesmos direitos do livro.
- Fontes Crimson Text e Poppins: SIL Open Font License.
- Músicas e vídeos: o app **não reproduz** conteúdo; só faz links para Spotify e YouTube.
- NVI: apenas links externos para o bible.com. **Não** embutir o texto (exige licença da Biblica / SBB).

---

## 13. Desempenho
- `content.json` tem 2,5 MB. Carregá-lo uma vez e mantê-lo em memória como um objeto congelado. Nas listas, usar `FlashList`.
- Gerar o índice FTS no primeiro uso, em segundo plano, com progresso. Ele tem cerca de 3 mil documentos, e a geração deve levar menos de 2 s em um aparelho médio. Gravar `content_version` e reindexar só quando a versão mudar.
- Meta de partida a frio abaixo de 2 s, com a tela Hoje aparecendo antes do índice ficar pronto.
- Tamanho do app abaixo de 25 MB.

---

## 14. Testes

| Tipo | O que cobre |
|---|---|
| Unidade | `dateForDay(start, dayOfYear)`; `currentDay(today, start)` nos limites (antes, dia 1, dia 364, depois); parser de `rich()`; chaves de anotação; import/export (incluindo o backup do protótipo `{"app":"conhecendo-jesus-52","version":1,"data":{...}}`). |
| Conteúdo | `validate-content.ts`: 52 semanas; 7 dias cada; `dayOfYear` contínuo de 1 a 364; todo `verses` não vazio; `ntPlan` com 364 entradas cobrindo Mateus 1 a Apocalipse 22; todas as figuras existem; todos os links começam com https. |
| Componentes | `NoteField` (autosave, indicador), `CheckRow`, `ScriptureBlock` (capítulos que mudam no meio). |
| RLS | Script SQL com usuários A, B (dupla) e C (estranho): C não lê nada; B não lê anotação privada de A; B lê o progresso de A só com `share_progress`; uma dupla não aceita um 3º membro. |
| E2E | Onboarding → Hoje → ler o dia → anotar → reabrir o app (persistiu) → buscar a anotação → exportar → apagar dados → importar (voltou). Também: criar dupla em A, entrar em B por código e editar a anotação do encontro ao vivo. |
| Acessibilidade | axe (web); revisão manual com TalkBack e VoiceOver. |

---

## 15. Entrega e publicação
- **Web/PWA:** `npx expo export -p web` gera o build, que é publicado em Vercel, Netlify ou Cloudflare Pages. O manifest e o service worker permitem instalar o app e usá-lo offline. Essa é a forma mais simples de "enviar o app" para outras duplas: basta um link.
- **Android:** EAS Build gera um `.aab` para a Play Store (teste interno, depois aberto). Também é possível gerar um `.apk` para distribuir direto a grupos da igreja.
- **iOS:** EAS Build, TestFlight para testadores da igreja e depois a App Store. Exige conta Apple Developer (US$ 99 por ano).
- **Nome nas lojas:** "Conhecendo Jesus: 52 semanas". Categoria: Livros / Estilo de vida. Classificação: livre.
- **Política de privacidade** publicada na web (obrigatória para as lojas), com base na seção 11.
- O pacote é o mesmo para todos: cada dupla define a própria data de início.

---

## 16. Plano de implementação (fases com prompts para o Claude Code)

> Regra geral para todas as fases: TypeScript estrito, sem `any`. Faça um commit por tarefa. Rode `npm test` e `npm run lint` ao final de cada fase. Siga o protótipo como referência visual e de comportamento.

### Fase 0: Fundação (1 a 2 dias)
**Prompt:**
"Leia SPEC.md (seções 4, 5 e 9) e o protótipo em `prototipo/`. Crie um app Expo (TypeScript, Expo Router) chamado `conhecendo-jesus`, com ESLint, Prettier, Jest e as fontes Crimson Text e Poppins. Copie `prototipo/data/content.json` para `assets/content/content.json` e as imagens para `assets/content/img/`. Implemente `src/content/schema.ts` (Zod, seção 5.3), `src/content/repo.ts` (carrega, valida e congela o pacote) e `scripts/validate-content.ts`. Crie o tema com os tokens da seção 9, para claro e escuro. Adicione um workflow do GitHub Actions que roda lint, testes e validação de conteúdo."
**Aceite:** `npm run validate-content` passa; o app abre nas 3 plataformas mostrando o título; o CI fica verde.

### Fase 1: Leitura offline (3 a 5 dias)
**Prompt:**
"Implemente as telas da seção 7: Hoje, Semanas, Estudo, Leitura do dia, Encontro, NT e Mais/Apêndices. Use os componentes da seção 7.1 e o cálculo de datas relativas da seção 4.3 (por enquanto, startDate = 2026-12-18 fixo em `src/config.ts`). Renderize texto rico com um parser seguro (somente b, i, u, br). Abra os links externos como na seção 7.2. Use abas inferiores no celular e barra lateral com 900 px ou mais."
**Aceite:**
- Todas as rotas abrem sem erro para as semanas 1 a 52.
- A semana 15, dia 1, mostra Mateus 27.27-56 com os números de versículo.
- Os links do Spotify abrem.
- Os testes de `currentDay` passam.

### Fase 2: Dados do usuário (3 a 4 dias)
**Prompt:**
"Implemente o banco local da seção 6.1 com expo-sqlite e Drizzle, incluindo migrações. Crie `NoteField` com autosave, `CheckRow`, o progresso na Hoje e em Semanas, e as 4 anotações semanais. Implemente Ajustes (nome, papel, data de início só às sextas, escala de fonte, tema), exportar/importar JSON (compatível com o backup do protótipo, seção 14) e exportar as anotações em PDF com expo-print."
**Aceite:** o E2E 'anotar → fechar → reabrir' passa nas 3 plataformas; importar o backup do protótipo restaura as anotações.

### Fase 3: Busca, memorização e onboarding (2 a 3 dias)
**Prompt:**
"Crie o índice FTS5 da seção 6.1 com o conteúdo e as anotações, com filtros e trecho destacado. Implemente `MemorizeVerse`, o onboarding de 3 passos (seção 7) e o 'Modo encontro' em tela cheia."
**Aceite:** buscar 'graca' encontra 'graça'; uma anotação aparece na busca menos de 1 s depois de salva; o onboarding grava o perfil.

### Fase 4: Notificações e PWA (2 dias)
**Prompt:**
"Implemente a seção 8 com expo-notifications (janela móvel de 64). Na web, configure o manifest e o service worker para uso offline (Workbox, precache do content.json e das imagens)."
**Aceite:** os lembretes aparecem no Android e no iOS; a PWA abre offline depois da primeira visita.

### Fase 5: Acessibilidade, testes e lançamento do MVP (3 dias)
**Prompt:**
"Faça a auditoria da seção 10, corrija as falhas e complete os testes da seção 14 (exceto RLS). Configure EAS (development, preview e production), a tela Sobre/Créditos (seção 12) e a política de privacidade."
**Aceite:**
- Nenhuma violação do axe.
- Os builds de preview geram APK e TestFlight.
- A web está publicada.
- **MVP lançado.**

### Fase 6: Conta, dupla e sincronização (v1.1; 5 a 8 dias)
**Prompt:**
"Crie o projeto Supabase (sa-east-1) com o schema e as políticas RLS da seção 6.2 em migrações SQL, os testes RLS da seção 14 e a Edge Function `join_pair`. No app: login por link mágico e Apple/Google; tela Dupla (criar, convidar por código e link, entrar, compartilhar progresso, sair); `SyncService` com outbox (seção 6.3); realtime na anotação do encontro; indicadores de privado/compartilhado."
**Aceite:** os testes RLS passam; duas contas em aparelhos diferentes editam o encontro ao vivo; sair da dupla corta o acesso na hora.

### Fase 7: Discipulador (v1.2; 3 a 5 dias)
**Prompt:**
"Crie o painel do discipulador (várias duplas), o registro de presença (`meetings`), o 'modo preparar' do próximo encontro e a criptografia no cliente das anotações (seção 11)."

### Fase 8: Pacotes de conteúdo (v2.0)
**Prompt:**
"Implemente o download de pacotes de conteúdo versionados e assinados (seção 5.2), com uma biblioteca de planos e migração de anotações por chave."

**Estimativa total do MVP (fases 0 a 5):** 3 a 4 semanas de uma pessoa trabalhando com o Claude Code. A v1.1 leva mais 1 a 2 semanas.

---

## 17. CLAUDE.md (copie para a raiz do repositório)
```markdown
# Conhecendo Jesus — regras do projeto
- Leia SPEC.md antes de qualquer tarefa; ele é a fonte da verdade.
- Idioma da interface: português do Brasil. Tom pastoral, gentil, sem culpa ("Recomece de onde parou").
- Conteúdo vem só de assets/content/content.json. Nunca escreva texto bíblico ou doutrinário no código.
- Não altere content.json à mão: ele é gerado por conteudo/export_json.py.
- Texto rico: só <b>, <i>, <u>, <br>. Nunca dangerouslySetInnerHTML com conteúdo não escapado.
- Anotações são privadas por padrão. Qualquer mudança em RLS exige teste em supabase/tests.
- Nenhum dado de anotação em logs, analytics ou Sentry.
- Chaves de anotação e progresso são estáveis (ver SPEC 6.1). Não renomeie.
- Datas: sempre relativas à startDate (SPEC 4.3); use date-fns com datas locais, nunca toISOString para "hoje".
- Acessibilidade: alvos de toque ≥ 44, accessibilityLabel em todo ícone e imagem.
- Cada fase termina com npm test, npm run lint e npm run validate-content verdes.
```

---

## 18. Estrutura de pastas alvo
```
conhecendo-jesus/
  app/                         # Expo Router
    (tabs)/index.tsx           # Hoje
    (tabs)/semanas.tsx
    (tabs)/nt.tsx
    (tabs)/buscar.tsx
    (tabs)/mais/index.tsx
    mais/[apendice].tsx
    semana/[n]/index.tsx       # Estudo
    semana/[n]/dia/[i].tsx
    semana/[n]/encontro.tsx
    semana/[n]/notas.tsx
    dupla/index.tsx  dupla/entrar.tsx
    ajustes.tsx  sobre.tsx  onboarding.tsx
    _layout.tsx
  src/
    content/ schema.ts repo.ts rich.tsx
    domain/  plan.ts (datas) progress.ts notes.ts search.ts
    db/      schema.ts migrations/ client.ts
    sync/    outbox.ts service.ts supabase.ts
    notifications/ schedule.ts
    ui/      tokens.ts ScriptureBlock.tsx CalloutBox.tsx NoteField.tsx CheckRow.tsx SongChip.tsx ...
  assets/content/ content.json img/*.webp
  supabase/ migrations/*.sql functions/join_pair/ tests/rls.sql
  scripts/ validate-content.ts
  conteudo/                    # gerador Python (fonte única do livro e do app)
  prototipo/                   # referência HTML
  e2e/ (Maestro + Playwright)
  SPEC.md  CLAUDE.md  app.json  eas.json
```

---

## 19. Critérios de aceite do produto (MVP)
1. Uma pessoa instala o app, escolhe "casal", define a sexta de início e lê o dia 1 **sem internet**.
2. Os 364 dias têm o texto do tema e o do NT completos no app. Nenhum dia exige abrir outra Bíblia.
3. As anotações persistem depois de fechar o app, reiniciar o aparelho e atualizar a versão do conteúdo.
4. A busca encontra palavras sem acento em texto bíblico, comentários, glossário e anotações.
5. O encontro de sexta tem louvor de abertura e de encerramento com links que abrem o Spotify.
6. O backup exportado pode ser restaurado em outro aparelho.
7. A atribuição da Bíblia Livre está visível em Sobre e junto ao texto bíblico.
8. As 3 plataformas passam no E2E principal, e a web funciona offline.

---

## 20. Riscos e mitigação
| Risco | Mitigação |
|---|---|
| Links de busca do Spotify e do YouTube levam a um resultado errado | Curadoria manual por semana (planilha) e troca por IDs fixos em um pacote de conteúdo patch. |
| Apple rejeitar o app por ser "um livro" | Destacar as funções interativas (anotações, dupla, lembretes, busca). Se necessário, lançar primeiro como PWA. |
| Uso controlador na dupla (um vigia o outro) | Progresso desligado por padrão para o discípulo; saída unilateral; orientação pastoral visível. |
| Perda de anotações | Autosave, exportação fácil, sincronização opcional e lembrete mensal de backup para quem não tem conta. |
| Divergências doutrinárias levantadas por igrejas | O conteúdo já foi revisado (Westminster e 1689). Manter o canal "Sugerir correção" (formulário) e corrigir por pacote de conteúdo. |
| Licença de tradução bíblica | Usar só a BLIVRE embutida; outras traduções apenas por link. |

---

## 21. Glossário técnico
- **Pacote de conteúdo**: o `content.json` mais as imagens; imutável e versionado.
- **Dupla (pair)**: duas contas que compartilham a data de início e as anotações do encontro.
- **Outbox**: fila local de mudanças que ainda não foram enviadas ao servidor.
- **RLS**: Row Level Security, regras do Postgres que decidem quem lê cada linha.
- **OTA**: atualização over-the-air, que entrega JS e conteúdo sem passar pela loja.

---

## 22. Implementado: versão web com login (v1.0-web)

**Decisão:** antes da versão nativa, foi publicada uma versão web com **conta própria**: usuário e senha, servidor Node + Express + Postgres (Supabase), publicado na Vercel. Ela atende ao pedido de que cada pessoa entre com seu usuário e senha e tenha as etapas salvas. Ela também serve de backend para o app Expo no futuro.

| Item | Onde | Observação |
|---|---|---|
| Cadastro, login, logout | `server/app.js` (`/api/auth/*`) | O usuário tem de 3 a 32 caracteres `[a-z0-9._-]` e a senha, no mínimo 8. São 8 tentativas por 15 min (por IP e usuário). |
| Sessão | Cookie `cj_sess` com HttpOnly e SameSite=Lax | 30 dias, renovada com o uso. O banco guarda só o hash SHA-256 do token. |
| Senhas | scrypt (N=16384, r=8, p=1), salt de 16 bytes | |
| Troca de senha | `PUT /api/auth/password` | Desconecta os outros aparelhos. |
| Apagar conta | `DELETE /api/account` | Exige a senha e apaga tudo em cascata (LGPD). |
| Progresso | `progress(user_id, key, done)` | Chaves `d1-364`, `nt1-364`, `enc1-52`. |
| Anotações | `notes(user_id, key, body)` | Mesmas chaves da seção 6.1; no máximo 20 mil caracteres. |
| Etapa em andamento | `users.settings.lastRoute` e `lastAt` | O cartão "Continuar de onde parei" aparece na tela Hoje. |
| Perfil e ajustes | `users.name`, `role` e `settings.fs` | |
| Sem conexão | `web/app.js`: fila `cj52:pending:<usuário>` mais uma cópia local | A fila é enviada quando a conexão volta. |
| Migração do protótipo | `POST /api/state/import` | Importa dados de `localStorage['cj52:v1']` sem apagar o que já está na conta. |
| Testes | `tests/api.test.js` (16 testes) | Inclui isolamento entre usuários, CSRF, limite de tentativas e exclusão de conta. |

Ainda não existe (próximos passos sugeridos, em ordem):
1. Recuperação de senha. Hoje não há e-mail cadastrado. As opções são um campo de e-mail opcional com link de redefinição, ou um painel de administrador que gera uma senha temporária.
2. Dupla (seção 3, v1.1): parear duas contas por código, com anotação do encontro compartilhada.
3. Data de início por usuário: hoje o plano segue `meta.start` (18/12/2026) para todos. A data deve passar para `settings.startDate`, com as datas relativas descritas na seção 4.3.
4. PWA: manifest e service worker para instalar o app e usá-lo offline.
5. Notificações de leitura diária e de encontro.
6. App nativo (Expo) consumindo esta mesma API.
