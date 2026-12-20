# Conhecendo Jesus: 52 semanas a dois

Este é um app de discipulado de 52 semanas, feito para casais, para um discipulador com seu discípulo ou para quem quer fazer sozinho. Cada semana tem:
- leituras diárias, com o texto bíblico já impresso no app;
- o Novo Testamento inteiro em um ano;
- estudos, encontros semanais e louvores;
- espaço para anotações.

Cada pessoa **entra com o próprio usuário e senha**. Ficam salvos na conta:
- as leituras marcadas;
- os encontros realizados;
- as anotações;
- a etapa em que a pessoa parou.

Esses dados aparecem em qualquer aparelho em que ela entrar.

## Como rodar

Requisitos: Node.js 20 ou mais recente.

```bash
npm install
npm start            # http://localhost:3000
npm test             # testes automatizados da API
```

| Variável | Padrão | Para quê |
|---|---|---|
| `PORT` | `3000` | porta do servidor |
| `DATABASE_URL` | — | endereço do Postgres (Supabase). Sem ela, o app usa o PGlite, um Postgres embutido que guarda os dados na pasta `DB_PATH` |
| `DB_PATH` | `var/pgdata` | pasta do PGlite, usada só quando não há `DATABASE_URL` (precisa ficar num disco persistente) |
| `DATABASE_CA` | — | opcional: certificado raiz do Supabase, para verificar o servidor do banco por completo |
| `NODE_ENV` | — | use `production` em produção: liga o cookie `Secure` e o HSTS (exige HTTPS) |
| `TRUST_PROXY` | — | use `1` quando o app estiver atrás de um proxy ou balanceador (Render, Railway, Nginx) |

### Docker
```bash
docker build -t conhecendo-jesus .
docker run -p 3000:3000 -v cj-dados:/data conhecendo-jesus
```

### Hospedagem na Vercel (link oficial)
O app está publicado em **https://conhecendo-jesus.vercel.app**. Cada push na branch ligada ao projeto atualiza esse mesmo link.
- A Vercel serve os arquivos de `web/` pela CDN, e a função `api/index.js` atende as rotas `/api/*` (veja `vercel.json`).
- Os dados ficam no **Postgres do Supabase**, no esquema `cj`, acessado por um papel próprio (`cj_app`) que só enxerga esse esquema. O esquema não é exposto pela API pública do Supabase.
- A variável `DATABASE_URL` (configurada na Vercel, nunca no código) aponta para o *pooler* do Supabase (porta 6543).
- As tabelas são criadas sozinhas no primeiro acesso, pelas migrações de `server/db.js`.
- Para conferir depois de um deploy: `/api/health` (servidor) e `/api/health/db` (banco).

### Outras hospedagens
O app também roda em qualquer serviço Node.js: com `DATABASE_URL` apontando para um Postgres, ou sem ela, usando o PGlite numa pasta de disco persistente (Render com Disk, Railway com Volume, Fly com Volume ou uma VPS).
- Configure `NODE_ENV=production` e `TRUST_PROXY=1`.
- Sem `DATABASE_URL`, **não** use serviços serverless sem disco: o PGlite perderia os dados.

## Estrutura

```
server/      API e servidor (Express + Postgres)
api/index.js função da Vercel (usa o mesmo server/app.js)
  app.js       rotas: cadastro, login, sessão, progresso, anotações, importação
  security.js  senhas (scrypt), tokens, validações, limite de tentativas
  db.js        banco (Postgres/Supabase ou PGlite) e migrações
  ratelimit.js limite de tentativas guardado no banco
  headers.js   cabeçalhos de segurança (os mesmos do vercel.json)
web/         app (HTML + JS sem build) e conteúdo
  index.html, app.js
  data/content.json   todo o conteúdo das 52 semanas (gerado)
  img/*.webp          mapas e diagramas (gerados)
tests/       testes da API (node --test)
conteudo/    gerador Python do livro em PDF e do content.json (fonte única do conteúdo)
SPEC.md      especificação completa do produto (versão nativa com Expo etc.)
CLAUDE.md    regras para desenvolver com o Claude Code
```

## API

Todas as rotas ficam em `/api` e usam JSON. A sessão é guardada num cookie `cj_sess` com HttpOnly e SameSite=Lax, válido por 30 dias e renovado enquanto a pessoa usa o app.

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/register` | `{username, password, name?, role?}`. Cria a conta e já entra. |
| POST | `/auth/login` | `{username, password}`. Após 8 erros em 15 min, bloqueia temporariamente (429). |
| POST | `/auth/logout` | Encerra a sessão. |
| GET | `/me` | Usuário conectado. |
| PUT | `/auth/password` | `{current, next}`. Troca a senha e desconecta os outros aparelhos. |
| DELETE | `/account` | `{password}`. Apaga a conta e todos os dados. |
| GET | `/state` | `{checks, notes, profile, settings}`. |
| PATCH | `/state` | Grava só o que mudou: `{checks?: {d12: true}, notes?: {"s2_notas_0": "texto"}, profile?, settings?: {fs, lastRoute, lastAt}}`. Uma anotação vazia é apagada. |
| POST | `/state/import` | Importa um backup ou os dados salvos no aparelho sem apagar o que já está na conta. |

Chaves usadas:
- **Leituras e encontros:** `d1`…`d364` (leitura do tema), `nt1`…`nt364` (Novo Testamento) e `enc1`…`enc52` (encontro realizado).
- **Anotações:**
  - `s{1-52}_d{1-7}_meditacao` e `s{1-52}_d{1-7}_nt`;
  - `s{1-52}_encontro`;
  - `s{1-52}_notas_{0-3}`.

## Segurança
- **Senhas:** guardadas com scrypt e salt aleatório; nunca em texto.
- **Sessões:** o token é aleatório, de 256 bits, e o banco guarda apenas o hash SHA-256 dele.
- **Login:** a mensagem de erro é a mesma para usuário inexistente e para senha errada, e há limite de tentativas no login e no cadastro.
- **Proteção contra CSRF:** cookie SameSite=Lax, verificação de `Origin` e exigência de JSON.
- **Cabeçalhos:** CSP restritiva, sem scripts inline, mais `X-Frame-Options` e `nosniff`.
- **Isolamento:** cada usuário só lê e grava os próprios dados, e isso tem teste automatizado.

## Licenças do conteúdo
- **Texto bíblico:** Bíblia Livre (BLIVRE), © Diego Santos, Mario Sérgio e Marco Teles, fev. 2018, licença CC BY 4.0 Brasil.
- **Catecismo e confissões:** Breve Catecismo e confissões reformadas de domínio público; a tradução do Catecismo é própria.
- **Figuras:** produção própria.
- **Músicas e vídeos:** o app apenas faz links para Spotify e YouTube.

## Regerar o conteúdo
```bash
# 1) baixe BLIVRE.json (release de github.com/damarals/biblias) para biblias/BLIVRE.json
# 2) instale: pip install reportlab matplotlib pillow
cd conteudo
python3 figures.py && python3 figures2.py   # gera conteudo/fig/*.png
python3 export_json.py                       # atualiza web/data/content.json e web/img/
python3 build2.py                            # (opcional) gera o livro em PDF
```
Se as fontes Crimson Text e Poppins não estiverem em `/usr/share/fonts/truetype/google-fonts/`, defina `FONTS_DIR`.
