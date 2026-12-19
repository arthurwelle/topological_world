"""Circle with seas, step 1: unroll the seas grid around a centre.

The grid of script 13 is read in polar coordinates around a chosen centre: angle
becomes x, distance becomes y. A seam runs from the centre out to the Pacific through
water only; the seas it crosses are cut into a left and a right half. Script 08 then
draws this rectangle with horizontal and vertical lines, and script 18 rolls it back
into a disc: horizontal lines become arcs, vertical lines become radii.
Run: python scripts/17_base_polar.py med|tr
Writes dados/processados/polar_<centre>.pkl.
"""
import collections, importlib, pickle, sys
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, "scripts")
M13 = importlib.import_module("13_base_mares")
grade = importlib.import_module("07_corrige_grade")

OUT, PAD, WIDE = 999, 8, 12000
SEAM_ATL = [(-12, 34), (-30, 0), (-40, -40), (-60, -55), (-68, -57.5)]
MED_W = [(20, 34), (16, 35.6), (12.8, 36.3), (10.5, 37.6), (7, 37.8), (0, 37), (-5.6, 35.95)]
# islands shared by two pieces, placed later inside their sea: where they really are
GROUP_AT = {"Chipre": (33.2, 35.0), "Timor-Leste": (125.8, -8.8), "Irlanda": (-8, 53.3)}
# centre, then the seam: lon, lat points; past the last one it runs straight out
CENTRES = {"med": dict(path=[(25, 34)] + MED_W + SEAM_ATL, seas=["m_med", "o_atl"]),
           "tr": dict(path=[(35, 39), (34.5, 36.4), (30, 34.5), (22, 34)] + MED_W[1:] + SEAM_ATL, seas=["TR", "m_med", "o_atl"])}


def seam(path):
    """Angle of the seam as a function of the distance to the centre."""
    P = M13.project(np.array(path, float))
    o = P[0]
    pts = [a + (b - a) * t - o for a, b in zip(P[:-1], P[1:]) for t in np.linspace(0, 1, 200, endpoint=False)]
    u = (P[-1] - P[-2]) / np.hypot(*(P[-1] - P[-2]))
    pts += [P[-1] - o + u * s for s in np.linspace(0, 6000, 600)]
    pts = np.array(pts[1:])
    rho, th = np.hypot(*pts.T), np.unwrap(np.arctan2(pts[:, 1], pts[:, 0]))
    keep = rho > np.maximum.accumulate(np.r_[-1, rho[:-1]]) + 1e-9
    print("costura: pontos que voltam para o centro", int((~keep).sum()), "de", len(keep))
    return o, rho[keep], th[keep]


def main(key):
    C = CENTRES[key]
    d = pickle.load(open("dados/processados/mar_grade.pkl", "rb"))
    l0, (sx, sy), meta = d["grade"].astype(int), d["canto"], list(d["meta"])
    idx = {m["c"]: i for i, m in enumerate(meta, 1) if not m["extra"]}
    nm = lambda i: "o_pac" if i == OUT else (meta[i - 1]["c"] or "casp") if not meta[i - 1]["extra"] else meta[i - 1]["nome"]
    o, r_s, t_s = seam(C["path"])
    ys, xs = np.nonzero(l0 != OUT)
    top = int(np.hypot(xs + sx + .5 - o[0], ys + sy + .5 - o[1]).max()) + 4
    H, W = top, WIDE
    l = np.full((H, W), OUT, np.int16)
    tp = 2 * np.pi * (np.arange(W) + .5) / W
    for j in range(H):                          # row 0 is the far edge
        rho = H - j - .5
        th = np.interp(rho, r_s, t_s) + tp
        x = (o[0] + rho * np.cos(th) - sx).astype(int)
        y = (o[1] + rho * np.sin(th) - sy).astype(int)
        ok = (x >= 0) & (y >= 0) & (x < l0.shape[1]) & (y < l0.shape[0])
        l[j, ok] = l0[y[ok], x[ok]]
    seas = [idx[s] for s in C["seas"]]
    assert (l[-1] == seas[0]).all(), "o centro nao esta na primeira peca"
    # where the seam reaches the Pacific it may graze the coast: past that point the
    # edges of the strip are Pacific only
    for cols in (slice(0, 3), slice(W - 3, W)):
        v = l[:, cols]
        j = H - 1
        while (v[j] != OUT).all():
            j -= 1
        gone = v[:j] != OUT
        print("tirados da borda", collections.Counter(nm(int(q)) for q in v[:j][gone]))
        v[:j][gone] = OUT
    # every sea the seam crosses, past the centre piece, splits in two
    halves, nid = {}, len(meta) + 1
    for s in seas[1:]:
        c, k = nd.label(l == s)
        size = np.bincount(c.ravel()); size[0] = 0
        left = max(set(c[:, 0]) - {0}, key=lambda q: size[q])
        right = max(set(c[:, -1]) - {0}, key=lambda q: size[q])
        assert left != right, nm(s)
        crumbs = (c > 0) & (c != left) & (c != right)
        l[c == left], l[c == right] = nid, nid + 1
        for side, j in (("esquerda", nid), ("direita", nid + 1)):
            halves[j] = s
            meta.append(dict(meta[s - 1], nome=f"{meta[s - 1]['nome']} ({side})", extra=True, metade=s))
        if crumbs.any():
            _, ij = nd.distance_transform_edt(crumbs, return_indices=True)
            l[crumbs] = l[tuple(ij)][crumbs]
            print("migalhas de", nm(s), int(crumbs.sum()))
        nid += 2
    orig = lambda i: halves.get(i, i)
    l = np.pad(l, PAD, constant_values=OUT).astype(int)
    P0 = set(grade.contacts(l0))
    Cn = grade.contacts(l)
    frame = {(min(a, OUT), max(a, OUT)) for a in [seas[0]] + list(halves)}
    good = {p for p in Cn if tuple(sorted((orig(p[0]), orig(p[1])))) in P0} | frame
    found = {tuple(sorted((orig(a), orig(b)))) for a, b in good}
    print("contatos perdidos no desenrolar:", [(nm(a), nm(b)) for a, b in P0 - found])
    print("contatos falsos:", [(nm(orig(a)), nm(orig(b)), k) for (a, b), k in Cn.items() if (a, b) not in good])
    names = ["-"] + [m["nome"] for m in meta]
    names += ["?"] * (OUT - len(names)) + ["o_pac"]
    l = grade.exact(l, good, names, len(meta))
    Cn = set(grade.contacts(l))
    assert Cn == good and not len(grade.crossings(l)) and grade.defrag(l, 0)[1] == 0
    # the two sides of the frame must read the same pieces in the same order
    x0, x1 = PAD, PAD + W - 1
    def column(x):
        v = l[PAD:PAD + H, x]
        cut = np.flatnonzero(v[1:] != v[:-1]) + 1
        return [orig(int(v[0]))] + [orig(int(v[t])) for t in cut], cut + PAD
    (a, ca), (b, cb) = column(x0), column(x1)
    assert a == b == [OUT] + [orig(s) for s in seas[::-1]], ([nm(q) for q in a], [nm(q) for q in b])
    # junctions between seam pieces sit at the same distance on both sides; the
    # first change, from the Pacific, gives the two top corners
    ties = [((x0, int(p)), (x1 + 1, int(q))) for p, q in zip(ca[1:], cb[1:])]
    corners = [(x0 / 2, ca[0] / 2), ((x1 + 1) / 2, cb[0] / 2), ((x1 + 1) / 2, (PAD + H) / 2), (x0 / 2, (PAD + H) / 2)]
    groups = []
    for a, b, h in d["grupos"]:
        if h in halves.values():               # which half of the cut sea holds it
            (px, py), = M13.project(np.array([GROUP_AT[meta[a - 1]["nome"]]], float)) - o
            rho = np.hypot(px, py)
            u = (np.arctan2(py, px) - np.interp(rho, r_s, t_s)) % (2 * np.pi)
            y, x = int(PAD + H - rho), int(PAD + u / 2 / np.pi * W)
            near = np.isin(l, [j for j, q in halves.items() if q == h])
            _, ij = nd.distance_transform_edt(~near[y - 40:y + 40, x - 40:x + 40], return_indices=True)
            h = int(l[y - 40 + ij[0, 40, 40], x - 40 + ij[1, 40, 40]])
            print(meta[a - 1]["nome"], "fica em", meta[h - 1]["nome"])
        groups.append((a, b, h))
    pickle.dump(dict(grade=l.astype("<i2"), pares=d["pares"], meta=meta, grupos=groups, metades=halves,
                     polar=dict(centro=key, mares=C["seas"], amarras=ties, cantos=corners, W=W, H=H, pad=PAD)),
                open(f"dados/processados/polar_{key}.pkl", "wb"))
    print("GRADE POLAR OK", key, l.shape, len(good), "contatos, amarras", ties)


if __name__ == "__main__":
    main(sys.argv[1])
