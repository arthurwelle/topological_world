"""Country names and page texts in the eight languages of the single page.

Names come from mledoze/countries; AJUSTES fixes what is missing, ambiguous or outdated there.
"""
import json, re
from paises import NOMES

IDIOMAS = {"pt": "Português", "en": "English", "es": "Español", "fr": "Français", "de": "Deutsch", "zh": "中文", "ja": "日本語", "ar": "العربية"}
HTML_LANG = {"pt": "pt-BR", "zh": "zh-Hans"}
# bridges, tunnels and canals drawn dotted on the maps with seas, for the tooltip: the name in the drawing (pt),
# what it joins (countries, or seas for a canal), and its name and a short fact in each language (pt en es fr de zh ja ar)
LIGACOES = {
    "Eurotúnel": (("GB", "FR"),
                  ["Eurotúnel", "Channel Tunnel", "Eurotúnel", "Tunnel sous la Manche", "Eurotunnel", "英法海底隧道", "英仏海峡トンネル", "نفق المانش"],
                  ["Túnel ferroviário de 50 km, aberto em 1994.", "Rail tunnel, 50 km, opened in 1994.", "Túnel ferroviario de 50 km, abierto en 1994.",
                   "Tunnel ferroviaire de 50 km, ouvert en 1994.", "Eisenbahntunnel, 50 km, eröffnet 1994.", "铁路隧道，长50公里，1994年通车。",
                   "鉄道トンネル、全長50 km、1994年開通。", "نفق للسكك الحديدية طوله 50 كم، افتُتح عام 1994."]),
    "Ponte do Øresund": (("DK", "SE"),
                         ["Ponte do Øresund", "Øresund Bridge", "Puente de Øresund", "Pont de l’Øresund", "Öresundbrücke", "厄勒海峡大桥", "オーレスン橋", "جسر أوريسند"],
                         ["Ponte e túnel, rodovia e ferrovia, 16 km, aberta em 2000.", "Bridge and tunnel for road and rail, 16 km, opened in 2000.",
                          "Puente y túnel, carretera y ferrocarril, 16 km, abierto en 2000.", "Pont et tunnel, route et rail, 16 km, ouvert en 2000.",
                          "Brücke und Tunnel für Straße und Bahn, 16 km, eröffnet 2000.", "公路铁路两用的桥梁和隧道，全长16公里，2000年通车。",
                          "道路・鉄道の橋とトンネル、全長16 km、2000年開通。", "جسر ونفق للسيارات والقطارات طولهما 16 كم، افتُتحا عام 2000."]),
    "Ponte Rei Fahd": (("BH", "SA"),
                       ["Ponte Rei Fahd", "King Fahd Causeway", "Calzada del Rey Fahd", "Chaussée du roi Fahd", "König-Fahd-Damm", "法赫德国王大桥",
                        "キング・ファハド・コーズウェイ", "جسر الملك فهد"],
                       ["Pontes e aterros, rodovia, 25 km, aberta em 1986.", "Road bridges and embankments, 25 km, opened in 1986.",
                        "Puentes y terraplenes, carretera, 25 km, abierta en 1986.", "Ponts et digues routiers, 25 km, ouverts en 1986.",
                        "Straßenbrücken und Dämme, 25 km, eröffnet 1986.", "公路桥梁和堤道，全长25公里，1986年通车。",
                        "道路の橋と盛土、全長25 km、1986年開通。", "جسور وطرق مردومة للسيارات طولها 25 كم، افتُتحت عام 1986."]),
    "Passagens de Johor": (("SG", "MY"),
                           ["Passagens de Johor", "Johor–Singapore crossings", "Pasos de Johor", "Passages de Johor", "Johor-Übergänge", "柔佛—新加坡通道",
                            "ジョホール・シンガポール間の連絡路", "معابر جوهور"],
                           ["Duas ligações rodoviárias: a Causeway (1924, 1 km, também ferrovia) e a Second Link (1998, 2 km).",
                            "Two road links: the Causeway (1924, 1 km, also rail) and the Second Link (1998, 2 km).",
                            "Dos enlaces por carretera: la Causeway (1924, 1 km, también ferrocarril) y el Second Link (1998, 2 km).",
                            "Deux liaisons routières : la Causeway (1924, 1 km, aussi ferroviaire) et le Second Link (1998, 2 km).",
                            "Zwei Straßenverbindungen: der Causeway (1924, 1 km, auch Bahn) und der Second Link (1998, 2 km).",
                            "两条公路通道：新柔长堤（1924年，1公里，兼走铁路）和第二通道（1998年，2公里）。",
                            "2本の道路：ジョホール・コーズウェイ（1924年、1 km、鉄道も通る）とセカンド・リンク（1998年、2 km）。",
                            "رابطان بريان: الجسر البري (1924، كم واحد، وتمر به سكة حديد) والرابط الثاني (1998، 2 كم)."]),
    "Canal do Panamá": (("m_car", "o_pac"),
                        ["Canal do Panamá", "Panama Canal", "Canal de Panamá", "Canal de Panama", "Panamakanal", "巴拿马运河", "パナマ運河", "قناة بنما"],
                        ["82 km, aberto em 1914.", "82 km, opened in 1914.", "82 km, abierto en 1914.", "82 km, ouvert en 1914.", "82 km, eröffnet 1914.",
                         "全长82公里，1914年通航。", "全長82 km、1914年開通。", "طولها 82 كم، افتُتحت عام 1914."]),
    "Canal de Suez": (("m_med", "m_ver"),
                      ["Canal de Suez", "Suez Canal", "Canal de Suez", "Canal de Suez", "Sueskanal", "苏伊士运河", "スエズ運河", "قناة السويس"],
                      ["193 km, aberto em 1869.", "193 km, opened in 1869.", "193 km, abierto en 1869.", "193 km, ouvert en 1869.", "193 km, eröffnet 1869.",
                       "全长193公里，1869年通航。", "全長193 km、1869年開通。", "طولها 193 كم، افتُتحت عام 1869."]),
}
# other names accepted in the challenge, besides the name in every language: short forms, old names, common mistakes
APELIDOS = {
    "US": ["USA", "EUA", "EEUU", "America", "United States of America", "Estados Unidos da América"],
    "GB": ["UK", "Inglaterra", "England", "Grã-Bretanha", "Great Britain", "Britain", "Grande-Bretagne", "Großbritannien", "Gran Bretaña"],
    "NL": ["Holanda", "Holland", "Hollande"], "CZ": ["República Tcheca", "Czech Republic", "Chequia", "Tschechische Republik"],
    "MM": ["Burma", "Birmânia", "Birmania", "Birmanie"], "CI": ["Ivory Coast", "Côte d’Ivoire", "Cote d'Ivoire", "Elfenbeinküste"],
    "SZ": ["Swaziland", "Suazilândia", "Suazilandia"], "MK": ["Macedônia", "Macedonia", "Macédoine", "Mazedonien"], "TR": ["Turkey", "Turquie", "Türkei"],
    "CV": ["Cape Verde", "Cap-Vert"], "TL": ["East Timor", "Timor Leste", "Timor Oriental"], "CD": ["RDC", "DRC", "Zaire", "Congo-Kinshasa"],
    "CG": ["Congo-Brazzaville"], "VA": ["Vatican", "Vaticano", "Santa Sé", "Holy See", "Vatikan"], "AE": ["UAE", "EAU", "Emirados", "Emiratos"],
    "CF": ["RCA", "CAR"], "BA": ["Bósnia", "Bosnia"], "IR": ["Pérsia", "Persia"], "LK": ["Ceilão", "Ceylon"], "BY": ["Bielorrússia", "Bielorrusia", "Biélorussie", "Weißrussland"],
    "TW": ["Formosa"], "KP": ["North Korea"], "KR": ["South Korea"], "DO": ["Dominicana"], "VN": ["Vietname"], "MD": ["Moldávia"],
    "PS": ["Palestine", "Palestina"], "GQ": ["Equatorial Guinea"], "ST": ["São Tomé", "Sao Tome"], "KN": ["São Cristóvão", "Saint Kitts"],
    "VC": ["São Vicente", "Saint Vincent"], "AG": ["Antígua", "Antigua"], "TT": ["Trinidad"], "BH": ["Barém"], "KG": ["Quirguízia", "Kirghizia"],
}
RTL = {"ar"}                                  # languages written right to left
MLEDOZE = {"es": "spa", "fr": "fra", "de": "deu", "zh": "zho", "ja": "jpn", "ar": "ara"}
par = lambda s: dict(x.strip().split("=") for x in s.split(";"))
AJUSTES = {
    "en": par("CG=Republic of the Congo"),
    "es": par("CD=República Democrática del Congo;CG=República del Congo;IR=Irán;MW=Malaui;LS=Lesoto;BW=Botsuana;BH=Baréin;"
              "SA=Arabia Saudita;DJ=Yibuti;VA=Vaticano;BD=Bangladés;PW=Palaos;RO=Rumanía"),
    "fr": par("CD=République démocratique du Congo;CG=République du Congo;CV=Cap-Vert;SR=Suriname;MU=Maurice;PW=Palaos;VA=Vatican;"
              "VN=Vietnam;NG=Nigeria;EH=Sahara occidental;SA=Arabie saoudite"),
    "de": par("CD=Demokratische Republik Kongo;CG=Republik Kongo;MD=Moldau;TL=Timor-Leste"),
    "zh": par("MK=北马其顿;CD=刚果（金）;CG=刚果（布）;AE=阿联酋;TW=台湾;BA=波黑;DM=多米尼克;DO=多米尼加;CF=中非"),
    "ja": par("TW=台湾;AE=アラブ首長国連邦;KN=セントクリストファー・ネービス"),
    "ar": par("CD=جمهورية الكونغو الديمقراطية;CG=جمهورية الكونغو;AO=أنغولا;VA=الفاتيكان;MD=مولدوفا;ME=الجبل الأسود;RS=صربيا;"
              "UZ=أوزبكستان;TH=تايلاند;TL=تيمور الشرقية;MK=مقدونيا الشمالية"),
}


def nomes(lang):
    if lang == "pt":
        return dict(NOMES)
    raw = {c["cca2"]: c for c in json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))}
    out = {c: raw[c]["name"]["common"] if lang == "en" else raw[c]["translations"].get(MLEDOZE[lang], {}).get("common") for c in NOMES}
    out.update(AJUSTES[lang])
    assert all(out.values()) and set(out) == set(NOMES)
    twice = [n for n in out.values() if list(out.values()).count(n) > 1]
    assert not twice, (lang, twice)
    return out


# Parts drawn away from their country, keyed by the Portuguese name without the country.
# Order of the list: en es fr de zh ja ar
LUGARES = {
    "Cabinda":            ["Cabinda", "Cabinda", "Cabinda", "Cabinda", "卡宾达", "カビンダ", "كابيندا"],
    "Nakhchivan":         ["Nakhchivan", "Najicheván", "Nakhitchevan", "Nachitschewan", "纳希切万", "ナヒチェヴァン", "نخجوان"],
    "Ilha Hans":          ["Hans Island", "Isla Hans", "Île Hans", "Hans-Insel", "汉斯岛", "ハンス島", "جزيرة هانز"],
    "Ceuta e Melilla":    ["Ceuta and Melilla", "Ceuta y Melilla", "Ceuta et Melilla", "Ceuta und Melilla", "休达和梅利利亚", "セウタとメリリャ", "سبتة ومليلية"],
    "Guiana Francesa":    ["French Guiana", "Guayana Francesa", "Guyane", "Französisch-Guayana", "法属圭亚那", "フランス領ギアナ", "غويانا الفرنسية"],
    "Saint-Martin":       ["Saint Martin", "San Martín", "Saint-Martin", "Saint-Martin", "法属圣马丁", "サン・マルタン", "سان مارتن"],
    "Sint Maarten":       ["Sint Maarten", "Sint Maarten", "Sint Maarten", "Sint Maarten", "荷属圣马丁", "シント・マールテン", "سينت مارتن"],
    "Dhekelia":           ["Dhekelia", "Dhekelia", "Dhekelia", "Dekelia", "德凯利亚", "デケリア", "ديكيليا"],
    "Gibraltar":          ["Gibraltar", "Gibraltar", "Gibraltar", "Gibraltar", "直布罗陀", "ジブラルタル", "جبل طارق"],
    "Dubrovnik":          ["Dubrovnik", "Dubrovnik", "Dubrovnik", "Dubrovnik", "杜布罗夫尼克", "ドゥブロヴニク", "دوبروفنيك"],
    "Gaza":               ["Gaza", "Gaza", "Gaza", "Gaza", "加沙", "ガザ", "غزة"],
    "Kaliningrado":       ["Kaliningrad", "Kaliningrado", "Kaliningrad", "Kaliningrad", "加里宁格勒", "カリーニングラード", "كالينينغراد"],
    "Alasca":             ["Alaska", "Alaska", "Alaska", "Alaska", "阿拉斯加", "アラスカ", "ألاسكا"],
    "Groenlândia":        ["Greenland", "Groenlandia", "Groenland", "Grönland", "格陵兰", "グリーンランド", "غرينلاند"],
    "Irlanda do Norte":   ["Northern Ireland", "Irlanda del Norte", "Irlande du Nord", "Nordirland", "北爱尔兰", "北アイルランド", "أيرلندا الشمالية"],
    "Malásia Peninsular": ["Peninsular Malaysia", "Malasia Peninsular", "Malaisie péninsulaire", "Westmalaysia", "马来西亚半岛", "マレー半島部", "ماليزيا البرية"],
    "Kalimantan":         ["Kalimantan", "Kalimantan", "Kalimantan", "Kalimantan", "加里曼丹", "カリマンタン", "كاليمانتان"],
    "Timor Ocidental":    ["West Timor", "Timor Occidental", "Timor occidental", "Westtimor", "西帝汶", "西ティモール", "تيمور الغربية"],
    "Papua":              ["Western New Guinea", "Nueva Guinea Occidental", "Nouvelle-Guinée occidentale", "Westneuguinea", "西新几内亚", "ニューギニア島西部", "غينيا الجديدة الغربية"],
    "Trácia Oriental":    ["East Thrace", "Tracia Oriental", "Thrace orientale", "Ostthrakien", "东色雷斯", "東トラキア", "تراقيا الشرقية"],
}
LUGARES = {k: dict(zip(IDIOMAS, [k] + v)) for k, v in LUGARES.items()}
# islands split between two countries; their name is written across the border
ILHAS_NOMES = {"Ilha Hans": LUGARES["Ilha Hans"],
               "Ilha de São Martinho": dict(zip(IDIOMAS, ["São Martinho", "Saint Martin", "San Martín", "Saint-Martin", "St. Martin", "圣马丁岛", "セント・マーチン島", "جزيرة سان مارتن"]))}

NOBREAK = set("e do da dos de del der die und and et y the of du la des les و في من".split())
# Characters that may not start a line in Chinese or Japanese
KINSOKU = set("ーァィゥェォッャュョヮ・）、。ンー々")


def quebras(name, lang):
    """Ways of breaking a name in lines: list of (lines, weight)."""
    out = [([name], 1)]
    if lang in ("zh", "ja"):
        n = len(name)
        ok = lambda i: name[i] not in KINSOKU and name[i - 1] != "（"
        # breaking inside a word reads worse than breaking after the middle dot
        cost = lambda cuts: 1 if all(name[i - 1] == "・" for i in cuts) else .8
        # tall cells: one character per line, unless some character changes shape in vertical text
        if not KINSOKU & set(name) and "（" not in name:
            out.append((list(name), 1))
        for i in range(2, n - 1):
            if ok(i) and n >= 4:
                out.append(([name[:i], name[i:]], cost([i])))
            for j in range(i + 2, n - 1):
                if ok(i) and ok(j) and n >= 7:
                    out.append(([name[:i], name[i:j], name[j:]], cost([i, j])))
        return out
    w = re.findall(r"[^ -]+-?", name)                   # a hyphen also allows a break
    join = lambda p: re.sub(r"- ", "-", " ".join(p))
    for i in range(1, len(w)):
        out.append(([join(w[:i]), join(w[i:])], 1))
        out += [([join(w[:i]), join(w[i:j]), join(w[j:])], 1) for j in range(i + 1, len(w))]
    bad = lambda l: l.rstrip("-").lower() in NOBREAK
    return [(l, k) for l, k in out if not any(bad(x) for x in l)]


# Texts of the page, in the order of IDIOMAS
_T = {
    "titulo": ["Mapa topológico do mundo", "Topological map of the world", "Mapa topológico del mundo", "Carte topologique du monde",
               "Topologische Weltkarte", "世界拓扑地图", "世界のトポロジカルマップ"],
    "intro": ["Só importa quem faz fronteira com quem. Tamanho, forma e distância não significam nada. Passe o mouse em um país para ver onde ele está no outro mapa; clique para fixar.",
              "All that matters is who borders whom. Size, shape and distance mean nothing. Point at a country to see where it is on the other map; click to keep it selected.",
              "Solo importa quién limita con quién. El tamaño, la forma y la distancia no significan nada. Pase el ratón por un país para ver dónde está en el otro mapa; haga clic para fijarlo.",
              "Seul compte qui est voisin de qui. La taille, la forme et la distance ne signifient rien. Survolez un pays pour le situer sur l’autre carte ; cliquez pour le garder sélectionné.",
              "Es zählt nur, wer an wen grenzt. Größe, Form und Entfernung haben keine Bedeutung. Zeigen Sie auf ein Land, um es auf der anderen Karte zu sehen; ein Klick hält die Auswahl fest.",
              "这里只表示谁与谁接壤，大小、形状和距离都没有意义。将鼠标移到某个国家上，可查看它在另一张地图上的位置；点击可固定选中。",
              "表しているのは、どの国どうしが国境を接しているかだけです。大きさ、形、距離に意味はありません。国にカーソルを合わせると、もう一方の地図での位置がわかります。クリックすると選択を固定できます。"],
    "controles": ["Controles", "Controls", "Controles", "Réglages", "Einstellungen", "设置", "設定"],
    "mostrar": ["Mostrar controles", "Show controls", "Mostrar controles", "Afficher les réglages", "Einstellungen anzeigen", "显示设置", "設定を表示"],
    "ocultar": ["Ocultar controles", "Hide controls", "Ocultar controles", "Masquer les réglages", "Einstellungen ausblenden", "隐藏设置", "設定を隠す"],
    "poster": ["Baixar pôster (A1)", "Download poster (A1)", "Descargar póster (A1)", "Télécharger l’affiche (A1)", "Poster herunterladen (A1)", "下载海报（A1）", "ポスターをダウンロード（A1）"],
    "poster_pdf": ["Salvar PDF", "Save PDF", "Guardar PDF", "Enregistrer en PDF", "Als PDF speichern", "保存为 PDF", "PDFで保存"],
    "poster_dica": ["Na janela de impressão, escolha “Salvar como PDF” e margens “Nenhuma”. O pôster segue o formato, as cores e a língua escolhidos no mapa.",
                    "In the print window, choose “Save as PDF” and margins “None”. The poster follows the shape, colours and language chosen on the map.",
                    "En la ventana de impresión, elige «Guardar como PDF» y márgenes «Ninguno». El póster sigue la forma, los colores y el idioma elegidos en el mapa.",
                    "Dans la fenêtre d’impression, choisissez « Enregistrer au format PDF » et les marges « Aucune ». L’affiche suit la forme, les couleurs et la langue choisies sur la carte.",
                    "Im Druckfenster „Als PDF speichern“ und Ränder „Keine“ wählen. Das Poster folgt der Form, den Farben und der Sprache der Karte.",
                    "在打印窗口中选择“另存为 PDF”，边距选“无”。海报沿用地图上选定的形状、配色和语言。",
                    "印刷画面で「PDFに保存」を選び、余白を「なし」にしてください。ポスターは地図で選んだ形・配色・言語になります。"],
    "pm_lado": ["Mapa e título lado a lado", "Map and title side by side", "Mapa y título lado a lado", "Carte et titre côte à côte",
                "Karte und Titel nebeneinander", "地图与标题并排", "地図とタイトルを横に並べる"],
    "pm_topo": ["Título no topo, mapa na largura toda", "Title on top, map across the width", "Título arriba, mapa a todo el ancho",
                "Titre en haut, carte sur toute la largeur", "Titel oben, Karte über die ganze Breite", "标题在上，地图占满宽度",
                "タイトルを上に、地図を横幅いっぱいに"],
    "voltar": ["Voltar ao mapa", "Back to the map", "Volver al mapa", "Retour à la carte", "Zurück zur Karte", "返回地图", "地図に戻る"],
    "erro": ["Achou um erro?", "Found a mistake?", "¿Encontraste un error?", "Une erreur ?", "Fehler gefunden?", "发现错误？", "誤りを報告"],
    "metodo": ["Metodologia", "Methodology", "Metodología", "Méthodologie", "Methodik", "制图方法", "作成方法"],
    "idioma": ["Idioma", "Language", "Idioma", "Langue", "Sprache", "语言", "言語"],
    "formato": ["Formato", "Shape", "Forma", "Forme", "Form", "形状", "形"],
    "cores": ["Cores", "Colours", "Colores", "Couleurs", "Farben", "配色", "配色"],
    "buscar": ["Buscar país", "Find a country", "Buscar país", "Chercher un pays", "Land suchen", "查找国家", "国を検索"],
    "f_diagonais": ["Quadrado com diagonais", "Square with diagonals", "Cuadrado con diagonales", "Carré avec diagonales", "Quadrat mit Diagonalen", "带斜线的正方形", "斜線入りの正方形"],
    "f_quadrado": ["Quadrado", "Square", "Cuadrado", "Carré", "Quadrat", "正方形", "正方形"],
    "f_losango": ["Losango", "Diamond", "Rombo", "Losange", "Raute", "菱形", "ひし形"],
    "f_retangulo": ["Retângulo", "Rectangle", "Rectángulo", "Rectangle", "Rechteck", "长方形", "長方形"],
    "f_circulo": ["Círculo", "Circle", "Círculo", "Cercle", "Kreis", "圆形", "円"],
    "f_circulo_mares": ["Círculo com mares e oceanos", "Circle with seas and oceans", "Círculo con mares y océanos", "Cercle avec mers et océans", "Kreis mit Meeren und Ozeanen", "圆形（含海洋）", "円形（海と大洋つき）"],
    "f_mares": ["Com mares e oceanos", "With seas and oceans", "Con mares y océanos", "Avec mers et océans", "Mit Meeren und Ozeanen", "含海洋", "海と大洋入り"],
    "ilhas_mares": ["O oceano Pacífico cerca todo o resto. Cada ilha fica dentro do seu mar, e nenhuma parte de um país é ligada por cima da água. Por isso o Alasca, a Irlanda do Norte e outras quatro partes viram peças próprias, o que não acontece nos mapas só de terra. Os limites dos mares seguem a base Natural Earth, com mares menores reunidos nos maiores.",
                    "The Pacific Ocean surrounds everything else. Each island lies inside its own sea, and no part of a country is joined across the water. That is why Alaska, Northern Ireland and four other parts become pieces of their own here, which they are not on the land-only maps. Sea limits follow the Natural Earth source, with smaller seas merged into larger ones.",
                    "El océano Pacífico rodea todo lo demás. Cada isla queda dentro de su mar, y ninguna parte de un país se une por encima del agua. Por eso Alaska, Irlanda del Norte y otras cuatro partes son aquí piezas propias, cosa que no ocurre en los mapas solo de tierra. Los límites de los mares siguen la base Natural Earth, con los mares menores reunidos en los mayores.",
                    "L’océan Pacifique entoure tout le reste. Chaque île se trouve dans sa mer, et aucune partie d’un pays n’est reliée par-dessus l’eau. C’est pourquoi l’Alaska, l’Irlande du Nord et quatre autres parties deviennent ici des pièces à part, ce qui n’est pas le cas sur les cartes des seules terres. Les limites des mers suivent la base Natural Earth, les petites mers étant réunies aux plus grandes.",
                    "Der Pazifik umgibt alles andere. Jede Insel liegt in ihrem Meer, und kein Landesteil ist über das Wasser hinweg verbunden. Deshalb sind Alaska, Nordirland und vier weitere Teile hier eigene Stücke, anders als auf den Karten nur mit Land. Die Meeresgrenzen folgen der Quelle Natural Earth, kleinere Meere sind den größeren zugeschlagen.",
                    "太平洋环绕着其余一切。每个岛屿都位于所在的海域内，同一国家的各部分不会跨海相连。因此，阿拉斯加、北爱尔兰等六个部分在这里成为独立的图块，而在只有陆地的地图中并非如此。海域界线依据 Natural Earth 数据，较小的海并入较大的海。",
                    "太平洋がほかのすべてを囲んでいます。島はそれぞれの海の中にあり、海をまたいで国の一部をつなげることはしていません。そのため、アラスカや北アイルランドなど六つの部分がここでは独立した部分になります。陸だけの地図ではそうなりません。海の範囲は Natural Earth のデータに従い、小さな海は大きな海にまとめました。"],
    "costa": ["Costa: {l}.", "Coast on: {l}.", "Costa: {l}.", "Littoral : {l}.", "Küste: {l}.", "临海：{l}。", "面する海：{l}。"],
    "mar_p": ["{n} países com costa: {l}.", "{n} countries with a coast: {l}.", "{n} países con costa: {l}.", "{n} pays riverains : {l}.", "{n} Länder mit Küste: {l}.", "{n}个沿岸国家：{l}。", "沿岸{n}か国：{l}。"],
    "mar_0": ["Nenhum país com costa.", "No country has a coast here.", "Ningún país con costa.", "Aucun pays riverain.", "Kein Land hat hier eine Küste.", "没有沿岸国家。", "沿岸国はありません。"],
    "mar_m": ["Toca: {l}.", "Touches: {l}.", "Toca: {l}.", "Touche : {l}.", "Berührt: {l}.", "相接海域：{l}。", "接する海：{l}。"],
    "p_atlas": ["Atlas", "Atlas", "Atlas", "Atlas", "Atlas", "地图集", "アトラス"],
    "p_papel": ["Papel", "Paper", "Papel", "Papier", "Papier", "纸张", "紙"],
    "p_noite": ["Noite", "Night", "Noche", "Nuit", "Nacht", "夜晚", "夜"],
    "p_pastel": ["Pastel", "Pastel", "Pastel", "Pastel", "Pastell", "柔和", "パステル"],
    "p_modernista": ["Modernista", "Modernist", "Modernista", "Moderniste", "Modernistisch", "现代主义", "モダニズム"],
    "p_contraste": ["Contraste", "Contrast", "Contraste", "Contraste", "Kontrast", "高对比度", "コントラスト"],
    "p_cinza": ["Cinza", "Greyscale", "Grises", "Niveaux de gris", "Graustufen", "灰度", "グレースケール"],
    "p_areia": ["Areia", "Sand", "Arena", "Sable", "Sand", "沙色", "砂"],
    "p_vinho": ["Vinho", "Wine", "Vino", "Vin", "Wein", "酒红", "ワイン"],
    "p_outono": ["Outono", "Autumn", "Otoño", "Automne", "Herbst", "秋天", "秋"],
    "comum": ["Mapa comum do mundo", "Ordinary map of the world", "Mapa común del mundo", "Carte ordinaire du monde", "Gewöhnliche Weltkarte", "普通世界地图", "通常の世界地図"],
    "projecao": ["Projeção", "Projection", "Proyección", "Projection", "Projektion", "投影", "図法"],
    "pj_equalearth": ["Equal Earth", "Equal Earth", "Equal Earth", "Equal Earth", "Equal Earth", "Equal Earth 等积投影", "イコールアース図法"],
    "pj_winkel": ["Winkel tripel", "Winkel tripel", "Winkel tripel", "Winkel-Tripel", "Winkel-Tripel", "温克尔三重投影", "ヴィンケル図法"],
    "pj_robinson": ["Robinson", "Robinson", "Robinson", "Robinson", "Robinson", "罗宾森投影", "ロビンソン図法"],
    "pj_goode": ["Goode homolosina", "Goode homolosine", "Goode homolosena", "Goode homolosine", "Goode-Homolosine", "古德等积断裂投影", "グード図法"],
    "pj_dymaxion": ["Dymaxion (Fuller)", "Dymaxion (Fuller)", "Dymaxion (Fuller)", "Dymaxion (Fuller)", "Dymaxion (Fuller)", "富勒 Dymaxion 投影", "ダイマクション図法"],
    "pj_imago": ["Imago (tipo AuthaGraph)", "Imago (AuthaGraph-like)", "Imago (tipo AuthaGraph)", "Imago (type AuthaGraph)", "Imago (AuthaGraph-ähnlich)", "Imago（类 AuthaGraph）", "イマゴ（オーサグラフ風）"],
    "pn_equalearth": ["Áreas proporcionais às reais; a Assembleia Geral da ONU incentivou seu uso em setembro de 2026.",
                      "Areas in true proportion; the UN General Assembly encouraged its use in September 2026.",
                      "Áreas proporcionales a las reales; la Asamblea General de la ONU alentó su uso en septiembre de 2026.",
                      "Superficies proportionnelles à la réalité ; l’Assemblée générale de l’ONU a encouragé son usage en septembre 2026.",
                      "Flächentreu; die UN-Generalversammlung hat im September 2026 zu ihrer Verwendung ermutigt.",
                      "面积比例真实；联合国大会于2026年9月鼓励使用。",
                      "面積の比率が正確。国連総会が2026年9月に利用を奨励。"],
    "pn_winkel": ["Meio-termo entre áreas, ângulos e distâncias; padrão da National Geographic desde 1998.",
                  "A compromise between areas, angles and distances; National Geographic's standard since 1998.",
                  "Compromiso entre áreas, ángulos y distancias; estándar de National Geographic desde 1998.",
                  "Compromis entre surfaces, angles et distances ; standard du National Geographic depuis 1998.",
                  "Kompromiss aus Flächen, Winkeln und Strecken; Standard von National Geographic seit 1998.",
                  "在面积、角度和距离之间折中；1998年起为美国国家地理的标准。",
                  "面積・角度・距離の折衷。1998年からナショナルジオグラフィックの標準。"],
    "pn_robinson": ["Meio-termo desenhado a olho (1963): nem áreas nem ângulos exatos, mas formas familiares.",
                    "A compromise drawn by eye (1963): neither areas nor angles exact, but familiar shapes.",
                    "Compromiso trazado a ojo (1963): ni áreas ni ángulos exactos, pero formas familiares.",
                    "Compromis tracé à l’œil (1963) : ni surfaces ni angles exacts, mais des formes familières.",
                    "Nach Augenmaß entworfener Kompromiss (1963): weder flächen- noch winkeltreu, aber vertraute Formen.",
                    "凭目测设计的折中投影（1963）：面积和角度都不精确，但形状眼熟。",
                    "目で見て調整した折衷図法（1963年）。面積も角度も正確ではないが、見慣れた形。"],
    "pn_goode": ["Áreas exatas; os oceanos são cortados para que os continentes deformem menos.",
                 "Equal-area; the oceans are cut so that the continents are less distorted.",
                 "Áreas exactas; los océanos se cortan para que los continentes se deformen menos.",
                 "Surfaces exactes ; les océans sont coupés pour moins déformer les continents.",
                 "Flächentreu; die Ozeane werden aufgeschnitten, damit die Kontinente weniger verzerrt sind.",
                 "等积；在海洋处断开，使各大洲变形更小。",
                 "正積。海を切り開いて大陸のゆがみを小さくする。"],
    "pn_dymaxion": ["Globo desdobrado num icosaedro (Buckminster Fuller): continentes quase inteiros, sem norte para cima.",
                    "The globe unfolded onto an icosahedron (Buckminster Fuller): continents almost whole, no north up.",
                    "El globo desplegado en un icosaedro (Buckminster Fuller): continentes casi enteros, sin norte arriba.",
                    "Le globe déplié sur un icosaèdre (Buckminster Fuller) : continents presque entiers, sans nord en haut.",
                    "Der Globus auf ein Ikosaeder abgewickelt (Buckminster Fuller): Kontinente fast ganz, kein Norden oben.",
                    "将地球展开为二十面体（巴克敏斯特·富勒）：大陆几乎完整，没有“北在上”。",
                    "地球を正二十面体に展開（バックミンスター・フラー）。大陸がほぼ切れず、北が上とは限らない。"],
    "pn_imago": ["Versão aberta (Kunimune, 2017) do AuthaGraph de Hajime Narukawa: tetraedro desdobrado num retângulo.",
                 "An open version (Kunimune, 2017) of Hajime Narukawa's AuthaGraph: a tetrahedron unfolded into a rectangle.",
                 "Versión abierta (Kunimune, 2017) del AuthaGraph de Hajime Narukawa: un tetraedro desplegado en un rectángulo.",
                 "Version libre (Kunimune, 2017) de l’AuthaGraph de Hajime Narukawa : un tétraèdre déplié en rectangle.",
                 "Offene Fassung (Kunimune, 2017) von Hajime Narukawas AuthaGraph: ein zum Rechteck abgewickeltes Tetraeder.",
                 "Kunimune（2017）制作的鸣川肇 AuthaGraph 的开放版本：把四面体展开成矩形。",
                 "クニムネ（2017年）による鳴川肇のオーサグラフの公開版。四面体を長方形に展開。"],

    "nenhum": ["Nenhum país selecionado.", "No country selected.", "Ningún país seleccionado.", "Aucun pays sélectionné.", "Kein Land ausgewählt.", "未选择国家。", "国が選択されていません。"],
    "sem": ["Sem fronteira terrestre.", "No land border.", "Sin frontera terrestre.", "Aucune frontière terrestre.", "Keine Landgrenze.", "没有陆地边界。", "陸の国境はありません。"],
    "viz1": ["1 vizinho: {l}.", "1 neighbour: {l}.", "1 vecino: {l}.", "1 voisin : {l}.", "1 Nachbar: {l}.", "1个邻国：{l}。", "隣国1か国：{l}。"],
    "vizn": ["{n} vizinhos: {l}.", "{n} neighbours: {l}.", "{n} vecinos: {l}.", "{n} voisins : {l}.", "{n} Nachbarn: {l}.", "{n}个邻国：{l}。", "隣国{n}か国：{l}。"],
    "peca": ["Peça: {p}. ", "Part: {p}. ", "Parte: {p}. ", "Partie : {p}. ", "Teil: {p}. ", "部分：{p}。", "部分：{p}。"],
    "sep": [", ", ", ", ", ", ", ", ", ", "、", "、"],
    "par": ["{a} ({b})"] * 5 + ["{a}（{b}）"] * 2 + ["{a} ({b})"],
    "asia": ["Ásia", "Asia", "Asia", "Asie", "Asien", "亚洲", "アジア"],
    "europa": ["Europa", "Europe", "Europa", "Europe", "Europa", "欧洲", "ヨーロッパ"],
    "africa": ["África", "Africa", "África", "Afrique", "Afrika", "非洲", "アフリカ"],
    "americas": ["Américas", "Americas", "América", "Amériques", "Amerika", "美洲", "南北アメリカ"],
    "oceania": ["Oceania", "Oceania", "Oceanía", "Océanie", "Ozeanien", "大洋洲", "オセアニア"],
    "fora": ["Fora da lista da ONU", "Not on the UN list", "Fuera de la lista de la ONU", "Hors de la liste de l’ONU", "Nicht auf der UN-Liste", "不在联合国名单中", "国連のリスト外"],
    "caspio": ["Mar Cáspio", "Caspian Sea", "Mar Caspio", "Mer Caspienne", "Kaspisches Meer", "里海", "カスピ海"],
    "regras": ["Entram os 193 membros da ONU, Vaticano e Palestina (observadores), mais Kosovo, Taiwan e Saara Ocidental. A Somalilândia aparece dentro da Somália. Territórios separados do país entram como peça própria quando criam uma fronteira que não existiria sem eles, como a Guiana Francesa e Kaliningrado. Pontes e túneis não contam como fronteira.",
               "Included are the 193 UN members, the Vatican and Palestine (observers), plus Kosovo, Taiwan and Western Sahara. Somaliland is shown within Somalia. Territories detached from their country are drawn as a separate part when they create a border that would not exist without them, such as French Guiana and Kaliningrad. Bridges and tunnels do not count as borders.",
               "Se incluyen los 193 miembros de la ONU, el Vaticano y Palestina (observadores), además de Kosovo, Taiwán y el Sahara Occidental. Somalilandia aparece dentro de Somalia. Los territorios separados de su país se dibujan como parte propia cuando crean una frontera que no existiría sin ellos, como la Guayana Francesa y Kaliningrado. Los puentes y túneles no cuentan como frontera.",
               "La carte comprend les 193 membres de l’ONU, le Vatican et la Palestine (observateurs), ainsi que le Kosovo, Taïwan et le Sahara occidental. Le Somaliland figure dans la Somalie. Un territoire détaché de son pays est dessiné à part lorsqu’il crée une frontière qui n’existerait pas sans lui, comme la Guyane et Kaliningrad. Les ponts et les tunnels ne comptent pas comme frontières.",
               "Enthalten sind die 193 UN-Mitglieder, der Vatikan und Palästina (Beobachter) sowie Kosovo, Taiwan und Westsahara. Somaliland erscheint innerhalb Somalias. Vom Land getrennte Gebiete sind ein eigenes Teil, wenn durch sie eine Grenze entsteht, die es sonst nicht gäbe, etwa Französisch-Guayana und Kaliningrad. Brücken und Tunnel zählen nicht als Grenze.",
               "本图包括193个联合国会员国、梵蒂冈和巴勒斯坦（观察员），以及科索沃、台湾和西撒哈拉。索马里兰显示在索马里境内。与本国分离的领土，如果带来一条原本不存在的边界，则单独画出，例如法属圭亚那和加里宁格勒。桥梁和隧道不算边界。",
               "国連加盟193か国、バチカンとパレスチナ（オブザーバー）、さらにコソボ、台湾、西サハラを含みます。ソマリランドはソマリアの中に含めています。本国から離れた領土は、それがなければ存在しない国境を生む場合に別の部分として描いています（フランス領ギアナ、カリーニングラードなど）。橋やトンネルは国境に数えません。"],
    "ilhas": ["A posição das ilhas na borda é só aproximada.", "The position of the islands around the edge is only approximate.",
              "La posición de las islas en el borde es solo aproximada.", "La position des îles sur le pourtour n’est qu’approximative.",
              "Die Lage der Inseln am Rand ist nur ungefähr.", "边缘岛屿的位置只是大致的。", "外周の島々の位置はおおよそのものです。"],
    "dados": ["Alguns dados", "Some data", "Algunos datos", "Quelques données", "Einige Daten", "一些数据", "いくつかのデータ"],
    "continentes": ["Continentes", "Continents", "Continentes", "Continents", "Kontinente", "大洲", "大陸"],
    "sem_dado": ["Sem dado", "No data", "Sin datos", "Pas de données", "Keine Daten", "无数据", "データなし"],
    "t_disputa": ["Fronteira disputada", "Disputed border", "Frontera disputada", "Frontière contestée", "Umstrittene Grenze", "有争议的边界", "係争中の国境"],
    "t_ponte": ["Ponte ou túnel entre países", "Bridge or tunnel between countries", "Puente o túnel entre países", "Pont ou tunnel entre pays",
                "Brücke oder Tunnel zwischen Ländern", "国家之间的桥梁或隧道", "国と国を結ぶ橋・トンネル"],
    "desafio": ["Desafio", "Challenge", "Desafío", "Défi", "Herausforderung", "挑战", "チャレンジ"],
    "d_intro": ["Os nomes somem. Clique num país ou mar e escreva o nome, em qualquer língua.", "The names disappear. Click a country or a sea and type its name, in any language.",
                "Los nombres desaparecen. Haz clic en un país o un mar y escribe su nombre, en cualquier idioma.",
                "Les noms disparaissent. Cliquez sur un pays ou une mer et écrivez son nom, dans n’importe quelle langue.",
                "Die Namen verschwinden. Klicke auf ein Land oder ein Meer und schreibe seinen Namen, in einer beliebigen Sprache.",
                "名称会隐藏。点击一个国家或海洋，用任何语言写出它的名字。", "名前が消えます。国や海をクリックして、好きな言語で名前を入力してください。"],
    "d_pergunta_mar": ["Que mar é este?", "Which sea is this?", "¿Qué mar es este?", "Quelle est cette mer ?", "Welches Meer ist das?", "这是哪片海？", "この海は？"],
    "d_mares": ["Mares e oceanos: {a} de {t}", "Seas and oceans: {a} of {t}", "Mares y océanos: {a} de {t}", "Mers et océans : {a} sur {t}", "Meere und Ozeane: {a} von {t}",
                "海洋：{t}个中已答出{a}个", "海：{t}中{a}"],
    "d_pergunta": ["Que país é este?", "Which country is this?", "¿Qué país es este?", "Quel est ce pays ?", "Welches Land ist das?", "这是哪个国家？", "この国は？"],
    "d_responder": ["Responder", "Answer", "Responder", "Répondre", "Antworten", "回答", "答える"],
    "d_mostrar": ["Mostrar resposta", "Show answer", "Mostrar respuesta", "Voir la réponse", "Lösung zeigen", "显示答案", "答えを見る"],
    "d_certo": ["Certo: {n}.", "Right: {n}.", "Correcto: {n}.", "Exact : {n}.", "Richtig: {n}.", "答对了：{n}。", "正解：{n}。"],
    "d_errado": ["Não é. Tente de novo.", "Not quite. Try again.", "No es. Inténtalo de nuevo.", "Ce n’est pas ça. Réessayez.", "Leider nicht. Versuch es noch einmal.",
                 "不对，再试一次。", "違います。もう一度どうぞ。"],
    "d_outro": ["Não: {n} fica em outro lugar.", "No: {n} is somewhere else.", "No: {n} está en otro lugar.", "Non : {n} est ailleurs.", "Nein: {n} liegt woanders.",
                "不对：{n}在别处。", "違います：{n}は別の場所です。"],
    "d_era": ["Era {n}.", "It was {n}.", "Era {n}.", "C’était {n}.", "Es war {n}.", "答案是{n}。", "正解は{n}でした。"],
    "d_achado": ["{n}: já encontrado.", "{n}: already found.", "{n}: ya encontrado.", "{n} : déjà trouvé.", "{n}: schon gefunden.", "{n}：已经答出。", "{n}：正解済み。"],
    "d_placar": ["{a} de {t} países", "{a} of {t} countries", "{a} de {t} países", "{a} pays sur {t}", "{a} von {t} Ländern", "{t}个国家中已答出{a}个", "{t}か国中{a}か国"],
    "d_erros": ["Erros: {e} · respostas vistas: {r}", "Wrong guesses: {e} · answers shown: {r}", "Errores: {e} · respuestas vistas: {r}",
                "Erreurs : {e} · réponses vues : {r}", "Fehlversuche: {e} · gezeigte Lösungen: {r}", "答错：{e} · 看过答案：{r}", "不正解：{e} · 答えを見た数：{r}"],
    "d_recomeca": ["Recomeçar", "Start over", "Empezar de nuevo", "Recommencer", "Neu anfangen", "重新开始", "最初から"],
    "d_fim": ["Todos os países! Parabéns.", "Every country! Well done.", "¡Todos los países! Enhorabuena.", "Tous les pays ! Bravo.", "Alle Länder! Glückwunsch.",
              "全部答完！太棒了。", "全部の国を当てました！おめでとう。"],
    "escritos": ["Nomes no mapa", "Names on the map", "Nombres en el mapa", "Noms sur la carte", "Namen auf der Karte", "地图上的名称", "地図上の名前"],
    "d_liga": ["Liga {a} e {b}.", "Links {a} and {b}.", "Une {a} y {b}.", "Relie {a} et {b}.", "Verbindet {a} und {b}.", "连接{a}和{b}。", "{a}と{b}を結ぶ。"],
    "d_nao": ["Não conta como fronteira.", "Not counted as a border.", "No cuenta como frontera.", "Ne compte pas comme frontière.",
              "Zählt nicht als Grenze.", "不算作边界。", "国境には数えない。"],
    "d_fonte": ["Fonte: Esri Vector Basemaps (2024).", "Source: Esri Vector Basemaps (2024).", "Fuente: Esri Vector Basemaps (2024).",
                "Source : Esri Vector Basemaps (2024).", "Quelle: Esri Vector Basemaps (2024).", "来源：Esri Vector Basemaps（2024）。", "出典：Esri Vector Basemaps（2024年）。"],
    "t_canal": ["Canal entre mares", "Canal between seas", "Canal entre mares", "Canal entre mers", "Kanal zwischen Meeren", "连接海洋的运河", "海と海を結ぶ運河"],
    "intro_toque": ["Só importa quem faz fronteira com quem. Tamanho, forma e distância não significam nada. Toque em um país para ver os vizinhos e onde ele está no outro mapa; use dois dedos para ampliar o mapa.",
                    "All that matters is who borders whom. Size, shape and distance mean nothing. Tap a country to see its neighbours and where it is on the other map; use two fingers to zoom into the map.",
                    "Solo importa quién limita con quién. El tamaño, la forma y la distancia no significan nada. Toque un país para ver sus vecinos y dónde está en el otro mapa; use dos dedos para ampliar el mapa.",
                    "Seul compte qui est voisin de qui. La taille, la forme et la distance ne signifient rien. Touchez un pays pour voir ses voisins et le situer sur l’autre carte ; écartez deux doigts pour agrandir la carte.",
                    "Es zählt nur, wer an wen grenzt. Größe, Form und Entfernung haben keine Bedeutung. Tippen Sie auf ein Land, um seine Nachbarn und seine Lage auf der anderen Karte zu sehen; mit zwei Fingern vergrößern Sie die Karte.",
                    "这里只表示谁与谁接壤，大小、形状和距离都没有意义。点按某个国家，可查看它的邻国及其在另一张地图上的位置；用两根手指可放大地图。",
                    "表しているのは、どの国どうしが国境を接しているかだけです。大きさ、形、距離に意味はありません。国をタップすると、隣国と、もう一方の地図での位置がわかります。2本の指で地図を拡大できます。"],
    "d_intro_toque": ["Os nomes somem. Toque num país ou mar e escreva o nome, em qualquer língua.", "The names disappear. Tap a country or a sea and type its name, in any language.",
                      "Los nombres desaparecen. Toca un país o un mar y escribe su nombre, en cualquier idioma.", "Les noms disparaissent. Touchez un pays ou une mer et écrivez son nom, dans n’importe quelle langue.",
                      "Die Namen verschwinden. Tippe auf ein Land oder ein Meer und schreibe seinen Namen, in einer beliebigen Sprache.", "名称会隐藏。点按一个国家或海洋，用任何语言写出它的名字。",
                      "名前が消えます。国や海をタップして、好きな言語で名前を入力してください。"],
    "volta": ["Mapa inteiro", "Whole map", "Mapa entero", "Carte entière", "Ganze Karte", "整张地图", "地図全体"],
    "fecha": ["Fechar", "Close", "Cerrar", "Fermer", "Schließen", "关闭", "閉じる"],
    "cred_proprio": ["Desenho próprio, calculado a partir da rede de fronteiras. Fronteiras: mledoze/countries (ODbL). Fronteiras disputadas: Esri Vector Basemaps (2024). Posições iniciais e mapa comum: Natural Earth. Ideia original: The Topologist's Map of the World, de Tom Comerford (2020).",
                     "Original drawing, computed from the network of borders. Borders: mledoze/countries (ODbL). Disputed borders: Esri Vector Basemaps (2024). Starting positions and ordinary map: Natural Earth. Original idea: The Topologist's Map of the World, by Tom Comerford (2020).",
                     "Dibujo propio, calculado a partir de la red de fronteras. Fronteras: mledoze/countries (ODbL). Fronteras disputadas: Esri Vector Basemaps (2024). Posiciones iniciales y mapa común: Natural Earth. Idea original: The Topologist's Map of the World, de Tom Comerford (2020).",
                     "Dessin original, calculé à partir du réseau des frontières. Frontières : mledoze/countries (ODbL). Frontières contestées : Esri Vector Basemaps (2024). Positions initiales et carte ordinaire : Natural Earth. Idée originale : The Topologist's Map of the World, de Tom Comerford (2020).",
                     "Eigene Zeichnung, aus dem Netz der Grenzen berechnet. Grenzen: mledoze/countries (ODbL). Umstrittene Grenzen: Esri Vector Basemaps (2024). Ausgangslage und gewöhnliche Karte: Natural Earth. Ursprüngliche Idee: The Topologist's Map of the World von Tom Comerford (2020).",
                     "本图为自行绘制，由边界网络计算得出。边界数据：mledoze/countries（ODbL）。有争议的边界：Esri Vector Basemaps（2024）。初始位置和普通地图：Natural Earth。最初构想：Tom Comerford 的 The Topologist's Map of the World（2020）。",
                     "国境のネットワークから計算した独自の図です。国境データ：mledoze/countries（ODbL）。係争中の国境：Esri Vector Basemaps（2024年）。初期位置と通常の地図：Natural Earth。元のアイデア：Tom Comerford「The Topologist's Map of the World」（2020年）。"],
    "cred_circulo": ["Disposição baseada em The Topologist's Map of the World, de Tom Comerford (2020), redesenhada e corrigida. Fronteiras: mledoze/countries (ODbL). Fronteiras disputadas: Esri Vector Basemaps (2024). Mapa comum: Natural Earth.",
                     "Layout based on The Topologist's Map of the World, by Tom Comerford (2020), redrawn and corrected. Borders: mledoze/countries (ODbL). Disputed borders: Esri Vector Basemaps (2024). Ordinary map: Natural Earth.",
                     "Disposición basada en The Topologist's Map of the World, de Tom Comerford (2020), redibujada y corregida. Fronteras: mledoze/countries (ODbL). Fronteras disputadas: Esri Vector Basemaps (2024). Mapa común: Natural Earth.",
                     "Disposition d’après The Topologist's Map of the World, de Tom Comerford (2020), redessinée et corrigée. Frontières : mledoze/countries (ODbL). Frontières contestées : Esri Vector Basemaps (2024). Carte ordinaire : Natural Earth.",
                     "Anordnung nach The Topologist's Map of the World von Tom Comerford (2020), neu gezeichnet und korrigiert. Grenzen: mledoze/countries (ODbL). Umstrittene Grenzen: Esri Vector Basemaps (2024). Gewöhnliche Karte: Natural Earth.",
                     "布局基于 Tom Comerford 的 The Topologist's Map of the World（2020），经重绘和修正。边界数据：mledoze/countries（ODbL）。有争议的边界：Esri Vector Basemaps（2024）。普通地图：Natural Earth。",
                     "配置は Tom Comerford「The Topologist's Map of the World」（2020年）に基づき、描き直して修正しました。国境データ：mledoze/countries（ODbL）。係争中の国境：Esri Vector Basemaps（2024年）。通常の地図：Natural Earth。"],
}
_AR = {'titulo': 'خريطة طوبولوجية للعالم', 'intro': 'المهم فقط من يجاور من. الحجم والشكل والمسافة لا تعني شيئًا. مرِّر المؤشر فوق دولة لترى موقعها في الخريطة الأخرى، وانقر لتثبيت الاختيار.', 'controles': 'الإعدادات', 'mostrar': 'إظهار الإعدادات', 'ocultar': 'إخفاء الإعدادات', 'poster': 'تنزيل الملصق (A1)', 'poster_pdf': 'حفظ PDF', 'poster_dica': 'في نافذة الطباعة اختر «حفظ بتنسيق PDF» والهوامش «بلا». يتبع الملصق الشكل والألوان واللغة المختارة في الخريطة.', 'voltar': 'العودة إلى الخريطة', 'erro': 'وجدت خطأ؟', 'metodo': 'المنهجية', 'idioma': 'اللغة', 'formato': 'الشكل', 'cores': 'الألوان', 'buscar': 'ابحث عن دولة', 'f_diagonais': 'مربع بأقطار', 'f_quadrado': 'مربع', 'f_losango': 'معيَّن', 'f_retangulo': 'مستطيل', 'f_circulo': 'دائرة', 'f_circulo_mares': 'دائرة مع البحار والمحيطات', 'f_mares': 'مع البحار والمحيطات', 'ilhas_mares': 'يحيط المحيط الهادئ بكل ما عداه. تقع كل جزيرة داخل بحرها، ولا يُوصَل أي جزء من دولة عبر الماء. لذلك تصبح ألاسكا وأيرلندا الشمالية وأربعة أجزاء أخرى هنا قطعًا مستقلة، وهو ما لا يحدث في الخرائط البرية وحدها. حدود البحار مأخوذة من Natural Earth، مع ضم البحار الصغيرة إلى الكبيرة.', 'costa': 'الساحل: {l}.', 'mar_p': '{n} دول ساحلية: {l}.', 'mar_0': 'لا توجد دولة ساحلية.', 'mar_m': 'يتصل بـ: {l}.', 'p_atlas': 'أطلس', 'p_papel': 'ورق', 'p_noite': 'ليل', 'p_pastel': 'باستيل', 'p_modernista': 'حداثي', 'p_contraste': 'تباين', 'p_cinza': 'رمادي', 'p_areia': 'رمل', 'p_vinho': 'نبيذي', 'p_outono': 'خريف', 'comum': 'خريطة العالم المعتادة', 'projecao': 'الإسقاط', 'pj_equalearth': 'Equal Earth', 'pj_winkel': 'فينكل تريبل', 'pj_robinson': 'روبنسون', 'pj_goode': 'غود المتجانس', 'pj_dymaxion': 'ديماكسيون (فولر)', 'pj_imago': 'إيماغو (على غرار AuthaGraph)', 'pn_equalearth': 'المساحات بنسبها الحقيقية؛ شجعت الجمعية العامة للأمم المتحدة على استخدامه في سبتمبر 2026.', 'pn_winkel': 'حل وسط بين المساحات والزوايا والمسافات؛ معتمد لدى ناشيونال جيوغرافيك منذ 1998.', 'pn_robinson': 'حل وسط رُسم بالعين (1963): لا المساحات ولا الزوايا دقيقة، لكن الأشكال مألوفة.', 'pn_goode': 'مساحات دقيقة؛ تُقطع المحيطات كي تقل تشوهات القارات.', 'pn_dymaxion': 'الكرة الأرضية مفرودة على عشريني الوجوه (باكمينستر فولر): القارات شبه كاملة، والشمال ليس في الأعلى.', 'pn_imago': 'نسخة مفتوحة (كونيمونه، 2017) من AuthaGraph لهاجيمي ناروكاوا: رباعي سطوح مفرود في مستطيل.', 'nenhum': 'لم تُختر أي دولة.', 'sem': 'لا حدود برية.', 'viz1': 'جار واحد: {l}.', 'vizn': '{n} جيران: {l}.', 'peca': 'الجزء: {p}. ', 'sep': '، ', 'asia': 'آسيا', 'europa': 'أوروبا', 'africa': 'أفريقيا', 'americas': 'الأمريكتان', 'oceania': 'أوقيانوسيا', 'fora': 'خارج قائمة الأمم المتحدة', 'caspio': 'بحر قزوين', 'regras': 'تشمل الخريطة الدول الأعضاء في الأمم المتحدة وعددها 193، والفاتيكان وفلسطين (دولتان مراقبتان)، إضافة إلى كوسوفو وتايوان والصحراء الغربية. تظهر أرض الصومال داخل الصومال. الأقاليم المنفصلة عن دولتها تُرسم جزءًا مستقلًا حين تنشئ حدودًا لم تكن لتوجد بدونها، مثل غويانا الفرنسية وكالينينغراد. الجسور والأنفاق لا تُحسب حدودًا.', 'ilhas': 'مواقع الجزر على الحافة تقريبية فقط.', 'dados': 'بعض البيانات', 'continentes': 'القارات', 'sem_dado': 'لا بيانات', 't_disputa': 'حدود متنازع عليها', 't_ponte': 'جسر أو نفق بين دولتين', 't_canal': 'قناة بين بحرين', 'cred_proprio': "رسم أصلي محسوب من شبكة الحدود. الحدود: mledoze/countries (ODbL). الحدود المتنازع عليها: Esri Vector Basemaps (2024). المواقع الأولية والخريطة المعتادة: Natural Earth. الفكرة الأصلية: The Topologist's Map of the World لتوم كومرفورد (2020).", 'cred_circulo': "التوزيع مأخوذ من The Topologist's Map of the World لتوم كومرفورد (2020)، أُعيد رسمه وصُحِّح. الحدود: mledoze/countries (ODbL). الحدود المتنازع عليها: Esri Vector Basemaps (2024). الخريطة المعتادة: Natural Earth."}
_AR.update(desafio="تحدٍّ", d_intro="تختفي الأسماء. انقر على دولة أو بحر واكتب اسمه بأي لغة.", d_pergunta_mar="ما هذا البحر؟", d_mares="البحار والمحيطات: {a} من {t}", d_pergunta="ما هذه الدولة؟", d_responder="أجب",
           d_mostrar="أظهر الإجابة", d_certo="صحيح: {n}.", d_errado="ليست هي. حاول مرة أخرى.", d_outro="لا: {n} في مكان آخر.", d_era="كانت {n}.",
           d_achado="{n}: عُثر عليها من قبل.", d_placar="{a} من {t} دولة", d_erros="أخطاء: {e} · إجابات معروضة: {r}", d_recomeca="ابدأ من جديد",
           d_fim="كل الدول! أحسنت.")
_AR.update(escritos="الأسماء على الخريطة", d_liga="يربط {a} و{b}.", d_nao="لا يُحتسب حدودًا.", d_fonte="المصدر: Esri Vector Basemaps (2024).")
_AR.update(intro_toque="المهم فقط من يجاور من. الحجم والشكل والمسافة لا تعني شيئًا. المس دولة لترى جيرانها وموقعها في الخريطة الأخرى، واستخدم إصبعين لتكبير الخريطة.",
           d_intro_toque="تختفي الأسماء. المس دولة أو بحرًا واكتب اسمه بأي لغة.", volta="الخريطة كاملة", fecha="إغلاق")
_AR.update(pm_lado="الخريطة والعنوان جنبًا إلى جنب", pm_topo="العنوان في الأعلى والخريطة بعرض الصفحة")
for _k, _v in _AR.items():
    if len(_T[_k]) < len(IDIOMAS):
        _T[_k].append(_v)
assert all(len(v) == len(IDIOMAS) for v in _T.values()), [k for k, v in _T.items() if len(v) != len(IDIOMAS)]
TEXTOS = {l: {k: v[i] for k, v in _T.items()} for i, l in enumerate(IDIOMAS)}
