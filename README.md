# Conhecendo Jesus: 52 semanas a dois

Este é um app de discipulado de 52 semanas, feito para casais, para um discipulador com seu discípulo ou para quem quer fazer sozinho. Cada semana tem:
- leituras diárias, com o texto bíblico já impresso no app;
- o Novo Testamento inteiro em um ano;
- estudos, encontros semanais e louvores;
- espaço para anotações.

Cada pessoa **entra com o próprio e-mail ou telefone e uma senha**. Ficam salvos na conta:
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

Sem `DATABASE_URL`, o app usa um Postgres embutido (PGlite) gravado em `var/pgdata`: serve para experimentar no computador, sem afetar o banco de verdade.

## Conectar ao Supabase

Os dados ficam no projeto `conhecendo-jesus` do Supabase (região São Paulo), no esquema `cj`. O servidor conecta com o papel `cj_app`, que só enxerga esse esquema. As tabelas já foram criadas.

1. **Senha do `cj_app`.** No painel do Supabase, abra o *SQL Editor* e defina uma senha nova, longa e só com letras e números:
   ```sql
   alter role cj_app password 'ESCOLHA-UMA-SENHA-LONGA';
   ```
2. **Endereço.** Em *Connect*, copie a conexão **Session pooler** e troque o usuário `postgres.<ref>` por `cj_app.<ref>` e a senha pela do passo 1:
   ```
   postgresql://cj_app.oyrhydbxflndjxznubhl:SENHA@aws-X-sa-east-1.pooler.supabase.com:5432/postgres
   ```
3. **Certificado.** Em *Database › Settings › SSL Configuration*, baixe o certificado (`prod-ca-2021.crt`). O app sempre verifica o certificado do servidor.
4. **Rodar:**
   ```bash
   DATABASE_URL='postgresql://...' DATABASE_CA_CERT=./prod-ca-2021.crt npm start
   ```

Nunca grave a senha nem a `DATABASE_URL` no repositório.

| Variável | Padrão | Para quê |
|---|---|---|
| `DATABASE_URL` | — | conexão do Postgres; **obrigatória** em produção |
| `DATABASE_CA_CERT` | — | certificado do servidor: caminho do arquivo ou o próprio conteúdo PEM |
| `PGLITE_DIR` | `var/pgdata` | pasta do banco local, quando não há `DATABASE_URL` |
| `PORT` | `3000` | porta do servidor |
| `NODE_ENV` | — | use `production` em produção: liga o cookie `Secure` e o HSTS (exige HTTPS) |
| `TRUST_PROXY` | — | use `1` quando o app estiver atrás de um proxy ou balanceador (Render, Railway, Nginx) |

### Docker
```bash
docker build -t conhecendo-jesus .
docker run -p 3000:3000 -e DATABASE_URL -e DATABASE_CA_CERT="$(cat prod-ca-2021.crt)" conhecendo-jesus
```

### Hospedagem
O app roda em qualquer serviço que execute Node.js, como Render, Railway, Fly.io ou uma VPS. Os dados ficam no Supabase, então não é preciso disco persistente.
- Configure `DATABASE_URL`, `DATABASE_CA_CERT`, `NODE_ENV=production` e `TRUST_PROXY=1`.
- O limite de tentativas de login fica na memória do processo: rode uma única cópia do servidor.

#### Vercel
O projeto `conhecendo-jesus` na Vercel já está ligado a este repositório e publica o `Dockerfile` a cada push. Para o app funcionar, em *Settings*:
- *Environment Variables*, no ambiente **Production** (assim as prévias de PR não mexem nos dados de verdade, e por isso elas não abrem):
  - `DATABASE_URL` e `DATABASE_CA_CERT` (marque como sensíveis; o certificado pode ser colado inteiro);
  - `PORT=3000` (sem ela a Vercel procura o app na porta 80);
  - `TRUST_PROXY=1` (sem ela todos os visitantes parecem vir do mesmo lugar e dividem o limite de cadastros).
- *Functions › Function Region*: **São Paulo (gru1)**, perto do banco.
- Depois, faça um *Redeploy* e abra `/api/health`: deve responder `{"ok":true}`.

A Vercel pode rodar mais de uma cópia do app; nesse caso o limite de tentativas de login vale por cópia, e fica mais fraco.

### Testar contra um Postgres de verdade
```bash
TEST_DATABASE_URL=postgresql://cj_app:senha@localhost:5432/postgres npm test
```
O banco de teste precisa ter o esquema `cj` e é **esvaziado** no começo; por isso os testes só aceitam um endereço local.

## Estrutura

```
server/      API e servidor (Express + Postgres)
  app.js       rotas: cadastro, login, sessão, progresso, anotações, importação
  security.js  senhas (scrypt), tokens, validações, limite de tentativas
  db.js        conexão com o Postgres e migrações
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
| POST | `/auth/register` | `{username, password, name?, role?}`. `username` é um e-mail ou um telefone. Cria a conta e já entra. São até 20 tentativas por hora por rede. |
| POST | `/auth/login` | `{username, password}`. Após 8 erros em 15 min, bloqueia temporariamente (429). |
| POST | `/auth/logout` | Encerra a sessão. |
| GET | `/me` | Usuário conectado. |
| PUT | `/auth/password` | `{current, next}`. Troca a senha e desconecta os outros aparelhos. Depois de entrar com senha temporária, basta `{next}`. |
| POST | `/admin/find-user` | Só administrador. `{username}`. Devolve `{username, name}`. |
| POST | `/admin/reset-password` | Só administrador. `{username}`. Gera a senha temporária e desconecta a pessoa. |
| DELETE | `/account` | `{password}`. Apaga a conta e todos os dados. |
| GET | `/state` | `{checks, notes, profile, settings}`. |
| PATCH | `/state` | Grava só o que mudou: `{checks?: {d12: true}, notes?: {"s2_notas_0": "texto"}, profile?, settings?: {fs, lastRoute, lastAt, start, reading}}`. `start` (AAAA-MM-DD) é o início do plano da pessoa; `reading` é `completo`, `estudo` ou `encontro`. Uma anotação vazia é apagada. |
| POST | `/state/import` | Importa um backup ou os dados salvos no aparelho sem apagar o que já está na conta. |

**Usuário:** e-mail (guardado em minúsculas) ou telefone. O telefone do Brasil vai com DDD e é guardado como `+5511987654321`, então `(11) 98765-4321` e `11987654321` são a mesma conta. De outros países, comece com `+`. O app **não confirma** que o e-mail ou o telefone é da pessoa (não envia código).

## Recuperação de senha
Não usa e-mail nem SMS. Quem administra o app abre **Mais › Administração**, procura a conta pelo e-mail ou telefone e gera uma **senha temporária**. Ela vale por 24 horas, abre uma única sessão e obriga a pessoa a criar uma senha nova antes de ver qualquer dado.

Como o app não confirma quem é o dono do e-mail ou telefone, só redefina quando tiver certeza de quem está pedindo. Quem administra consegue, ao redefinir, entrar na conta e ver as anotações; a pessoa percebe porque a senha antiga deixa de funcionar.

Pela linha de comando (com `DATABASE_URL` definida; sem ela, vale o banco local, com o servidor parado):

```bash
npm run create-admin -- email@exemplo.com     # dá o papel de administrador a uma conta que já existe
```

```bash
npm run reset-password -- "(11) 98765-4321"   # senha temporária, por exemplo se o administrador esquecer a dele
```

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
- **Músicas e vídeos:** o app apenas faz links para o YouTube.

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
