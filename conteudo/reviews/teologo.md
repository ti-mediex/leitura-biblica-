# Revisão teológica e bíblica — "Conhecendo Jesus: 52 semanas"

Revisor: professor de Teologia Bíblica (seminário reformado) e pastor sênior.
Arquivos lidos: content1.py (1–10), content2.py (11–22), content3.py (23–36), content4.py (37–52), appendices.py. Também conferi figures.py (dados de mapas, linha do tempo e Semana Santa) e as letras dos apêndices em build.py.

Avaliação geral: o livro é doutrinariamente sólido e está bem alinhado a Westminster e à Confissão Batista de 1689. As datas do calendário litúrgico de 2027 estão **todas corretas**: Páscoa em 28/03, Domingo de Ramos em 21/03, Sexta da Paixão em 26/03, Ascensão em 06/05 e Pentecostes em 16/05. A semana 1 começa na sexta, 18/12/2026; Natal, Ano Novo e o encerramento em 17/12/2027 caem nos dias indicados. Os capítulos das confissões citados (WCF e 1689) estão corretos, e as perguntas do Breve Catecismo estão bem numeradas.

Os problemas abaixo são localizados. Estão em ordem de prioridade dentro de cada seção.

---

## 0. As 12 correções mais importantes (fazer primeiro)

1. **Semana 8, os "três usos da lei" atribuídos a Calvino estão errados.** Calvino (Institutas II.7.6-12) fala em: (1) espelho/pedagógico, que convence do pecado e leva a Cristo; (2) **civil/freio**, que restringe o mal na sociedade (1 Tm 1.9-10); (3) normativo/regra de vida para o crente. O texto funde o 1º e o 2º ("espelho" e "aio" são o mesmo uso) e omite o uso civil.
2. **Semana 2, key_text (2 Tm 3.16).** A forma da ARC, "Toda Escritura divinamente inspirada é proveitosa", permite ler que só parte da Escritura é inspirada, justamente na semana sobre a autoridade bíblica. Use a ACF: "Toda a Escritura é divinamente inspirada, e proveitosa para ensinar, para redarguir, para corrigir, para instruir em justiça; para que o homem de Deus seja perfeito, e perfeitamente instruído para toda a boa obra."
3. **Semanas 14 e 34 têm o mesmo versículo-chave (Marcos 10.45).** Mantenha-o na semana 34, cujo dia 1 é Mc 10.35-45. Na semana 14, troque por **Zacarias 9.9** (ARC): "Alegra-te muito, ó filha de Sião; exulta, ó filha de Jerusalém; eis que o teu rei virá a ti, justo e Salvador, pobre e montado sobre um jumento, sobre um asninho, filho de jumenta." Isso também afeta o apêndice G, que hoje fica com só 51 versículos diferentes.
4. **Semana 23, a conexão Elias (1 Rs 18.36-39) / Tiago 5.16-18 está errada.** Tiago fala da oração para não chover e depois chover (1 Rs 17.1; 18.41-45), não do fogo no Carmelo. Correção: AT "1 Reis 17.1; 18.41-45".
5. **Semana 2, a conexão 4 (Lucas 24.27 / João 5.39) tem dois textos do NT.** Substitua por: AT **Deuteronômio 18.15, 18** | NT **João 5.46; Atos 3.22**, com a explicação "Moisés prometeu um Profeta como ele; Jesus diz: 'Moisés... de mim escreveu'".
6. **Semana 7, dia 5: "Êxodo 16.1-18".** A pergunta sobre não guardar o maná depende dos vv. 19-20, que estão fora do trecho. Corrija para **Êxodo 16.1-21**.
7. **Referências cruzadas a apêndices erradas.** Na semana 24, "versículos-chave... (apêndice I)" deve ser **apêndice G** (o I é o diário de oração). Na semana 52, "livros recomendados no apêndice H" deve ser **apêndice F** (o H é "Como explicar o Evangelho").
8. **Apêndice A, linha "Contado com os transgressores": Marcos 15.27-28.** O v. 28 não consta dos manuscritos mais antigos, e NVI/NAA o omitem. Os links abrem a NVI, então o leitor não encontrará o versículo. Use **Lucas 22.37**, onde o próprio Jesus cita Isaías 53.12.
9. **Figura linha_tempo: "Cruz e ressurreição" em 30 d.C. e "Pentecostes" em 33 d.C.** As duas datas têm de cair no mesmo ano, porque Pentecostes vem 50 dias depois da Páscoa. Use ambas em 30 ou ambas em 33, com nota "c. 30 ou 33 d.C.".
10. **Semana 20, intro.** "Descer às águas é ser sepultado com Ele; sair é ressuscitar" é a leitura batista da imersão. Num capítulo que se propõe equilibrado, acrescente: "para os batistas, a imersão retrata essa morte e ressurreição; os presbiterianos entendem Rm 6 como união com Cristo significada pelo batismo, e não como prescrição do modo".
11. **Semana 19, "Aba = Papai querido".** A ideia vem de J. Jeremias e foi corrigida pelos estudos (James Barr, "Abba isn't Daddy", 1988). Prefira: "palavra aramaica de intimidade familiar, usada por filhos de todas as idades: 'Pai', com afeto e respeito".
12. **Duplicidades de conexões AT–NT.** São várias conexões idênticas entre semanas; a lista e as substituições estão na seção 3.

---

## 1. Verificação de referências (todas as que encontrei com problema)

| Semana | Referência atual | Problema | Correção |
|---|---|---|---|
| 1 | Dia 2: "quatro nomes do Menino no v. 6" (Is 9.6) | Na ARC/ACF há vírgula entre "Maravilhoso, Conselheiro", o que dá cinco títulos. Como os versículos-chave estão em Almeida clássica, o leitor vai contar cinco. | "Quais são os títulos do Menino no v. 6? (A ARA/NVI lê quatro; a ARC separa 'Maravilhoso, Conselheiro')". |
| 2 | key_text 2 Tm 3.16-17 (forma ARC) | Ambiguidade doutrinária (ver item 0.2). | Usar a ACF. |
| 2 | Link 4: Lucas 24.27 / João 5.39 | O campo AT contém um texto do NT. | Dt 18.15, 18 / Jo 5.46; At 3.22. |
| 2 | Dia 5: 2 Pe 1.16-21, "fábulas engenhosas" | A ARC diz "fábulas artificialmente compostas"; "engenhosamente inventadas" é da ARA. | Opcional: alinhar à tradução citada. |
| 3 | key_text Êx 34.6 | Mistura ARC e ACF. ARC: "JEOVÁ, o SENHOR, Deus misericordioso e piedoso, tardio em iras...". ACF: "O Senhor, o Senhor Deus, misericordioso e piedoso, tardio em irar-se e grande em beneficência e verdade". | Usar a ACF literal. |
| 6 | Link 2: Gn 15.6 / Romanos 4.3-5, "antes da circuncisão" | A informação sobre a circuncisão está em Rm 4.9-12, não nos vv. 3-5. | NT: "Romanos 4.3-12". |
| 6 | Intro: "em Gênesis 12, Deus... chama um homem... de Ur dos caldeus" | Gn 12.1-4 acontece em Harã (Gn 11.31-32; 12.4); o chamado em Ur está em At 7.2-4 e Gn 15.7. | "chama um homem idoso... que saíra de Ur dos caldeus (At 7.2-4) e estava em Harã". |
| 7 | Dia 5: Êxodo 16.1-18 | Os vv. 19-20, necessários à pergunta, ficam fora. | Êxodo 16.1-21. |
| 7 | Intro: "escravos no Egito por cerca de 400 anos" | Êx 12.40 fala em 430 anos de permanência no Egito (cf. Gn 15.13; Gl 3.17); a escravidão foi parte desse período. | "viveram 430 anos no Egito (Êx 12.40), boa parte deles como escravos". |
| 8 | Intro: "três usos da lei" | Uso civil omitido; espelho e aio duplicados (item 0.1). | Espelho (que nos conduz a Cristo, Rm 3.20; Gl 3.24) · Freio (restringe o mal na sociedade, 1 Tm 1.9-10; Rm 13.3-4) · Regra (guia de gratidão para o crente, Jr 31.33; Sl 119.105). Ajustar a pergunta 3 de "espelho, guia e caminho" para "espelho, freio e regra". |
| 11 | Link 4: Êx 3.14 / Jo 8.58 | Idêntico à semana 7, link 1. | Is 44.6 / Ap 1.17-18 ("Eu sou o primeiro e o último"). |
| 14 | key_ref Marcos 10.45 | Duplicado com a semana 34. | Zacarias 9.9 (texto acima). |
| 16 | Intro: "(2) As aparições: a Maria Madalena, às mulheres, a Pedro... (1 Coríntios 15.3-8)" | Maria Madalena e as mulheres não estão em 1 Co 15; o parêntese atribui a lista inteira a Paulo. | "(Jo 20.11-18; Mt 28.9-10; 1 Co 15.3-8)". |
| 16 | Intro: "come peixe na praia" | Em Jo 21.9-13 Jesus prepara e serve peixe na praia; é em Lc 24.42-43 que Ele come peixe, em Jerusalém. | "come peixe diante deles (Lc 24.42-43) e prepara o café na praia (Jo 21)". |
| 17 | Link 1: Gn 15.6 / Rm 4.3-5 | Idêntico à semana 6. | Is 53.11 / Rm 5.18-19. |
| 18 | Link 3: Nm 21.8-9 / Jo 3.14-15 | Idêntico à semana 15, link 2. | Sl 51.10 / 2 Co 5.17 ("Cria em mim", o mesmo verbo de Gn 1.1: nova criação). |
| 19 | Intro: "“e se eu perder a salvação?..." | Falha de redação: a frase começa sem sujeito e em minúscula. | "Muitos novos cristãos perguntam: “E se eu perder a salvação?...”". |
| 20 | Link 1: Gn 17.9-11 / Cl 2.11-12 | Correto, mas é o texto-base do argumento pedobatista. | Acrescentar: "(presbiterianos veem aqui continuidade do sinal; batistas, a circuncisão do coração que o batismo testemunha)". |
| 22 | Link 4: "Êxodo 19 (Sinai, fogo, 50 dias após a Páscoa)" | Êx 19.1 diz "ao terceiro mês"; os "50 dias" são tradição judaica posterior (Shavuot como festa da Torá). | "Êxodo 19.1, 16-18 (no terceiro mês; a tradição judaica posterior ligou Pentecostes à entrega da Lei)". |
| 23 | Link 3: 1 Rs 18.36-39 / Tg 5.16-18 | Episódio errado. | 1 Rs 17.1; 18.41-45. |
| 24 | Intro: "(apêndice I)" | Letra errada. | apêndice G. |
| 24 | Link 2: Dt 8.3 / Mt 4.4 | Idêntico à semana 2, link 2. | Sl 119.11 / Lc 2.19, 51 (Maria guardava as palavras no coração). |
| 28 | Link 1: Êx 20.13-14 / Mt 5.21-30 | Idêntico à semana 8, link 4. | Lv 19.12; Nm 30.2 / Mt 5.33-37 (cobre a antítese dos juramentos, ainda sem conexão). |
| 30 | Dia 5 e tabela: João 8.1-11 | Jo 7.53–8.11 falta nos manuscritos mais antigos, e as Bíblias de estudo reformadas o põem entre colchetes. Para quem vai abrir a NVI, convém avisar. | Nota curta: "este trecho aparece entre colchetes em muitas Bíblias; o ensino de graça e verdade é confirmado em todo o Evangelho (Jo 1.14; Lc 7.36-50)". |
| 30 | Link 3: Is 42.3 / Mt 12.18-20 | Quase idêntico à semana 34, link 1. | Is 40.11 / Mc 10.16. |
| 32 | Link 4: Lv 11.44 / 1 Pe 1.15-16 | Repete a semana 30, link 1, com o mesmo NT. | Pv 7.21-23 / 1 Pe 2.11. |
| 35 | Link 4: Ct 8.6-7 / Ef 5.25 | Idêntico à semana 40, link 3. | Sf 3.17 / Lc 15.32. |
| 36 | Link 2: Sl 22.1 / Mt 27.46 | É o terceiro uso (semanas 10, 15 e 36). | AT: Isaías 53.3 ("homem de dores"), mantendo o NT Hb 4.15. |
| 36 | Link 3: Gn 50.20 / Rm 8.28 | Repete a semana 33, link 1. | Hc 3.17-18 / 2 Co 6.10. |
| 37 | Link 2: Gn 12.3 / Ap 7.9 | Idêntico à semana 52, link 3. | Is 2.2-3 / Ef 2.17-19. |
| 40 | Link 4: Dt 7.3-4 / 2 Co 6.14 | Exegeticamente, 2 Co 6.14 trata de associação com a idolatria; o texto direto para casamento é 1 Co 7.39. | Acrescentar 1 Co 7.39 ("contanto que seja no Senhor") ao NT. |
| 41 | key_text 1 Co 6.19-20 | Na ARC/ACF o v. 20 continua: "...e no vosso espírito, os quais pertencem a Deus". Se a fonte é Almeida clássica, a citação está truncada. | Completar ou marcar "(…)". |
| 41 | Link 3: Lv 11.44 / 1 Ts 4.3-7 | É o terceiro uso de Lv 11.44 / Lv 19.2. | Pv 6.27-29 / 1 Co 6.18. |
| 44 | Link 1: Dt 6.5; Lv 19.18 / Mt 22.37-40 | Idêntico à semana 8, link 2. | Jó 31.16-22 / 1 Jo 3.17-18. |
| 45 | Link 4: Is 61.1 / Lc 4.18 | Repete a semana 12, link 2. | Lv 25.10 / Lc 4.19 (o jubileu e o "ano aceitável do Senhor"). |
| 46 | Link 4: Sl 96.3 / Rm 10.14-15 | Rm 10.15 cita Is 52.7, não o Sl 96. | Is 52.7 / Rm 10.15. |
| 46 | Intro: "O verbo principal é 'fazer discípulos'" | O key_text na ARC diz "ensinai todas as nações"; o leitor não verá "fazer discípulos". | Acrescentar: "(na Almeida clássica, 'ensinai'; no grego, *mathēteúsate*, 'fazei discípulos')". |
| 52 | Intro: "apêndice H" | Letra errada. | apêndice F. |
| 52 | Link 4: Êx 25.8 / Ap 21.3 | Terceiro uso (semanas 9, 50 e 52). | Dn 7.27 / 2 Tm 2.12; Ap 22.5. |
| Ap. A | "Contado com os transgressores": Mc 15.27-28 | O v. 28 é variante textual (ausente na NVI). | Lc 22.37. |
| Ap. A | "Vendido por 30 moedas": Zc 11.12-13 / Mt 27.9-10 | Correto, mas Mt atribui a citação a "Jeremias". Vale uma nota, porque o leitor atento vai estranhar. | Nota: "Mateus combina Zc 11.12-13 com Jr 19.1-13; 32.6-9 e cita o profeta maior". |
| Ap. D | "Pesca maravilhosa: Lc 5.1-11; Jo 21.1-11" | São dois milagres distintos: um no início do ministério e outro depois da ressurreição. | Separar em duas linhas. Assim a contagem passa a 34, o que confere com o "cerca de 35" da semana 13. |
| Ap. F | "Conhecendo Deus", J. I. Packer | A edição brasileira corrente se chama "O Conhecimento de Deus" (Mundo Cristão). | Conferir e ajustar o título. |
| Fig. mapa | Emaús em Nicópolis (31.84 N, 34.99 E) | Nicópolis fica a cerca de 30 km de Jerusalém; Lc 24.13 diz "sessenta estádios", cerca de 11 km. | Marcar "Emaús (local incerto)" ou usar Motza/Colônia (31.79 N, 35.16 E), a cerca de 7 km. |
| Fig. trindade | "Escudo da Fé (séc. XII)" | Os exemplares mais antigos são de c. 1200-1210 (Pedro de Poitiers). | "c. 1200". |
| Fig. linha_tempo | Cruz 30 / Pentecostes 33 | Datas incoerentes. | Mesmo ano. |

As demais referências (key_ref/key_text, links, os 364 dias, as tabelas e os apêndices B, C, E, I e J) conferem: o texto citado está no versículo indicado. Conferi uma a uma as tabelas das semanas 8, 9, 15, 23, 30, 47 e 50, além das listas de Solas, Catecismo e Confissões. Sobre as Confissões: a WCF tem 33 capítulos e a 1689 tem 32, e a correspondência de capítulos da tabela está certa.

---

## 2. Fatos bíblicos e históricos imprecisos e ajustes doutrinários

1. **Semana 5: "Os reformadores chamaram isso de depravação total."** A expressão é posterior. A doutrina está em Lutero e Calvino; a formulação aparece em Dort (1619, III/IV) e em Westminster 6.2-4 e 9.3; o rótulo "depravação total" se popularizou nos séculos XIX e XX. Sugestão: "A teologia reformada (Cânones de Dort; Westminster cap. 6 e 9) chama isso de depravação total".
2. **Semana 6: "no mesmo maciço de Moriá" para o Gólgota.** O Gólgota ficava fora dos muros, a noroeste do monte do Templo, e "mesmo maciço" é uma afirmação forte. Prefira "na mesma região de Moriá, onde depois se ergueu o templo (2 Cr 3.1), e junto a Jerusalém".
3. **Semana 15: "*tetelestai* era usado em recibos com o sentido de 'pago'".** A informação vem dos papiros e é muito repetida, mas é discutível como chave exegética. Sugestão: "a palavra aparece em documentos comerciais da época com o sentido de 'quitado'".
4. **Semana 19: adoção romana "tinha suas dívidas antigas canceladas".** É afirmação popular (Barclay) de base jurídica frágil. Prefira: "passava inteiramente para a autoridade e o cuidado do novo pai, com todos os direitos de filho legítimo e herdeiro".
5. **Semana 19: "Aba = Papai querido"** (item 0.11).
6. **Semana 37: *ekklesía* como "chamados para fora".** Na época, o uso da palavra era simplesmente "assembleia convocada"; a etimologia ajuda, mas não define o termo. Sugestão: "assembleia, povo convocado (a LXX usa a palavra para Israel reunido no Sinai, Dt 4.10)".
7. **Semana 37: key Mt 16.18.** Para leitores vindos de contexto católico, inclua uma frase: "Os reformadores entendem a 'pedra' como a confissão de Pedro sobre Cristo e o fundamento apostólico (Ef 2.20; 1 Co 3.11), e não como um ofício papal sucessório".
8. **Semana 40: "cordão de três dobras = Deus no casal".** É uma aplicação; no contexto, Ec 4.9-12 fala de companheirismo em geral. Basta dizer "uma aplicação muito usada: com Cristo como a terceira dobra...". Isso protege o princípio hermenêutico ensinado na semana 2.
9. **Semana 1: "os primeiros a receber a notícia foram pastores".** Maria, José, Zacarias e Isabel receberam anúncios antes. Diga: "os primeiros a receber o anúncio do nascimento".
10. **Semana 13: "cerca de 35 milagres", mas o apêndice D lista 33.** Com a separação das pescas fica em 34. Pode-se também acrescentar Mt 12.22 (endemoninhado cego e mudo) e Mt 20.29-34 (os dois cegos de Jericó).
11. **Semana 17: "isto não vem de vós" (Ef 2.8) aplicado à fé.** *Toûto* é neutro e se refere ao conjunto da salvação pela graça mediante a fé. A conclusão de que a fé é dom é correta, mas o melhor apoio é Fp 1.29 e At 13.48; 18.27. Sugestão: "a salvação inteira, inclusive a fé, é dom de Deus (Ef 2.8; Fp 1.29; At 18.27)".
12. **Semana 21: "o salmo mais citado do NT".** Está correto (Sl 110.1).
13. **Semana 14: "cerca de um terço de cada Evangelho".** A proporção varia: Lucas c. 25%, Mateus c. 29%, Marcos c. 37%, João c. 45%. Sugestão: "de um quarto a quase metade de cada Evangelho".
14. **Semana 22: Pentecostes "50 dias depois da Páscoa".** Correto (Lv 23.15-16), mas convém acrescentar o nome bíblico, "Festa das Semanas" (Dt 16.10), e o detalhe dos dois pães das primícias (Lv 23.17).
15. **Semana 30: Sheldon, 1896.** Correto (publicado em série em 1896 e em livro em 1897).
16. **Semana 33: "os rabinos falavam em três"** (b. Yoma 86b) e o cálculo dos talentos e denários estão corretos.
17. **Semana 38: posição cessacionista.** Está bem calibrada. Sugiro citar WCF 1.1 ("tendo cessado aqueles antigos modos de Deus revelar a sua vontade") como base confessional precisa, em vez de "cap. 1" genérico.
18. **Semana 49: escatologia.** O texto está correto e prudente. Se houver gráfico de posições milenaristas, apresente amilenismo, pós-milenismo e pré-milenismo histórico, que são as posições presentes na história reformada. O dispensacionalismo pré-tribulacionista pode ser mencionado como posição de outras tradições evangélicas.
19. **Figura mapa_galileia: "Gadara" e "Cursi (gadarenos?)".** Mt 8.28 traz "gadarenos" e Mc 5.1 e Lc 8.26 trazem "gerasenos" (a ARC uniformiza em "gadarenos"). A tradição localiza o milagre em Cursi, na margem leste. A legenda pode dizer: "local do milagre do gadareno (Mt 8; Mc 5): tradição em Cursi".
20. **Figura semana_santa: a unção no sábado (Jo 12.1)** está correta. Convém nota de que Marcos 14.3 narra a unção junto à quarta-feira por razão temática.

---

## 3. Duplicidades de conexões e substituições propostas

Conexões **idênticas** (corrigir):
- S8 L2 = S44 L1 (Dt 6.5; Lv 19.18 / Mt 22.37-40): trocar a S44 por **Jó 31.16-22 / 1 Jo 3.17-18**.
- S8 L4 = S28 L1 (Êx 20.13-14 / Mt 5.21-30): trocar a S28 por **Lv 19.12; Nm 30.2 / Mt 5.33-37**.
- S6 L2 = S17 L1 (Gn 15.6 / Rm 4.3-5): trocar a S17 por **Is 53.11 / Rm 5.18-19**.
- S7 L1 = S11 L4 (Êx 3.14 / Jo 8.58): trocar a S11 por **Is 44.6 / Ap 1.17-18**.
- S2 L2 = S24 L2 (Dt 8.3 / Mt 4.4): trocar a S24 por **Sl 119.11 / Lc 2.19, 51**.
- S15 L2 = S18 L3 (Nm 21.8-9 / Jo 3.14-15): trocar a S18 por **Sl 51.10 / 2 Co 5.17**.
- S35 L4 = S40 L3 (Ct 8.6-7 / Ef 5.25): trocar a S35 por **Sf 3.17 / Lc 15.32**.
- S37 L2 = S52 L3 (Gn 12.3 / Ap 7.9): trocar a S37 por **Is 2.2-3 / Ef 2.17-19**.
- S30 L3 ≈ S34 L1 (Is 42 / Mt 12.18-21): trocar a S30 por **Is 40.11 / Mc 10.16**.

Conexões **muito repetidas** (substituir pelo menos uma):
- Lv 11.44 ou 19.2 com 1 Pe 1.15-16 (S30, S32, S41): trocar a S32 por **Pv 7.21-23 / 1 Pe 2.11** e a S41 por **Pv 6.27-29 / 1 Co 6.18**.
- Gn 50.20 / Rm 8.28 (S33, S36): trocar a S36 por **Hc 3.17-18 / 2 Co 6.10**.
- Is 61.1 / Lc 4.18 (S12, S45): trocar a S45 por **Lv 25.10 / Lc 4.19**.
- Sl 22.1 / Mt 27.46 (S10, S15, S36): na S36, AT **Is 53.3**.
- Êx 25.8 / Ap 21.3 (S9, S50, S52): trocar a S52 por **Dn 7.27 / 2 Tm 2.12; Ap 22.5**.
- Sem correção obrigatória, porque funcionam como fio condutor: Gn 3.15 (S1, S5, S47, S52), Dn 7.13-14 (S11, S12, S21, S49), Gn 12.3 (S6, S37, S46, S52), Is 5.1-7 (S29, S31, S51), Lv 19.18 (S8, S28, S35, S44), Is 40.31 (S26, S51). Se quiserem variar, na S12 L1 deixem só Dn 2.44.

As conexões adicionais da seção 4 foram escolhidas para **não** repetir nenhuma conexão existente nem nenhuma substituição acima.

---

## 4. Conexões AT–NT adicionais (2 por semana)

### SEMANA 1
- AT: Gênesis 28.12 | NT: João 1.51 | A escada de Jacó unia céu e terra; Jesus diz que Ele é essa escada. O céu desceu até nós (ecoa a imagem da intro).
- AT: Êxodo 33.18-23 | NT: João 1.18 | Moisés não podia ver a face de Deus; o Filho unigênito, que está no seio do Pai, é quem o revela.

### SEMANA 2
- AT: Salmo 119.89 | NT: Mateus 24.35 | A Palavra permanece firmada no céu; Jesus afirma que as suas palavras não passarão.
- AT: Jeremias 23.29 | NT: Hebreus 4.12 | A Palavra é fogo e martelo que esmiúça a penha; é viva, eficaz e mais cortante que espada de dois gumes.

### SEMANA 3
- AT: Gênesis 1.26 | NT: 2 Coríntios 13.13 | O "Façamos" da criação, lido pela Igreja como indício da pluralidade em Deus, desabrocha na bênção trinitária: graça do Filho, amor do Pai, comunhão do Espírito (13.14 em algumas versões).
- AT: Salmo 90.2 | NT: Apocalipse 1.8 | "De eternidade a eternidade tu és Deus"; o Senhor "que é, que era e que há de vir": a eternidade de Deus.

### SEMANA 4
- AT: Gênesis 5.1-3 | NT: Romanos 8.29 | Adão gera um filho "à sua semelhança", já marcado pela Queda; Deus predestina os seus para serem conformes à imagem do Filho.
- AT: Salmo 139.13-16 | NT: Efésios 2.10 | Fomos tecidos por Deus no ventre e recriados em Cristo; em ambos, somos "feitura sua", com propósito.

### SEMANA 5
- AT: Gênesis 3.8-9 | NT: Lucas 19.10 | O primeiro "Onde estás?" de Deus se cumpre no Filho do Homem, que veio buscar e salvar o perdido.
- AT: Jeremias 17.9 | NT: Marcos 7.21-23 | "Enganoso é o coração"; Jesus confirma que o mal sai de dentro, do coração.

### SEMANA 6
- AT: Jeremias 34.18-19 | NT: Hebreus 6.13-18 | Jeremias explica o rito de passar entre os animais partidos (Gn 15). Deus jurou por si mesmo a Abraão para que tivéssemos firme consolação.
- AT: Gênesis 22.17-18 | NT: Gálatas 3.16, 29 | A promessa é "à tua semente", no singular: Cristo. E quem é de Cristo é descendência de Abraão e herdeiro.

### SEMANA 7
- AT: Êxodo 17.6 | NT: 1 Coríntios 10.4 | A rocha ferida em Horebe dá água ao povo; "a pedra era Cristo", ferido para nos dar vida.
- AT: Oseias 11.1 | NT: Mateus 2.15 | "Do Egito chamei o meu filho": Jesus revive o êxodo de Israel como o Filho fiel que não falha.

### SEMANA 8
- AT: Levítico 18.5 | NT: Romanos 10.4-5 | "O homem que fizer estas coisas viverá por elas"; ninguém as cumpriu, e Cristo é o fim (o alvo) da lei para justiça de todo o que crê.
- AT: Deuteronômio 10.12-13 | NT: João 14.15 | Os mandamentos foram dados "para o teu bem" e por amor; "Se me amais, guardai os meus mandamentos".

### SEMANA 9
- AT: Êxodo 28.9-12, 29 | NT: Hebreus 7.24-25 | O sumo sacerdote levava os nomes das tribos nos ombros e sobre o coração; Cristo vive sempre para interceder pelos seus.
- AT: Levítico 16.21-22 | NT: Hebreus 9.28 | O bode emissário levava os pecados para longe; Cristo foi oferecido uma vez para tirar os pecados de muitos.

### SEMANA 10
- AT: Gênesis 49.10 | NT: Apocalipse 5.5 | O cetro não se arredaria de Judá; o Leão da tribo de Judá, a Raiz de Davi, venceu.
- AT: Ezequiel 34.23-24 | NT: João 10.14-16 | Deus promete um só pastor, "meu servo Davi"; Jesus é o bom Pastor de um só rebanho.

### SEMANA 11
- AT: Salmo 45.6-7 | NT: Hebreus 1.8-9 | "O teu trono, ó Deus, é eterno": Hebreus aplica ao Filho e o chama de Deus.
- AT: Jeremias 23.5-6 | NT: 1 Coríntios 1.30 | O Renovo de Davi se chamaria "O SENHOR, Justiça Nossa"; Cristo nos foi feito justiça.

### SEMANA 12
- AT: Zacarias 14.9 | NT: Apocalipse 11.15 | "O Senhor será rei sobre toda a terra"; os reinos do mundo passam a ser de nosso Senhor e do seu Cristo.
- AT: Salmo 2.7; Isaías 42.1 | NT: Marcos 1.11 | A voz no batismo junta o Rei-Filho (Sl 2) e o Servo amado (Is 42). Assim começa o ministério do Reino.

### SEMANA 13
- AT: 1 Reis 17.17-24 | NT: Lucas 7.11-17 | Elias devolve o filho à viúva de Sarepta, e Lucas repete a frase: "entregou-o à sua mãe". O povo de Naim reconhece "um grande profeta".
- AT: 2 Reis 5.1-14 | NT: Lucas 4.27; 5.12-13 | Eliseu purificou Naamã à distância; Jesus toca o leproso e o purifica com a própria mão.

### SEMANA 14
- AT: Isaías 56.7; Jeremias 7.11 | NT: Marcos 11.17 | Na purificação do templo, Jesus une os dois textos: "casa de oração para todos os povos" e "covil de salteadores".
- AT: Jeremias 8.13 | NT: Marcos 11.13-14, 20-21 | "Não há figos na figueira" era a imagem profética do juízo sobre um povo sem fruto; Jesus a encena.

### SEMANA 15
- AT: Salmo 69.21 | NT: João 19.28-30 | "Na minha sede me deram a beber vinagre": cumprido no "Tenho sede", pouco antes do "Está consumado".
- AT: Amós 8.9 | NT: Mateus 27.45 | "Farei que o sol se ponha ao meio-dia": trevas sobre a terra da hora sexta à nona, sinal de juízo.

### SEMANA 16
- AT: Levítico 23.10-11 | NT: 1 Coríntios 15.20, 23 | O molho das primícias era oferecido "no dia seguinte ao sábado" da Páscoa; Cristo ressuscitou nesse dia como "primícias".
- AT: Oseias 6.2 | NT: 1 Coríntios 15.4 | "Ao terceiro dia nos levantará"; Cristo "ressuscitou ao terceiro dia, segundo as Escrituras" (leitura tipológica clássica).

### SEMANA 17
- AT: Salmo 32.1-2 | NT: Romanos 4.6-8 | Paulo chama Davi como segunda testemunha: é bem-aventurado aquele a quem Deus imputa justiça sem obras.
- AT: Isaías 55.1 | NT: Apocalipse 22.17 | "Comprai sem dinheiro e sem preço"; "tome de graça da água da vida": a graça do começo ao fim da Bíblia.

### SEMANA 18
- AT: Deuteronômio 30.6 | NT: Romanos 2.28-29 | Deus mesmo circuncidará o coração; a verdadeira circuncisão é a do coração, feita pelo Espírito.
- AT: Jonas 2.9 | NT: João 1.12-13 | "Do Senhor vem a salvação"; os filhos de Deus não nascem da vontade do homem, mas de Deus.

### SEMANA 19
- AT: 2 Samuel 9.1-13 | NT: Gálatas 4.4-7; Efésios 2.19 | Mefibosete, aleijado e sem direitos, passa a comer à mesa do rei "como um dos filhos do rei" (v. 11): retrato da adoção.
- AT: Jeremias 32.40 | NT: Filipenses 1.6 | Deus promete pôr o seu temor no coração para que nunca se apartem dele; Ele completará a boa obra (perseverança).

### SEMANA 20
- AT: Gênesis 7.23; 8.18 | NT: 1 Pedro 3.20-21 | Noé foi salvo através das águas dentro da arca; Pedro diz que o batismo corresponde a isso, como resposta de boa consciência para com Deus, e não pela lavagem da carne.
- AT: Êxodo 24.9-11 | NT: Mateus 26.29 | Os anciãos comem e bebem diante de Deus ao selar a aliança; Jesus promete beber de novo conosco no Reino.

### SEMANA 21
- AT: Salmo 24.7-10 | NT: Hebreus 9.24 | "Levantai, ó portas, e entrará o Rei da Glória" (salmo tradicional da Ascensão); Cristo entra no próprio céu por nós.
- AT: Zacarias 6.12-13 | NT: Hebreus 8.1 | O Renovo "será sacerdote no seu trono"; temos um sumo sacerdote assentado à direita do trono: Rei e Sacerdote juntos.

### SEMANA 22
- AT: Isaías 44.3 | NT: João 7.37-39 | "Derramarei água sobre o sedento e o meu Espírito sobre a tua posteridade"; os rios de água viva são o Espírito.
- AT: Levítico 23.15-17 | NT: Atos 2.1, 41 | A Festa das Semanas oferecia pães das primícias; em Pentecostes, Deus colhe as primícias da Igreja: três mil.

### SEMANA 23
- AT: 1 Samuel 2.1-10 | NT: Lucas 1.46-55 | O cântico de Ana é a matriz do Magnificat: oração que engrandece o Deus que exalta os humildes.
- AT: Salmo 141.2 | NT: Apocalipse 5.8; 8.3-4 | "Suba a minha oração como incenso"; as orações dos santos sobem como incenso diante do trono.

### SEMANA 24
- AT: Jeremias 15.16 | NT: 1 Pedro 2.2 | "Achadas as tuas palavras, logo as comi"; "desejai, como meninos novamente nascidos, o leite racional".
- AT: Deuteronômio 6.6-9 | NT: Colossenses 3.16 | As palavras no coração e conversadas em casa; "a palavra de Cristo habite em vós abundantemente".

### SEMANA 25
- AT: Salmo 106.19-20 | NT: Romanos 1.22-23 | Israel trocou a glória de Deus pela figura de um boi; Paulo usa a mesma frase para toda idolatria humana.
- AT: Malaquias 1.11 | NT: João 4.21-23 | "Em todo lugar se oferecerá ao meu nome oferta pura"; a adoração já não está presa a um monte, mas acontece em espírito e verdade.

### SEMANA 26
- AT: 1 Reis 17.2-16 | NT: Mateus 6.26 | Deus alimentou Elias por meio de corvos e de uma viúva pobre; "olhai as aves do céu... vosso Pai as alimenta".
- AT: Isaías 26.3 | NT: João 14.27 | "Tu conservarás em paz aquele cuja mente está firme em ti"; "deixo-vos a paz... não se turbe o vosso coração".

### SEMANA 27
- AT: Isaías 57.15; 66.2 | NT: Mateus 5.3 | O Alto e Sublime habita com o contrito e abatido de espírito: são os "pobres de espírito".
- AT: Salmo 24.3-4 | NT: Mateus 5.8 | Quem sobe ao monte do Senhor é o limpo de mãos e puro de coração; "os limpos de coração verão a Deus".

### SEMANA 28
- AT: 1 Samuel 16.7 | NT: Mateus 6.1-6 | "O Senhor olha para o coração"; Jesus condena a justiça praticada para ser vista e aponta para o Pai que vê em secreto.
- AT: Deuteronômio 24.1-4 | NT: Mateus 5.31-32; 19.7-9 | Moisés regulou o divórcio "por causa da dureza do vosso coração"; Jesus volta ao desenho do princípio.

### SEMANA 29
- AT: Salmo 78.2 | NT: Mateus 13.34-35 | "Abrirei a minha boca em parábolas": Mateus vê no método de Jesus o cumprimento do salmo.
- AT: Isaías 6.9-10 | NT: Mateus 13.13-15 | "Ouvindo, ouvireis, mas não compreendereis": a razão bíblica do duplo efeito das parábolas, revelar e ocultar.

### SEMANA 30
- AT: Isaías 50.5-7 | NT: Lucas 9.51 | O Servo "pôs o rosto como um seixo"; Jesus "manifestou o firme propósito de ir a Jerusalém": coragem obediente.
- AT: Salmo 69.9 | NT: João 2.17; Romanos 15.3 | "O zelo da tua casa me devorou" e "as injúrias... caíram sobre mim": Jesus não agradou a si mesmo.

### SEMANA 31
- AT: Oseias 14.5-8 | NT: Filipenses 1.11 | "De mim é achado o teu fruto"; somos "cheios dos frutos de justiça, que são por Jesus Cristo".
- AT: Isaías 32.15-17 | NT: Romanos 14.17 | Quando o Espírito é derramado, o deserto vira pomar e o fruto da justiça é paz; o Reino é justiça, paz e alegria no Espírito.

### SEMANA 32
- AT: Gênesis 4.7 | NT: Romanos 6.12-14 | "O pecado jaz à porta... sobre ele dominarás"; "não reine o pecado em vosso corpo mortal".
- AT: Josué 7.21 | NT: Tiago 1.14-15 | Acã: "vi, cobicei, tomei, escondi". São os mesmos passos da concupiscência que concebe e dá à luz o pecado.

### SEMANA 33
- AT: Miqueias 7.18-19 | NT: Colossenses 2.13-14 | Deus lança os pecados nas profundezas do mar; em Cristo, o escrito de dívida foi cravado na cruz.
- AT: Gênesis 33.4 | NT: Lucas 15.20 | Esaú "correu-lhe ao encontro, lançou-se-lhe ao pescoço e o beijou"; o pai do pródigo faz o mesmo. O perdão corre na frente.

### SEMANA 34
- AT: Isaías 52.13; 53.12 | NT: Filipenses 2.8-9 | O Servo humilhado será "exaltado e elevado"; Cristo se humilhou até a cruz, "pelo que Deus o exaltou soberanamente".
- AT: Daniel 4.30-37 | NT: Lucas 1.51-52 | Nabucodonosor, orgulhoso, é humilhado até reconhecer Deus; Deus "depôs dos tronos os poderosos e elevou os humildes".

### SEMANA 35
- AT: Jeremias 31.3 | NT: Romanos 5.5 | "Com amor eterno te amei"; esse amor foi derramado em nossos corações pelo Espírito.
- AT: Deuteronômio 10.18-19 | NT: 1 João 4.11 | Deus ama o estrangeiro, "amai pois o estrangeiro"; "se Deus assim nos amou, também nós devemos amar uns aos outros".

### SEMANA 36
- AT: Isaías 43.2 | NT: Romanos 8.35-37 | "Quando passares pelas águas, estarei contigo"; em todas as tribulações somos mais que vencedores.
- AT: Salmo 56.8 | NT: Apocalipse 7.17 | Deus recolhe as nossas lágrimas no seu odre; no fim, Ele mesmo as enxugará.

### SEMANA 37
- AT: Deuteronômio 4.10; 9.10 | NT: Hebreus 12.22-24 | O "dia da assembleia" no Sinai (a LXX usa *ekklesía*) prefigura a "universal assembleia e igreja dos primogênitos" no monte Sião.
- AT: Salmo 133 | NT: Efésios 4.3 | "Quão bom é que os irmãos vivam em união"; "procurando guardar a unidade do Espírito pelo vínculo da paz".

### SEMANA 38
- AT: Juízes 6.34 | NT: 1 Coríntios 12.11 | O Espírito revestiu Gideão para a tarefa; o mesmo Espírito distribui dons "como quer".
- AT: 1 Crônicas 25.1, 7 | NT: 1 Coríntios 14.26 | Músicos treinados e "capazes" serviam no culto; no NT, cada um traz o que recebeu para a edificação.

### SEMANA 39
- AT: 1 Samuel 23.16 | NT: 1 Tessalonicenses 5.11 | Jônatas "fortaleceu a mão de Davi em Deus"; "consolai-vos e edificai-vos uns aos outros".
- AT: Provérbios 13.20 | NT: 1 Coríntios 15.33 | "Quem anda com os sábios será sábio"; "as más conversações corrompem os bons costumes".

### SEMANA 40
- AT: Gênesis 24.12-14, 67 | NT: 1 Coríntios 7.39 | O casamento de Isaque e Rebeca nasce de oração e direção de Deus; casar-se "somente no Senhor".
- AT: Malaquias 2.14-16 | NT: Hebreus 13.4 | O Senhor é testemunha da aliança conjugal e odeia o repúdio; "venerado seja entre todos o matrimônio".

### SEMANA 41
- AT: Provérbios 5.15-20 | NT: 1 Coríntios 7.2-5 | "Bebe a água da tua própria cisterna": a sexualidade celebrada dentro do casamento, com dever mútuo de amor.
- AT: Ezequiel 16.8-14 | NT: Efésios 5.25-27 | Deus cobriu a nudez da jovem abandonada, lavou-a e a vestiu; Cristo santifica a Igreja para apresentá-la "sem mácula nem ruga".

### SEMANA 42
- AT: Deuteronômio 8.17-18 | NT: Tiago 1.17 | É Deus quem dá força para adquirir riquezas; toda boa dádiva vem do Pai das luzes.
- AT: Provérbios 30.8-9 | NT: Filipenses 4.11-12 | "Não me dês nem a pobreza nem a riqueza"; Paulo aprendeu a estar contente na abundância e na escassez.

### SEMANA 43
- AT: Salmo 34.12-13 | NT: 1 Pedro 3.10 | Pedro cita o salmo literalmente: quem quer ver dias bons "refreie a sua língua do mal".
- AT: Isaías 6.5-7 | NT: Atos 2.3-4 | Os lábios impuros de Isaías são purificados pela brasa do altar; em Pentecostes, línguas de fogo são usadas para anunciar as grandezas de Deus.

### SEMANA 44
- AT: Êxodo 23.4-5 | NT: Mateus 5.44 | A lei já mandava socorrer o jumento caído do inimigo; Jesus manda amar e orar pelos inimigos.
- AT: 2 Crônicas 28.8-15 | NT: Lucas 10.33-35 | Homens de Samaria vestiram, alimentaram, ungiram e levaram em jumentos os cativos de Judá até Jericó: provável pano de fundo do Bom Samaritano.

### SEMANA 45
- AT: Jeremias 22.15-16 | NT: Tiago 1.27 | "Julgou a causa do aflito... porventura não é isto conhecer-me?"; a religião pura visita órfãos e viúvas.
- AT: Provérbios 19.17 | NT: Lucas 14.13-14 | Quem se compadece do pobre empresta ao Senhor; convide os que não podem retribuir e será recompensado na ressurreição.

### SEMANA 46
- AT: Salmo 117.1 | NT: Romanos 15.9-11 | "Louvai ao Senhor, todas as nações": Paulo cita este e outros textos para mostrar que a missão aos gentios sempre foi o plano de Deus.
- AT: Habacuque 2.14 | NT: Mateus 24.14 | A terra se encherá do conhecimento da glória do Senhor; este evangelho será pregado em todo o mundo.

### SEMANA 47
- AT: Zacarias 3.1-2 | NT: Romanos 8.33-34 | Satanás acusa o sumo sacerdote Josué, e o Senhor o repreende; "quem intentará acusação contra os escolhidos? É Deus quem os justifica".
- AT: 2 Reis 6.15-17 | NT: 1 João 4.4 | "Mais são os que estão conosco": os olhos abertos veem os carros de fogo; "maior é o que está em vós".

### SEMANA 48
- AT: Gênesis 41.33-36 | NT: Lucas 12.42-44 | José administrou o Egito com previdência; "quem é o mordomo fiel e prudente?".
- AT: Levítico 25.23 | NT: Hebreus 11.13-16 | "A terra é minha; vós sois estrangeiros e peregrinos comigo"; os fiéis confessam ser peregrinos rumo a uma pátria melhor.

### SEMANA 49
- AT: Salmo 96.13 | NT: Atos 17.31 | "Vem a julgar a terra; julgará o mundo com justiça": Paulo repete a frase do salmo em Atenas.
- AT: Malaquias 4.1-2 | NT: 2 Tessalonicenses 1.7-10 | O dia ardente que traz juízo aos ímpios e cura aos que temem o Senhor; Cristo revelado do céu em chama de fogo (Ml 4 = Ml 3.19-24 na Bíblia hebraica).

### SEMANA 50
- AT: Isaías 60.19-20 | NT: Apocalipse 21.23; 22.5 | "O Senhor será a tua luz perpétua"; a cidade não precisa de sol nem de lua.
- AT: Ezequiel 47.1-12 | NT: Apocalipse 22.1-2 | O rio que sai do templo e as árvores cujas folhas são remédio; cumpridos no rio e na árvore da vida.

### SEMANA 51
- AT: Salmo 37.23-24 | NT: 1 Pedro 1.5 | "Ainda que caia, não ficará prostrado, pois o Senhor o sustém"; somos "guardados na virtude de Deus".
- AT: Josué 14.7-14 | NT: 2 Timóteo 4.7-8 | Calebe, aos 85 anos, "perseverou em seguir o Senhor"; Paulo combateu o bom combate e guardou a fé.

### SEMANA 52
- AT: Isaías 46.9-10 | NT: Efésios 1.9-11 | Deus anuncia o fim desde o princípio; seu plano é reunir em Cristo todas as coisas.
- AT: Neemias 9.6-38 | NT: Atos 7.2-53; 13.16-41 | Israel recontava a história de Deus em oração; Estêvão e Paulo a recontam até chegar a Cristo. É o modelo da revisão desta semana.

---

## 5. Recursos visuais por unidade (especificações)

Convenções: coordenadas em graus decimais (latitude N, longitude E), aproximadas. Datas na cronologia conservadora usada no livro (Êxodo c. 1446 a.C., com nota da alternativa c. 1260 a.C.). Todo mapa deve ter escala, seta do norte e a legenda "localização aproximada" quando o local é debatido.

### Unidade 1 — Fundamentos (semanas 1–6)

**(a) Mapa: rota de Abraão (semana 6)** — fundo do Crescente Fértil, de 28 a 38 N e de 30 a 48 E.
- Rios: Eufrates, Tigre, Jordão; Golfo Pérsico, Mar Mediterrâneo, Mar Morto.
- Pontos e legendas:
  1. **Ur dos Caldeus** (30.96 N, 46.10 E): "Partida com Terá. Gn 11.31; At 7.2-4"
  2. **Harã** (36.86 N, 39.03 E): "Morte de Terá; o chamado, aos 75 anos. Gn 11.32–12.4"
  3. **Damasco** (33.51 N, 36.29 E): "Eliézer de Damasco. Gn 15.2" (ponto de passagem)
  4. **Siquém / carvalho de Moré** (32.21 N, 35.28 E): "1º altar; 'à tua semente darei esta terra'. Gn 12.6-7"
  5. **Betel e Ai** (31.93 N, 35.24 E): "Invocou o nome do Senhor. Gn 12.8; 13.3-4"
  6. **Egito**, delta (c. 30.8 N, 31.5 E): "Fome; Sara no palácio do faraó. Gn 12.10-20"
  7. **Hebrom / Manre** (31.53 N, 35.10 E): "Aliança (Gn 15); três visitantes (Gn 18); sepultura de Macpela (Gn 23)"
  8. **Berseba** (31.24 N, 34.80 E): "Nascimento de Isaque (Gn 21); poço do juramento"
  9. **Monte Moriá / Jerusalém** (31.78 N, 35.235 E): "'Deus proverá'. Gn 22; 2 Cr 3.1"
- Setas: Ur → Harã (≈ 1.000 km ao longo do Eufrates) e Harã → Siquém (≈ 650 km via Damasco). Linha tracejada de ida e volta ao Egito. Caixa: "c. 2000 a.C. · Abraão 75 anos ao sair de Harã; 100 ao nascer Isaque (Gn 12.4; 21.5)".

**(b) Diagrama: a cerimônia da aliança (Gn 15.9-17)** — esquema de cima: duas fileiras de animais partidos (novilha, cabra, carneiro; rola e pombinho inteiros). Um "fogareiro fumegante e tocha de fogo" passa entre eles, e Abraão aparece dormindo ao lado, com a legenda "só Deus passa". Rodapé: Jr 34.18-19 (o sentido do rito) e Hb 6.13 ("jurou por si mesmo").

**(c) Quadro: atributos de Deus (semana 3)** — duas colunas. Incomunicáveis: eternidade (Sl 90.2), imutabilidade (Ml 3.6), onipresença (Sl 139.7), onisciência (Sl 139.1-4), onipotência (Jr 32.17), soberania (Ef 1.11). Comunicáveis, refletidos em nós: santidade (1 Pe 1.16), amor (1 Jo 4.8), justiça (Dt 32.4), misericórdia (Êx 34.6), verdade (Jo 14.6), sabedoria (Rm 11.33). Base: Breve Catecismo P4.

**(d) Diagrama: os dias da criação (semana 4)** — grade 3×2. Os dias 1-3 *formam* (luz; céu e águas; terra e plantas) e os dias 4-6 *enchem* (astros; aves e peixes; animais e o ser humano). O dia 7, à parte, traz "descanso de Deus" (Gn 2.2-3; Hb 4.9-10). Destaque no dia 6: "imagem de Deus, Gn 1.26-28".

**(e) Árvore: a linhagem da promessa (semanas 5–6)** — Gn 3.15 → Sete (Gn 4.25) → Noé (Gn 5.29) → Sem (Gn 9.26) → Abraão (Gn 12.3) → Isaque (Gn 21.12) → Jacó (Gn 28.14) → Judá (Gn 49.10) → Davi (2 Sm 7.12) → … → Jesus (Mt 1.1; Lc 3.23-38). Linha dourada contínua.

### Unidade 2 — Sombras de Cristo (semanas 7–10)

**(a) Mapa: rota do Êxodo (semana 7)** — de 27.5 a 32.5 N e de 31.0 a 36.0 E (Delta, Sinai, Neguebe e Transjordânia).
- **Ramessés** (Pi-Ramessés, Qantir, 30.80 N, 31.83 E): "Partida, Êx 12.37; Nm 33.3 (15 de Nisã)"
- **Sucote** (Tell el-Maskhuta, 30.55 N, 32.10 E): "Êx 12.37; 13.20"
- **Etã** (≈ 30.5 N, 32.3 E, incerto): "À entrada do deserto, Êx 13.20"
- **Travessia do mar** (*Yam Suf*): três opções tracejadas, com a legenda "local debatido": Lagos Amargos (30.35 N, 32.38 E), golfo de Suez (29.9 N, 32.55 E) e golfo de Ácaba (28.9 N, 34.7 E, opção minoritária). Êx 14.
- **Mara** (Êx 15.23) e **Elim**, "12 fontes e 70 palmeiras" (Êx 15.27): costa oeste do Sinai, ≈ 29.3 N, 32.9 E
- **Deserto de Sim** e **maná** (Êx 16.1)
- **Refidim**, água da rocha e vitória sobre Amaleque (Êx 17), ≈ 28.7 N, 33.6 E
- **Monte Sinai / Horebe**, tradicional Jebel Musa (28.54 N, 33.98 E): "Lei, tabernáculo; ≈ 11 meses (Êx 19.1; Nm 10.11)"
- **Cades-Barneia** (Ein el-Qudeirat, 30.65 N, 34.42 E): "Os 12 espias; 38 anos de peregrinação (Nm 13–14; Dt 1.2; 2.14)"
- **Eziom-Geber** (29.55 N, 34.95 E): Nm 33.35
- **Monte Hor** (Jebel Harun, 30.32 N, 35.41 E): "Morte de Arão, Nm 20.22-29"
- **Serpente de bronze**, região de Edom/Arabá (Nm 21.4-9), com a ligação "→ Jo 3.14"
- **Monte Nebo** (31.77 N, 35.73 E): "Moisés vê a terra, Dt 34.1"
- **Jericó** (31.87 N, 35.44 E): "Travessia do Jordão, Js 3–6"
- Caixa: "c. 1446 a.C. (1 Rs 6.1) ou c. 1260 a.C. · 40 anos (Nm 14.33-34) · itinerário completo em Números 33".

**(b) Quadro: as dez pragas (semana 7)** — tabela de 10 linhas: praga, referência (Êx 7.14–12.30), o que ela desmascara (Êx 12.12, "sobre todos os deuses do Egito executarei juízos") e se atingiu Gósen (a partir da 4ª, Êx 8.22). Ao associar pragas a deuses (Hápi/Nilo, Heqet/rãs, Rá/trevas), marque "associação ilustrativa".

**(c) Calendário: as festas do Senhor (Levítico 23) e seu cumprimento em Cristo (semanas 7, 9, 16 e 22)** — roda de 12 meses, com Nisã (mar/abr) no topo.

| Festa | Data | Texto AT | Em Cristo | Texto NT |
|---|---|---|---|---|
| Páscoa (*Pessach*) | 14 Nisã | Lv 23.5; Êx 12 | Cristo, nossa páscoa, morto | 1 Co 5.7; Jo 19.14, 36 |
| Pães Asmos | 15–21 Nisã | Lv 23.6-8 | Vida sem o fermento do pecado; sepultamento | 1 Co 5.8 |
| Primícias (molho) | "dia seguinte ao sábado" | Lv 23.10-14 | Ressurreição no primeiro dia | 1 Co 15.20, 23 |
| Semanas / Pentecostes | +50 dias | Lv 23.15-21; Dt 16.10 | Espírito derramado; 3.000 primícias | At 2.1-41 |
| Trombetas | 1 Tisri (set/out) | Lv 23.23-25 | Esperança: a trombeta da volta | 1 Ts 4.16; 1 Co 15.52 |
| Dia da Expiação | 10 Tisri | Lv 16; 23.26-32 | Sumo sacerdote com o próprio sangue | Hb 9.11-12, 24-28 |
| Tabernáculos (*Sucot*) | 15–22 Tisri | Lv 23.33-43 | O Verbo "tabernaculou"; rios de água viva; Deus habita conosco | Jo 1.14; 7.2, 37-39; Ap 21.3 |

As festas da primavera têm cor sólida, com a anotação "cumpridas na 1ª vinda". As do outono ficam em tom claro, com a anotação "apontam para a obra de Cristo e a consumação (aplicação tipológica)". À parte: Dedicação/Hanucá (Jo 10.22) e Purim (Et 9), "festas não levíticas". Nota pastoral: "não usar as festas para calcular datas da volta de Cristo".

**(d) Planta do Tabernáculo com medidas (semana 9)** — acrescentar à figura existente: átrio de 100 × 50 côvados (≈ 45 × 22,5 m, Êx 27.9-18); tenda de 30 × 10 côvados (≈ 13,5 × 4,5 m); Santo dos Santos em cubo de 10 côvados (≈ 4,5 m; Êx 26), com a ligação ao cubo da Nova Jerusalém (Ap 21.16). Orientação: entrada a leste (Êx 27.13). Dispor as tribos acampadas ao redor (Nm 2): Judá, Issacar e Zebulom a leste; Rúben, Simeão e Gade ao sul; Efraim, Manassés e Benjamim a oeste; Dã, Aser e Naftali ao norte.

**(e) Mapa: reino dividido e exílios (semana 10)** — Israel (norte, capital Samaria, 32.28 N, 35.19 E) e Judá (sul, Jerusalém), a partir de 930 a.C. (1 Rs 12). Seta para Nínive/Assíria (36.36 N, 43.15 E): "722 a.C., queda de Samaria (2 Rs 17)". Seta para Babilônia (32.54 N, 44.42 E): "605, 597 e 586 a.C. (2 Rs 24–25)". Seta de volta: "538 a.C., decreto de Ciro (Ed 1)".

**(f) Diagrama: os três ofícios (semanas 10 e 21)** — três colunas, Profeta, Sacerdote e Rei, com os ungidos do AT (Eliseu em 1 Rs 19.16; Arão em Êx 29.7; Davi em 1 Sm 16.13) convergindo em "Cristo = Ungido" (Lc 4.18; Hb 7.24-25; Ap 19.16). Base: Breve Catecismo 23–26.

### Unidade 3 — Quem é Jesus (semanas 11–14)

**(a) Diagrama de Calcedônia (semana 11)** — um círculo "UMA PESSOA: o Filho eterno" com duas metades, "Natureza divina" (Jo 1.1; Cl 2.9) e "Natureza humana" (Lc 2.52; Hb 4.15). Nas bordas, as quatro negações: "sem confusão · sem mudança · sem divisão · sem separação" (451 d.C.). Lateralmente, os erros rejeitados: arianismo (não é Deus), docetismo (não é homem), nestorianismo (duas pessoas) e eutiquianismo (uma natureza misturada).

**(b) Mapa: Jerusalém no tempo de Jesus, c. 30 d.C. (semanas 14–15)** — de 31.765 a 31.790 N e de 35.222 a 35.248 E; escala de 500 m.
- **Monte do Templo / Templo de Herodes** (31.778 N, 35.2354 E)
- **Fortaleza Antônia**, ângulo NO do Templo (31.7802 N, 35.2337 E): At 21.34-37
- **Tanque de Betesda**, ao norte do Templo, junto à Porta das Ovelhas (31.7814 N, 35.2361 E): Jo 5.2
- **Tanque de Siloé**, extremo sul da Cidade de Davi (31.7705 N, 35.2350 E): Jo 9.7
- **Vale do Cedrom**, a leste (Jo 18.1); **Getsêmani** (31.7795 N, 35.2398 E): Mc 14.32
- **Monte das Oliveiras**, cume (31.778 N, 35.244 E): Lc 22.39; At 1.12
- **Betfagé** (31.785 N, 35.250 E) e **Betânia** (31.771 N, 35.262 E, "quinze estádios ≈ 3 km", Jo 11.18), fora do recorte, com seta
- **Palácio de Herodes / Pretório provável**, perto da atual Porta de Jafa (31.7765 N, 35.2275 E): Jo 18.28; Mc 15.16. Nota: "outros situam o Pretório na Antônia"
- **Casa de Caifás**, tradicional, Cidade Alta (31.7716 N, 35.2318 E): Jo 18.13, 24
- **Cenáculo**, tradicional, monte Sião (31.7718 N, 35.2290 E): Mc 14.15; At 1.13
- **Gólgota e sepulcro**, fora do muro, a noroeste (31.7784 N, 35.2296 E): Jo 19.17, 20, 41; Hb 13.12
- Muros: "1º muro" (Cidade Alta) e "2º muro" (norte), com o Gólgota do lado de fora; Vale de Hinom a sul e oeste; Vale do Tiropeão no centro
- **Rota da Paixão**, com números: ① Cenáculo → ② Getsêmani (prisão) → ③ Anás e Caifás → ④ Pilatos → ⑤ Herodes Antipas (Lc 23.7) → ⑥ Pilatos → ⑦ Gólgota → ⑧ túmulo no jardim

**(c) Planta do Templo de Herodes (semana 14; retomada nas semanas 9 e 37)** — esplanada trapezoidal: oeste ≈ 488 m, leste ≈ 470 m, sul ≈ 280 m, norte ≈ 315 m (≈ 14 ha).
- **Pórtico Real** (Stoa), ao sul, onde ficavam os cambistas (Jo 2.14-16)
- **Pórtico de Salomão**, a leste: Jo 10.23; At 3.11; 5.12
- **Pináculo**, ângulo SE na tradição: Mt 4.5
- **Portas de Hulda**, ao sul, com escadarias e banhos rituais; **Arco de Robinson**, a SO
- **Pátio dos Gentios**, com a **balaustrada (*soreg*)** e a inscrição que ameaçava de morte o gentio que avançasse. Ligação: "a parede de separação, Ef 2.14"
- **Porta Formosa**: At 3.2
- **Pátio das Mulheres** com o **gazofilácio**: Mc 12.41-44
- **Pátio de Israel**; **Pátio dos Sacerdotes**, com o altar dos holocaustos e a pia
- **Santuário (*naos*)**: Lugar Santo e, atrás do **véu**, o Santo dos Santos (vazio, sem arca): Mc 15.38
- **Antônia**, no ângulo NO
- Faixa cronológica: Tabernáculo (Êx 40) → Templo de Salomão (966 a.C.; destruído em 586) → 2º Templo de Zorobabel (516 a.C., Ed 6.15) → reforma de Herodes iniciada em 20/19 a.C. ("46 anos", Jo 2.20) → destruição em 70 d.C. (Mt 24.2) → "o templo do seu corpo" (Jo 2.21) → a Igreja, templo (1 Co 3.16; Ef 2.21) → "não vi templo… o Cordeiro é o templo" (Ap 21.22)

**(d) Mapa da Semana Santa (semana 14)** — um recorte de Betânia, Betfagé, monte das Oliveiras e Templo, com as distâncias (≈ 3 km), ligado à figura existente da Semana Santa. Inclui a estrada de Jericó a Jerusalém (≈ 27 km, subida de ≈ 1.000 m, de −250 m a +750 m; Lc 19.28 e Lc 10.30).

### Unidade 4 — O coração do Evangelho (semanas 15–22)

**(a) Linha do dia da cruz e as sete palavras (semana 15)** — eixo das 6h às 18h:
- Julgamento ao amanhecer (Mc 15.1)
- Crucificação à hora terceira, 9h (Mc 15.25)
- Trevas da hora sexta à nona, 12h às 15h (Mc 15.33)
- Morte por volta das 15h (Mc 15.34-37)
- Sepultamento antes do pôr do sol (Mc 15.42-46)

As sete palavras, em ordem provável:
1. "Pai, perdoa-lhes" (Lc 23.34)
2. "Hoje estarás comigo no paraíso" (Lc 23.43)
3. "Mulher, eis aí o teu filho" (Jo 19.26-27)
4. "Eli, Eli, lamá sabactâni" (Mt 27.46)
5. "Tenho sede" (Jo 19.28)
6. "Está consumado" (Jo 19.30)
7. "Pai, nas tuas mãos entrego o meu espírito" (Lc 23.46)

Cada uma com o texto do AT ligado: Is 53.12; Sl 22.1; Sl 69.21; Sl 31.5.

**(b) Harmonia das aparições do Ressuscitado (semana 16)** — linha de 40 dias com um mini-mapa (Jerusalém, Emaús a ≈ 11 km e Galileia a ≈ 120 km).

| # | Quando | Onde | A quem | Textos |
|---|---|---|---|---|
| 1 | Domingo, cedo | Jardim do sepulcro | Maria Madalena | Jo 20.11-18 (Mc 16.9) |
| 2 | Domingo, cedo | Perto do sepulcro | As outras mulheres | Mt 28.8-10 |
| 3 | Domingo | Jerusalém | Pedro (Cefas) | Lc 24.34; 1 Co 15.5 |
| 4 | Domingo, tarde | Caminho de Emaús | Cléopas e outro discípulo | Lc 24.13-35 |
| 5 | Domingo, noite | Jerusalém, portas fechadas | Os dez (sem Tomé) | Lc 24.36-43; Jo 20.19-23 |
| 6 | Oito dias depois | Jerusalém | Os onze, com Tomé | Jo 20.24-29 |
| 7 | Dias seguintes | Mar de Tiberíades | Sete discípulos; restauração de Pedro | Jo 21.1-23 |
| 8 | Dias seguintes | Monte na Galileia | Os onze; Grande Comissão (talvez os "mais de 500") | Mt 28.16-20; 1 Co 15.6 |
| 9 | — | — | Tiago, irmão do Senhor | 1 Co 15.7 |
| 10 | 40º dia | Monte das Oliveiras, perto de Betânia | Os apóstolos; Ascensão | Lc 24.50-51; At 1.3-12 |
| 11 | Depois da Ascensão | Caminho de Damasco | Paulo, "como a um abortivo" | At 9.3-6; 1 Co 15.8 |

Rodapé: "Ordem provável; os Evangelhos selecionam, não se contradizem. Mc 16.9-20 não consta dos manuscritos mais antigos".

**(c) Diagrama: as alianças bíblicas (semanas 6, 10 e 20)** — uma "linha dourada da aliança da graça" de Gn 3.15 a Ap 21.3, com nós:

| Aliança | Texto | Promessa central | Sinal | Data aprox. | Cumprimento em Cristo |
|---|---|---|---|---|---|
| Com Adão, de obras (WCF 7.2; 1689 7.1 e 20.1) | Gn 2.16-17; Os 6.7 | Vida pela obediência perfeita | Árvore da vida | — | O "último Adão" obedece (Rm 5.18-19) |
| Promessa da graça (protoevangelho) | Gn 3.15 | O descendente esmagará a serpente | — | — | Gl 4.4; Hb 2.14 |
| Noé | Gn 8.20–9.17 | Preservação da terra para a redenção | Arco-íris | — | 2 Pe 3.5-13; 1 Pe 3.20 |
| Abraão | Gn 12.1-3; 15; 17 | Descendência, terra, bênção às nações | Circuncisão | c. 2000 a.C. | Gl 3.8, 16, 29 |
| Mosaica (Sinai) | Êx 19–24 | Povo santo; lei; presença | Sábado (Êx 31.13-17) | c. 1446 a.C. | Gl 3.24; Hb 8.13 |
| Davídica | 2 Sm 7.12-16; Sl 89.3-4 | Trono eterno | — | c. 1000 a.C. | Lc 1.32-33; At 2.30-36 |
| Nova Aliança | Jr 31.31-34; Ez 36.26-27 | Lei no coração; perdão; Espírito | Ceia (e batismo) | prometida c. 600 a.C. | Lc 22.20; Hb 8.6-13 |

Refrão gráfico ao longo da linha: "Eu serei o vosso Deus, e vós sereis o meu povo" (Gn 17.7; Êx 6.7; Jr 31.33; 2 Co 6.16; Ap 21.3). Nota: "Presbiterianos (WCF 7) veem as alianças do AT como administrações da única aliança da graça. Batistas reformados (1689, cap. 7) veem a aliança da graça revelada progressivamente nelas e formalmente estabelecida na Nova Aliança".

**(d) Ordem da salvação, a "corrente de ouro" (semana 19, retomada nas 17, 18, 31 e 51)** — Rm 8.29-30, com o nome de W. Perkins, *A Golden Chaine*, 1591.
- Três faixas de fundo: **Eternidade passada** (azul), **No tempo** (verde) e **Futuro** (dourado).
- Elos:
  1. **Presciência / amor prévio**: Rm 8.29; 1 Pe 1.2
  2. **Eleição e predestinação**: Ef 1.4-5; Rm 8.29
  3. **Chamado eficaz**: Rm 8.30; 2 Tm 1.9; WCF e 1689, cap. 10
  4. **Regeneração**: Jo 3.3-8; Ef 2.5; Tt 3.5
  5. **Conversão (fé e arrependimento)**: Mc 1.15; At 20.21
  6. **Justificação** (ato): Rm 5.1; BC 33
  7. **Adoção** (ato): Gl 4.4-7; BC 34
  8. **Santificação** (obra): 1 Ts 4.3; 2 Co 3.18; BC 35
  9. **Perseverança**: Jo 10.28; Fp 1.6; cap. 17
  10. **Glorificação**: Rm 8.30; 1 Co 15.42-44; 1 Jo 3.2
- Um arco envolvendo tudo: "UNIÃO COM CRISTO, 'nele' (Ef 1.3-14)". Nota: "ordem lógica, não necessariamente cronológica; regeneração, fé e justificação são simultâneas no tempo". Etiquetas com a semana do livro em cada elo (19, 18, 17, 17, 19, 31, 51, 50).

**(e) Atos 1.8 em círculos concêntricos (semana 22, retomado na 46)**:
1. **Jerusalém**: At 1–7, c. 30–34 d.C. (Pentecostes, At 2; Estêvão, At 7)
2. **Judeia e Samaria**: At 8–12 (Filipe em Samaria, At 8.5; o eunuco, At 8.26; Pedro em Jope e Cesareia, At 9.36–10.48)
3. **Confins da terra**: At 13–28 (Antioquia → Ásia Menor → Grécia → Roma, At 28.14-31)

Ao lado, o "sumário de progresso" de Lucas: At 6.7; 9.31; 12.24; 16.5; 19.20; 28.31.

**(f) Mapa: as nações em Pentecostes (At 2.9-11) (semana 22)** — Partos (≈ 36 N, 58 E), Medos (≈ 35 N, 48 E), Elamitas (≈ 32 N, 49 E), Mesopotâmia, Judeia, Capadócia (≈ 38.5 N, 35 E), Ponto (≈ 41 N, 37 E), Ásia (Éfeso, 37.94 N, 27.34 E), Frígia (≈ 39 N, 30.5 E), Panfília (≈ 37 N, 31 E), Egito, Líbia/Cirene (32.82 N, 21.86 E), Roma (41.89 N, 12.49 E), Creta (35.2 N, 24.9 E), Arábia (Nabateia, ≈ 30.3 N, 35.4 E). Todas com setas convergindo para Jerusalém. Legenda: "Babel dispersou (Gn 11); Pentecostes reúne (At 2)".

### Unidade 5 — Caminhando com Deus (semanas 23–30)

- **Estrutura do Pai Nosso (semana 23)**: escada em duas metades. "Teu": nome, Reino, vontade. "Nosso": pão, perdão, proteção (tentação/mal). A doxologia aparece à parte, marcada como "presente na ARC (Mt 6.13b), ausente nos manuscritos mais antigos".
- **Fluxograma do Sermão do Monte, Mt 5–7 (semanas 27–28)**: Bem-aventuranças (5.3-12) → Sal e luz (5.13-16) → Jesus e a Lei (5.17-20) → 6 antíteses (5.21-48) → Piedade em secreto: esmola, oração, jejum (6.1-18) → Tesouros e ansiedade (6.19-34) → Relacionamentos (7.1-12) → Dois caminhos, árvores, construtores (7.13-27).
- **Tabela das seis antíteses (semana 28)**: "Ouvistes" (Êx 20.13; 20.14; Dt 24.1; Lv 19.12 / Nm 30.2; Êx 21.24; Lv 19.18) ao lado de "Eu, porém, vos digo" (Mt 5.22; 5.28; 5.32; 5.34-37; 5.39-42; 5.44-48).
- **Mapa: o monte das Bem-aventuranças e Cafarnaum (semana 27)**: o local tradicional (32.881 N, 35.556 E) e o anfiteatro natural de Tabgha, com destaque no mapa da Galileia que já existe.
- **Escada das Bem-aventuranças (semana 27)**: degraus de "pobres de espírito" até "perseguidos", com o versículo do AT ao lado de cada um (Is 57.15; Is 61.2; Sl 37.11; Is 55.1-2; Pv 14.21; Sl 24.4; Is 52.7; Jr 20.2).
- **Diagrama de meditação (semana 24)**: Ler → Meditar (o hebraico *hagah*, "murmurar") → Orar → Praticar, com Js 1.8, Sl 1.2 e Tg 1.22-25.

### Unidade 6 — O caráter de Cristo em nós (semanas 31–36)

- **Gráfico da santificação (semana 31)**: curva de crescimento real, mas com altos e baixos, ao longo da vida. Eixo do tempo: "conversão (justificação, um ato)" → "santificação (processo, Fp 2.12-13)" → "glorificação (1 Jo 3.2)". Comparar com a linha reta e plana da justificação (Rm 8.1).
- **Ciclo da tentação (semana 32)**: Desejo (Tg 1.14) → Isca → Concepção → Pecado → Morte (Tg 1.15). Junto, os quatro passos de Acã (Js 7.21) e de Eva (Gn 3.6), com setas de "rota de fuga" em cada passo (1 Co 10.13; 2 Tm 2.22).
- **Barra comparativa das dívidas (semana 33)**: 10.000 talentos = 60.000.000 denários (≈ 200.000 anos de salário diário) contra 100 denários (≈ 3 meses de trabalho). Escala logarítmica ou a imagem de "uma moeda ao lado de um estádio cheio". Mt 18.24, 28; Mt 20.2.
- **As 15 características do amor (semana 35)**: 1 Co 13.4-7, com uma coluna "Jesus fez isto", por exemplo paciente (2 Pe 3.9), bondoso (Mc 10.16), "não busca os seus interesses" (Rm 15.3), "tudo suporta" (Hb 12.2).
- **Lamento em três passos (semana 36)**: Queixa (Sl 13.1-2) → Pedido (13.3-4) → Confiança (13.5-6), com a estrutura quiástica de Lamentações (5 capítulos e o centro em 3.22-23).

### Unidade 7 — Igreja e relacionamentos (semanas 37–43)

- **Imagens da Igreja (semana 37)**: mosaico de 5 ícones. Corpo (1 Co 12.27), Família (Ef 2.19), Templo (1 Pe 2.5), Noiva (Ef 5.25-27; Ap 19.7) e Rebanho (Jo 10.16). Junto, as três marcas da igreja verdadeira (Confissão Belga 29): Palavra, sacramentos e disciplina.
- **Corrente do discipulado (semana 39)**: 2 Tm 2.2 em quatro gerações, Paulo → Timóteo → homens fiéis → outros. Ao lado, a pirâmide de relações: mentor ↑, amigos ↔, discípulo ↓.
- **Mapa das igrejas do NT (semanas 37–39)**: as cidades das cartas, que são Roma, Corinto, Galácia (região), Éfeso, Filipos, Colossos (37.79 N, 29.26 E), Tessalônica, e as sete igrejas do Apocalipse (Éfeso, Esmirna 38.42 N 27.14 E, Pérgamo 39.13 N 27.18 E, Tiatira 38.92 N 27.84 E, Sardes 38.49 N 28.04 E, Filadélfia 38.35 N 28.52 E, Laodiceia 37.84 N 29.11 E).
- **Diagrama de Efésios 5.21-33 (semana 40)**: Cristo e a Igreja no alto; marido e esposa embaixo. Setas: marido "ama e se entrega" (v. 25); esposa "respeita e apoia" (v. 33); ambos "sujeitando-vos uns aos outros" (v. 21). Base: Gn 2.24, que é citado em Mt 19.5 e em Ef 5.31.
- **Filtro da língua (semana 43)**: quatro portões antes da boca, "É verdade? É necessário? É gentil? Edifica?" (Ef 4.15, 29; Cl 4.6).

### Unidade 8 — Missão (semanas 44–48)

**(a) Mapa: a estrada de Jerusalém a Jericó (semana 44)** — perfil de elevação de Jerusalém (≈ +750 m) até Jericó (≈ −250 m), em ≈ 27 km. Marcar o Wadi Qelt e a "Estalagem do Bom Samaritano" (tradição, 31.82 N, 35.35 E). Incluir 2 Cr 28.15 ("a Jericó, cidade das palmeiras").

**(b) Mapa: as viagens de Paulo (semana 46, retomado na 37)** — Mediterrâneo oriental, de 30 a 42 N e de 12 a 37 E. Quatro cores, datas aproximadas.
- **1ª viagem, c. 46–48 d.C. (At 13–14), vermelho:** Antioquia da Síria (36.20 N, 36.16 E) → Selêucia (36.12 N, 35.93 E) → Salamina (35.18 N, 33.90 E) → Pafos (34.76 N, 32.41 E) → Perge (36.96 N, 30.85 E) → Antioquia da Pisídia (38.31 N, 31.19 E) → Icônio (37.87 N, 32.49 E) → Listra (37.58 N, 32.45 E) → Derbe (37.35 N, 33.36 E) → volta por Listra, Icônio e Antioquia → Atália (36.89 N, 30.70 E) → Antioquia.
- **Concílio de Jerusalém, c. 49 (At 15)**: estrela em Jerusalém.
- **2ª viagem, c. 49–52 (At 15.36–18.22), azul:** Antioquia → Tarso (36.92 N, 34.89 E) → Derbe → Listra (Timóteo, At 16.1) → Frígia e Galácia → Trôade (39.75 N, 26.16 E; a visão do macedônio, At 16.9) → Samotrácia → Neápolis (40.94 N, 24.41 E) → Filipos (41.01 N, 24.29 E; Lídia e o carcereiro) → Anfípolis → Apolônia → Tessalônica (40.64 N, 22.94 E) → Bereia (40.52 N, 22.20 E) → Atenas (37.97 N, 23.72 E; At 17) → Corinto (37.91 N, 22.88 E; 18 meses, At 18.11) → Cencreia → Éfeso (37.94 N, 27.34 E) → Cesareia (32.50 N, 34.89 E) → Jerusalém → Antioquia.
- **3ª viagem, c. 53–57 (At 18.23–21.17), verde:** Antioquia → Galácia e Frígia → Éfeso (≈ 3 anos, At 20.31) → Macedônia → Grécia (3 meses, At 20.3) → Filipos → Trôade (Êutico, At 20.9) → Assôs → Mitilene → Mileto (37.53 N, 27.28 E; discurso aos presbíteros, At 20.17-38) → Cós → Rodes → Pátara → Tiro (33.27 N, 35.20 E) → Ptolemaida → Cesareia → Jerusalém (prisão, At 21.33).
- **Viagem a Roma, c. 59–60 (At 27–28), roxo, tracejado:** Cesareia (2 anos preso, At 24.27) → Sidom → Mirra (36.26 N, 29.98 E) → Bons Portos, Creta (34.93 N, 24.80 E) → tempestade e naufrágio em Malta (35.95 N, 14.40 E) → Siracusa (37.07 N, 15.29 E) → Régio (38.11 N, 15.65 E) → Putéoli (40.82 N, 14.12 E) → Fórum de Ápio e Três Vendas → Roma (41.89 N, 12.49 E; 2 anos em casa alugada, At 28.30).
- **Caixa "Cartas e onde foram escritas" (aprox.):** Gálatas c. 48–55; 1–2 Tessalonicenses, de Corinto, c. 50–51; 1 Coríntios, de Éfeso, c. 55; 2 Coríntios, da Macedônia, c. 56; Romanos, de Corinto, c. 57; Efésios, Filipenses, Colossenses e Filemom, de Roma, c. 60–62; 1 Timóteo e Tito, c. 62–64; 2 Timóteo, de Roma, c. 64–67.

**(c) Figura da armadura (semana 47)**: silhueta de soldado romano com seis peças rotuladas e a fonte no AT. Cinto (Is 11.5), couraça e capacete (Is 59.17), calçados (Is 52.7), escudo (Sl 18.2; Gn 15.1), espada (Is 49.2; Hb 4.12). A oração fica como "linha de comunicação" (Ef 6.18).

**(d) Roda da mordomia (semana 48)**: Tempo (Sl 90.12; Ef 5.16), Corpo (1 Co 6.19-20), Dons (1 Pe 4.10), Dinheiro (2 Co 9.7), Criação (Gn 2.15) e Descanso (Êx 20.8-11; Mc 2.27). No centro: "Do Senhor é a terra (Sl 24.1) · fiéis despenseiros (1 Co 4.2)".

### Unidade 9 — Esperança (semanas 49–52)

- **Diagrama "já e ainda não" (semanas 12 e 49)**: duas eras sobrepostas. "Este século" segue até a 2ª vinda; "o século vindouro" começa na 1ª vinda (cruz, ressurreição, Pentecostes). A sobreposição é "nosso tempo" (1 Co 10.11; Hb 6.5). Marcos: Encarnação (Gl 4.4), Cruz e ressurreição (c. 30/33 d.C.), Pentecostes, Igreja em missão (Mt 24.14), Volta de Cristo (At 1.11), Ressurreição e juízo (Jo 5.28-29), Nova criação (Ap 21).
- **Quadro das certezas da volta de Cristo (semana 49)**: pessoal (At 1.11), visível (Ap 1.7), gloriosa (Mt 24.30), repentina (1 Ts 5.2), ressurreição de todos (Jo 5.28-29; At 24.15), juízo (2 Co 5.10), dia desconhecido (Mt 24.36). Num quadro secundário, discreto: "posições sobre o milênio presentes na tradição reformada: amilenismo, pós-milenismo, pré-milenismo histórico".
- **Infográfico "Do Jardim à Cidade" (semana 50)**: transformar a tabela existente em duas ilustrações espelhadas, Éden (Gn 2) e Nova Jerusalém (Ap 21–22). Itens ligados: rio (Gn 2.10 / Ap 22.1), árvore da vida (Gn 2.9 / Ap 22.2), ouro e pedras (Gn 2.11-12 / Ap 21.18-21), presença de Deus (Gn 3.8 / Ap 21.3), maldição (Gn 3.17 / Ap 22.3) e a cidade como cubo de 12.000 estádios (Ap 21.16), ligado ao cubo do Santo dos Santos (1 Rs 6.20).
- **Mapa da linha do tempo pessoal do ano (semana 52)**: as 52 semanas em espiral, agrupadas nas 9 unidades, com espaço para o casal marcar "a semana mais marcante" e retomar a figura da Grande História.

---

### Observação final para a equipe

As correções da seção 0 e a tabela da seção 1 são objetivas e verificáveis. As da seção 2 são de precisão e prudência pastoral. Nenhuma delas altera a linha doutrinária do livro, que permanece coerente com a fé reformada presbiteriana e batista.
