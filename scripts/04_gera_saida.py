"""Place names and write the final files at the project root:
topo_mundo.svg and mapa_ligado.html. Run after 03: python scripts/04_gera_saida.py
"""
import collections, html, json, math, pickle, sys, unicodedata
import numpy as np
import shapely
from PIL import ImageFont
from shapely.geometry import shape
sys.path.insert(0, "scripts")
from paises import CONT, HACHURADOS, NOMES

D = pickle.load(open("dados/processados/topo.pkl", "rb"))
SLUG = {"Ásia": "asia", "Europa": "europa", "África": "africa", "Américas": "americas", "Oceania": "oceania"}
FONT = ImageFont.truetype("arial.ttf", 100)
alfa = lambda c: unicodedata.normalize("NFD", NOMES[c]).encode("ascii", "ignore").lower()
esc = lambda s: html.escape(s, quote=True)


def wraps(name):
    w = name.split(" ")
    out = [[name]]
    for i in range(1, len(w)):
        out.append([" ".join(w[:i]), " ".join(w[i:])])
        for j in range(i + 1, len(w)):
            out.append([" ".join(w[:i]), " ".join(w[i:j]), " ".join(w[j:])])
    return [l for l in out if not any(x in ("e", "do", "da", "dos") for x in l)]


CENTRE = False
ANGLES = list(range(-90, 90, 15))


def fit(g, name, cap=74, options=None, width=FONT.getlength):
    """Largest (size, x, y, angle, lines) whose box fits inside g; prefers level text.

    options: ways of breaking the name, as (lines, weight); width: text width at size 100.
    """
    x0, y0, x1, y1 = g.bounds
    n = 26
    xs, ys = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n))
    P = shapely.points(xs.ravel(), ys.ravel())
    P = P[shapely.contains(g, P)]
    d = shapely.distance(P, g.boundary)
    P = P[np.argsort(-d)][:90]
    shapely.prepare(g)
    best = (0, None)
    for lines, weight in options or [(l, 1) for l in wraps(name)]:
        w = max(width(x) for x in lines) / 100 + .25
        h = 1.12 * len(lines) + .1
        for ang in ANGLES:
            pen = weight * (1 - .35 * abs(ang) / 90)
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            def boxes(pts, z):
                q = np.array([(-w, -h), (w, -h), (w, h), (-w, h)]) * z / 2
                q = q @ np.array([[c, s], [-s, c]])
                return shapely.polygons(pts[:, None, :] + q[None])
            pts = shapely.get_coordinates(P)
            lo = best[0] / pen * 1.02 + .5
            if lo > cap:
                continue
            ok = shapely.contains_properly(g, boxes(pts, lo))
            if not ok.any():
                continue
            pts, hi = pts[ok], cap
            for _ in range(8):
                mid = (lo + hi) / 2
                ok = shapely.contains_properly(g, boxes(pts, mid))
                if ok.any():
                    lo, pts = mid, pts[ok]
                else:
                    hi = mid
            if CENTRE:                         # a little smaller, as central as it fits
                lo *= .93
                Q = shapely.get_coordinates(P)
                Q = Q[shapely.contains_properly(g, boxes(Q, lo))]
                B = boxes(Q, lo)
                free = shapely.distance(B, g.boundary)
                pts = Q[np.lexsort((np.hypot(*(Q - Q.mean(0)).T), -free.round(0)))]
            best = (lo * pen, (lo, *pts[0], ang, lines))
    return best[1]


def path(g, nd=1):
    out = []
    for p in getattr(g, "geoms", [g]):
        for r in (p.exterior, *p.interiors):
            c = [f"{x:.{nd}f} {y:.{nd}f}" for x, y in r.coords[:-1]]
            out.append("M" + "L".join(v for i, v in enumerate(c) if not i or v != c[i - 1]) + "Z")
    return "".join(out)


def topo(pieces=None, lago=None):
    pieces, lago = pieces or D["pieces"], lago or D["extras"]["caspio"]
    body, text, small = [], [], []
    for p in pieces:
        c = p["c"]
        g = p["geom"]
        d = path(g)
        hat = f'<path class="hach" d="{d}"/>' if c in HACHURADOS else ""
        body.append(f'<g class="pais {SLUG[CONT[c]]}" data-c="{c}" data-n="{esc(p["nome"])}">'
                    f'<title>{esc(p["nome"])}</title><path d="{d}"/>{hat}</g>')
        f = fit(g, NOMES[c])
        if p["extra"] and (not f or f[0] < 9):
            f = fit(g, c, 14)
        z, x, y, a, lines = f
        if z < 7:
            small.append((round(z, 1), p["nome"]))
        z *= .96
        tr = f' transform="rotate({a} {x:.1f} {y:.1f})"' if a else ""
        y0 = y - (len(lines) - 1) * .56 * z + .35 * z
        sp = "".join(f'<tspan x="{x:.1f}" y="{y0 + i * 1.12 * z:.1f}">{esc(l)}</tspan>' for i, l in enumerate(lines))
        text.append(f'<text font-size="{z:.1f}"{tr}>{sp}</text>')
    print("nomes menores que 7 unidades:", small)
    return ('<defs><pattern id="h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<path d="M0 0V7" stroke="#1c2b4a" stroke-width="1.6" opacity=".45"/></pattern></defs>'
            + "".join(body) + f'<path class="lago" d="{path(lago)}"><title>Mar Cáspio</title></path>'
            + f'<g class="nomes">{"".join(text)}</g>')


SOV = {"US1": "US", "GB1": "GB", "NZ1": "NZ", "NL1": "NL", "FR1": "FR", "FI1": "FI", "DN1": "DK", "CH1": "CN",
       "AU1": "AU", "SOL": "SO", "CYN": "CY"}


def equal_earth(xy):
    a1, a2, a3, a4 = 1.340264, -.081106, .000893, .003796
    lon, lat = np.radians(xy[:, 0]), np.radians(xy[:, 1])
    t = np.arcsin(math.sqrt(3) / 2 * np.sin(lat)); t2 = t * t; t6 = t2 ** 3
    x = 2 * math.sqrt(3) * lon * np.cos(t) / (3 * (9 * a4 * t6 * t2 + 7 * a3 * t6 + 3 * a2 * t2 + a1))
    y = t * (a4 * t6 * t2 + a3 * t6 + a2 * t2 + a1)
    return np.c_[x * 260, -y * 260]


def geography():
    """Country code -> outline in degrees, under the rules of the topological map.

    Natural Earth follows control on the ground; two places are moved to match the UN rule:
    Western Sahara starts at 27 deg 40 min N, and Crimea belongs to Ukraine.
    """
    js = json.load(open("dados/brutos/natural_earth/paises_50m.geojson", encoding="utf8"))
    by = collections.defaultdict(list)
    for f in js["features"]:
        p = f["properties"]
        c = p["iso_a2_eh"] if p["iso_a2_eh"] in NOMES else SOV.get(p["sov_a3"])
        by[c].append(shape(f["geometry"]))
    by = {c: shapely.unary_union(v) for c, v in by.items()}
    south, crimea = shapely.box(-20, 20, -5, 27 + 2 / 3), shapely.box(32.3, 44, 36.8, 46.4)
    part = by["MA"].intersection(south)
    by["EH"] = shapely.unary_union([by["EH"], part]); by["MA"] = by["MA"].difference(south)
    moved = [q for q in by["RU"].geoms if crimea.contains(q)]
    assert part.area > 5 and sum(q.area for q in moved) > 2
    by["RU"] = shapely.MultiPolygon([q for q in by["RU"].geoms if not crimea.contains(q)])
    by["UA"] = shapely.unary_union([by["UA"], *moved])
    return by


def world():
    land = geography()
    geo = shapely.coverage_simplify(np.array([shapely.transform(g, equal_earth) for g in land.values()]), .7)
    by = {c: [g] for c, g in zip(land, geo)}
    body, dots = [], []
    for c, gs in by.items():
        polys = [q for g in gs for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 0]
        if c is None:
            body += [f'<path class="neutro" d="{path(q)}"/>' for q in polys]
            continue
        d = "".join(path(q) for q in polys)
        hat = f'<path class="hach" d="{d}"/>' if c in HACHURADOS else ""
        at = f'class="pais {SLUG[CONT[c]]}" data-c="{c}" data-n="{esc(NOMES[c])}"'
        body.append(f'<g {at}><title>{esc(NOMES[c])}</title><path d="{d}"/>{hat}</g>')
        if sum(q.area for q in polys) < 22:
            q = max(polys, key=lambda q: q.area).centroid
            dots.append(f'<g {at}><title>{esc(NOMES[c])}</title><circle cx="{q.x:.1f}" cy="{q.y:.1f}" r="4.2"/></g>')
    assert not set(NOMES) - set(by), set(NOMES) - set(by)
    b = shapely.total_bounds(geo)
    vb = f"{b[0] - 8:.0f} {b[1] - 8:.0f} {b[2] - b[0] + 16:.0f} {b[3] - b[1] + 16:.0f}"
    return vb, "".join(body) + "".join(dots)


CSS = """.pais{stroke:#22335c;stroke-width:1.3;stroke-linejoin:round;cursor:pointer}
.asia{fill:#8fd6cb}.europa{fill:#eba08a}.africa{fill:#e4dc86}.americas{fill:#9cc97a}.oceania{fill:#cf9fd0}
.hach{fill:url(#h);stroke:none;pointer-events:none}.lago{fill:#7fb2e0;stroke:#22335c;stroke-width:1.3}
.nomes{font-family:Arial,Helvetica,"Liberation Sans",sans-serif;text-anchor:middle;fill:#141d33;pointer-events:none}"""
CREDITO = ("Disposição baseada em The Topologist's Map of the World, de Tom Comerford (2020), redesenhada e corrigida. "
           "Fronteiras: mledoze/countries (ODbL). Mapa comum: Natural Earth.")



def neighbours():
    viz = collections.defaultdict(list)
    for a, b in D["target"]:
        viz[a].append(b); viz[b].append(a)
    return viz


def save(name, vb, body, intro, nota, credito, layout="", css=""):
    x, y, w, h = vb.split()
    with open(f"{name[0]}.svg", "w", encoding="utf8") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" lang="pt-BR"><title>Mapa topológico do mundo</title>'
                 f'<desc>{esc(credito)}</desc><style>{CSS}{css}\n.pais:hover{{fill:#fff}}</style>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#2c4c8e"/>{body}</svg>')
    vb_w, mundo = world()
    viz = neighbours()
    data = {c: [NOMES[c], sorted(viz[c], key=alfa)] for c in sorted(NOMES, key=alfa)}
    page = open("scripts/modelo.html", encoding="utf8").read()
    for k, v in {"%CSS%": CSS + css, "%LAYOUT%": layout, "%INTRO%": intro, "%NOTA%": nota, "%VBT%": vb, "%TOPO%": body,
                 "%VBW%": vb_w, "%MUNDO%": mundo, "%CREDITO%": esc(credito),
                 "%DADOS%": json.dumps(data, ensure_ascii=False, separators=(",", ":"))}.items():
        page = page.replace(k, v)
    open(f"{name[1]}.html", "w", encoding="utf8").write(page)


if __name__ == "__main__":
    save(("topo_mundo", "mapa_ligado"), "-900 -900 1800 1800", topo(),
         "Só importa quem faz fronteira com quem. Tamanho, forma e distância não significam nada.",
         "A posição das ilhas no anel é só aproximada.", CREDITO)
