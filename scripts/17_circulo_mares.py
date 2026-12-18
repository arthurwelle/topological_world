"""Circle with seas and oceans: the seas map bent from a square into a disc.

The map is the same drawing as mapa_ligado_mares.html, carried through a continuous one-to-one
map from the square onto the disc (the elliptical grid mapping), so no contact is made or lost.
Straight lines become curves; each segment is cut into short steps before bending.

python scripts/17_circulo_mares.py  ->  mapa_ligado_mares_circulo.html
"""
import importlib, itertools, math, re, sys
import numpy as np
import shapely

sys.path.insert(0, "scripts")
P11 = importlib.import_module("11_pagina_unica")

SRC, OUT = "mapa_ligado_mares.html", "mapa_ligado_mares_circulo.html"
C, R = 840.0, 962.0          # centre and half side of the Pacific's outer square
STEP = 8.0                   # longest straight step before bending, in map units


def bend(p):
    """Square [-1, 1]^2 onto the unit disc (Fong's elliptical grid mapping)."""
    x, y = (p[:, 0] - C) / R, (p[:, 1] - C) / R
    u = x * np.sqrt(np.clip(1 - y * y / 2, 0, None))
    v = y * np.sqrt(np.clip(1 - x * x / 2, 0, None))
    return np.c_[C + u * R, C + v * R]


def ring(r):
    pts = np.array([list(map(float, q.split())) for q in r.rstrip("Z").split("L")])
    pts = np.vstack([pts, pts[:1]])
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, math.ceil(np.hypot(*(b - a)) / STEP))
        out.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
    q = bend(np.vstack(out))
    keep = np.r_[True, np.any(np.abs(np.diff(np.round(q, 1), axis=0)) > 0, axis=1)]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q[keep]) + "Z"


def path(d):
    return "".join(ring(r) for r in d.split("M")[1:])


def contacts(body, n):
    """Pairs of pieces (countries and seas) sharing more than a point."""
    geo = [(c, g) for c, _, g in P11.pieces(body, n)]
    geo += [(s, P11.outline(d)) for _, s, d in P11.SEA.findall(body)]
    tree = shapely.STRtree([g for _, g in geo])
    out = set()
    for i, (a, g) in enumerate(geo):
        for j in tree.query(g.buffer(.6)):
            if j > i and a != geo[j][0] and g.buffer(.6).intersection(geo[j][1]).area > 1.5:
                out.add(tuple(sorted((a, geo[j][0]))))
    return out


src = open(SRC, encoding="utf8").read()
m = re.search(r'(<svg id="topo" viewBox="[^"]+"[^>]*>)(.*?)(</svg>)', src, re.S)
body = m.group(2)
a, b = body.index("</defs>") + 7, body.index('<g class="nomes">')
bent = body[:a] + re.sub(r' d="([^"]+)"', lambda k: f' d="{path(k.group(1))}"', body[a:b]) + '<g class="nomes"></g>'

before, after = contacts(body[:b], 218), contacts(bent, 218)
print("contatos", len(before), "->", len(after), "| perdidos", sorted(before - after), "| novos", sorted(after - before))
assert before == after, "a deformação mudou contatos"

page = src[:m.start()] + m.group(1) + bent + m.group(3) + src[m.end():]
page = page.replace("<title>Mapa topológico do mundo com mares", "<title>Mapa topológico do mundo, círculo com mares")
open(OUT, "w", encoding="utf8").write(page)
print(OUT, round(len(page.encode()) / 1024), "KB")

# names, in Portuguese, as on the single page
F = {f[0]: f for f in P11.FORMS}
_, _, labs, _ = P11.labels((F["circulo_mares"], "pt"))
text = "".join(f'<text{f" class={chr(34)}{k[0]}{chr(34)}" if k else ""} font-size="{z}"' + (f' transform="rotate({a} {x} {y[0]})"' if a else "") + ">"
               + "".join(f'<tspan x="{x}" y="{y[1] + i * 1.12 * z:.1f}">{l}</tspan>' for i, l in enumerate(s.split("\n"))) + "</text>"
               for z, a, x, y, s, *k in labs)
page = page.replace('<g class="nomes"></g>', f'<g class="nomes">{text}</g>', 1)
open(OUT, "w", encoding="utf8").write(page)
print("nomes", len(labs))
