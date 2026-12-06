"""Contact sheet + layout check, without rendering the video. Run in the project folder:

    python3 <skill>/scripts/stills.py                    # every aspect in story.json
    python3 <skill>/scripts/stills.py --aspect 9:16 --n 18          # 18 stills spread over the whole video
    python3 <skill>/scripts/stills.py --aspect 9:16 --frames 120,130,140   # only these frames -> contact-9x16-120-140.jpg

Writes out/contact-<aspect>.jpg (thin red box = safe area; labels = frame/beat) and prints WARN lines for
text outside the safe area and text overlapping other text. Look at the sheet AND read the warnings.
"""
import os, sys, json, subprocess


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


if "--aspect" not in sys.argv:          # one child process per aspect: canvas size is fixed at import
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lib import FORMAT
    rc = 0
    for a in FORMAT.get("aspects") or ["16:9"]:
        rc |= subprocess.run([sys.executable, os.path.abspath(__file__), "--aspect", a] + sys.argv[1:]).returncode
    sys.exit(rc)

os.environ["MAP_STORY_ASPECT"] = arg("--aspect")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import engine as en
from lib import text_w, W, H, ASPECT, PROJECT

en.setup()
OUT = os.path.join(PROJECT, "out"); os.makedirs(OUT, exist_ok=True)


def beat_of(f): return max(i for i, s in enumerate(en.STARTS) if s <= f)


def box(el, f):
    """Approximate screen box (x0, y0, x1, y1) of a text element at frame f, or None."""
    k = el["kind"]
    if k not in ("title", "note", "fig", "ransom"): return None
    x, y = en.anchor(el, en.cam(f))
    if k == "title":
        w = text_w(el["text"], el.get("font", "serif"), el["size"], el.get("sp", 0)); h = el["size"] * 1.15
        x = x - w / 2 if el.get("anchor") == "mt" else x
        return (x, y, x + w, y + h)
    if k == "note":
        ls = el["text"].split("\n"); w = max(text_w(l, "marker", el["size"]) for l in ls); h = len(ls) * el["size"] * 1.05
        return (x, y, x + w, y + h)
    if k == "fig":
        h, w = en.fig_tag(el["text"], el.get("size", 24)).shape[:2]
        return (x - w / 2 + 26, y - h / 2 + 26, x + w / 2 - 26, y + h / 2 - 26)
    w = len(el["text"]) * el["size"] * 0.72; h = el["size"] * 1.1
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def label(el): return f"{el['kind']} '{el.get('text', el.get('name', ''))[:28]}'"


def still(f): return en.cam(f) == en.cam(f - 2)     # camera not moving: a pinned element should sit inside the frame


warns = set()
for f0, shot in en.KEYS:     # a shot past the map edge gets pushed back by the clamp, moving everything pinned in it
    c = en.clamp(shot); dx, dy = (shot[0] - c[0]) * c[2], (shot[1] - c[1]) * c[2]
    if abs(dx) > 30 or abs(dy) > 30 or c[2] > shot[2] * 1.05:
        warns.add(f"WARN {ASPECT} f{f0} beat {beat_of(f0)}: camera key hits the map edge, clamp moved it {int(dx)},{int(dy)} px"
                  f"{' and zoomed in' if c[2] > shot[2] * 1.05 else ''}. Zoom in, re-centre, or widen geo.WINDOW")
for el in en.ELS:
    end = min(el.get("until", en.DUR), en.DUR)
    settled = [f for f in range(el["at"] + 6, end - 1, 2) if still(f)] or [min(el["at"] + 6, end - 1)]
    for f in sorted({settled[0], settled[len(settled) // 2], settled[-1]}):
        b = box(el, f)
        on_canvas = b and b[2] > 0 and b[0] < W and b[3] > 0 and b[1] < H     # fully off-screen = camera is elsewhere: fine
        if on_canvas and (b[0] < en.X0 - 4 or b[1] < en.Y0 - 4 or b[2] > en.X1 + 4 or b[3] > en.Y1 + 4):
            warns.add(f"WARN {ASPECT} f{f} beat {beat_of(f)}: {label(el)} leaves the safe area "
                      f"(box {int(b[0])},{int(b[1])}-{int(b[2])},{int(b[3])}; safe {en.X0},{en.Y0}-{en.X1},{en.Y1})")
for el in en.ELS:          # text needs ~0.5 s on screen to be read
    end = min(el.get("until", en.DUR), en.DUR)
    shown = [f for f in range(el["at"], end, 2) if (lambda b: b and b[2] > 0 and b[0] < W and b[3] > 0 and b[1] < H)(box(el, f))]
    if box(el, el["at"]) and 0 < len(shown) * 2 < 15:
        warns.add(f"WARN {ASPECT} f{el['at']} beat {beat_of(el['at'])}: {label(el)} is on screen for only {len(shown) * 2} frames")
for f in range(0, en.DUR, 4):
    vis = [(el, box(el, f)) for el in en.ELS if el["at"] + 6 <= f < el.get("until", 10 ** 9)]
    vis = [(e, b) for e, b in vis if b]
    for i in range(len(vis)):
        for j in range(i + 1, len(vis)):
            (e1, a), (e2, b) = vis[i], vis[j]
            ix, iy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
            if ix > 12 and iy > 12:
                warns.add(f"WARN {ASPECT} beat {beat_of(f)}: {label(e1)} overlaps {label(e2)} (first near f{f})")
    # text on a paper sheet: screen text fully inside is that sheet's content; anything else collides with it
    for s in (el for el in en.ELS if el["kind"] == "sheet" and el["at"] <= f < el.get("until", 10 ** 9)):
        sx, sy = en.anchor(s, en.cam(f)); sb = (sx - s["w"] / 2, sy - s["h"] / 2, sx + s["w"] / 2, sy + s["h"] / 2)
        for e, b in vis:
            ix, iy = min(b[2], sb[2]) - max(b[0], sb[0]), min(b[3], sb[3]) - max(b[1], sb[1])
            inside = b[0] >= sb[0] - 8 and b[1] >= sb[1] - 8 and b[2] <= sb[2] + 8 and b[3] <= sb[3] + 8
            if ix > 8 and iy > 8 and ("ll" in e or not inside):    # map-pinned text never belongs to a card
                warns.add(f"WARN {ASPECT} beat {beat_of(f)}: {label(e)} runs onto a paper sheet at {int(sx)},{int(sy)} (first near f{f})")
seen = set()
for w in sorted(warns):
    key = w.split(": ", 1)[1].split(" (")[0]
    if key not in seen: seen.add(key); print(w)

n = int(arg("--n", 12))
frames = [int(x) for x in arg("--frames").split(",")] if arg("--frames") else list(np.linspace(8, en.DUR - 2, n).astype(int))
tw = 480 if W > H else 270 if H > W * 1.5 else 360
th = int(tw * H / W); cols = 4 if W > H else 6
tiles = []
for f in frames:
    im = cv2.cvtColor(en.frame(int(f)), cv2.COLOR_RGB2BGR)
    cv2.rectangle(im, (en.X0, en.Y0), (en.X1, en.Y1), (60, 60, 220), 3)
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f"f{f} b{beat_of(f)}", (6, th - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (40, 40, 200), 1, cv2.LINE_AA)
    tiles.append(im)
while len(tiles) % cols: tiles.append(np.full_like(tiles[0], 255))
sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
p = os.path.join(OUT, f"contact-{ASPECT.replace(':', 'x')}{'-' + frames[0].__str__() + '-' + frames[-1].__str__() if arg('--frames') else ''}.jpg")
cv2.imwrite(p, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(f"{ASPECT}: {len(seen)} warnings, {len(frames)} stills -> {p}")
