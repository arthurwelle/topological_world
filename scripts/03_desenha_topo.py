"""Redraw the topological map from scratch as shared border lines.

1. label the reference picture by country; 2. turn label edges into one smooth
line per border; 3. add seas as exact shapes; 4. apply the corrections;
5. rotate so north is up; 6. audit borders and coasts; 7. place names, save.
Run from the project root: python scripts/03_desenha_topo.py
"""
import collections, csv, importlib, json, math, pickle, sys
import numpy as np
import shapely
from scipy import ndimage as nd
from shapely.affinity import affine_transform
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union
sys.path.insert(0, "scripts")
from paises import ANEL, CONT, EXTRA, HACHURADOS, NOMES, PECAS_ANEL, SOBERANO
aud = importlib.import_module("01_audita_adjacencia")

CX, CY, R = 1023.23, 1029.98, 769.88  # land circle, original-image pixels
W = 14                                # half width of a sea stroke


# ---------- 1. labels ----------
def labels():
    _, lab0, _ = aud.segment(aud.IMAGES["original"])
    pts = {}
    for item in aud.IDS.replace("\n", ";").split(";"):
        c, *ids = item.split()
        pts[c] = [aud.inner_point(lab0, int(i)) for i in ids]
    pts.update({c: [p] for c, p in aud.POINTS.items()})
    pts.update(aud.REVISED)
    _, lab, size = aud.segment(aud.IMAGES["revisada"])
    k = lab.shape[0] / lab0.shape[0]
    codes, own = [None] + sorted(pts), np.zeros(lab.shape, int)
    for i, c in enumerate(codes[1:], 1):
        for x, y in pts[c]:
            j = aud.near(lab, size, round(x * k), round(y * k))
            assert j and np.isin(own[lab == j], (0, i)).all(), c
            own[lab == j] = i
    _, ij = nd.distance_transform_edt(own == 0, return_indices=True)
    own = own[tuple(ij)]
    n = {c: i for i, c in enumerate(codes) if c}
    own[own == n["XS"]] = n["SO"]
    own[own == n["SG"]] = n["MY"]          # Singapore goes to the island ring
    # Western Sahara must reach Algeria, not Morocco reach Mauritania
    yy, xx = np.mgrid[:own.shape[0], :own.shape[1]] / k
    x1, y1, x2, y2 = 988, 1258, 1026, 1218
    below = (yy - y1) * (x2 - x1) - (xx - x1) * (y2 - y1) > 0
    both = np.isin(own, (n["MA"], n["EH"]))
    own[both] = np.where(below, n["EH"], n["MA"])[both]
    yy, xx = yy * k, xx * k
    # Lettering deforms the smallest circles: repaint them as exact discs
    for c, x, y, r in (("LI", 603.5, 1262, 31), ("MC", 505.5, 1396, 23), ("YE", 1239, 889, 23.5),
                       ("BI", 1488.5, 1040, 22.5), ("RW", 1455.5, 1040, 22.5), ("UG", 1422, 1040, 22)):
        own[np.hypot(xx - x * k, yy - y * k) < r * k] = n[c]
    out = np.hypot(xx - CX * k, yy - CY * k) > (R + 45) * k
    own[out] = 0
    return own, codes, k


# ---------- 2. shared lines ----------
def network(own):
    nb = collections.defaultdict(list)
    y, x = np.where(own[:, 1:] != own[:, :-1])
    for a, b in zip(x + 1, y):
        nb[(a, b)].append((a, b + 1)); nb[(a, b + 1)].append((a, b))
    y, x = np.where(own[1:] != own[:-1])
    for a, b in zip(x, y + 1):
        nb[(a, b)].append((a + 1, b)); nb[(a + 1, b)].append((a, b))
    nodes = {p for p, v in nb.items() if len(v) > 2}
    chains, seen = [], set()
    def walk(p, q):
        path = [p, q]; seen.add((p, q)); seen.add((q, p))
        while path[-1] not in nodes and path[-1] != path[0]:
            u, v = path[-2], path[-1]
            w = next(t for t in nb[v] if t != u)
            seen.add((v, w)); seen.add((w, v)); path.append(w)
        return path
    for p in sorted(nodes):
        for q in nb[p]:
            if (p, q) not in seen:
                chains.append(walk(p, q))
    for p in sorted(nb):
        for q in nb[p]:
            if (p, q) not in seen:
                chains.append(walk(p, q))
    return nodes, chains


def smooth(p, s=6.0):
    closed = (p[0] == p[-1]).all()
    if closed:
        q = nd.gaussian_filter1d(p[:-1], s, axis=0, mode="wrap")
        return np.vstack([q, q[:1]])
    n = min(int(4 * s), len(p) - 1)
    q = np.pad(p, ((n, n), (0, 0)), mode="reflect", reflect_type="odd")
    q = nd.gaussian_filter1d(q, min(s, max(len(p) / 6, .5)), axis=0, mode="nearest")[n:len(q) - n]
    q[0], q[-1] = p[0], p[-1]
    return q


def curves(nodes, chains):
    """Join chains that run straight through a junction, smooth them as one
    line, then attach the side lines to the moved junction."""
    ends = collections.defaultdict(list)
    for i, c in enumerate(chains):
        if c[0] in nodes:
            ends[c[0]].append((i, 0)); ends[c[-1]].append((i, 1))
    def direction(i, e):
        c = np.array(chains[i], float); c = c[::-1] if e else c
        v = c[min(18, len(c) - 1)] - c[min(2, len(c) - 2)]
        return v / (np.hypot(*v) or 1)
    link = {}
    for nodo, es in ends.items():
        best = min(((direction(*a) @ direction(*b), a, b) for n, a in enumerate(es) for b in es[n + 1:]))
        if best[0] < -.86:
            link[best[1]] = best[2]; link[best[2]] = best[1]
    used, paths = set(), []
    def follow(i, e):           # leave chain i through end e
        out = []
        while (i, e) in link:
            j, f = link[(i, e)]
            if j in used:
                return out, True
            used.add(j); out.append((j, f)); i, e = j, 1 - f
        return out, False
    for i in range(len(chains)):
        if i in used:
            continue
        used.add(i)
        fwd, loop = follow(i, 1)
        back, _ = ([], 0) if loop else follow(i, 0)
        seq = [(j, 1 - f) for j, f in reversed(back)] + [(i, 0)] + fwd
        pts = []
        for j, f in seq:
            c = chains[j][::-1] if f else chains[j]
            pts += c if not pts else c[1:]
        paths.append(pts)
    moved, sm = {}, []
    for p in paths:
        q = smooth(np.array(p, float)); sm.append(q)
        closed = p[0] == p[-1]
        for a, b in zip(p if closed else p[1:-1], q if closed else q[1:-1]):
            if a in nodes:
                moved[a] = b
    lines = []
    for p, q in zip(paths, sm):
        if p[0] != p[-1] or p[0] in nodes:
            inner = [i for i in range(1, len(p) - 1) if p[i] in nodes] or [len(p) // 2]
            m0 = max(1, min(25, inner[0], len(p) // 2))    # never move an inner junction
            m1 = max(1, min(25, len(p) - 1 - inner[-1], len(p) // 2))
            for key, m, idx in ((p[0], m0, np.arange(m0)), (p[-1], m1, len(q) - 1 - np.arange(m1))):
                if key in moved:
                    d = moved[key] - q[idx[0]]
                    q[idx] += d * (1 - np.arange(m) / m)[:, None]
        cut = [0] + [i for i in range(1, len(p) - 1) if p[i] in nodes] + [len(p) - 1]
        for a, b in zip(cut, cut[1:]):
            lines.append(LineString(q[a:b + 1]).simplify(.08))
    return lines


# ---------- 3. seas ----------
def arc3(a, b, c, n=60):
    (ax, ay), (bx, by), (cx, cy) = a, b, c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    s = [x * x + y * y for x, y in (a, b, c)]
    ux = (s[0] * (by - cy) + s[1] * (cy - ay) + s[2] * (ay - by)) / d
    uy = (s[0] * (cx - bx) + s[1] * (ax - cx) + s[2] * (bx - ax)) / d
    t = np.unwrap([math.atan2(y - uy, x - ux) for x, y in (a, b, c)])
    r = math.hypot(ax - ux, ay - uy)
    return LineString([(ux + r * math.cos(v), uy + r * math.sin(v)) for v in np.linspace(t[0], t[2], n)])


LAND = Point(CX, CY).buffer(R, 180)
STROKES = [LineString([(200, 1410), (1900, 1410)]), LineString([(1115, 901.5), (1900, 901.5)]),
           LineString([(1118, 671), (1348.5, 901.5)]),
           LineString([(761, 917), (977.5, 967), (977.5, 1410)]),
           arc3((678, 776), (616.5, 900), (599, 1008))]
BOSPORUS = LineString([(622, 868), (765, 918)])
CASPIAN = arc3((787, 670), (901, 609), (1016, 590)).buffer(W)
SEA = unary_union([s.buffer(W) for s in STROKES] + [BOSPORUS.buffer(5)])

# ---------- 4. separate pieces: (country, name, centre, radius) ----------
PIECES = [("RU", "Kaliningrado (Rússia)", (255, 966), 24), ("AZ", "Nakhchivan (Azerbaijão)", (787, 780), 13),
          ("AO", "Cabinda (Angola)", (1742, 1291), 22), ("ES", "Ceuta e Melilla (Espanha)", (991, 1226), 11),
          ("FR", "Guiana Francesa (França)", (1372, 1424), 30), ("HR", "Dubrovnik (Croácia)", (964, 1000), 14),
          ("PS", "Gaza (Palestina)", (991, 975), 15), ("GB", "Gibraltar (Reino Unido)", (430, 1396), 11)]


def build():
    own, codes, k = labels()
    nodes, chains = network(own)
    lines = [affine_transform(g, [1 / k, 0, 0, 1 / k, 0, 0]) for g in curves(nodes, chains)]
    deg = collections.Counter(xy for g in lines for xy in (g.coords[0], g.coords[-1]))
    loose = [xy for xy, n in deg.items() if n == 1]
    print("linhas", len(lines), "| pontas soltas", [tuple(round(v) for v in xy) for xy in loose])
    faces = list(polygonize(unary_union(lines)))
    by = collections.defaultdict(list)
    for f in faces:
        p = f.representative_point()
        c = codes[own[int(p.y * k), int(p.x * k)]]
        if c:
            by[c].append(f)
    dry = LAND.difference(SEA).difference(CASPIAN)
    discs, taken = [], None
    for c, name, (x, y), r in PIECES:
        d = Point(x, y).buffer(r, 32).intersection(dry)
        d = max(getattr(d, "geoms", [d]), key=lambda g: g.area)
        discs.append((c, name, d))
    taken = unary_union([d for *_, d in discs])
    out = []
    for c, fs in sorted(by.items()):
        g = unary_union(fs).intersection(dry).difference(taken)
        parts = [p for p in getattr(g, "geoms", [g]) if p.area > 60]
        parts.sort(key=lambda p: -p.area)
        for i, p in enumerate(parts):
            nm = NOMES[c]
            if i:
                nm = "Trácia Oriental (Turquia)" if c == "TR" else f"{nm} ({i + 1})"
                print("segunda peca:", nm, round(p.area))
            out.append(dict(c=c, nome=nm, geom=p, extra=bool(i), anel=False))
    out += [dict(c=c, nome=n, geom=d, extra=True, anel=False) for c, n, d in discs]
    return out


def ring():
    r0, r1, gap = R + 34, R + 112, .22
    slots = []
    for s in ANEL:
        cs = s.split("|")
        w = {"CY|GB": [1, .5], "FR|NL": [.5, .5], "CA|DK": [.5, .5]}.get(s, [1] * len(cs))
        slots.append((s, cs, w))
    total = sum(sum(w) + gap for *_, w in slots)
    u, t, out = 2 * math.pi / total, -math.pi / 2 + gap / 2 * 2 * math.pi / total, []
    for s, cs, w in slots:
        for c, v in zip(cs, w):
            a = np.linspace(t, t + v * u, 13)
            p = [(CX + r1 * math.cos(x), CY + r1 * math.sin(x)) for x in a]
            p += [(CX + r0 * math.cos(x), CY + r0 * math.sin(x)) for x in a[::-1]]
            nm = PECAS_ANEL.get((s, c), NOMES[c])
            out.append(dict(c=c, nome=nm, geom=Polygon(p), extra=(s, c) in PECAS_ANEL, anel=True))
            t += v * u
        t += gap * u
    return out


# ---------- 6. audit ----------
def audit(pieces):
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    iso = {c["cca3"]: c["cca2"] for c in raw}; iso["UNK"] = "XK"
    un = {c["cca2"] for c in raw if c["unMember"]} | {"VA", "PS"}
    have = {p["c"] for p in pieces}
    assert len(un) == 195
    target = set(EXTRA)
    for c in raw:
        for b in c["borders"]:
            a, d = (SOBERANO.get(x, x) for x in (iso[c["cca3"]], iso[b]))
            if a != d and {a, d} <= un | HACHURADOS:
                target.add(frozenset((a, d)))
    got = collections.Counter()
    tree = shapely.STRtree([p["geom"] for p in pieces])
    for i, p in enumerate(pieces):
        for j in tree.query(p["geom"].buffer(.5)):
            if j > i and pieces[j]["c"] != p["c"]:
                q = pieces[j]["geom"]
                L = p["geom"].buffer(.3).intersection(q.boundary).length
                if L > 1.5:
                    got[frozenset((p["c"], pieces[j]["c"]))] += L
    water = unary_union([SEA, Point(CX, CY).buffer(R + 34).difference(LAND)]).buffer(.5)
    coast = {p["c"] for p in pieces if p["anel"] or p["geom"].intersection(water).length > 8}
    land = {c["cca2"] for c in raw if c["landlocked"]} | {"XK"}
    f = lambda s: ", ".join(sorted("-".join(sorted(e)) for e in s)) or "nenhuma"
    over = sum(p["geom"].intersection(pieces[j]["geom"]).area for i, p in enumerate(pieces)
               for j in tree.query(p["geom"]) if j > i)
    print("pecas", len(pieces), "| codigos", len(have), "| fronteiras alvo", len(target), "obtidas", len(got))
    print("ONU ausente:", sorted(un - have), "| fora da ONU:", sorted(have - un))
    print("FALTAM:", f(target - set(got))); print("SOBRAM:", f(set(got) - target))
    print("mais curtas:", sorted((round(v, 1), "-".join(sorted(e))) for e, v in got.items())[:12])
    print("costa faltando:", sorted(have - land - coast), "| costa sobrando:", sorted(land & coast))
    print("sobreposicao px2:", round(over, 3))
    with open("dados/processados/fronteiras_alvo.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh); w.writerow(["a", "b", "no_mapa", "nota"])
        for e in sorted(target, key=sorted):
            w.writerow(sorted(e) + [int(e in got), EXTRA.get(e, "")])
    with open("dados/processados/paises.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh); w.writerow(["iso2", "nome", "continente", "onu", "litoral", "vizinhos"])
        for c in sorted(have):
            w.writerow([c, NOMES[c], CONT[c], "observador" if c in ("VA", "PS") else int(c in un),
                        int(c not in land), sum(c in e for e in target)])
    return target, not (target ^ set(got)) and not un - have and not (have - land) ^ coast


if __name__ == "__main__":
    pieces = build() + ring()
    target, ok = audit(pieces)
    rot = [0, -1, 1, 0, CY, -CX]          # clockwise on a y-down canvas: east ends up right
    for p in pieces:
        p["geom"] = affine_transform(p["geom"], rot)
    extras = {"caspio": affine_transform(CASPIAN, rot)}
    pickle.dump(dict(pieces=pieces, extras=extras, target=target), open("dados/processados/topo.pkl", "wb"))
    print("AUDITORIA", "OK" if ok else "COM PROBLEMAS")
