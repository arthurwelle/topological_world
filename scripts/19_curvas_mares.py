"""Circle with seas, drawn with free curves: the square with seas taken into a disc.

The junctions of the square with seas (script 10) are carried into a disc. Each border
between two junctions is then drawn again as a curve:
  arcos  - one circular arc through its two ends and the middle of the old line;
  curvas - like arcos, but straight borders bend too (at least 12% of their length);
  suaves - the old line, rounded (corner cutting).
Where two new curves would cross, both are flattened step by step, back to the old line
if needed. Islands become small discs, the Pacific is the outer ring. Same audit as 14.
Run after 14: python scripts/19_curvas_mares.py arcos|curvas|suaves
Writes topo_mundo_mares_<style>.svg and mapa_ligado_mares_<style>.html.
"""
import collections, importlib, json, math, pickle, sys
import numpy as np
import shapely, shapely.affinity, shapely.ops
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
sys.path.insert(0, "scripts")
from mares import MARES, NOMES_MARES
from paises import NOMES
retas = importlib.import_module("09_desenha_retas")
M14 = importlib.import_module("14_desenha_mares")
G = retas.saida
OUT, RING = 999, 120
# islands moved round inside the Atlantic: each one takes the place of the next
# (Ireland near the British pieces, Cape Verde near Africa)
SWAP = [("IE", "BS"), ("BS", "CV"), ("CV", "IE")]
CANALS = {"PA": ("Canal do Panamá", "m_car", "o_pac"), "EG": ("Canal de Suez", "m_med", "m_ver")}
# links by bridge or tunnel between two countries: not borders, drawn as dotted lines
# (country, country, name, seas it may cross: None = any)
LINKS = [("GB", "FR", "Eurotúnel", ("m_nor",)), ("DK", "SE", "Ponte do Øresund", None),
         ("BH", "SA", "Ponte Rei Fahd", None), ("SG", "Malásia Peninsular (Malásia)", "Passagens de Johor", None)]
# islands shared by two countries drawn as one small disc: (piece, piece, width in smallest islands)
SMALL_SHARED = [("Saint-Martin (França)", "Sint Maarten (Países Baixos)", 1.9)]
# pieces between two seas drawn as small as the islands around them: (code, width in smallest islands)
SMALL_FACES = [("AG", 1.25), ("BB", 1.15)]
BIG_PACIFIC = {"NZ": 2}                    # Pacific islands drawn larger than the rest
WARP = ("m_okh", 22, 30)                  # thin sea on the rim, how far the land beside it moves in, half-width in degrees
WARP_AT = None
MOVE_BORDER = {}                          # e.g. {("DO", "HT"): 6}: the first piece takes this much of the second, along their whole border
# Ireland beside Great Britain: the option used by each map (square, circle); env TOPO_IE=0 leaves Ireland where the placer put it
IE_CHOICE = {False: "2", True: "1"}
SL = range(-200, 201, 20)
IE_OPTIONS = {"1": dict(k=1.0, least=1.0, push=True, close=20, slide=SL),    # Britain slides along the North Sea, Ireland as it is
              "2": dict(k=.85, least=.85, push=True, close=20, slide=SL),   # Ireland a little smaller
              "3": dict(k=.7, least=.7, push=True, close=20, slide=SL,      # square: smaller still; circle: larger
                        circle=dict(k=1.3, least=1.3))}
LK_ON_LINE = True                          # the bay/ocean border drawn straight, end to end, and Sri Lanka laid across it
INTO = {}                                  # e.g. {"m_okh": ("RU", 34, 170)}: thin seas on the rim made thicker: a band of a large neighbour along the rim
                                          # (neighbour, band thickness, reach along the rim), so the name is larger
HANS_GROW = 0                             # Hans Island with Greenland made larger into the seas around them (0: as drawn)
PAC_SIZE = 1.0                            # Pacific islands, in Indian Ocean islands; New Zealand stays as large as the ring allows
PAC_DOWN = 12                             # degrees the Pacific chain moves south, away from Russia
# seas whose islands are made larger: first size tried, in typical pieces (elsewhere .7, placed as boxes)
ISLAND = {"o_ind": 1.0, "m_car": 1.0, "m_ido": 1.0}
DRY = {0, OUT}                             # the outside of the square
LEVELS = [1, .7, .45, .25, 0, None]        # bulge kept; 0 = chord, None = the old line


FRAME = (0, 1)                             # low and high coordinate of the square's rim, set in main


def largest(g):
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def to_disc(p, side, R):
    """Square onto disc (elliptical grid mapping): the rim of the square lands on the circle."""
    lo, hi = FRAME
    c, h = (lo + hi) / 2, (hi - lo) / 2
    u, v = (p[:, 0] - c) / h, (p[:, 1] - c) / h
    u, v = np.clip(u, -1, 1), np.clip(v, -1, 1)
    return warp(np.c_[u * np.sqrt(1 - v * v / 2), v * np.sqrt(1 - u * u / 2)] * R, R)


def warp(q, R):
    """Land beside a thin sea on the rim moved a little towards the centre, along each radius: the
    circle and the middle of the disc stay, nothing crosses, so every border is kept and the sea,
    between the land and the circle, grows."""
    if WARP_AT is None:
        return q
    _, d, half = WARP
    r = np.hypot(q[:, 0], q[:, 1])
    t = np.arctan2(q[:, 1], q[:, 0])
    w = np.clip(1 - np.abs((t - WARP_AT + np.pi) % (2 * np.pi) - np.pi) / math.radians(half), 0, 1)
    s = np.clip((r / R - .45) / .5, 0, 1)
    rim = np.clip((R - r) / 3, 0, 1)                        # the circle itself does not move
    k = 1 - d * (w * w * (3 - 2 * w)) * (s * s * (3 - 2 * s)) * rim / np.maximum(r, 1e-9)
    return q * k[:, None]


def dense(p, step=4):
    out = [p[:1]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        out.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    return np.vstack(out)


def arc(a, m, b, keep, n=None):
    """Arc from a to b whose middle is m, with its bulge scaled by keep."""
    c = (a + b) / 2
    chord = b - a
    L = np.hypot(*chord)
    nrm = np.array([-chord[1], chord[0]]) / L
    h = float(np.dot(m - c, nrm)) * keep  # signed bulge
    if abs(h) < 1e-3 * L:
        return np.vstack([a, b])
    # circle through a, b with sagitta h
    r = (L * L / 4 + h * h) / (2 * h)
    o = c + nrm * (h - r)
    a0 = math.atan2(*(a - o)[::-1]); a1 = math.atan2(*(b - o)[::-1])
    mid = math.atan2(*((c + nrm * h) - o)[::-1])
    d = (a1 - a0) % (2 * math.pi)
    if not ((mid - a0) % (2 * math.pi) < d):
        d -= 2 * math.pi
    t = np.linspace(0, 1, n or max(6, int(abs(d * r) / 5)))
    ang = a0 + d * t
    q = o + abs(r) * np.c_[np.cos(ang), np.sin(ang)]
    q[0], q[-1] = a, b
    return q


def chaikin(p, keep, rounds=5):
    """Corner cutting with fixed ends; keep scales how far the corners are cut."""
    if keep is None:
        return p
    q = p
    for _ in range(rounds):
        a, b = q[:-1], q[1:]
        cut = .25 * keep
        mid = np.empty((2 * len(a), 2))
        mid[0::2], mid[1::2] = a + (b - a) * cut, a + (b - a) * (1 - cut)
        q = np.vstack([q[:1], mid[1:-1], q[-1:]]) if len(a) > 1 else q
    if keep == 0:
        return np.vstack([p[0], p[-1]]) if len(p) == 2 else q
    return q


def chains(segs):
    """Borders between junctions: list of (node list, right face, left face)."""
    nb = collections.defaultdict(list)
    for u, v, r, l in segs:
        nb[u].append((v, r, l)); nb[v].append((u, l, r))
    junction = {n for n, e in nb.items() if len(e) != 2}
    seen, out = set(), []
    def walk(u, v, r, l):
        path = [u, v]; seen.add((u, v)); seen.add((v, u))
        while path[-1] not in junction and path[-1] != path[0]:
            a, b = path[-2], path[-1]
            w = next(t for t, _, _ in nb[b] if t != a)
            seen.add((b, w)); seen.add((w, b)); path.append(w)
        return path
    for u in sorted(junction):
        for v, r, l in nb[u]:
            if (u, v) not in seen:
                out.append((walk(u, v, r, l), r, l))
    for u in sorted(nb):
        for v, r, l in nb[u]:
            if (u, v) not in seen:
                out.append((walk(u, v, r, l), r, l))
    return out


def main(style):
    d = json.load(open("dados/processados/mares.json"))
    o = pickle.load(open("dados/processados/orto_mares.pkl", "rb"))
    grid = pickle.load(open("dados/processados/mar_grade.pkl", "rb"))
    meta, P, l = grid["meta"], grid["pares"], grid["grade"]
    side = json.load(open("dados/processados/mares_inicio.json"))["size"]
    global FRAME
    R = side / 2 * 1.08
    XY = np.column_stack([d["x"], d["y"]])
    rimnodes = {n for u, v, r, lf in d["segs"] if (r in DRY) != (lf in DRY) for n in (u, v)}
    FRAME = (XY[list(rimnodes)].min(), XY[list(rimnodes)].max())
    global WARP_AT
    WARP_AT = None
    if WARP:                                   # where the thin sea is, on the disc before the move
        f = next(i for i, m in enumerate(meta, 1) if m["c"] == WARP[0] and not m["extra"])
        g = retas.polygons_diagonal("dados/processados/mares.json", 0)[f]
        c = Polygon(dense_ring(g, side, R)).centroid
        WARP_AT = math.atan2(c.y, c.x)
    snap = {n: q / np.hypot(*q) * R for n, q in zip(rimnodes, to_disc(XY[list(rimnodes)], side, R))}
    pts = to_disc(np.column_stack([d["x"], d["y"]]), side, R)
    code = {i: m["c"] for i, m in enumerate(meta, 1)}; code[OUT] = "o_pac"
    main_id = {m["c"]: i for i, m in enumerate(meta, 1) if not m["extra"]}
    old_faces = {f: Polygon(to_disc(np.asarray(g.exterior.coords), side, R) if False else dense_ring(g, side, R))
                 for f, g in retas.polygons_diagonal("dados/processados/mares.json", 0).items()}
    # every border between junctions, the old line carried into the disc
    lines = []
    for path, r, lf in chains(d["segs"]):
        if r in DRY and lf in DRY:            # between the two outsides: no border
            continue
        old = to_disc(dense(XY[path]), side, R)
        for k in (0, -1):                     # junctions on the rim sit on the circle
            if path[k] in snap:
                old[k] = snap[path[k]]
        rim = r in DRY or lf in DRY
        corners = to_disc(XY[path], side, R)  # only the bends: what the rounding works on
        corners[0], corners[-1] = old[0], old[-1]
        lines.append(dict(old=old, corners=corners, rim=rim, ends=(path[0], path[-1]), faces=(r, lf), level=0))

    def shape(c):
        old = c["old"]
        if c["rim"]:                           # on the circle
            a = np.arctan2(old[:, 1], old[:, 0])
            a = np.unwrap(a)
            t = np.linspace(a[0], a[-1], max(2, int(abs(a[-1] - a[0]) * R / 4)))
            q = R * np.c_[np.cos(t), np.sin(t)]; q[0], q[-1] = old[0], old[-1]
            return q
        keep = LEVELS[c["level"]]
        if keep is None:
            return old
        if style in ("arcos", "curvas") and c["ends"][0] != c["ends"][1]:
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(old, axis=0).T))]
            m = np.array([np.interp(s[-1] / 2, s, old[:, 0]), np.interp(s[-1] / 2, s, old[:, 1])])
            if style == "curvas":              # every border bends, at least a little
                a, b = old[0], old[-1]
                L = np.hypot(*(b - a)); nrm = np.array([a[1] - b[1], b[0] - a[0]]) / L
                h = float(np.dot(m - (a + b) / 2, nrm))
                sign = np.sign(h) if abs(h) > 1e-6 else (1 if c["ends"][0] % 2 else -1)
                m = (a + b) / 2 + nrm * sign * max(abs(h), .12 * L)
            return arc(old[0], m, old[-1], keep)
        q = chaikin(c["corners"], keep if keep else .02)
        return dense(q, 3) if len(q) > 2 else old

    for it in range(len(LEVELS) + 2):
        geo = [LineString(shape(c)) for c in lines]
        tree, bad = shapely.STRtree(geo), set()
        for i, g in enumerate(geo):
            for j in tree.query(g):
                if j <= i:
                    continue
                x = g.intersection(geo[j])
                if x.is_empty:
                    continue
                ends = shapely.MultiPoint([g.coords[0], g.coords[-1]]).buffer(1e-6)
                if not x.difference(ends).is_empty:
                    bad |= {i, j}
                    if it == len(LEVELS) + 1:
                        print("  ", i, j, lines[i]["rim"], lines[j]["rim"], lines[i]["ends"], lines[j]["ends"], x.geom_type, round(x.length, 2))
        for i, g in enumerate(geo):           # a curve may not cross itself either
            if not g.is_simple:
                bad.add(i)
        print("rodada", it, "cruzamentos", len(bad))
        if not bad:
            break
        for i in bad:
            lines[i]["level"] = min(lines[i]["level"] + 1, len(LEVELS) - 1)
    assert not bad, "curvas ainda se cruzam"
    print("curvas por nivel", collections.Counter(c["level"] for c in lines))
    # faces again, matched to the old ones by overlap
    # each face walks round its own borders: right side forwards, left side backwards
    sides = collections.defaultdict(list)
    for c, g in zip(lines, geo):
        q = np.asarray(g.coords)
        if c["faces"][0] not in DRY:
            sides[c["faces"][0]].append(q)
        if c["faces"][1] not in DRY:
            sides[c["faces"][1]].append(q[::-1])
    poly = {}
    for f, parts in sides.items():
        start = {tuple(np.round(q[0], 6)): q for q in parts}
        assert len(start) == len(parts), f
        q = parts[0]; ring = [q]
        while len(ring) < len(parts):
            q = start[tuple(np.round(q[-1], 6))]; ring.append(q)
        assert np.allclose(ring[-1][-1], ring[0][0]), f
        g = Polygon(np.vstack([r[:-1] for r in ring]))
        assert g.is_valid, meta[f - 1]["nome"]
        poly[f] = g
    typical = math.sqrt(np.median([g.area for g in poly.values()]))

    def share(i, host):
        y, x = np.where(l == i); Y, X = np.where(l == host)
        return (x.mean() - X.min()) / np.ptp(X), (y.mean() - Y.min()) / np.ptp(Y)

    def clear(c, sea, gap=9):
        """Move a disc the least needed so it keeps `gap` from the sea's edges and earlier islands."""
        p, r = c.centroid, (c.bounds[2] - c.bounds[0]) / 2
        edge = sea.boundary
        if edge.distance(p) >= r + gap:
            return c
        best = None
        for dx in np.arange(-r, r + .1, .5):
            for dy in np.arange(-r, r + .1, .5):
                q = Point(p.x + dx, p.y + dy)
                if sea.contains(q) and edge.distance(q) >= r + gap and (best is None or np.hypot(dx, dy) < best[0]):
                    best = (np.hypot(dx, dy), q)
        return best[1].buffer(r, 32) if best else c

    def disc_in(q):
        x0, y0, x1, y1 = q.bounds
        return Point((x0 + x1) / 2, (y0 + y1) / 2).buffer(min(x1 - x0, y1 - y0) / 2, 32)

    inside = collections.defaultdict(list)
    for a, b in o["loops"]:
        i, host = (a, b) if b == OUT or b in poly else (b, a)
        inside[host].append(i)
    pac = inside.pop(OUT)
    pairs = {a: (b, h) for a, b, h in grid["grupos"]}
    for a, (b, h) in pairs.items():
        inside[h].append(a)
    new = {}
    for host, items in inside.items():
        if not meta[host - 1]["mar"]:
            for i in items:                    # country inside a country
                q = disc_in(retas.enclave(poly[host], typical * M14.ENCLAVE.get(code[i], .56)))
                new[i] = q; poly[host] = poly[host].difference(q)
            continue
        todo = [(i, 1.0, *M14.SHARED[code[i]]) if i in pairs else (i, 1.0, *share(i, host)) for i in items]
        got = M14.islands(poly[host], NOMES_MARES[code[host]]["pt"], todo, typical * ISLAND.get(code[host], .7), 8, round_=code[host] in ISLAND)
        for i, q in got.items():
            c = clear(disc_in(q), poly[host])
            poly[host] = poly[host].difference(c)
            if i in pairs:                     # shared island: one disc, cut in two
                x0, y0, x1, y1 = c.bounds
                m = x0 + (x1 - x0) * (.4 if code[i] == "TL" else .6)
                a, b = c.intersection(box(x0 - 1, y0 - 1, m, y1 + 1)), c.intersection(box(m, y0 - 1, x1 + 1, y1 + 1))
                new[i], new[pairs[i][0]] = (b, a) if code[i] == "TL" else (a, b)
            else:
                new[i] = c
        print(NOMES_MARES[code[host]]["pt"], len(items), "ilhas")
    seas_of = {i: h for h, items in inside.items() if meta[h - 1]["mar"] for i in items}
    small = min(new[i].bounds[2] - new[i].bounds[0] for i in seas_of if i not in pairs)
    # shared islands and the small faces between two seas made small: the sea takes back the rest
    nid = lambda n: next(i for i in poly if i != OUT and meta[i - 1]["nome"] == n)
    for group, k in [((nid(n1), nid(n2)), k) for n1, n2, k in SMALL_SHARED] + [((main_id[c],), k) for c, k in SMALL_FACES]:
        both = unary_union([poly[i] for i in group])
        f = min(1, k * small / (both.bounds[2] - both.bounds[0]))
        wet = [j for j in poly if j not in group and (j == OUT or meta[j - 1]["mar"]) and poly[j].distance(both) < .5]
        coast = {j: both.boundary.intersection(poly[j].buffer(.5)) for j in wet}
        if len(wet) == 2:                      # shrink toward where the two seas meet on its coast
            p1, p2 = shapely.ops.nearest_points(*coast.values())
            c = Point((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)
        else:
            c = both.centroid
        for i in group:                        # shrunk toward a point of its rim, a curved face may poke out: keep it inside
            g = shapely.affinity.scale(poly[i], f, f, origin=c).intersection(both)
            poly[i] = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
        freed = both.difference(unary_union([poly[i] for i in group]))
        pts = [(q, j) for j in wet for g in getattr(coast[j], "geoms", [coast[j]])
               for q in (g.interpolate(t) for t in np.arange(0, g.length, .5))]
        cells = shapely.voronoi_polygons(shapely.MultiPoint([q for q, _ in pts]), extend_to=both.buffer(5))
        got = {}
        for j in wet:                          # every bit of freed ground goes to the nearer sea
            mine = unary_union([cl for cl in cells.geoms for q, k in pts if k == j and cl.contains(q)])
            got[j] = freed.intersection(mine)
        bits = [b for j in wet for b in getattr(got[j], "geoms", [got[j]]) if b.geom_type == "Polygon" and b.area > 1e-6]
        for b in bits:                         # a bit cut off from its sea joins the sea it touches most
            j = max(wet, key=lambda j: b.buffer(.05).intersection(poly[j].boundary).length)
            poly[j] = poly[j].union(b)
        for j in wet:
            poly[j] = max(getattr(poly[j], "geoms", [poly[j]]), key=lambda q: q.area)
    gibraltar(poly, meta, main_id, Point(0, 0).buffer(small / 2, 32))
    # the swaps: every island keeps the size of its group, only the places change
    whole = lambda i: unary_union([new[i]] + ([new[pairs[i][0]]] if i in pairs else []))
    centre = {c: whole(main_id[c]).centroid for c, _ in SWAP}
    assert len({seas_of[main_id[c]] for c, _ in SWAP}) == 1, "as ilhas trocadas nao estao no mesmo mar"
    for c, to in SWAP:
        i = main_id[c]
        dx, dy = centre[to].x - centre[c].x, centre[to].y - centre[c].y
        for j in [i] + ([pairs[i][0]] if i in pairs else []):
            new[j] = shapely.affinity.translate(new[j], dx, dy)
    poly.update(new)
    ireland_near(poly, code, main_id, pairs, True)
    # Sri Lanka: on the Bay of Bengal's edge but as far from the Arabian Sea as the ocean allows,
    # so it is not read as touching it
    lk, ind, ben, ara = (main_id[k] for k in ("LK", "o_ind", "m_ben", "m_ara"))
    sea = unary_union([poly[ind], poly[lk]])
    r0 = (poly[lk].bounds[2] - poly[lk].bounds[0]) / 2
    best = None
    for r in (r0, r0 * .85, r0 * .7, r0 * .55):   # Sri Lanka is a face here; smaller if it must be to fit
        room = sea.buffer(-2).union(poly[ben].buffer(r + .5))   # a gap to every piece but the bay
        x0, y0, x1, y1 = poly[ben].buffer(r + 1).bounds
        for x in np.arange(x0, x1, .5):
            for y in np.arange(y0, y1, .5):
                c = Point(x, y)
                if abs(c.distance(poly[ben]) - r) > .8 or not room.contains(c.buffer(r)):
                    continue
                d = c.distance(poly[ara]) - r
                if d > 12 and (best is None or d > best[0]):
                    best = (d, c, r)
        if best:
            break
    print("Sri Lanka: distancia do Mar Arabico", round(poly[lk].distance(poly[ara]), 1), "->", best and (round(best[0], 1), round(best[2] / r0, 2)))
    if best:
        g = best[1].buffer(best[2], 32).difference(poly[ben])
        poly[lk] = g; poly[ind] = sea.difference(g)
        if LK_ON_LINE:
            straight_bay(poly, ind, ben, lk, ara, best[1], best[2])
    for c, (h, d, reach) in INTO.items():  # the neighbour gives a band of its rim, away from every other piece
        i, h = main_id[c], main_id[h]
        others = unary_union([g for j, g in poly.items() if j not in (i, h)])
        band = Point(0, 0).buffer(R + 1, 256).difference(Point(0, 0).buffer(R - d, 256))
        grow = band.intersection(poly[h]).intersection(poly[i].buffer(reach)).difference(others.buffer(8))
        g = poly[i].union(grow).buffer(-6).buffer(6).union(poly[i])   # no thin hooks into the neighbour
        g = g.union(g.buffer(10).buffer(-10).intersection(poly[h]).difference(others.buffer(8)))   # nor notches
        poly[i] = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
        g = poly[h].difference(poly[i])
        poly[h] = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    # Pacific islands around the right side of the ring, north to south
    ring = Point(0, 0).buffer(R + RING, 256).difference(unary_union(list(poly.values())).buffer(.02).buffer(-.02))
    ring = max(getattr(ring, "geoms", [ring]), key=lambda q: q.area)
    # a little larger than the islands of the Indian Ocean, close together, beside Australia
    ind = main_id["o_ind"]
    size = PAC_SIZE * float(np.median([new[i].bounds[2] - new[i].bounds[0] for i, h in seas_of.items() if h == ind]))
    order = M14.PACIFIC
    rr = R + RING / 2
    aus = poly[main_id["AU"]].centroid
    # New Zealand level with Australia's southern end, every other island above it
    mid = math.atan2(aus.y, aus.x)
    low = max((math.atan2(y, x) for x, y in poly[main_id["AU"]].exterior.coords),
              key=lambda t: (t - mid + math.pi) % (2 * math.pi))
    w = [min(size * BIG_PACIFIC.get(c, 1), RING - 14) for c in order]
    gap = size * .3
    assert order[-1] == "NZ"
    at = -(sum(w[:-1]) + gap * (len(w) - 1) + w[-1] / 2)  # arc length from New Zealand's centre, along the ring
    for c, wc in zip(order, w):
        a = low + math.radians(PAC_DOWN) + (at + wc / 2) / rr
        at += wc + gap
        q = Point(rr * math.cos(a), rr * math.sin(a)).buffer(wc / 2, 32)
        assert ring.contains(q.buffer(6)), c
        poly[main_id[c]] = q; ring = ring.difference(q)
    poly[OUT] = ring
    hans(poly, meta, main_id, HANS_GROW)
    move_border(poly, main_id, MOVE_BORDER)
    print("Sri Lanka toca", sorted(code[j] for j in poly if j != main_id["LK"] and poly[j].distance(poly[main_id["LK"]]) < .3))
    # lighter files: fewer points, with shared borders kept identical on both sides
    ids = [i for i in poly if i != OUT]
    poly = dict(zip(ids, shapely.coverage_simplify([poly[i] for i in ids], .3)))
    ring = Point(0, 0).buffer(R + RING, 256).difference(unary_union(list(poly.values())))
    poly[OUT] = max(getattr(ring, "geoms", [ring]), key=lambda q: q.area)
    poly = {i: shapely.set_precision(g, .01) for i, g in poly.items()}
    got, over = M14.contacts(poly)
    nm = lambda i: code[i] if i == OUT or not meta[i - 1]["extra"] else meta[i - 1]["nome"]
    names = lambda s: sorted(f"{nm(a)}-{nm(b)}" for a, b in s)
    ok = set(got) == set(P) and over < .5 and len(poly) == len(meta)
    print("pecas", len(poly), "contatos", len(got), "de", len(P), "FALTAM", names(set(P) - set(got)), "SOBRAM", names(set(got) - set(P)), "sobreposicao", round(over, 3))
    print("mais curtos", sorted((round(v, 1), nm(a) + "-" + nm(b)) for (a, b), v in got.items())[:8])
    land = {frozenset((code[a], code[b])) for a, b in got if code[a] in NOMES and code[b] in NOMES and code[a] != code[b]}
    print("fronteiras terrestres", len(land), "de", len(G.D["target"]), land == G.D["target"])
    dry = {c for c in NOMES if not any(code[a] == c and code[b] in MARES or code[b] == c and code[a] in MARES for a, b in got)}
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    want = {c["cca2"] for c in raw if c["landlocked"]} & set(NOMES) | {"XK"}
    print("litoral: faltam", sorted(want - dry), "sobram", sorted(dry - want))
    ok = ok and land == G.D["target"] and dry == want
    print("AUDITORIA", "OK" if ok else "COM PROBLEMAS")
    pieces = [dict(c=m["c"], nome=m["nome"], geom=poly[i], extra=m["extra"]) for i, m in enumerate(meta, 1) if m["c"] and not m["mar"]]
    lake = next(poly[i] for i, m in enumerate(meta, 1) if not m["c"])
    G.ANGLES, G.CENTRE = list(range(-90, 90, 15)), False
    body = G.topo(pieces, lake)
    extra = canals(poly, code, main_id) + links(poly, code, meta, main_id)
    body = body.replace('<g class="nomes">', extra + '<g class="nomes">', 1)
    water, text = "", ""
    for i, g in poly.items():
        s = code[i]
        if s in MARES:
            n = NOMES_MARES[s]["pt"]
            water += f'<g class="mar {MARES[s][0]}" data-m="{s}"><title>{n}</title><path d="{G.path(g)}"/></g>'
            z, x, y, a, lines_ = G.fit(g, n, 44)
            z *= .94; y0 = y - (len(lines_) - 1) * .56 * z + .35 * z
            tr = f' transform="rotate({a} {x:.1f} {y:.1f})"' if a else ""
            text += f'<text class="nomemar" font-size="{z:.1f}"{tr}>' + "".join(f'<tspan x="{x:.1f}" y="{y0 + j * 1.12 * z:.1f}">{t}</tspan>' for j, t in enumerate(lines_)) + "</text>"
    body = body.replace("</defs>", "</defs>" + water, 1)[:-4] + text + "</g>"
    a = R + RING + 8
    G.save((f"topo_mundo_mares_{style}", f"mapa_ligado_mares_{style}"), f"{-a:.0f} {-a:.0f} {2 * a:.0f} {2 * a:.0f}", body,
           "Quem faz fronteira com quem, e quem tem costa em qual mar. Tamanho, forma e distância não significam nada.",
           "O oceano Pacífico é o anel de fora.", retas.CREDITO,
           css=retas.CSS + "\n.mar{stroke:#1c2b4a;stroke-width:2.4;stroke-linejoin:round}.pais{stroke-linejoin:round}.mar.oceano{fill:#2c4c8e}.mar{fill:#3b5da3}.nomes .nomemar{fill:#fff;font-style:italic}" + LINES_CSS)
    return ok


LINES_CSS = ("\n.canal,.ponte{fill:none;stroke-linecap:round;pointer-events:none}"
             ".canal{stroke:#2f6fe4;stroke-width:3;stroke-dasharray:.1 6}"
             ".ponte{stroke:#c9ccd3;stroke-width:2.6;stroke-dasharray:.1 6}")


def gibraltar(poly, meta, main_id, mark):
    """Gibraltar is a face between Spain and two seas: its ground goes to Spain, then `mark`
    (a small disc or square, centred on 0 0) sits where Spain's coast passes from one sea to the other."""
    gi = next(i for i in poly if i != OUT and meta[i - 1]["nome"].startswith("Gibraltar"))
    es = main_id["ES"]
    wet = [j for j in poly if j != gi and (j == OUT or meta[j - 1]["mar"]) and poly[j].distance(poly[gi]) < .5]
    assert len(wet) == 2, wet
    spain = unary_union([poly[es], poly[gi]]).buffer(.01).buffer(-.01)
    p1, p2 = shapely.ops.nearest_points(*(spain.boundary.intersection(poly[j].buffer(.5)) for j in wet))
    mark = shapely.affinity.translate(mark, (p1.x + p2.x) / 2, (p1.y + p2.y) / 2)
    g = mark.intersection(unary_union([spain] + [poly[j] for j in wet]))
    poly[gi] = mark = max(getattr(g, "geoms", [g]), key=lambda q: q.area)   # slivers stay with their neighbours
    poly[es] = spain.difference(mark)
    for j in wet:
        poly[j] = poly[j].difference(mark)


def straight_bay(poly, ind, ben, lk, ara, c, r):
    """The border between the Bay of Bengal and the Indian Ocean, as if Sri Lanka were not there:
    one straight line between its two ends; then Sri Lanka, same size, laid across that line."""
    sea = unary_union([poly[ind], poly[lk]])
    shared = shapely.ops.linemerge(poly[ben].boundary.intersection(sea.buffer(.05)))
    parts = [g for g in getattr(shared, "geoms", [shared]) if g.length > 1]
    ends = [Point(g.coords[k]) for g in parts for k in (0, -1)]
    p, q = max(((a, b) for a in ends for b in ends), key=lambda t: t[0].distance(t[1]))
    chord = LineString([p, q])
    whole = unary_union([sea, poly[ben]])
    side = shapely.ops.split(whole, LineString([shapely.affinity.scale(chord, 3, 3).coords[0], shapely.affinity.scale(chord, 3, 3).coords[1]]))
    bay = poly[ben].representative_point()
    far = max(poly[ben].exterior.coords, key=lambda t: chord.distance(Point(t)))   # the bay's far end, surely on its side
    mine = [g for g in side.geoms if g.buffer(.01).contains(Point(far)) or g.intersection(poly[ben]).area > .5 * g.area]
    new_ben = unary_union(mine).intersection(whole)
    # Sri Lanka's centre on the line, nearest its place now, then pushed into the bay only as far as
    # it must to keep away from the Arabian Sea
    t = chord.project(c)
    o = chord.interpolate(t)
    nx, ny = -(q.y - p.y) / chord.length, (q.x - p.x) / chord.length
    if new_ben.contains(Point(o.x + nx, o.y + ny)) is False:
        nx, ny = -nx, -ny
    for k in np.arange(0, .6 * r, .25):
        cc = Point(o.x + k * nx, o.y + k * ny)
        if cc.distance(poly[ara]) - r > 6 and whole.buffer(-1).contains(cc.buffer(r)):
            break
    disc = cc.buffer(r, 32)
    print("Sri Lanka sobre a linha: deslocado", round(k, 1), "para dentro do golfo; fim da linha", [tuple(round(v) for v in (p.x, p.y)), tuple(round(v) for v in (q.x, q.y))])
    g = new_ben.difference(disc); poly[ben] = max(getattr(g, "geoms", [g]), key=lambda z: z.area)
    poly[lk] = disc
    g = whole.difference(poly[ben]).difference(disc); poly[ind] = max(getattr(g, "geoms", [g]), key=lambda z: z.area)


def slide_britain(poly, uk, atl, nor, t, gap):
    """Britain moved t units along the border of the Atlantic and the North Sea (both seas keep
    touching it); its old place goes to the two seas, split by the straight line across it."""
    old = poly[uk]
    seg = poly[atl].buffer(.05).intersection(poly[nor].boundary)
    seg = [g for g in getattr(seg, "geoms", [seg]) if g.geom_type == "LineString" and g.length > .5]
    seg = shapely.ops.linemerge(seg)
    seg = [g for g in getattr(seg, "geoms", [seg]) if g.distance(old) < 1]
    ends = [Point(g.coords[k]) for g in seg for k in (0, -1)]
    ends = sorted(ends, key=lambda q: q.distance(old))[:2]
    c = old.centroid
    path = shapely.ops.linemerge(seg + [LineString([ends[0], c, ends[1]])])
    if path.geom_type != "LineString":
        return None
    at = path.project(c) + t
    if not 0 <= at <= path.length:
        return None
    q = path.interpolate(at)
    new = shapely.affinity.translate(old, q.x - c.x, q.y - c.y)
    room = unary_union([poly[atl], poly[nor], old])
    if not room.contains(new.buffer(gap)):
        return None
    chord = LineString(ends)
    cut = shapely.ops.split(old, shapely.affinity.scale(chord, 4, 4))
    out = dict(poly)
    A, N = poly[atl], poly[nor]
    for g in cut.geoms:
        if g.buffer(.1).intersection(poly[atl].boundary).length >= g.buffer(.1).intersection(poly[nor].boundary).length:
            A = A.union(g)
        else:
            N = N.union(g)
    for j, g in ((atl, A), (nor, N)):
        g = g.difference(new)
        parts = sorted(getattr(g, "geoms", [g]), key=lambda z: -z.area)
        if len(parts) > 1 and parts[1].area > 5:     # Britain may not cut a sea in two
            return None
        out[j] = parts[0]
    out[uk] = new
    return out


def ireland_spot(poly, ie, ni, uk, sea, isl, opt, round_, gap):
    """The spot for Ireland nearest Britain: (distance, x, y, turn, island in the way, scale)."""
    group = unary_union([poly[ie], poly[ni]])
    c0 = group.centroid
    north = poly[opt["nor"]]
    core = poly[uk].intersection(north.buffer(opt["core"])) if "core" in opt else poly[uk]
    region = unary_union([poly[sea], group.buffer(.01), poly[uk].difference(core)]
                         + ([poly[j] for j in isl] if opt.get("push") else []))
    x0, y0, x1, y1 = poly[uk].buffer(opt.get("reach", 260)).intersection(region.envelope).bounds
    X, Y = np.meshgrid(np.arange(x0, x1, 2.), np.arange(y0, y1, 2.)); X, Y = X.ravel(), Y.ravel()
    P = shapely.points(X, Y)
    inside = shapely.contains(region, P)
    X, Y, P = X[inside], Y[inside], P[inside]
    d = shapely.distance(core, P)
    best = first = None
    for k in np.arange(opt["k"], opt.get("least", .6) - .01, -.05):
        best = None
        base = unary_union([shapely.affinity.scale(poly[j], k, k, origin=c0) for j in (ie, ni)])
        for rot in ((0,) if round_ else opt.get("rots", (0, 45, 90, 135))):
            shape = shapely.affinity.rotate(base, rot, origin=c0).buffer(gap, join_style="mitre")
            xy = np.asarray(shape.exterior.coords) - [c0.x, c0.y]
            cand = shapely.polygons(xy[None] + np.stack([X, Y], 1)[:, None])
            ok = shapely.contains(region, cand)
            for n in np.argsort(np.where(ok, d, np.inf))[:200]:
                if not ok[n]:
                    break
                hit = [j for j in isl if cand[n].intersects(poly[j])]
                if len(hit) > 1 or (hit and poly[hit[0]].area > group.area * 1.1):
                    continue
                if best is None or d[n] < best[0]:
                    best = (d[n], X[n], Y[n], rot, hit, k, core, region)
                break
        first = first or best
        if best and best[0] <= opt.get("close", 1e9):
            return best
    return first


def ireland_near(poly, code, main_id, pairs, round_, gap=11):
    """Move Ireland (with Northern Ireland) next to Great Britain, Northern Ireland facing it."""
    import os
    choice = os.environ.get("TOPO_IE", IE_CHOICE[round_])
    opt = IE_OPTIONS.get(choice)
    if not opt:
        return
    opt = dict(opt, **opt.get("circle" if round_ else "square", {}))
    ie, uk = main_id["IE"], main_id["GB"]
    ni, sea = pairs[ie]
    nor = opt["nor"] = main_id["m_nor"]
    holes = [Polygon(h) for h in poly[sea].interiors]
    isl = [j for j in poly if j not in (ie, ni, sea) and any(h.contains(poly[j].representative_point()) for h in holes)]
    tries = [(0, poly)]
    for t in opt.get("slide", ()):
        p2 = slide_britain(poly, uk, sea, nor, t, gap)
        if p2:
            tries.append((t, p2))
    found = []
    for t, p2 in tries:
        b = ireland_spot(p2, ie, ni, uk, sea, isl, opt, round_, gap)
        if b:
            found.append((b[0] + .3 * abs(t), t, p2, b))
            print("  deslize", t, "distancia", round(b[0], 1), "tamanho", round(b[5], 2))
    _, t, p2, best = min(found, key=lambda f: f[0])
    poly.update(p2)
    dist, x, y, rot, hit, k, core, region = best
    c0 = unary_union([poly[ie], poly[ni]]).centroid
    moved = {}
    for j in (ie, ni):
        g = shapely.affinity.rotate(shapely.affinity.scale(poly[j], k, k, origin=c0), rot, origin=c0)
        moved[j] = shapely.affinity.translate(g, x - c0.x, y - c0.y)
    # Northern Ireland on the side facing Britain: discs turn freely, boxes by half turns
    c = Point(x, y)
    tp = shapely.ops.nearest_points(core, c)[0]
    want = math.atan2(tp.y - y, tp.x - x)
    a, bb = moved[ie].centroid, moved[ni].centroid
    turn = math.degrees(want - math.atan2(bb.y - a.y, bb.x - a.x))
    if not round_:
        turn = 180 * round(turn / 180)
    for j in (ie, ni):
        moved[j] = shapely.affinity.rotate(moved[j], turn, origin=c)
    for j in hit:
        g = poly[j]
        poly[j] = shapely.affinity.translate(g, c0.x - g.centroid.x, c0.y - g.centroid.y)
    g = poly[uk].difference(unary_union(list(moved.values())).buffer(gap))
    poly[uk] = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    new_sea = region.difference(unary_union(list(moved.values()) + [poly[j] for j in isl] + [poly[uk]]))
    poly[sea] = max(getattr(new_sea, "geoms", [new_sea]), key=lambda q: q.area)
    poly.update(moved)
    print("Irlanda junto ao Reino Unido: opcao", choice, "deslize", t, "distancia", round(dist, 1),
          "tamanho", round(k, 2), "girada", rot, "trocou de lugar com", [code[j] for j in hit])


def move_border(poly, main_id, moves):
    """Push the border between two pieces into the second, keeping its shape, so the first has room
    for a long name."""
    for (a, b), d in moves.items():
        a, b = main_id[a], main_id[b]
        both = unary_union([poly[a], poly[b]])
        g = poly[a].union(poly[b].intersection(poly[a].buffer(d, join_style="mitre"))).intersection(both)
        poly[a] = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
        g = both.difference(poly[a])
        poly[b] = max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def hans(poly, meta, main_id, grow=0):
    """Hans Island with Greenland: cut the pair again with one straight line, keeping each part's
    area, so Canada's part faces the Americas as far as it can while still touching only the seas
    it touched before (the cut may turn all the way round for that)."""
    ca = next(i for i in poly if i != OUT and meta[i - 1]["nome"].startswith("Ilha Hans"))
    dk = next(i for i in poly if i != OUT and meta[i - 1]["nome"].startswith("Groenlândia"))
    both = unary_union([poly[ca], poly[dk]]).buffer(.01).buffer(-.01)
    seas = [j for j in poly if (j == OUT or meta[j - 1]["mar"]) and poly[j].distance(both) < .5]
    touch = lambda g: {j for j in seas if g.distance(poly[j]) < .3 and g.boundary.intersection(poly[j].buffer(.3)).length > 2}
    if grow:                                   # larger, into the seas it touches only, away from every other piece
        near = touch(both)
        dry = unary_union([g for j, g in poly.items() if j not in near and j not in (ca, dk)])
        g = both.union(both.buffer(grow).intersection(unary_union([poly[j] for j in near])).difference(dry.buffer(6)))
        g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
        for j in near:
            s = poly[j].difference(g)
            poly[j] = max(getattr(s, "geoms", [s]), key=lambda q: q.area)
        k = math.sqrt(g.area / both.area)
        a = shapely.affinity.scale(poly[ca], k, k, origin=both.centroid).intersection(g)
        poly[ca] = max(getattr(a, "geoms", [a]), key=lambda q: q.area)
        poly[dk] = g.difference(poly[ca])
        both = g
    want = touch(poly[ca])
    c = both.centroid
    am = unary_union([poly[main_id[k]] for k in ("US", "MX", "BR")]).centroid
    eu = unary_union([poly[main_id[k]] for k in ("DE", "FR", "PL")]).centroid
    base = math.atan2(am.y - eu.y, am.x - eu.x)               # from Europe towards the Americas
    share = poly[ca].area / both.area
    x0, y0, x1, y1 = both.bounds
    big = 2 * math.hypot(x1 - x0, y1 - y0)
    # a straight cut first, the nearest to that direction that works; a thin Danish band only if none does
    turns = sorted(range(-180, 180, 10), key=abs)
    for band, turn in [(False, t) for t in turns] + [(True, t) for t in (0, 15, -15, 30, -30, 45, -45, 60, -60)]:
        t = base + math.radians(turn)
        u = np.array([math.cos(t), math.sin(t)])
        lo, hi = -big, big                         # slide the cut until Canada's side has its area
        for _ in range(50):
            m = (lo + hi) / 2
            p = np.array([c.x, c.y]) + u * m
            half = Polygon([p + np.array([-u[1], u[0]]) * big, p + u * big + np.array([-u[1], u[0]]) * big,
                            p + u * big - np.array([-u[1], u[0]]) * big, p - np.array([-u[1], u[0]]) * big])
            a = both.intersection(half)
            lo, hi = (m, hi) if a.area > share * both.area else (lo, m)
        a = max(getattr(a, "geoms", [a]), key=lambda q: q.area)
        extra = touch(a) - want                    # a sea Canada's part must not reach: a thin band of it stays Danish
        if extra and band:
            a = a.difference(unary_union([poly[j] for j in extra]).buffer(8, join_style=2))
            a = max(getattr(a, "geoms", [a]), key=lambda q: q.area)
        b = both.difference(a)
        if b.geom_type == "Polygon" and touch(a) == want and touch(b) >= touch(poly[dk]):
            poly[ca], poly[dk] = a, b
            print("Ilha Hans recortada, giro", turn, "com faixa" if band else "corte reto")
            return
    raise AssertionError("Ilha Hans: nenhum corte serve")


def canals(poly, code, main_id, low=None):
    """Straight dotted line across the country, from one sea to the other; the name is drawn on top.
    low: for some countries, the height of the line as a share of the country's (0 top, 1 bottom),
    so it passes under the name instead of through it."""
    out = ""
    for c, (name, s1, s2) in CANALS.items():
        g = poly[main_id[c]]
        def mouth(sea):
            line = shapely.line_merge(g.boundary.intersection(poly[OUT if sea == "o_pac" else main_id[sea]].buffer(.5)))
            line = max(getattr(line, "geoms", [line]), key=lambda q: q.length)
            if low and c in low:               # the point of that coast nearest the chosen height
                y = g.bounds[1] + low[c] * (g.bounds[3] - g.bounds[1])
                pts = [np.array(line.interpolate(t, normalized=True).coords[0]) for t in np.linspace(.05, .95, 91)]
                return min(pts, key=lambda p: abs(p[1] - y))
            return np.array(line.interpolate(.5, normalized=True).coords[0])
        a, b = mouth(s1), mouth(s2)
        if g.buffer(.6).contains(LineString([a, b])):
            out += f'<path class="canal" d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}"><title>{name}</title></path>'
            continue
        p = np.array(shapely.ops.polylabel(g, 1).coords[0])
        u = (b - a) / np.hypot(*(b - a))
        if u[0] < 0:
            u = -u
        for h in (.3, .2, .12, 0):
            d = h * np.hypot(*(b - a))
            path = np.array([a, p - u * d, p + u * d, b]) if np.dot(b - a, u) > 0 else np.array([a, p + u * d, p - u * d, b])
            if g.buffer(.6).contains(LineString(path)):
                break
        out += f'<path class="canal" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in path)}"><title>{name}</title></path>'
    return out


def arc3(a, m, b, n=24):
    """Circular arc from a through m to b (straight if the three are in line)."""
    (ax, ay), (mx, my), (bx, by) = a, m, b
    d = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
    if abs(d) < 1e-6:
        return [a, b]
    ux = ((ax**2 + ay**2) * (my - by) + (mx**2 + my**2) * (by - ay) + (bx**2 + by**2) * (ay - my)) / d
    uy = ((ax**2 + ay**2) * (bx - mx) + (mx**2 + my**2) * (ax - bx) + (bx**2 + by**2) * (mx - ax)) / d
    t0, tm, t1 = (math.atan2(y - uy, x - ux) for x, y in (a, m, b))
    def between(t):                            # sweep from a to b passing through m
        return (t - t0) % (2 * math.pi)
    sweep = between(t1) if between(tm) < between(t1) else between(t1) - 2 * math.pi
    r = math.hypot(ax - ux, ay - uy)
    return [(ux + r * math.cos(t0 + sweep * k / n), uy + r * math.sin(t0 + sweep * k / n)) for k in range(n + 1)]


def links(poly, code, meta, main_id):
    """Shortest way through the water between the two countries."""
    from PIL import Image, ImageDraw
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    piece = lambda k: main_id[k] if k in main_id else next(i for i, m in enumerate(meta, 1) if m["nome"] == k)
    out = ""
    for k1, k2, name, only in LINKS:
        sea = [poly[OUT]] + [g for i, g in poly.items() if code[i] in MARES and i != OUT]   # the ring first: its hole is the disc
        if only:
            sea = [poly[OUT if c == "o_pac" else main_id[c]] for c in only]
        A, B = poly[piece(k1)], poly[piece(k2)]
        x0, y0, x1, y1 = unary_union(sea + [A, B]).bounds
        W, H = int(x1 - x0) + 1, int(y1 - y0) + 1
        def raster(gs):
            im = Image.new("1", (W, H)); d = ImageDraw.Draw(im)
            for g in gs:
                for q in getattr(g, "geoms", [g]):
                    d.polygon([(x - x0, y - y0) for x, y in q.exterior.coords], fill=1)
                    for r in q.interiors:
                        d.polygon([(x - x0, y - y0) for x, y in r.coords], fill=0)
            return np.asarray(im)
        from scipy import ndimage as nd
        wet = raster(sea)                      # holes in the seas lose their rim: widen the two ends
        a, b = nd.binary_dilation(raster([A]), iterations=2), nd.binary_dilation(raster([B]), iterations=2)
        ok = wet | a | b
        idx = -np.ones((H, W), int); idx[ok] = np.arange(ok.sum())
        rows, cols, w = [], [], []
        pad = np.pad(idx, 1, constant_values=-1)
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            i1, i2 = pad[1:-1, 1:-1], pad[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx]
            m = (i1 >= 0) & (i2 >= 0)
            rows += [i1[m]]; cols += [i2[m]]; w += [np.full(m.sum(), math.hypot(dx, dy))]
        rows, cols, w = map(np.concatenate, (rows, cols, w))
        depth = nd.distance_transform_edt(wet)[ok]   # keep off the coasts: the line runs through open water
        w = w * (1 + 8 / (1 + np.minimum(depth[rows], depth[cols])))
        G_ = coo_matrix((w, (rows, cols)), (ok.sum(), ok.sum())).tocsr()
        dist, pred, src = dijkstra(G_, directed=False, indices=idx[a & ok], min_only=True, return_predecessors=True)
        tb = idx[b & ok]
        j = tb[np.argmin(dist[tb])]
        assert np.isfinite(dist[j]), name
        yx = np.argwhere(ok)
        path = []
        while j >= 0:
            path.append(yx[j][::-1] + [x0 + .5, y0 + .5]); j = pred[j]
        line = LineString(path).difference(A.buffer(-1)).difference(B.buffer(-1))
        line = max(getattr(line, "geoms", [line]), key=lambda q: q.length).simplify(2)
        water = unary_union(sea).buffer(2)
        p0, p1 = np.asarray(line.coords[0]), np.asarray(line.coords[-1])
        mid = np.asarray(line.interpolate(.5, normalized=True).coords[0])
        for cand in (LineString([p0, p1]), LineString(arc3(p0, mid, p1))):   # a clean stroke where it fits
            if water.contains(cand.difference(A.buffer(.5)).difference(B.buffer(.5))):
                line = cand; break
        out += f'<path class="ponte" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in line.coords)}"><title>{name}</title></path>'
        print("ligacao", name, round(line.length, 1))
    return out


def dense_ring(g, side, R):
    return to_disc(dense(np.asarray(g.exterior.coords)), side, R)


if __name__ == "__main__":
    main(sys.argv[1])
