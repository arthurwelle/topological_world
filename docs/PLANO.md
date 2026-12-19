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

1. `mares.py`: quais áreas da Natural Earth formam cada mar, tamanho de cada peça e nomes em 7 idiomas.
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

Ajustes seguintes nas duas versões com mares: canais em linha reta de um mar ao outro, com o nome do país inteiro por cima (sem partir); Gibraltar pequeno também no quadrado (função `gibraltar` do script 19); Ilha Hans recortada para o lado canadense ficar voltado às Américas e o dinamarquês à Europa (função `hans`; como o Atlântico fica do lado das Américas, uma faixa fina junto a ele continua dinamarquesa, para o Canadá tocar só o Ártico). No quadrado, Irlanda e Cabo Verde trocam de lugar (as Bahamas ficam onde estavam).

## 4f3. Ilhas divididas entre dois países
Na Ilha Hans (Canadá e Dinamarca) e em São Martinho (França e Países Baixos), o nome da ilha é escrito atravessando a fronteira, perpendicular a ela, em itálico, até 90% do tamanho do menor nome de país vizinho. Os nomes dos países são encaixados no que sobra de cada peça. Nomes em `ILHAS_NOMES` (`scripts/idiomas.py`).

Paleta Modernista: as Américas passaram de cinza (#ccc9c6, quase a cor do mar) para violeta (#8e6cc9), conferido para daltonismo contra as outras quatro cores.

## 4f4. Fronteiras disputadas (tracejadas)
Fonte: tabela "Esri Vector Basemaps Disputed Boundaries with IDs" (documento de referência v2, janeiro de 2024, pág. 26 em diante; PDF em `docs/`, fora do repositório). `scripts/20_disputas.py` lê as 98 linhas e liga cada uma ao par de países cuja fronteira ela disputa, ou registra por que fica de fora: linhas internas (Caxemira, Abecásia, Ossétia do Sul, Chipre do Norte, Nagorno-Karabakh, zona neutra de Chipre, Hong Kong e Macau) e Guantánamo, que não cria fronteira. Resultado em `dados/processados/disputas_esri.csv`: 28 pares, todos vizinhos no mapa.

`11_pagina_unica.py` (função `disputed`, chamada em `read`, então vale para a página e para o pôster) deixa tracejada a fronteira inteira de cada par, em todas as formas. Como cada país é um polígono com contorno, cada lado cobre seu traço sólido com uma faixa da própria cor (`.faixa`, que herda cor, destaque e transparência do país) e recebe um recorte que impede o contorno de invadir o lado vizinho; por cima passa a linha `.disputa`. Legenda de traços embaixo do mapa: tracejado para fronteira disputada e, só no círculo com mares, pontilhado cinza (ponte ou túnel) e azul (canal). A metodologia ganhou a seção "Fronteiras tracejadas" com os 28 pares e a referência à Esri. Cada par da lista é um link para um artigo da Wikipédia sobre a disputa, na língua da página quando existe, senão em inglês (`python scripts/20_disputas.py wiki` grava `dados/processados/disputas_wiki.json`; precisa de internet).

A saída da Bolívia para o mar não está na tabela da Esri (é reivindicação de território, não de traçado). Entrou na tabela "E se a escolha fosse outra?": com um corredor até o Pacífico, a Bolívia ganharia costa no Pacífico nas versões com mares.

## 4f5. Alguns dados (mapa coroplético)
Na barra lateral, antes de Metodologia, o seletor "Alguns dados" pinta os países por um dado, nos dois mapas, com legenda e fonte. `scripts/21_dados_tema.py` grava `dados/processados/dados_tema.json` (classes, cores e textos nas 7 línguas). Temas: IDH (PNUD via Our World in Data, faixas do PNUD), casamento entre pessoas do mesmo sexo (OWID), mão de direção (lista da Wikipédia "Left- and right-hand traffic") e língua oficial (mledoze; com mais de uma, vale a primeira de inglês, espanhol, árabe, francês, português, russo). CSVs do OWID em `dados/brutos/dados_tema/`. O tema vai no endereço (`dado=idh`). Guardados em `legacy/dados_tema/temas_guardados.py`: direitos LGBT+ (índice de Velasco; saiu por ficar parecido demais com o de casamento) e a ideia do século da independência (classes demais para a paleta). O pôster ainda usa as cores dos continentes.

## 4g. Pôsteres
Quatro pôsteres A0 em retrato (84,1 x 118,9 cm), em `poster/`: quadrado com diagonais (Modernista), círculo (Papel), com mares (Modernista) e círculo com mares (Modernista). O mapa topológico ocupa a maior parte, com todos os nomes por extenso: os pedaços separados só viram código abaixo de 3 unidades, não de 9. Ao lado, título, mapa comum (Goode), legenda, regras e créditos. Embaixo, a metodologia inteira com seus esquemas, em colunas e letra pequena (cerca de 6 pt), para ler de perto; a escala é a maior que faz caber.

```
python scripts/16_poster.py en
node scripts/16_poster.mjs poster/poster_diagonais_en.html poster/poster_circulo_en.html poster/poster_mares_en.html
inkscape poster/poster_<forma>_en.pdf --export-type=svg --export-filename=poster/poster_<forma>_en.svg
```

No site, o botão "Baixar pôster (A0)" abre `poster.html` com a forma, a paleta e a língua do mapa; a página monta o pôster no navegador e o botão "Salvar PDF" abre a janela de impressão no tamanho A0 (`python scripts/16_poster.py site`).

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
metodologia.html    resultado: regras e casos, em 7 idiomas
referencias/        imagens, PDF do Reddit, SVG de teste (fica fora do GitHub)
dados/brutos/       bases originais, sem edição
dados/processados/  países, fronteiras e geometria gerada
scripts/            01 a 14, nomes e regras (paises.py, mares.py), modelos das páginas
```
