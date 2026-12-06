# The look

The engine already does all of this. Read it to keep new elements and figures consistent, and to know why each rule is there.

## Palette

Board #EFEBE3, ink #1D1C20, ONE accent (default yellow #EDBD2E), beige sheets #F1EDE4. Nothing else, and never a dark background. One accent reads as a single printed spot colour, which is what makes it look like a collage and not a slide deck. `story.json` palette.accent swaps it everywhere at once.

## Map

- Sea: 4 lines parallel to the coast (8/19/32/48 px out), then wavy lines every 22 px.
- Land: a single hatch every 22 px. The featured region gets a cross-hatch every 13 px.
- Coast 6 px; borders dashed 4 px; a dotted graticule every 10 degrees; a compass rose; engraved Caslon labels, letter-spaced.
- Coastlines are hand-plotted lon/lat vertices smoothed with 3 Chaikin passes. They are approximations, and the description says so.
- The featured region paints with the accent (multiplied at 90%), swept on the word that names it (`paint_region`).

## Motion

- Animate on twos: the picture changes every 2 frames. It reads as hand-made.
- Everything boils: ±1.5 px and ±0.4° every 8 frames. A frame where nothing moves looks frozen.
- Pieces arrive with a slap (scale 1.1 -> 0.98 -> 1.0), never a fade.
- The camera eases between keys with log-zoom, so a zoom feels even. A fast move (under 40 frames) gets a whoosh.

## Type

- Title card, top-left of the safe area: a 560 px beige sheet, a `FIG. 0N` tag, Caslon 68 px typed one letter per frame, and an optional marker note. Size it from its line count (`card()` does).
- Tags: yellow paper strips with Special Elite type, for dates, places and numbers.
- Notes: Permanent Marker, for the voice of the narrator (gags, reactions).
- Ransom letters: one cut paper letter every 3-4 frames, for the one big true number or payoff word per beat.

## Ink

Drawn in screen space from projected points every frame, so the weight stays 5-6 px at any zoom. It is revealed along its path over 8-15 frames, with 3 jitter variants cycled every 8 frames. Highlights are a 26-34 px accent stroke, multiplied. The dry crayon pass merges with `max()`, or ink and paint go see-through.

## Cut-outs

Grayscale shapes -> 5 px 45° halftone at 34% -> a 7 px white scissor edge -> a soft shadow. They are pinned to lon/lat plus a px offset at constant screen size. Movers ride their arrow's spline. Documents are `paper=True`: cream, no halftone.
