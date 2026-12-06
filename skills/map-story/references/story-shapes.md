# Story shapes

Each shape is a beat template and a camera plan. The camera plan comes in two versions: **wide** (16:9 can pull out to show two far places at once) and **narrow** (9:16, 1:1, 4:5 cannot, so the camera flies between the places and rides along with whatever crosses the gap). Fit the user's story to the closest shape; don't force it. Every beat has one card, one true number or name, and at most one gag (if the tone is playful).

## breakup (the example: a power and a far-away colony fall out)

| Beat | What happens | Wide camera | Narrow camera |
|---|---|---|---|
| Hook | home region paints with the accent; ransom number ("13") | coast ~0.6 | coast ~0.7 |
| The far side | the power appears: cut-out, dashed distance arc, distance tag | pull out WIDE ~0.32 | fly to the power ~1.0 |
| Causes | arrows across the map with dated tags; a prop rides the last one | hold WIDE | hold on the power, then ride the prop across |
| The event | zoom into the city: pieces drop in with splash marks, the big true number in ransom letters | city ~1.35 | city ~1.25 |
| Reaction | the joke or the reaction beat | hold, push in | hold, push in |
| The break | a document flies across the map on its verb | next city ~1.15, then WIDE | next city ~1.0, ride the document to the power |
| Consequences | ink X marks with "PLACE YEAR" tags | coast ~0.72 | coast ~0.7 |
| Payoff | payoff name in ransom letters, the loser's sad cut-out, a bottom sheet with the payoff word | WIDE ~0.335 | the power (sad cut-out), then the coast with the bottom sheet |

## voyage (one journey, stop by stop)

Hook on the start port with the ship or traveller cut-out. Then a dashed route drawn stop by stop, with the mover riding each leg. One card per stop: date plus one fact, an ink circle on the port. A ransom number for the total (days, miles, crew lost). End on the whole route. Wide: use `fit()` to frame each leg, then the full route. Narrow: ride the mover leg by leg at ~0.8; the full-route ending needs `fit()` on the route's box, which comes out smaller. Put the total on the bottom sheet.

## border (how a border or country was drawn)

Hook on today's border (the region paints). Then go back in time: earlier borders as dashed ink lines with year tags, one per beat, and the treaty document cut-out. The deciding moment comes as a ransom year. End with the region painted in its final shape. Wide and narrow use nearly the same plan, because one region fits both. Use `fit()` on the region's box, and push in on the disputed strip.

## flow (a trade route, a migration, a spread over time)

Hook on the source, with the goods or people cut-out. Arrows grow outward beat by beat, thicker for bigger flows, each with a "QUANTITY YEAR" tag. Then a ransom total, then the consequence at the destination. Wide: hold one wide shot and let the arrows do the moving. Narrow: start at the source and follow the biggest arrow; come back wide (`fit()`) only for the final total.

## campaign (a war or a march as a sequence of places)

Hook on the stakes (the region). Then each battle as an ink X plus a "PLACE YEAR" tag and one fact on the card. Show the front line as a dashed line that moves, and a ransom number for the cost. End on the outcome, with the region repainted. Wide: a coast shot, pushing in per battle. Narrow: one battle per shot, moving along the front.

## Pacing rules for every shape

- One camera move per beat, timed to land 4-10 frames before the word it shows.
- A beat's card, tags and notes all leave with `until` at the next beat's start, unless the next beat's shot still holds them.
- Text stays on screen at least 15 frames (0.5 s); `stills.py` warns below that.
- Hold 1.3 s after the last word (`vo.tail_s`).
