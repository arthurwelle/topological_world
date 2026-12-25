"""Water version, last step: islands in their sea, Pacific ring, audit, files.

Run after 13, 08 mares, 10_prepara mares and 10_diagonais.js:
python scripts/14_desenha_mares.py
Writes topo_mundo_mares.svg, mapa_ligado_mares.html and dados/processados/mar_vizinhos.json.
Canals, bridges, Gibraltar and Hans Island are drawn as in the circle with seas (19_curvas_mares.py).
"""
import collections, importlib, itertools, json, math, pickle, sys
import numpy as np
import shapely, shapely.affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
sys.path.insert(0, "scripts")
from mares import MARES, NOMES_MARES
from paises import NOMES
retas = importlib.import_module("09_desenha_retas")
G = retas.saida
G.ANGLES = [0, -90, -45, 45]
OUT, RING, GAP = 999, 122, 11
EDGE = 61                      # the Pacific's width above, below and left: only the right side holds islands
# Pacific islands down the right side, roughly north to south
PACIFIC = ["PW", "FM", "MH", "NR", "KI", "SB", "TV", "VU", "FJ", "WS", "TO", "NZ"]
# island swaps (each keeps its size): Ireland and Cape Verde trade places, Cape Verde goes near Africa
SWAP = [("IE", "CV"), ("CV", "IE")]
# Shared islands: place inside the sea, as shares of its width and height
SHARED = {"CY": (.85, .6), "TL": (.5, .6), "IE": (.75, .25)}
MOVE_BORDER = {("DO", "HT"): 18}           # the first piece takes this much of the second, along their whole border
SHARE_W = {"TL": 2.0}          # width of a shared island's box, in island heights (default 1.7)
ISLAND = .9                    # first size tried for the islands, in typical pieces
ENCLAVE = {"VA": .75}          # size of a country inside a country, in typical pieces (default .56)
GROW = {"LI": 1.15}            # pieces widened into the neighbours they already touch, so the name is larger
# seas whose islands lie along a diagonal band: (angle of the boxes, width share)
PAC_TALL = .855   # Pacific islands but New Zealand: height, in Indian Ocean islands
PAC_WIDE = 73     # and width
BESIDE = {"SG": ("Malásia Peninsular (Malásia)", 26)}   # islands next to the piece a link joins them to, and extra gap
ALONG = {"o_ind": (45, 1.2), "m_sch": (-45, 1.2)}


def label_room(g, name):
    f = G.fit(g, name)
    return f[0] if f and f[1] is not None else 0


def islands(host, name, items, size, least=15, turn=0, round_=False, near={}):
    """Place squares (key, width share, wish x, wish y) inside a sea, near their true
    relative position, leaving the largest possible room for the sea's name. With turn, the
    boxes are laid along that angle (degrees): rectangles along a diagonal band. With round_, the
    room is tested for the disc inside each box, which packs closer."""
    full = host
    if turn:
        o = host.centroid
        X0, Y0, X1, Y1 = host.bounds
        wish = [shapely.affinity.rotate(shapely.Point(X0 + u * (X1 - X0), Y0 + v * (Y1 - Y0)), -turn, origin=o) for _, _, u, v in items]
        host = shapely.affinity.rotate(host, -turn, origin=o)
        x0, y0, x1, y1 = host.bounds
        items = [(k, s, (p.x - x0) / (x1 - x0), (p.y - y0) / (y1 - y0)) for (k, s, _, _), p in zip(items, wish)]
    back = (lambda g: shapely.affinity.rotate(g, turn, origin=o)) if turn else (lambda g: g)
    x0, y0, x1, y1 = host.bounds
    rng = np.random.default_rng(3)
    while size > least:
        spots = []
        for k, share, u, v in items:
            w, h = size * share, size
            X, Y = np.meshgrid(np.arange(x0 + w / 2, x1 - w / 2, 7), np.arange(y0 + h / 2, y1 - h / 2, 7))
            X, Y = X.ravel(), Y.ravel()
            if round_:
                b = shapely.buffer(shapely.points(X, Y), min(w, h) / 2 + GAP, quad_segs=8)
            else:
                b = shapely.box(X - w / 2 - GAP, Y - h / 2 - GAP, X + w / 2 + GAP, Y + h / 2 + GAP)
            ok = shapely.contains(host, b)
            far = np.hypot((X - x0) / (x1 - x0) - u, (Y - y0) / (y1 - y0) - v)
            if k in near and ok.any():         # only the spots nearest its wish, whatever room it leaves,
                lo = far[ok].min() + near[k] / (x1 - x0)   # but a little further off, for the link line
                ok &= (far >= lo) & (far <= lo + .06) if (ok & (far >= lo)).any() else far <= far[ok].min() + .06
            edge = shapely.distance(host.boundary, shapely.points(X[ok], Y[ok])) / (x1 - x0)
            spots.append((X[ok], Y[ok], far[ok], w, h, edge))
        tries = []
        if all(len(s[0]) for s in spots):
            for t in range(1500):
                got, cost = [None] * len(items), 0
                hug = rng.choice([0, 0, 1, 4])      # some tries keep to the coast, leaving the open water whole
                for i in rng.permutation(len(items)):
                    X, Y, far, w, h, edge = spots[i]
                    free = np.ones(len(X), bool)
                    for q in got:
                        if q and round_:
                            free &= np.hypot(X - q[0], Y - q[1]) >= (min(w, h) + min(q[2], q[3])) / 2 + GAP
                        elif q:
                            free &= (np.abs(X - q[0]) >= (w + q[2]) / 2 + GAP) | (np.abs(Y - q[1]) >= (h + q[3]) / 2 + GAP)
                    if not free.any():
                        break
                    j = np.flatnonzero(free)
                    j = j[np.argmin(far[j] + hug * edge[j] + rng.random(len(j)) * rng.choice([.05, .3, .8]))]
                    got[i] = (X[j], Y[j], w, h); cost += far[j]
                if all(got):
                    tries.append((cost / len(items), got))
        best = (-1, None)
        for cost, got in sorted(tries, key=lambda t: t[0])[:60]:
            b = [back(shapely.Point(x, y).buffer(min(w, h) / 2, 16) if round_ else box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)) for x, y, w, h in got]
            z = min(label_room(full.difference(unary_union(b)), name), 24) - 12 * cost
            if z > best[0]:
                best = (z, b)
        if best[0] > 7:
            if round_:                 # the box around each disc, as without round_
                best = (best[0], [box(*q.bounds) for q in best[1]])
            return dict(zip([i[0] for i in items], best[1]))
        size *= .92
    raise ValueError("sem espaco em " + name)


def contacts(poly):
    ids = sorted(poly); g = [poly[i] for i in ids]
    tree, got, over = shapely.STRtree(g), {}, 0
    for i in range(len(g)):
        for j in tree.query(g[i].buffer(.5)):
            if j > i:
                over += g[i].intersection(g[j]).area
                L = g[i].buffer(.05).intersection(g[j].boundary).length
                if L > .5:
                    got[(ids[i], ids[j])] = L
    return got, over


def main():
    d = pickle.load(open("dados/processados/orto_mares.pkl", "rb"))
    grid = pickle.load(open("dados/processados/mar_grade.pkl", "rb"))
    meta, P, l = grid["meta"], grid["pares"], grid["grade"]
    poly = retas.polygons_diagonal("dados/processados/mares.json", 0)
    side = json.load(open("dados/processados/mares_inicio.json"))["size"]
    code = {i: m["c"] for i, m in enumerate(meta, 1)}; code[OUT] = "o_pac"
    main_id = {m["c"]: i for i, m in enumerate(meta, 1) if not m["extra"]}
    typical = math.sqrt(np.median([g.area for g in poly.values()]))
    # true place of every island inside its host, from the geographic grid
    def share(i, host):
        y, x = np.where(l == i); Y, X = np.where(l == host)
        return (x.mean() - X.min()) / np.ptp(X), (y.mean() - Y.min()) / np.ptp(Y)
    def beside(i, host):                   # wish: the point of the sea nearest the piece it is linked to
        j = next(k for k, m in enumerate(meta, 1) if m["nome"] == BESIDE[code[i]][0])
        p = shapely.Point(shapely.shortest_line(poly[host], poly[j]).coords[0])
        x0, y0, x1, y1 = poly[host].bounds
        return (p.x - x0) / (x1 - x0), (p.y - y0) / (y1 - y0)
    inside = collections.defaultdict(list)
    for a, b in d["loops"]:
        i, host = (a, b) if b == OUT or b in poly else (b, a)
        inside[host].append(i)
    pac = inside.pop(OUT)
    assert sorted(code[i] for i in pac) == sorted(PACIFIC), sorted(code[i] for i in pac)
    pairs = {a: (b, h) for a, b, h in grid["grupos"]}
    for a, (b, h) in pairs.items():
        inside[h].append(a)
    new = {}
    for host, items in inside.items():
        if not meta[host - 1]["mar"]:
            for i in items:                    # country inside a country
                new[i] = retas.enclave(poly[host], typical * ENCLAVE.get(code[i], .56))
                poly[host] = poly[host].difference(new[i])
            continue
        turn, wide = ALONG.get(code[host], (0, 1.15))
        todo = [(i, SHARE_W.get(code[i], 1.7), *SHARED[code[i]]) if i in pairs
                else (i, wide, *beside(i, host)) if code[i] in BESIDE else (i, wide, *share(i, host)) for i in items]
        got = islands(poly[host], NOMES_MARES[code[host]]["pt"], todo, typical * ISLAND, turn=turn,
                      near={i: BESIDE[code[i]][1] for i in items if code[i] in BESIDE})
        for i, q in got.items():
            poly[host] = poly[host].difference(q)
            if i in pairs:
                x0, y0, x1, y1 = q.bounds; m = x0 + (x1 - x0) * .6
                if code[i] == "TL":            # West Timor lies to the west
                    m = x0 + (x1 - x0) * .5
                    new[pairs[i][0]], new[i] = box(x0, y0, m, y1), box(m, y0, x1, y1)
                else:
                    new[i], new[pairs[i][0]] = box(x0, y0, m, y1), box(m, y0, x1, y1)
            else:
                new[i] = q
        print(NOMES_MARES[code[host]]["pt"], len(items), "ilhas")
    M19 = importlib.import_module("19_curvas_mares")
    seas_of = {i: h for h, items in inside.items() if meta[h - 1]["mar"] for i in items}
    whole = lambda i: unary_union([new[i]] + ([new[pairs[i][0]]] if i in pairs else []))
    centre = {c: whole(main_id[c]).centroid for c, _ in SWAP}
    assert len({seas_of[main_id[c]] for c, _ in SWAP}) == 1, "as ilhas trocadas nao estao no mesmo mar"
    moved = [j for c, _ in SWAP for j in [main_id[c]] + ([pairs[main_id[c]][0]] if main_id[c] in pairs else [])]
    sea = seas_of[main_id[SWAP[0][0]]]
    before = unary_union([new[j] for j in moved])
    for c, to in SWAP:
        i = main_id[c]
        dx, dy = centre[to].x - centre[c].x, centre[to].y - centre[c].y
        for j in [i] + ([pairs[i][0]] if i in pairs else []):
            new[j] = shapely.affinity.translate(new[j], dx, dy)
    poly[sea] = poly[sea].union(before).difference(unary_union([new[j] for j in moved]))   # the sea fills the old places
    poly.update(new)
    M19.ireland_near(poly, code, main_id, pairs, False)
    ind = main_id["o_ind"]
    small = float(np.median([math.sqrt(new[i].area) for i, h in seas_of.items() if h == ind and i not in pairs]))
    tiny = min(new[i].bounds[2] - new[i].bounds[0] for i in seas_of if i not in pairs)
    M19.gibraltar(poly, meta, main_id, box(-tiny / 2, -tiny / 2, tiny / 2, tiny / 2))
    M19.hans(poly, meta, main_id)
    M19.move_border(poly, main_id, MOVE_BORDER)
    for c, k in GROW.items():
        i = main_id[c]; g = poly[i]
        x0, y0, x1, y1 = g.bounds; cx, half = (x0 + x1) / 2, (x1 - x0) / 2 * k
        big = box(cx - half, y0, cx + half, y1)
        take = big.difference(g)
        hosts = [j for j in poly if j != i and poly[j].intersection(take).area > 1e-6]
        assert all(poly[j].distance(g) < .1 and not meta[j - 1]["mar"] for j in hosts), c
        assert take.difference(unary_union([poly[j] for j in hosts])).area < 1e-6, c
        for j in hosts:
            poly[j] = poly[j].difference(take)
            assert poly[j].geom_type == "Polygon", c
        poly[i] = big
    ring = box(-EDGE, -EDGE, side + RING, side + EDGE).difference(unary_union(list(poly.values())).buffer(.02, join_style=2).buffer(-.02, join_style=2))
    ring = max(getattr(ring, "geoms", [ring]), key=lambda q: q.area)
    # close together beside Australia, about as big as the Indian Ocean islands and as wide as the
    # Pacific's right side allows, so a long name fits on one line; New Zealand 84 tall
    # every island but New Zealand halfway between the first size (square, Indian Ocean size) and the widest
    w = [84 if c == "NZ" else PAC_TALL * small for c in PACIFIC]
    wide = RING - 26
    gap = small * .3
    run = sum(w) + gap * (len(w) - 1)
    lo, hi = -EDGE + 14, side + EDGE - 14
    # New Zealand just below Australia, every other island above it
    assert PACIFIC[-1] == "NZ"
    at = min(max(poly[main_id["AU"]].bounds[3] + 2 * gap - (run - w[-1]), lo), hi - run)
    x = side + RING / 2 - 4
    for c, wc in zip(PACIFIC, w):
        y = at + wc / 2
        at += wc + gap
        half = wide / 2 if c == "NZ" else PAC_WIDE / 2
        q = box(x - half, y - wc / 2, x + half, y + wc / 2)
        assert ring.contains(q.buffer(8)), c
        poly[main_id[c]] = q; ring = ring.difference(q)
    poly[OUT] = ring
    got, over = contacts(poly)
    nm = lambda i: code[i] if i == OUT or not meta[i - 1]["extra"] else meta[i - 1]["nome"]
    names = lambda s: sorted(f"{nm(a)}-{nm(b)}" for a, b in s)
    ok = set(got) == set(P) and over < .01 and len(poly) == len(meta)          # the Pacific counts twice in meta: no
    print("pecas", len(poly), "contatos", len(got), "de", len(P), "FALTAM", names(set(P) - set(got)), "SOBRAM", names(set(got) - set(P)), "sobreposicao", round(over, 4))
    print("mais curtos", sorted((round(v, 1), nm(a) + "-" + nm(b)) for (a, b), v in got.items())[:8])
    land = {frozenset((code[a], code[b])) for a, b in got if code[a] in NOMES and code[b] in NOMES and code[a] != code[b]}
    print("fronteiras terrestres", len(land), "de", len(G.D["target"]), land == G.D["target"])
    dry = {c for c in NOMES if not any(code[a] == c and code[b] in MARES or code[b] == c and code[a] in MARES for a, b in got)}
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    ok = ok and land == G.D["target"] and dry == {c["cca2"] for c in raw if c["landlocked"]} & set(NOMES) | {"XK"}
    print("AUDITORIA", "OK" if ok else "COM PROBLEMAS", "| sem litoral", len(dry))
    near = {s: dict(c=set(), m=set()) for s in MARES}
    for a, b in got:
        for s, o in ((code[a], code[b]), (code[b], code[a])):
            if s in MARES and o:
                near[s]["m" if o in MARES else "c"].add(o)
    json.dump({s: {k: sorted(x) for k, x in v.items()} for s, v in near.items()}, open("dados/processados/mar_vizinhos.json", "w"))
    print("pares pais-mar", sum(len(v["c"]) for v in near.values()), "mar-mar", sum(len(v["m"]) for v in near.values()) // 2)
    pieces = [dict(c=m["c"], nome=m["nome"], geom=poly[i], extra=m["extra"]) for i, m in enumerate(meta, 1) if m["c"] and not m["mar"]]
    lake = next(poly[i] for i, m in enumerate(meta, 1) if not m["c"])
    body = G.topo(pieces, lake)
    water, text = "", ""
    for i, g in poly.items():
        s = code[i]
        if s in MARES:
            n = NOMES_MARES[s]["pt"]
            water += f'<g class="mar {MARES[s][0]}" data-m="{s}"><title>{n}</title><path d="{G.path(g)}"/></g>'
            z, x, y, a, lines = G.fit(box(60, -EDGE, side - 60, -4) if s == "o_pac" else g, n, 44)
            z *= .94; y0 = y - (len(lines) - 1) * .56 * z + .35 * z
            tr = f' transform="rotate({a} {x:.1f} {y:.1f})"' if a else ""
            text += f'<text class="nomemar" font-size="{z:.1f}"{tr}>' + "".join(f'<tspan x="{x:.1f}" y="{y0 + j * 1.12 * z:.1f}">{t}</tspan>' for j, t in enumerate(lines)) + "</text>"
    body = body.replace("</defs>", "</defs>" + water, 1)[:-4] + text + "</g>"
    extra = M19.canals(poly, code, main_id, low={"PA": .78}) + M19.links(poly, code, meta, main_id)
    body = body.replace('<g class="nomes">', extra + '<g class="nomes">', 1)
    G.save(("topo_mundo_mares", "mapa_ligado_mares"), f"{-EDGE - 8:.0f} {-EDGE - 8:.0f} {side + EDGE + RING + 16:.0f} {side + 2 * EDGE + 16:.0f}", body,
           "Quem faz fronteira com quem, e quem tem costa em qual mar. Tamanho, forma e distância não significam nada.",
           "O oceano Pacífico cerca todo o resto.", retas.CREDITO,
           css=retas.CSS + "\n.mar{stroke:#1c2b4a;stroke-width:2.4;stroke-linejoin:miter}.mar.oceano{fill:#2c4c8e}.mar{fill:#3b5da3}.nomes .nomemar{fill:#fff;font-style:italic}" + M19.LINES_CSS)


if __name__ == "__main__":
    main()
