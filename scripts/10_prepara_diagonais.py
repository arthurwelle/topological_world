"""Starting point for a drawing with diagonals: the finished straight one.

The straight square pins many coasts to the outer frame. That is not a border,
so here a channel of sea runs all around and every coast is free to retreat.
In the version with seas this channel is the Pacific itself.
Run: python scripts/10_prepara_diagonais.py [mares]   (then node scripts/10_diagonais.js)
"""
import importlib, json, pickle, sys
sys.path.insert(0, "scripts")
ort = importlib.import_module("08_ortogonal")
MARGIN = 20

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "quadrado"
    ort.setup(name)
    d = pickle.load(open("dados/processados/orto_" + name + ".pkl", "rb"))
    s, xy, size = d["draw"], d["xy"] + MARGIN, d["form"]["w"] + 2 * MARGIN
    segs = []
    for h, t in enumerate(s["twin"]):
        if h < t:
            f = [ort.SEA if s["face"][k] == ort.OUT else int(s["face"][k]) for k in (h, t)]
            if f[0] != f[1]:
                segs.append([int(s["org"][h]), int(s["org"][t]), *f])
    n = int(s["nv"])
    x, y, lock = xy[0].tolist(), xy[1].tolist(), [0] * n
    for px, py in ((0, 0), (size, 0), (size, size), (0, size)):
        x.append(px); y.append(py); lock.append(3)
    # inside the box lies to the right of a clockwise walk (y grows downwards)
    segs += [[n + i, n + (i + 1) % 4, ort.SEA, ort.OUT] for i in range(4)]
    tgt = {str(int(f)): float(v) for f, v in {ort.SEA: 1, **ort.TGT}.items()}
    area = dict.fromkeys(tgt, 0.)
    for u, v, r, l in segs:
        a = (x[u] * y[v] - x[v] * y[u]) / 2
        for f, k in ((r, a), (l, -a)):
            if f != ort.OUT:
                area[str(f)] += k
    assert min(area.values()) > 0 and abs(sum(area.values()) - size * size) < 1
    json.dump(dict(size=size, x=x, y=y, lock=lock, segs=segs, target=tgt), open("dados/processados/" + ("diag" if name == "quadrado" else name) + "_inicio.json", "w"))
    print("vertices", len(x), "segmentos", len(segs), "mar", round(area["0"] / size ** 2, 3))
