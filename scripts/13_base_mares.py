"""Water version, step 1: seas and oceans as pieces, real geography.

The map is drawn around a point in eastern Europe, so the Pacific, on the far side of
the globe, becomes the ring around everything else. Here no land bridge is
needed: the sea between two parts of a country is drawn, so each part that has
a land border is a piece of its own. Writes a label grid whose touching pairs
are exactly those of the geography. Run: python scripts/13_base_mares.py
"""
import collections, importlib, json, pickle, sys
import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import Polygon, shape
sys.path.insert(0, "scripts")
from mares import MARES
from paises import NOMES
base = importlib.import_module("05_base_geografica")
grade = importlib.import_module("07_corrige_grade")

OUT = 999                                  # the Pacific
K, R, LON, LAT, REACH, LENS = 20, 3000, 25, 42, 155, 60
base.BRIDGES = {"JP": [((140.8, 41.0), (140.6, 42.2), .3)],                     # Honshu and Hokkaido
                "PH": [((124, 12.9), (124.9, 11.5), .3), ((125, 11.2), (125.5, 9.2), .3)],   # Luzon to Mindanao
                "ID": [((105, -5.5), (106.5, -6.4), .3)]}                      # Sumatra and Java
base.KEEP.update({"US": [(-150, 64, "Alasca (Estados Unidos)")], "GB": [(-6.7, 54.7, "Irlanda do Norte (Reino Unido)")],
                  "MY": [(102, 4, "Malásia Peninsular (Malásia)")],
                  "ID": [(114, 0, "Kalimantan (Indonésia)"), (124.2, -9.6, "Timor Ocidental (Indonésia)"), (138, -4, "Papua (Indonésia)")]})
HAIR = 4                                   # shorter contacts than this many cells are drawing noise
# Islands shared by two pieces and lying in one sea: not linked to the rest of the network
GROUPS = {"Chipre": "Dhekelia (Reino Unido)", "Timor-Leste": "Timor Ocidental (Indonésia)",
          "Irlanda": "Irlanda do Norte (Reino Unido)"}


def project(a):
    """Azimuthal, centre enlarged; any smooth map keeps who touches whom."""
    lon, lat, p = np.radians(a[:, 0] - LON), np.radians(a[:, 1]), np.radians(LAT)
    c = np.degrees(np.arccos(np.clip(np.sin(p) * np.sin(lat) + np.cos(p) * np.cos(lat) * np.cos(lon), -1, 1)))
    x, y = np.cos(lat) * np.sin(lon), np.cos(p) * np.sin(lat) - np.sin(p) * np.cos(lat) * np.cos(lon)
    r = R * (1 - np.exp(-c / LENS)) / (1 - np.exp(-REACH / LENS)) / np.maximum(np.hypot(x, y), 1e-9)
    return np.c_[R + r * x, R - r * y]


def unproject():
    y, x = np.mgrid[0:2 * R, 0:2 * R].astype("f4") + .5
    x, y = x - R, R - y
    r = np.hypot(x, y); far = r >= R
    c = np.radians(-LENS * np.log(1 - np.minimum(r / R, 1) * (1 - np.exp(-REACH / LENS))))
    p = np.radians(LAT); sc, cc = np.sin(c), np.cos(c)
    lat = np.degrees(np.arcsin(np.clip(cc * np.sin(p) + y * sc * np.cos(p) / np.maximum(r, 1e-6), -1, 1)))
    lon = LON + np.degrees(np.arctan2(x * sc, r * cc * np.cos(p) - y * sc * np.sin(p)))
    return (lon + 180) % 360 - 180, lat, far


def sea_table():
    """Sea of every point of a plain longitude and latitude grid."""
    own = {n.lower(): i for i, (_, _, s) in enumerate(MARES.values(), 1) for n in s.split("|")}
    areas = []
    for res in ("50m", "10m"):
        for f in json.load(open(f"dados/brutos/natural_earth_mares/mares_{res}.geojson", encoding="utf8"))["features"]:
            i = own.get((f["properties"]["name"] or "").lower())
            if i:
                areas.append((i, shape(f["geometry"])))
    im = Image.new("I", (360 * K, 180 * K), 0); d = ImageDraw.Draw(im)
    for i, g in sorted(areas, key=lambda t: -t[1].area):
        for q in getattr(g, "geoms", [g]):
            d.polygon([((x + 180) * K, (90 - y) * K) for x, y in q.exterior.coords], fill=i)
    a = np.array(im).astype(int)
    # the source stops the Sea of Okhotsk short of Hokkaido
    k = list(MARES).index("m_okh") + 1
    a[int((90 - 46.5) * K):int((90 - 43.8) * K), int((180 + 142) * K):int((180 + 145.4) * K)] = k
    _, ij = nd.distance_transform_edt(a == 0, return_indices=True)
    return a[tuple(ij)]


def pieces():
    out, seas = base.build()
    js = json.load(open("dados/brutos/natural_earth/paises_50m.geojson", encoding="utf8"))
    gl = max((q for f in js["features"] if f["properties"]["iso_a2_eh"] == "GL" for q in shape(f["geometry"]).geoms), key=lambda q: q.area)
    dk = next(p for p in out if p[1] == "Ilha Hans (Dinamarca)")
    ca = next(p for p in out if p[1] == "Ilha Hans (Canadá)")
    dk[1], dk[2] = "Groenlândia (Dinamarca)", gl.union(dk[2]).difference(ca[2])
    dk[2] = max(getattr(dk[2], "geoms", [dk[2]]), key=lambda q: q.area)
    assert base.check(out)
    return out, seas[0]


if __name__ == "__main__":
    out, lake = pieces()
    n, codes = len(out), list(MARES)
    nm = ["-"] + [p[1] for p in out] + ["Mar Cáspio"] + codes
    first = n + 2                          # label of the first sea
    table = sea_table()
    lon, lat, far = unproject()
    l = table[((90 - lat) * K).astype(int).clip(0, 180 * K - 1), ((lon + 180) * K).astype(int).clip(0, 360 * K - 1)]
    del lon, lat
    pac = codes.index("o_pac") + 1
    l = np.where(far | (l == pac), OUT, l + first - 1)
    im = Image.fromarray(l.astype("i4"), "I"); d = ImageDraw.Draw(im)
    for i, g in sorted(enumerate([p[2] for p in out] + [lake], 1), key=lambda t: -t[1].area):
        q = shapely.transform(shapely.segmentize(g, .2), project)
        d.polygon([(x - .5, y - .5) for x, y in q.exterior.coords], fill=i)
    l = np.array(im)
    y, x = np.where(l != OUT)               # the far Pacific only costs time
    l = np.pad(l[y.min():y.max() + 1, x.min():x.max() + 1], 8, constant_values=OUT)
    shift = [int(x.min()) - 8, int(y.min()) - 8]
    name = lambda i: "o_pac" if i == OUT else nm[i]
    for _ in range(4):
        if not grade.relink(l, upto=first - 1):     # a sea must never cut through land
            break
    l, _ = grade.defrag(l, 0)
    P = grade.piece_pairs([p[2] for p in out] + [lake])
    P = {p for p in P if p[0]}
    C = grade.contacts(l)
    wet = lambda i: i >= first
    show = collections.defaultdict(list)
    for (a, b), k in C.items():
        if wet(b):
            show[name(b)].append((k, name(a)))
            if wet(a):
                show[name(a)].append((k, name(b)))
    for s in codes:
        print(s, " ".join(f"{m}:{k}" for k, m in sorted(show[s], reverse=True)))
    print("terra-terra: faltam", [(name(a), name(b)) for a, b in P - set(C)], "sobram", [(name(a), name(b), C[a, b]) for a, b in C if not wet(b) and (a, b) not in P])
    print("descartados por um fio", [(name(a), name(b), k) for (a, b), k in C.items() if wet(b) and k < HAIR])
    P |= {p for p, k in C.items() if wet(p[1]) and k >= HAIR}
    nm += ["?"] * (OUT - len(nm)) + ["o_pac"]
    l = grade.exact(l, P, nm, first - 1)
    assert set(grade.contacts(l)) == P and not len(grade.crossings(l)) and grade.defrag(l, 0)[1] == 0
    groups = []
    for a, b in GROUPS.items():
        a, b = nm.index(a), nm.index(b)
        host = {j for p in P for i, j in (p, p[::-1]) if i in (a, b)} - {a, b}
        assert len(host) == 1, (nm[a], [nm[h] for h in host])
        groups.append((a, b, host.pop()))
        l[(l == a) | (l == b)] = groups[-1][2]
    meta = [dict(c=c, nome=m, extra=x, mar=False) for c, m, x in (p[:2] + [p[3]] for p in out)]
    meta += [dict(c=None, nome="Mar Cáspio", extra=True, mar=False)] + [dict(c=s, nome=s, extra=False, mar=True) for s in codes]
    pickle.dump(dict(grade=l.astype("<i2"), pares=P, meta=meta, grupos=groups, canto=shift), open("dados/processados/mar_grade.pkl", "wb"))
    print("GRADE OK", len(P), "contatos,", sum(wet(p[1]) for p in P), "com mar")
