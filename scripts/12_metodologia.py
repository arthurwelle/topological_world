"""Methodology page in seven languages: every choice shown with pieces cut from the real data.

Run after 09 and 14: python scripts/12_metodologia.py
Reads mapa_ligado_diagonais.html, Natural Earth and the border list; writes metodologia.html.
Texts here and in the template are Portuguese; textos_metodologia.json has the other languages.
"""
import html, importlib, json, math, re, sys
import shapely
from shapely.affinity import affine_transform
from shapely.geometry import Polygon, box
sys.path.insert(0, "scripts")
from idiomas import HTML_LANG, IDIOMAS, LUGARES, nomes, quebras
from mares import MARES, NOMES_MARES
from paises import CONT, HACHURADOS, NOMES
P = importlib.import_module("11_pagina_unica")
G = P.G
G.ANGLES, G.CENTRE = [0, -90, -45, 45], True
esc = lambda s: html.escape(s, quote=True)
VIZ, TARGET, LAND = G.neighbours(), G.D["target"], G.geography()
RAW = {c["cca2"]: c for c in json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))}
DRY = {c for c in NOMES if RAW[c]["landlocked"] or c == "XK"}
BODY = P.read("mapa_ligado_diagonais")[1]
PIECES = P.pieces(BODY)
LAKE = Polygon([tuple(map(float, q.split())) for q in re.search(r'class="lago" d="M([^"Z]+)Z', BODY)[1].split("L")])
SEABODY = P.read("mapa_ligado_mares")[1]
SEAPIECES = P.pieces(SEABODY, 218)
SEAS = [(s, P.outline(d)) for _, s, d in P.SEA.findall(SEABODY)]
COAST = json.load(open("dados/processados/mar_vizinhos.json"))
W, H = 400, 280
touch = lambda a, b: frozenset((a, b)) in TARGET
TRANS = {t["pt"]: t for t in json.load(open("scripts/textos_metodologia.json", encoding="utf8"))}
CODE = {n: c for c, n in NOMES.items()}
LANG, N, SHAPES, USED = "pt", NOMES, {}, {}


def use(lang):
    global LANG, N
    LANG, N = lang, nomes(lang)


def _(s):
    """The text in the current language; a country or a detached part is found by its name."""
    if s in CODE:
        return N[CODE[s]]
    if s in LUGARES:
        return LUGARES[s][LANG]
    USED[s] = 1
    return s if LANG == "pt" else TRANS[s][LANG]


def line(x, y, s, size, room, extra=""):
    """One line of text, smaller when the language needs more room."""
    z = min(size, room / P.width(s) * 100)
    return f'<text{extra} x="{x:g}" y="{y:g}" font-size="{z:.3g}">{esc(s)}</text>'


def shared(shapes):
    """The same outline serves every language: kept once, used by reference."""
    return f'<use href="#{SHAPES.setdefault(shapes, f"s{len(SHAPES)}")}"/>'


def svg(body, label, w=W, h=H):
    about = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
    return f'<svg viewBox="0 0 {w} {h}" {about}>{body}</svg>'


# ---------- cuts of the two maps ----------
def cut(items, bounds, focus, label, marks=(), water="", names=True):
    """Draw (code, name, outline) inside bounds (y grows downwards), keeping proportions."""
    x0, y0, x1, y1 = bounds
    k = min(W / (x1 - x0), H / (y1 - y0))
    T = [k, 0, 0, k, W / 2 - k * (x0 + x1) / 2, H / 2 - k * (y0 + y1) / 2]
    view, out, text = box(0, 0, W, H), [f'<rect class="agua" width="{W}" height="{H}"/>'], []
    if water:
        out.append(f'<path class="lago" d="{G.path(affine_transform(water, T).intersection(view))}"/>')
    for c, name, g in items:
        # cut a little outside the view, so that the cut itself shows no line
        g = affine_transform(g, T).intersection(view.buffer(3, join_style=2)).simplify(.4)
        parts = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > .5]
        if not parts:
            continue
        d = "".join(G.path(q) for q in parts)
        out.append(f'<path class="f {"foco" if c in focus else "marp" if c in MARES else G.SLUG[CONT[c]]}" d="{d}"/>')
        if c in HACHURADOS:
            out.append(f'<path class="hach" d="{d}"/>')
        big = max(parts, key=lambda q: q.area).intersection(view.buffer(-4))
        big = max(getattr(big, "geoms", [big]), key=lambda q: q.area)
        f = G.fit(big, name, 24, quebras(name, LANG), P.width) if names and big.area > 250 else None
        if f and f[0] > (7 if c in focus else 10.5):
            z, x, y, a, lines = f
            z *= .94
            y0_ = y - (len(lines) - 1) * .56 * z + .35 * z
            rows = "".join(f'<tspan x="{x:.1f}" y="{y0_ + i * 1.12 * z:.1f}">{esc(l)}</tspan>' for i, l in enumerate(lines))
            text.append(f'<text{" class=" + chr(34) + "claro" + chr(34) if c in MARES else ""} font-size="{z:.1f}"' + (f' transform="rotate({a} {x:.1f} {y:.1f})"' if a else "") + f">{rows}</text>")
    for mx, my, r in marks:
        out.append(f'<circle class="alvo" cx="{k * mx + T[4]:.1f}" cy="{k * my + T[5]:.1f}" r="{r}"/>')
    return svg(shared("".join(out) + f'<rect class="moldura" x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}"/>') + "".join(text), label)


def real(west, south, east, north, focus, marks=(), caspian=False, names=True):
    q = math.cos(math.radians((south + north) / 2))
    flat = lambda g: affine_transform(g, [q, 0, 0, -1, 0, 0])
    area = box(west - 12 / q, south - 12, east + 12 / q, north + 12)
    items = [(c, N[c], flat(g.intersection(area))) for c, g in LAND.items() if c and g.intersects(area)]
    return cut(items, (west * q, -north, east * q, -south), focus, _("Mundo real") + ": " + ", ".join(N[c] for c in focus),
               [(x * q, -y, r) for x, y, r in marks], flat(box(46, 36.3, 55.5, 47.6)) if caspian else "", names)


def piece(c, part=None):
    return next(g for a, b, g in PIECES if a == c and b == part)


def topo(focus, show, pad=60, names=True):
    """show: list of (code, part) that must fit in the cut."""
    x0, y0, x1, y1 = shapely.total_bounds([piece(*s) for s in show])
    items = [(c, LUGARES[part][LANG] if part else N[c], g) for c, part, g in PIECES]
    return cut(items, (x0 - pad, y0 - pad, x1 + pad, y1 + pad), focus, _("No mapa") + ": " + ", ".join(N[c] for c in focus), water=LAKE, names=names)


def case(title, left, right, text, chips=""):
    return (f'<div class="caso"><h3>{_(title)}</h3><div class="par"><div><span>{_("Mundo real")}</span>{left}</div>'
            f'<div><span>{_("No mapa")}</span>{right}</div></div><p>{_(text)}</p>{"<div>" + chips + "</div>" if chips else ""}</div>')


def border(a, b):
    assert touch(a, b), (a, b)
    return f'<span class="chip">{N[a]} – {N[b]}</span>'


def created(c, part):
    """Borders that this piece has and the rest of the country has not."""
    near = lambda g, me: {a for a, _, o in PIECES if a != me and g.distance(o) < .2 and g.buffer(.3).intersection(o.boundary).length > 3}
    rest = set().union(*[near(g, c) for a, b, g in PIECES if a == c and b != part])
    return sorted(near(piece(c, part), c) - rest)


# ---------- small drawings ----------
def sketch(*shapes, w=240, h=150):
    """Shapes: (class, x, y, w, h, text) rectangles, or raw SVG strings."""
    out = [f'<rect class="agua" width="{w}" height="{h}"/>']
    for s in shapes:
        if isinstance(s, str):
            out.append(s)
            continue
        cls, x, y, a, b, t = s
        out.append(f'<rect class="f {cls}" x="{x}" y="{y}" width="{a}" height="{b}"/>')
        if t:
            out.append(line(x + a / 2, y + b / 2 + 5, _(t) if len(t) > 1 else t, 15, a - 8))
    return svg("".join(out) + f'<rect class="moldura" x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}"/>', "", w, h)


item = lambda draw, title, text: f"<div>{draw}<p><b>{_(title)}</b> {_(text)}</p></div>"
fig = lambda draw, text: f"<figure>{draw}<figcaption>{text if text.startswith('<') else _(text)}</figcaption></figure>"


def idea():
    south = [c for c in NOMES if CONT[c] == "Américas" and LAND[c].centroid.y < 12 and -82 < LAND[c].centroid.x < -34 and VIZ[c] and c != "PA"]
    west, low, east, high = -84, -56, -33, 13.5
    q = math.cos(math.radians((low + high) / 2))
    k = min(W / ((east - west) * q), H / (high - low))
    at = {}
    for c in south:
        g = max(getattr(LAND[c], "geoms", [LAND[c]]), key=lambda s: s.area)
        o = {"CL": shapely.Point(-71.5, -35), "AR": shapely.Point(-65, -36), "BR": shapely.Point(-51, -11), "GY": shapely.Point(-60, 6.5), "SR": shapely.Point(-53, 4.5)}.get(c, g.representative_point())
        at[c] = (W / 2 + k * q * (o.x - (west + east) / 2), H / 2 - k * (o.y - (low + high) / 2))
    net = "".join(f'<path class="seta" d="M{at[a][0]:.1f} {at[a][1]:.1f}L{at[b][0]:.1f} {at[b][1]:.1f}"/>'
                  for a in south for b in south if a < b and touch(a, b))
    net += "".join(f'<circle class="f americas" cx="{x:.1f}" cy="{y:.1f}" r="10"/><text x="{x:.1f}" y="{y + 3.5:.1f}" font-size="10">{c}</text>' for c, (x, y) in at.items())
    n = sum(touch(a, b) for a in south for b in south if a < b)
    assert (len(south), n) == (12, 23)
    frame = f'<rect class="moldura" x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}"/>'
    return (fig(real(west, low, east, high, set()), "O mundo real: América do Sul.")
            + fig(svg(shared(net + frame), ""), "A rede: 12 países e 23 fronteiras entre eles. A Guiana Francesa entra depois, como peça da França.")
            + fig(topo(set(), [(c, None) for c in south], 14), "O mapa topológico: outra forma, as mesmas fronteiras."))


def extras():
    C = lambda t, c, part, left, show, text, pad=50: case(
        t, left, topo({c} | ({"NL"} if part == "Saint-Martin" else {"DK"} if part == "Ilha Hans" else set()), [(c, part)] + show, pad), text, "".join(border(c, b) for b in created(c, part)))
    out = [
        C("Kaliningrado, Rússia", "RU", "Kaliningrado", real(13, 51.5, 33, 60, {"RU"}), [("PL", None), ("LT", None)],
          "Sem a peça, a Rússia não tocaria a Polônia nem a Lituânia."),
        C("Cabinda, Angola", "AO", "Cabinda", real(9, -11, 20, -1, {"AO"}), [("CG", None)],
          "Separa a República do Congo da República Democrática do Congo no litoral. Cabinda toca os dois."),
        C("Nakhchivan, Azerbaijão", "AZ", "Nakhchivan", real(42.5, 37.8, 50.5, 42.2, {"AZ"}), [("AM", None), ("AZ", None)],
          "A Armênia corta o Azerbaijão em dois. O pedaço menor tem uma fronteira curta com a Turquia."),
        C("Guiana Francesa, França", "FR", "Guiana Francesa", real(-64, -6, -45, 8, {"FR"}), [("BR", None), ("SR", None)],
          "É parte da França, não uma colônia. Por isso a França faz fronteira com o Brasil."),
        C("Gaza, Palestina", "PS", "Gaza", real(32.8, 29.3, 37.2, 33.4, {"PS"}), [("EG", None), ("IL", None), ("PS", None)],
          "A Cisjordânia toca Israel e Jordânia. Gaza dá à Palestina a fronteira com o Egito e o mar."),
        C("Trácia Oriental, Turquia", "TR", "Trácia Oriental", real(22, 37, 33, 44, {"TR"}), [("BG", None), ("GR", None)],
          "O lado europeu da Turquia fica do outro lado do Bósforo. Separá-lo também liga o mar Negro ao Mediterrâneo."),
        C("Dubrovnik, Croácia", "HR", "Dubrovnik", real(13.2, 41.8, 20.5, 46.6, {"HR"}), [("BA", None), ("ME", None)],
          "A Bósnia e Herzegovina chega ao mar por uma faixa estreita que corta a Croácia. Sem a divisão, a Bósnia perderia o litoral."),
        C("Ceuta e Melilla, Espanha", "ES", "Ceuta e Melilla", real(-10, 32.5, 1, 39.5, {"ES"}, [(-5.32, 35.89, 9), (-2.94, 35.29, 9)]), [("MA", None)],
          "Duas cidades espanholas na costa africana, reunidas numa peça só."),
        C("Gibraltar, Reino Unido", "GB", "Gibraltar", real(-8.5, 35, -1.5, 39.5, {"GB"}, [(-5.35, 36.14, 10)]), [("ES", None)],
          "Território britânico ligado à Espanha por pouco mais de um quilômetro."),
        C("Dhekelia, Reino Unido", "GB", "Dhekelia", real(31.8, 34.2, 35, 36, {"GB"}, [(33.75, 35, 12)]), [("CY", None)],
          "Base militar sob soberania britânica na ilha de Chipre. A outra base, Akrotiri, não cria fronteira nova.", 30),
        C("Saint-Martin, França e Países Baixos", "FR", "Saint-Martin", real(-66, 15.5, -59.5, 20, {"FR", "NL"}, [(-63.06, 18.07, 12)]), [("NL", "Sint Maarten")],
          "Uma ilha do Caribe dividida em duas. É o único lugar onde França e Países Baixos se tocam. São duas peças.", 30),
        C("Ilha Hans, Canadá e Dinamarca", "CA", "Ilha Hans", real(-82, 76, -52, 83, {"CA", "DK"}, [(-66.46, 80.83, 12)]), [("DK", "Ilha Hans")],
          "Uma rocha entre o Canadá e a Groenlândia, dividida por acordo em 2022. São duas peças.", 30),
    ]
    assert sum(b is not None for _, b, _ in PIECES) == 14
    return "".join(out)


def contested():
    return "".join([
        case("Saara Ocidental", real(-18.5, 19, -1, 34, {"EH"}), topo({"EH"}, [("EH", None), ("MA", None), ("MR", None)], 40),
             "A ONU o lista como território não autônomo. Marrocos controla a maior parte. Como aparece separado, Marrocos não toca a Mauritânia."),
        case("Kosovo", real(18.3, 41, 23.3, 44.6, {"XK"}), topo({"XK"}, [("XK", None), ("AL", None), ("RS", None)], 30),
             "Reconhecido por parte dos membros da ONU. Como aparece separado, a Sérvia não toca a Albânia."),
        case("Palestina", real(32.8, 29.3, 37.2, 33.4, {"PS"}), topo({"PS"}, [("PS", None), ("PS", "Gaza"), ("IL", None), ("JO", None)], 30),
             "É observadora na ONU, por isso entra como país, sem hachura. São duas peças: Cisjordânia e Gaza."),
        case("Somalilândia", real(40, -2, 52, 13, {"SO"}, [(46.2, 9.7, 24)]), topo({"SO"}, [("SO", None), ("DJ", None), ("ET", None), ("KE", None)], 30),
             "Governa a si mesma desde 1991, mas não está na lista da ONU. Fica dentro da Somália. O círculo marca a região."),
    ])


def table():
    pair = lambda x: " – ".join(map(_, x.split(" – ")))
    plus = lambda *v: "".join(f'<span class="chip mais">+ {pair(x)}</span>' for x in v)
    minus = lambda *v: "".join(f'<span class="chip menos">− {pair(x)}</span>' for x in v)
    cut_ = lambda c: minus(*[f"{NOMES[c]} – {NOMES[b]}" for b in sorted(VIZ[c], key=G.alfa)])
    # facts the table relies on
    assert VIZ["XK"] and not touch("AL", "RS") and touch("ME", "RS") and touch("MK", "RS")
    assert not touch("MA", "MR") and touch("DZ", "MA") and touch("EG", "IL") and touch("IL", "JO") and touch("DJ", "SO") and touch("ET", "SO")
    assert touch("RU", "UA") and touch("GE", "RU") and touch("MD", "UA") and touch("IL", "SY") and touch("CN", "PK") and not touch("AF", "IN")
    assert not any("BO" in v["c"] for v in COAST.values())          # Bolivia has no coast
    assert touch("EG", "SD") and not touch("CU", "US") and not VIZ["TW"] and touch("CN", "IN")
    rows = [
        ("Kosovo", "Separado, com hachura", "Parte da Sérvia", cut_("XK") + plus("Albânia – Sérvia")),
        ("Saara Ocidental", "Separado, com hachura", "Parte de Marrocos", cut_("EH") + plus("Marrocos – Mauritânia")),
        ("Taiwan", "Separado, com hachura, entre as ilhas", "Parte da China", _("Nada. É uma ilha sem fronteira de terra.")),
        ("Palestina", "País, em duas peças", "Fora do mapa", cut_("PS")),
        ("Somalilândia", "Dentro da Somália", "País separado", plus("Somalilândia – Somália", "Somalilândia – Etiópia", "Somalilândia – Djibuti") + minus("Somália – Djibuti")),
        ("Abecásia e Ossétia do Sul", "Dentro da Geórgia", "Países separados", plus("Abecásia – Geórgia", "Abecásia – Rússia", "Ossétia do Sul – Geórgia", "Ossétia do Sul – Rússia")),
        ("Transnístria", "Dentro da Moldávia", "País separado", plus("Transnístria – Moldávia", "Transnístria – Ucrânia")),
        ("Chipre do Norte", "Dentro de Chipre", "País separado", plus("Chipre do Norte – Chipre", "Chipre do Norte – Reino Unido")),
        ("Crimeia e leste da Ucrânia", "Dentro da Ucrânia", "Parte da Rússia", _("Nada. Rússia e Ucrânia já se tocam.")),
        ("Colinas de Golã", "Não aparecem", "Síria ou Israel", _("Nada. Os dois já se tocam.")),
        ("Caxemira", "Linha de controle", "Toda da Índia", plus("Índia – Afeganistão") + minus("Paquistão – China")),
        ("Arunachal Pradesh e Aksai Chin", "Não aparecem", "Índia ou China", _("Nada. Os dois já se tocam.")),
        ("Triângulo de Hala’ib e Bir Tawil", "Não aparecem", "Egito ou Sudão", _("Nada. Os dois já se tocam.")),
        ("Baía de Guantánamo", "Dentro de Cuba", "Contar a base como território dos Estados Unidos", plus("Cuba – Estados Unidos")),
        ("Saída da Bolívia para o mar", "Sem litoral", "Corredor até o Pacífico", plus("Bolívia – Oceano Pacífico")),
    ]
    return "".join(f'<tr><th scope="row">{_(a)}</th><td>{_(b)}</td><td>{_(c)}</td><td>{d}</td></tr>' for a, b, c, d in rows)


def dashed():
    """The disputed borders drawn dashed, from the Esri table (scripts/20_disputas.py)."""
    pairs = sorted(P.DISPUTAS)
    assert len(pairs) == 29 and all(p in TARGET for p in pairs)
    wiki = json.load(open("dados/processados/disputas_wiki.json", encoding="utf8"))
    names = sorted((" – ".join(sorted((N[a], N[b]))), " ".join(sorted((a, b)))) for a, b in pairs)
    assert {k for _, k in names} == set(wiki)
    draw = sketch(("asia", 20, 30, 100, 90, "Índia"), ("asia", 120, 30, 100, 90, "China"),
                  '<path class="apaga" d="M120 31.5V118.5"/><path class="tracejado" d="M120 30V120"/>')
    return fig(draw, "Índia e China: a fronteira disputada fica tracejada. Cada lado cobre o traço sólido com a sua cor.") + \
        "<div>" + "".join(f'<a class="chip" href="{esc(wiki[k].get(LANG, wiki[k]["en"]))}" target="_blank" rel="noopener">{n}</a>'
                          for n, k in names) + "</div>"


def water():
    a = case("Cáspio: lago", real(43, 35, 60, 49, set(), caspian=True), topo(set(), [("KZ", None), ("IR", None), ("AZ", None), ("TM", None)], 10),
             "Tem cor própria, porque não se liga ao oceano. Cinco países chegam à margem: Azerbaijão, Irã, Cazaquistão, Rússia e Turcomenistão. Estar na margem não dá litoral.")
    b = case("Mar Negro: mar", real(24, 37, 43, 47.5, {"TR"}), topo({"TR"}, [("TR", None), ("TR", "Trácia Oriental"), ("UA", None), ("GE", None)], 10),
             "Liga-se ao Mediterrâneo pelo Bósforo, que corta a Turquia em duas peças. Romênia, Bulgária, Ucrânia e Geórgia têm litoral de verdade.")
    return a + b


def seas():
    """Crop of the version with seas, from the Mediterranean to the Black Sea."""
    facts = (len(MARES), sum(len(v["c"]) for v in COAST.values()), sum(len(v["m"]) for v in COAST.values()) // 2)
    assert facts == (24, 236, 35), facts
    most = {c: sum(c in v["c"] for v in COAST.values()) for c in NOMES}
    assert most["RU"] == 7 == max(most.values()) and sorted(most.values())[-2] < 7 and not COAST["o_aus"]["c"]
    assert COAST["m_neg"]["m"] == ["m_ege"] and {"m_adr", "m_ege"} <= set(COAST["m_med"]["m"])
    # network of five seas: in the drawing the Mediterranean is a long strip, so a diagram says it better
    at = {"o_atl": (70, 200), "m_med": (200, 200), "m_adr": (150, 80), "m_ege": (290, 110), "m_neg": (330, 40)}
    edges = [(a, b) for a in at for b in at if a < b and b in COAST[a]["m"]]
    assert sorted(edges) == sorted([("m_med", "o_atl"), ("m_adr", "m_med"), ("m_ege", "m_med"), ("m_ege", "m_neg")]), edges
    net = "".join(f'<path class="seta" d="M{at[a][0]} {at[a][1]}L{at[b][0]} {at[b][1]}"/>' for a, b in edges)
    for k, (x, y) in at.items():
        net += f'<rect class="f marp" x="{x - 58}" y="{y - 17}" width="116" height="34" rx="17"/>' + line(x, y + 5, NOMES_MARES[k][LANG], 13, 104, ' class="claro"')
    net += '<rect class="moldura" x=".75" y=".75" width="398.5" height="278.5"/>'
    return case("Do Mediterrâneo ao mar Negro", real(-8, 29, 43, 47.5, set()), svg(net, ""),
                "O Adriático e o Egeu tocam o Mediterrâneo. O mar Negro só toca o Egeu, pelos estreitos da Turquia.")


def double():
    def net(c):
        near = sorted(VIZ[c], key=G.alfa)
        assert c in DRY and all(n in DRY for n in near)
        step, out = W / len(near), []
        for i, n in enumerate(near):
            x = step * (i + .5)
            out.append(f'<path class="seta" d="M{W / 2} 60L{x:.0f} 160"/><rect class="f {G.SLUG[CONT[n]]}" x="{x - min(step, 130) / 2 + 3:.0f}" y="145" width="{min(step, 130) - 6:.0f}" height="34"/>'
                       + line(round(x), 166, N[n], 10, min(step, 130) - 12))
            out.append(f'<path class="seta" stroke-dasharray="4 4" d="M{x:.0f} 179V226"/>')
        out.append(f'<rect class="f foco" x="{W / 2 - 62}" y="26" width="124" height="38"/>' + line(W / 2, 50, N[c], 15, 112))
        out.append(f'<path class="seta" d="M0 228H{W}"/>' + line(W / 2, 252, _("outros países, depois o mar"), 14, 380, ' class="claro"'))
        return svg("".join(out), N[c])
    two = [c for c in DRY if VIZ[c] and all(n in DRY for n in VIZ[c])]
    assert set(two) == {"LI", "UZ"}
    return "".join(f'<div class="caso">{net(c)}</div>' for c in ("UZ", "LI"))


def touching():
    assert touch("BW", "ZM") and not touch("NA", "ZW") and touch("CD", "TZ")
    return "".join([
        item(sketch(("asia", 30, 30, 90, 90, "A"), ("africa", 120, 30, 90, 90, "B")),
             "Linha: conta.", "Mesmo curta. Botsuana e Zâmbia dividem cerca de 150 metros em Kazungula."),
        item(sketch(("asia", 40, 15, 80, 60, "A"), ("africa", 120, 75, 80, 60, "B"), '<circle class="alvo" cx="120" cy="75" r="13"/>'),
             "Canto: não conta.", "Namíbia e Zimbábue quase se encontram no mesmo lugar, mas não têm fronteira."),
        item(sketch(("asia", 25, 25, 95, 100, ""), ("africa", 120, 25, 95, 100, ""), '<ellipse class="f lago" cx="120" cy="75" rx="42" ry="50"/><path class="f" d="M120 25V125"/><text x="51" y="80" font-size="15">A</text><text x="190" y="80" font-size="15">B</text>'),
             "Rio ou lago: conta.", "Se os países dividiram a água. A fronteira entre a República Democrática do Congo e a Tanzânia corre toda no lago Tanganica."),
        item(sketch(("asia", 20, 35, 70, 80, "A"), ("africa", 150, 35, 70, 80, "B"), '<path class="seta" d="M90 70H150M90 80H150"/>'),
             "Ponte ou túnel: não conta.", "França e Reino Unido, Suécia e Dinamarca, Arábia Saudita e Bahrein, Malásia e Singapura."),
    ])


def left_out():
    return "".join([
        item(sketch(("asia", 15, 35, 70, 80, "A"), ("africa", 155, 35, 70, 80, "B"), '<path class="seta" stroke-dasharray="5 5" d="M120 10V140"/>'),
             "Fronteiras no mar.", "Quase todo país costeiro teria novos vizinhos. Seria outro mapa."),
        item(sketch(("vazio", 20, 85, 200, 45, ""), line(120, 113, _("Antártida"), 15, 190, ' class="claro"')),
             "Antártida.", "Não é país, e as reivindicações estão suspensas por tratado."),
        item(sketch(("asia", 50, 20, 140, 110, "A"), ("vazio", 150, 90, 40, 40, "")),
             "Territórios sem fronteira nova.", "Hong Kong e Macau só tocam a China. Porto Rico e Bermudas estão cercados de mar. Da Groenlândia, só entra a Ilha Hans."),
        item(sketch(("asia", 50, 20, 140, 110, "A"), '<rect class="f" x="60" y="30" width="46" height="34" fill="none" stroke-dasharray="5 4"/>'),
             "Estados de fato fora da ONU.", "Abecásia, Ossétia do Sul, Transnístria, Chipre do Norte e Somalilândia ficam dentro do país que os reivindica."),
        item(sketch(("asia", 40, 30, 160, 90, "A"), '<path class="seta" d="M150 30V120"/>'),
             "Canais artificiais.", "Suez e Panamá não cortam o Egito nem o Panamá em dois. Nas versões com mares, aparecem como linha pontilhada azul."),
        item(sketch(("asia", 50, 20, 140, 110, "A"), '<circle class="alvo" cx="165" cy="105" r="9"/>'),
             "Bases alugadas e embaixadas.", "Guantánamo continua sendo Cuba. Dhekelia entra porque o Reino Unido tem a soberania, não um aluguel."),
        item(sketch(("asia", 20, 25, 100, 100, "A"), ("africa", 120, 25, 100, 100, "B"), ("africa", 88, 40, 14, 12, ""), ("africa", 92, 96, 12, 14, ""), ("asia", 138, 52, 12, 12, "")),
             "Retalhos na fronteira.", "Baarle, entre Bélgica e Países Baixos, tem mais de vinte. Nenhum cria vizinho novo."),
        item(sketch(("asia", 25, 20, 90, 110, "A"), ("africa", 115, 20, 100, 85, "B"), ("europa", 115, 105, 100, 25, "C")),
             "Comprimento.", "Uma fronteira de 150 metros vale o mesmo que uma de 7 mil quilômetros."),
    ])


def kinds():
    return (fig(sketch(("asia", 40, 15, 160, 120, ""), ("foco", 95, 50, 50, 45, "B"), '<text x="66" y="40" font-size="15">A</text>'),
                "<b>" + _("Enclave.") + "</b> " + _("B está todo dentro de A. Lesoto, San Marino e Vaticano."))
            + fig(sketch(("asia", 60, 15, 160, 120, "A"), ("foco", 60, 55, 48, 40, "B")),
                  "<b>" + _("Quase enclave.") + "</b> " + _("B tem um vizinho só, mas chega ao mar. Gâmbia, Mônaco e Brunei ficam na borda do vizinho."))
            + fig(sketch(("foco", 20, 25, 80, 100, "B"), ("asia", 100, 25, 80, 100, "A"), ("foco", 180, 55, 40, 40, "b")),
                  "<b>" + _("Exclave.") + "</b> " + _("O pedaço b pertence a B, mas há outro país no caminho. É o caso de Kaliningrado.")))


def checks():
    """The list of borders against its sources and against the drawings."""
    box_ = lambda x, y, w, big, small: (f'<rect class="f oceania" x="{x}" y="{y}" width="{w}" height="76"/><text x="{x + w / 2}" y="{y + 33}" font-size="22" font-weight="700">{big}</text>'
                                        f'' + line(x + w / 2, y + 58, _(small), 13, w - 12))
    arrow = lambda d, dash="": f'<path class="seta"{dash} d="{d}"/>'
    note = lambda x, y, t, w: line(x, y, _(t), 13, w, ' class="claro"')
    out = [arrow("M190 72H300"), arrow("M190 198H245V90H300"), arrow("M520 72H600"), arrow("M520 90H560V198H600"),
           box_(10, 34, 180, "322", "base mledoze, nas regras"), box_(10, 160, 180, "+ 2", "acrescentadas por nós"),
           f'<rect class="f foco" x="300" y="24" width="220" height="96"/><text x="410" y="66" font-size="32" font-weight="700">324</text>' + line(410, 96, _("lista de fronteiras"), 14, 200),
           box_(600, 34, 190, "324 / 324", "em cada um dos 7 desenhos"), box_(600, 160, 190, "319 / 324", "no mapa comum"),
           arrow("M410 120V160", ' stroke-dasharray="4 4"'), box_(300, 160, 220, _("2ª base"), "geodatasource"),
           note(410, 262, "Só difere no Kosovo, que ela não separa.", 270), note(685, 262, "Nenhuma a mais. As 5 que faltam", 225), note(685, 280, "são pequenas demais para a escala.", 225)]
    return '<div class="rolagem"><div style="min-width:640px">' + svg("".join(out), "", 800, 296) + "</div></div>"


def compare():
    rows = [("Kosovo", "Separado", "Separado", "Separado, com hachura"),
            ("Taiwan e Saara Ocidental", "Separados", "Não aparecem", "Separados, com hachura"),
            ("Somalilândia", "Separada", "Não aparece", "Dentro da Somália"),
            ("Antártida", "Não aparece", "Aparece", "Não aparece"),
            ("Pedaços separados", "Só a Guiana Francesa", "Quase os mesmos que aqui", "14 peças"),
            ("Saída da Bósnia para o mar", "Não separa Dubrovnik", "Separa Dubrovnik", "Separa Dubrovnik"),
            ("Mar Negro", "Fechado", "Fechado", "Ligado ao Mediterrâneo"),
            ("Cáspio", "Igual ao mar", "Igual ao mar", "Lago, com cor própria"),
            ("Pontes e túneis", "Contam", "Não contam", "Não contam")]
    return "".join(f'<tr><th scope="row">{_(r[0])}</th>' + "".join(f"<td>{_(x)}</td>" for x in r[1:]) + "</tr>" for r in rows)


def comments():
    assert not touch("CF", "GA") and not touch("CN", "KR") and "BA" not in DRY
    rows = [("A República Centro-Africana não toca o Gabão.", "Na disposição em retângulos, um país largo alcança um vizinho a mais.", "Não se tocam. O programa acusa fronteira sobrando."),
            ("O canto da Coreia do Sul encosta na China.", "Retângulos alinhados se encontram nos cantos.", "Não se tocam. A Coreia do Sul só toca a do Norte."),
            ("O Uzbequistão deixou de ser duplamente sem litoral.", "O Cáspio foi desenhado como mar.", "Continua sendo, porque o Cáspio é lago."),
            ("O mar Negro não é um lago.", "A Turquia em bloco único fecha a passagem.", "Aberto pelo Bósforo, com a Trácia separada."),
            ("Por que há três retângulos para Croácia e Bósnia?", "A Bósnia precisa chegar ao mar.", "Mesma solução, com a peça identificada como Dubrovnik."),
            ("Por que dividir o Reino Unido e não a Indonésia?", "Só se divide quando um bloco único não resolve.", "Mesma regra, explicada acima.")]
    return "".join(f'<tr><th scope="row" style="font-weight:400">{_(a)}</th><td>{_(b)}</td><td>{_(c)}</td></tr>' for a, b, c in rows)


def main():
    pal = json.load(open("scripts/paletas.json", encoding="utf8"))
    css = [":root{" + ";".join(f"--{v}:{pal['modernista'][v]}" for v in P.COLORS) + "}"] + [f".p-{k}{{" + ";".join(f"--{v}:{p[v]}" for v in P.COLORS) + "}" for k, p in pal.items()]
    outside = [c for c in RAW if c not in NOMES]
    assert (len(NOMES), len(PIECES), len(TARGET), len(outside)) == (198, 212, 324, 52)
    members = sorted((c for c in NOMES if c not in HACHURADOS | {"VA", "PS"}), key=lambda c: (list(G.SLUG).index(CONT[c]), c))
    assert len(members) == 193
    dots = lambda cs: "".join(f'<i class="{G.SLUG[CONT[c]]}"></i>' for c in cs)
    page = open("scripts/modelo_metodologia.html", encoding="utf8").read()
    head, rest = page.split("<!--ARTIGO-->")
    article, foot = rest.split("<!--/ARTIGO-->")
    body = []
    for lang in IDIOMAS:
        use(lang)
        t = re.sub(r"\[\[(.*?)\]\]", lambda m: _(m[1]), article, flags=re.S)
        t = re.sub(r'(id="|href="#)([a-z]+)"', rf'\1\2-{lang}"', t)
        for k, v in {
                "IDEIA": idea(),
                "P193": dots(members), "P2": dots(["VA", "PS"]), "P52": '<i class="vazio"></i>' * 52, "CASOS": extras(),
                "MALASIA": case("Malásia", real(96, -11, 152, 20, {"MY"}), topo({"MY"}, [("TH", None), ("MY", None), ("BN", None), ("ID", None), ("PG", None), ("TL", None)], 12),
                                "Península e Bornéu viram um bloco só.", border("MY", "TH") + border("MY", "ID") + border("MY", "BN")),
                "TIPOS": kinds(),
                "ENCLAVES": case("Lesoto", real(20, -35, 34, -25, {"LS"}), topo({"LS"}, [("ZA", None)], 25), "Cercado pela África do Sul.")
                + case("San Marino e Vaticano", real(7, 40, 17, 47, {"SM", "VA"}, [(12.46, 43.94, 12), (12.45, 41.9, 12)]), topo({"SM", "VA"}, [("IT", None)], 12), "Os dois dentro da Itália."),
                "DISPUTAS": contested(), "TABELA": table(), "TRACEJADAS": dashed(), "AGUA": water(), "DUPLO": double(), "MARES": seas(), "ENCOSTAR": touching(), "FORA": left_out(),
                "CONFERE": checks(), "COMPARA": compare(), "COMENTARIOS": comments()}.items():
            assert t.count(f"%{k}%") == 1, k
            t = t.replace(f"%{k}%", v)
        body.append(f'<article lang="{HTML_LANG.get(lang, lang)}" data-l="{lang}"{"" if lang == "pt" else " hidden"}>{t}</article>')
    for k, v in {"PALETAS": "\n".join(css) + "\n.vazio{fill:none}", "NOMESPALETAS": json.dumps(list(pal)),
                 "FORMAS": "".join(f'<g id="{i}">{x}</g>' for x, i in SHAPES.items()),
                 "IDIOMAS": "".join(f'<option value="{k}" lang="{HTML_LANG.get(k, k)}">{v}</option>' for k, v in IDIOMAS.items()),
                 "TITULOS": json.dumps({k: TRANS["Metodologia do mapa topológico"][k] for k in IDIOMAS}, ensure_ascii=False)}.items():
        assert (head + foot).count(f"%{k}%") == 1, k
        head, foot = head.replace(f"%{k}%", v), foot.replace(f"%{k}%", v)
    t = head + "".join(body) + foot
    assert not re.search(r"%[A-Z][A-Z0-9_]{3,}%|\[\[", t)
    print("textos sem uso", [x for x in TRANS if x not in USED and x != "Metodologia do mapa topológico"])
    open("metodologia.html", "w", encoding="utf8").write(t)
    print("metodologia.html", round(len(t.encode()) / 1024), "KB")


if __name__ == "__main__":
    main()
