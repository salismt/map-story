"""Draws the story's engraved map once from the project's geo.py and caches it with 4 mip levels.

The cache folder is keyed on a hash of geo.py, so editing the geography rebuilds the map by itself.
"""
import os, math, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import PROJECT, font
import geo

LON0, LON1, LAT0, LAT1 = geo.WINDOW
COS = math.cos(math.radians(getattr(geo, "REF_LAT", (LAT0 + LAT1) / 2)))
MW = int(getattr(geo, "MAP_W", 7200))
K = MW / ((LON1 - LON0) * COS)                 # px per degree latitude
MH = int(round((LAT1 - LAT0) * K))


def M(lon, lat):
    """Map px of a lon/lat point (equirectangular, x scaled by cos(REF_LAT))."""
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


def chaikin(q, closed, it=3):
    q = np.asarray(q, np.float64)
    for _ in range(it):
        a = q if not closed else np.vstack([q, q[:1]])
        p0, p1 = a[:-1], a[1:]
        new = np.empty((len(p0) * 2, 2)); new[0::2] = p0 * .75 + p1 * .25; new[1::2] = p0 * .25 + p1 * .75
        q = new if closed else np.vstack([q[:1], new, q[-1:]])
    return [tuple(p) for p in q]


def _poly(d, pts, smooth=True, **k):
    q = [M(*p) for p in pts]
    if smooth: q = chaikin(q, True)
    d.polygon(q, **k)


def cache_dir():
    src = open(geo.__file__, "rb").read()
    return os.path.join(PROJECT, "atlas_cache", hashlib.sha1(src).hexdigest()[:10])


def build():
    cache = cache_dir()
    if os.path.exists(f"{cache}/map0.png"): return load(cache)
    os.makedirs(cache, exist_ok=True)
    w, h = MW, MH
    land = Image.new("L", (w, h), 0); d = ImageDraw.Draw(land)
    for P in geo.LAND: _poly(d, P, fill=255)
    land = np.asarray(land) > 127
    col = Image.new("L", (w, h), 0); d = ImageDraw.Draw(col)
    region = getattr(geo, "REGION", None)
    if region: _poly(d, region, smooth=False, fill=255)
    col = (np.asarray(col) > 127) & land
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    inkm = np.zeros((h, w), np.float32)
    # sea: 4 coast-parallel lines, then wavy lines every 22 px further out
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    wav = np.abs(((yy + 4 * np.sin(xx / 46)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.42)
    # featured region: cross-hatch every 13 px; other land: single hatch every 22 px
    h1 = np.abs(((xx + yy) % 13) - 6.5) < 1.2; h2 = np.abs(((xx - yy) % 13) - 6.5) < 1.1
    inkm = np.maximum(inkm, col * h1 * 0.7)
    inkm = np.maximum(inkm, col * h2 * 0.45)
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.38)
    del h1, h2, wav, dist, yy, xx
    im = Image.fromarray((inkm * 255).astype(np.uint8)); del inkm
    d = ImageDraw.Draw(im)

    def pl(pts, wd, dashed=False, closed=False, smooth=True):
        q = [M(*p) for p in pts]
        q = chaikin(q, closed) if smooth else q + ([q[0]] if closed else [])
        if closed and smooth: q = q + [q[0]]
        if not dashed: d.line(q, fill=255, width=wd, joint="curve"); return
        res = np.array(q); seg = np.hypot(*np.diff(res, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 2.0); px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1]); on = (s % 40) < 22
        for i in range(1, len(s)):
            if on[i]: d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=wd)
    g = getattr(geo, "GRATICULE", 10)
    if g:
        for lon in range(math.ceil(LON0 / g) * g, math.floor(LON1 / g) * g + 1, g): pl([(lon, LAT0), (lon, LAT1)], 2, dashed=True, smooth=False)
        for lat in range(math.ceil(LAT0 / g) * g, math.floor(LAT1 / g) * g + 1, g): pl([(LON0, lat), (LON1, lat)], 2, dashed=True, smooth=False)
    for P, closed in geo.COASTS: pl(P, 6, closed=closed)
    for b in getattr(geo, "BORDERS", []): pl(b, 4, dashed=True)
    for c in getattr(geo, "CITIES", {}).values():
        x, y = M(*c); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=255)
    if getattr(geo, "COMPASS", None):
        lon, lat, R = geo.COMPASS; cx, cy = M(lon, lat)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=4); d.ellipse([cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8], outline=255, width=2)
        for k in range(8):
            a = k * math.pi / 4 - math.pi / 2; rr = R * (1.3 if k % 2 == 0 else 0.8)
            tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
            l = (cx + math.cos(a + 0.35) * R * .2, cy + math.sin(a + 0.35) * R * .2); r_ = (cx + math.cos(a - 0.35) * R * .2, cy + math.sin(a - 0.35) * R * .2)
            d.polygon([tip, l, (cx, cy)], fill=255); d.line([tip, r_, (cx, cy)], fill=255, width=3)
    for text, lon, lat, fname, size, sp in getattr(geo, "LABELS", []):
        f = font(fname, size); x, y = M(lon, lat)
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1); x -= tw / 2
        for c in text:
            d.text((x, y), c, font=f, fill=235); x += f.getlength(c) + sp
    a = np.asarray(im, np.float32) / 255
    cv2.imwrite(f"{cache}/map0.png", (255 - a * 230).astype(np.uint8))
    # accent paint layer for the featured region, half resolution, multiplied over the map
    cm = cv2.resize(col.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(5)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3)); st /= st.std()
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.25 - 0.1, 0, 1)
    am *= 1 - 0.35 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
    shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
    np.save(f"{cache}/yel_a.npy", am.astype(np.float16)); np.save(f"{cache}/yel_s.npy", shade.astype(np.float16))
    return load(cache)


def load(cache):
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3): mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    ya = np.load(f"{cache}/yel_a.npy").astype(np.float32); ys = np.load(f"{cache}/yel_s.npy").astype(np.float32)
    return mips, ya, ys
