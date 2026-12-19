# Mapa topológico do mundo

Um mapa em que só importa quem faz fronteira com quem. Tamanho, forma e distância não significam nada.

*A map of the world where all that matters is who borders whom. The pages are available in Portuguese, English, Spanish, French, German, Chinese and Japanese: https://arthurwelle.github.io/topological_world/*

## Como ver

**No site: https://arthurwelle.github.io/topological_world/** ([metodologia](https://arthurwelle.github.io/topological_world/metodologia.html), [pôster A0](https://arthurwelle.github.io/topological_world/poster.html))

Ou baixe o repositório e abra no navegador:

- **`mapa_topologico.html`**: todas as versões numa página só, ligadas a um mapa comum. Tem busca, 6 formatos, 7 paletas e 7 idiomas. Funciona sem internet.
- **`metodologia.html`**: as regras e os casos difíceis, em diagramas: exclaves, enclaves, disputas e água.
- **`topo_mundo*.svg`**: cada versão como imagem vetorial.

| Versão | O que tem de diferente |
|---|---|
| Quadrado com diagonais | linhas retas e a 45 graus, países compactos |
| Com mares e oceanos | 24 mares e oceanos são peças com nome; o Pacífico cerca tudo |
| Quadrado, losango, retângulo | só linhas em duas direções |
| Círculo | disposição de Tom Comerford, redesenhada e corrigida |

As seis versões têm as mesmas 324 fronteiras terrestres, entre 198 países e territórios: 193 membros da ONU, Vaticano, Palestina, Kosovo, Taiwan e Saara Ocidental.

## Pastas

- `scripts/`: programas em Python, R e JavaScript, numerados na ordem de uso
- `dados/`: fontes originais e resultados intermediários
- `docs/PLANO.md`: decisões, regras e comandos para refazer cada versão

Para refazer só as páginas finais:

```
python scripts/15_exporta_geo.py
node scripts/15_projecoes.js <pasta node_modules com d3-geo, d3-geo-projection e d3-geo-polygon>
python scripts/19_curvas_mares.py curvas
python scripts/20_disputas.py
python scripts/21_dados_tema.py
python scripts/11_pagina_unica.py
python scripts/12_metodologia.py
python scripts/16_poster.py site
```

Requer Python 3.10 ou mais novo com numpy, scipy, shapely e Pillow, e a fonte Arial. O script 20 lê o [documento de referência da Esri](https://www.esri.com/content/dam/esri_content_doc/da/esrivectorbasemaps_referencedoc_v2_da2024.pdf), salvo em `docs/` (fora do repositório), e precisa de PyMuPDF; a lista limpa que ele gera já está em `dados/processados/disputas_esri.csv`. As projeções do mapa comum são calculadas uma vez com d3 no Node (`npm install d3-geo d3-geo-projection d3-geo-polygon` numa pasta à parte); a página pronta não usa d3 e funciona sem internet.

## Fontes e créditos

- Ideia original: *The Topologist's Map of the World*, de Tom Comerford, publicado no Reddit (r/MapPorn, usuário xilefakamot) em junho de 2020. Ele conta que se inspirou num mapa topológico dos Estados Unidos de Sian Zelbo (2015). A versão circular parte da disposição desse mapa.
- Projeções: [d3-geo](https://github.com/d3/d3-geo), [d3-geo-projection](https://github.com/d3/d3-geo-projection) e [d3-geo-polygon](https://github.com/d3/d3-geo-polygon) (ISC). O AuthaGraph não tem implementação aberta; no lugar dele entra a Imago, de Justin Kunimune, inspirada nele.
- Fronteiras: [mledoze/countries](https://github.com/mledoze/countries) (ODbL), conferidas com [geodatasource/country-borders](https://github.com/geodatasource/country-borders) (CC BY-SA 4.0)
- Geografia e limites dos mares: [Natural Earth](https://www.naturalearthdata.com/) (domínio público)

Os textos em outros idiomas ainda não foram revisados por falantes nativos.
