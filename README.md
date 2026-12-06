# Map Story

An agent skill that turns a voiceover into a collage-style map explainer video, drawn entirely in code. The whole video lives on one engraved paper map. A camera flies between places as the story moves, and halftone cut-outs, one accent paint colour, felt-marker ink and ransom-note letters are pinned to real places. There is no image model, no stock footage and no outside asset except five Google Fonts.

It renders the same story for YouTube (16:9), Reels, Shorts and TikTok (9:16), and feed posts (1:1 and 4:5).

| 16:9 | 9:16 |
|---|---|
| ![16:9 frames of the example](docs/example-16x9.jpg) | ![9:16 frames of the example](docs/example-9x16.jpg) |

*Frames from the bundled example, "How the US was made", rendered with a synthesized placeholder voice.*

## What it does

- **Asks the format questions first.** Where it will be posted, how long, whether there is a voiceover, which language the on-screen text uses, then the story shape, region, tone, accent colour and sound. The answers go into one `story.json`. The scripts read the format, language, accent, voiceover and sound fields directly, and the tone and story shape guide how the storyboard is written. It never asks about a setting nothing uses (frame rate, resolution).
- **Plans per frame shape.** A 9:16 frame can't show London and Boston at once, so narrow frames get their own camera plan that flies between places and rides along with whatever crosses the gap. Five story shapes (breakup, voyage, border, flow, campaign) each come with a beat template and a wide and a narrow camera plan.
- **Times every word.** It finds the pauses in your voiceover with ffmpeg (or faster-whisper), matches them to the script's phrases, and cues every element to a word.
- **Checks the layout before rendering.** `stills.py` writes a contact sheet per aspect and warns about text outside the platform safe area (TikTok, Reels and Shorts overlays included), text on text, map labels on a title card, text on screen for under half a second, and camera shots pushed back by the map edge.
- **Keeps facts true.** Every date, number and place on screen must be real and sourced. Coastlines are labelled as approximations, and real people's likenesses are never drawn.

## Install

Claude Code:

```
/plugin marketplace add salismt/skills
/plugin install map-story@salismt-skills
```

Other agents (Codex, Cursor, OpenCode, Amp and [others](https://github.com/vercel-labs/skills#supported-agents)): `npx skills add salismt/map-story`, or copy `skills/map-story/` into your agent's skills folder.

It needs Python 3 with numpy, opencv-python and Pillow, plus ffmpeg.

## How it is built

The engine never changes between stories. A story is four files in your project folder:

| File | What it holds |
|---|---|
| `story.json` | the format answers, the script as beats of phrases, timing overrides, sources |
| `geo.py` | the map: window, hand-plotted coastlines, borders, cities, labels, the featured region |
| `figures.py` | code-drawn cut-outs (characters, props, documents) |
| `storyboard.py` | camera keys and every element of every beat, with `pick(wide, tall, square)` where the composition differs |

New element kinds are one decorated function (`@kind("stamp")`), and a new aspect ratio is one line. See [`skills/map-story/references/elements.md`](skills/map-story/references/elements.md).

## Try the example

```bash
cp -R skills/map-story/examples/us-founding my-story && cd my-story
# fetch the five fonts into fonts/ (commands in SKILL.md, step 3)
python3 ../skills/map-story/scripts/timing.py
python3 ../skills/map-story/scripts/stills.py     # contact sheets + layout check for all four aspects
```

`render.py` needs a voiceover: record one, or make a placeholder with macOS `say` and delete the example's hand-measured `timing.spans`.

## Licence

MIT.
