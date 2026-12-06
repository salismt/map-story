# Storyboard API

`storyboard.py` starts with `from engine import *`, and `build()` returns the list of elements. Everything below comes from `scripts/engine.py`.

## Contents
- Timing names
- Layout
- Camera
- Pieces
- Element kinds
- Title card
- Adding an element kind

## Timing names

| Name | Meaning |
|---|---|
| `cue(b, "word", off=0, nth=0)` | frame of a word in beat `b` (prefix match, lowercase), plus `off` frames |
| `STARTS[b]`, `ENDS[b]` | first and last frame of beat `b` (a beat starts 6 frames before its first word) |
| `DUR`, `NBEATS`, `FPS` | total frames, beat count, 30 |
| `sfx(name, frame, vol)` | an extra sound: slap, marker, type, scribble or slide |

## Layout

| Name | Meaning |
|---|---|
| `W`, `H`, `ASPECT` | canvas px and aspect of this run |
| `X0, Y0, X1, Y1` | the safe area. Keep text and key pieces inside it. |
| `SHAPE` | `"wide"` (16:9), `"tall"` (9:16) or `"square"` (1:1, 4:5) |
| `ui(ax, ay, dx, dy)` | a point in the safe area: (0, 0) top-left, (1, 1) bottom-right, plus px |
| `pick(wide, tall, square)` | the value for this frame shape; square falls back to tall, then wide |

Pin to the screen (`x=, y=` from `ui()`) for cards and payoff sheets. Pin to the map (`ll=(lon, lat), dx=, dy=`) for anything about a place. Offsets are screen px, so a label keeps its distance from its dot at any zoom. At city zoom 0.2 degrees is only about 16 px, so space pieces with px offsets, not degrees.

## Camera

| Name | Meaning |
|---|---|
| `view(lon, lat, z)` | a shot centred on a point. z = screen px per map px: ~0.3 an ocean, ~0.65 a coast, ~1.3 a city. |
| `fit(lon0, lat0, lon1, lat1, pad=40)` | the tightest shot that shows a box inside the safe area. It adapts to the aspect, so it is the easy way to write one shot for all frame shapes. |
| `camera([(frame, shot), ...])` | the keys. The camera eases between them; hold a shot by repeating it. |
| `paint_region(at, dur=16, sweep="north")` | paint geo.REGION with the accent from `at`, swept north, south, east or west |
| `S(lon, lat, c)` | screen px of a point under camera `c`, for custom kinds |

The camera is clamped to the map, so it never shows blank board. If a key reaches past the map edge, the clamp pushes it back and `stills.py` warns. Zoom in, re-centre, or widen `geo.WINDOW`. Write the wide plan and the narrow plan as two `camera()` lists when they differ in kind, not only in numbers (see the example).

## Pieces

`piece(name, figure, scale, paper=False, seed=None)` registers a cut-out from a `figures.py` function. The same figure at two scales is two pieces ("king_m" at 0.36 on the map, a bigger one for a close-up). `pt(name, cx, cy, ang, "face")` gives the screen position of a named point on a placed piece, so you can aim a circle or an arrow at it.

## Element kinds

`E(kind, at, **params)`. Common params: `until=frame` (give EVERY element an `until`, or one beat's tags pile onto the next), `ang`, `boil` (px, default 1.3), `slap=False` (no slap, no sound), `silent=True` (no sound).

| kind | params | sound |
|---|---|---|
| `piece` | `name`, `ll`+`dx/dy` or `x/y` | slap |
| `sheet` | `w`, `h`, `x/y` or `ll`, `color` beige, paper or news, `seed` | slap |
| `fig` | `text`, `size` 24, `ll` or `x/y`: a yellow paper tag | slap |
| `title` | `text`, `size`, `font` serif, serifb, italic, elite or anton, `sp` letter spacing, `cps` letters per frame, `anchor` lt or mt | type |
| `note` | `text` (`\n` for lines), `size`: marker handwriting | marker |
| `ink` | one of `path=[lon/lat]` (`arrow=True`, `head`, `dashed`), `circle=(lon, lat)` + `r=(rx, ry)`, `cross=(lon, lat)`, `splash=True` at `ll`, `pts=[screen px]`; plus `w` weight, `dur` reveal frames, `style="highlight"` + `color=YEL` | marker or scribble |
| `ransom` | `text`, `size`, `every` frames per letter, `seed` | slap per letter |
| `mover` | `name`, `path=[lon/lat]`, `end` frame: a piece riding a route | slide |
| `func` | `fn(cv, f, t, c)`: a one-off drawing | none |

## Title card

`card(b, [(text, frame), ...], until, h=None, note=(text, frame), fig="FIG. 01")` returns the sheet, the tag, the typed lines and the note for beat `b`, sized from its line count and placed top-left of the safe area. One card per beat: it is the viewer's anchor for what the beat says.

## Adding an element kind

Make a new kind when a drawing repeats or needs its own params; use `func` for a one-off. Define it in `storyboard.py`:

```python
@kind("stamp", sound=lambda el: [("slap", el["at"], 0.5)])
def _stamp(el, cv, f, t, c, b):
    """A rubber-stamp word: tilted elite type in a double box, pinned to a place."""
    x, y = anchor(el, c)                       # ll+dx/dy or x/y
    draw_text(cv, el["text"], x + b[0], y + b[1], "elite", el.get("size", 40), spacing=4, anchor="mt", ang=-8)
```

Then use `E("stamp", cue(2, "banned"), ll=(2.35, 48.86), text="BANNED")`. `t` = frames since `at`, `c` = camera, `b` = boil offsets. Draw with the `lib.py` primitives (`place`, `draw_text`, `ink`, `ransom`, `sheet`, `paint_block`) so the look holds. If `stills.py` should check its layout, add a case to `box()` in `stills.py`. Move the kind into `engine.py` once two stories use it.
