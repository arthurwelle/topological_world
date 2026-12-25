# Mapa topológico do mundo: plano de execução

## 1. O que foi verificado

### Links
| Fonte | Situação |
|---|---|
| tafc.space (página do autor) | Não lida: certificado TLS expirado em 17/12/2026 |
| Reddit 1fubjhy | Lido pelo PDF salvo em `referencias/reddit/` |
| Kottke, Maproom, Vivid Maps, TYWKIWDBI | Lidos. Autor: Tom Comerford, 2020. Começou com um diagrama de Voronoi e terminou no Inkscape |

Nenhuma página lida declara licença para o mapa. Antes de publicar algo derivado, falta ver a página do autor ou perguntar a ele.

### Imagens
- `hbv9ck4s2bsd1.jpeg` (2048 px): versão original, a que foi criticada no Reddit.
- `1l9fsn0k3h3d1.jpeg` (2000 px): versão revisada. **É a melhor base.**
- SVG de teste: 2.667 paths em 52 cores, nomes virados em manchas, nenhum país identificado. Descartar.

### Erros medidos
`scripts/01_audita_adjacencia.py` extrai as fronteiras dos pixels e compara com a base mledoze. São 156 territórios, sem contar o anel de ilhas.

| Problema | Original | Revisada |
|---|---|---|
| Chile–Paraguai (não existe) | errado | corrigido |
| Argentina–Bolívia ausente | errado | corrigido |
| Etiópia–Uganda (não existe), Quênia–Sudão do Sul ausente | errado | corrigido |
| Brasil–França (Guiana Francesa) ausente | errado | corrigido |
| Suriname–França (Guiana Francesa) | ausente | só se tocam num ponto |
| **Brasil sem litoral** | ok | **erro novo: a Guiana Francesa tapa a costa** |
| Croácia–Montenegro ausente | errado | errado |
| Palestina–Egito ausente, Palestina sem mar (Gaza) | errado | errado |
| Argélia–Saara Ocidental ausente; Marrocos encosta na Mauritânia | errado | errado |
| Rússia–Polônia e Rússia–Lituânia (Kaliningrado) | ausente | ausente |
| Azerbaijão–Turquia (Nakhchivan) | ausente | ausente |
| Angola–Congo (Cabinda) | ausente | ausente |
| Espanha–Marrocos (Ceuta e Melilla) | ausente | ausente |
| Bahrein ausente; mar Negro sem ligação com o Mediterrâneo | errado | errado |
| Grafias "Nicuragua" e "Repbulic" | errado | errado |

Não são erros, são convenções: Malásia–Singapura (ponte), Reino Unido–França (túnel, só na revisada), Somalilândia separada, Cáspio desenhado como mar.

Limite do método: arcos muito curtos podem escapar. Quênia–Uganda e Tanzânia–Uganda escaparam na revisada e foram confirmados a olho (`CONFIRMED` no script). O anel de ilhas não foi auditado por script.

### Dá para consertar?
Sim, quase tudo. Um mapa plano com cada país em uma peça só exige um grafo planar. Testado:
- Sem exclaves, o grafo é planar.
- Kaliningrado, Cabinda, Ceuta/Melilla, Guiana Francesa, Dubrovnik, Gaza, Irlanda do Norte e St. Martin cabem **todos juntos**.
- Só **Nakhchivan** quebra: precisa ser uma segunda peça do Azerbaijão.

O teste cobre fronteiras, não litoral. Manter a costa de todos pode exigir mais peças separadas (o caso do Brasil mostra isso).

## 2. Regras adotadas
1. **Países:** 193 membros da ONU + 2 observadores (Vaticano e Palestina).
2. **Fora da lista, mas com território:** Kosovo, Taiwan e Saara Ocidental, com hachura.
3. **Somalilândia:** dentro da Somália.
4. **Exclaves e territórios:** entram, como peça própria, os que criam fronteira entre dois países que não a teriam: Kaliningrado, Nakhchivan, Cabinda, Ceuta e Melilla, Guiana Francesa, Dubrovnik, Gaza, Gibraltar, Irlanda do Norte (já no par de ilhas), Saint-Martin, Ilha Hans e Dhekelia.
5. **Só fronteira terrestre.** Pontes e túneis não contam; Singapura foi para o anel.
6. **Mares:** Negro ligado ao Mediterrâneo pelo Bósforo, o que separa a Trácia do resto da Turquia. Cáspio é lago, com cor própria.

## 3. Método
1. `01`: identifica cada país nos pixels da versão revisada.
2. `03`: cada fronteira vira **uma linha só**, suavizada e usada pelos dois vizinhos. Mares são formas exatas. Os consertos estão em `PIECES`, `BOSPORUS` e `labels()`.
3. `03`: audita fronteiras e litoral contra a mledoze e gira 90° (norte em cima).
4. `04`: encaixa os nomes em português e grava os arquivos finais.

Resultado da auditoria: 324 fronteiras esperadas, 324 obtidas, nenhuma sobrando; litoral correto; nenhum país da ONU ausente; nenhuma sobreposição.

## 4. Etapas
| Etapa | Situação |
|---|---|
| Auditar, definir regras, redesenhar, consertar, girar, nomes | feito |
| Ligar ao mapa comum | feito: `mapa_ligado.html` |
| Representar dados (colorir por indicador) | a fazer |
| Publicar | a fazer; depende da licença do original |

Para refazer tudo, na raiz do projeto:
```
Rscript scripts/02_baixa_mapa_comum.R
python scripts/03_desenha_topo.py
python scripts/04_gera_saida.py
```

## 4b. Versões em linhas retas
Desenho próprio, sem usar o do Comerford. Uma versão com geografia arredondada foi testada e descartada: parecia um mapa comum piorado.

1. `05`: recorta a geografia real nas mesmas peças da versão circular e confere as fronteiras.
2. `06` e `07`: abre espaço para os países pequenos e gera uma grade com as vizinhanças exatas.
3. `08`: transforma toda fronteira em linha horizontal ou vertical, com poucas dobras (modelo de fluxo de Tamassia), e ajusta os tamanhos sem deixar linhas se cruzarem. Repete para muitas combinações de dobras e guarda a melhor.
4. `09`: põe as ilhas na moldura, audita fronteiras e litoral e grava os arquivos. O losango é o quadrado girado 45 graus.

O tamanho-alvo de cada país cresce com o número de vizinhos, mas é só um guia: o encaixe manda.

```
python scripts/05_base_geografica.py
python scripts/06_deforma.py
python scripts/07_corrige_grade.py
python scripts/08_ortogonal.py quadrado 45      (idem retangulo)
python scripts/09_desenha_retas.py quadrado losango retangulo
```

## 4c. Quadrado com diagonais
Mesma rede de fronteiras do quadrado, mas as linhas também podem correr a 45 graus. Objetivo: trocar as tiras compridas por países compactos.

1. `10_prepara_diagonais.py`: parte do quadrado pronto e solta os litorais da moldura, com um canal de mar em volta.
2. `10_diagonais.js`: move vértices e linhas aos poucos (recozimento simulado). Premia forma compacta, tamanho próximo do alvo e poucas dobras; recusa todo passo em que uma linha cruzaria outra.
3. `09`: confere que toda linha está em múltiplo de 45 graus, audita e grava os arquivos.

Foram seis sorteios de 7 minutos; ficou o 4, de menor energia, salvo em `dados/processados/diagonais.json`. O limite é por tempo, então repetir não dá um desenho idêntico.

Comprimento dividido pela largura, mediana dos países: 4,2 no quadrado reto e 1,4 com diagonais; o pior caso caiu de 61 para 3,5.

```
python scripts/10_prepara_diagonais.py
node scripts/10_diagonais.js 420 4 dados/processados/diagonais.json
python scripts/09_desenha_retas.py diagonais
```

## 4d. Página única
`mapa_topologico.html` reúne as seis versões, com uma barra lateral que se esconde: busca, formato, cores e idioma. O país fixado continua marcado ao trocar. O endereço aceita formato, cores, idioma e país: `#losango`, `#noite`, `#losango/noite/lang=de/BR`.

Idiomas: português, inglês, espanhol, francês, alemão, chinês simplificado e japonês. Nomes e textos ficam em `scripts/idiomas.py`; o modelo da página, em `scripts/modelo_unico.html`. Os nomes são reencaixados em cada peça para cada idioma. Traduções ainda sem revisão de falantes nativos.

Mapa comum em seis projeções, escolhidas no canto superior direito do mapa: Goode homolosina (padrão), Equal Earth (de áreas iguais, cujo uso a Assembleia Geral da ONU incentivou em 4/9/2026, resolução não obrigatória), Winkel tripel, Robinson, Goode homolosina, Dymaxion e Imago. A Imago (Kunimune, 2017) substitui o AuthaGraph, que não tem implementação aberta; usa k = 0,68, o valor mais próximo dele. Sem Mercator.

As projeções são calculadas uma vez com d3 no Node: `15_exporta_geo.py` grava os países em graus (`dados/processados/paises_geo.json`, já simplificados juntos para as fronteiras continuarem comuns) e `15_projecoes.js` grava os caminhos de cada projeção em `dados/processados/projecoes.json`, com coordenadas inteiras e passos relativos (cerca de 90 KB por projeção). Países pequenos demais para apontar ganham um ponto. A página não carrega d3.

Ordem da coluna da direita: mapa comum, uma linha pequena sobre a projeção, legenda e lista de vizinhos (a lista cresce com os mares e fica por último, para a legenda não pular). O texto sobre as regras fica embaixo do mapa topológico, com a mesma largura.

Formatos na ordem: círculo, quadrado com diagonais, com mares e oceanos, losango, quadrado, retângulo. Padrão: quadrado com diagonais ou círculo, sorteado a cada visita sem formato no endereço; paleta Modernista, projeção Goode, controles escondidos e inglês (as duas páginas; o idioma do navegador não é usado). No desktop, título e subtítulo ficam presos no topo da coluna do mapa comum. O endereço aceita também a projeção: `#diagonais/noite/robinson/lang=en`.

Desde dezembro de 2026, o site e o pôster oferecem só três formatos: quadrado com diagonais, com mares e oceanos e círculo com mares e oceanos (`SITE` em `11_pagina_unica.py`). As outras versões continuam no repositório e podem voltar à lista. Endereços antigos abrem o formato mais próximo: `circulo` vai para o círculo com mares; `quadrado`, `losango` e `retangulo`, para o quadrado com diagonais. Na visita sem formato no endereço, o sorteio é entre o quadrado com diagonais e o círculo com mares.

A caixa "Nomes no mapa", logo abaixo dos formatos, liga e desliga os nomes de países e mares (os balões das linhas e a lista de vizinhos continuam). A escolha vai para o endereço (`sem-nomes`) e para o link do pôster, que então sai sem nomes e sem as notas de siglas.

Modo desafio (botão "Desafio", `challenge` no endereço): os nomes de países e mares somem; clicar numa peça abre uma caixa "Que país é este?" (ou "Que mar é este?"), e o jogador escreve o nome em qualquer língua. A resposta é comparada com o nome nas oito línguas e com os apelidos de `APELIDOS` (`scripts/idiomas.py`), tirando acentos, maiúsculas, espaços e palavras como de, the, república (e mar, oceano, golfo, sea, ocean nos mares), por escrito e por uma chave fonética para o alfabeto latino (sh, ch, j e g suave iguais; c, k, q iguais; s e z; y e i; w e v; h mudo; letras dobradas); hiragana vale como katakana. Tolera um ou mais erros de digitação conforme o tamanho do nome, mas um palpite mais perto de outro país conta como esse outro ("Austrália fica em outro lugar"). Ao acertar, o nome volta à peça e o país ganha cor no mapa comum, que fica cinza até ser descoberto. "Mostrar resposta" revela e conta à parte. Placar (países, mares nas versões com mares, erros, respostas vistas) abaixo do mapa comum, salvo no navegador (`localStorage`, chave `topo-desafio`), com "Recomeçar". No desafio ficam desligados a busca, os balões das linhas, a lista de vizinhos e o nome no `<title>` das peças. Cada nome em `E` leva o código da peça (dois para as ilhas divididas), para mostrar só os achados; o pôster tira esses códigos. Teste no navegador: 73 palpites de países e 21 de mares dão o resultado esperado.

No celular (até 900 px de largura): o país ou mar tocado aparece numa barra fixa no pé da tela (nome, vizinhos, costa), que fecha no ×; no desafio a barra mostra o placar, e a explicação some depois da primeira resposta. A página ganha embaixo a altura da barra (`--barra`), para nada ficar escondido. Dois dedos ampliam o mapa topológico (até 12 vezes, mudando o `viewBox`, então os nomes crescem junto); ampliado, um dedo arrasta o mapa, e um toque sem arrastar ainda escolhe a peça ou abre a pergunta do desafio. O botão "Mapa inteiro" volta ao todo e só aparece enquanto o mapa ampliado está na tela. Sem ampliar, um dedo rola a página. Em tela de toque (`hover:none`) os textos dizem "toque" em vez de "passe o mouse" e "clique" (`intro_toque`, `d_intro_toque`). A caixa do desafio usa letra de 16 px (o iPhone não amplia a página ao escrever) e fica dentro da parte visível da tela, acima do teclado e da barra. "Achou um erro?" vai para o fim da página, em vez de ficar por cima do texto (também na metodologia). Teste em tela de 390 × 844 com toque: barra, ×, pinça, arrasto, toque com zoom, "Mapa inteiro", desafio e caixa sem erros de JavaScript; no computador nada muda.

O mapa não pula no computador: antes ele ficava centrado na altura da linha, e a lista longa do Pacífico deixava a coluna de texto mais alta que o mapa, que descia e saía de baixo do mouse (até 70 px em 1100 × 800), a lista encolhia, e assim por diante. Agora o mapa fica no topo da linha; enquanto o mouse está num mapa, a caixa de texto só cresce (`firma()` fixa a altura mínima) e volta ao normal quando ele sai; e o espaço da barra de rolagem fica reservado (`scrollbar-gutter:stable`), para a página não estreitar quando a lista a deixa mais alta que a tela. Teste com o mouse de verdade em 1920 × 1080, 1440 × 900 e 1000 × 900: Pacífico, Rússia, Pacífico e fora, com o mapa parado.

A busca aceita o nome exato em qualquer idioma ou, no idioma atual, o começo de um nome só; Enter escolhe a primeira sugestão.

As paletas ficam em `scripts/paletas.json`; `mar` é a cor do mar e do fundo da página. Nas paletas novas, menos Cinza, continentes que se tocam foram conferidos para quem confunde vermelho e verde; a Contraste (antes chamada Daltonismo; `#daltonismo` ainda funciona) separa mais as cores, sobre fundo escuro. Atlas e os SVG soltos seguem com as cores originais, em que Europa e Américas se confundem para daltônicos.

Refazer depois de mudar qualquer versão:

```
python scripts/15_exporta_geo.py
node scripts/15_projecoes.js <pasta node_modules>
python scripts/11_pagina_unica.py
```

## 4e. Metodologia
`metodologia.html` explica as regras com recortes dos dados reais, lado a lado com o mapa. Está ligada à barra lateral da página única e usa a mesma paleta. Abre no idioma escolhido no mapa e tem seletor próprio. O texto em português fica em `scripts/modelo_metodologia.html` (entre `[[` e `]]`); os diagramas e as tabelas, em `scripts/12_metodologia.py`; as traduções, em `scripts/textos_metodologia.json`. Frase nova sem tradução faz o programa parar. Ele também para com erro se uma afirmação sobre fronteira deixar de valer.

```
python scripts/12_metodologia.py
```

O mapa comum passou a seguir as regras do projeto: Saara Ocidental inteiro (a Natural Earth dava a maior parte a Marrocos) e Crimeia na Ucrânia (dava à Rússia). Está em `geography()`, no `04`. Golã continua com Israel, como na base. Conferência: 319 das 324 fronteiras aparecem também no mapa comum e nenhuma sobra; as outras 5 são pequenas demais para a escala.

Segundo mapa de referência: Fernando Gómez (u/fergomar, r/MapPorn), em `referencias/imagens/`. A ideia dos comentários de tratar mares e oceanos como peças virou a seção 4f.

## 4f. Mares e oceanos como peças
Experiência: 24 mares e oceanos com nome. O mapa passa a mostrar também quem tem costa em qual mar (236 pares de país e mar) e quais mares se tocam (35).

1. `mares.py`: quais áreas da Natural Earth formam cada mar, tamanho de cada peça e nomes em 8 idiomas.
2. `13_base_mares.py`: geografia real em projeção centrada no leste da Europa. O Pacífico fica do lado oposto do globo e por isso vira o anel em volta de tudo. Gera a grade com os 625 contatos entre peças.
3. `08 mares`, `10_prepara mares` e `10_diagonais.js`: mesmo motor das outras versões.
4. `14_desenha_mares.py`: põe cada ilha dentro do seu mar, perto da posição relativa real, e as do Pacífico no lado direito do anel. Audita peça por peça contra a grade.

Decisões:
- Sem pontes de terra. Alasca, Irlanda do Norte, Malásia Peninsular, Kalimantan, Timor Ocidental e Papua viram peças; a parte dinamarquesa da Ilha Hans se junta à Groenlândia. São 218 peças de terra, mais o Cáspio e os 24 mares.
- Ilhas do mesmo arquipélago são unidas só em três lugares: Honshu e Hokkaido, Luzon e Mindanao, Sumatra e Java.
- Mares pequenos ficam dentro dos maiores; outra divisão daria outros contatos.
- A base não leva o mar de Okhotsk até Hokkaido; foi corrigido em `sea_table()`.
- Costas que só existem em ilhas menores não aparecem. Antártida também não.

```
python scripts/13_base_mares.py
python scripts/08_ortogonal.py mares 8
python scripts/10_prepara_diagonais.py mares
node scripts/10_diagonais.js 480 SEMENTE dados/processados/mares.json mares
python scripts/14_desenha_mares.py
```

## 4f2. Círculo com mares e oceanos
Parte do quadrado com mares (scripts 13, 08, 10 e 14). `scripts/19_curvas_mares.py curvas` leva as junções para um disco (mapeamento elíptico; a borda do quadrado vai para o círculo) e redesenha cada fronteira entre duas junções como um arco de círculo que passa pelo meio da linha antiga. As fronteiras que eram retas também curvam, pelo menos 12% do comprimento. Onde dois arcos se cruzariam, os dois ficam mais retos, passo a passo, até a linha antiga se preciso. Ilhas viram pequenos círculos; o Pacífico é o anel de fora. Mesma auditoria do script 14 (625 contatos, 324 fronteiras, litoral). Tentativas descartadas em `legacy/`: anéis concêntricos com centro no Mediterrâneo ou na Turquia (`circulo_mares_aneis`), um arco só nas linhas que dobravam e cantos arredondados (`circulo_mares_curvas`).

Ajustes pontuais (dezembro de 2026):
- Gibraltar é uma bola do tamanho da menor ilha, no mesmo lugar (encosta na Espanha, no Mediterrâneo e no Atlântico).
- Irlanda, Bahamas e Cabo Verde trocam de lugar (`SWAP`): Irlanda perto da Grã-Bretanha, Cabo Verde perto da África. Cada uma mantém o tamanho, só o centro muda.
- As ilhas guardam pelo menos 9 unidades da borda do mar (Sri Lanka encostava no arco do Mar Arábico).
- Ilhas do Pacífico: tamanho das ilhas do Índico (Nova Zelândia o dobro, `BIG_PACIFIC`), juntas em torno do ângulo da Austrália, de norte a sul.
- São Martinho (França e Países Baixos, `SMALL_SHARED`): as duas metades encolhem juntas até 1,6 vez a menor ilha, em direção ao ponto onde o Caribe encontra o Atlântico; a sobra volta ao mar mais próximo.
- Canais de Panamá e Suez (`CANALS`): linha pontilhada azul de um mar ao outro pelo meio do país. O nome do país é cortado em duas metades, uma de cada lado da linha (script 11 lê `canais_circulo_mares.json`).
- Pontes e túneis entre países (`LINKS`): Eurotúnel (Reino Unido e França), Øresund (Dinamarca e Suécia), Rei Fahd (Bahrein e Arábia Saudita), Johor (Singapura e Malásia). Linha pontilhada cinza, que contrasta com o mar de cada paleta; o Eurotúnel só atravessa o Mar do Norte; reta ou arco quando cabe na água, senão o caminho mais curto pela água, longe da costa. Não contam como fronteira.

Quadrado com mares (script 14) com os mesmos ajustes: troca Irlanda, Bahamas e Cabo Verde (o mar em volta é refeito depois da troca); canais de Panamá e Suez e pontes e túneis, com as funções do script 19 (`canais_mares.json` para o script 11 partir os nomes); ilhas do Pacífico do tamanho das do Índico, juntas na altura da Austrália, com a Nova Zelândia em 84.

Em todas as paletas, a borda entre mares usa uma mistura de 45% do texto com o fundo (antes usava `--linha`, que em Noite e Vinho é a cor do fundo e sumia). Os oceanos que não são o Pacífico ganham um terceiro tom (5% do texto). O pôster segue a projeção escolhida no mapa comum (`proj=` no endereço).

Ajustes seguintes nas duas versões com mares: canais em linha reta de um mar ao outro, com o nome do país inteiro por cima (sem partir); Gibraltar pequeno também no quadrado (função `gibraltar` do script 19); Ilha Hans recortada por uma linha reta, cada parte com a sua área (função `hans`): o corte gira até o lado canadense tocar só o mar que já tocava (no círculo, 110° a partir da direção das Américas; no quadrado, 120°). A faixa fina dinamarquesa só volta se nenhum ângulo servir. No quadrado, Irlanda e Cabo Verde trocam de lugar (as Bahamas ficam onde estavam).

## 4f3. Ilhas divididas entre dois países
Outros ajustes com mares: no círculo, Antígua e Barbuda e Barbados (faces entre o Caribe e o Atlântico) encolhem até o tamanho das ilhas vizinhas, em direção ao ponto onde os dois mares se encontram (`SMALL_FACES`); o nome da Rússia vai para o braço oeste, não para o topo do mapa (`NAME_AREA` no script 11). No quadrado, a linha do canal do Panamá passa abaixo do nome (`low` em `canals`), e a fileira do Pacífico sobe: a Nova Zelândia fica logo abaixo da Austrália.

Siglas no pôster: um nome que sairia abaixo de 6 pt na folha A1 vira as iniciais na língua do mapa (SVG, TT, RU…), se elas couberem bem maiores, com uma nota de rodapé abaixo da legenda ("SVG: São Vicente e Granadinas"). Nomes de uma palavra e as línguas chinesa, japonesa e árabe ficam por extenso. Os pedaços separados que não cabem também usam as iniciais do país (na página, antes era o código ISO).

Nada abaixo de 6 pt nas versões com mares (A1): no quadrado, o Pacífico tem metade da largura em cima, embaixo e à esquerda (61; o nome em uma linha) e a largura toda só à direita, onde ficam as ilhas, agora retângulos largos para o nome caber numa linha; as ilhas do Índico ficam a 45°, retângulos ao longo da faixa diagonal do oceano (`ALONG`); a metade da Indonésia no Timor ficou do tamanho da outra; Liechtenstein é alargado para dentro da Áustria e da Suíça (`GROW`); o Vaticano é maior (`ENCLAVE`). No círculo, as ilhas do Índico, do Caribe e o Timor são encaixadas como discos (não quadrados), começando maiores; as do Pacífico são do tamanho das do Índico (a Nova Zelândia maior) e a fila desce 12° (`PAC_DOWN`), longe da Rússia, com a Nova Zelândia abaixo da Austrália; para abrir o Mar de Okhotsk, a Ásia perto dele é puxada um pouco para o centro (`WARP`, deslocamento radial suave), sem mudar a topologia; São Martinho e Antígua um pouco maiores. Fica abaixo de 6 pt só o que é longo em japonês (São Cristóvão e Névis, São Vicente e Granadinas, Antígua e Barbuda: 4,4 a 4,8 pt) e alguns casos de 5,1 a 5,9 pt em outras línguas.

Na Ilha Hans (Canadá e Dinamarca) e em São Martinho (França e Países Baixos), o nome da ilha é escrito atravessando a fronteira, perpendicular a ela, em itálico, até 90% do tamanho do menor nome das duas partes na Ilha Hans e do maior em São Martinho. Os nomes dos países são encaixados no que sobra de cada peça. Nomes em `ILHAS_NOMES` (`scripts/idiomas.py`).

Revisão ponto a ponto das versões com mares: os nomes da Ilha Hans e de São Martinho ficam em cima da linha da fronteira, na cor inversa da linha (classe `corte`, calculada a partir de `--linha`, então acompanha a paleta escolhida); São Martinho a 80% (`ON_LINE_SIZE`); no círculo, o nome da Ilha Hans pode passar um pouco da ilha sobre o mar (`ON_LINE_OUT`). No quadrado, o nome do Oceano Pacífico fica em uma linha; Singapura fica ao lado da Malásia Peninsular, um pouco afastada ao longo do Mar da China Meridional para a linha pontilhada aparecer (`BESIDE`). No círculo, a linha entre o Oceano Índico e o Golfo de Bengala é reta de ponta a ponta, como se o Sri Lanka não existisse, e o Sri Lanka fica em cima dela, empurrado para dentro do golfo só o necessário para não encostar no Mar Arábico (`LK_ON_LINE`, função `straight_bay`). No quadrado, a fronteira entre Haiti e República Dominicana sobe 18 unidades, para o nome longo da República Dominicana caber maior (`MOVE_BORDER`, função `move_border` do script 19; no círculo fica como estava).

Irlanda ao lado do Reino Unido nas duas versões com mares: como o Atlântico junto à Grã-Bretanha era estreito demais, o Reino Unido desliza ao longo da fronteira entre o Atlântico e o Mar do Norte (continua tocando os dois; o lugar antigo se divide entre os mares pela reta que o atravessa) até haver espaço, e a Irlanda vai para o ponto livre mais próximo, com a Irlanda do Norte virada para a Grã-Bretanha (funções `slide_britain`, `ireland_spot` e `ireland_near` do script 19). No quadrado (opção 2 de `IE_OPTIONS`), o Reino Unido desce 140 unidades, a Irlanda fica a 85%, a 45°, e as Bahamas vão para o lugar antigo da Irlanda; no círculo (opção 1), o Reino Unido desce 100 unidades e a Irlanda mantém o tamanho. A escolha de cada mapa fica em `IE_CHOICE`; `TOPO_IE=0` desliga.

Paleta Modernista: as Américas passaram de cinza (#ccc9c6, quase a cor do mar) para violeta (#8e6cc9), conferido para daltonismo contra as outras quatro cores.

## 4f4. Fronteiras disputadas (tracejadas)
Fonte: tabela "Esri Vector Basemaps Disputed Boundaries with IDs" (documento de referência v2, janeiro de 2024, pág. 26 em diante; PDF em `docs/`, fora do repositório). `scripts/20_disputas.py` lê as 98 linhas e liga cada uma ao par de países cuja fronteira ela disputa, ou registra por que fica de fora: linhas internas (Caxemira, Abecásia, Ossétia do Sul, Chipre do Norte, Nagorno-Karabakh, zona neutra de Chipre, Hong Kong e Macau) e Guantánamo, que não cria fronteira. Resultado em `dados/processados/disputas_esri.csv`: 28 pares, todos vizinhos no mapa.

`11_pagina_unica.py` (função `disputed`, chamada em `read`, então vale para a página e para o pôster) deixa tracejada a fronteira inteira de cada par, em todas as formas. Como cada país é um polígono com contorno, cada lado cobre seu traço sólido com uma faixa da própria cor (`.faixa`, que herda cor, destaque e transparência do país) e recebe um recorte que impede o contorno de invadir o lado vizinho; por cima passa a linha `.disputa`. Legenda de traços embaixo do mapa: tracejado para fronteira disputada e, só no círculo com mares, pontilhado cinza (ponte ou túnel) e azul (canal). A metodologia ganhou a seção "Fronteiras tracejadas" com os 28 pares e a referência à Esri. Cada par da lista é um link para um artigo da Wikipédia sobre a disputa, na língua da página quando existe, senão em inglês (`python scripts/20_disputas.py wiki` grava `dados/processados/disputas_wiki.json`; precisa de internet).

A saída da Bolívia para o mar não está na tabela da Esri (é reivindicação de território, não de traçado). Entrou na tabela "E se a escolha fosse outra?": com um corredor até o Pacífico, a Bolívia ganharia costa no Pacífico nas versões com mares.

Balão (tooltip) nas linhas: na página, passar o mouse sobre uma fronteira tracejada, uma ponte, um túnel ou um canal mostra um balão na língua escolhida. Disputa: os dois países, o nome da disputa (título do artigo da Wikipédia de `disputas_wiki.json`, em inglês quando não há na língua) e a fonte (Esri). Ponte ou túnel: o nome, o que liga, um dado curto (tipo, extensão, ano de abertura) e que não conta como fronteira. Canal: o nome, os dois mares e o dado. Textos em `LIGACOES` e `d_liga`, `d_nao`, `d_fonte` (`scripts/idiomas.py`); as extensões, os anos e as traduções em chinês, japonês e árabe ainda devem ser conferidos. Cada linha ganha por cima uma faixa invisível de 14 px (`targets` em `11_pagina_unica.py`, só na página; o pôster não muda), com a chave do balão (`data-d` para o par em disputa, `data-k` para a ligação). Em tela de toque, tocar na linha abre o balão e tocar fora fecha; tocar na linha não muda o país selecionado.

## 4f5. Alguns dados (mapa coroplético)
Na barra lateral, antes de Metodologia, o seletor "Alguns dados" pinta os países por um dado, nos dois mapas, com legenda e fonte. `scripts/21_dados_tema.py` grava `dados/processados/dados_tema.json` (classes, cores e textos nas 8 línguas). Temas: IDH (PNUD via Our World in Data, faixas do PNUD com a mais alta dividida em 0,900, senão Peru e Noruega ficariam iguais), casamento entre pessoas do mesmo sexo (OWID), mão de direção (lista da Wikipédia "Left- and right-hand traffic") e língua oficial (mledoze; com mais de uma, vale a primeira de inglês, espanhol, árabe, francês, português, russo). CSVs do OWID em `dados/brutos/dados_tema/`. O tema vai no endereço (`dado=idh`). Guardados em `legacy/dados_tema/temas_guardados.py`: direitos LGBT+ (índice de Velasco; saiu por ficar parecido demais com o de casamento) e a ideia do século da independência (classes demais para a paleta). O pôster ainda usa as cores dos continentes.

## 4g. Pôsteres
Pôsteres A1 em retrato (59,4 x 84,1 cm). A página é montada no tamanho A0 e reduzida a 1/√2 na impressão (`@media print{.poster{zoom:.70627}}`), então 17 px na tela viram 9 pt no papel. Embaixo, a metodologia em 5 colunas com o texto fixo em 9 pt: a faixa tem a altura que esse texto pede. Para caber, o pôster leva uma versão curta: saem "A dois países do mar", "E se o mar também fosse peça?", "Como conferimos", "Como os desenhos nascem", "Outros mapas, outras escolhas" e "Limites" (ficam só no HTML); só Guiana Francesa e Gaza mantêm o par de mapinhas, os outros casos e esquemas ficam só no texto, e a tabela das disputas vira parágrafos (`short` e `few_drawings` em `16_poster.py`). Em cima, o mapa topológico o maior possível, com todos os nomes por extenso (os pedaços separados só viram código abaixo de 3 unidades).

```
python scripts/16_poster.py en
node scripts/16_poster.mjs poster/poster_diagonais_en.html poster/poster_circulo_en.html poster/poster_mares_en.html
inkscape poster/poster_<forma>_en.pdf --export-type=svg --export-filename=poster/poster_<forma>_en.svg
```

No site, o botão "Baixar pôster (A1)" abre `poster.html` com a forma, a paleta e a língua do mapa; a página monta o pôster no navegador e o botão "Salvar PDF" abre a janela de impressão no tamanho A1 (`python scripts/16_poster.py site`).

O PDF é vetorial e vai direto para a gráfica. O SVG vem do PDF pelo Inkscape (importador poppler, o padrão) e mantém o texto como texto; só a amostra hachurada da legenda vira imagem.

## 5. Riscos
- **Licença do original.** Mitigação: contato com o autor, crédito visível; se negar, criar um layout próprio a partir do grafo.
- **Litoral com exclaves.** Mitigação: o piloto testa o caso mais difícil primeiro.
- **Disputas territoriais.** Mitigação: regra única e publicada, sem decidir caso a caso.

## 6. Bases baixadas
| Base | Uso | Licença |
|---|---|---|
| mledoze/countries | principal: 324 fronteiras, inclui Kosovo, litoral e ONU | ODbL |
| geodatasource/country-borders | conferência: 321 fronteiras | CC BY-SA 4.0, com atribuição |

As duas só divergem em Kosovo. Três cuidados:
- A Guiana Francesa tem código próprio (GF); é preciso uni-la à França.
- Saint-Martin também está separada da França.
- A mledoze marca o Vaticano como membro da ONU; é observador.

## 7. Pastas
```
mapa_topologico.html  resultado: página única, com todas as versões
topo_mundo*.svg     resultado: mapa topológico (círculo, quadrado, losango, retângulo, diagonais, mares)
mapa_ligado*.html   resultado: cada um ligado ao mapa comum
docs/               este plano e as anotações originais
metodologia.html    resultado: regras e casos, em 8 idiomas (o árabe da direita para a esquerda)
referencias/        imagens, PDF do Reddit, SVG de teste (fica fora do GitHub)
dados/brutos/       bases originais, sem edição
dados/processados/  países, fronteiras e geometria gerada
scripts/            01 a 14, nomes e regras (paises.py, mares.py), modelos das páginas
```

### Árabe

Oitava língua (`ar`), escrita da direita para a esquerda: página do mapa (`dir` muda com a língua), metodologia (`<article dir="rtl">`, setas espelhadas, números dos diagramas com `unicode-bidi:plaintext`) e pôster (metodologia ancorada à direita). Nomes dos países do mledoze (`ara`) com ajustes em `AJUSTES["ar"]`; mares em `mares.py`; textos da metodologia em `textos_metodologia.json`; links de disputas da Wikipédia em árabe. Golfo Pérsico como "الخليج الفارسي" (nome da ONU). Tradução feita sem revisão de falante nativo.
TeX Font Info:    Overwriting math alphabet `\mathsf' in version `normal'
(Font)                  OT1/cmss/m/n --> OT1/lmss/m/n on input line 32.
LaTeX Font Info:    Overwriting math alphabet `\mathit' in version `normal'
(Font)                  OT1/cmr/m/it --> OT1/lmr/m/it on input line 33.
LaTeX Font Info:    Overwriting math alphabet `\mathtt' in version `normal'
(Font)                  OT1/cmtt/m/n --> OT1/lmtt/m/n on input line 34.
LaTeX Font Info:    Overwriting math alphabet `\mathbf' in version `bold'
(Font)                  OT1/cmr/bx/n --> OT1/lmr/bx/n on input line 35.
LaTeX Font Info:    Overwriting math alphabet `\mathsf' in version `bold'
(Font)                  OT1/cmss/bx/n --> OT1/lmss/bx/n on input line 36.
LaTeX Font Info:    Overwriting math alphabet `\mathit' in version `bold'
(Font)                  OT1/cmr/bx/it --> OT1/lmr/bx/it on input line 37.
LaTeX Font Info:    Overwriting math alphabet `\mathtt' in version `bold'
(Font)                  OT1/cmtt/m/n --> OT1/lmtt/m/n on input line 38.
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tools/longtable.sty
Package: longtable 2025-10-13 v4.24 Multi-page Table package (DPC)
\LTleft=\skip54
\LTright=\skip55
\LTpre=\skip56
\LTpost=\skip57
\LTchunksize=\count311
\LTcapwidth=\dimen169
\LT@head=\box55
\LT@firsthead=\box56
\LT@foot=\box57
\LT@lastfoot=\box58
\LT@gbox=\box59
\LT@cols=\count312
\LT@rows=\count313
\c@LT@tables=\count314
\c@LT@chunks=\count315
\LT@p@ftn=\toks24
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/booktabs/booktabs.sty
Package: booktabs 2020/01/12 v1.61803398 Publication quality tables
\heavyrulewidth=\dimen170
\lightrulewidth=\dimen171
\cmidrulewidth=\dimen172
\belowrulesep=\dimen173
\belowbottomsep=\dimen174
\aboverulesep=\dimen175
\abovetopsep=\dimen176
\cmidrulesep=\dimen177
\cmidrulekern=\dimen178
\defaultaddspace=\dimen179
\@cmidla=\count316
\@cmidlb=\count317
\@aboverulesep=\dimen180
\@belowrulesep=\dimen181
\@thisruleclass=\count318
\@lastruleclass=\count319
\@thisrulewidth=\dimen182
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tools/array.sty
Package: array 2025/09/25 v2.6n Tabular extension package (FMi)
\col@sep=\dimen183
\ar@mcellbox=\box60
\extrarowheight=\dimen184
\NC@list=\toks25
\extratabsurround=\skip58
\backup@length=\skip59
\ar@cellbox=\box61
)
\c@none=\count320
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tools/calc.sty
Package: calc 2025/03/01 v4.3b Infix arithmetic (KKT,FJ)
\calc@Acount=\count321
\calc@Bcount=\count322
\calc@Adimen=\dimen185
\calc@Bdimen=\dimen186
\calc@Askip=\skip60
\calc@Bskip=\skip61
LaTeX Info: Redefining \setlength on input line 86.
LaTeX Info: Redefining \addtolength on input line 87.
\calc@Ccount=\count323
\calc@Cskip=\skip62
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/etoolbox/etoolbox.sty
Package: etoolbox 2025/10/02 v2.5m e-TeX tools for LaTeX (JAW)
\etb@tempcnta=\count324
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/mdwtools/footnote.sty
Package: footnote 1997/01/28 1.13 Save footnotes around boxes
\fn@notes=\box62
\fn@width=\dimen187
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/graphics/graphicx.sty
Package: graphicx 2024/12/31 v1.2e Enhanced LaTeX Graphics (DPC,SPQR)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/graphics/graphics.sty
Package: graphics 2024/08/06 v1.4g Standard LaTeX Graphics (DPC,SPQR)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/graphics/trig.sty
Package: trig 2023/12/02 v1.11 sin cos tan (DPC)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/graphics-cfg/graphics.cfg
File: graphics.cfg 2016/06/04 v1.11 sample graphics configuration
)
Package graphics Info: Driver file: xetex.def on input line 106.
)
\Gin@req@height=\dimen188
\Gin@req@width=\dimen189
)
\pandoc@box=\box63
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/babel/babel.sty
Package: babel 2025/12/11 v25.17 The multilingual framework for LuaLaTeX, pdfLaTeX and XeLaTeX
\babel@savecnt=\count325
LaTeX Encoding Info:    Redeclaring text command \ij (encoding OT1) on input line 2068.
LaTeX Encoding Info:    Redeclaring text command \IJ (encoding OT1) on input line 2070.
LaTeX Encoding Info:    Redeclaring text command \ij (encoding T1) on input line 2072.
LaTeX Encoding Info:    Redeclaring text command \IJ (encoding T1) on input line 2073.
LaTeX Encoding Info:    Ignoring declaration for text command \ij (encoding ?) on input line 2074.
LaTeX Encoding Info:    Ignoring declaration for text command \IJ (encoding ?) on input line 2076.
LaTeX Encoding Info:    Ignoring declaration for text command \SS (encoding ?) on input line 2101.
\U@D=\dimen190
\l@unhyphenated=\language4
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/babel/xebabel.def)
\bbl@readstream=\read2
\bbl@dirlevel=\count326
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/babel/locale/pt/babel-brazilian.tex)
Package babel Info: Importing font and identification data for brazilian
(babel)             from babel-pt-BR.ini. Reported on input line 4320.
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/babel-portuges/brazilian.ldf
Language: portuges 2021/07/09 v1.2t Portuguese support from the babel system
Package babel Info: Hyphen rules for 'brazilian' set to \l@portuguese
(babel)             (\language3). Reported on input line 111.
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/float/float.sty
Package: float 2001/11/08 v1.3d Float enhancements (AL)
\c@float@type=\count327
\float@exts=\toks26
\float@box=\box64
\@float@everytoks=\toks27
\@floatcapt=\box65
)
\@float@every@quadro=\toks28
\c@quadro=\count328
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/caption/caption.sty
Package: caption 2023/08/05 v3.6o Customizing captions (AR)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/caption/caption3.sty
Package: caption3 2023/07/31 v2.4d caption3 kernel (AR)
\caption@tempdima=\dimen191
\captionmargin=\dimen192
\caption@leftmargin=\dimen193
\caption@rightmargin=\dimen194
\caption@width=\dimen195
\caption@indent=\dimen196
\caption@parindent=\dimen197
\caption@hangindent=\dimen198
Package caption Info: Standard document class detected.
)
\c@caption@flags=\count329
\c@continuedfloat=\count330
Package caption Info: float package is loaded.
Package caption Info: longtable package is loaded.
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/caption/ltcaption.sty
Package: ltcaption 2021/01/08 v1.4c longtable captions (AR)
))
\@float@every@codelisting=\toks29
\c@codelisting=\count331
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/caption/subcaption.sty
Package: subcaption 2023/07/28 v1.6b Sub-captions (AR)
Package caption Info: New subtype `subfigure' on input line 238.
\c@subfigure=\count332
Package caption Info: New subtype `subtable' on input line 238.
\c@subtable=\count333
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/colortbl/colortbl.sty
Package: colortbl 2024/10/29 v1.0k Color table columns (DPC)
\everycr=\toks30
\minrowclearance=\skip63
\rownum=\count334
)

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.8053698929585497.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.8053698929585497.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-Bold scale = 0.7895218640013231.


Package fontspec Info: 
(fontspec)             OpenSans-Bold scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-Italic scale = 0.8053698929585497.


Package fontspec Info: 
(fontspec)             OpenSans-Italic scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-BoldItalic scale = 0.7895218640013231.


Package fontspec Info: 
(fontspec)             OpenSans-BoldItalic scale = 1.


Package fontspec Info: 
(fontspec)             Font family 'OpenSans(0)' created for font 'OpenSans'
(fontspec)             with options
(fontspec)             [Scale=MatchLowercase,Ligatures=TeX,Scale=1,Path=P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/,Extension=.ttf,Ligatures=TeX,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Regular.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Bold.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'italic' (m/it) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Italic.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'bold italic' (b/it) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-BoldItalic.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"

LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 12.0pt on input line 184.

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.9999976239411689.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.9999976239411689.


Package fontspec Info: 
(fontspec)             OpenSans-Bold scale = 0.9803197201109681.


Package fontspec Info: 
(fontspec)             OpenSans-Italic scale = 0.9999976239411689.


Package fontspec Info: 
(fontspec)             OpenSans-BoldItalic scale = 0.9803197201109681.


Package fontspec Info: 
(fontspec)             Font family 'OpenSans(1)' created for font 'OpenSans'
(fontspec)             with options
(fontspec)             [Scale=MatchLowercase,Path=P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/,Extension=.ttf,Ligatures=TeX,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <->s*[0.9999976239411689]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Regular.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[0.9803197201109681]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Bold.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'italic' (m/it) with NFSS spec.:
(fontspec)             <->s*[0.9999976239411689]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Italic.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'bold italic' (b/it) with NFSS spec.:
(fontspec)             <->s*[0.9803197201109681]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-BoldItalic.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"

LaTeX Font Info:    Overwriting math alphabet `\mathrm' in version `normal'
(Font)                  OT1/lmr/m/n --> TU/OpenSans(1)/m/n on input line 184.
LaTeX Font Info:    Overwriting math alphabet `\mathit' in version `normal'
(Font)                  OT1/lmr/m/it --> TU/OpenSans(1)/m/it on input line 184.
LaTeX Font Info:    Overwriting math alphabet `\mathbf' in version `normal'
(Font)                  OT1/lmr/bx/n --> TU/OpenSans(1)/b/n on input line 184.

Package fontspec Info: 
(fontspec)             OpenSans-SemiBold scale = 0.9909560753935085.


Package fontspec Info: 
(fontspec)             OpenSans-SemiBold scale = 0.9909560753935085.


Package fontspec Info: 
(fontspec)             OpenSans-Bold scale = 0.9803197201109681.


Package fontspec Info: 
(fontspec)             Font family 'OpenSans-SemiBold(0)' created for font
(fontspec)             'OpenSans-SemiBold' with options
(fontspec)             [Scale=MatchLowercase,Path=P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/,Extension=.ttf,Ligatures=TeX,BoldFont=OpenSans-Bold].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <->s*[0.9909560753935085]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-SemiBold.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[0.9803197201109681]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Bold.ttf]/OT:script=latn;language=dflt;mapping=tex-text;"

\financefundo=\count335
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tcolorbox/tcolorbox.sty
Package: tcolorbox 2025/11/28 version 6.9.0 text color boxes
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/frontendlayer/tikz.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/basiclayer/pgf.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/utilities/pgfrcs.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgfutil-common.tex
\pgfutil@everybye=\toks31
\pgfutil@tempdima=\dimen199
\pgfutil@tempdimb=\dimen256
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgfutil-latex.def
\pgfutil@abb=\box66
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgfrcs.code.tex (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/pgf.revision.tex)
Package: pgfrcs 2025-08-29 v3.1.11a (3.1.11a)
))
Package: pgf 2025-08-29 v3.1.11a (3.1.11a)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/basiclayer/pgfcore.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/systemlayer/pgfsys.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgfsys.code.tex
Package: pgfsys 2025-08-29 v3.1.11a (3.1.11a)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgfkeys.code.tex
\pgfkeys@pathtoks=\toks32
\pgfkeys@temptoks=\toks33
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgfkeyslibraryfiltered.code.tex
\pgfkeys@tmptoks=\toks34
))
\pgf@x=\dimen257
\pgf@y=\dimen258
\pgf@xa=\dimen259
\pgf@ya=\dimen260
\pgf@xb=\dimen261
\pgf@yb=\dimen262
\pgf@xc=\dimen263
\pgf@yc=\dimen264
\pgf@xd=\dimen265
\pgf@yd=\dimen266
\w@pgf@writea=\write3
\r@pgf@reada=\read3
\c@pgf@counta=\count336
\c@pgf@countb=\count337
\c@pgf@countc=\count338
\c@pgf@countd=\count339
\t@pgf@toka=\toks35
\t@pgf@tokb=\toks36
\t@pgf@tokc=\toks37
\pgf@sys@id@count=\count340
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgf.cfg
File: pgf.cfg 2025-08-29 v3.1.11a (3.1.11a)
)
Driver file for pgf: pgfsys-xetex.def
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgfsys-xetex.def
File: pgfsys-xetex.def 2025-08-29 v3.1.11a (3.1.11a)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgfsys-dvipdfmx.def
File: pgfsys-dvipdfmx.def 2025-08-29 v3.1.11a (3.1.11a)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgfsys-common-pdf.def
File: pgfsys-common-pdf.def 2025-08-29 v3.1.11a (3.1.11a)
)
\pgfsys@objnum=\count341
))) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgfsyssoftpath.code.tex
File: pgfsyssoftpath.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgfsyssoftpath@smallbuffer@items=\count342
\pgfsyssoftpath@bigbuffer@items=\count343
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/systemlayer/pgfsysprotocol.code.tex
File: pgfsysprotocol.code.tex 2025-08-29 v3.1.11a (3.1.11a)
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcore.code.tex
Package: pgfcore 2025-08-29 v3.1.11a (3.1.11a)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmath.code.tex (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathutil.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathparser.code.tex
\pgfmath@dimen=\dimen267
\pgfmath@count=\count344
\pgfmath@box=\box67
\pgfmath@toks=\toks38
\pgfmath@stack@operand=\toks39
\pgfmath@stack@operation=\toks40
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.basic.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.trigonometric.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.random.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.comparison.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.base.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.round.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.misc.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfunctions.integerarithmetics.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathcalc.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmathfloat.code.tex
\c@pgfmathroundto@lastzeros=\count345
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfint.code.tex) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorepoints.code.tex
File: pgfcorepoints.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgf@picminx=\dimen268
\pgf@picmaxx=\dimen269
\pgf@picminy=\dimen270
\pgf@picmaxy=\dimen271
\pgf@pathminx=\dimen272
\pgf@pathmaxx=\dimen273
\pgf@pathminy=\dimen274
\pgf@pathmaxy=\dimen275
\pgf@xx=\dimen276
\pgf@xy=\dimen277
\pgf@yx=\dimen278
\pgf@yy=\dimen279
\pgf@zx=\dimen280
\pgf@zy=\dimen281
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorepathconstruct.code.tex
File: pgfcorepathconstruct.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgf@path@lastx=\dimen282
\pgf@path@lasty=\dimen283
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorepathusage.code.tex
File: pgfcorepathusage.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgf@shorten@end@additional=\dimen284
\pgf@shorten@start@additional=\dimen285
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorescopes.code.tex
File: pgfcorescopes.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgfpic=\box68
\pgf@hbox=\box69
\pgf@layerbox@main=\box70
\pgf@picture@serial@count=\count346
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoregraphicstate.code.tex
File: pgfcoregraphicstate.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgflinewidth=\dimen286
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoretransformations.code.tex
File: pgfcoretransformations.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgf@pt@x=\dimen287
\pgf@pt@y=\dimen288
\pgf@pt@temp=\dimen289
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorequick.code.tex
File: pgfcorequick.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoreobjects.code.tex
File: pgfcoreobjects.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorepathprocessing.code.tex
File: pgfcorepathprocessing.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorearrows.code.tex
File: pgfcorearrows.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgfarrowsep=\dimen290
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoreshade.code.tex
File: pgfcoreshade.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgf@max=\dimen291
\pgf@sys@shading@range@num=\count347
\pgf@shadingcount=\count348
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoreimage.code.tex
File: pgfcoreimage.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoreexternal.code.tex
File: pgfcoreexternal.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgfexternal@startupbox=\box71
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorelayers.code.tex
File: pgfcorelayers.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcoretransparency.code.tex
File: pgfcoretransparency.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorepatterns.code.tex
File: pgfcorepatterns.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/basiclayer/pgfcorerdf.code.tex
File: pgfcorerdf.code.tex 2025-08-29 v3.1.11a (3.1.11a)
))) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/modules/pgfmoduleshapes.code.tex
File: pgfmoduleshapes.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgfnodeparttextbox=\box72
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/modules/pgfmoduleplot.code.tex
File: pgfmoduleplot.code.tex 2025-08-29 v3.1.11a (3.1.11a)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/compatibility/pgfcomp-version-0-65.sty
Package: pgfcomp-version-0-65 2025-08-29 v3.1.11a (3.1.11a)
\pgf@nodesepstart=\dimen292
\pgf@nodesepend=\dimen293
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/compatibility/pgfcomp-version-1-18.sty
Package: pgfcomp-version-1-18 2025-08-29 v3.1.11a (3.1.11a)
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/utilities/pgffor.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/utilities/pgfkeys.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgfkeys.code.tex)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pgf/math/pgfmath.sty (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/math/pgfmath.code.tex)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/utilities/pgffor.code.tex
Package: pgffor 2025-08-29 v3.1.11a (3.1.11a)
\pgffor@iter=\dimen294
\pgffor@skip=\dimen295
\pgffor@stack=\toks41
\pgffor@toks=\toks42
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/frontendlayer/tikz/tikz.code.tex
Package: tikz 2025-08-29 v3.1.11a (3.1.11a)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/libraries/pgflibraryplothandlers.code.tex
File: pgflibraryplothandlers.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgf@plot@mark@count=\count349
\pgfplotmarksize=\dimen296
)
\tikz@lastx=\dimen297
\tikz@lasty=\dimen298
\tikz@lastxsaved=\dimen299
\tikz@lastysaved=\dimen300
\tikz@lastmovetox=\dimen301
\tikz@lastmovetoy=\dimen302
\tikzleveldistance=\dimen303
\tikzsiblingdistance=\dimen304
\tikz@figbox=\box73
\tikz@figbox@bg=\box74
\tikz@tempbox=\box75
\tikz@tempbox@bg=\box76
\tikztreelevel=\count350
\tikznumberofchildren=\count351
\tikznumberofcurrentchild=\count352
\tikz@fig@count=\count353
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/modules/pgfmodulematrix.code.tex
File: pgfmodulematrix.code.tex 2025-08-29 v3.1.11a (3.1.11a)
\pgfmatrixcurrentrow=\count354
\pgfmatrixcurrentcolumn=\count355
\pgf@matrix@numberofcolumns=\count356
)
\tikz@expandcount=\count357
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pgf/frontendlayer/tikz/libraries/tikzlibrarytopaths.code.tex
File: tikzlibrarytopaths.code.tex 2025-08-29 v3.1.11a (3.1.11a)
))) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tools/verbatim.sty
Package: verbatim 2024-01-22 v1.5x LaTeX2e package for verbatim enhancements
\every@verbatim=\toks43
\verbatim@line=\toks44
\verbatim@in@stream=\read4
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/environ/environ.sty
Package: environ 2014/05/04 v0.3 A new way to define environments
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/trimspaces/trimspaces.sty
Package: trimspaces 2009/09/17 v1.1 Trim spaces around a token list
))
\tcb@titlebox=\box77
\tcb@upperbox=\box78
\tcb@lowerbox=\box79
\tcb@phantombox=\box80
\c@tcbbreakpart=\count358
\c@tcblayer=\count359
\c@tcolorbox@number=\count360
\l__tcobox_tmpa_box=\box81
\l__tcobox_tmpa_dim=\dimen305
\tcb@temp=\box82
\tcb@temp=\box83
\tcb@temp=\box84
\tcb@temp=\box85
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tcolorbox/tcbskins.code.tex
Library (tcolorbox): 'tcbskins.code.tex' version '6.9.0'
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tikzfill/tikzfill.image.sty
Package: tikzfill.image 2023/08/08 v1.0.1 Image filling library for TikZ
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tikzfill/tikzfill-common.sty
Package: tikzfill-common 2023/08/08 v1.0.1 Auxiliary code for tikzfill
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tikzfill/tikzlibraryfill.image.code.tex
File: tikzlibraryfill.image.code.tex 2023/08/08 v1.0.1 Image filling library
\l__tikzfill_img_box=\box86
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tcolorbox/tcbskinsjigsaw.code.tex
Library (tcolorbox): 'tcbskinsjigsaw.code.tex' version '6.9.0'
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/tcolorbox/tcbbreakable.code.tex
Library (tcolorbox): 'tcbbreakable.code.tex' version '6.9.0'
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/pdfcol/pdfcol.sty
Package: pdfcol 2022-09-21 v1.7 Handle new color stacks for pdfTeX (HO)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/ltxcmds/ltxcmds.sty
Package: ltxcmds 2023-12-04 v1.26 LaTeX kernel commands for general use (HO)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/infwarerr/infwarerr.sty
Package: infwarerr 2019/12/03 v1.5 Providing info/warning/error messages (HO)
)
Package pdfcol Info: Interface disabled because of missing PDF mode of pdfTeX.
)
Package pdfcol Info: pdfTeX's color stacks are not available.
\tcb@testbox=\box87
\tcb@totalupperbox=\box88
\tcb@totallowerbox=\box89
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/bookmark/bookmark.sty
Package: bookmark 2023-12-10 v1.31 PDF bookmarks (HO)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/hyperref/hyperref.sty
Package: hyperref 2025-07-12 v7.01o Hypertext links for LaTeX
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/kvsetkeys/kvsetkeys.sty
Package: kvsetkeys 2022-10-05 v1.19 Key value parser (HO)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/kvdefinekeys/kvdefinekeys.sty
Package: kvdefinekeys 2019-12-19 v1.6 Define keys (HO)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pdfescape/pdfescape.sty
Package: pdfescape 2019/12/09 v1.15 Implements pdfTeX's escape features (HO)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/pdftexcmds/pdftexcmds.sty
Package: pdftexcmds 2020-06-27 v0.33 Utility functions of pdfTeX for LuaTeX (HO)
Package pdftexcmds Info: \pdf@primitive is available.
Package pdftexcmds Info: \pdf@ifprimitive is available.
Package pdftexcmds Info: \pdfdraftmode not found.
)) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/hycolor/hycolor.sty
Package: hycolor 2020-01-27 v1.10 Color options for hyperref/bookmark (HO)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/hyperref/nameref.sty
Package: nameref 2025-06-21 v2.57 Cross-referencing by name of section
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/refcount/refcount.sty
Package: refcount 2019/12/15 v3.6 Data extraction from label references (HO)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/gettitlestring/gettitlestring.sty
Package: gettitlestring 2019/12/15 v1.6 Cleanup title references (HO)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/kvoptions/kvoptions.sty
Package: kvoptions 2022-06-15 v3.15 Key value format for package options (HO)
))
\c@section@level=\count361
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/stringenc/stringenc.sty
Package: stringenc 2019/11/29 v1.12 Convert strings between diff. encodings (HO)
)
\@linkdim=\dimen306
\Hy@linkcounter=\count362
\Hy@pagecounter=\count363
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/hyperref/pd1enc.def
File: pd1enc.def 2025-07-12 v7.01o Hyperref: PDFDocEncoding definition (HO)
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/intcalc/intcalc.sty
Package: intcalc 2019/12/15 v1.3 Expandable calculations with integers (HO)
)
\Hy@SavedSpaceFactor=\count364
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/hyperref/puenc.def
File: puenc.def 2025-07-12 v7.01o Hyperref: PDF Unicode definition (HO)
)
Package hyperref Info: Option `unicode' set `true' on input line 4066.
Package hyperref Info: Hyper figures OFF on input line 4195.
Package hyperref Info: Link nesting OFF on input line 4200.
Package hyperref Info: Hyper index ON on input line 4203.
Package hyperref Info: Plain pages OFF on input line 4210.
Package hyperref Info: Backreferencing OFF on input line 4215.
Package hyperref Info: Implicit mode ON; LaTeX internals redefined.
Package hyperref Info: Bookmarks ON on input line 4462.
\c@Hy@tempcnt=\count365
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/url/url.sty
\Urlmuskip=\muskip19
Package: url 2013/09/16  ver 3.4  Verb mode for urls, etc.
)
LaTeX Info: Redefining \url on input line 4801.
\XeTeXLinkMargin=\dimen307
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/bitset/bitset.sty
Package: bitset 2019/12/09 v1.3 Handle bit-vector datatype (HO)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/bigintcalc/bigintcalc.sty
Package: bigintcalc 2019/12/15 v1.5 Expandable calculations on big integers (HO)
))
\Fld@menulength=\count366
\Field@Width=\dimen308
\Fld@charsize=\dimen309
Package hyperref Info: Hyper figures OFF on input line 6078.
Package hyperref Info: Link nesting OFF on input line 6083.
Package hyperref Info: Hyper index ON on input line 6086.
Package hyperref Info: backreferencing OFF on input line 6093.
Package hyperref Info: Link coloring OFF on input line 6098.
Package hyperref Info: Link coloring with OCG OFF on input line 6103.
Package hyperref Info: PDF/A mode OFF on input line 6108.
\Hy@abspage=\count367
\c@Item=\count368
\c@Hfootnote=\count369
)
Package hyperref Info: Driver (autodetected): hxetex.
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/hyperref/hxetex.def
File: hxetex.def 2025-07-12 v7.01o Hyperref driver for XeTeX
\pdfm@box=\box90
\c@Hy@AnnotLevel=\count370
\HyField@AnnotCount=\count371
\Fld@listcount=\count372
\c@bookmark@seq@number=\count373
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/rerunfilecheck/rerunfilecheck.sty
Package: rerunfilecheck 2025-06-21 v1.11 Rerun checks for auxiliary files (HO)
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/generic/uniquecounter/uniquecounter.sty
Package: uniquecounter 2019/12/15 v1.4 Provide unlimited unique counter (HO)
)
Package uniquecounter Info: New unique counter `rerunfilecheck' on input line 284.
)
\Hy@SectionHShift=\skip64
) (c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/bookmark/bkm-dvipdfm.def
File: bkm-dvipdfm.def 2023-12-10 v1.31 bookmark driver for dvipdfm (HO)
\BKM@id=\count374
))
Package hyperref Info: Option `colorlinks' set `true' on input line 306.
(./RELATORIO_JornadaPequenosNegocios_v3.aux
Package babel Info: 'brazilian' activates 'portuges' shorthands.
(babel)             Reported on input line 7.
)
\openout1 = `RELATORIO_JornadaPequenosNegocios_v3.aux'.

LaTeX Font Info:    Checking defaults for OML/cmm/m/it on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for OMS/cmsy/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for OT1/cmr/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for T1/cmr/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for TS1/cmr/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for TU/lmr/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for OMX/cmex/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for U/cmr/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for PD1/pdf/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
LaTeX Font Info:    Checking defaults for PU/pdf/m/n on input line 319.
LaTeX Font Info:    ... okay on input line 319.
*geometry* driver: auto-detecting
*geometry* detected driver: xetex
*geometry* verbose mode - [ preamble ] result:
* driver: xetex
* paper: a4paper
* layout: <same size as paper>
* layoutoffset:(h,v)=(0.0pt,0.0pt)
* modes: 
* h-part:(L,W,R)=(85.35826pt, 455.24411pt, 56.9055pt)
* v-part:(T,H,B)=(85.35826pt, 702.78308pt, 56.9055pt)
* \paperwidth=597.50787pt
* \paperheight=845.04684pt
* \textwidth=455.24411pt
* \textheight=702.78308pt
* \oddsidemargin=13.08827pt
* \evensidemargin=13.08827pt
* \topmargin=-11.91173pt
* \headheight=0.0pt
* \headsep=25.0pt
* \topskip=12.0pt
* \footskip=28.45274pt
* \marginparwidth=35.0pt
* \marginparsep=10.0pt
* \columnsep=10.0pt
* \skip\footins=10.8pt plus 4.0pt minus 2.0pt
* \hoffset=0.0pt
* \voffset=0.0pt
* \mag=1000
* \@twocolumnfalse
* \@twosidefalse
* \@mparswitchfalse
* \@reversemarginfalse
* (1in=72.27pt=25.4mm, 1cm=28.453pt)

LaTeX Font Info:    Overwriting math alphabet `\mathsf' in version `normal'
(Font)                  OT1/lmss/m/n --> TU/lmss/m/n on input line 319.
LaTeX Font Info:    Overwriting math alphabet `\mathsf' in version `bold'
(Font)                  OT1/lmss/bx/n --> TU/lmss/b/n on input line 319.
LaTeX Font Info:    Overwriting math alphabet `\mathtt' in version `normal'
(Font)                  OT1/lmtt/m/n --> TU/lmtt/m/n on input line 319.
LaTeX Font Info:    Overwriting math alphabet `\mathtt' in version `bold'
(Font)                  OT1/lmtt/m/n --> TU/lmtt/b/n on input line 319.

Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             Font family 'latinmodern-math.otf(0)' created for font
(fontspec)             'latinmodern-math.otf' with options
(fontspec)             [Scale=MatchLowercase,BoldItalicFont={},ItalicFont={},SmallCapsFont={},Script=Math,BoldFont={latinmodern-math.otf}].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <->s*[1.241658873059097]"[latinmodern-math.otf]/OT:script=math;language=dflt;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[1.241658873059097]"[latinmodern-math.otf]/OT:script=math;language=dflt;"

LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(0)/m/n' will be
(Font)              scaled to size 14.89984pt on input line 319.

Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             Font family 'latinmodern-math.otf(1)' created for font
(fontspec)             'latinmodern-math.otf' with options
(fontspec)             [Scale=MatchLowercase,BoldItalicFont={},ItalicFont={},SmallCapsFont={},Script=Math,SizeFeatures={{Size=10.2-},{Size=7.2-10.2,Font=latinmodern-math.otf,Style=MathScript},{Size=-7.2,Font=latinmodern-math.otf,Style=MathScriptScript}},BoldFont={latinmodern-math.otf}].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <10.2->s*[1.241658873059097]"[latinmodern-math.otf]/OT:script=math;language=dflt;"<7.2-10.2>s*[1.241658873059097]"[latinmodern-math.otf]/OT:script=math;language=dflt;+ssty=0;"<-7.2>s*[1.241658873059097]"[latinmodern-math.otf]/OT:script=math;language=dflt;+ssty=1;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[1.241658873059097]"[latinmodern-math.otf]/OT:script=math;language=dflt;"

LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 14.89984pt on input line 319.
LaTeX Font Info:    Encoding `OT1' has changed to `TU' for symbol font
(Font)              `operators' in the math version `normal' on input line 319.
LaTeX Font Info:    Overwriting symbol font `operators' in version `normal'
(Font)                  OT1/lmr/m/n --> TU/latinmodern-math.otf(1)/m/n on input line 319.
LaTeX Font Info:    Encoding `OT1' has changed to `TU' for symbol font
(Font)              `operators' in the math version `bold' on input line 319.
LaTeX Font Info:    Overwriting symbol font `operators' in version `bold'
(Font)                  OT1/lmr/bx/n --> TU/latinmodern-math.otf(1)/b/n on input line 319.

Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241783038946403.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241783038946403.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241783038946403.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241783038946403.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241783038946403.


Package fontspec Info: 
(fontspec)             Font family 'latinmodern-math.otf(2)' created for font
(fontspec)             'latinmodern-math.otf' with options
(fontspec)             [Scale=MatchLowercase,BoldItalicFont={},ItalicFont={},SmallCapsFont={},Script=Math,SizeFeatures={{Size=10.2-},{Size=7.2-10.2,Font=latinmodern-math.otf,Style=MathScript},{Size=-7.2,Font=latinmodern-math.otf,Style=MathScriptScript}},BoldFont={latinmodern-math.otf},ScaleAgain=1.0001,FontAdjustment={\fontdimen
(fontspec)             8\font =10.08719pt\relax \fontdimen 9\font
(fontspec)             =5.87054pt\relax \fontdimen 10\font =6.61552pt\relax
(fontspec)             \fontdimen 11\font =10.2213pt\relax \fontdimen 12\font
(fontspec)             =5.14044pt\relax \fontdimen 13\font =5.40865pt\relax
(fontspec)             \fontdimen 14\font =5.40865pt\relax \fontdimen 15\font
(fontspec)             =4.30606pt\relax \fontdimen 16\font =3.68027pt\relax
(fontspec)             \fontdimen 17\font =3.68027pt\relax \fontdimen 18\font
(fontspec)             =3.72496pt\relax \fontdimen 19\font =2.97997pt\relax
(fontspec)             \fontdimen 22\font =3.72496pt\relax \fontdimen 20\font
(fontspec)             =0pt\relax \fontdimen 21\font =0pt\relax }].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <10.2->s*[1.241783038946403]"[latinmodern-math.otf]/OT:script=math;language=dflt;"<7.2-10.2>s*[1.241783038946403]"[latinmodern-math.otf]/OT:script=math;language=dflt;+ssty=0;"<-7.2>s*[1.241783038946403]"[latinmodern-math.otf]/OT:script=math;language=dflt;+ssty=1;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[1.241783038946403]"[latinmodern-math.otf]/OT:script=math;language=dflt;"

LaTeX Font Info:    Encoding `OMS' has changed to `TU' for symbol font
(Font)              `symbols' in the math version `normal' on input line 319.
LaTeX Font Info:    Overwriting symbol font `symbols' in version `normal'
(Font)                  OMS/lmsy/m/n --> TU/latinmodern-math.otf(2)/m/n on input line 319.
LaTeX Font Info:    Encoding `OMS' has changed to `TU' for symbol font
(Font)              `symbols' in the math version `bold' on input line 319.
LaTeX Font Info:    Overwriting symbol font `symbols' in version `bold'
(Font)                  OMS/lmsy/b/n --> TU/latinmodern-math.otf(2)/b/n on input line 319.

Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241534707171791.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241534707171791.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241534707171791.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241534707171791.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241658873059097.


Package fontspec Info: 
(fontspec)             latinmodern-math scale = 1.241534707171791.


Package fontspec Info: 
(fontspec)             Font family 'latinmodern-math.otf(3)' created for font
(fontspec)             'latinmodern-math.otf' with options
(fontspec)             [Scale=MatchLowercase,BoldItalicFont={},ItalicFont={},SmallCapsFont={},Script=Math,SizeFeatures={{Size=10.2-},{Size=7.2-10.2,Font=latinmodern-math.otf,Style=MathScript},{Size=-7.2,Font=latinmodern-math.otf,Style=MathScriptScript}},BoldFont={latinmodern-math.otf},ScaleAgain=0.9999,FontAdjustment={\fontdimen
(fontspec)             8\font =0.596pt\relax \fontdimen 9\font
(fontspec)             =2.97997pt\relax \fontdimen 10\font =2.48827pt\relax
(fontspec)             \fontdimen 11\font =1.65388pt\relax \fontdimen 12\font
(fontspec)             =8.93991pt\relax \fontdimen 13\font =0pt\relax }].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <10.2->s*[1.241534707171791]"[latinmodern-math.otf]/OT:script=math;language=dflt;"<7.2-10.2>s*[1.241534707171791]"[latinmodern-math.otf]/OT:script=math;language=dflt;+ssty=0;"<-7.2>s*[1.241534707171791]"[latinmodern-math.otf]/OT:script=math;language=dflt;+ssty=1;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[1.241534707171791]"[latinmodern-math.otf]/OT:script=math;language=dflt;"

LaTeX Font Info:    Encoding `OMX' has changed to `TU' for symbol font
(Font)              `largesymbols' in the math version `normal' on input line 319.
LaTeX Font Info:    Overwriting symbol font `largesymbols' in version `normal'
(Font)                  OMX/lmex/m/n --> TU/latinmodern-math.otf(3)/m/n on input line 319.
LaTeX Font Info:    Encoding `OMX' has changed to `TU' for symbol font
(Font)              `largesymbols' in the math version `bold' on input line 319.
LaTeX Font Info:    Overwriting symbol font `largesymbols' in version `bold'
(Font)                  OMX/lmex/m/n --> TU/latinmodern-math.otf(3)/b/n on input line 319.
Package caption Info: Begin \AtBeginDocument code.
Package caption Info: hyperref package is loaded.
Package caption Info: End \AtBeginDocument code.
Package hyperref Info: Link coloring ON on input line 319.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/capa_fundo.png Graphic file (type bmp)
<P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/capa_fundo.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_branco.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_branco.pdf>
LaTeX Font Info:    Font shape `TU/OpenSans-SemiBold(0)/m/n' will be
(Font)              scaled to size 11.89142pt on input line 324.
LaTeX Font Info:    Font shape `TU/OpenSans-SemiBold(0)/b/n' will be
(Font)              scaled to size 11.7638pt on input line 324.
LaTeX Font Info:    Font shape `TU/OpenSans-SemiBold(0)/b/n' will be
(Font)              scaled to size 22.54727pt on input line 324.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/it' will be
(Font)              scaled to size 12.0pt on input line 324.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/it' will be
(Font)              scaled to size 11.0pt on input line 324.
[1

]
LaTeX Font Info:    Font shape `TU/OpenSans(0)/b/n' will be
(Font)              scaled to size 12.0pt on input line 336.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/canto_padrao.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/canto_padrao.pdf>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 7.5pt on input line 365.

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-Bold scale = 0.9803183500359645.


Package fontspec Info: 
(fontspec)             OpenSans-Bold scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-Italic scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Italic scale = 1.


Package fontspec Info: 
(fontspec)             OpenSans-BoldItalic scale = 0.9803183500359645.


Package fontspec Info: 
(fontspec)             OpenSans-BoldItalic scale = 1.


Package fontspec Info: 
(fontspec)             Font family 'OpenSans(2)' created for font 'OpenSans'
(fontspec)             with options
(fontspec)             [Scale=MatchLowercase,Ligatures=TeX,Scale=1,Path=P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/,Extension=.ttf,Ligatures=TeX,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic,LetterSpace=18].
(fontspec)              
(fontspec)              This font family consists of the following NFSS
(fontspec)             series/shapes:
(fontspec)              
(fontspec)             - 'normal' (m/n) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Regular.ttf]/OT:script=latn;language=dflt;letterspace=18;mapping=tex-text;"
(fontspec)             - 'bold' (b/n) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Bold.ttf]/OT:script=latn;language=dflt;letterspace=18;mapping=tex-text;"
(fontspec)             - 'italic' (m/it) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-Italic.ttf]/OT:script=latn;language=dflt;letterspace=18;mapping=tex-text;"
(fontspec)             - 'bold italic' (b/it) with NFSS spec.:
(fontspec)             <->s*[1]"[P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fontes/OpenSans-BoldItalic.ttf]/OT:script=latn;language=dflt;letterspace=18;mapping=tex-text;"

LaTeX Font Info:    Font shape `TU/OpenSans(2)/m/n' will be
(Font)              scaled to size 7.5pt on input line 365.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 10.0pt on input line 365.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/b/n' will be
(Font)              scaled to size 10.0pt on input line 365.
[2

]
LaTeX Font Info:    Font shape `TU/OpenSans-SemiBold(0)/b/n' will be
(Font)              scaled to size 27.44885pt on input line 367.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 10.42987pt on input line 369.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 7.44992pt on input line 369.
LaTeX Font Info:    Trying to load font information for OML+lmm on input line 369.
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/lm/omllmm.fd
File: omllmm.fd 2015/05/01 v1.6.1 Font defs for Latin Modern
)
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 14.9013pt on input line 369.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 10.4309pt on input line 369.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 7.45065pt on input line 369.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 14.89838pt on input line 369.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 10.42885pt on input line 369.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 7.44919pt on input line 369.
LaTeX Font Info:    Trying to load font information for U+msa on input line 369.
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/amsfonts/umsa.fd
File: umsa.fd 2013/01/14 v3.01 AMS symbols A
)
LaTeX Font Info:    Trying to load font information for U+msb on input line 369.
(c:/Users/arthur/AppData/Roaming/TinyTeX/texmf-dist/tex/latex/amsfonts/umsb.fd
File: umsb.fd 2013/01/14 v3.01 AMS symbols B
)
Overfull \hbox (0.6186pt too wide) in paragraph at lines 369--382
[][] 
 []

File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png Graphic file (type bmp)
<P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[3

]
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 10.95pt on input line 387.
(./RELATORIO_JornadaPequenosNegocios_v3.toc
LaTeX Font Info:    Font shape `TU/OpenSans(0)/b/n' will be
(Font)              scaled to size 10.95pt on input line 2.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 13.5961pt on input line 2.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 9.93323pt on input line 2.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 13.59743pt on input line 2.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 9.9342pt on input line 2.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 13.59476pt on input line 2.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 9.93225pt on input line 2.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png Graphic file (type bmp)
<P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[4

])
\tf@toc=\write4
\openout4 = `RELATORIO_JornadaPequenosNegocios_v3.toc'.

File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png Graphic file (type bmp)
<P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[5] (./RELATORIO_JornadaPequenosNegocios_v3.lof)
\tf@lof=\write5
\openout5 = `RELATORIO_JornadaPequenosNegocios_v3.lof'.

(./RELATORIO_JornadaPequenosNegocios_v3.loq)
\tf@loq=\write6
\openout6 = `RELATORIO_JornadaPequenosNegocios_v3.loq'.

(./RELATORIO_JornadaPequenosNegocios_v3.lot
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png Graphic file (type bmp)
<P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[6

])
\tf@lot=\write7
\openout7 = `RELATORIO_JornadaPequenosNegocios_v3.lot'.

File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png Graphic file (type bmp)
<P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_sumario.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[7]
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 16.0pt on input line 402.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/b/n' will be
(Font)              scaled to size 16.0pt on input line 402.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[8


]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[9

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[10]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[11

]
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 9.0pt on input line 591.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[12]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[13

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[14]
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 13.0pt on input line 760.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/b/n' will be
(Font)              scaled to size 13.0pt on input line 760.
Package hyperref Info: bookmark level for unknown quadro defaults to 0 on input line 771.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[15

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[16]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[17]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[18]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[19]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[20]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[21]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[22]
Overfull \hbox (18.16144pt too wide) in paragraph at lines 1417--1418
 []\TU/OpenSans(0)/b/n/10 Fundamento 
 []


Overfull \hbox (3.32632pt too wide) in paragraph at lines 1419--1420
 []\TU/OpenSans(0)/b/n/10 Instrumento 
 []

ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[23]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[24]
LaTeX Font Info:    Font shape `TU/OpenSans(1)/m/n' will be
(Font)              scaled to size 12.0pt on input line 1543.
LaTeX Font Info:    Font shape `TU/OpenSans(1)/m/n' will be
(Font)              scaled to size 8.4pt on input line 1543.
LaTeX Font Info:    Font shape `TU/OpenSans(1)/m/n' will be
(Font)              scaled to size 6.0pt on input line 1543.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 12.41653pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 8.69157pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(1)/m/n' will be
(Font)              scaled to size 6.20827pt on input line 1570.
LaTeX Font Info:    Font shape `TU/OpenSans(1)/m/n' will be
(Font)              scaled to size 10.0pt on input line 1570.
LaTeX Font Info:    Font shape `TU/OpenSans(1)/m/n' will be
(Font)              scaled to size 7.0pt on input line 1570.
LaTeX Font Info:    Font shape `TU/OpenSans(1)/m/n' will be
(Font)              scaled to size 5.0pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 12.41776pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 8.69243pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(2)/m/n' will be
(Font)              scaled to size 6.20888pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 12.41531pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 8.69072pt on input line 1570.
LaTeX Font Info:    Font shape `TU/latinmodern-math.otf(3)/m/n' will be
(Font)              scaled to size 6.20766pt on input line 1570.
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[25

]
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 8.4pt on input line 1608.
LaTeX Font Info:    Font shape `TU/OpenSans(0)/m/n' will be
(Font)              scaled to size 6.0pt on input line 1608.

Overfull \hbox (6.25406pt too wide) in paragraph at lines 1607--1613
[]\TU/OpenSans(1)/m/n/12 Na primeira hipótese, $[][]$ é a mediana de $[][][][] []$
 []

File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[26]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[27]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[28]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[29]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[30]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[31]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[32]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[33]
File: ./IMG/EMP_hist_geral.png Graphic file (type bmp)
<./IMG/EMP_hist_geral.png>
File: ./IMG/EMP_hist_setor_simples.png Graphic file (type bmp)
<./IMG/EMP_hist_setor_simples.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[34

]
File: ./IMG/EMP_hist_porte.png Graphic file (type bmp)
<./IMG/EMP_hist_porte.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[35]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[36]
File: ./IMG/EMP_fig_total.png Graphic file (type bmp)
<./IMG/EMP_fig_total.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[37

]
File: ./IMG/EMP_fig_porte.png Graphic file (type bmp)
<./IMG/EMP_fig_porte.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[38]
Overfull \hbox (0.10852pt too wide) in alignment at lines 2594--2614
 [] [] [] [] [] [] [] 
 []


Overfull \hbox (0.10852pt too wide) in alignment at lines 2614--2632
 [] [] [] [] [] [] [] 
 []


Overfull \hbox (0.10852pt too wide) in alignment at lines 2632--2634
 [] [] [] [] [] [] [] 
 []


Overfull \hbox (0.10852pt too wide) in alignment at lines 2634--2653
 [] [] [] [] [] [] [] 
 []

File: ./IMG/EMP_fig_faixa_impacto.png Graphic file (type bmp)
<./IMG/EMP_fig_faixa_impacto.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[39]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[40]
File: ./IMG/EMP_fig_simples.png Graphic file (type bmp)
<./IMG/EMP_fig_simples.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[41]
File: ./IMG/EMP_fig_porte_simples.png Graphic file (type bmp)
<./IMG/EMP_fig_porte_simples.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[42]
File: ./IMG/EMP_fig_secao.png Graphic file (type bmp)
<./IMG/EMP_fig_secao.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[43]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[44]
File: ./IMG/EMP_fig_heat_secao_porte.png Graphic file (type bmp)
<./IMG/EMP_fig_heat_secao_porte.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[45]
File: ./IMG/EMP_bolhas_renda_impacto.png Graphic file (type bmp)
<./IMG/EMP_bolhas_renda_impacto.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[46]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[47]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[48]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[49]
File: ./IMG/EMP_fig_encargos_porte.png Graphic file (type bmp)
<./IMG/EMP_fig_encargos_porte.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[50]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[51]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[52]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[53

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[54]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[55]
File: ./IMG/EMP_fig_cenarios.png Graphic file (type bmp)
<./IMG/EMP_fig_cenarios.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[56]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[57]
File: ./IMG/EMP_fig_cenarios_composicao.png Graphic file (type bmp)
<./IMG/EMP_fig_cenarios_composicao.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[58]
File: ./IMG/EMP_fig_cenarios_horas.png Graphic file (type bmp)
<./IMG/EMP_fig_cenarios_horas.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[59]
File: ./IMG/EMP_fig_cenarios_sensibilidade.png Graphic file (type bmp)
<./IMG/EMP_fig_cenarios_sensibilidade.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[60]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[61]
File: ./IMG/EMP_fig_cobertura.png Graphic file (type bmp)
<./IMG/EMP_fig_cobertura.png>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[62]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[63]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[64]
Overfull \hbox (28.03568pt too wide) in paragraph at lines 5280--5281
[][][][][][][][] [][][][][][][][] [][][][][][][][] [][][][][][][][] [][][][][][][][] [][][][][][][][] [][][][][][][][] [][][][][][][][] [][][][][][][][]
 []

File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[65]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[66]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[67

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[68]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_referencias.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_referencias.pdf>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[69

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_referencias.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_referencias.pdf>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[70]
Overfull \hbox (221.25113pt too wide) in paragraph at lines 5539--5541
[][][][][][][][] [][][][][][][][] [][][][][][][][][][][][][][][] 
 []

File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_referencias.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/fundo_referencias.pdf>
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[71]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[72

]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[73]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[74]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[75]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[76]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[77]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[78]
ignored error: Infinite glue shrinkage found in box being split
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[79

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[80]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/logos_cinza.pdf>

Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 0.99999619831129.


Package fontspec Info: 
(fontspec)             OpenSans-Regular scale = 1.

[81

]
File: P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/contracapa.pdf Graphic file (type pdf)
<use P:/Desktop/MercadoTrabalho/6X1/RelatorioEmpresas/_extensions/finance/assets/contracapa.pdf>
[82

] (./RELATORIO_JornadaPequenosNegocios_v3.aux)
 ***********
LaTeX2e <2025-11-01>
L3 programming layer <2025-11-14>
 ***********

LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.

 ) 
Here is how much of TeX's memory you used:
 34397 strings out of 470179
 720211 string characters out of 5476423
 1500500 words of memory out of 5000000
 62425 multiletter control sequences out of 15000+600000
 636310 words of font info for 132 fonts, out of 8000000 for 9000
 16 hyphenation exceptions out of 8191
 98i,10n,128p,3594b,710s stack positions out of 10000i,1000n,20000p,200000b,200000s

Output written on RELATORIO_JornadaPequenosNegocios_v3.pdf (82 pages).

### Dois modelos de pôster

Na barra do `poster.html`, um seletor troca o modelo (fica no endereço como `modelo=topo`). Nos dois, o título, a legenda, o mapa comum, as regras e os créditos são caixas nos cantos do espaço acima da metodologia, e um script (`arruma`) procura o maior mapa em que nenhuma caixa encosta no desenho: no círculo as caixas entram nos cantos vazios do quadrado em volta dele. Testa todas as maneiras de dividir as caixas entre os cantos (o título sempre em cima) e vários lugares para o mapa, e fica com a que deixa o mapa maior. O desenho conta pelo contorno, linha a linha (os caminhos grandes, como o anel do Pacífico, são amostrados ao longo do traço), não por um círculo ou um retângulo em volta. Modelo "lado a lado": mapa encostado num lado, caixas no outro (espelhado em árabe). Modelo "título no topo": mapa no centro, título no canto de cima.
