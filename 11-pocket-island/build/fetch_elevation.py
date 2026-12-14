"""Download AWS Terrain Tiles ("terrarium" PNG encoding, zoom 13) covering Block Island.

Usage: python fetch_elevation.py OUTDIR
Writes OUTDIR/tiles/13/{x}/{y}.png (the original tiles, unmodified) and OUTDIR/elev.npy:
one float array in metres, 1280 x 768 pixels, row 0 = north edge of tile y=3063,
column 0 = west edge of tile x=2466 (Web Mercator, zoom 13, 256 px tiles; about 14.4 m
per pixel east-west at this latitude). Terrarium decode: metres = R*256 + G + B/256 - 32768."""
import math, sys, io, os, urllib.request, json, numpy as np
from PIL import Image
OUT = sys.argv[1]; z = 13
def tile(lon, lat):
    n = 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
x0, y0 = tile(-71.63, 41.245); x1, y1 = tile(-71.52, 41.135)
xs, ys = range(int(x0), int(x1) + 1), range(int(y0), int(y1) + 1)
rows = []
for y in ys:
    row = []
    for x in xs:
        b = urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", timeout=30).read()
        os.makedirs(f"{OUT}/tiles/{z}/{x}", exist_ok=True); open(f"{OUT}/tiles/{z}/{x}/{y}.png", "wb").write(b)
        a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(float)
        row.append(a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768)
    rows.append(np.hstack(row))
E = np.vstack(rows); np.save(f"{OUT}/elev.npy", E)
json.dump({"source": "AWS Terrain Tiles, terrarium encoding", "zoom": z, "tile_x0": xs[0], "tile_y0": ys[0],
           "tiles_x": len(xs), "tiles_y": len(ys), "shape_rows_cols": list(E.shape), "units": "metres",
           "min_m": round(float(E.min()), 2), "max_m": round(float(E.max()), 2)}, open(f"{OUT}/elev_meta.json", "w"), indent=1)
print(E.shape, E.min(), E.max())
