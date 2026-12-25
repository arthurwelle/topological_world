"""One page with every version of the map, and a side bar to choose shape, palette and language.

Run after 04, 09 and 14: python scripts/11_pagina_unica.py
Reads mapa_ligado*.html, scripts/{modelo_unico.html,paletas.json,idiomas.py}; writes mapa_topologico.html.
Names are placed again for every language, since their lengths differ.
"""
import csv, html, importlib, itertools, json, multiprocessing, re, sys, urllib.parse
import shapely.affinity
from shapely import make_valid
import math
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import collections
sys.path.insert(0, "scripts")
from idiomas import APELIDOS, HTML_LANG, ILHAS_NOMES, IDIOMAS, LIGACOES, LUGARES, RTL, TEXTOS, nomes, quebras
from mares import NOMES_MARES
from paises import CONT, HACHURADOS, NOMES
G = importlib.import_module("04_gera_saida")
# key, page, angles allowed for names, icon drawn in a 20 x 20 box
FORMS = [
    ("circulo", "mapa_ligado", list(range(-90, 90, 15)), "M10 1.5A8.5 8.5 0 1 0 10 18.5A8.5 8.5 0 1 0 10 1.5ZM2 10Q8 6 10 10T18 10"),
    ("diagonais", "mapa_ligado_diagonais", [0, -90, -45, 45], "M2 2H18V18H2ZM2 10H8L18 2M8 10L13 18"),
    ("mares", "mapa_ligado_mares", [0, -90, -45, 45], "M1 1H19V19H1ZM4 5H9L12 8V14H7L4 11ZM12 8H16V16H12"),
    ("circulo_mares", "mapa_ligado_mares_curvas", list(range(-90, 90, 15)), "M10 1.5A8.5 8.5 0 1 0 10 18.5A8.5 8.5 0 1 0 10 1.5ZM4 8Q7 5 10 8Q12 11 16 9M8 8Q8 13 6 15M12 9.5Q14 13 13 16"),
    ("losango", "mapa_ligado_losango", [0, -45, 45], "M10 1L19 10L10 19L1 10ZM5.5 5.5L14.5 14.5M10 10L5.5 14.5"),
    ("quadrado", "mapa_ligado_quadrado", [0, -90], "M2 2H18V18H2ZM2 9H18M10 9V18"),
    ("retangulo", "mapa_ligado_retangulo", [0, -90], "M1 4H19V16H1ZM1 10H19M8 4V10M13 10V16"),
]
DEFAULT = "diagonais"
SITE = ("diagonais", "mares", "circulo_mares")     # the shapes offered on the page and the poster; the others stay as files
SEAS = ("mares", "circulo_mares")          # versions where the seas are pieces
# islands shared by two countries: their name crosses the border, smaller than the countries'
ON_LINE = {"Ilha Hans", "Ilha de São Martinho"}      # islands whose name lies on the border, in the line's inverse colour
ON_LINE_SIZE = {"Ilha de São Martinho": .8}   # a little smaller than the room allows
# how far the name may go past the island, over the sea, and its largest size in the larger country name
ON_LINE_OUT = {("circulo_mares", "Ilha Hans"): (7, 1.25)}
ILHAS = [("Ilha Hans", {"Ilha Hans"}, {"Ilha Hans", "Groenlândia"}),
         ("Ilha de São Martinho", {"Saint-Martin"}, {"Sint Maarten"})]
# where in a piece its name goes, as shares of the piece's box (x0, y0, x1, y1): on the circle with seas
# Russia's name sits on its wide western arm, not at the top of the map
NAME_AREA = {("circulo_mares", "RU"): (0, 0, .42, 1)}
# words left out of initials
STOP = {"e", "de", "do", "da", "dos", "das", "and", "the", "of", "y", "del", "la", "las", "los", "el",
        "et", "du", "des", "le", "les", "und", "der", "die", "das"}


def sigla(name, lang):
    """Initials of a name in the map's language (São Vicente e Granadinas: SVG, Reino Unido: RU);
    None for one word, and in Chinese, Japanese and Arabic, whose names are short or have no initials."""
    if lang in ("zh", "ja", "ar"):
        return None
    words = [re.sub(r"^[dl][’']", "", w) for w in re.split(r"[\s\-‑]+", name)]
    words = [w for w in words if w and w.lower() not in STOP]
    return "".join(w[0].upper() for w in words) if len(words) >= 2 else None


COLORS = ["mar", "texto", "linha", "tinta", "asia", "europa", "africa", "americas", "oceania", "lago", "marca"]
PIECE = re.compile(r'(<g class="pais \w+" data-c="(..)") data-n="([^"]+)"><title>[^<]*</title>(<path d="([^"]+)"[^>]*/>)?')
# borders drawn dashed in the Esri Vector Basemaps (scripts/20_disputas.py)
DISPUTAS = {frozenset((r["pais_a"], r["pais_b"])) for r in csv.DictReader(open("dados/processados/disputas_esri.csv", encoding="utf8"))
            if r["usada"] == "sim"}


def width(s):
    """Text width at size 100; Chinese and Japanese characters are one em wide."""
    return sum(100 if ord(ch) > 0x2E7F else G.FONT.getlength(ch) for ch in s) if max(map(ord, s)) > 0x2E7F else G.FONT.getlength(s)


def place(name):
    """Key in LUGARES of a detached part, None for a country's main piece."""
    if name in NOMES.values():
        return None
    return next(k for k in LUGARES if name.startswith(k + " ("))


SEA = re.compile(r'(<g class="mar \w+" data-m="(\w+)">)<title>[^<]*</title><path d="([^"]+)"/>')


def outline(d):
    rings = [[tuple(map(float, p.split())) for p in r.rstrip("Z").split("L")] for r in d.split("M")[1:]]
    return Polygon(rings[0], [r for r in rings[1:] if len(set(r)) >= 3])   # a hole rounded to a point is dropped


def read(page):
    src = open(f"{page}.html", encoding="utf8").read()
    vb, body = re.search(r'<svg id="topo" viewBox="([^"]+)"[^>]*>(.*?)</svg>', src, re.S).groups()
    world = re.search(r'<svg id="mundo" viewBox="([^"]+)"[^>]*>(.*?)</svg>', src, re.S).groups()
    defs = re.match(r"<defs>.*?</defs>", body, re.S).group()
    return vb, disputed(body[len(defs):body.index('<g class="nomes">')], page), defs, world


def d_of(g):
    """SVG path of a polygon or line, rounded to a tenth."""
    out = ""
    for q in getattr(g, "geoms", [g]):
        rings = [q.exterior, *q.interiors] if q.geom_type == "Polygon" else [q]
        for r in rings:
            pts = list(r.coords)[:-1] if q.geom_type == "Polygon" else list(r.coords)
            out += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if q.geom_type == "Polygon" else "")
    return out


def disputed(body, page, band=1.5):
    """Dashed line on every disputed border.  Each side hides its solid stroke there: a strip of
    its own colour over its half, and a clip that keeps its stroke off the neighbour's half."""
    found = []
    for m in PIECE.finditer(body):
        g = outline(m[5])
        found.append((m, m[2], g if g.is_valid else make_valid(g)))
    lines = collections.defaultdict(list)
    out = []
    for (m1, c1, a), (m2, c2, b) in itertools.combinations(found, 2):
        if frozenset((c1, c2)) not in DISPUTAS or a.distance(b) > .5:
            continue
        shared = shapely.line_merge(shapely.intersection(a.boundary, b.buffer(.4)))
        parts = [q for q in getattr(shared, "geoms", [shared]) if q.geom_type == "LineString" and q.length > 1]
        if parts:
            line = shapely.MultiLineString(parts)
            lines[m1.start()].append(line); lines[m2.start()].append(line)
            out.append(f'<path class="disputa" data-d="{" ".join(sorted((c1, c2)))}" d="{d_of(line)}"/>')
    tag = re.sub(r"\W", "", page)
    clips, edits = [], []
    for k, (m, c, g) in enumerate(found):
        if m.start() not in lines:
            continue
        ls = unary_union(lines[m.start()])
        zone = ls.buffer(band, cap_style="flat")
        keep = g.boundary.difference(ls.buffer(.6)).buffer(1.3)       # the other borders keep their stroke
        strip = zone.intersection(g).difference(keep).simplify(.15)
        hole = zone.difference(g).simplify(.15)
        clips.append(f'<clipPath id="dp{tag}{k}"><path clip-rule="evenodd" d="M-9e3 -9e3H9e3V9e3H-9e3Z{d_of(hole)}"/></clipPath>')
        path = m[4]
        edits.append((m.start(4), m.end(4), path[:-2] + f' clip-path="url(#dp{tag}{k})"/>' + f'<path class="faixa" d="{d_of(strip)}"/>'))
    for i, j, new in sorted(edits, reverse=True):
        body = body[:i] + new + body[j:]
    return body + (f'<g class="disputas"><defs>{"".join(clips)}</defs>{"".join(out)}</g>' if out else "")


def pieces(body, count=212):
    out = []
    for _, c, name, _, d in PIECE.findall(body):
        g = outline(d)
        if not g.is_valid:                              # tiny knot left by the rounded coordinates
            area, g = g.area, max(getattr(make_valid(g), "geoms", [g]), key=lambda q: q.area)
            assert g.geom_type == "Polygon" and abs(g.area - area) < 2, name
        out.append((c, place(html.unescape(name)), g))
    assert len(out) == count, len(out)
    return out


def label_box(f):
    """The rectangle a fitted name takes, as drawn."""
    z, x, y, a, lines = f
    w = (max(width(l) for l in lines) / 100 + .25) * z
    h = (1.12 * len(lines) + .1) * z
    q = shapely.affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), a, origin=(0, 0))
    return shapely.affinity.translate(q, x, y)


def largest(g):
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def on_line(g1, g2, line, text, cap, lang, out=-1.5):
    """The island's name lying on the border itself, along it, centred on its middle, as large as
    the two pieces together allow (and at most cap)."""
    (x0, y0), (x1, y1) = line.coords[0], line.coords[-1]
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    a = a - 180 if a >= 90 else a + 180 if a < -90 else a      # never upside down
    mid = line.interpolate(.5, normalized=True)
    room = shapely.unary_union([g1, g2]).buffer(out)          # out > 0: may reach a little over the sea
    best = None
    for lines, _ in quebras(text, lang):
        lo, hi = 0, cap
        for _ in range(30):
            z = (lo + hi) / 2
            lo, hi = (z, hi) if room.contains(label_box((z, mid.x, mid.y, a, lines))) else (lo, z)
        if lo > 1 and (best is None or lo > best[0]):
            best = (lo, mid.x, mid.y, round(a), lines)
    return best


def crossings(pcs, lang, key=""):
    """Names of islands split between two countries, written across the border.

    Returns {piece index: area kept free} and the fitted names."""
    free, out = {}, []
    angles, centre = G.ANGLES, G.CENTRE
    for name, first, other in ILHAS:
        idx = [i for i, (_, part, _) in enumerate(pcs) if part in first | other]
        pair = next(((i, j) for i, j in itertools.combinations(idx, 2)
                     if pcs[i][0] != pcs[j][0] and (pcs[i][1] in first or pcs[j][1] in first)
                     and pcs[i][2].boundary.intersection(pcs[j][2].boundary).length > 1), None)
        if pair is None:
            continue
        g1, g2 = pcs[pair[0]][2], pcs[pair[1]][2]
        line = shapely.line_merge(g1.boundary.intersection(g2.boundary))
        line = max(getattr(line, "geoms", [line]), key=lambda q: q.length)
        (x0, y0), (x1, y1) = line.coords[0], line.coords[-1]
        ang = (math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90) % 180
        ang = ang - 180 if ang >= 90 else ang                   # text across the border
        G.ANGLES, G.CENTRE = [round(ang)], True
        sizes = [G.fit(g, nomes(lang)[pcs[k][0]], options=quebras(nomes(lang)[pcs[k][0]], lang), width=width)[0] for k, g in zip(pair, (g1, g2))]
        text = ILHAS_NOMES[name][lang]
        # keep it near the border: inside both pieces, close to the middle of the shared line
        mid = line.interpolate(.5, normalized=True)
        zone = shapely.unary_union([g1, g2]).intersection(mid.buffer(max(line.length, 60)))
        if name in ON_LINE:
            over, k = ON_LINE_OUT.get((key, name), (-1.5, .9))
            f = on_line(g1, g2, line, text, k * max(sizes), lang, over)
            f = f and (f[0] * ON_LINE_SIZE.get(name, 1),) + f[1:]
        else:
            f = G.fit(zone, text, .9 * max(sizes), options=quebras(text, lang), width=width)
        if f:
            out.append(f + ((name in ON_LINE), f"{pcs[pair[0]][0]} {pcs[pair[1]][0]}"))
            keep = label_box(f).buffer(.12 * f[0])
            free[pair[0]] = free[pair[1]] = keep
    G.ANGLES, G.CENTRE = angles, centre
    return free, out


def labels(job, part_min=9, sigla_min=0):
    """Names of one shape in one language. A detached part whose name is smaller than part_min
    gets its country's initials (or code); with sigla_min, so does any piece whose name would be
    smaller than that, if the initials come out clearly larger. notes: initials -> name."""
    (key, page, angles, _), lang = job
    notes = {}
    G.ANGLES, G.CENTRE = angles, not key.startswith("circulo")
    N, out, small = nomes(lang), [], []
    body = read(page)[1]
    def write(f, kind="", code=""):                     # code: whose name it is (two codes for a shared island), for the challenge
        z, x, y, a, lines = f
        z *= .96
        y0 = y - (len(lines) - 1) * .56 * z + .35 * z
        out.append([round(float(z), 1), a, round(float(x), 1), [round(float(y), 1), round(float(y0), 1)], html.escape("\n".join(lines), quote=False), kind, code])
    pcs = pieces(body, 218 if key in SEAS else 212)
    free, extra = crossings(pcs, lang, key)
    for i, (c, part, g) in enumerate(pcs):
        if i in free:                                   # leave room for the island's name
            g = max(getattr(g.difference(free[i]), "geoms", [g.difference(free[i])]), key=lambda q: q.area)
        if not part and (key, c) in NAME_AREA:
            x0, y0, x1, y1 = g.bounds
            u0, v0, u1, v1 = NAME_AREA[key, c]
            g = g.intersection(box(x0 + u0 * (x1 - x0), y0 + v0 * (y1 - y0), x0 + u1 * (x1 - x0), y0 + v1 * (y1 - y0)))
            g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
        f = G.fit(g, N[c], options=quebras(N[c], lang), width=width)
        s = sigla(N[c], lang)
        if s and notes.get(s, N[c]) != N[c]:          # the same initials already stand for another name
            s = None
        if part and (not f or f[0] < part_min):
            f = G.fit(g, s or c, 14)
            if s:
                notes[s] = N[c]
        elif sigla_min and s and f[0] < sigla_min:
            f2 = G.fit(g, s, max(14, 1.5 * sigla_min))
            if f2 and f2[0] > 1.25 * f[0]:
                f = f2
                notes[s] = N[c]
        z, x, y, a, lines = f
        if z < 7:
            small.append(f"{N[c]} {z:.1f}")
        write(f, code=c)
    for *f, line, codes in extra:
        write(f, "ilha corte" if line else "ilha", codes)
    for _, s, d in SEA.findall(body):
        g, n = outline(d), NOMES_MARES[s][lang]
        if s == "o_pac":                                # the name goes on the upper side of the ring
            x0, y0, x1, y1 = g.bounds
            top = largest(g.intersection(box(x0 + 200, y0, x1 - 200, y0 + 118)))   # the band above the map, one line
            if key == "circulo_mares":                  # on the disc: the part of the ring at the bottom
                top = g.intersection(box(x0, y1 - 150, x1, y1))
                top = max(getattr(top, "geoms", [top]), key=lambda q: q.area)
            g = top
        f = G.fit(g, n, 44, options=[([n], 1)] if s == "o_pac" and key == "mares" else quebras(n, lang), width=width)
        if f[0] < 7:
            small.append(f"{n} {f[0]:.1f}")
        write(f, "agua", s)
    return key, lang, out, small, notes


def clean(svg):
    """Keep only the code and the part of each piece; the page writes the names."""
    def sub(m):
        part = place(html.unescape(m[3]))
        return m[1] + (f' data-l="{part}"' if part else "") + "><title></title>" + (m[4] or "")
    svg = SEA.sub(lambda m: m[1] + f'<title></title><path d="{m[3]}"/>', svg)
    svg = PIECE.sub(sub, svg).replace("<title>Mar Cáspio</title>", "<title></title>")
    assert "data-n" not in svg
    return svg


LINE = re.compile(r'<path class="(ponte|canal)" d="([^"]+)"><title>([^<]+)</title></path>|<path class="disputa" data-d="([^"]+)" d="([^"]+)"/>')


def targets(svg):
    """Page only: over every dotted or dashed line, a wider invisible line that the pointer can
    find, keyed to its tooltip (data-k: a bridge, tunnel or canal; data-d: a disputed border)."""
    hits = []
    def sub(m):
        if m[1]:
            assert m[3] in LIGACOES, m[3]
            hits.append(f'<path class="alvo" data-k="{m[3]}" d="{m[2]}"/>')
            return f'<path class="{m[1]}" d="{m[2]}"/>'
        hits.append(f'<path class="alvo" data-d="{m[4]}" d="{m[5]}"/>')
        return m[0]
    svg = LINE.sub(sub, svg)
    return svg + (f'<g class="alvos">{"".join(hits)}</g>' if hits else "")


def disputes():
    """Name of each disputed border for the tooltip: the title of its Wikipedia article, in each language (else English)."""
    wiki = json.load(open("dados/processados/disputas_wiki.json", encoding="utf8"))
    title = lambda u: urllib.parse.unquote(u.rsplit("/", 1)[1]).replace("_", " ")
    assert set(wiki) == {" ".join(sorted(p)) for p in DISPUTAS}
    return {k: {l: title(v.get(l, v["en"])) for l in IDIOMAS} for k, v in wiki.items()}


PROJ = json.load(open("dados/processados/projecoes.json"))


def worlds():
    """The ordinary map once per projection (paths from 15_projecoes.js); Equal Earth shows first."""
    out = []
    for i, (k, r) in enumerate(PROJ.items()):
        body = [f'<path class="esfera" d="{r["esfera"]}"/>'] + [f'<path class="neutro" d="{d}"/>' for d in r["n"]]
        dots = []
        for c, d in r["p"].items():
            at = f'class="pais {G.SLUG[CONT[c]]}" data-c="{c}"><title></title>'
            if d:
                body.append(f'<g {at}<path d="{d}"/>' + (f'<path class="hach" d="{d}"/>' if c in HACHURADOS else "") + "</g>")
            if c in r["d"]:
                dots.append(f'<g {at}<circle cx="{r["d"][c][0]}" cy="{r["d"][c][1]}" r="4.2"/></g>')
        out.append(f'<svg class="mundo" data-p="{k}" viewBox="{r["vb"]}" role="img"{"" if k == "goode" else " hidden"}>' + "".join(body + dots) + "</svg>")
    return "".join(out)


def main():
    maps, radios, defs, world = [], [], None, None
    for i, (key, page, _, icon) in enumerate(f for f in FORMS if f[0] in SITE):
        vb, body, d, w = read(page)
        assert defs in (None, d) and world in (None, w)
        defs, world = d, w
        maps.append(f'<svg class="topo{"" if key.startswith("circulo") else " retas"}" data-f="{key}" viewBox="{vb}" role="img"'
                    f'{"" if key == DEFAULT else " hidden"}>{targets(clean(body))}<g class="nomes"></g></svg>')
        radios.append(f'<label><input type="radio" name="forma" value="{key}"{" checked" if key == DEFAULT else ""}>'
                      f'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="{icon}"/></svg><span data-t="f_{key}"></span></label>')
    tags = {f[0]: {} for f in FORMS if f[0] in SITE}
    with multiprocessing.Pool(6) as pool:
        for key, lang, out, small, _ in pool.imap_unordered(labels, [(f, l) for f in FORMS if f[0] in SITE for l in IDIOMAS], chunksize=1):
            tags[key][lang] = out
            if small:
                print(key, lang, "nomes menores que 7:", len(small), small[:6])
    pal = json.load(open("scripts/paletas.json", encoding="utf8"))
    css = [":root{" + ";".join(f"--{v}:{pal['modernista'][v]}" for v in COLORS) + "}"] + [f".p-{k}{{" + ";".join(f"--{v}:{p[v]}" for v in COLORS) + "}" for k, p in pal.items()]
    assert all("p_" + k in TEXTOS["pt"] for k in pal), "nome da paleta falta em idiomas.py"
    viz = G.neighbours()
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    t = open("scripts/modelo_unico.html", encoding="utf8").read()
    for k, v in {
            "PALETAS": "\n".join(css), "DEFS": defs, "FORMAS": "".join(radios), "MAPAS": "\n".join(maps),
            "CORES": "".join(f'<option value="{k}"{" selected" if k == "modernista" else ""}>{p["nome"]}</option>' for k, p in pal.items()),
            "PROJECOES": "".join(f'<option value="{k}"{" selected" if k == "goode" else ""} data-t="pj_{k}"></option>' for k in PROJ), "MUNDOS": worlds(),
            "IDIOMAS": "".join(f'<option value="{k}" lang="{HTML_LANG.get(k, k)}">{v}</option>' for k, v in IDIOMAS.items()),
            "DADOS": js({c: viz[c] for c in NOMES}),
            "NOMES": js({l: nomes(l) for l in IDIOMAS}), "LUGARES": js(LUGARES), "TEXTOS": js(TEXTOS), "DISPUTAS": js(disputes()), "APELIDOS": js(APELIDOS),
            "LIGACOES": js({k: {"a": a, "n": dict(zip(IDIOMAS, n)), "f": dict(zip(IDIOMAS, f))} for k, (a, n, f) in LIGACOES.items()}),
            "ETIQUETAS": js(tags), "MARES": js(json.load(open("dados/processados/mar_vizinhos.json"))), "NOMESMARES": js(NOMES_MARES), "HTMLLANG": js(HTML_LANG), "RTL": js(sorted(RTL)), "TEMAS": js(json.load(open("dados/processados/dados_tema.json", encoding="utf8")))}.items():
        assert t.count(f"%{k}%") == 1, k
        t = t.replace(f"%{k}%", v)
    assert not re.search(r"%[A-Z]{3,}%", t)
    open("mapa_topologico.html", "w", encoding="utf8").write(t)
    print("mapa_topologico.html", round(len(t.encode()) / 1024), "KB")


if __name__ == "__main__":
    main()
