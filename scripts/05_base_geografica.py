"""Version 2, step 1: real geography cut into the same pieces as version 1.

One main piece per country plus the border-making exclaves; land bridges join
countries whose borders lie on different islands; small patches settle borders
that the 1:50m source gets wrong. Run: python scripts/05_base_geografica.py
"""
import collections, json, pickle, sys
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import unary_union
sys.path.insert(0, "scripts")
from paises import NOMES

SOV = {"SOL": "SO", "CYN": "CY", "KAS": "IN"}
SAME = {"HK": "CN", "MO": "CN"}
REC = 11 - 180  # left edge of the map, so Chukotka and Samoa stay on the right


def disc(x, y, r):
    return Point(x, y).buffer(r, 16)


BRIDGES = {"GB": [((-6.2, 54.7), (-4.6, 55.2), .25)],
           "MY": [((103.0, 3.2), (106, 3.0), .45), ((106, 3.0), (111.5, 2.2), .45)],
           "ID": [((115.5, -3.2), (120, -3.0), .5), ((121, -3.0), (133, -3.2), .5), ((121.5, -3.5), (124.2, -9.6), .5),
                  ((133, -3.2), (138, -4), .5)]}
# Countries too small for the source scale, or crowded: redrawn as discs
MICRO = {"VA": (12.6, 42.1, .25), "SM": (12.2, 43.6, .2), "MC": (6.8, 43.35, .28), "LI": (9.58, 47.17, .13),
         "AD": (1.55, 42.55, .25), "BH": (51.3, 27.1, .28), "SG": (104.7, 1.2, .3), "MT": (14.4, 35.5, .3),
         "KI": (173, 1.4, .6), "NR": (167, -.6, .6), "TV": (179, -8, .6), "MH": (171, 7, .6), "FM": (158, 7, .6),
         "PW": (134.5, 7.5, .6), "TO": (185, -20.5, .6), "WS": (188, -13.8, .6), "MV": (73.3, 3, .6), "SC": (55.5, -4.6, .6),
         "KM": (43.6, -11.9, .4), "MU": (57.6, -20.2, .6), "ST": (6.8, .4, .5), "CV": (-23.6, 15.1, .6),
         "KN": (-63.0, 17.1, .28), "AG": (-61.6, 17.4, .28), "DM": (-61.4, 15.5, .28), "LC": (-60.9, 14.0, .25),
         "VC": (-61.4, 13.1, .25), "BB": (-59.4, 13.1, .28), "GD": (-61.8, 12.1, .25), "BS": (-77.5, 25, .5)}
# Separate pieces: country, name, shape
PIECES = [("ES", "Ceuta e Melilla (Espanha)", disc(-5.3, 35.8, .3), "MA"),
          ("GB", "Gibraltar (Reino Unido)", disc(-5.5, 36.2, .3), "ES"),
          ("HR", "Dubrovnik (Croácia)", disc(18.3, 42.55, .22), "BA ME HR"),
          ("GB", "Dhekelia (Reino Unido)", disc(33.8, 35.0, .22), "CY")]
PAIRS = [("FR", "Saint-Martin (França)", "NL", "Sint Maarten (Países Baixos)", -63.3, 18.6, .35, "h"),
         ("CA", "Ilha Hans (Canadá)", "DK", "Ilha Hans (Dinamarca)", -66.5, 79, 2.0, "v")]
KEEP = {"RU": [(21.2, 54.7, "Kaliningrado (Rússia)")], "AZ": [(45.4, 39.3, "Nakhchivan (Azerbaijão)")],
        "AO": [(12.4, -5.0, "Cabinda (Angola)")], "FR": [(-53, 4, "Guiana Francesa (França)")],
        "PS": [(34.38, 31.42, "Gaza (Palestina)")], "TR": [(27, 41.3, "Trácia Oriental (Turquia)")]}
PATCHES = [("ZM", 25.26, -17.8, .2)]  # (country or None for sea, x, y, r), applied in order to main pieces


def build():
    js = json.load(open("dados/brutos/natural_earth/paises_50m.geojson", encoding="utf8"))
    parts = collections.defaultdict(list)
    for f in js["features"]:
        p = f["properties"]
        c = p["iso_a2_eh"] if p["iso_a2_eh"] in NOMES else SAME.get(p["iso_a2_eh"], SOV.get(p["sov_a3"]))
        if c:
            parts[c].append(shape(f["geometry"]))
    out = []
    for c in sorted(NOMES):
        g = unary_union(parts[c])
        w = shapely.intersection(g, box(-180, -90, REC, 90))
        g = unary_union([g.difference(box(-180, -90, REC, 90)), shapely.transform(w, lambda a: a + [360, 0])]).buffer(0)
        if c in BRIDGES:
            g = unary_union([g] + [LineString([a, b]).buffer(r) for a, b, r in BRIDGES[c]])
        ps = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon"]
        ps.sort(key=lambda q: -q.area)
        if c == "TR":   # the straits split Turkey
            cut = LineString([(29.3, 41.6), (29.0, 41.0), (28, 40.7), (26.7, 40.4), (25.9, 39.9)]).buffer(.07)
            ps = sorted(unary_union(ps).difference(cut).geoms, key=lambda q: -q.area)
        if c in MICRO:
            ps = [disc(*MICRO[c])]
        out.append([c, NOMES[c], ps[0], False])
        for x, y, nm in KEEP.get(c, []):
            q = min(ps[1:], key=lambda q: q.distance(Point(x, y)))
            if q.distance(Point(x, y)) > .5:
                print("exclave nao achado:", nm)
            out.append([c, nm, q, True])
    main = {p[0]: p for p in out if not p[3]}
    for c in MICRO:
        for p in out:
            if p is not main[c]:
                p[2] = p[2].difference(main[c][2])
    for c, nm, d, host in PIECES:
        land = unary_union([main[h][2] for h in host.split()])
        d = d.intersection(land)
        d = max(getattr(d, "geoms", [d]), key=lambda q: q.area)
        for p in out:
            p[2] = p[2].difference(d)
        out.append([c, nm, d, True])
    for a, na, b, nb, x, y, r, how in PAIRS:
        d = disc(x, y, r)
        h = box(x - 9, y, x + 9, y + 9) if how == "h" else box(x - 9, y - 9, x, y + 9)
        out += [[a, na, d.intersection(h), True], [b, nb, d.difference(h), True]]
    for c, x, y, r in PATCHES:
        d = disc(x, y, r)
        for p in out:
            p[2] = p[2].difference(d)
        if c:
            main[c][2] = main[c][2].union(d)
    for p in out:       # drop crumbs made by the cuts
        p[2] = max(getattr(p[2], "geoms", [p[2]]), key=lambda q: q.area)
    allp = unary_union([p[2] for p in out])
    seas = []
    for q in getattr(allp, "geoms", [allp]):
        for h in q.interiors:
            h = Polygon(h)
            seas.append(h)
    seas.sort(key=lambda q: -q.area)
    for h in seas[1:]:      # only the Caspian stays a lake
        p = max(out, key=lambda p: p[2].buffer(.01).intersection(h.boundary).length)
        p[2] = p[2].union(h.buffer(1e-9))
        p[2] = max(getattr(p[2], "geoms", [p[2]]), key=lambda q: q.area)
    print("lagos internos:", [(round(q.area, 3), tuple(round(v, 1) for v in q.centroid.coords[0])) for q in seas[:12]], len(seas))
    return out, seas


def check(out):
    target = pickle.load(open("dados/processados/topo.pkl", "rb"))["target"]
    g = [p[2] for p in out]
    tree = shapely.STRtree(g)
    got = collections.Counter()
    for i, p in enumerate(out):
        for j in tree.query(g[i].buffer(.02)):
            if j > i and out[j][0] != p[0]:
                L = g[i].buffer(.003).intersection(g[j].boundary).length
                if L > .012:
                    got[frozenset((p[0], out[j][0]))] += L
    f = lambda s: sorted("-".join(sorted(e)) for e in s)
    print("pecas", len(out), "fronteiras", len(got), "alvo", len(target))
    print("FALTAM", f(target - set(got))); print("SOBRAM", {"-".join(sorted(e)): round(got[e], 2) for e in set(got) - target})
    print("curtas", sorted((round(v, 2), "-".join(sorted(e))) for e, v in got.items() if v < .5))
    return target == set(got)


if __name__ == "__main__":
    out, seas = build()
    ok = check(out)
    pickle.dump((out, seas), open("dados/processados/base_v2.pkl", "wb"))
    print("OK" if ok else "AJUSTAR")
