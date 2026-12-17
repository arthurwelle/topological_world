"""One page with every version of the map, and a side bar to choose shape, palette and language.

Run after 04, 09 and 14: python scripts/11_pagina_unica.py
Reads mapa_ligado*.html, scripts/{modelo_unico.html,paletas.json,idiomas.py}; writes mapa_topologico.html.
Names are placed again for every language, since their lengths differ.
"""
import html, importlib, json, multiprocessing, re, sys
from shapely import make_valid
from shapely.geometry import Polygon, box
sys.path.insert(0, "scripts")
from idiomas import HTML_LANG, IDIOMAS, LUGARES, TEXTOS, nomes, quebras
from mares import NOMES_MARES
from paises import CONT, HACHURADOS, NOMES
G = importlib.import_module("04_gera_saida")
# key, page, angles allowed for names, icon drawn in a 20 x 20 box
FORMS = [
    ("circulo", "mapa_ligado", list(range(-90, 90, 15)), "M10 1.5A8.5 8.5 0 1 0 10 18.5A8.5 8.5 0 1 0 10 1.5ZM2 10Q8 6 10 10T18 10"),
    ("diagonais", "mapa_ligado_diagonais", [0, -90, -45, 45], "M2 2H18V18H2ZM2 10H8L18 2M8 10L13 18"),
    ("mares", "mapa_ligado_mares", [0, -90, -45, 45], "M1 1H19V19H1ZM4 5H9L12 8V14H7L4 11ZM12 8H16V16H12"),
    ("losango", "mapa_ligado_losango", [0, -45, 45], "M10 1L19 10L10 19L1 10ZM5.5 5.5L14.5 14.5M10 10L5.5 14.5"),
    ("quadrado", "mapa_ligado_quadrado", [0, -90], "M2 2H18V18H2ZM2 9H18M10 9V18"),
    ("retangulo", "mapa_ligado_retangulo", [0, -90], "M1 4H19V16H1ZM1 10H19M8 4V10M13 10V16"),
]
DEFAULT = "diagonais"
COLORS = ["mar", "texto", "linha", "tinta", "asia", "europa", "africa", "americas", "oceania", "lago", "marca"]
PIECE = re.compile(r'(<g class="pais \w+" data-c="(..)") data-n="([^"]+)"><title>[^<]*</title>(<path d="([^"]+)"/>)?')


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
    return Polygon(rings[0], rings[1:])


def read(page):
    src = open(f"{page}.html", encoding="utf8").read()
    vb, body = re.search(r'<svg id="topo" viewBox="([^"]+)"[^>]*>(.*?)</svg>', src, re.S).groups()
    world = re.search(r'<svg id="mundo" viewBox="([^"]+)"[^>]*>(.*?)</svg>', src, re.S).groups()
    defs = re.match(r"<defs>.*?</defs>", body, re.S).group()
    return vb, body[len(defs):body.index('<g class="nomes">')], defs, world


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


def labels(job):
    (key, page, angles, _), lang = job
    G.ANGLES, G.CENTRE = angles, key != "circulo"
    N, out, small = nomes(lang), [], []
    body = read(page)[1]
    def write(f, kind=""):
        z, x, y, a, lines = f
        z *= .96
        y0 = y - (len(lines) - 1) * .56 * z + .35 * z
        out.append([round(float(z), 1), a, round(float(x), 1), [round(float(y), 1), round(float(y0), 1)], html.escape("\n".join(lines), quote=False)] + ([kind] if kind else []))
    for c, part, g in pieces(body, 218 if key == "mares" else 212):
        f = G.fit(g, N[c], options=quebras(N[c], lang), width=width)
        if part and (not f or f[0] < 9):
            f = G.fit(g, c, 14)
        z, x, y, a, lines = f
        if z < 7:
            small.append(f"{N[c]} {z:.1f}")
        write(f)
    for _, s, d in SEA.findall(body):
        g, n = outline(d), NOMES_MARES[s][lang]
        if s == "o_pac":                                # the name goes on the upper side of the ring
            x0, y0, x1, y1 = g.bounds
            g = box(x0 + 200, y0, x1 - 200, y0 + 118)
        f = G.fit(g, n, 44, options=quebras(n, lang), width=width)
        if f[0] < 7:
            small.append(f"{n} {f[0]:.1f}")
        write(f, "agua")
    return key, lang, out, small


def clean(svg):
    """Keep only the code and the part of each piece; the page writes the names."""
    def sub(m):
        part = place(html.unescape(m[3]))
        return m[1] + (f' data-l="{part}"' if part else "") + "><title></title>" + (m[4] or "")
    svg = SEA.sub(lambda m: m[1] + f'<title></title><path d="{m[3]}"/>', svg)
    svg = PIECE.sub(sub, svg).replace("<title>Mar Cáspio</title>", "<title></title>")
    assert "data-n" not in svg
    return svg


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
    for i, (key, page, _, icon) in enumerate(FORMS):
        vb, body, d, w = read(page)
        assert defs in (None, d) and world in (None, w)
        defs, world = d, w
        maps.append(f'<svg class="topo{"" if key == "circulo" else " retas"}" data-f="{key}" viewBox="{vb}" role="img"'
                    f'{"" if key == DEFAULT else " hidden"}>{clean(body)}<g class="nomes"></g></svg>')
        radios.append(f'<label><input type="radio" name="forma" value="{key}"{" checked" if key == DEFAULT else ""}>'
                      f'<svg viewBox="0 0 20 20" aria-hidden="true"><path d="{icon}"/></svg><span data-t="f_{key}"></span></label>')
    tags = {f[0]: {} for f in FORMS}
    with multiprocessing.Pool(6) as pool:
        for key, lang, out, small in pool.imap_unordered(labels, [(f, l) for f in FORMS for l in IDIOMAS], chunksize=1):
            tags[key][lang] = out
            if small:
                print(key, lang, "nomes menores que 7:", len(small), small[:6])
    pal = json.load(open("scripts/paletas.json", encoding="utf8"))
    css = [(":root," if k == "modernista" else "") + f".p-{k}{{" + ";".join(f"--{v}:{p[v]}" for v in COLORS) + "}" for i, (k, p) in enumerate(pal.items())]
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
            "NOMES": js({l: nomes(l) for l in IDIOMAS}), "LUGARES": js(LUGARES), "TEXTOS": js(TEXTOS),
            "ETIQUETAS": js(tags), "MARES": js(json.load(open("dados/processados/mar_vizinhos.json"))), "NOMESMARES": js(NOMES_MARES), "HTMLLANG": js(HTML_LANG)}.items():
        assert t.count(f"%{k}%") == 1, k
        t = t.replace(f"%{k}%", v)
    assert not re.search(r"%[A-Z]{3,}%", t)
    open("mapa_topologico.html", "w", encoding="utf8").write(t)
    print("mapa_topologico.html", round(len(t.encode()) / 1024), "KB")


if __name__ == "__main__":
    main()
