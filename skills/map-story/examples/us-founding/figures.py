"""Cut-outs for the US example, drawn in code. Each returns (gray, mask, named points). Copy one as a starting point."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
from pic import Pic, lin, rad


# =============================================================== the king (photo)
def king(mood="smug"):
    w, h = 760, 860; p = Pic(w, h)
    cx, hy = 380, 318
    # robe body with rounded shoulders
    p.poly([(60, 860), (95, 610), (150, 540), (250, 500), (510, 500), (610, 540), (665, 610), (700, 860)], lin(0, 500, 0, 860, 0.34, 0.2))
    p.ell(170, 600, 95, 85, lin(0, 520, 0, 690, 0.36, 0.28)); p.ell(590, 600, 95, 85, lin(0, 520, 0, 690, 0.36, 0.28))
    for x0 in (180, 260, 500, 590):
        p.line([(x0, 660), (x0 + 10, 760), (x0 - 6, 860)], 14, 0.12, blur=6)
    # inner tunic + buttons
    p.poly([(330, 540), (430, 540), (452, 860), (308, 860)], lin(0, 540, 0, 860, 0.55, 0.42))
    for y in range(620, 860, 60): p.ell(380, y, 9, 9, 0.85)
    # ermine cape draped over the shoulders, scalloped hem
    hem = [(130, 585)]
    for k in range(13):
        x = 130 + k * 38.5; hem += [(x + 19, 612 + (8 if k % 2 else 0)), (x + 38.5, 590)]
    cape = [(150, 540), (240, 492), (330, 470), (430, 470), (520, 492), (610, 540), (630, 588)] + hem[::-1]
    p.poly(cape, lin(0, 470, 0, 610, 0.95, 0.78))
    p.poly([(320, 476), (440, 476), (420, 545), (380, 560), (340, 545)], lin(0, 476, 0, 560, 0.45, 0.3))
    r = np.random.default_rng(3)
    for _ in range(30):
        x, y = r.uniform(165, 600), r.uniform(505, 585)
        if 315 < x < 445 and y < 560: continue
        p.poly([(x - 4, y - 6), (x + 4, y - 6), (x, y + 10)], 0.08)
    # neck
    p.poly([(335, 400), (425, 400), (420, 480), (340, 480)], 0.55)
    # hair sides (curls)
    for side in (-1, 1):
        for i, (dx, dy, rr) in enumerate([(112, -40, 34), (122, 0, 36), (118, 42, 34), (104, 82, 30), (86, 116, 26)]):
            p.ell(cx + side * dx, hy + dy, rr, rr * 1.05, rad(cx + side * dx - 8, hy + dy - 10, rr * 1.3, 0.62, 0.35))
    # face
    face = p.ell(cx, hy, 104, 128, lambda xx, yy: 0.74 - 0.16 * np.clip((xx - cx + 30) / 140, 0, 1) - 0.06 * np.clip((yy - hy) / 128, 0, 1))
    # beard
    beard = p.poly([(282, 330), (300, 420), (340, 470), (380, 486), (420, 470), (460, 420), (478, 330), (452, 360), (420, 395), (380, 402), (340, 395), (308, 360)],
                   lin(0, 340, 0, 486, 0.42, 0.28))
    p.grain_strokes(beard, 260, 14, 0.15, 1, seed=4, ang=math.pi / 2)
    # mustache
    p.poly([(338, 380), (360, 368), (380, 374), (400, 368), (424, 380), (412, 392), (380, 386), (348, 392)], 0.22)
    # mouth
    if mood == "smug":
        p.line([(352, 403), (372, 408), (396, 404), (414, 394)], 4, 0.1)
    else:
        p.line([(350, 412), (366, 403), (394, 403), (412, 413)], 4, 0.1)
    # nose
    p.poly([(372, 300), (366, 352), (380, 362), (396, 352), (388, 300)], lambda xx, yy: 0.68 - 0.12 * np.clip((xx - 372) / 24, 0, 1))
    p.line([(366, 352), (374, 358)], 3, 0.25); p.line([(386, 358), (396, 352)], 3, 0.25)
    # eyes
    for side in (-1, 1):
        ex, ey = cx + side * 42, 290
        p.ell(ex, ey, 17, 8, 0.93)
        look = 0 if mood == "smug" else 5
        p.ell(ex + side * 2, ey + 1 + look * 0.4, 6.5, 6.5, 0.08)
        if mood == "smug":   # heavy lid
            p.poly([(ex - 19, ey - 1), (ex + 19, ey - 1), (ex + 19, ey - 12), (ex - 19, ey - 12)], 0.6, blur=1)
            p.line([(ex - 19, ey - 1), (ex + 19, ey - 1)], 3, 0.18)
        else:
            p.line([(ex - 18, ey - 7), (ex, ey - 10), (ex + 18, ey - 7)], 3, 0.2)
        # brows
        if mood == "smug":
            by = 258 if side == -1 else 252
            p.line([(ex - 24, by + 4), (ex, by - 4 - (6 if side == 1 else 0)), (ex + 24, by + 2)], 9, 0.25)
        else:
            p.line([(ex - side * 24, 246), (ex + side * 22, 258)], 9, 0.25)
        p.ell(ex, ey + 22, 18, 6, 0.6, opacity=0.4, blur=4, into_mask=False)
    # crown
    band = p.poly([(282, 168), (478, 168), (472, 214), (288, 214)], lin(282, 0, 478, 0, 0.88, 0.55))
    for i, x in enumerate([295, 338, 380, 422, 465]):
        top = 92 if i == 2 else 112
        p.poly([(x - 20, 172), (x, top), (x + 20, 172)], lin(x - 20, 0, x + 20, 0, 0.9, 0.55))
        p.ell(x, top - 4, 9, 9, 0.92)
        p.ell(x - 2, top - 6, 3, 3, 1.0, into_mask=False)
    p.poly([(372, 92), (388, 92), (388, 76), (372, 76)], 0.85); p.poly([(366, 80), (394, 80), (394, 88), (366, 88)], 0.85)
    for x in (305, 345, 380, 415, 455):
        p.ell(x, 191, 10, 12, 0.15); p.ell(x - 3, 187, 3, 3, 0.8, into_mask=False)
    p.line([(286, 206), (474, 206)], 2, 0.4)
    g, m = p.done()
    return g, m, {"face": (380, 318), "crown": (380, 150), "mouth": (382, 404), "chest": (380, 650)}


# =============================================================== fish (photo)
def fish():
    w, h = 640, 400; p = Pic(w, h)
    # tail
    p.poly([(470, 200), (620, 80), (590, 200), (625, 320)], lin(470, 0, 625, 0, 0.5, 0.3))
    for k in range(6): p.line([(490, 200), (600, 95 + k * 42)], 2, 0.25)
    # fins
    p.poly([(230, 92), (300, 30), (380, 50), (400, 100)], lin(0, 30, 0, 100, 0.35, 0.55))
    p.poly([(260, 300), (300, 360), (360, 345), (360, 300)], 0.45)
    body = p.ell(285, 200, 225, 118, lambda xx, yy: 0.35 + 0.5 * np.clip((yy - 90) / 220, 0, 1))
    # scales
    r = np.random.default_rng(2)
    for row in range(-3, 4):
        for col in range(0, 9):
            x = 170 + col * 38 + (row % 2) * 19; y = 200 + row * 30
            if ((x - 285) / 225) ** 2 + ((y - 200) / 118) ** 2 < 0.8:
                p.shape(lambda d, s, x=x, y=y: d.arc([(x - 18) * s, (y - 18) * s, (x + 18) * s, (y + 18) * s], 300, 60, fill=255, width=int(2.4 * s)), 0.2, into_mask=False)
    # gill
    p.shape(lambda d, s: d.arc([110 * s, 120 * s, 200 * s, 290 * s], 290, 70, fill=255, width=int(5 * s)), 0.2, into_mask=False)
    # eye
    p.ell(118, 165, 30, 30, 0.95); p.ell(124, 166, 15, 15, 0.05); p.ell(119, 159, 5, 5, 1.0, into_mask=False)
    # happy mouth
    p.shape(lambda d, s: d.arc([66 * s, 186 * s, 116 * s, 232 * s], 20, 160, fill=255, width=int(5 * s)), 0.08, into_mask=False)
    # pectoral fin
    p.poly([(215, 215), (275, 250), (250, 280), (205, 245)], 0.6)
    g, m = p.done()
    return g, m, {"face": (115, 185), "body": (300, 200)}


# =============================================================== small props (photos)
def tea_chest():
    w, h = 380, 330; p = Pic(w, h)
    front = p.poly([(30, 120), (250, 120), (250, 315), (30, 315)], lin(30, 0, 250, 0, 0.72, 0.58))
    top = p.poly([(30, 120), (130, 40), (350, 40), (250, 120)], lin(0, 40, 0, 120, 0.9, 0.8))
    side = p.poly([(250, 120), (350, 40), (350, 235), (250, 315)], lin(250, 0, 350, 0, 0.45, 0.32))
    for y in (168, 216, 264): p.line([(32, y), (248, y)], 2, 0.35)
    for t in (0.33, 0.66): p.line([(30 + 100 * t, 120 - 80 * t), (250 + 100 * t, 120 - 80 * t)], 2, 0.6)
    p.grain_strokes(front, 160, 30, 0.5, 1, seed=8, ang=0)
    for (a, b) in [((30, 130), (250, 130)), ((30, 305), (250, 305))]: p.line([a, b], 10, 0.25)
    for x, y in [(42, 130), (238, 130), (42, 305), (238, 305), (140, 130), (140, 305)]: p.ell(x, y, 4, 4, 0.9, into_mask=False)
    # stencilled diamond mark (no letters)
    p.poly([(140, 180), (185, 218), (140, 256), (95, 218)], 0.42, opacity=0.8, into_mask=False)
    p.poly([(140, 196), (166, 218), (140, 240), (114, 218)], 0.66, into_mask=False)
    g, m = p.done(); return g, m, {"c": (190, 180)}


def quill():
    w, h = 460, 170; p = Pic(w, h)
    pts = [(30, 150), (120, 105), (240, 55), (360, 20), (440, 10), (400, 40), (300, 95), (180, 140), (60, 160)]
    v = p.poly(pts, lin(30, 150, 440, 10, 0.55, 0.9))
    for k in range(30):
        t = k / 30; x, y = 60 + 370 * t, 150 - 135 * t
        p.line([(x, y), (x + 30 - 10 * t, y - 26 + 10 * t)], 1.4, 0.3)
        p.line([(x, y), (x + 14, y + 20 - 8 * t)], 1.4, 0.35)
    p.line([(20, 160), (440, 12)], 3, 0.25)
    p.poly([(4, 168), (30, 150), (40, 162)], 0.1)
    g, m = p.done(); return g, m, {}


def drum():
    w, h = 300, 300; p = Pic(w, h)
    p.poly([(40, 90), (260, 90), (260, 250), (40, 250)], lin(40, 0, 260, 0, 0.7, 0.4))
    p.ell(150, 250, 110, 28, 0.4)
    p.ell(150, 90, 110, 28, lin(0, 62, 0, 118, 0.95, 0.82))
    p.line([(42, 104), (258, 104)], 10, 0.3); p.line([(42, 238), (258, 238)], 10, 0.3)
    for k in range(7):
        x = 50 + k * 32; p.line([(x, 108), (x + 16, 234), (x + 32, 108)], 3, 0.92)
    for a, b in [((70, 20), (200, 120)), ((240, 12), (120, 116))]:
        p.line([a, b], 9, 0.55, into_mask=True); p.ell(a[0], a[1], 10, 10, 0.75)
    g, m = p.done(); return g, m, {}

# =============================================================== engraving: the breakup letter
def squiggle_line(d, x0, x1, y, size, r, S2, width=1.6, gaps=True):
    x = x0; pts = []
    while x < x1:
        wl = r.uniform(25, 70) * size / 10 if gaps else (x1 - x0)
        xe = min(x1, x + wl); n = max(3, int((xe - x) / (size * 0.45)))
        xs = np.linspace(x, xe, n)
        ys = y + np.sin(np.linspace(0, n * 2.1, n) + r.uniform(0, 6)) * size * 0.32 + r.normal(0, size * 0.08, n)
        for k in range(n):
            if r.random() < 0.18: ys[k] = y - size * 0.8   # ascenders
        d.line([(a * S2, b * S2) for a, b in zip(xs, ys)], fill=255, width=max(1, int(width * S2)), joint="curve")
        x = xe + size * 0.7


def declaration():
    w, h = 700, 860; S2 = 2
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    # heading: two big ornate lines
    for i, (y, sz) in enumerate([(70, 26), (120, 30)]):
        squiggle_line(d, 90 + i * 20, w - 90 - i * 20, y, sz, r, S2, width=3.2)
    # body text block
    for k in range(26):
        y = 190 + k * 17.5
        squiggle_line(d, 56, w - 56 - (r.uniform(0, 200) if k % 7 == 6 else 0), y, 7.5, r, S2, width=1.2)
    # signatures in columns, with one big signature in the middle
    sig_y = 680
    big = [(240, 668), (262, 640), (280, 676), (300, 642), (318, 680), (342, 646), (360, 682), (392, 650), (420, 686), (450, 660), (470, 672), (430, 700), (260, 698)]
    d.line([(x * S2, y * S2) for x, y in big], fill=255, width=int(4 * S2), joint="curve")
    for col in range(5):
        for row in range(5):
            x = 60 + col * 128; y = sig_y + 40 + row * 24
            if 210 < x < 480 and row < 1: continue
            squiggle_line(d, x, x + r.uniform(60, 100), y, 8, r, S2, width=1.3, gaps=False)
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    # aged paper: stains, darker edges, rolled top/bottom shading
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum.reduce([xx, w - xx, yy, h - yy])
    stain = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 40); stain /= stain.std()
    tone = 0.97 - 0.10 * np.clip(1 - edge / 60, 0, 1) - 0.035 * np.clip(stain, -1, 2)
    roll = 0.12 * (np.clip(1 - yy / 26, 0, 1) + np.clip(1 - (h - yy) / 26, 0, 1))
    gray = np.clip(tone - roll - ink * 0.85, 0, 1)
    # hatch shading on the rolls (engraving style)
    hat = (np.abs((xx % 6) - 3) < 0.7) & ((yy < 26) | (yy > h - 26))
    gray = np.where(hat, gray * 0.55, gray)
    return gray, np.ones((h, w), np.float32), {"sig": (355, 668), "head": (350, 95), "body": (350, 400)}
