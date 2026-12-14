# Block Island Reference Library

Ground-truth reference material for building Block Island, Rhode Island in 3D
(the Grand Theft Moped project). All photography is by Myles Weissleder,
the island property owner building the game. Compiled December 13, 2026.

ChatGPT cannot open iCloud links. Everything in this library is therefore
mirrored at stable public URLs (see Media below) so it can be fetched
directly.

## Media

The photographs and video are hosted as a static shelf:

**https://block-island-reference.vercel.app/**

Paths on the shelf match the folder layout below. Example:
`https://block-island-reference.vercel.app/01-water-street/water-street-day-crowds-20190723.jpg`

Shelf copies are downscaled to 2048 px on the long edge for fast loading.
Full-resolution originals exist and can be supplied on request.

## Contents

| Folder | What is in it |
| --- | --- |
| `01-water-street/` | Water Street, Old Harbor's main street: day crowds, blue hour, night (3 photos) |
| `02-national-hotel/` | The National Hotel: front facade, side elevation, porch at night (3 photos) |
| `03-rebecca/` | Rebecca at the Well statue and her roundabout: front, back, wide, roundabout side (4 photos) |
| `04-old-harbor/` | Old Harbor waterfront: fishing trawlers at the dock, the Surf Hotel facade, restaurant deck, George's of Galilee (5 photos) |
| `05-island-roads/` | Island roads and stone walls, incl. the Sachem Pond / North Light view (3 photos) |
| `06-iconic-buildings/` | Spring House, Hotel Manisses (4 views), Atlantic Inn (2 views), Empire Theatre entrance (8 photos) |
| `07-natural-environment/` | Mohegan Bluffs panorama and stairs, Southeast Light full view, North Light / Sachem Pond, hydrangeas (5 photos) |
| `08-transportation/` | A 7-second 2016 dashcam clip down a dirt road (1 video). More driving reference in `10-gopro-timelapse-drive/` |
| `10-gopro-timelapse-drive/` | The town drive, summer 2018: a GoPro shot it in 1-second timelapse photo mode, so it exists as frames, not a video file. A stitched video and key frames land here as they are finished. The full 300-frame set (904 MB) is archived offline; ask for specific frame ranges if needed |
| `11-pocket-island/` | Pocket Block Island: the complete source of the 3D storybook miniature, plus the raw geographic data it is built from (Overture Maps / OpenStreetMap GeoJSON and elevation tiles), build scripts, and measured notes on the Water Street placements. See its README |

Full per-photo details (dates, what each frame shows, known coverage gaps)
are in `MANIFEST.md` and `SORTED.md` in this repository.

Known gaps, stated plainly: no clean colour daytime full facade of the
National Hotel, no ferry terminal exterior, no moped or taxi close-ups,
no Great Salt Pond landscape. Do not invent these; ask for them.

## Ground-truth corrections (from the owner, Dec 13, 2026)

The current game build misplaces several Water Street businesses. The
owner's corrections, verbatim in substance:

- **Ernie's** is across from the Harbor Church, not next to the Mohegan.
- **The National Hotel** is literally on the corner of Dodge Street and
  Water Street.
- **Nick's** is in the wrong place in the current build.
- **The bagel shop** is in the wrong place in the current build.
- There may be more; every placement is suspect until checked.

How to get placements right:

1. Place each named business from a real address or map source first
   (OpenStreetMap / Google Maps), then check it against the reference
   photographs and drive frames in this library. Photographs outrank
   memory, including the model's memory of other beach towns.
2. Water Street runs along the Old Harbor waterfront. The National Hotel
   anchors its corner with Dodge Street. Rebecca at the Well stands in
   her roundabout where the harbor streets meet.
3. After placing, render the fixed viewpoints (Water Street facing the
   National Hotel, the Rebecca roundabout, Old Harbor from the water)
   and compare side by side with the matching reference photos before
   claiming a fix.

## Dating note

The GoPro album these drive frames come from is stamped February 2012 by
the camera. That dating is a camera-clock error: the camera was a HERO3
Black, which did not exist in February 2012, and the owner places the
drive in the same summer as his other GoPro timelapse and beach material,
summer 2018. File it as summer 2018.
