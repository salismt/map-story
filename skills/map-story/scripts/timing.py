"""Word timings -> timing.json. Run in the project folder: python3 <skill>/scripts/timing.py [--whisper]

story.json "beats" is a list of beats; each beat is a list of phrases; each phrase is one breath of speech (a span
between pauses). Spans come from, in order: story.json timing.spans (hand-fixed), faster-whisper (--whisper, if
installed), or ffmpeg silencedetect on the voiceover. Words are spread inside each span by syllable weight.
"""
import os, sys, re, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import STORY, PROJECT, FPS

TM = STORY.get("timing", {})
PHRASES = [p for beat in STORY["beats"] for p in beat]
BEATS, n = [], 0
for beat in STORY["beats"]: BEATS.append(n); n += len(beat)
VO_FILE = os.path.join(PROJECT, STORY.get("vo", {}).get("file", "vo.mp3"))
SYL = {k.lower(): v for k, v in TM.get("syllables", {}).items()}


def syl(w):
    w = re.sub(r"[^a-z0-9\-]", "", w.lower())
    if w in SYL: return SYL[w]
    if w.isdigit(): return max(2, round(len(w) * 1.5))      # "1773" is ~6 spoken syllables
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 and STORY.get("language", "en") == "en" else 0))


def vo_duration():
    if not os.path.exists(VO_FILE): return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VO_FILE], capture_output=True, text=True).stdout
    return float(out.strip())


def silencedetect():
    db, gap = TM.get("silence_db", -35), TM.get("min_pause", 0.15)
    err = subprocess.run(["ffmpeg", "-i", VO_FILE, "-af", f"silencedetect=n={db}dB:d={gap}", "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    dur = vo_duration(); spans, t = [], 0.0
    for s, e in zip(starts, ends + [dur]):
        if s - t > 0.08: spans.append([round(t, 3), round(s, 3)])
        t = e
    if dur and dur - t > 0.08: spans.append([round(t, 3), round(dur, 3)])
    return spans


def whisper_words():
    """Word times from faster-whisper, matched to the script words one by one. None if unavailable or counts differ."""
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(TM.get("whisper_model", "small"), compute_type="int8")
        segs, _ = model.transcribe(VO_FILE, word_timestamps=True, language=STORY.get("language", "en"))
        heard = [w for s in segs for w in s.words]
    except Exception as e:
        print(f"faster-whisper unavailable ({type(e).__name__}: {e}); using silencedetect"); return None
    script = [(i, w) for i, p in enumerate(PHRASES) for w in p.split()]
    if len(heard) != len(script):
        print(f"whisper heard {len(heard)} words, script has {len(script)}; using silencedetect"); return None
    return [{"w": re.sub(r"[^a-z0-9]", "", w.lower()), "raw": w, "t": round(h.start, 3), "f": round(h.start * FPS), "span": i}
            for (i, w), h in zip(script, heard)]


words = whisper_words() if "--whisper" in sys.argv else None
spans = TM.get("spans")
if spans and words is None:
    print("using timing.spans from story.json (hand-measured). New voiceover? Delete timing.spans and timing.duration to detect them.")
if words is None:
    if not spans:
        if not os.path.exists(VO_FILE): raise SystemExit(f"no voiceover at {VO_FILE} and no timing.spans in story.json")
        spans = silencedetect()
        merged = []
        while len(spans) > len(PHRASES):     # commas make short pauses inside a phrase: the phrase breaks are the longest gaps
            i = min(range(len(spans) - 1), key=lambda k: spans[k + 1][0] - spans[k][1])
            merged.append(round(spans[i + 1][0] - spans[i][1], 2)); spans[i:i + 2] = [[spans[i][0], spans[i + 1][1]]]
        if merged:
            print(f"merged {len(merged)} in-phrase pauses ({min(merged)}-{max(merged)} s) to match {len(PHRASES)} phrases")
            kept = min((spans[k + 1][0] - spans[k][1] for k in range(len(spans) - 1)), default=9)
            if max(merged) > 0.7 * kept:     # a merged pause nearly as long as a real phrase break: the split may be off by one
                print(f"WARN: a merged pause ({max(merged)} s) is close to the shortest phrase break ({kept:.2f} s). "
                      "Check that each beat's printed words start where the speaker starts that phrase.")
    if len(spans) != len(PHRASES):
        print(f"MISMATCH: {len(spans)} speech spans, {len(PHRASES)} phrases. The speaker ran phrases together. Fix one of:")
        print("  - lower story.json timing.min_pause (default 0.15 s) or raise timing.silence_db (default -35) to hear shorter pauses")
        print("  - merge phrases in story.json beats to match the pauses the speaker really made")
        print("  - write timing.spans by hand from the list below")
        for i, s in enumerate(spans): print(f"  span {i}: {s[0]:6.2f}-{s[1]:6.2f}s  {s[1] - s[0]:.2f}s")
        for i, p in enumerate(PHRASES): print(f"  phrase {i}: {p}")
        raise SystemExit(1)
    words = []
    for i, ((a, b), text) in enumerate(zip(spans, PHRASES)):
        ws = text.split(); wt = [syl(w) for w in ws]; tot = sum(wt); t = a
        for w, k in zip(ws, wt):
            words.append({"w": re.sub(r"[^a-z0-9]", "", w.lower()), "raw": w, "t": round(t, 3), "f": round(t * FPS), "span": i})
            t += (b - a) * k / tot

duration = vo_duration() or TM.get("duration") or (spans[-1][1] + 0.2 if spans else words[-1]["t"] + 0.6)
json.dump({"words": words, "beats": BEATS, "spans": spans, "duration": duration}, open(os.path.join(PROJECT, "timing.json"), "w"), indent=1)
for b, s in enumerate(BEATS):
    bw = [w for w in words if w["span"] >= s and (b + 1 >= len(BEATS) or w["span"] < BEATS[b + 1])]
    print(f"beat {b}: frames {bw[0]['f']:4d}-{bw[-1]['f']:4d}  " + " ".join(f"{w['raw']}@{w['f']}" for w in bw))
print(f"duration {duration:.2f}s, {len(words)} words, {len(BEATS)} beats -> timing.json")
