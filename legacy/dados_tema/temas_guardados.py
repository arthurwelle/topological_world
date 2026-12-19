"""Themes taken out of the "Alguns dados" selector, kept here in case they come back.

- lgbt: Velasco's LGBT+ rights index (Our World in Data, lgbt-rights-index.csv in dados/brutos/dados_tema/).
  Removed because the map looked too much like the same-sex marriage theme.
  To bring it back, paste the block below into main() of scripts/21_dados_tema.py.
- independencia (century of independence): only an idea, never built. Left out because it needs more
  classes than a palette can show well. A source would be the CIA World Factbook, "Independence" field.
"""

LGBT_BLOCK = r'''
    lgbt = latest("lgbt-rights-index", "composite_index")
    year = max(y for y, _ in lgbt.values())
    themes["lgbt"] = dict(
        nome=t("Direitos LGBT+ (índice)", "LGBT+ rights (index)", "Derechos LGBT+ (índice)", "Droits LGBT+ (indice)",
               "LGBT+-Rechte (Index)", "LGBT+ 权利（指数）", "LGBT+ の権利（指数）"),
        fonte=t(f"Índice composto de Velasco, via Our World in Data ({year}). Abaixo de zero, a lei pune; acima, protege.",
                f"Velasco's composite index, via Our World in Data ({year}). Below zero the law punishes; above, it protects.",
                f"Índice compuesto de Velasco, vía Our World in Data ({year}). Bajo cero, la ley castiga; encima, protege.",
                f"Indice composite de Velasco, via Our World in Data ({year}). Sous zéro, la loi punit ; au-dessus, elle protège.",
                f"Zusammengesetzter Index von Velasco, über Our World in Data ({year}). Unter null bestraft das Gesetz, darüber schützt es.",
                f"Velasco 综合指数，经 Our World in Data（{year}）。低于零表示法律惩罚，高于零表示法律保护。",
                f"Velasco の総合指数、Our World in Data 経由（{year}年）。ゼロ未満は法が罰し、ゼロ以上は守る。"),
        classes=[["#e08214", t("Abaixo de 0", "Below 0", "Menos de 0", "Moins de 0", "Unter 0", "低于 0", "0未満")],
                 ["#fdb863", t("0 a 5", "0 to 5", "0 a 5", "0 à 5", "0 bis 5", "0 至 5", "0〜5")],
                 ["#f2efe6", t("5 a 10", "5 to 10", "5 a 10", "5 à 10", "5 bis 10", "5 至 10", "5〜10")],
                 ["#b2abd2", t("10 a 15", "10 to 15", "10 a 15", "10 à 15", "10 bis 15", "10 至 15", "10〜15")],
                 ["#8f84c2", t("15 ou mais", "15 or more", "15 o más", "15 ou plus", "15 und mehr", "15 及以上", "15以上")]],
        v=bins({c: float(v) for c, (_, v) in lgbt.items()}, [0, 5, 10, 15]))

'''
