"""Finish the straight-line versions: island frame, enclaves, audit, files.

Run after 08: python scripts/09_desenha_retas.py quadrado losango retangulo
Run after 10: python scripts/09_desenha_retas.py diagonais
Writes topo_mundo_FORM.svg and mapa_ligado_FORM.html at the project root.
"""
import collections, importlib, json, math, pickle, sys
import numpy as np
import shapely
from shapely.affinity import affine_transform
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
sys.path.insert(0, "scripts")
from paises import ANEL, NOMES, PECAS_ANEL
saida = importlib.import_module("04_gera_saida")
saida.CENTRE = True
OUT, SEA = 999, 0
GAP, DEPTH, SPACE = 22, 74, 14             # frame: distance, thickness, space between islands
LAYOUT = {"losango": "quadrado",          # the diamond is the square turned 45 degrees
          "diagonais": "quadrado"}         # same network, new positions from 10_diagonais.js
CREDITO = ("Desenho próprio, calculado a partir da rede de fronteiras. Fronteiras: mledoze/countries (ODbL). "
           "Posições iniciais e mapa comum: Natural Earth. Ideia original: The Topologist's Map of the World, de Tom Comerford (2020).")
CSS = "\n#topo .pais,svg>.pais{stroke-width:2.4;stroke-linejoin:miter}.lago{stroke-width:2.4}"


def polygons(d):
    s, xy, out = d["draw"], d["xy"], {}
    seen = set()
    for h in range(len(s["org"])):
        f = s["face"][h]
        if h in seen or f in (OUT, SEA):
            continue
        p, k = [], h
        while k not in seen:
            seen.add(k); p.append(tuple(xy[:, s["org"][k]])); k = s["nxt"][k]
        assert f not in out
        out[f] = Polygon(p)
        assert out[f].is_valid, d["meta"][f - 1]["nome"]
    return out


def polygons_diagonal(path, margin=20):
    """Faces of the octilinear layout; every line must run at a multiple of 45 degrees."""
    d, walk = json.load(open(path)), collections.defaultdict(dict)
    P = np.column_stack([d["x"], d["y"]]) - margin
    for u, v, r, l in d["segs"]:
        dx, dy = np.abs(P[u] - P[v])
        assert min(dx, dy, abs(dx - dy)) < 1e-5, ("linha fora de 45 graus", u, v, r, l)
        for f, a, b in ((r, u, v), (l, v, u)):
            if f not in (OUT, SEA):
                assert a not in walk[f]
                walk[f][a] = b
    out = {}
    for f, nxt in walk.items():
        p = [next(iter(nxt))]
        while nxt[p[-1]] != p[0]:
            p.append(nxt[p[-1]])
        assert len(p) == len(nxt), f
        out[f] = Polygon(P[p])
        assert out[f].is_valid, f
    return out


def enclave(host, size):
    """Square tucked into a corner of the host, leaving room for its name."""
    while size > 8:
        m = size * .28
        room = host.buffer(-(size / 2 + m), join_style=2)
        if not room.is_empty and size * size < host.area * .3:
            pts = shapely.get_coordinates(room)
            c = host.centroid
            x, y = max(pts, key=lambda q: math.hypot(q[0] - c.x, q[1] - c.y))
            return box(x - size / 2, y - size / 2, x + size / 2, y + size / 2)
        size *= .93
    raise ValueError("sem espaco para encravado")


def frame(w, h):
    """Island nations in order around the frame, Tonga at the map's right."""
    n, L = len(ANEL), [w, h, w, h]
    cum = np.cumsum([0] + L) / sum(L)
    count = np.diff(np.round(cum * n).astype(int))
    tonga = count[0] + count[1] // 2
    seq = collections.deque(ANEL); seq.rotate(int(tonga))
    seq, out = list(seq), []
    for side, k in enumerate(count):
        use, seq = seq[:k], seq[k:]
        length = L[side]
        unit = (length - SPACE * (k - 1)) / k
        t = 0
        for s in use:
            cs = s.split("|")
            parts = {"CY|GB": [.6, .4]}.get(s, [1 / len(cs)] * len(cs))
            for c, v in zip(cs, parts):
                a, b = t, t + unit * v
                g = {0: box(a, -GAP - DEPTH, b, -GAP), 1: box(w + GAP, a, w + GAP + DEPTH, b),
                     2: box(w - b, h + GAP, w - a, h + GAP + DEPTH), 3: box(-GAP - DEPTH, h - b, -GAP, h - a)}[side]
                out.append(dict(c=c, nome=PECAS_ANEL.get((s, c), NOMES[c]), geom=g, extra=(s, c) in PECAS_ANEL, anel=True))
                t = b
            t += SPACE
    assert not seq
    return out


def audit(pieces, lake, target):
    g = [p["geom"] for p in pieces]
    tree, got, over = shapely.STRtree(g), collections.Counter(), 0
    for i, p in enumerate(pieces):
        for j in tree.query(g[i].buffer(.5)):
            if j > i:
                over += g[i].intersection(g[j]).area
                if pieces[j]["c"] != p["c"]:
                    L = g[i].buffer(.05).intersection(g[j].boundary).length
                    if L > .5:
                        got[frozenset((p["c"], pieces[j]["c"]))] += L
    shore = unary_union(g + [lake]).buffer(.01, join_style=2).boundary
    coast = {p["c"] for p in pieces if p["geom"].buffer(.05).intersection(shore).length > 4}
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    land = {c["cca2"] for c in raw if c["landlocked"]} | {"XK"}
    have = {p["c"] for p in pieces}
    f = lambda s: sorted("-".join(sorted(e)) for e in s)
    print("pecas", len(pieces), "codigos", len(have), "fronteiras", len(got), "de", len(target),
          "| FALTAM", f(target - set(got)), "SOBRAM", f(set(got) - target))
    print("mais curtas", sorted((round(v, 1), "-".join(sorted(e))) for e, v in got.items())[:8])
    print("costa faltando", sorted(have - land - coast), "sobrando", sorted(land & coast), "sobreposicao", round(over, 4))
    return target == set(got) and have == set(NOMES) and coast == have - land and over < .01


if __name__ == "__main__":
    for form in sys.argv[1:]:
        d = pickle.load(open(f"dados/processados/orto_{LAYOUT.get(form, form)}.pkl", "rb"))
        saida.ANGLES = [0, -45, 45] if form == "losango" else [0, -90]
        F, meta = d["form"], d["meta"]
        if form == "diagonais":
            poly = polygons_diagonal("dados/processados/diagonais.json")
            saida.ANGLES = [0, -90, -45, 45]
        else:
            poly = polygons(d)
        print("==", form)
        typical = math.sqrt(np.median([g.area for g in poly.values()]))
        inside = collections.defaultdict(list)
        for a, b in d["loops"]:
            i, host = (a, b) if b in poly else (b, a)
            q = enclave(poly[host], typical * .62)
            # keep the hole's edge and the enclave's edge identical
            poly[host] = poly[host].difference(q); inside[host].append((i, q))
        for v in inside.values():
            poly.update(v)
        pieces, lake = [], None
        for i, g in sorted(poly.items()):
            m = meta[i - 1]
            if m["c"]:
                pieces.append(dict(c=m["c"], nome=m["nome"], geom=g, extra=m["extra"], anel=False))
            else:
                lake = g
        pieces += frame(F["w"], F["h"])
        print("AUDITORIA", "OK" if audit(pieces, lake, saida.D["target"]) else "COM PROBLEMAS")
        if form == "losango":
            k = math.sqrt(.5)
            T = [k, k, -k, k, 0, 0]            # Russia goes to the top, the Americas to the left
            for p in pieces:
                p["geom"] = affine_transform(p["geom"], T)
            lake = affine_transform(lake, T)
        x0, y0, x1, y1 = shapely.total_bounds([p["geom"] for p in pieces])
        vb = f"{x0 - 24:.0f} {y0 - 24:.0f} {x1 - x0 + 48:.0f} {y1 - y0 + 48:.0f}"
        saida.save((f"topo_mundo_{form}", f"mapa_ligado_{form}"), vb, saida.topo(pieces, lake),
                   "Só importa quem faz fronteira com quem. Tamanho, forma e distância não significam nada.",
                   "A posição das ilhas na moldura é só aproximada.", CREDITO, css=CSS)
