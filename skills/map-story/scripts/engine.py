"""Story-agnostic engine: timing + cue(), layout (safe area, pick), camera, the map, element kinds, the frame loop.

A story never edits this file. It writes storyboard.py in the project folder:

    from engine import *
    import figures as fg
    def build():
        piece("king", fg.king(), 0.36)                       # cut-outs used by the story
        camera([(0, view(-75, 39.4, 0.6)), (cue(0, "landlord", 10), fit(-80, 30, 0, 56))])
        paint_region(cue(0, "colonies", -4))                 # optional accent sweep over geo.REGION
        return card(0, [("13 colonies,", cue(0, "thirteen", -6))], STARTS[1]) + [E("piece", cue(0, "king"), name="king", ll=(-0.13, 51.5))]

New element kinds: decorate a draw function with @kind("name", sound=...). See references/elements.md.
"""
import os, sys, json, math, functools
import numpy as np, cv2
from lib import *

sys.path.insert(0, PROJECT)
import atlas

# ------------------------------------------------------------------ timing
VO = STORY.get("vo", {})
VO_START = int(VO.get("start_frame", 4))        # the voice starts on this frame
TAIL = float(VO.get("tail_s", 1.3))             # hold after the last word
_TP = os.path.join(PROJECT, "timing.json")
if not os.path.exists(_TP): raise SystemExit("timing.json missing: run scripts/timing.py in the project folder first")
T = json.load(open(_TP))
WORDS, BEAT_SPANS = T["words"], T["beats"]
DUR = int(math.ceil((T["duration"] + TAIL) * FPS)) + VO_START
NBEATS = len(BEAT_SPANS)


def beat_words(b):
    lo = BEAT_SPANS[b]; hi = BEAT_SPANS[b + 1] if b + 1 < NBEATS else 10 ** 9
    return [w for w in WORDS if lo <= w["span"] < hi]


def cue(b, word, off=0, nth=0):
    """Frame of the nth word in beat b that starts with `word`, plus `off` frames."""
    ws = [w for w in beat_words(b) if w["w"].startswith(word.lower())]
    if len(ws) <= nth:
        raise SystemExit(f"cue: '{word}' (nth={nth}) not in beat {b}. Beat words: {' '.join(w['w'] for w in beat_words(b))}")
    return ws[nth]["f"] + VO_START + off


STARTS = [0] + [beat_words(b)[0]["f"] + VO_START - 6 for b in range(1, NBEATS)]   # a beat starts 6 frames before its first word
ENDS = STARTS[1:] + [DUR]
SFX = []   # (name, frame, volume)


def sfx(name, at, vol=1.0):
    SFX.append((name, int(at), vol))


# ------------------------------------------------------------------ layout
X0, Y0, X1, Y1 = SAFE[0], SAFE[1], W - SAFE[2], H - SAFE[3]     # safe area: keep text and key pieces inside
SHAPE = "wide" if W >= H * 1.2 else "tall" if H >= W * 1.5 else "square"     # 16:9 | 9:16 | 1:1 and 4:5


def ui(ax, ay, dx=0, dy=0):
    """Screen point in the safe area: ax, ay from 0 (left/top) to 1 (right/bottom), plus a px offset."""
    return X0 + (X1 - X0) * ax + dx, Y0 + (Y1 - Y0) * ay + dy


def pick(wide, tall=None, square=None):
    """One value per frame shape: wide = 16:9, tall = 9:16, square = 1:1 and 4:5 (falls back to tall, then wide)."""
    if SHAPE == "tall" and tall is not None: return tall
    if SHAPE == "square": return square if square is not None else tall if tall is not None else wide
    return wide


# ------------------------------------------------------------------ pieces
P = {}


def piece(name, pic, scale=1.0, paper=False, seed=None, edge=7):
    """Register a cut-out. paper=True: a printed document (cream, no halftone)."""
    g, m, pts = pic; ht = not paper
    seed = seed if seed is not None else len(P) + 2
    c = cutout(g, m, edge=edge if ht else 0, ht=ht, tint=CREAM if paper else None, seed=seed, shadow=True)
    pad = (edge if ht else 0) + 24
    if scale != 1: c = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    P[name] = {"img": c, "pts": {k: ((x + pad) * scale, (y + pad) * scale) for k, (x, y) in pts.items()}}


def pt(name, cx, cy, ang, key):
    """Screen position of a named point on a placed piece."""
    pc = P[name]; h, w = pc["img"].shape[:2]; x, y = pc["pts"][key]
    vx, vy = x - w / 2, y - h / 2; a = math.radians(ang)
    return (cx + vx * math.cos(a) + vy * math.sin(a), cy - vx * math.sin(a) + vy * math.cos(a))


@functools.lru_cache(None)
def plain_sheet(w, h, seed, color="beige"):
    return sheet(w, h, {"beige": BEIGE, "paper": PAPERW, "news": np.array([232, 227, 214], np.float32)}[color], seed)


@functools.lru_cache(None)
def fig_tag(text, size=24):
    t = text_img(text, "elite", size, (29, 28, 32), 3, False)
    th, tw = t.shape[:2]
    s = sheet(tw + 10, th - 4, YEL, len(text) * 7, shadow=False, deckle=1.2)
    blend_local(s, t, 26 + 5 - 6, 26 - 2 - 6 + 2)
    return s


# ------------------------------------------------------------------ camera
KEYS = []


def view(lon, lat, z):
    """A shot centred on lon/lat at zoom z (1 = map px; 0.3 = an ocean; 1.3 = a city)."""
    x, y = atlas.M(lon, lat); return (x, y, z)


def fit(lon0, lat0, lon1, lat1, pad=40):
    """The tightest shot that shows the whole lon/lat box inside the safe area. Works in every aspect."""
    xa, ya = atlas.M(min(lon0, lon1), max(lat0, lat1)); xb, yb = atlas.M(max(lon0, lon1), min(lat0, lat1))
    z = min((X1 - X0 - 2 * pad) / max(1, xb - xa), (Y1 - Y0 - 2 * pad) / max(1, yb - ya))
    sx, sy = (X0 + X1) / 2 - W / 2, (Y0 + Y1) / 2 - H / 2     # put the box in the middle of the safe area
    return ((xa + xb) / 2 - sx / z, (ya + yb) / 2 - sy / z, z)


def camera(keys):
    """keys: [(frame, shot), ...]. The camera eases between consecutive keys (log-zoom)."""
    KEYS[:] = sorted(keys, key=lambda k: k[0])


def clamp(c):
    """Keep the frame on the map: never zoom out past the map or pan off its edge (no blank board)."""
    x, y, z = c; z = max(z, W / atlas.MW, H / atlas.MH)
    hw, hh = W / 2 / z, H / 2 / z
    return (min(max(x, hw), atlas.MW - hw), min(max(y, hh), atlas.MH - hh), z)


def cam(f):
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            return clamp((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z))
    return clamp(KEYS[-1][1] if f >= KEYS[-1][0] else KEYS[0][1])


def S(lon, lat, c, dx=0, dy=0):
    """Screen px of a lon/lat point under camera c."""
    x, y = atlas.M(lon, lat)
    return ((x - c[0]) * c[2] + W / 2 + dx, (y - c[1]) * c[2] + H / 2 + dy)


# ------------------------------------------------------------------ map + featured region
MIPS = YA = YS = None
REGION = {}


def paint_region(at, dur=16, sweep="north"):
    """Paint geo.REGION with the accent from frame `at`, swept toward `sweep` (north/south/east/west) over `dur` frames."""
    REGION.update(at=int(at), dur=dur, sweep=sweep)
    sfx("scribble", at, 0.4)


def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    Az = z / 0.5 ** L
    Mx = np.float32([[Az, 0, W / 2 - cx * z], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    if not REGION or f < REGION["at"]: return
    My = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
    a = cv2.warpAffine(YA, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    if a.max() <= 0: return
    sh = cv2.warpAffine(YS, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
    p = min(1, (f - REGION["at"]) / REGION["dur"])
    if p < 1:
        lons, lats = zip(*atlas.geo.REGION); sw = REGION["sweep"]
        if sw in ("north", "south"):
            lo, hi = atlas.M(0, min(lats))[1], atlas.M(0, max(lats))[1]
            if sw == "south": lo, hi = hi, lo
            thr = lo + (hi - lo) * p; ys = (np.arange(H, dtype=np.float32) - H / 2) / z + cy
            a = a * np.clip((ys[:, None] - thr) / 40 * np.sign(lo - hi) + 0.5, 0, 1)
        else:
            lo, hi = atlas.M(min(lons), 0)[0], atlas.M(max(lons), 0)[0]
            if sw == "west": lo, hi = hi, lo
            thr = lo + (hi - lo) * p; xs = (np.arange(W, dtype=np.float32) - W / 2) / z + cx
            a = a * np.clip((xs[None, :] - thr) / 40 * np.sign(lo - hi) + 0.5, 0, 1)
    a = (a * 0.9)[..., None]
    cv[:] = cv * (1 - a) + cv * (YEL[None, None] / 255 * sh[..., None]) * a


# ------------------------------------------------------------------ element kinds
KINDS = {}


def kind(name, sound=None):
    """Register an element kind. draw(el, cv, f, t, c, b): t = frames since el['at'], c = camera, b = boil (dx, dy, dang).
    sound(el) -> [(sfx_name, frame, volume), ...] or None."""
    def reg(fn):
        KINDS[name] = (fn, sound); return fn
    return reg


def E(kind_, at, **k):
    """An element: kind, start frame, and its params. Add until=frame so it leaves before the next beat."""
    if kind_ not in KINDS: raise SystemExit(f"unknown element kind '{kind_}'. Known: {sorted(KINDS)}")
    k.update(kind=kind_, at=int(at)); return k


def anchor(el, c):
    """Screen point of an element: ll=(lon, lat) + dx/dy px pins it to the map; x/y pins it to the screen."""
    if "ll" in el: return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def bez_point(pts, t):
    sp = spline(pts, 30); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]; return p, math.degrees(math.atan2(-d[1], d[0]))


def _slap_sound(vol):
    return lambda el: [("slap", el["at"], vol)] if el.get("slap", True) else None


@kind("piece", sound=_slap_sound(0.45))
def _piece(el, cv, f, t, c, b):
    x, y = anchor(el, c)
    if -400 < x < W + 400 and -400 < y < H + 400:
        place(cv, P[el["name"]]["img"], x + b[0], y + b[1], el.get("ang", 0) + b[2], slap(t) if el.get("slap", True) else 1.0)


@kind("sheet", sound=_slap_sound(0.35))
def _sheet(el, cv, f, t, c, b):
    x, y = anchor(el, c)
    img = plain_sheet(int(el["w"]), int(el["h"]), el.get("seed", 3), el.get("color", "beige"))
    place(cv, img, x + b[0], y + b[1], el.get("ang", 0) + b[2], slap(t) if el.get("slap", True) else 1.0)


@kind("fig", sound=_slap_sound(0.35))
def _fig(el, cv, f, t, c, b):
    x, y = anchor(el, c)
    place(cv, fig_tag(el["text"], el.get("size", 24)), x + b[0], y + b[1], el.get("ang", 0) + b[2], slap(t) if el.get("slap", True) else 1.0)


@kind("mover", sound=lambda el: [("slide", el["at"], 0.5)])
def _mover(el, cv, f, t, c, b):
    pts = [S(lo, la, c) for lo, la in el["path"]]
    pos, _ = bez_point(pts, min(1, ease(t / max(1, el["end"] - el["at"]))))
    place(cv, P[el["name"]]["img"], pos[0] + b[0], pos[1] + b[1], el.get("ang", 0) + math.sin(t / 3) * 4, slap(t))


@kind("title", sound=lambda el: [("type", el["at"], 0.45)])
def _title(el, cv, f, t, c, b):
    x, y = anchor(el, c)
    draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=int(t * el.get("cps", 1.0)) + 1,
              spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))


@kind("note", sound=lambda el: [("marker", el["at"], 0.55)])
def _note(el, cv, f, t, c, b):
    x, y = anchor(el, c); n = int(t * 1.3) + 1
    for i, l in enumerate(el["text"].split("\n")):
        draw_text(cv, l, x + b[0] * .5, y + i * el["size"] * 1.05 + b[1] * .5, "marker", el["size"], n=n, ang=el.get("ang", 0))
        n -= len(l)
        if n <= 0: break


def _ink_sound(el):
    hl = el.get("style") == "highlight"
    return [("scribble" if hl else "marker", el["at"], 0.35 if hl else 0.45)]


@kind("ink", sound=_ink_sound)
def _ink(el, cv, f, t, c, b):
    """One of: path=[lon/lat...] (arrow=True adds a head), circle=(lon, lat) r=(rx, ry), cross=(lon, lat),
    splash=True at ll/x,y, or pts=[screen px...]."""
    frac = min(1.0, (t + 1) / el.get("dur", 12))
    if "path" in el:
        st = [spline([S(lo, la, c) for lo, la in el["path"]], 30)]
        if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
    elif "circle" in el:
        x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)); rx, ry = el["r"]
        st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
    elif "cross" in el:
        x, y = S(*el["cross"], c); r = el.get("r", 22)
        st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
    elif el.get("splash"):
        x, y = anchor(el, c); st = []
        for a_ in (-150, -110, -70, -30):
            a = math.radians(a_); st.append(np.array([(x + math.cos(a) * 28, y + math.sin(a) * 22), (x + math.cos(a) * 52, y + math.sin(a) * 40)]))
    elif "pts" in el:
        st = [spline(el["pts"], 20)]
    else:
        raise SystemExit(f"ink element needs path, circle, cross, splash or pts: {el}")
    ink(cv, st, frac, f, weight=el.get("w", 5), key=el["id"], color=el.get("color", INK), kind=el.get("style", "marker"),
        dashed=el.get("dashed", False))


@kind("ransom", sound=lambda el: [("slap", el["at"] + i * el.get("every", 3), 0.38) for i, ch in enumerate(el["text"]) if ch not in " .,"])
def _ransom(el, cv, f, t, c, b):
    x, y = anchor(el, c)
    ransom(cv, el["text"], x, y, el["size"], f, el["at"], seed=el.get("seed", 3), every=el.get("every", 3))


@kind("func")
def _func(el, cv, f, t, c, b):
    """Escape hatch: fn(cv, f, t, c) draws anything (a chart, a custom mark). Prefer a named @kind when reused."""
    el["fn"](cv, f, t, c)


def card(b, lines, until, h=None, note=None, fig=None, w=560):
    """Title card at the top-left of the safe area: beige sheet, FIG. tag, typed serif lines, optional marker note.
    lines: [(text, frame)], note: (text, frame)."""
    s = STARTS[b]
    h = h or (90 + len(lines) * 78 + (100 if note else 0))
    els = [E("sheet", s, x=X0 + w / 2, y=Y0 + h / 2, w=w, h=h, seed=80 + b, ang=-1.2, until=until),
           E("fig", s + 2, x=X0 + 60, y=Y0 + 32, text=fig or f"FIG. {b + 1:02d}", until=until)]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=X0 + 28, y=Y0 + 60 + i * 78, text=text, size=68, until=until))
    if note:
        els.append(E("note", note[1], x=X0 + 40, y=Y0 + 64 + len(lines) * 78, text=note[0], size=74, ang=-3, until=until))
    return els


# ------------------------------------------------------------------ build + frame loop
ELS = []
PAPER = SPECKS = None


def setup():
    """Build the map, run the project's storyboard.build(), number elements, collect sound cues."""
    global MIPS, YA, YS, ELS
    MIPS, YA, YS = atlas.build()
    import storyboard
    ELS = storyboard.build()
    if not KEYS: raise SystemExit("storyboard.build() must call camera([...])")
    for i, e in enumerate(ELS): e["id"] = ("el", i)
    for e in ELS:
        snd = KINDS[e["kind"]][1]
        if snd and not e.get("silent"):
            for name, at, vol in (snd(e) or []): sfx(name, at, vol)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 40: sfx("slide", f0, 0.35)    # whoosh on fast camera moves
    return ELS


def frame(f):
    global PAPER, SPECKS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2                       # animate on twos
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS:
        if el["at"] <= sf < el.get("until", 10 ** 9):
            KINDS[el["kind"]][0](el, cv, sf, sf - el["at"], c, boil(el["id"], sf, el.get("boil", 1.3)))
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)
