# Mapa topológico do mundo

Um mapa em que só importa quem faz fronteira com quem. Tamanho, forma e distância não significam nada.

*A map of the world where all that matters is who borders whom. The pages are available in Portuguese, English, Spanish, French, German, Chinese and Japanese.*

## Como ver

Baixe o repositório e abra no navegador:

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
python scripts/11_pagina_unica.py
python scripts/12_metodologia.py
```

Requer Python 3.10 ou mais novo com numpy, scipy, shapely e Pillow, e a fonte Arial.

## Fontes e créditos

- Ideia original: *The Topologist's Map of the World*, de Tom Comerford (2020). A versão circular parte da disposição desse mapa.
- Fronteiras: [mledoze/countries](https://github.com/mledoze/countries) (ODbL), conferidas com [geodatasource/country-borders](https://github.com/geodatasource/country-borders) (CC BY-SA 4.0)
- Geografia e limites dos mares: [Natural Earth](https://www.naturalearthdata.com/) (domínio público)

Os textos em outros idiomas ainda não foram revisados por falantes nativos.
