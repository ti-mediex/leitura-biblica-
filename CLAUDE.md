# Conhecendo Jesus — regras do projeto

- Leia o CONTINUAR.md (estado atual e próximas tarefas), o README.md (o que existe hoje) e o SPEC.md (para onde o produto vai) antes de qualquer tarefa.
- A interface é em português do Brasil, com tom pastoral, gentil e sem culpa (por exemplo: "Recomece de onde parou").
- Todo conteúdo bíblico e doutrinário vem de `web/data/content.json`. Nunca escreva esse tipo de texto no código.
- Não edite `content.json` à mão: ele é gerado por `conteudo/export_json.py`, que é a fonte única do livro e do app.
- Texto rico permitido: só `<b>`, `<i>`, `<u>` e `<br>`. Escape todo o resto (veja `rich()` em `web/app.js`).
- A CSP não permite scripts inline: todo JS fica em arquivos `.js`.
- No front-end, os toques passam por `act()` em `web/app.js`. O visualizador do iPhone bloqueia links internos, então nunca dependa só de `href="#..."`. Botões de ação não ficam dentro de `<form>`; botões de formulário usam `type="submit"`.
- As chaves de progresso e de anotação são estáveis (veja o README, seção API). Não as renomeie: há dados de usuários nelas.
- As anotações são privadas. Nenhum texto de anotação pode aparecer em logs, em analytics ou em mensagens de erro.
- Toda rota nova da API precisa ter:
  - validação de entrada;
  - `requireAuth` quando ler ou gravar dados do usuário;
  - teste em `tests/`, incluindo o teste de isolamento entre usuários.
- Senhas usam apenas `hashPassword` e `verifyPassword` (scrypt). Nunca devolva `pass` em respostas.
- Mudanças no banco entram como uma nova migração no fim do array `MIGRATIONS` em `server/db.js`. Nunca altere uma migração existente.
- Antes de cada commit, `npm test` precisa passar.
- Datas: use datas locais. Nunca use `toISOString` para obter o dia de "hoje".
- Acessibilidade: áreas de toque com pelo menos 44 px, rótulos em todos os campos e foco visível.
