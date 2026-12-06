---
name: map-story
description: Turn a voiceover into a collage-style map explainer video drawn entirely in code. One engraved paper map, a camera that flies between places, halftone cut-outs, one accent paint colour, felt-marker ink and ransom-note letters, rendered as MP4 for YouTube 16:9, Reels/Shorts/TikTok 9:16 and feed 1:1 or 4:5. Use it for any map story video (a war, a voyage, a trade route, a migration, how a country or border was made), or a "Vox-style" or "explainer map animation" request, even when the user only says "animate this history on a map" or "make a short video about how X happened".
---

# Map story

The whole video lives on ONE engraved paper map. A keyframed camera flies across it as the story moves, and collage pieces are pinned to real places. Everything is drawn in code: no image model, no stock footage, no outside assets except five Google Fonts. The engine (`scripts/`) never changes between stories. A story is four files in a project folder: `story.json`, `geo.py`, `figures.py` and `storyboard.py`. `examples/us-founding/` is a complete 31 s story ("how the US was made") that renders in all four formats. Start from it instead of a blank page.

## 1. Ask the format questions first

Don't write a script, a beat list or code until the format is settled. Format drives everything after it: a 9:16 frame can't show London and Boston at once, so the camera plan, the beat count and even the jokes change.

Read `references/format-questions.md` and ask its questions with the AskUserQuestion tool. That is two rounds, format first and story second, at most 4 questions per round. Without that tool, ask them as a numbered list in chat. Skip any question the user already answered in the request. Every answer becomes a field in `story.json`: the scripts read the format, language, accent, voiceover and sound fields, and the tone and story shape guide how you write the storyboard. Show the filled `story.json` back in a short summary before moving on.

## 2. Pin down the story, then show the plan

- Pick the story shape that fits (`references/story-shapes.md`). Each shape has a beat template and a camera plan for wide and for narrow frames.
- No voiceover yet: pitch 3 map stories, each with one surprising TRUE fact, and write the script for the chosen one. A script is one short sentence per beat, and each sentence is a few phrases separated by real pauses. Have the user record it, or make a placeholder voice to build and time a draft (macOS: `say -f vo.txt -o vo.aiff && ffmpeg -y -i vo.aiff -ac 1 -ar 44100 vo.mp3`, with `[[slnc 550]]` between phrases in vo.txt).
- Every date, number and place on screen must be real and sourced. Put the sources in `story.json` "sources".
- Before any rendering, show one table per frame shape (wide; tall or square): beat | words | camera shot | what appears. Wait for an OK.

## 3. Set up the project

```bash
mkdir -p <project> && cp -R <skill>/examples/us-founding/. <project>/ && cd <project>
mkdir -p fonts && cd fonts && B=https://raw.githubusercontent.com/google/fonts/main
curl -sfL -o caslon.ttf "$B/ofl/librecaslontext/LibreCaslonText%5Bwght%5D.ttf"
curl -sfL -o caslon_i.ttf "$B/ofl/librecaslontext/LibreCaslonText-Italic%5Bwght%5D.ttf"
curl -sfL -o marker.ttf "$B/apache/permanentmarker/PermanentMarker-Regular.ttf"
curl -sfL -o elite.ttf "$B/apache/specialelite/SpecialElite-Regular.ttf"
curl -sfL -o anton.ttf "$B/ofl/anton/Anton-Regular.ttf"
```

It needs Python 3 with numpy, opencv-python and Pillow, plus ffmpeg. Install anything missing. Run every script from the project folder: `python3 <skill>/scripts/<name>.py`. The voiceover goes in the project as `vo.mp3`, or whatever `story.json` vo.file says.

| File | Where | What it does | Edit per story? |
|---|---|---|---|
| `story.json` | project | format answers, script as beats of phrases, timing overrides, sources | yes, from step 1 |
| `geo.py` | project | map window, coastlines, borders, cities, labels, the featured region | yes (`references/geography.md`) |
| `figures.py` | project | code-drawn cut-outs (characters, props, documents) | yes |
| `storyboard.py` | project | camera keys and every element of every beat | yes, the story itself |
| `timing.py` | skill | voiceover -> `timing.json` word frames | no |
| `stills.py` | skill | contact sheet + layout check per aspect | no |
| `render.py` | skill | frames -> MP4 per aspect, SFX mix | no |
| `engine.py`, `atlas.py`, `lib.py`, `pic.py` | skill | camera, map, element kinds, primitives | only to add a reusable element kind |

## 4. Timing

`python3 <skill>/scripts/timing.py` reads the phrases from `story.json` and finds the speech spans in the voiceover with ffmpeg silencedetect. It merges the short pauses inside a phrase (commas) automatically. Then it spreads each phrase's words across its span by syllables and prints every word's frame. `--whisper` uses faster-whisper word times when the model is installed and hears the same number of words. If it prints MISMATCH, the speaker ran two phrases together: follow its three listed fixes, don't guess. The example's `story.json` carries hand-measured `timing.spans` and `timing.duration` for its original recording, and those win over detection. Delete both when you use any other voiceover.

In the storyboard, a cue is `cue(beat, "word", ±frames)`; repeated words take `nth=`. The voice starts at frame 4, and a beat starts 6 frames before its first word. A typo in a cue word stops the build and lists that beat's words.

## 5. Map, figures, storyboard

- `geo.py`: follow `references/geography.md`. The map is rebuilt automatically when this file changes.
- `figures.py`: every figure returns `(gray, mask, named_points)`, drawn with `pic.Pic` (polygons, ellipses, lines, gradients, grain). Never a real person's likeness or a photo: a generic king, not George III.
- `storyboard.py`: `build()` registers pieces, calls `camera([...])`, optionally `paint_region(...)`, and returns the elements. All element kinds, layout helpers and camera helpers are in `references/elements.md`. Wrap a value in `pick(wide, tall, square)` wherever the composition must differ between frame shapes. Usually that is the camera plan and offsets near the frame edge.

## 6. Check loop (do not skip)

1. `python3 <skill>/scripts/stills.py` writes `out/contact-<aspect>.jpg` for every aspect in `story.json` (thin red box = safe area) and prints WARN lines. These cover text outside the safe area, text on text, map labels on a title card, text on screen for under half a second, and camera shots the map edge pushed back.
2. Fix until there are zero warnings in every aspect, then LOOK at each sheet. Look for empty stretches, a beat whose subject is off frame, and the accent paint in the wrong place. The checker can't see story problems. `--n 18` spreads more stills over the video; `--frames 600,620,640` draws only those frames into a separate `contact-<aspect>-600-640.jpg`.
3. `python3 <skill>/scripts/render.py` (about 2 min per aspect for 30 s; run it in the background) writes `out/<slug>-<aspect>.mp4`.
4. Make a contact sheet from each final MP4 (`ffmpeg -y -i out/<f>.mp4 -vf "fps=1/2.5,scale=480:-1,tile=4x3" -frames:v 1 out/final-<aspect>.jpg`; use `scale=240:-1,tile=6x2` for 9:16) and look at it.
5. Send each MP4 with its contact sheet. Say that the coastlines are hand-plotted approximations, and list the sources.

Sound: if `story.json` sfx.pack names a folder whose files start with `slap`, `marker`, `type`, `scribble` or `slide`, render.py uses them. Otherwise it synthesizes them. Mix level is sfx.level times the voice peak (default 0.32).

## 7. The look

Keep it exactly as `references/look.md` describes: palette, map engraving, motion (on twos, boil, slap), cards, tags, ink and cut-outs. The engine already does all of it. The file explains why, so you can keep new elements consistent.

Banned: a second accent colour, dark backgrounds, real people's likenesses or photos, brand logos, burned-in subtitles (9:16 keeps the bottom clear for platform captions), invented facts, and any frame where nothing moves.

## 8. Extending

- A new story is new project files, never an engine edit.
- A new element kind (chart, stamp, route counter) is a decorated function in `storyboard.py`: `@kind("stamp", sound=...)`. Move it into `engine.py` only once two stories use it. See `references/elements.md`.
- A new aspect is one line in `lib.ASPECTS`: canvas size plus safe-area margins.
