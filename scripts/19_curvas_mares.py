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
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
sys.path.insert(0, "scripts")
from mares import MARES, NOMES_MARES
from paises import NOMES
retas = importlib.import_module("09_desenha_retas")
M14 = importlib.import_module("14_desenha_mares")
G = retas.saida
OUT, RING, ISLAND = 999, 120, 70
DRY = {0, OUT}                             # the outside of the square
LEVELS = [1, .7, .45, .25, 0, None]        # bulge kept; 0 = chord, None = the old line


FRAME = (0, 1)                             # low and high coordinate of the square's rim, set in main


def to_disc(p, side, R):
    """Square onto disc (elliptical grid mapping): the rim of the square lands on the circle."""
    lo, hi = FRAME
    c, h = (lo + hi) / 2, (hi - lo) / 2
    u, v = (p[:, 0] - c) / h, (p[:, 1] - c) / h
    u, v = np.clip(u, -1, 1), np.clip(v, -1, 1)
    return np.c_[u * np.sqrt(1 - v * v / 2), v * np.sqrt(1 - u * u / 2)] * R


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
                q = disc_in(retas.enclave(poly[host], typical * .5))
                new[i] = q; poly[host] = poly[host].difference(q)
            continue
        todo = [(i, 1.0, *M14.SHARED[code[i]]) if i in pairs else (i, 1.0, *share(i, host)) for i in items]
        got = M14.islands(poly[host], NOMES_MARES[code[host]]["pt"], todo, typical * .7, 8)
        for i, q in got.items():
            c = disc_in(q)
            poly[host] = poly[host].difference(c)
            if i in pairs:                     # shared island: one disc, cut in two
                x0, y0, x1, y1 = c.bounds
                m = x0 + (x1 - x0) * (.4 if code[i] == "TL" else .6)
                a, b = c.intersection(box(x0 - 1, y0 - 1, m, y1 + 1)), c.intersection(box(m, y0 - 1, x1 + 1, y1 + 1))
                new[i], new[pairs[i][0]] = (b, a) if code[i] == "TL" else (a, b)
            else:
                new[i] = c
        print(NOMES_MARES[code[host]]["pt"], len(items), "ilhas")
    poly.update(new)
    # Pacific islands around the right side of the ring, north to south
    ring = Point(0, 0).buffer(R + RING, 256).difference(unary_union(list(poly.values())).buffer(.02).buffer(-.02))
    ring = max(getattr(ring, "geoms", [ring]), key=lambda q: q.area)
    order = M14.PACIFIC
    for k, c in enumerate(order):
        a = math.radians(-62 + 124 * k / (len(order) - 1))
        q = Point((R + RING / 2) * math.cos(a), (R + RING / 2) * math.sin(a)).buffer(ISLAND / 2, 32)
        assert ring.contains(q.buffer(6)), c
        poly[main_id[c]] = q; ring = ring.difference(q)
    poly[OUT] = ring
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
           css=retas.CSS + "\n.mar{stroke:#1c2b4a;stroke-width:2.4;stroke-linejoin:round}.pais{stroke-linejoin:round}.mar.oceano{fill:#2c4c8e}.mar{fill:#3b5da3}.nomes .nomemar{fill:#fff;font-style:italic}")
    return ok


def dense_ring(g, side, R):
    return to_disc(dense(np.asarray(g.exterior.coords)), side, R)


if __name__ == "__main__":
    main(sys.argv[1])
