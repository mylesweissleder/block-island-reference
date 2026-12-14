"""Extract Block Island features from Overture Maps (release 2026-11-18.0, public S3 bucket
overturemaps-us-west-2) into GeoJSON (WGS84 lon/lat).

Usage: python fetch_overture.py OUTDIR [theme ...]
Themes: building segment water land land_use land_cover infrastructure place
Each feature keeps Overture's id, names.primary (as name), class, subtype, height,
num_floors, categories.primary (as cat, places only) and sources (which upstream dataset
each record came from: OpenStreetMap, Microsoft ML Buildings, Google Open Buildings, ESA
WorldCover, Meta, ...)."""
import json, sys
import s3fs, pyarrow.dataset as ds, pyarrow.compute as pc
from shapely import wkb
from shapely.geometry import mapping

OUT = sys.argv[1]
fs = s3fs.S3FileSystem(anon=True, client_kwargs={"region_name": "us-west-2"})
R = "overturemaps-us-west-2/release/2026-11-18.0"
X0, X1, Y0, Y1 = -71.63, -71.52, 41.135, 41.245   # bbox around Block Island
THEMES = {"building": "buildings/type=building", "segment": "transportation/type=segment",
          "water": "base/type=water", "land": "base/type=land", "land_use": "base/type=land_use",
          "land_cover": "base/type=land_cover", "infrastructure": "base/type=infrastructure",
          "place": "places/type=place"}
for k in sys.argv[2:] or list(THEMES):
    d = ds.dataset(f"{R}/theme={THEMES[k]}", filesystem=fs, format="parquet")
    f = (pc.field("bbox", "xmin") > X0) & (pc.field("bbox", "xmax") < X1) & (pc.field("bbox", "ymin") > Y0) & (pc.field("bbox", "ymax") < Y1)
    cols = [c for c in ["id", "names", "class", "subtype", "height", "num_floors", "categories", "sources", "geometry"] if c in d.schema.names]
    feats = []
    for r in d.to_table(columns=cols, filter=f).to_pylist():
        g = r.pop("geometry"); n = r.pop("names", None); c = r.pop("categories", None)
        r["name"] = (n or {}).get("primary")
        if c: r["cat"] = c.get("primary")
        r["sources"] = sorted({s.get("dataset") for s in (r.get("sources") or []) if s.get("dataset")})
        feats.append({"type": "Feature", "properties": r, "geometry": mapping(wkb.loads(g))})
    json.dump({"type": "FeatureCollection", "features": feats}, open(f"{OUT}/{k}.geojson", "w"), default=str)
    print(k, len(feats), flush=True)
