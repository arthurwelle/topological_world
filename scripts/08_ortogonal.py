"""Straight-line versions: square, rectangle and the one with seas.

Every border is horizontal or vertical (script 09 turns the square into a diamond).
1. read the exact border network from the label grid; 2. choose turns with the
fewest bends (Tamassia's flow model, solved as a linear programme); 3. get a
first valid drawing; 4. slide the lines, x and y in turn, until each country
nears its target area, checking at every step that no two lines cross.
5. repeat for many turn choices and keep the best (evolutionary search).
For the circle with seas (polar_tr, polar_med) the rectangle is the unrolled disc of
script 17: areas are measured on the disc, and the junctions of the seam are tied so
that both sides of the seam meet (pulled together; a drawing where they would make a
false contact is rejected). Script 18 rolls it back.
Run: python scripts/08_ortogonal.py quadrado|retangulo|mares|polar_tr|polar_med GENERATIONS
"""
import collections, contextlib, importlib, io, json, math, multiprocessing, os, pickle, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.optimize import linprog, minimize
from scipy.sparse import coo_matrix
sys.path.insert(0, "scripts")
v1 = importlib.import_module("03_desenha_topo")

OUT, SEA = 999, 0
# Frame corners given as places on the coast of the geographic grid (x, y at
# half scale): first corner, then clockwise.
FORMS = {"quadrado": dict(w=1400, h=1400, corners=[(176, 214), (1200, 176), (1238, 640), (352, 820)]),
         "retangulo": dict(w=1900, h=1060, corners=[(176, 214), (1200, 176), (1238, 640), (352, 820)]),
         # seas as pieces: the outside is the Pacific, the corners are given in longitude and latitude
         "mares": dict(w=1640, h=1640, lonlat=[(-128, 50), (143, 41), (153, -30), (-73, -40)])}
CUTS = [((331, 206), (541, 78)), ((353, 820), (655, 770)), ((760, 780), (1148, 650))]
STROKE = 20            # sea channel width
WIDTH = .6             # wished country width, as a share of sqrt(area)
BORDER = 22            # wished length of every shared border
SEAW = 4.0
AREAW = 6.0
BEND = .8              # cost of one bend when comparing drawings
POLAR, TIES = None, []  # disc: (2 pi / width, outer radius); vertex pairs pulled to one height
TIEW = .05
RADIAL = float(os.environ.get("POLAR_RADIAL", .4))   # on the disc, pieces may be thin rings
RADIUS0 = 60           # radius of the centre circle, left out of the rectangle
for _k in ("tr", "med"):
    FORMS["polar_" + _k] = dict(w=round(2 * math.pi * (RADIUS0 + 380) / float(os.environ.get("POLAR_S", 1.6))), h=760)


def grid():
    M = json.load(open("dados/processados/v2_meta.json", encoding="utf8"))
    l = np.fromfile("dados/processados/v2_grade.bin", "<i2").reshape(M["H"], M["W"]).astype(int)
    land, k = nd.label(l > 0)
    size = np.bincount(land.ravel()); size[0] = 0
    big = np.argsort(-size)[:2]                # the Americas and Afro-Eurasia
    l[~np.isin(land, big)] = 0
    im = Image.new("1", (M["W"], M["H"])); d = ImageDraw.Draw(im)
    for a, b in CUTS:
        d.line([(a[0] * 2, a[1] * 2), (b[0] * 2, b[1] * 2)], fill=1, width=3)
    cut = np.asarray(im) & (l == 0)
    w, k = nd.label((l == 0) & ~cut)
    outer = {w[0, 0], w[0, -1], w[-1, 0], w[-1, -1]}
    l[(l == 0) & (np.isin(w, list(outer)) | cut)] = OUT
    w, k = nd.label(l == 0)
    size = np.bincount(w.ravel()); size[0] = 0
    l[(w > 0) & (w != size.argmax())] = OUT    # slivers along the cuts
    w, k = nd.label(l == OUT)                  # cut pixels stranded across land
    for j in range(1, k + 1):
        if j != w[0, 0]:
            print("trecho isolado do corte:", int((w == j).sum()), np.argwhere(w == j).mean(0)[::-1].round() / 2)
            l[w == j] = 0
    assert nd.label(l == 0)[1] == 1 and nd.label(l == OUT)[1] == 1, (np.sort(size)[-4:], nd.label(l == OUT)[1])
    return l, M


def right_face(l, p, q):
    (x, y), (a, b) = p, q
    return {(1, 0): (y, x), (0, 1): (y, x - 1), (-1, 0): (y - 1, x - 1), (0, -1): (y - 1, x)}[(a - x, b - y)]


class Net:
    """Half-edges 2i / 2i+1 are the two sides of border i."""
    def __init__(s, l):
        nodes, chains = v1.network(l)
        s.loops, s.org, s.face, s.path = [], [], [], []
        for c in chains:
            f, g = int(l[right_face(l, c[0], c[1])]), int(l[right_face(l, c[1], c[0])])
            if c[0] not in nodes:
                s.loops.append((f, g)); continue
            s.org += [c[0], c[-1]]; s.face += [f, g]; s.path.append(c)
        s.n = len(s.org)
        at = {(s.org[h], s.face[h]): h for h in range(s.n)}
        assert len(at) == s.n
        s.next = [at[(s.org[h ^ 1], s.face[h])] for h in range(s.n)]
        s.faces = sorted(set(s.face))
        print("juncoes", len(set(s.org)), "fronteiras", s.n // 2, "faces", len(s.faces), "encravados", s.loops)


def turns(net, corners, price):
    """t[h]: quarter right turn between h and next[h]; r[h]: right bends on h."""
    n = net.n
    corner = collections.Counter()
    side = [h for h in range(n) if net.face[h ^ 1] == OUT]
    for c in corners:
        c = np.array(c) * 2
        corner[min(side, key=lambda h: np.hypot(*(np.array(net.path[h // 2]) - c).T).min())] += 1
    iT, iR, iQ = 0, n, 2 * n
    rows, cols, vals, rhs = [], [], [], []
    def eq(terms, v):
        for c, a in terms:
            rows.append(len(rhs)); cols.append(c); vals.append(a)
        rhs.append(v)
    byface, bynode = collections.defaultdict(list), collections.defaultdict(list)
    for h in range(n):
        byface[net.face[h]].append(h)
        bynode[net.org[h ^ 1]].append(h)
    for f, hs in byface.items():
        eq([(iT + h, 1) for h in hs] + [(i + h, 1) for h in hs for i in (iR, iQ)] +
           [(i + (h ^ 1), -1) for h in hs for i in (iR, iQ)], -4 if f == OUT else 4)
    for hs in bynode.values():
        eq([(iT + h, 1) for h in hs], 2)
    bounds = [(0, 1)] * (2 * n) + [(0, 8)] * n
    for h in range(n):
        if net.face[h] == OUT:
            bounds[iT + h] = bounds[iR + h] = bounds[iQ + h] = (0, 0)
        if net.face[h ^ 1] == OUT:
            bounds[iR + h] = (min(corner[h], 1),) * 2
            bounds[iQ + h] = (max(corner[h] - 1, 0),) * 2
    cost = np.r_[np.zeros(n), price, 1.6 * np.maximum(price, .2) + .3]   # only a first bend can be invited
    A = coo_matrix((vals, (rows, cols)), (len(rhs), 3 * n))
    z = linprog(cost, A_eq=A.tocsr(), b_eq=rhs, bounds=bounds, method="highs-ds")
    assert z.status == 0, z.message
    v = np.round(z.x).astype(int)
    assert np.abs(v - z.x).max() < 1e-6, "dobra fracionaria"
    t, r = v[:n], v[n:2 * n] + v[2 * n:]
    assert not (r[::2] * r[1::2]).any(), "dobra dos dois lados"
    first = min((h for h in side if corner[h]), key=lambda h: np.hypot(*(np.array(net.path[h // 2]) - np.array(corners[0]) * 2).T).min())
    return t, r, first


class Draw:
    """Straight segments with directions 0=E 1=S 2=W 3=N, face on the right."""
    def __init__(s, net, t, r, first):
        d0 = {first: 3}                       # heads north, then turns east
        todo = [first]
        while todo:
            h = todo.pop()
            end = (d0[h] + r[h] - r[h ^ 1]) % 4
            for g, d in ((net.next[h], (end + t[h]) % 4), (h ^ 1, (end + 2) % 4)):
                if g in d0:
                    assert d0[g] == d, "direcao incoerente"
                else:
                    d0[g] = d; todo.append(g)
        s.org, s.dir, s.face, s.twin, s.nxt = [], [], [], [], []
        ids = {p: i for i, p in enumerate(sorted(set(net.org)))}
        s.nv = len(ids)
        head, tail = {}, {}
        for h in range(0, net.n, 2):
            k, sg = max(r[h], r[h ^ 1]), 1 if r[h] else -1
            vs = [ids[net.org[h]]] + [s.nv + i for i in range(k)] + [ids[net.org[h ^ 1]]]
            s.nv += k
            a = [s.add(vs[i], (d0[h] + sg * i) % 4, net.face[h]) for i in range(k + 1)]
            b = [s.add(vs[i + 1], (s.dir[a[i]] + 2) % 4, net.face[h ^ 1]) for i in range(k + 1)]
            for i in range(k + 1):
                s.twin[a[i]], s.twin[b[i]] = b[i], a[i]
                if i < k:
                    s.nxt[a[i]] = a[i + 1]; s.nxt[b[i + 1]] = b[i]
            head[h], tail[h], head[h ^ 1], tail[h ^ 1] = a[0], a[-1], b[-1], b[0]
        for h in range(net.n):
            s.nxt[tail[h]] = head[net.next[h]]

    def add(s, o, d, f):
        s.org.append(o); s.dir.append(d); s.face.append(f); s.twin.append(-1); s.nxt.append(-1)
        return len(s.org) - 1

    def dst(s, h):
        return s.org[s.twin[h]]

    def cycle(s, h):
        out = [h]
        while s.nxt[out[-1]] != h:
            out.append(s.nxt[out[-1]])
        return out

    def copy(s):
        o = object.__new__(Draw); o.nv = s.nv
        o.org, o.dir, o.face, o.twin, o.nxt = (list(a) for a in (s.org, s.dir, s.face, s.twin, s.nxt))
        return o

    def rectangles(s):
        """Split every inner face into rectangles with helper segments."""
        turn = lambda h: (s.dir[s.nxt[h]] - s.dir[h] + 1) % 4 - 1
        todo = [h for h in range(len(s.org)) if s.face[h] != OUT]
        while todo:
            e = todo.pop()
            if turn(e) != -1:
                continue
            g, c, guard = s.nxt[e], -1, 0
            while c != 1:
                c += turn(g); g = s.nxt[g]; guard += 1
                assert guard < 5000, "contorno incoerente"
            # new vertex on g, helper from the corner to it
            v, w = s.dst(e), s.nv; s.nv += 1
            tw = s.twin[g]
            g2 = s.add(w, s.dir[g], s.face[g]); t2 = s.add(w, s.dir[tw], s.face[tw])
            s.nxt[g2] = s.nxt[g]; s.nxt[t2] = s.nxt[tw]; s.nxt[tw] = t2
            s.twin[g], s.twin[t2], s.twin[g2], s.twin[tw] = t2, g, tw, g2
            a = s.add(v, s.dir[e], s.face[e]); b = s.add(w, (s.dir[e] + 2) % 4, s.face[e])
            s.twin[a], s.twin[b] = b, a
            old = s.nxt[e]
            s.nxt[e] = a; s.nxt[a] = g2; s.nxt[g] = b; s.nxt[b] = old
            todo += [g, g2, b, a, e]


def classes(s, axis):
    """Vertices sharing a coordinate: linked by segments across the axis."""
    p = list(range(s.nv))
    def root(i):
        while p[i] != i:
            p[i] = p[p[i]]; i = p[i]
        return i
    for h in range(len(s.org)):
        if s.dir[h] % 2 != axis:
            p[root(s.org[h])] = root(s.dst(h))
    r = [root(i) for i in range(s.nv)]
    k = {c: i for i, c in enumerate(sorted(set(r)))}
    return np.array([k[c] for c in r]), len(k)


def first_layout(s):
    q = s.copy(); q.rectangles()
    xy = []
    for axis in (0, 1):                        # 0: x from E/W segments
        c, n = classes(q, axis)
        E = {(c[q.org[h]], c[q.dst(h)]) for h in range(len(q.org)) if q.dir[h] == axis}
        out, deg = collections.defaultdict(list), collections.Counter()
        for a, b in E:
            out[a].append(b); deg[b] += 1
        pos, st, seen = np.zeros(n), [i for i in range(n) if not deg[i]], 0
        while st:
            a = st.pop(); seen += 1
            for b in out[a]:
                pos[b] = max(pos[b], pos[a] + 1); deg[b] -= 1
                if not deg[b]:
                    st.append(b)
        assert seen == n, "ciclo"
        # no two separate lines may start level, or they could slide onto each other
        inner = (pos > 0) & (pos < pos.max())
        pos[inner] += np.random.default_rng(axis).uniform(-.3, .3, inner.sum())
        xy.append(pos[c][:s.nv])
    return np.array(xy)


def visible(s, xy, a, cls, A):
    """Facing segment pairs across axis a: classes, classes, faces. None if
    any two borders cross."""
    org, dst, dr, face = A
    S = np.flatnonzero(dr % 2 != a)
    pos, oth = xy[a], xy[1 - a]
    lo, hi = np.minimum(oth[org[S]], oth[dst[S]]), np.maximum(oth[org[S]], oth[dst[S]])
    up = dr[S] == (3 if a == 0 else 0)         # its face lies on the increasing side
    S1, S2 = S[up & (face[S] != OUT)], S[~up & (face[S] != OUT)]
    l1, h1, l2, h2 = (v[k] for k in (up & (face[S] != OUT), ~up & (face[S] != OUT)) for v in (lo, hi))
    S1o, S2o = np.argsort(pos[org[S1]], kind="stable"), np.argsort(pos[org[S2]], kind="stable")
    S1, l1, h1, S2, l2, h2 = S1[S1o], l1[S1o], h1[S1o], S2[S2o], l2[S2o], h2[S2o]
    ys = np.unique(oth); ys = ys[np.r_[True, np.diff(ys) > 1e-7]]
    m = ((ys[1:] + ys[:-1]) / 2)[:, None]
    M1, M2 = (l1 < m) & (h1 > m), (l2 < m) & (h2 > m)
    if (M1.sum(1) != M2.sum(1)).any():
        return None
    P, Q = S1[np.nonzero(M1)[1]], S2[np.nonzero(M2)[1]]      # strip by strip, left to right
    if (face[P] != face[Q]).any() or (pos[org[P]] >= pos[org[Q]]).any():
        return None
    code = np.unique((cls[org[P]].astype(np.int64) * 4096 + cls[org[Q]]) * 4096 + face[P])
    return code >> 24, (code >> 12) & 4095, code & 4095


def optimise(s, xy, w, h, target, lake, cutoff=1e9, rounds=220):
    size = (w, h)
    xy = xy / xy.max(1, keepdims=True) * np.array([[w], [h]], float)
    (cx, nx), (cy, ny) = classes(s, 0), classes(s, 1)
    cls, num = (cx, cy), (nx, ny)
    org, dr, face = np.array(s.org), np.array(s.dir), np.array(s.face)
    dst = org[np.array(s.twin)]
    A = (org, dst, dr, face)
    fs = [f for f in sorted(set(s.face)) if f != OUT]
    fi = {f: i for i, f in enumerate(fs)}
    T = np.array([target[f] for f in fs], float)
    wa = np.array([0. if f == SEA else AREAW for f in fs])
    wish = np.zeros(OUT + 1)
    for f in fs:
        wish[f] = STROKE if f == SEA else 16 if f in lake else WIDTH * math.sqrt(target[f])
    for f in HOSTS:                            # room for the enclaves they hold
        wish[f] = 78
    inn = np.flatnonzero(face != OUT); F = np.array([fi[f] for f in face[inn]])
    ta, tb = (np.array([cy[a] for a, _ in TIES], int), np.array([cy[b] for _, b in TIES], int))
    x0, x1, y0, y1 = cx[org[inn]], cx[dst[inn]], cy[org[inn]], cy[dst[inn]]
    cur = [np.zeros(nx), np.zeros(ny)]
    for a in (0, 1):
        cur[a][cls[a]] = xy[a]
    edges = [[(cls[a][org[k]], cls[a][dst[k]]) for k in range(len(org))
              if dr[k] == a and OUT not in (face[k], face[s.twin[k]])] for a in (0, 1)]
    edges = [np.array(e).T for e in edges]
    slack = lambda gap: np.clip(np.minimum(.45 * gap, (gap - .5) / 2), 0, None)   # gaps never go under .5
    full = lambda c: np.array([c[0][cx], c[1][cy]])
    vis = [visible(s, full(cur), a, cls[a], A) for a in (0, 1)]
    assert all(v is not None for v in vis), "inicio com cruzamento"
    for it in range(rounds):
        move = it % 2                          # one axis at a time: never crosses
        P, Q, W, K, box = [], [], [], [], []
        for a in (0, 1):
            off, room = a * nx, np.full(num[a], size[a] * .06)
            p, q, f = vis[a]
            rim = (f == SEA) & ((cur[a][p] < 1e-9) | (cur[a][q] > size[a] - 1e-9))
            e, g = edges[a]
            P += [off + p, off + e]; Q += [off + q, off + g]
            W += [np.where(rim, 1.5, wish[f] * (RADIAL if POLAR and a == 1 else 1)), np.full(len(e), BORDER)]
            K += [np.where(rim, 3, f == SEA), np.full(len(e), 2)]
            p, q = np.r_[p, e], np.r_[q, g]
            d = slack(cur[a][q] - cur[a][p])
            np.minimum.at(room, p, d); np.minimum.at(room, q, d)
            if a != move:
                room[:] = 0
            lo, hi = np.maximum(cur[a] - room, 0), np.minimum(cur[a] + room, size[a])
            lo[cur[a] < 1e-9] = hi[cur[a] < 1e-9] = 0
            m = cur[a] > size[a] - 1e-9; lo[m] = hi[m] = size[a]
            box += list(zip(lo.tolist(), hi.tolist()))
        P, Q, W, K = map(np.concatenate, (P, Q, W, K))
        kw = np.array([1.0, SEAW, 1.0, .05])[K]
        def energy(z):
            X, Y = z[:nx], z[nx:]
            if POLAR:                          # area on the disc: sum of (x0 - x1) G(y)
                k, R1 = POLAR
                Gy, dG, dX = k * (R1 * Y[y0] - Y[y0] ** 2 / 2), k * (R1 - Y[y0]), X[x0] - X[x1]
                ar = np.bincount(F, dX * Gy, len(fs))
            else:
                ar = np.bincount(F, (X[x0] * Y[y1] - X[x1] * Y[y0]) / 2, len(fs))
            r = np.log(np.maximum(ar, 1e-6) / T)
            d = wa * 2 * r / np.maximum(ar, 1e-6) / 2
            dF = d[F]
            if POLAR:
                dF = 2 * dF
                g = np.bincount(x0, dF * Gy, len(z)) - np.bincount(x1, dF * Gy, len(z))
                g += np.bincount(nx + y0, dF * dX * dG, len(z))
            else:
                g = np.bincount(x0, dF * Y[y1], len(z)) - np.bincount(x1, dF * Y[y0], len(z))
                g += np.bincount(nx + y1, dF * X[x0], len(z)) - np.bincount(nx + y0, dF * X[x1], len(z))
            u = np.maximum((z[Q] - z[P]) / W, 1e-9)
            low, e = u < 1, u - 1
            lg = np.log(u)                     # too narrow: grows without bound
            wide = (K % 2 == 1) & ~low             # sea wider than a channel
            far = wide & (e > 1)
            E = (wa * r * r).sum() + (kw * np.where(low, lg * lg, np.where(far, 2 * e - 1, np.where(wide, e * e, 0)))).sum()
            de = kw * np.where(low, 2 * lg / u, np.where(far, 2, np.where(wide, 2 * e, 0))) / W
            g = g + np.bincount(Q, de, len(z)) - np.bincount(P, de, len(z))
            if TIES:                           # the seam: both sides at one height
                gap = z[nx + ta] - z[nx + tb]
                E += TIEW * (gap * gap).sum()
                np.add.at(g, nx + ta, 2 * TIEW * gap); np.add.at(g, nx + tb, -2 * TIEW * gap)
            return E, g
        z0 = np.r_[cur[0], cur[1]]
        z = minimize(energy, z0, jac=True, method="L-BFGS-B", bounds=box, options=dict(maxiter=20))
        new = [z.x[:nx].copy(), z.x[nx:].copy()]
        nv = list(vis)                         # moving x changes who faces whom in y
        nv[1 - move] = visible(s, full(new), 1 - move, cls[1 - move], A)
        assert nv[1 - move] is not None, "cruzamento"
        cur, vis = new, nv
        if it == 60 and z.fun > cutoff:
            raise Hopeless
    assert all(visible(s, full(cur), a, cls[a], A) is not None for a in (0, 1)), "cruzamento"
    if TIES:                                   # seam pieces in order: no piece may meet the one after next
        L, R = cur[1][ta], cur[1][tb]
        assert (L[:-1] < R[1:]).all() and (R[:-1] < L[1:]).all(), "costura"
    ar = area(s, full(cur), fs)
    err = np.abs(ar / T - 1)[wa > 0]
    return full(cur), energy(np.r_[cur[0], cur[1]])[0], (float(np.median(err)), float(err.max()), ar[fi[SEA]] / w / h if SEA in fi else 0.)


def area(s, xy, fs):
    A = collections.Counter()
    for k in range(len(s.org)):
        (x0, y0), (x1, y1) = xy[:, s.org[k]], xy[:, s.dst(k)]
        if POLAR:
            A[s.face[k]] += (x0 - x1) * POLAR[0] * (POLAR[1] * y0 - y0 * y0 / 2)
        else:
            A[s.face[k]] += (x0 * y1 - x1 * y0) / 2
    return np.array([A[f] for f in fs])


class Hopeless(Exception):
    """Far behind the best drawings: not worth finishing."""


def targets(net, M, F):
    units = {i: m["alvo"] for i, m in enumerate(M["meta"], 1) if i in net.face}
    for a, b in net.loops:                     # enclaves live inside their host
        i, host = (a, b) if b in units else (b, a)
        units[host] += 2.2
    lake = {i for i, m in enumerate(M["meta"], 1) if m["c"] is None}
    tgt = {i: 3 if i in lake else u + 3 for i, u in units.items()}
    k = F["w"] * F["h"] * .92 / sum(tgt.values())
    tgt = {i: u * k for i, u in tgt.items()}; tgt[SEA] = 1.0
    return tgt, lake


def sea_targets(net, M, F):
    """Countries by number of contacts, seas by the size set in mares.py, plus room for islands."""
    sys.path.insert(0, "scripts")
    from mares import MARES
    deg = collections.Counter(i for p in M["pares"] for i in p)
    units = {}
    for i, m in enumerate(M["meta"], 1):
        if i in net.face:
            units[i] = MARES[m["c"]][1] if m["mar"] else 3 if m["c"] is None else 4.5 + .85 * deg[i]
    for a, b in net.loops + [(a, h) for a, b, h in M["grupos"]]:
        i, host = (a, b) if b in net.face else (b, a)
        if host != OUT:
            units[host] += 4.5 if M["meta"][host - 1]["mar"] else 2.2
    k = F["w"] * F["h"] / sum(units.values())
    return {i: u * k for i, u in units.items()}, {i for i, m in enumerate(M["meta"], 1) if m["c"] is None}


def setup(name):
    global NET, F, TGT, LAKE, HOSTS, POLAR, TIES
    if name.startswith("polar"):
        with contextlib.redirect_stdout(io.StringIO()):
            M = pickle.load(open(f"dados/processados/{name}.pkl", "rb")); NET = Net(M.pop("grade").astype(int))
        F = FORMS[name]; Q = M["polar"]; F["corners"] = Q["cantos"]
        k, R1 = 2 * math.pi / F["w"], F["h"] + RADIUS0
        POLAR = (k, R1)
        ids = {p: i for i, p in enumerate(sorted(set(NET.org)))}
        TIES = [(ids[a], ids[b]) for a, b in Q["amarras"]]
        TGT, LAKE = sea_targets(NET, M, F)
        for i in M["metades"]:                 # each half of a cut sea gets half its size
            TGT[i] /= 2
        centre = next(i for i, m in enumerate(M["meta"], 1) if m["c"] == Q["mares"][0] and not m["extra"])
        scale = math.pi * R1 ** 2 / sum(TGT.values())
        TGT = {i: v * scale for i, v in TGT.items()}
        TGT[centre] -= math.pi * RADIUS0 ** 2  # the centre circle belongs to it
        assert TGT[centre] > 0
        HOSTS = {f for p in NET.loops for f in p if f in NET.face and f != OUT and not M["meta"][f - 1]["mar"]}
        return M
    if name == "mares":
        with contextlib.redirect_stdout(io.StringIO()):
            M = pickle.load(open("dados/processados/mar_grade.pkl", "rb")); NET = Net(M.pop("grade").astype(int))
        project = importlib.import_module("13_base_mares").project
        F = FORMS[name]; F["corners"] = [tuple((c - M["canto"]) / 2) for c in project(np.array(F["lonlat"], float))]
        TGT, LAKE = sea_targets(NET, M, F)
        HOSTS = {f for p in NET.loops for f in p if f in NET.face and f != OUT and not M["meta"][f - 1]["mar"]}
        return M
    with contextlib.redirect_stdout(io.StringIO()):
        l, M = grid(); NET = Net(l)
    HOSTS = {f for p in NET.loops for f in p if f in NET.face}
    F = FORMS[name]; TGT, LAKE = targets(NET, M, F)
    return M


def trial(job):
    """One full drawing for one set of bend prices; lower score is better."""
    price, cutoff = job
    try:
        t, r, first = turns(NET, F["corners"], price)
        s = Draw(NET, t, r, first)
        xy, e, info = optimise(s, first_layout(s), F["w"], F["h"], TGT, LAKE, cutoff)
        return e + BEND * r.sum(), int(r.sum()), info, vars(s), xy, price
    except Hopeless:
        return 1e9, 0, "abandonada", None, None, price
    except AssertionError as err:
        return 1e9, 0, str(err), None, None, price


def child(rng, a, b):
    """Mix two parents, then re-draw a few prices."""
    both = lambda v: np.repeat(v, 2)           # the two sides of a border go together
    k = len(a) // 2
    p = np.where(both(rng.random(k) < .85), a, b)
    m = rng.random(k) < rng.choice([.02, .05, .15])
    p[both(m)] = rng.uniform(.2, 1.8, 2 * m.sum())
    for i in np.flatnonzero(m & (rng.random(k) < .25)):
        h = 2 * i + rng.integers(0, 2)
        p[h], p[h ^ 1] = -.6, 1.5              # invites an extra bend here
    return p


if __name__ == "__main__":
    name, gens, cpus = sys.argv[1], int(sys.argv[2]), int(os.environ.get("NUCLEOS", max(1, os.cpu_count() - 2)))
    M = setup(name)
    rng, pool, n = np.random.default_rng(7), [], NET.n
    print("==", name, "nucleos", cpus)
    stale = 0
    with multiprocessing.Pool(cpus, setup, (name,)) as work:
        for g in range(gens):
            t0 = time.time()
            if g == 0:
                todo = [np.ones(n) + rng.random(n) * 1e-3] + [rng.uniform(.2, 1.8, n) for _ in range(8 * cpus - 1)]
                for p in todo[1:]:
                    for h in rng.choice(n, rng.integers(0, 30), replace=False):
                        if p[h ^ 1] > 0:
                            p[h], p[h ^ 1] = -.6, 1.5
            else:
                todo = [child(rng, pool[int(i)][5], pool[int(j)][5]) for i, j in rng.integers(0, len(pool), (6 * cpus, 2))]
            best = pool[0][0] if pool else 1e9
            cutoff = pool[-1][0] * 1.25 if pool else 1e9
            res = work.map_async(trial, [(x, cutoff) for x in todo], chunksize=1).get(timeout=600)
            cut = sum(x[2] == "abandonada" for x in res)
            fail = collections.Counter(x[2] for x in res if x[3] is None and x[2] != "abandonada")
            pool = sorted(pool + [x for x in res if x[3] is not None], key=lambda x: x[0])
            keep, seen = [], set()
            for x in pool:
                if round(x[0], 3) not in seen:
                    seen.add(round(x[0], 3)); keep.append(x)
            pool = keep[:12]
            b = pool[0]
            print(f"  {g}: {time.time() - t0:.0f}s nota {b[0]:.1f} (10o {pool[-1][0]:.1f}) dobras {b[1]} area erro mediano {b[2][0]:.2f} max {b[2][1]:.2f} mar {b[2][2]:.1%} abandonadas {cut} falhas {dict(fail)}")
            pickle.dump(dict(draw=b[3], xy=b[4], loops=NET.loops, meta=M["meta"], form=F, nota=b[0], grupos=M.get("grupos", [])),
                        open(f"dados/processados/orto_{name}.pkl", "wb"))
            stale = stale + 1 if best - b[0] < 1 else 0
            if stale == 8:
                print("  estagnou"); break
