"""Render the video: frames in 2 workers -> ffmpeg segments, SFX mixed under the voiceover, mux. Run in the project folder:

    python3 <skill>/scripts/render.py                  # every aspect in story.json -> out/<slug>-<aspect>.mp4
    python3 <skill>/scripts/render.py --aspect 9:16    # one aspect
    python3 <skill>/scripts/render.py --audio          # re-mix sound only (keeps the rendered video)

SFX: if story.json sfx.pack names a folder of audio files whose names start with slap, marker, type, scribble or slide
(slap_01.wav, whoosh files named slide_*.mp3...), those are used and rotated. Otherwise the sounds are synthesized.
"""
import os, sys, subprocess, json, glob


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


if "--aspect" not in sys.argv:          # one process per aspect: canvas size is fixed at import
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lib import FORMAT
    for a in FORMAT.get("aspects") or ["16:9"]:
        subprocess.run([sys.executable, os.path.abspath(__file__), "--aspect", a] + sys.argv[1:], check=True)
    sys.exit(0)

os.environ["MAP_STORY_ASPECT"] = arg("--aspect")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Process
from lib import STORY, PROJECT, W, H, FPS, ASPECT

OUT = os.path.join(PROJECT, "out"); os.makedirs(OUT, exist_ok=True)
TAG = ASPECT.replace(":", "x"); SLUG = STORY.get("slug", "map-story")
SR = 44100


def worker(i, a, b):
    import engine
    engine.setup()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", f"{OUT}/seg{i}-{TAG}.mp4"], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(engine.frame(f).tobytes())
        if f % 100 == 0: print(f"{TAG} w{i} {f}", flush=True)
    p.stdin.close(); p.wait()


# ---------------------------------------------------------------- sound
def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def lp(x, k):
    c = np.cumsum(np.concatenate([[0], x])); return (c[k:] - c[:-k]) / k


def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def synth_sfx():
    r = np.random.default_rng(1); S = {}
    n = int(0.12 * SR); noise = r.normal(0, 1, n + 40)
    thump = np.sin(2 * np.pi * 95 * np.arange(n) / SR) * env(n, 0.002, 0.03)
    S["slap"] = 0.6 * lp(noise, 12)[:n] * env(n, 0.001, 0.025) * 3 + 0.5 * thump
    n = int(0.42 * SR); nz = r.normal(0, 1, n + 200)
    band = lp(nz, 3)[:n] - lp(nz, 30)[:n]
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(n) / SR + r.uniform(0, 6))
    S["marker"] = band * am * np.minimum(1, np.arange(n) / (0.02 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.12 * SR)) * 0.9
    n = int(0.5 * SR); t = np.zeros(n)
    for k in range(7):
        s0 = int((k * 0.065 + r.uniform(0, 0.015)) * SR); m = int(0.012 * SR)
        t[s0:s0 + m] += r.normal(0, 1, m) * env(m, 0.0005, 0.003) * 1.2
    S["type"] = lp(np.concatenate([t, np.zeros(4)]), 2)[:n]
    n = int(0.55 * SR); nz = r.normal(0, 1, n + 60)
    S["scribble"] = (lp(nz, 6)[:n] - lp(nz, 50)[:n]) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 11 * np.arange(n) / SR))) * np.hanning(n) * 1.4
    n = int(0.4 * SR); nz = r.normal(0, 1, n + 80)
    S["slide"] = lp(nz, 40)[:n] * np.hanning(n) * 4
    return {k: [v / (np.abs(v).max() + 1e-9)] for k, v in S.items()}


def load_sfx():
    """{name: [clips]}: the project's pack where it has a sound, synthesized for the rest."""
    S = synth_sfx()
    pack = os.path.join(PROJECT, STORY.get("sfx", {}).get("pack") or "sfx")
    for name in S:
        files = sorted(f for f in glob.glob(os.path.join(pack, name + "*")) if f.lower().endswith((".wav", ".mp3", ".aif", ".aiff", ".ogg", ".m4a", ".flac")))
        if files:
            S[name] = [c / (np.abs(c).max() + 1e-9) for c in map(decode, files)]
            print(f"sfx {name}: {len(files)} file(s) from {os.path.relpath(pack, PROJECT)}/")
    return S


def mix(events, dur_frames, vo_start):
    vo = decode(os.path.join(PROJECT, STORY.get("vo", {}).get("file", "vo.mp3")))
    N = int(dur_frames / FPS * SR) + SR; bus = np.zeros(N, np.float32)
    off = int(vo_start / FPS * SR); bus[off:off + len(vo)] += vo[:N - off]
    vo_peak = np.abs(vo).max(); level = STORY.get("sfx", {}).get("level", 0.32)
    S = load_sfx(); last, used = {}, {}
    for name, f, vol in sorted(events, key=lambda e: e[1]):
        if f - last.get(name, -99) < 3: continue     # merge near-simultaneous hits
        last[name] = f; k = used[name] = used.get(name, -1) + 1
        clip = S[name][k % len(S[name])]
        s0 = int(f / FPS * SR); clip = clip * vol * vo_peak * level
        bus[s0:s0 + len(clip)] += clip[:max(0, N - s0)]
    bus = bus[:int(dur_frames / FPS * SR)]
    bus /= max(1.0, np.abs(bus).max() / 0.97)
    import wave
    with wave.open(f"{OUT}/mix-{TAG}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((bus * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    import engine
    engine.setup(); D = engine.DUR
    if "--audio" not in sys.argv:
        mid = (D // 2) // 2 * 2
        ps = [Process(target=worker, args=(0, 0, mid)), Process(target=worker, args=(1, mid, D))]
        [p.start() for p in ps]; [p.join() for p in ps]
        if any(p.exitcode for p in ps): raise SystemExit("a render worker failed; see the error above")
        open(f"{OUT}/list-{TAG}.txt", "w").write(f"file 'seg0-{TAG}.mp4'\nfile 'seg1-{TAG}.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list-{TAG}.txt", "-c", "copy", f"{OUT}/video-{TAG}.mp4"], check=True)
    mix(engine.SFX, D, engine.VO_START)
    final = f"{OUT}/{SLUG}-{TAG}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/video-{TAG}.mp4", "-i", f"{OUT}/mix-{TAG}.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", final], check=True)
    json.dump(engine.SFX, open(f"{OUT}/sfx_events-{TAG}.json", "w"))
    print(f"done {final}: {D} frames, {len(engine.SFX)} sfx events")
