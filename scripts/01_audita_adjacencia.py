"""Extract country adjacency from both map JPGs and compare with border datasets.

Run from the project root: python scripts/01_audita_adjacencia.py
Requires numpy, scipy, pillow, networkx.
"""
import collections, csv, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd

GREEN = np.array([159, 200, 135])
MIN_CONTACT = 9  # pixels of shared border; fewer means a corner touch
IMAGES = {"original": "referencias/imagens/hbv9ck4s2bsd1.jpeg",
          "revisada": "referencias/imagens/1l9fsn0k3h3d1.jpeg"}

# Region ids of the original image's labelling (4-connected, colour distance < 50)
IDS = """CN 114;KR 265;KP 253;MN 367;RU 387;KG 276;TJ 273;UZ 370;TM 435;KZ 428;AF 345;NO 589;SE 646;FI 794
AZ 719;GE 772;AM 868;IR 551;IQ 773;TR 1030;SY 1071;JO 1073;PS 1224;IL 1375;LB 1435 1484;EG 1442;EE 1075;LV 1118
LT 1459;BY 1161;UA 1198;PL 1549;SK 1577;CZ 1704;MD 1647;RO 1728;BG 1432;GR 1543;MK 1775;AL 1610;XK 1928;ME 1698
BA 1896;RS 2147;HR 2608;SI 2849;HU 1680;AT 2045;DE 1874;DK 2061;NL 2323;BE 2394;LU 2587;FR 2616;CH 2628;LI 2725
ES 2868;AD 3045;PT 3110;IT 3131;SM 3168 3329;VA 3169 3255;PK 562;NP 797;BT 846;IN 838;BD 1050;MM 751;LA 614;VN 449
KH 588;TH 678;MY 806;BN 823;ID 996;PG 1028;TL 1226;SG 1225;KW 903 956;SA 976;QA 1007;AE 1111;OM 1203;YE 1249
SD 1443;ER 1444;DJ 1445;XS 1446;ET 1567;KE 1449;TZ 1450;MZ 1451;ZA 1452;SZ 1488 1598;LS 1654;MW 1623 1688;UG 1952
RW 1953;BI 1954;SS 1957;CF 2264;CD 1989;ZM 1814;ZW 1746;BW 1843;NA 1907;AO 2326;CG 2791;GA 3010;GQ 3183;CM 2844
LY 1846;TD 2283;TN 2217;DZ 2374;NE 2460;MA 2644;EH 2840;MR 2676;ML 2609;GN 2970;SN 3106;GM 3259;SL 3119;LR 3116
CI 3096;BF 2938;GH 3176;TG 3145;BJ 3104;NG 3084;CA 3538;US 3539;MX 3540;BZ 3541;GT 3542;SV 4637;NI 3544;CR 3545
CO 3547;VE 3548;GY 3549;SR 3550;BR 3555;UY 3552;AR 3553;PY 3964;PE 4644"""
# Regions without a usable id: a point inside, in original-image pixels
POINTS = {"HN": (774, 1452), "PA": (975, 1516), "SO": (1391, 922), "MC": (505, 1380), "GW": (1069, 1379),
          "BO": (1322, 1664), "CL": (1500, 1630), "EC": (1092, 1749)}

# Regions redrawn in the revised image (original-image scale)
REVISED = {"PY": [(1500, 1508)], "BO": [(1410, 1600)]}

# Short arcs the pixel count misses; confirmed by eye on an enlarged crop
CONFIRMED = {"original": set(), "revisada": {frozenset(("KE", "UG")), frozenset(("TZ", "UG"))}}


def segment(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(int)
    lab, _ = nd.label(np.abs(im - GREEN).sum(2) < 50)
    return im, lab, np.bincount(lab.ravel())


def inner_point(lab, i):
    ys, xs = np.where(lab == i)
    m = np.pad(lab[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == i, 1)
    d = nd.distance_transform_edt(m)
    y, x = np.unravel_index(d.argmax(), d.shape)
    return x + xs.min() - 1, y + ys.min() - 1


def near(lab, size, x, y, r=8):
    w = lab[y - r:y + r + 1, x - r:x + r + 1]
    yy, xx = np.where((w > 0) & (size[w] > 40))
    return w[yy[k := ((yy - r) ** 2 + (xx - r) ** 2).argmin()], xx[k]] if len(yy) else 0


def map_edges(path, pts, scale):
    im, lab, size = segment(path)
    codes, own = [None], np.zeros_like(lab)
    used = {}
    for c, ps in pts.items():
        codes.append(c)
        for x, y in ps:
            i = near(lab, size, round(x * scale), round(y * scale))
            if i == 0 or used.get(i, c) != c:
                print("   rotulo suspeito:", c, "->", used.get(i, "vazio"))
            used[i] = c
            own[lab == i] = len(codes) - 1
    blue = im[:, :, 2] - im[:, :, 0] > 50
    for _ in range(4):
        own = np.where((own == 0) & ~blue, nd.maximum_filter(own, 3), own)
    n = collections.Counter()
    for a, b in ((own[1:], own[:-1]), (own[:, 1:], own[:, :-1])):
        k = (a != b) & (a > 0) & (b > 0)
        n.update(frozenset((codes[u], codes[v])) for u, v in zip(a[k], b[k]))
    sea = nd.maximum_filter(blue, 7)
    c = np.bincount(own[sea], minlength=len(codes))
    return n, {codes[i] for i in range(1, len(codes)) if c[i] > 60}


def load_truth(nodes):
    raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
    iso = {c["cca3"]: c["cca2"] for c in raw}
    iso["UNK"] = "XK"
    m = {frozenset((iso[c["cca3"]], iso[b])) for c in raw for b in c["borders"]}
    g = set()
    for r in csv.DictReader(open("dados/brutos/geodatasource/GEODATASOURCE-COUNTRY-BORDERS.CSV", encoding="utf8"),):
        if r["country_border_code"]:
            g.add(frozenset((r["country_code"], r["country_border_code"])))
    return m, g


def show(es):
    return ", ".join(sorted("-".join(sorted(e)) for e in es)) or "nenhuma"


if __name__ == "__main__":
    _, lab0, _ = segment(IMAGES["original"])
    pts = {}
    for item in IDS.replace("\n", ";").split(";"):
        c, *ids = item.split()
        pts[c] = [inner_point(lab0, int(i)) for i in ids]
    pts.update({c: [p] for c, p in POINTS.items()})
    print("paises no mapa (fora anel):", len(pts))
    m, g = load_truth(pts)
    f = lambda s: {e for e in s if len(e) == 2 and e <= set(pts)}
    print("mledoze total", len(m), "| geodatasource total", len(g))
    print("so mledoze:", show(m - g)); print("so geodatasource:", show(g - m))
    import networkx as nx
    M = nx.Graph([tuple(e) for e in m])
    print("grafo mledoze planar?", nx.check_planarity(M)[0])
    with open("dados/processados/fronteiras_comparadas.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh); w.writerow(["a", "b", "mledoze", "geodatasource", "mapa_original", "mapa_revisado"])
        res = {}
        for k, p in IMAGES.items():
            print("\n==", k)
            q = {**pts, **REVISED} if k == "revisada" else pts
            n, coast = map_edges(p, q, Image.open(p).size[0] / lab0.shape[0])
            res[k] = {e for e, c in n.items() if c >= MIN_CONTACT} | CONFIRMED[k]
            print("arestas:", len(res[k]))
            print("FALTAM :", show(f(m) - res[k]))
            print("SOBRAM :", ", ".join(sorted(f"{'-'.join(sorted(e))}({n[e]})" for e in res[k] - f(m))))
            print("contato fraco:", ", ".join(sorted(f"{'-'.join(sorted(e))}({c})" for e, c in n.items() if c < MIN_CONTACT)))
            raw = json.load(open("dados/brutos/mledoze/countries.json", encoding="utf8"))
            land = {c["cca2"] for c in raw if c["landlocked"]}
            print("sem litoral, mas toca azul:", sorted(coast & land))
            print("com litoral, mas sem azul :", sorted(set(pts) - coast - land))
        for e in sorted(m | g | res["original"] | res["revisada"], key=sorted):
            if len(e) == 2:
                w.writerow(sorted(e) + [int(e in s) for s in (m, g, res["original"], res["revisada"])])
