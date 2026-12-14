# 11 · Pocket Block Island: source and geographic data

Complete source and data for **Pocket Block Island**, a storybook-style 3D miniature
of the whole island that runs as a single web page (three.js). Live copy:
https://claude.ai/artifact/BRJHa93UDDw3eGbseNqJ8F

Everything here is reproducible. Running the three build scripts against the public
sources regenerates `app/data.json` byte for byte (checked December 14, 2026).

## Contents

```
11-pocket-island/
├── app/
│   ├── index.html          the page: three.js scene, painting, seasons, movers, labels
│   └── data.json           everything the page draws, in local metres (2.0 MB)
├── build/
│   ├── fetch_overture.py   1. download the map layers from Overture Maps (public S3)
│   ├── fetch_elevation.py  2. download the elevation tiles (public S3)
│   ├── build_data.py       3. project, triangulate and pack into app/data.json
│   └── requirements.txt
└── data/
    ├── overture/           raw extracts, GeoJSON, WGS84 lon/lat (6.5 MB)
    │   ├── building.geojson        2,802 footprints
    │   ├── segment.geojson         1,474 road / path / rail segments
    │   ├── water.geojson             271 (ponds, Great Salt Pond, sea pieces, named coves and points)
    │   ├── land.geojson              421 (island outline, wood, scrub, wetland, beach, cliffs, peaks)
    │   ├── land_use.geojson          389 (residential, farmland, nature reserve, cemetery, ...)
    │   ├── land_cover.geojson        116 (satellite land cover; not used by the page)
    │   ├── infrastructure.geojson    297 (piers, breakwaters, parking, ferry terminal, airport)
    │   └── place.geojson             356 (businesses and points of interest; not used by the page)
    └── elevation/
        ├── tiles/13/{x}/{y}.png    15 original Terrain Tiles, unmodified
        ├── elev.npy                the same tiles decoded to metres, one 1280 x 768 array
        └── elev_meta.json          tile origin, zoom, size, min/max
```

Area covered: longitude -71.63 to -71.52, latitude 41.135 to 41.245 (the whole island
plus some sea). Each feature keeps Overture's `id`, `name`, `class`, `subtype`, `height`,
`num_floors` and `sources` fields. `sources` lists the upstream dataset(s) each record came from.

## Where the data comes from, and its terms

Overture Maps Foundation, release **2026-11-18.0**, read straight from its public S3
bucket (`overturemaps-us-west-2`). The per-layer sources below were counted from the
`sources` field of these files, not assumed:

| Layer | Upstream source(s) in this extract | Licence (per Overture's attribution page) |
| --- | --- | --- |
| building | 2,782 footprints from OpenStreetMap; 20 footprints from Microsoft ML Buildings. On 1,425 of the OSM footprints the `height` value comes from Microsoft. | ODbL |
| segment | OpenStreetMap 1,470; TomTom 4 | ODbL |
| water, land, land_use, infrastructure | OpenStreetMap only | ODbL |
| land_cover | ESA WorldCover only | CC BY 4.0 |
| place | Meta, Microsoft, Foursquare, Birdeye (merged by Overture); no OpenStreetMap | CDLA Permissive 2.0 (Foursquare records: Apache 2.0) |

Elevation is from **Terrain Tiles on AWS** (`s3://elevation-tiles-prod`, terrarium encoding,
zoom 13, about 14 m per pixel). The tile project (Tilezen "joerd") lists USGS 3DEP
(public domain) as its United States source and asks users to attribute the sources.
Range over the area: -2.1 m to 62.0 m. The highest pixel (41.17555, -71.59155) is about 13 m from OSM's "Beacon Hill" peak.

Attribution line the page uses: "Map data © OpenStreetMap contributors, Overture Maps
Foundation; 20 building footprints from Microsoft ML Buildings. Elevation: Terrain Tiles
on AWS (USGS 3DEP and other sources)." Any game or product that ships this data or
anything derived from it needs an equivalent line. ODbL also has share-alike terms for
derived *databases*, so read it before shipping a modified dataset.

## How the page turns this into a miniature

- **Projection**: a flat local frame in metres around lon0 = -71.578, lat0 = 41.19.
  `x = (lon - lon0) * 83771.624`, `z = -(lat - lat0) * 111050` (x east, z south, y up).
  The constants are in `data.json -> proj`. The flat-frame error peaks at about 2 m at the island's far corners.
  Sanity check: the island outline measures 24.7 km² against the published figure of about 25 km².
- **Terrain**: about 27,400 points (the coastline every 12 m plus a 32 m grid inside),
  Delaunay-triangulated (51,300 triangles) and given heights from the elevation tiles.
  Coastline points sit at sea level. The page doubles all heights (`VEX = 2`).
- **Ground**: painted at runtime onto a canvas texture (up to 4096 px, about 2.3 m per pixel)
  from the wood, scrub, wetland, beach, farm, park, town and pond areas, roads by class, and
  10 m contour lines computed from the terrain. Each season has its own colours.
- **Buildings**: each footprint becomes an oriented rectangle (`bld` holds 7 numbers per
  building: x, z, length, width, angle in tenths of a degree, kind, floors) with a box body and
  a gable roof. Heights come from `num_floors` where present, else 1 floor (2 for big commercial).
  Microsoft's `height` values are in the raw files but not used.
- **Lighthouses**: towers placed at the OSM footprints of Block Island North Light and
  Southeast Lighthouse.
- **Labels**: names from the land, water and building layers only (see the places warning below).

### `app/data.json` keys

| Key | Contents |
| --- | --- |
| `proj`, `bounds` | projection constants; island bounding box in metres |
| `island`, `gsp` | island outline and Great Salt Pond outline (flat x,z rings) |
| `terrain` | `v`: x, height (m, not exaggerated), z per point; `f`: triangle indices |
| `areas` | wood, scrub, wet, grass, beach, farm, town, park, pond, pave polygons |
| `piers` | pier and breakwater polygons (lines buffered to 4.4 m wide) |
| `roads` | every road and path as [class, flat x,z list] |
| `drive`, `walk` | merged long lines the cars and walkers follow |
| `bld` | buildings, 7 numbers each (above) |
| `labels` | [name, x, z, class] |
| `gspIn`, `gspMouth` | a point inside Great Salt Pond; the channel by the Coast Guard pier |

## Accuracy notes for integration

Stated plainly, so nothing gets promoted to ground truth by accident:

- **The `place` layer has wrong positions.** In this extract a record named "Southeast
  Lighthouse" sits on Water Street in Old Harbor, about 2.4 km from the lighthouse's OSM
  footprint, and one named "North Lighthouse" sits 780 m from North Light's footprint. Treat every place point as a lead to check against the
  photographs, never as a placement. The page does not use this layer.
- **Building names come from OSM.** Only the National Hotel footprint has been checked
  against the owner's ground truth (table below). Over a third of the footprints (1,173)
  carry no building type.
- **Moving things are illustrative**: the counts, colours and routes of cars, people,
  ferries and boats are invented. Each ferry route is a hand-made polyline: Old Harbor
  out past the breakwater heading north-north-east, and (summer only) the New Harbor boat
  basin out through the pond channel.
- **Elevation is coarse** (about 14 m per pixel), fine for hills and bluffs but not for
  steps, walls or kerbs.

### What the data says about the placement corrections in the main README

Measured from these files. The photographs still outrank them.

| Item | What the data shows |
| --- | --- |
| The National Hotel | OSM footprint centre 41.173983, -71.559355. Water Street and Dodge Street meet at 41.174267, -71.559288; the footprint is 9.2 m from that junction, 6.4 m from Dodge Street and 9.2 m from Water Street. This matches the owner's "on the corner of Dodge and Water". |
| Captain Nick's | OSM footprint "Captain Nicks", centre 41.173713, -71.562685 (next door: Poor People's Pub at 41.173734, -71.562899). Place point "Captain Nick's" at 41.173857, -71.562646. |
| The bagel shop | No OSM building. Place point "The Old Post Office Bagel Shop" at 41.174033, -71.561912; place points are unreliable (above). |
| Ernie's and Harbor Church | Place points: "Ernie's Old Harbor Restaurant" 41.172312, -71.557040; "Harbor Church" 41.171461, -71.557171, which is where OSM's footprint "First Baptist Church" stands (41.171472, -71.557116). The two points are 95 m apart. Both sit back from Water Street (34 m and 75 m); the nearest named streets are High Street for Ernie's and Spring Street for the church. |
| Other named OSM footprints near Water Street | Water Street Inn, New Shoreham House, Island Free Library, Blue Dory Inn, Block Island Beach House, Old Harbor View, Old Harbor Bike Shop, Empire Theatre, Sea Crest Inn, Chapel Sweets. All coordinates are in `data/overture/building.geojson`. |

## Run it

The page fetches `data.json`, so serve the folder; opening the file directly won't work:

```
cd 11-pocket-island/app && python3 -m http.server 8000   # then open http://localhost:8000
```

It loads three.js 0.147.0 (core, OrbitControls, BufferGeometryUtils) from cdn.jsdelivr.net
and two Google Fonts. To run offline, copy those three files from the `three@0.147.0` npm
package next to `index.html` and point the script tags at them. `#oldharbor`, `#gsp`,
`#north` and `#southeast` at the end of the URL open those views.

## Rebuild the data

```
pip install -r build/requirements.txt
python build/fetch_overture.py data/overture          # about 2 minutes
python build/fetch_elevation.py data/elevation
python build/build_data.py data/overture data/elevation/elev.npy app/data.json
```

`fetch_overture.py` filters Overture's global Parquet files by bounding box with pyarrow,
so nothing big is downloaded. To use a newer Overture release, change `R` in the script;
the counts above will then change.

## Integration pointers

- The raw GeoJSON is the reusable part. It is plain WGS84 and loads in QGIS, Blender
  (BlenderGIS), Unity or Unreal importers, or any GIS library, independent of this page.
- `build_data.py` is the bridge into a game-style frame: metres, x east / z south, one
  origin. Reusing its projection keeps anything built from it aligned with this miniature.
- Microsoft building heights (1,425 buildings) are in `building.geojson` and unused here;
  they are an obvious next step for realistic massing.
