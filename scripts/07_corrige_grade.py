"""Version 2, step 3: label grid whose piece adjacency is exactly that of the
base map (sea included). Run: python scripts/07_corrige_grade.py
"""
import collections, importlib, json, pickle, sys
import numpy as np
import shapely
from scipy import ndimage as nd
sys.path.insert(0, "scripts")
dfm = importlib.import_module("06_deforma")
K = 2
N8 = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]


def piece_pairs(g):
    tr, P = shapely.STRtree(g), set()
    coast = shapely.unary_union(g).buffer(1e-6).boundary
    for i in range(len(g)):
        near = g[i].buffer(.003)
        if near.intersection(coast).length > .012:
            P.add((0, i + 1))
        for j in tr.query(g[i].buffer(.02)):
            if j > i and near.intersection(g[j].boundary).length > .012:
                P.add((i + 1, int(j) + 1))
    return P


def contacts(l):
    C = collections.Counter()
    for a, b in ((l[1:], l[:-1]), (l[:, 1:], l[:, :-1])):
        q = a != b
        w, c = np.unique(np.minimum(a[q], b[q]) * 1000 + np.maximum(a[q], b[q]), return_counts=True)
        for x, n in zip(w, c):
            C[(int(x) // 1000, int(x) % 1000)] += int(n)
    return C


def spot(l, a, b, pad=14):
    """Window around every contact of a and b, with the contact mask."""
    h = (((l[1:] == a) & (l[:-1] == b)) | ((l[1:] == b) & (l[:-1] == a)))
    v = (((l[:, 1:] == a) & (l[:, :-1] == b)) | ((l[:, 1:] == b) & (l[:, :-1] == a)))
    if not (h.any() or v.any()):
        return None, None               # already gone with an earlier repair
    y, x = np.concatenate([np.argwhere(h), np.argwhere(v)]).T
    s = (slice(max(y.min() - pad, 0), y.max() + pad + 2), slice(max(x.min() - pad, 0), x.max() + pad + 2))
    w = l[s]
    return s, (nd.binary_dilation(w == a) & (w == b)) | (nd.binary_dilation(w == b) & (w == a))


def defrag(l, n):
    """Keep the largest part of each piece; hand crumbs to the nearest piece."""
    bad = np.zeros(l.shape, bool)
    for i, s in enumerate(nd.find_objects(l + 1), 0):
        if s is None:
            continue
        c, k = nd.label(l[s] == i)
        if k > 1:
            bad[s] |= (c > 0) & (c != np.bincount(c.ravel())[1:].argmax() + 1)
    m = int(bad.sum())
    if m:
        _, ij = nd.distance_transform_edt(bad, return_indices=True)
        l = l[tuple(ij)]
    return l, m


def relink(l, reach=12, least=12, upto=10**6):
    """Rejoin parts split only because a neck is thinner than a cell (labels 1 to upto)."""
    made = 0
    for i, s in enumerate(nd.find_objects(l + 1)):
        if s is None or i > upto:
            continue
        s = tuple(slice(max(q.start - 2, 0), q.stop + 2) for q in s)
        w = l[s]
        while True:
            c, k = nd.label(w == i)
            size = np.bincount(c.ravel()); size[0] = 0
            main, best = size.argmax(), None
            if k < 2:
                break
            d, ij = nd.distance_transform_edt(c != main, return_indices=True)
            for j in np.flatnonzero(size >= least):
                if j != main:
                    q = np.argwhere(c == j)
                    e = d[q[:, 0], q[:, 1]]
                    if e.min() <= reach and (best is None or e.min() < best[0]):
                        a = q[e.argmin()]
                        best = (e.min(), a, ij[:, a[0], a[1]])
            if best is None:
                break
            _, a, b = best
            n = int(np.abs(a - b).max()) * 2 + 1
            for y, x in np.round(np.linspace(a, b, n)).astype(int):
                w[y:y + 2, x:x + 2] = i
            made += 1
    return made


def crossings(l):
    q, r, s, t = l[:-1, :-1], l[:-1, 1:], l[1:, :-1], l[1:, 1:]
    return np.argwhere((q != r) & (r != t) & (t != s) & (s != q))


def exact(l, P, nm, upto=10**6):
    """Repair the grid until the touching pairs are exactly P."""
    n = len(nm)
    ok = lambda a, b: a == b or (min(a, b), max(a, b)) in P
    for _ in range(4):
        made = relink(l, upto=upto)
        print("gargalos religados:", made)
        if not made:
            break
    last = None
    for it in range(60):
        l, frag = defrag(l, n)
        C = contacts(l)
        false = [p for p in C if p not in P]
        print("   falsas:", [(nm[a], nm[b], C[a, b]) for a, b in false])
        for a, b in false:
            s, m = spot(l, a, b)
            if s is None:
                continue
            w = l[s]                    # view: edits land in l
            if ok(0, a) and ok(0, b):
                w[nd.binary_dilation(m, iterations=2) & np.isin(w, (a, b))] = 0
            else:                       # hand the spot to a neighbour of both
                wide = nd.binary_dilation(m, iterations=9)
                mid = [c for c in np.unique(w[wide]) if c and c not in (a, b) and ok(a, c) and ok(b, c)]
                if mid:
                    w[wide & (nd.distance_transform_edt(w != mid[0]) < 6) & nd.binary_dilation(m, iterations=3)] = mid[0]
        X = crossings(l)
        for y, x in X:                  # no four-way corners
            v = l[y:y + 2, x:x + 2]
            for (i, j), (p, q) in (((0, 0), (0, 1)), ((0, 1), (0, 0)), ((1, 0), (1, 1)), ((1, 1), (1, 0))):
                new = v[p, q]
                yy, xx = y + i, x + j
                if all(ok(new, l[yy + dy, xx + dx]) for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))):
                    l[yy, xx] = new
                    break
        C = contacts(l)
        miss = P - set(C)
        for a, b in miss:
            print("   perdida:", nm[a], "-", nm[b])
        print(it, "fragmentos", frag, "falsas", len(false), "cruzes", len(X), "perdidas", len(miss))
        if not (frag or false or len(X) or miss):
            break
        state = (len(X), sorted(miss), sorted((p, C[p]) for p in false))
        if state == last:
            print("sem progresso"); break
        last = state
    return l


if __name__ == "__main__":
    out, seas = pickle.load(open("dados/processados/base_v2.pkl", "rb"))
    meta, geo = pickle.load(open("dados/processados/v2_geo.pkl", "rb"))
    P = piece_pairs([p[2] for p in out] + [seas[0]])
    n = len(geo) + 1
    nm = ["MAR"] + [m["nome"] for m in meta]
    l = dfm.raster(geo, dfm.W * K, dfm.H * K, dfm.W * K / dfm.GX)
    l = exact(l, P, nm)
    assert set(contacts(l)) == P and not len(crossings(l)) and defrag(l, n)[1] == 0
    l.astype("<i2").tofile("dados/processados/v2_grade.bin")
    json.dump(dict(W=dfm.W * K, H=dfm.H * K, unit=dfm.UNIT * K * K, pares=sorted(P), meta=meta),
              open("dados/processados/v2_meta.json", "w", encoding="utf8"), ensure_ascii=False)
    print("GRADE OK")
