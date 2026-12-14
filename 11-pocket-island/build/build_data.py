"""Build data.json for the pocket Block Island page.
Usage: python build_data.py OVERTURE_DIR ELEV_NPY OUT_JSON
Inputs: the Overture GeoJSON extracts written by fetch_overture.py and elev.npy written by
fetch_elevation.py. Output: data.json in local metres (x east, z south; see README)."""
import json, sys, math, numpy as np
from shapely.geometry import shape, Point, MultiPoint, Polygon, MultiPolygon, LineString, mapping
from shapely.ops import unary_union, linemerge
from shapely import transform as _tf
import shapely

DIR = sys.argv[1]; ELEV = sys.argv[2]; OUT = sys.argv[3]
LON0, LAT0 = -71.578, 41.19
KX = 111320 * math.cos(math.radians(LAT0)); KZ = 111050
def P(x, y, z=None): return ((x - LON0) * KX, -(y - LAT0) * KZ)
def proj(g): return _tf(g, lambda a: np.column_stack([(a[:, 0] - LON0) * KX, -(a[:, 1] - LAT0) * KZ]))
def load(k): return json.load(open(f"{DIR}/{k}.geojson"))["features"]

E = np.load(ELEV); TX, TY, Z = 2466, 3063, 13
def elev(x, z):
    lon = x / KX + LON0; lat = -z / KZ + LAT0
    n = 2 ** Z * 256
    px = (lon + 180) / 360 * n - TX * 256
    py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - TY * 256
    x0, y0 = int(px), int(py); fx, fy = px - x0, py - y0
    a = E[y0:y0 + 2, x0:x0 + 2]
    return float(a[0,0]*(1-fx)*(1-fy)+a[0,1]*fx*(1-fy)+a[1,0]*(1-fx)*fy+a[1,1]*fx*fy)

land = load("land")
island = proj([shape(f["geometry"]) for f in land if f["properties"]["class"] == "island" and f["geometry"]["type"] == "Polygon"][0]).buffer(0)
water = load("water")
gsp = proj([shape(f["geometry"]) for f in water if f["properties"]["name"] == "Great Salt Pond" and f["geometry"]["type"] != "Point"][0]).buffer(0)
landmass = island.difference(gsp.buffer(0.5))

def rings(g, tol=2.0, minarea=60):
    g = g.simplify(tol, preserve_topology=True)
    out = []
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        if p.geom_type != "Polygon" or p.area < minarea: continue
        out.append([[round(c, 1) for xy in p.exterior.coords for c in xy]] + [[round(c, 1) for xy in r.coords for c in xy] for r in p.interiors])
    return out

# ---- terrain: Delaunay over coast + interior grid, clipped to landmass
coast = landmass.simplify(3, preserve_topology=True)
pts = []
for p in (coast.geoms if hasattr(coast, "geoms") else [coast]):
    for r in [p.exterior] + list(p.interiors):
        L = r.length; n = max(4, int(L / 12))
        pts += [(r.interpolate(i / n, normalized=True).x, r.interpolate(i / n, normalized=True).y, 1) for i in range(n)]
inner = landmass.buffer(-12)
minx, miny, maxx, maxy = landmass.bounds; S = 32
prep = shapely.prepared.prep(inner)
for gx in np.arange(minx, maxx, S):
    for gz in np.arange(miny, maxy, S):
        jx, jz = gx + (int(gx * 7 + gz * 13) % 7 - 3), gz + (int(gx * 11 + gz * 5) % 7 - 3)
        if prep.contains(Point(jx, jz)): pts.append((jx, jz, 0))
mp = MultiPoint([(x, z) for x, z, _ in pts])
tris = shapely.delaunay_triangles(mp, tolerance=0.01)
idx = {(round(x, 3), round(z, 3)): i for i, (x, z, _) in enumerate(pts)}
lp = shapely.prepared.prep(landmass.buffer(0.8))
faces = []
for t in tris.geoms:
    if not lp.contains(t.centroid): continue
    c = list(t.exterior.coords)[:3]
    try: faces += [idx[(round(x, 3), round(z, 3))] for x, z in c]
    except KeyError: pass
verts = []
for x, z, edge in pts:
    h = 0.6 if edge else max(1.2, elev(x, z))
    verts += [round(x, 1), round(h, 1), round(z, 1)]
print("terrain verts", len(pts), "tris", len(faces) // 3)

# ---- area layers for the painted ground texture
def polys(feats, test):
    gs = [proj(shape(f["geometry"])) for f in feats if f["geometry"]["type"] in ("Polygon", "MultiPolygon") and test(f["properties"])]
    return unary_union([g.buffer(0) for g in gs]).intersection(island) if gs else Polygon()
lu, lc = load("land_use"), load("land_cover")
layers = {
  "wood": polys(land, lambda p: p["subtype"] in ("forest", "tree")),
  "scrub": polys(land, lambda p: p["subtype"] == "shrub"),
  "wet": polys(land, lambda p: p["subtype"] == "wetland"),
  "grass": polys(land, lambda p: p["subtype"] == "grass"),
  "beach": polys(land, lambda p: p["subtype"] == "sand"),
  "farm": polys(lu, lambda p: p["subtype"] == "agriculture"),
  "town": polys(lu, lambda p: p["subtype"] in ("developed", "pedestrian", "education", "religious")),
  "park": polys(lu, lambda p: p["subtype"] in ("recreation", "park", "managed", "cemetery", "horticulture")),
  "pond": polys(water, lambda p: p["subtype"] in ("pond", "reservoir") or (p["name"] or "").endswith("Pond") and p["name"] != "Great Salt Pond"),
}
infra = load("infrastructure")
layers["pave"] = polys(infra, lambda p: p["subtype"] in ("transit", "airport"))
out = {"proj": {"lon0": LON0, "lat0": LAT0, "kx": KX, "kz": KZ},
       "bounds": [round(v) for v in island.bounds],
       "island": rings(island, 2), "gsp": rings(gsp, 2),
       "terrain": {"v": verts, "f": faces},
       "areas": {k: rings(v, 2.5) for k, v in layers.items()}}

# ---- piers & breakwaters (at sea level, extruded in page)
pier = []
for f in infra:
    p = f["properties"]
    if p["subtype"] in ("pier",) or p["class"] in ("breakwater", "pier", "groyne"):
        g = proj(shape(f["geometry"]))
        if g.geom_type == "LineString": g = g.buffer(2.2, cap_style=2)
        pier.append([p["class"], rings(g, 0.8, 4)])
out["piers"] = pier

# ---- roads
seg = load("segment")
W = {"secondary": 7, "tertiary": 6, "residential": 5, "unclassified": 5, "service": 3.2, "track": 2.6, "path": 1.6, "footway": 1.6, "cycleway": 1.8, "steps": 1.6, "unknown": 3}
roads = []
for f in seg:
    p = f["properties"]
    if p["subtype"] != "road": continue
    g = proj(shape(f["geometry"])).simplify(1.5)
    roads.append([p["class"], [round(c, 1) for xy in g.coords for c in xy]])
out["roads"] = roads
# drivable network merged into long lines for cars; walkable for people
def merged(classes, minlen):
    ls = [proj(shape(f["geometry"])) for f in seg if f["properties"]["subtype"] == "road" and f["properties"]["class"] in classes]
    m = linemerge(ls); m = m.geoms if hasattr(m, "geoms") else [m]
    return [[round(c, 1) for xy in l.simplify(2).coords for c in xy] for l in m if l.length > minlen]
out["drive"] = merged({"secondary", "tertiary", "residential", "unclassified"}, 250)
out["walk"] = merged({"footway", "path", "steps", "pedestrian", "track", "cycleway"}, 60)

# ---- buildings as oriented rectangles: x, z, w, d, angle(deg*10), kind, floors
K = {"residential": 0, "commercial": 1, "civic": 2, "religious": 3, "agricultural": 4, "outbuilding": 4, "service": 4, "entertainment": 1}
bl = []; named = []
for f in load("building"):
    p = f["properties"]; g = proj(shape(f["geometry"]))
    if not g.is_valid or g.area < 6: continue
    r = g.minimum_rotated_rectangle; c = list(r.exterior.coords)
    e1 = math.dist(c[0], c[1]); e2 = math.dist(c[1], c[2])
    a = math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0])
    if e2 > e1: e1, e2, a = e2, e1, a + math.pi / 2
    k = K.get(p["subtype"], 0)
    fl = int(p["num_floors"]) if p.get("num_floors") else (2 if (k == 1 and g.area > 300) else 1)
    nm = (p.get("name") or "")
    if "Light" in nm and ("North" in nm or "Southeast" in nm): k = 9
    cx, cz = g.centroid.x, g.centroid.y
    bl += [round(cx, 1), round(cz, 1), round(e1, 1), round(e2, 1), round(math.degrees(a) % 180 * 10), k, fl]
    if nm: named.append([nm, round(cx), round(cz)])
out["bld"] = bl
print("buildings", len(bl) // 7)

# ---- labels: from land / water / building names (OSM-derived layers only)
lab = []
pick = {("land", "cliff"), ("land", "beach"), ("land", "peak"), ("land", "valley"), ("water", "pond"), ("water", "cape"), ("water", "bay"), ("water", "physical"), ("water", "water")}
seen = set()
for kind, feats in (("land", land), ("water", water)):
    for f in feats:
        p = f["properties"]; n = p.get("name")
        if not n or n in seen or n == "Block Island": continue
        if (kind, p["class"]) not in pick and (kind, p["subtype"]) not in pick: continue
        g = proj(shape(f["geometry"])); pt = g.representative_point() if g.geom_type != "Point" else g
        if g.geom_type.endswith("Polygon") and g.area < 4000 and kind == "water" and p["subtype"] == "water": continue
        seen.add(n); lab.append([n, round(pt.x), round(pt.y), p["class"]])
for n, x, z in named:
    if any(s in n for s in ("Light", "National Hotel", "Spring House", "Manisses", "Ballard")): lab.append([n, x, z, "bldg"])
out["labels"] = lab
for n, lon, lat, cl in [("Old Harbor", -71.5573211, 41.1734693, "town"), ("New Harbor", -71.5733894, 41.1828811, "town"), ("Block Island State Airport", -71.5774516, 41.1682395, "town")]:
    x, z = P(lon, lat); out["labels"].append([n, round(x), round(z), cl])
mouth = gsp.boundary.difference(island.buffer(3))
cg = Point(P(-71.588688, 41.1945163))  # Coast Guard Pier (Overture infrastructure) sits at the channel
mouth = min(getattr(mouth, "geoms", [mouth]), key=lambda g: g.distance(cg))
print('mouth length m', round(mouth.length))
out["gspMouth"] = [round(mouth.centroid.x), round(mouth.centroid.y)]
c = gsp.representative_point(); out["gspIn"] = [round(c.x), round(c.y)]
print("gsp mouth", out["gspMouth"], "gsp area m2", round(gsp.area), "island m2", round(island.area))
json.dump(out, open(OUT, "w"), separators=(",", ":"))
import os; print("bytes", os.path.getsize(OUT))
