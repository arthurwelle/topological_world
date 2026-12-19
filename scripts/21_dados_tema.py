"""A few data sets to colour the countries by, chosen in the side bar ("Some data").

    python scripts/21_dados_tema.py   ->  dados/processados/dados_tema.json

Sources (downloaded once into dados/brutos/dados_tema/):
- Our World in Data grapher CSVs: human-development-index (UNDP),
  same-sex-marriage-recognition (Pew / OWID).  The latest year of each country is used.
- Official languages: mledoze/countries (dados/brutos/mledoze/countries.json).
- Side of the road: Wikipedia, "Left- and right-hand traffic" (list below).
Each theme is a set of classes, ordered as in the legend, and the class of every country.
"""
import csv, json, re, sys

sys.path.insert(0, "scripts")
from paises import NOMES

RAW = "dados/brutos/dados_tema/"
L = ("pt", "en", "es", "fr", "de", "zh", "ja", "ar")
# Arabic, keyed by the Portuguese text with its year written as {y}
AR = {"Índice de Desenvolvimento Humano": "مؤشر التنمية البشرية", "Baixo (< 0,550)": "منخفض (< 0.550)", "Médio": "متوسط",
      "Alto": "مرتفع", "Muito alto (0,800 a 0,899)": "مرتفع جدًا (0.800 إلى 0.899)", "Muito alto (≥ 0,900)": "مرتفع جدًا (≥ 0.900)",
      "PNUD, via Our World in Data ({y}). Faixas do PNUD, com a mais alta dividida em 0,900.":
          "برنامج الأمم المتحدة الإنمائي، عبر Our World in Data ({y}). فئات البرنامج، مع تقسيم أعلاها عند 0.900.",
      "Casamento entre pessoas do mesmo sexo": "زواج المثليين", "Legal": "قانوني", "União civil ou parceria": "اتحاد مدني أو شراكة",
      "Só reconhece casamentos do exterior ou a coabitação": "يعترف فقط بالزيجات المعقودة في الخارج أو بالمساكنة",
      "Não reconhecido": "غير معترف به", "Proibido": "محظور", "Our World in Data ({y}).": "Our World in Data ({y}).",
      "Mão de direção": "اتجاه السير", "Wikipédia, “Left- and right-hand traffic”.": "ويكيبيديا، «Left- and right-hand traffic».",
      "Pela esquerda": "على اليسار", "Pela direita": "على اليمين",
      "Inglês": "الإنجليزية", "Espanhol": "الإسبانية", "Árabe": "العربية", "Francês": "الفرنسية", "Português": "البرتغالية",
      "Russo": "الروسية", "Outras": "لغات أخرى", "Língua oficial": "اللغة الرسمية",
      "mledoze/countries. Com mais de uma, vale a primeira desta lista.": "mledoze/countries. عند تعدد اللغات تُحتسب أولاها في هذه القائمة."}


def t(*v):
    y = re.search(r"\d{4}", v[0])
    ar = AR[re.sub(r"\d{4}", "{y}", v[0])]
    return dict(zip(L, v + (ar.replace("{y}", y.group(0)) if y else ar,)))


NONE = "#c7c7c7"                           # no data

# countries that drive on the left (Wikipedia, "Left- and right-hand traffic")
LEFT = set("AG AU BS BD BB BT BW BN CY DM SZ FJ GD GY IN ID IE JM JP KE KI LS MW MY MV MT MU MZ NA NR NP NZ PK PG "
           "KN LC VC WS SC SG SB ZA LK SR TZ TH TL TO TT TV UG GB ZM ZW".split())


def iso3():
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    out = {c["cca3"]: c["cca2"] for c in raw if c["cca2"] in NOMES}
    out["OWID_KOS"] = "XK"
    return out, {c["cca2"]: c for c in raw}


def latest(name, col):
    to2, _ = iso3()
    best = {}
    for r in csv.DictReader(open(RAW + name + ".csv", encoding="utf8")):
        c = to2.get(r["code"])
        if c and r[col] != "" and (c not in best or int(r["year"]) > best[c][0]):
            best[c] = (int(r["year"]), r[col])
    return best


def bins(values, edges):
    """Index of the class of each number: edges are the lower bounds of classes 1, 2..."""
    return {c: sum(v >= e for e in edges) for c, v in values.items()}


def main():
    _, raw = iso3()
    themes = {}

    hdi = latest("human-development-index", "hdi__sex_total")
    year = max(y for y, _ in hdi.values())
    themes["idh"] = dict(
        nome=t("Índice de Desenvolvimento Humano", "Human Development Index", "Índice de Desarrollo Humano",
               "Indice de développement humain", "Index der menschlichen Entwicklung", "人类发展指数", "人間開発指数"),
        fonte=t(f"PNUD, via Our World in Data ({year}). Faixas do PNUD, com a mais alta dividida em 0,900.",
                f"UNDP, via Our World in Data ({year}). UNDP tiers, with the top one split at 0.900.",
                f"PNUD, vía Our World in Data ({year}). Tramos del PNUD, con el más alto dividido en 0,900.",
                f"PNUD, via Our World in Data ({year}). Catégories du PNUD, la plus haute coupée à 0,900.",
                f"UNDP, über Our World in Data ({year}). Stufen des UNDP, die oberste bei 0,900 geteilt.",
                f"联合国开发计划署，经 Our World in Data（{year}）。按开发署分级，最高一级在 0.900 处再分。",
                f"国連開発計画、Our World in Data 経由（{year}年）。UNDP の区分で、最上位を 0.900 で分割。"),
        classes=[["#edf8e9", t("Baixo (< 0,550)", "Low (< 0.550)", "Bajo (< 0,550)", "Faible (< 0,550)", "Niedrig (< 0,550)", "低（< 0.550）", "低（0.550未満）")],
                 ["#bae4b3", t("Médio", "Medium", "Medio", "Moyen", "Mittel", "中", "中")],
                 ["#74c476", t("Alto", "High", "Alto", "Élevé", "Hoch", "高", "高")],
                 ["#31a354", t("Muito alto (0,800 a 0,899)", "Very high (0.800 to 0.899)", "Muy alto (0,800 a 0,899)", "Très élevé (0,800 à 0,899)",
                               "Sehr hoch (0,800 bis 0,899)", "极高（0.800–0.899）", "非常に高い（0.800〜0.899）")],
                 ["#006d2c", t("Muito alto (≥ 0,900)", "Very high (≥ 0.900)", "Muy alto (≥ 0,900)", "Très élevé (≥ 0,900)",
                               "Sehr hoch (≥ 0,900)", "极高（≥ 0.900）", "非常に高い（0.900以上）")]],
        # the UNDP's top tier (>= 0.800) holds both Peru and Norway: split at 0.900 so they differ
        v=bins({c: float(v) for c, (_, v) in hdi.items()}, [.55, .7, .8, .9]))

    mar = latest("same-sex-marriage-recognition", "marriage")
    year = max(y for y, _ in mar.values())
    order = {"Legal": 0, "Civil union or other partnership": 1, "Foreign same-sex marriages recognized only": 2,
             "Unregistered cohabitation": 2, "Unrecognized": 3, "Ambiguous": 3, "Banned": 4}
    themes["casamento"] = dict(
        nome=t("Casamento entre pessoas do mesmo sexo", "Same-sex marriage", "Matrimonio entre personas del mismo sexo",
               "Mariage entre personnes de même sexe", "Gleichgeschlechtliche Ehe", "同性婚姻", "同性婚"),
        fonte=t(f"Our World in Data ({year}).", f"Our World in Data ({year}).", f"Our World in Data ({year}).", f"Our World in Data ({year}).",
                f"Our World in Data ({year}).", f"Our World in Data（{year}）。", f"Our World in Data（{year}年）。"),
        classes=[["#8f84c2", t("Legal", "Legal", "Legal", "Légal", "Erlaubt", "合法", "合法")],
                 ["#b2abd2", t("União civil ou parceria", "Civil union or partnership", "Unión civil o pareja de hecho", "Union civile ou partenariat",
                               "Eingetragene Partnerschaft", "民事结合或伴侣关系", "シビルユニオン・パートナーシップ")],
                 ["#dcd8ea", t("Só reconhece casamentos do exterior ou a coabitação", "Only foreign marriages or cohabitation recognised",
                               "Solo reconoce matrimonios del exterior o la convivencia", "Ne reconnaît que les mariages étrangers ou la cohabitation",
                               "Nur ausländische Ehen oder Zusammenleben anerkannt", "仅承认外国婚姻或同居", "外国での婚姻か同居のみ承認")],
                 ["#f2efe6", t("Não reconhecido", "Not recognised", "No reconocido", "Non reconnu", "Nicht anerkannt", "不承认", "認められていない")],
                 ["#e08214", t("Proibido", "Banned", "Prohibido", "Interdit", "Verboten", "禁止", "禁止")]],
        v={c: order[v] for c, (_, v) in mar.items()})

    themes["mao"] = dict(
        nome=t("Mão de direção", "Side of the road", "Sentido de circulación", "Sens de circulation", "Fahrtrichtung", "行车方向", "通行区分"),
        fonte=t("Wikipédia, “Left- and right-hand traffic”.", "Wikipedia, “Left- and right-hand traffic”.", "Wikipedia, “Left- and right-hand traffic”.",
                "Wikipédia, « Left- and right-hand traffic ».", "Wikipedia, „Left- and right-hand traffic“.", "维基百科《Left- and right-hand traffic》。",
                "ウィキペディア「Left- and right-hand traffic」。"),
        classes=[["#e69f00", t("Pela esquerda", "On the left", "Por la izquierda", "À gauche", "Links", "靠左行驶", "左側通行")],
                 ["#56b4e9", t("Pela direita", "On the right", "Por la derecha", "À droite", "Rechts", "靠右行驶", "右側通行")]],
        v={c: 0 if c in LEFT else 1 for c in NOMES})

    langs = [("eng", "#56b4e9", t("Inglês", "English", "Inglés", "Anglais", "Englisch", "英语", "英語")),
             ("spa", "#e69f00", t("Espanhol", "Spanish", "Español", "Espagnol", "Spanisch", "西班牙语", "スペイン語")),
             ("ara", "#009e73", t("Árabe", "Arabic", "Árabe", "Arabe", "Arabisch", "阿拉伯语", "アラビア語")),
             ("fra", "#cc79a7", t("Francês", "French", "Francés", "Français", "Französisch", "法语", "フランス語")),
             ("por", "#f0e442", t("Português", "Portuguese", "Portugués", "Portugais", "Portugiesisch", "葡萄牙语", "ポルトガル語")),
             ("rus", "#d55e00", t("Russo", "Russian", "Ruso", "Russe", "Russisch", "俄语", "ロシア語"))]
    other = ["#e3ddd0", t("Outras", "Others", "Otras", "Autres", "Andere", "其他", "その他")]
    v = {}
    for c in NOMES:
        have = (raw[c].get("languages") or {}) if c in raw else {}
        v[c] = next((k for k, (code, _, _) in enumerate(langs) if code in have), len(langs))
    themes["lingua"] = dict(
        nome=t("Língua oficial", "Official language", "Lengua oficial", "Langue officielle", "Amtssprache", "官方语言", "公用語"),
        fonte=t("mledoze/countries. Com mais de uma, vale a primeira desta lista.", "mledoze/countries. With more than one, the first in this list counts.",
                "mledoze/countries. Con más de una, vale la primera de esta lista.", "mledoze/countries. S’il y en a plusieurs, la première de cette liste compte.",
                "mledoze/countries. Bei mehreren zählt die erste dieser Liste.", "mledoze/countries。有多种官方语言时，按本列表中的第一种计。",
                "mledoze/countries。複数ある場合はこの一覧で先のものを採用。"),
        classes=[[col, name] for _, col, name in langs] + [other], v=v)

    for k, th in themes.items():
        miss = sorted(c for c in NOMES if c not in th["v"])
        print(k, len(th["v"]), "paises; sem dado:", " ".join(miss))
    json.dump(dict(nada=NONE, temas=themes), open("dados/processados/dados_tema.json", "w", encoding="utf8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
