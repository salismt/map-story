# Format questions

Ask these before any script or code. Use AskUserQuestion: round 1 settles the format, round 2 the story and look, at most 4 questions a round. Skip a question the request already answers, and don't ask about anything the code ignores (frame rate is fixed at 30 fps, resolution follows the aspect). Each answer is written to the `story.json` field named under it. The scripts read `format.aspects`, `language`, `palette.accent`, `vo`, `sfx`, `beats` and `timing`. `tone`, `story_shape` and `sources` are not read by code: they record the decisions you follow when you write the storyboard. After round 2, show the user the filled `story.json` fields in a few lines.

The `-> field` names are for you: keep them out of the questions the user sees.

No AskUserQuestion tool (another agent, or plain chat)? Ask the same questions as a short numbered list with the options inline, one round per message, and wait for the answers.

## Round 1: format

**1. Where will it be posted?** (multi-select) -> `format.aspects`

| Option | aspect | canvas | safe area (l, t, r, b px) | why |
|---|---|---|---|---|
| YouTube / website | `16:9` | 1920x1080 | 50, 40, 50, 60 | the classic wide map; can show two continents at once |
| Reels / Shorts / TikTok | `9:16` | 1080x1920 | 60, 210, 150, 420 | the margins avoid the top bar, the right-hand buttons and the caption + music strip on all three apps |
| Instagram / LinkedIn feed, square | `1:1` | 1080x1080 | 50, 50, 50, 70 | no overlays, tight frame |
| Instagram / LinkedIn feed, portrait | `4:5` | 1080x1350 | 50, 50, 50, 70 | most feed space; composes like 1:1 |

Several aspects means one storyboard with `pick(wide, tall, square)` values, checked and rendered per aspect. Tell the user that each extra frame shape adds a camera plan and a check pass. It doesn't double the work, but it isn't free.

**2. How long?** -> number of beats in `beats`, script length

The target is seconds of voice, not words. The word counts below are for English; Indonesian runs about 30% fewer words in the same time, because its words are longer. Check the length by timing a placeholder voice (`say`), not by counting words.

| Option | beats | English script | note |
|---|---|---|---|
| 15-20 s | 4-5 | 35-50 words | hook, two causes, one payoff; best for 9:16 |
| 25-35 s (recommended) | 6-8 | 60-90 words | the full story shape |
| 45-60 s | 9-12 | 110-150 words | add a second city or a consequences beat; keep one camera move per beat |

**3. Voiceover?** -> `vo.file`, and whether you write the script

- Recorded, with the exact script: paste the script, upload the audio.
- Script only, will record: write `beats` now, wait for the audio.
- Nothing yet: pitch 3 stories (step 2 of SKILL.md), then write the script.
- Placeholder for a draft: write the script, then make `vo.mp3` with `say` (macOS). Join the phrases with `[[slnc 550]]` so the pauses are clear:
  `say -f vo.txt -o vo.aiff && ffmpeg -y -i vo.aiff -ac 1 -ar 44100 vo.mp3`

**4. On-screen language?** -> `language` (`en`, `id`, ...)

All on-screen words (cards, tags, notes, ransom words) are written in this language. The voiceover can be in another language, but say that mismatch out loud. `timing.py` splits syllables by vowel groups, which suits Indonesian; for English it also drops a silent final "e". Numbers that are spoken long ("1773" = seventeen seventy-three) need an entry in `timing.syllables`. The five fonts cover Latin script only (Indonesian is fine). For other scripts, add a font and say so.

## Round 2: story and look

**5. Which story shape?** -> `story_shape` (see `story-shapes.md`)

`breakup` (a power and a colony fall out), `voyage` (one journey, stop by stop), `border` (how a border or country was drawn), `flow` (a trade route or spread over time), `campaign` (a war as a sequence of places). Suggest the one that fits the user's topic and say why.

**6. Which part of the world, and which region gets painted?** -> `geo.py` WINDOW, REGION

Ask for the places the story must show, and the one region that gets the accent paint (the colonies, the new country, the empire). The map window must reach 25 degrees beyond every shot. Narrow frames need more latitude than wide ones (see `geography.md`).

**7. Tone?** -> `tone`

- Playful (recommended for social): one marker gag per beat ("rent's due.", "0/10"), a reaction cut-out.
- Straight: the same look with no gags. Notes carry facts ("PHILADELPHIA, JULY 4, 1776"), not jokes.

**8. Accent colour?** -> `palette.accent`

Yellow `#EDBD2E` (default). Or ONE other hex if the channel has a house colour: it replaces yellow everywhere (paint, tags, highlights, ransom letters). Never two accents.

**9. Sound effects?** -> `sfx.pack`, `sfx.level`

An uploaded pack (a folder of files whose names start with slap, marker, type, scribble or slide), or synthesized sounds (default). Level 0.32 x the voice peak; lower it for a calm, straight tone.

## Fields you set without asking

`title`, `slug` (the output file name), `vo.start_frame` (4), `vo.tail_s` (a 1.3 s hold after the last word), and `sources` (one line per fact on screen).
