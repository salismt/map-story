# Geography (geo.py)

`atlas.py` draws the map once from `geo.py` and caches it under `atlas_cache/<hash of geo.py>/`. Any edit rebuilds it, and old caches can be deleted.

| Name | Type | Meaning |
|---|---|---|
| `WINDOW` | (lon0, lon1, lat0, lat1) | the area the map covers |
| `REF_LAT` | degrees | latitude where x and y scales match (mid-latitude of the story) |
| `MAP_W` | px | map width; 7200 keeps city zooms (~1.4) sharp. Bigger = slower build, more memory. |
| `LAND` | [polygons] | filled land, (lon, lat) vertices, smoothed |
| `COASTS` | [(points, closed)] | coast outlines to ink. Open lines drop the closing corners that sit off the window. |
| `REGION` | polygon | the featured region (cross-hatch + accent paint), NOT smoothed so state corners stay sharp |
| `BORDERS` | [lines] | dashed borders |
| `CITIES` | {name: (lon, lat)} | city dots |
| `LABELS` | [(text, lon, lat, font, size, spacing)] | engraved labels: serif, italic, serifb or elite |
| `GRATICULE` | degrees | dotted grid spacing; 0 = none |
| `COMPASS` | (lon, lat, radius px) or None | compass rose, put it in open sea |

## Plotting coastlines

Plot them by hand from a reference map: one vertex every 1-2 degrees for an ocean view, every 0.3-0.5 degrees near the city you zoom into. Three Chaikin passes round them off. They are approximations: say so in the description. Keep only what the story shows. A coast nobody zooms into needs 10 vertices, not 100.

## Gotchas

- Smoothing a closed land polygon rounds its corners into a fake coastline. Push the closing corners off the window (see `NORTH` in the example, which closes at lon -112), and leave them out of `COASTS`.
- Shots need map around them: make the window reach at least 25 degrees beyond any shot, or the clamp will shift your shot and `stills.py` will warn.
- Narrow frames see far more latitude than wide ones. A 9:16 frame at zoom z shows `1920 / z` map px top to bottom, almost twice what 16:9 shows. Either zoom narrow shots in (the example uses London at z=1.0 in 9:16, against 0.32 for the wide ocean shot in 16:9) or make the window taller. Before adding open sea to the window, check what land is up there (Greenland, Iceland, Scandinavia): blank sea where land should be is a factual error.
- Fill the region with land everywhere you will look: `REGION` is cut to `LAND`, so a region vertex in the sea paints nothing.
- City names on the map are tags (`fig`) or titles in the storyboard, not `LABELS`, so they appear on cue. `LABELS` are for oceans, continents and countries that are always there.
