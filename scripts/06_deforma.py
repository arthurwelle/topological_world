"""Version 2, step 2: density-equalising map (Gastner-Newman diffusion).

Moves every border point with one smooth flow, so neighbours stay neighbours,
until each country nears its target size: 2 units + 1 per neighbour.
Writes a label grid for step 3. Run: python scripts/06_deforma.py
"""
import collections, json, math, pickle
import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy import fft
from scipy import ndimage as nd

W, H = 1536, 960                 # label grid
GX, GY = W // 2, H // 2          # flow grid
UNIT = 400                       # grid cells per size unit
EXTRA_UNITS = 1.3                # separate pieces


def equal_earth(xy):
    a1, a2, a3, a4 = 1.340264, -.081106, .000893, .003796
    lon, lat = np.radians(xy[:, 0] - 11), np.radians(xy[:, 1])
    t = np.arcsin(math.sqrt(3) / 2 * np.sin(lat)); t2 = t * t; t6 = t2 ** 3
    x = 2 * math.sqrt(3) * lon * np.cos(t) / (3 * (9 * a4 * t6 * t2 + 7 * a3 * t6 + 3 * a2 * t2 + a1))
    return np.c_[x, -t * (a4 * t6 * t2 + a3 * t6 + a2 * t2 + a1)]


def raster(geoms, w, h, k):
    im = Image.new("I", (w, h), 0); d = ImageDraw.Draw(im)
    for i, g in sorted(enumerate(geoms, 1), key=lambda t: -t[1].area):
        d.polygon([(x * k - .5, y * k - .5) for x, y in g.exterior.coords], fill=i)
    return np.asarray(im).astype(int)


def flow(rho, P, steps=60):
    """Diffuse rho to uniform and carry points P along."""
    ky = np.pi * np.arange(GY) / GY; kx = np.pi * np.arange(GX) / GX
    k2 = ky[:, None] ** 2 + kx[None] ** 2
    R = fft.dctn(rho, norm="ortho")
    ts = np.concatenate([[0], np.geomspace(.5, 4 * GX, steps)])
    def vel(t, P):
        r = fft.idctn(R * np.exp(-k2 * t), norm="ortho", workers=2)
        gy, gx = np.gradient(r)
        c = [P[:, 1] - .5, P[:, 0] - .5]
        f = lambda a: nd.map_coordinates(a, c, order=1, mode="nearest")
        return -np.c_[f(gx), f(gy)] / f(r)[:, None]
    for a, b in zip(ts, ts[1:]):
        v = vel(a, P)
        P = P + (b - a) * vel((a + b) / 2, P + (b - a) / 2 * v)
        P[:, 0] = P[:, 0].clip(.5, GX - .5); P[:, 1] = P[:, 1].clip(.5, GY - .5)
    return P


if __name__ == "__main__":
    out, seas = pickle.load(open("dados/processados/base_v2.pkl", "rb"))
    target = pickle.load(open("dados/processados/topo.pkl", "rb"))["target"]
    nviz = collections.Counter(c for e in target for c in e)
    meta = [dict(c=c, nome=n, extra=x, alvo=EXTRA_UNITS if x else 2 + nviz[c]) for c, n, _, x in out]
    meta.append(dict(c=None, nome="Mar Cáspio", extra=True, alvo=4))
    geo = [p[2] for p in out] + [seas[0]]
    geo = [shapely.Polygon(g.exterior, [h for h in g.interiors if h.length > .3]) for g in geo]
    # shared vertices: node every border against its neighbours, then densify
    geo = list(shapely.coverage_simplify(np.array(geo), .03))
    geo = [shapely.transform(shapely.segmentize(g, .4), equal_earth) for g in geo]
    b = shapely.total_bounds(geo)
    s = min(GX * .86 / (b[2] - b[0]), GY * .84 / (b[3] - b[1]))
    off = np.array([GX / 2 - s * (b[0] + b[2]) / 2, GY / 2 - s * (b[1] + b[3]) / 2])
    geo = [shapely.transform(g, lambda a: a * s + off) for g in geo]
    alvo = np.array([m["alvo"] for m in meta]) * UNIT / 4     # flow-grid cells
    print("terra alvo / tela: %.2f" % (alvo.sum() / GX / GY))
    for it in range(14):
        areas = np.array([g.area for g in geo])
        print(it, "razao area/alvo: min %.2f mediana %.2f max %.2f" % (
            (areas / alvo).min(), np.median(areas / alvo), (areas / alvo).max()))
        lab = raster(geo, GX, GY, 1)
        dens = np.concatenate([[1], np.clip(alvo / areas, .25, 6)])
        sea = (GX * GY - alvo.sum()) / max((lab == 0).sum(), 1)
        dens[0] = np.clip(sea, .3, 1.5)
        rho = nd.gaussian_filter(dens[lab], 1.2 if it > 4 else 2.5, mode="nearest")
        xy = shapely.get_coordinates(geo)
        geo = list(shapely.set_coordinates(np.array(geo), flow(rho, xy)))
    lab = raster(geo, W, H, W / GX)
    lab.astype("<i2").tofile("dados/processados/v2_inicio.bin")
    pickle.dump((meta, geo), open("dados/processados/v2_geo.pkl", "wb"))
    json.dump(dict(W=W, H=H, unit=UNIT, meta=meta), open("dados/processados/v2_meta.json", "w", encoding="utf8"), ensure_ascii=False)
    print("geometrias invalidas:", [meta[i]["nome"] for i, g in enumerate(geo) if not g.is_valid])
    print("pecas sem celulas:", [meta[i - 1]["nome"] for i in range(1, len(geo) + 1) if not (lab == i).any()])
