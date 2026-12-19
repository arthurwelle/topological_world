"""Circle with seas, last step: roll the rectangle of script 08 into a disc.

x becomes the angle and y the distance from the rim, so every horizontal line becomes an
arc and every vertical line a radius. The centre piece fills the middle circle, the two
halves of each sea cut by the seam are joined again, islands go into their sea, the
Pacific is the outer ring. Then the same audit as the other drawings.
Run after 17 and 08 polar_<centre>: python scripts/18_desenha_polar.py med|tr
Writes topo_mundo_mares_circulo_<centre>.svg and mapa_ligado_mares_circulo_<centre>.html.
"""
import collections, importlib, json, math, pickle, sys
import numpy as np
import shapely
from shapely.affinity import scale
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
sys.path.insert(0, "scripts")
from mares import MARES, NOMES_MARES
from paises import NOMES
retas = importlib.import_module("09_desenha_retas")
M14 = importlib.import_module("14_desenha_mares")
E = importlib.import_module("08_ortogonal")
G = retas.saida
OUT, RING, STEP, ISLAND = 999, 120, 3.0, 64
UP = "DE"                                  # this piece points up


def main(key):
    d = pickle.load(open(f"dados/processados/orto_polar_{key}.pkl", "rb"))
    grid = pickle.load(open(f"dados/processados/polar_{key}.pkl", "rb"))
    meta, P, l, halves, Q = grid["meta"], grid["pares"], grid["grade"], grid["metades"], grid["polar"]
    W, H = d["form"]["w"], d["form"]["h"]
    R0 = E.RADIUS0
    R1 = H + R0
    k = 2 * math.pi / W
    poly = retas.polygons(d)
    code = {i: m["c"] for i, m in enumerate(meta, 1)}; code[OUT] = "o_pac"
    main_id = {m["c"]: i for i, m in enumerate(meta, 1) if not m["extra"]}
    centre = main_id[Q["mares"][0]]
    phys = lambda g: g.area * k * (R1 - g.centroid.y)       # area on the disc, roughly
    typical = math.sqrt(np.median([phys(g) for g in poly.values()]))

    def local(g):
        """Stretch x so that, near this piece, a square in the rectangle is a square on the disc."""
        return k * (R1 - g.centroid.y)

    def share(i, host):
        y, x = np.where(l == i); Y, X = np.where(l == host)
        return (x.mean() - X.min()) / np.ptp(X), (y.mean() - Y.min()) / np.ptp(Y)

    inside = collections.defaultdict(list)
    for a, b in d["loops"]:
        i, host = (a, b) if b == OUT or b in poly else (b, a)
        inside[host].append(i)
    pac = inside.pop(OUT)
    assert sorted(code[i] for i in pac) == sorted(M14.PACIFIC), sorted(code[i] for i in pac)
    pairs = {a: (b, h) for a, b, h in grid["grupos"]}
    for a, (b, h) in pairs.items():
        inside[h].append(a)
    new = {}
    middle = inside.pop(centre, [])           # placed on the disc, where the centre has room
    for host, items in inside.items():
        s = local(poly[host])
        g = scale(poly[host], s, 1, origin=(0, 0))
        if not meta[host - 1]["mar"]:
            for i in items:                    # country inside a country
                q = retas.enclave(g, typical * .5)
                new[i] = scale(q, 1 / s, 1, origin=(0, 0))
                g = g.difference(q)
            poly[host] = scale(g, 1 / s, 1, origin=(0, 0))
            continue
        sea = code[halves.get(host, host)]
        todo = [(i, 1.7, *M14.SHARED[code[i]]) if i in pairs else (i, 1.15, *share(i, host)) for i in items]
        got = M14.islands(g, NOMES_MARES[sea]["pt"], todo, typical * .62, 6)
        for i, q in got.items():
            g = g.difference(q)
            x0, y0, x1, y1 = q.bounds
            if i in pairs:
                m = x0 + (x1 - x0) * (.4 if code[i] == "TL" else .6)
                a, b = box(x0, y0, m, y1), box(m, y0, x1, y1)
                if code[i] == "TL":            # West Timor lies to the west
                    a, b = b, a
                new[i], new[pairs[i][0]] = a, b
            else:
                new[i] = q
        poly[host] = scale(g, 1 / s, 1, origin=(0, 0))
        for i in got:
            new[i] = scale(new[i], 1 / s, 1, origin=(0, 0))
            if i in pairs:
                new[pairs[i][0]] = scale(new[pairs[i][0]], 1 / s, 1, origin=(0, 0))
        print(NOMES_MARES[sea]["pt"], len(items), "ilhas")
    poly.update(new)
    # Pacific islands in the ring, at their own angle, spread so that none overlap
    s = k * (R1 + RING / 2)
    w = ISLAND / s
    pad = Q["pad"]
    want = sorted((float((np.where(l == i)[1].mean() - pad) / Q["W"] * W), i) for i in pac)
    xs = [x for x, _ in want]
    for _ in range(200):
        for j in range(1, len(xs)):
            if xs[j] - xs[j - 1] < w * 1.25:
                m = (xs[j] + xs[j - 1]) / 2
                xs[j - 1], xs[j] = m - w * .63, m + w * .63
    ring = box(0, -RING, W, 0)
    for x, (_, i) in zip(xs, want):
        q = box(x - w / 2, -RING / 2 - ISLAND / 2, x + w / 2, -RING / 2 + ISLAND / 2)
        assert ring.contains(q), code[i]
        poly[i] = q; ring = ring.difference(q)
    poly[OUT] = ring
    poly[centre] = poly[centre].union(box(0, H - 1e-6, W, R1 - 1e-3))
    # roll into the disc
    turn = -math.pi / 2 - k * poly[main_id[UP]].centroid.x

    def ring_pts(c):
        c = np.asarray(c)
        out = []
        for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):
            if abs(y1 - y0) > 1e-9:            # a radius: straight
                out.append([[x0, y0]]); continue
            # an arc: points on a grid that depends only on the radius, so that the
            # two pieces on either side of an arc get the very same points
            dx = STEP / (k * max(R1 - y0, 1))
            j = np.arange(math.floor(min(x0, x1) / dx) + 1, math.ceil(max(x0, x1) / dx)) * dx
            j = j[(j > min(x0, x1) + 1e-9) & (j < max(x0, x1) - 1e-9)]
            out.append(np.c_[np.r_[x0, j if x1 > x0 else j[::-1]], np.full(len(j) + 1, y0)])
        p = np.vstack(out)
        r, a = R1 - p[:, 1], turn + k * p[:, 0]
        return np.c_[r * np.cos(a), r * np.sin(a)]

    def disc(g):
        parts = []
        for p in getattr(g, "geoms", [g]):
            parts.append(Polygon(ring_pts(p.exterior.coords), [ring_pts(i.coords) for i in p.interiors]))
        return unary_union([q if q.is_valid else q.buffer(0) for q in parts])

    close = lambda g: g.buffer(.05, join_style=2).buffer(-.05, join_style=2)
    round_ = {}
    for i, g in poly.items():
        round_[i] = disc(g)
    for i in (centre, OUT):
        round_[i] = close(round_[i])
    for a in sorted(halves):
        sea = halves[a]
        round_[sea] = close(unary_union([round_.pop(a)] + ([round_[sea]] if sea in round_ else [])))
    if middle:
        todo = [(i, 1.7, *M14.SHARED[code[i]]) if i in pairs else (i, 1.15, .5, .5) for i in middle]
        got = M14.islands(round_[centre], NOMES_MARES[code[centre]]["pt"] if meta[centre - 1]["mar"] else meta[centre - 1]["nome"], todo, typical * .62, 6)
        for i, q in got.items():
            round_[centre] = round_[centre].difference(q)
            x0, y0, x1, y1 = q.bounds
            if i in pairs:
                m = x0 + (x1 - x0) * .6
                round_[i], round_[pairs[i][0]] = box(x0, y0, m, y1), box(m, y0, x1, y1)
            else:
                round_[i] = q
        print("centro", len(middle), "ilhas")
    poly = {}
    for i, g in round_.items():
        g = max(getattr(g, "geoms", [g]), key=lambda q: q.area) if g.geom_type != "Polygon" else g
        poly[i] = shapely.set_precision(g, .01)
    # audit, as for the square with seas
    nmeta = [m for m in meta if "metade" not in m]
    got, over = M14.contacts(poly)
    if len(sys.argv) > 2:
        pickle.dump(dict(poly=poly, code=code), open(sys.argv[2], "wb"))
    nm = lambda i: code[i] if i == OUT or not meta[i - 1]["extra"] else meta[i - 1]["nome"]
    names = lambda s: sorted(f"{nm(a)}-{nm(b)}" for a, b in s)
    ok = set(got) == set(P) and over < .5 and len(poly) == len(nmeta)
    print("pecas", len(poly), "de", len(nmeta), "contatos", len(got), "de", len(P), "FALTAM", names(set(P) - set(got)),
          "SOBRAM", names(set(got) - set(P)), "sobreposicao", round(over, 3))
    print("mais curtos", sorted((round(v, 1), nm(a) + "-" + nm(b)) for (a, b), v in got.items())[:8])
    land = {frozenset((code[a], code[b])) for a, b in got if code[a] in NOMES and code[b] in NOMES and code[a] != code[b]}
    print("fronteiras terrestres", len(land), "de", len(G.D["target"]), land == G.D["target"])
    dry = {c for c in NOMES if not any(code[a] == c and code[b] in MARES or code[b] == c and code[a] in MARES for a, b in got)}
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    want = {c["cca2"] for c in raw if c["landlocked"]} & set(NOMES) | {"XK"}
    print("litoral: faltam", sorted(want - dry), "sobram", sorted(dry - want))
    ok = ok and land == G.D["target"] and dry == want
    print("AUDITORIA", "OK" if ok else "COM PROBLEMAS", "| sem litoral", len(dry))
    pieces = [dict(c=m["c"], nome=m["nome"], geom=poly[i], extra=m["extra"]) for i, m in enumerate(nmeta, 1) if m["c"] and not m["mar"]]
    lake = next(poly[i] for i, m in enumerate(nmeta, 1) if not m["c"])
    G.ANGLES, G.CENTRE = list(range(-90, 90, 15)), False
    body = G.topo(pieces, lake)
    water, text = "", ""
    for i, g in poly.items():
        s = code[i]
        if s in MARES:
            n = NOMES_MARES[s]["pt"]
            water += f'<g class="mar {MARES[s][0]}" data-m="{s}"><title>{n}</title><path d="{G.path(g)}"/></g>'
            z, x, y, a, lines = G.fit(g, n, 44)
            z *= .94; y0 = y - (len(lines) - 1) * .56 * z + .35 * z
            tr = f' transform="rotate({a} {x:.1f} {y:.1f})"' if a else ""
            text += f'<text class="nomemar" font-size="{z:.1f}"{tr}>' + "".join(f'<tspan x="{x:.1f}" y="{y0 + j * 1.12 * z:.1f}">{t}</tspan>' for j, t in enumerate(lines)) + "</text>"
    body = body.replace("</defs>", "</defs>" + water, 1)[:-4] + text + "</g>"
    a = R1 + RING + 8
    G.save((f"topo_mundo_mares_circulo_{key}", f"mapa_ligado_mares_circulo_{key}"), f"{-a:.0f} {-a:.0f} {2 * a:.0f} {2 * a:.0f}", body,
           "Quem faz fronteira com quem, e quem tem costa em qual mar. Tamanho, forma e distância não significam nada.",
           "O oceano Pacífico é o anel de fora.", retas.CREDITO,
           css=retas.CSS + "\n.mar{stroke:#1c2b4a;stroke-width:2.4;stroke-linejoin:miter}.mar.oceano{fill:#2c4c8e}.mar{fill:#3b5da3}.nomes .nomemar{fill:#fff;font-style:italic}")
    return ok


if __name__ == "__main__":
    main(sys.argv[1])
