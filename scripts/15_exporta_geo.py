"""Countries of the ordinary map as GeoJSON in degrees, for 15_projecoes.js.

Same outlines as the Equal Earth map of 04 (Western Sahara and Crimea moved), simplified
together so that the borders stay shared; d3 wants the outer rings clockwise.
"""
import importlib, json, sys
import numpy as np
import shapely
from shapely.geometry import mapping
from shapely.geometry.polygon import orient

sys.path.insert(0, "scripts")
from paises import CONT, HACHURADOS, NOMES
G = importlib.import_module("04_gera_saida")

land = G.geography()
codes = list(land)
geo = shapely.coverage_simplify(np.array(list(land.values())), .12)
feats = []
for c, g in zip(codes, geo):
    polys = [orient(q, -1) for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 0]
    if not polys:
        continue
    props = {"c": c, "k": G.SLUG[CONT[c]] if c else None, "h": c in HACHURADOS}
    feats.append({"type": "Feature", "properties": props, "geometry": mapping(shapely.MultiPolygon(polys))})
assert not set(NOMES) - {f["properties"]["c"] for f in feats}
json.dump({"type": "FeatureCollection", "features": feats}, open("dados/processados/paises_geo.json", "w"), separators=(",", ":"))
print(len(feats), "feições")
