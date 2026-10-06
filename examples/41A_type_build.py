# Example build (scrubbed copy for the playbook).
# 41A TYPE. Reference: a B&W kinetic-type 'quality vs quantity' edit (26 s).
# UFCR approach: the type motion and layout kept; copy becomes UFCR > EVERYONE ELSE, PATRIOTS,
# BRING A FRIEND, TUESDAYS 6:30 PM, UFCR.ONLINE; Century Tower clock and UF bikes for the photo shots,
# gator shields for the badge shapes.
# Shows: a small 2D camera/transform system, cached glyph layouts, word stacks, single-frame previews.
# Paths go through HOME and FOOTAGE_ROOT. It needs the project's ref/, work/ and assets/ folders
# to run; read it for method.
#!/usr/bin/env python3
"""Edit 41A: UFCR remake of a black-and-white kinetic-type reference edit.

The reference is ref/ref.mp4 (1440x1080, 30 fps, 793 frames). This script rebuilds every
section with the same layout, motion and timing, with UFCR copy and real Florida / UF imagery,
and copies the reference audio bit for bit.

Usage:
  build.py                      full render to out/UFCR_41A_TYPE.mp4
  build.py --frames 20,100,...  render single frames to work/prev/ (with ref side by side)
"""
# ---- playbook path config: set FOOTAGE_ROOT to the drive that holds UFCR_BACK and the b-roll ----
import os as _os
HOME = _os.path.expanduser("~")
FOOTAGE_ROOT = _os.environ.get("FOOTAGE_ROOT", "/Volumes/FOOTAGE")
# -------------------------------------------------------------------------------------------------

import os, sys, json, math, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

P = f'{HOME}/UFCR_41A_EDIT'
W, H, N, FPS = 1440, 1080, 793, 30
REF_MP4 = f'{P}/ref/ref.mp4'
OUT_MP4 = f'{P}/out/UFCR_41A_TYPE.mp4'
FD = f'{P}/assets/fonts'
SYS = '/System/Library/Fonts'
SUP = '/System/Library/Fonts/Supplemental'
FONTS = {
    'fell':    (f'{FD}/IMFeENrm28P.ttf', 0),
    'fellsc':  (f'{FD}/IMFeENsc28P.ttf', 0),
    'fellit':  (f'{FD}/IMFeENit28P.ttf', 0),
    'hb':      (f'{SYS}/Helvetica.ttc', 1),      # Helvetica Bold
    'h':       (f'{SYS}/Helvetica.ttc', 0),      # Helvetica
    'hnb':     (f'{SYS}/HelveticaNeue.ttc', 1),  # Helvetica Neue Bold
    'hn':      (f'{SYS}/HelveticaNeue.ttc', 0),
    'hnl':     (f'{SYS}/HelveticaNeue.ttc', 7),  # Helvetica Neue Light
    'arialb':  (f'{SUP}/Arial Bold.ttf', 0),
    'arial':   (f'{SUP}/Arial.ttf', 0),
    'impact':  (f'{SUP}/Impact.ttf', 0),
    'dinc':    (f'{SUP}/DIN Condensed Bold.ttf', 0),
    'mono':    (f'{SYS}/Menlo.ttc', 0),
    'georgiai': (f'{SUP}/Georgia Italic.ttf', 0),
    'opensans': (f'{FD}/OpenSans.ttf', 0),
}

with open(f'{P}/work/blurest.json') as fh:
    REF_BLUR = json.load(fh)


def jload(name):
    with open(f'{P}/work/{name}') as fh:
        return json.load(fh)


# ---------------------------------------------------------------- time map
# Output frame -> reference frame. Identity except where a reference hit sat more than one
# frame off the measured audio onset; those hits are moved onto the onset frame.
ANCHORS = [(0, 0), (67, 67), (73, 71), (77, 75), (112, 112), (151, 151), (166, 166), (196, 196),
           (227, 225), (293, 296), (302, 302), (792, 792)]


def REF(f):
    for (o0, r0), (o1, r1) in zip(ANCHORS, ANCHORS[1:]):
        if o0 <= f <= o1:
            return r0 + (f - o0) * (r1 - r0) / (o1 - o0)
    return float(f)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp01(t):
    return max(0.0, min(1.0, t))


def ease_out(t, p=3):
    t = clamp01(t)
    return 1 - (1 - t) ** p


def ease_in(t, p=3):
    t = clamp01(t)
    return t ** p


def ease_io(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def keys(t, kf, ease=None):
    """Piecewise interpolation through [(t, value), ...]; value may be a tuple."""
    if t <= kf[0][0]:
        return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            if ease:
                u = ease(u)
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return kf[-1][1]

SECTIONS = []   # (ref_start, ref_end_exclusive, fn)


def section(r0, r1):
    def deco(fn):
        SECTIONS.append((r0, r1, fn))
        return fn
    return deco


FONTS.update({
    'hnc':  (f'{SYS}/HelveticaNeue.ttc', 4),   # Condensed Bold
    'hncb': (f'{SYS}/HelveticaNeue.ttc', 9),   # Condensed Black
    'hnm':  (f'{SYS}/HelveticaNeue.ttc', 10),  # Medium
    'hnbi': (f'{SYS}/HelveticaNeue.ttc', 3),   # Bold Italic
    'hnli': (f'{SYS}/HelveticaNeue.ttc', 8),   # Light Italic
    'hbo':  (f'{SYS}/Helvetica.ttc', 3),       # Bold Oblique
})


# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=64)
def font(name, size):
    spec = FONTS[name]
    F = ImageFont.truetype(spec[0], int(round(size)), index=spec[1])
    if len(spec) > 2:
        F.set_variation_by_axes([spec[2]])
    return F


@functools.lru_cache(maxsize=1024)
def text(s, fname, size, track=0.0, grow=0, ss=2):
    """Alpha mask (float32, 0..1) of a string cropped to its ink box (+2 px pad).

    track: extra letter spacing in px; grow: dilate px (to embolden)."""
    F = font(fname, size * ss)
    if track == 0:
        l, t, r, b = F.getbbox(s)
        im = Image.new('L', (r - l + 8 * ss, b - t + 8 * ss), 0)
        ImageDraw.Draw(im).text((4 * ss - l, 4 * ss - t), s, font=F, fill=255)
    else:
        adv = [F.getlength(c) for c in s]
        tot = int(sum(adv) + track * ss * (len(s) - 1)) + 16 * ss
        asc, desc = F.getmetrics()
        im = Image.new('L', (tot, asc + desc + 8 * ss), 0)
        d = ImageDraw.Draw(im)
        x = 4 * ss
        for c, a in zip(s, adv):
            d.text((x, 4 * ss), c, font=F, fill=255)
            x += a + track * ss
    a = np.asarray(im, np.float32) / 255.0
    if ss != 1:
        a = cv2.resize(a, (max(1, a.shape[1] // ss), max(1, a.shape[0] // ss)), interpolation=cv2.INTER_AREA)
    if grow:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))
        a = cv2.dilate(a, k)
    ys, xs = np.nonzero(a > 0.02)
    if len(xs) == 0:
        return np.zeros((2, 2), np.float32)
    a = a[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
    return np.ascontiguousarray(a)


def lines(strs, fname, size, lead, align='l', track=0.0, grow=0):
    """Stack several text lines (ink boxes) with baseline-ish spacing `lead` px."""
    ms = [text(s, fname, size, track, grow) for s in strs]
    w = max(m.shape[1] for m in ms)
    hgt = int(lead * (len(ms) - 1) + ms[-1].shape[0] + 4)
    out = np.zeros((hgt, w), np.float32)
    for i, m in enumerate(ms):
        y = int(i * lead)
        x = 0 if align == 'l' else (w - m.shape[1]) // 2 if align == 'c' else w - m.shape[1]
        hh = min(m.shape[0], hgt - y)
        out[y:y + hh, x:x + m.shape[1]] = np.maximum(out[y:y + hh, x:x + m.shape[1]], m[:hh])
    return out


# ---------------------------------------------------------------- compositing
ANCH = {'c': (0.5, 0.5), 'l': (0.0, 0.5), 'r': (1.0, 0.5), 't': (0.5, 0.0), 'b': (0.5, 1.0),
        'lt': (0.0, 0.0), 'rt': (1.0, 0.0), 'lb': (0.0, 1.0), 'rb': (1.0, 1.0)}


def affine(x, y, w, h, anchor='c', s=1.0, rot=0.0, sx=None, sy=None):
    """3x3 matrix taking a w x h source to the screen: anchor point -> (x, y)."""
    ax, ay = ANCH[anchor] if isinstance(anchor, str) else anchor
    sx = s if sx is None else sx
    sy = s if sy is None else sy
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    Tm = np.array([[1, 0, -ax * w], [0, 1, -ay * h], [0, 0, 1]], np.float64)
    S = np.diag([sx, sy, 1.0])
    Rm = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]], np.float64)
    T2 = np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)
    return T2 @ Rm @ S @ Tm


def cam_m(s=1.0, tx=0.0, ty=0.0, cx=W / 2, cy=H / 2, rot=0.0):
    """Camera: zoom s about (cx, cy), then shift by (tx, ty)."""
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    return np.array([[s * ca, -s * sa, cx - s * (ca * cx - sa * cy) + tx],
                     [s * sa, s * ca, cy - s * (sa * cx + ca * cy) + ty],
                     [0, 0, 1]], np.float64)


def put(C, src, M, val=1.0, op=1.0, blur=0.0, mblur=None):
    """Composite src (alpha HxW, or RGBA HxWx4 float) onto canvas C (HxWx3 float) via 3x3 M.

    val: ink colour (gray float or RGB tuple) for alpha sources. blur: gaussian sigma applied
    to the warped layer. mblur: (dx, dy) motion-blur vector in px."""
    if op <= 0.002:
        return
    h, w = src.shape[:2]
    Hc, Wc = C.shape[:2]
    pts = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
    pad = int(3 * blur + 2 + (abs(mblur[0]) + abs(mblur[1]) if mblur else 0))
    X0 = max(0, int(math.floor(pts[0].min())))
    Y0 = max(0, int(math.floor(pts[1].min())))
    X1 = min(Wc, int(math.ceil(pts[0].max())))
    Y1 = min(Hc, int(math.ceil(pts[1].max())))
    if X1 <= X0 - pad or Y1 <= Y0 - pad or X0 >= Wc + pad or Y0 >= Hc + pad:
        return
    # warp only the visible region plus a margin for blur
    x0, y0 = max(-pad, X0 - pad), max(-pad, Y0 - pad)
    x1, y1 = min(Wc + pad, X1 + pad), min(Hc + pad, Y1 + pad)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(Wc, x1), min(Hc, y1)
    if X1 <= X0 or Y1 <= Y0:
        return
    M2 = M.copy()
    M2[0, 2] -= x0
    M2[1, 2] -= y0
    ww, hh = x1 - x0, y1 - y0
    lay = cv2.warpAffine(src, M2[:2], (ww, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if blur > 0.3:
        lay = cv2.GaussianBlur(lay, (0, 0), blur)
    if mblur and (abs(mblur[0]) + abs(mblur[1])) > 1.5:
        lay = motion_blur(lay, mblur)
    lay = lay[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    roi = C[Y0:Y1, X0:X1]
    if src.ndim == 2:
        a = lay * op
        col = np.asarray(val, np.float32).reshape(1, 1, -1)
        roi *= (1 - a)[..., None]
        roi += a[..., None] * col
    else:
        a = lay[..., 3] * op
        roi *= (1 - a)[..., None]
        roi += lay[..., :3] * a[..., None]


def motion_blur(img, v):
    dx, dy = v
    L = int(max(abs(dx), abs(dy))) | 1
    k = np.zeros((L, L), np.float32)
    c = L // 2
    for i in range(L):
        t = i / (L - 1) - 0.5 if L > 1 else 0
        k[int(round(c + t * dy * (L - 1) / max(1e-6, max(abs(dx), abs(dy))))),
          int(round(c + t * dx * (L - 1) / max(1e-6, max(abs(dx), abs(dy)))))] = 1
    k /= k.sum()
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_CONSTANT)


def rect(C, x0, y0, x1, y1, val=1.0, op=1.0, M=None, blur=0.0):
    """Filled rectangle in layout coords (transformed by M if given)."""
    w, h = max(1, int(round(x1 - x0))), max(1, int(round(y1 - y0)))
    src = np.ones((h, w), np.float32)
    Mx = affine(x0, y0, w, h, 'lt')
    if M is not None:
        Mx = M @ Mx
    put(C, src, Mx, val, op, blur)


def place(C, src, x, y, anchor='c', s=1.0, rot=0.0, val=1.0, op=1.0, cam=None, blur=0.0, mblur=None, sx=None, sy=None):
    M = affine(x, y, src.shape[1], src.shape[0], anchor, s, rot, sx, sy)
    if cam is not None:
        M = cam @ M
    put(C, src, M, val, op, blur, mblur)


# ---------------------------------------------------------------- background
class Grunge:
    """Dark grainy paper: cloudy blotches that drift frame to frame, fine grain, dust specks."""

    def __init__(self, K=10, seed=41):
        rng = np.random.default_rng(seed)
        self.F = []
        for _ in range(K):
            a = cv2.GaussianBlur(rng.normal(0, 1, (270, 360)).astype(np.float32), (0, 0), 22)
            b = cv2.GaussianBlur(rng.normal(0, 1, (270, 360)).astype(np.float32), (0, 0), 6)
            sp = (rng.random((270, 360)) > 0.996).astype(np.float32)
            sp = cv2.GaussianBlur(sp, (0, 0), 1.2) * 6
            m = cv2.GaussianBlur(rng.normal(0, 1, (270, 360)).astype(np.float32), (0, 0), 30)
            m = np.clip(m / (m.std() + 1e-6), 0, None)   # where the speckle clouds live
            x = a / (a.std() + 1e-6) * 0.6 + b / (b.std() + 1e-6) * 0.35 + sp * m
            self.F.append(x.astype(np.float32))
        self.K = K
        self.grain = [rng.normal(0, 1, (H, W)).astype(np.float32) for _ in range(4)]

    def __call__(self, f):
        k = f / 9.0
        i = int(k) % self.K
        u = k - int(k)
        n = (1 - u) * self.F[i] + u * self.F[(i + 1) % self.K]
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
        g = 0.092 + 0.020 * n + 0.010 * self.grain[f % 4]
        g = np.clip(g, 0.035, 0.32)
        rng = np.random.default_rng(1000 + f)
        for _ in range(rng.poisson(0.5)):
            x, y = rng.integers(20, W - 20), rng.integers(20, H - 20)
            r = rng.uniform(1.5, 4.5)
            cv2.ellipse(g, (int(x), int(y)), (int(r), max(1, int(r * rng.uniform(0.5, 1)))),
                        float(rng.uniform(0, 180)), 0, 360, float(rng.uniform(0.6, 0.95)), -1, cv2.LINE_AA)
        return np.repeat(g[..., None], 3, axis=2)


GR = None


def dark(f):
    global GR
    if GR is None:
        GR = Grunge()
    return GR(f)


def white():
    return np.ones((H, W, 3), np.float32)


def gblur(C, s):
    return cv2.GaussianBlur(C, (0, 0), s) if s > 0.35 else C


def ref_blur(f):
    """Extra blur sigma of the reference at the mapped frame (its sharp baseline is ~1.6)."""
    b = REF_BLUR[int(round(min(N - 1, REF(f))))]
    return math.sqrt(max(0.0, b * b - 1.7 * 1.7))


# ---------------------------------------------------------------- measured reference tracks
class Track:
    """Per-frame centre of a reference element (template-matched), gaps filled linearly,
    ends extrapolated from the last few good frames."""

    def __init__(self, d, minscore=0.8, fit=6):
        pts = sorted((int(k), v['cx'], v['cy']) for k, v in d.items() if v['score'] >= minscore)
        self.f = np.array([p[0] for p in pts], float)
        self.x = np.array([p[1] for p in pts], float)
        self.y = np.array([p[2] for p in pts], float)
        self.fit = fit

    def __call__(self, f):
        F, X, Y = self.f, self.x, self.y
        if F[0] <= f <= F[-1]:
            return float(np.interp(f, F, X)), float(np.interp(f, F, Y))
        k = self.fit
        if f < F[0]:
            a, b = slice(0, k), 0
        else:
            a, b = slice(-k, None), -1
        px = np.polyfit(F[a], X[a], 1)
        py = np.polyfit(F[a], Y[a], 1)
        return float(X[b] + px[0] * (f - F[b])), float(Y[b] + py[0] * (f - F[b]))


@functools.lru_cache(maxsize=None)
def tracks(name, minscore=0.8):
    d = jload(name)
    return {k: Track(v, minscore) for k, v in d.items()}


def size_for(ref_s, fname, ref_w):
    """Font size at which ref_s renders ref_w px wide (calibrates our face to the reference)."""
    m = text(ref_s, fname, 100)
    return 100.0 * ref_w / (m.shape[1] - 4)


# ---------------------------------------------------------------- drawn marks
def rough_edge(a, amt=0.35, scale=2.0, seed=0):
    """Ink-press roughness: perturb a soft mask's threshold with fine noise."""
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.normal(0, 1, a.shape).astype(np.float32), (0, 0), scale)
    n /= n.std() + 1e-6
    b = cv2.GaussianBlur(a, (0, 0), 1.2)
    return np.clip((b - 0.5 + amt * 0.25 * n) * 6 + 0.5, 0, 1).astype(np.float32)


@functools.lru_cache(maxsize=None)
def eye_icon():
    """Brush-drawn eye (white ink on transparent), ~257 x 127 px like the reference's."""
    S = 4
    w, h = 262 * S, 132 * S
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.53, h * 0.5
    top = [(w * 0.03 + i / 40 * w * 0.94, cy - math.sin(math.pi * i / 40) ** 0.8 * h * 0.47 + (i < 6) * (6 - i) * 4 * S) for i in range(41)]
    bot = [(w * 0.97 - i / 40 * w * 0.94, cy + math.sin(math.pi * i / 40) ** 0.9 * h * 0.40) for i in range(41)]
    d.polygon(top + bot, fill=255)
    inner_t = [(w * 0.13 + i / 40 * w * 0.76, cy - math.sin(math.pi * i / 40) ** 0.9 * h * 0.30) for i in range(41)]
    inner_b = [(w * 0.89 - i / 40 * w * 0.76, cy + math.sin(math.pi * i / 40) * h * 0.25) for i in range(41)]
    d.polygon(inner_t + inner_b, fill=0)
    r = h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    r2 = h * 0.22
    d.ellipse([cx - r2, cy - r2 * 0.95, cx + r2, cy + r2 * 0.95], fill=0)
    r3 = h * 0.10
    d.ellipse([cx - r3 - h * 0.02, cy - r3 - h * 0.05, cx + r3 - h * 0.02, cy + r3 - h * 0.05], fill=255)
    a = np.asarray(im, np.float32) / 255
    a = cv2.resize(a, (w // S, h // S), interpolation=cv2.INTER_AREA)
    return rough_edge(a, 0.9, 1.5, seed=3)


@functools.lru_cache(maxsize=None)
def chevron(w=47, h=41, th=9.5):
    """A '>' chevron like the reference's flipping symbol (points right at rot 0)."""
    S = 4
    im = Image.new('L', (w * S + 8 * S, h * S + 8 * S), 0)
    d = ImageDraw.Draw(im)
    o = 4 * S
    d.line([(o + 2 * S, o + 2 * S), (o + w * S - 3 * S, o + h * S / 2), (o + 2 * S, o + h * S - 2 * S)],
           fill=255, width=int(th * S), joint='curve')
    a = np.asarray(im, np.float32) / 255
    a = cv2.resize(a, (im.width // S, im.height // S), interpolation=cv2.INTER_AREA)
    return rough_edge(a, 0.6, 1.0, seed=5)


# ================================================================ S1-S3: opening (ref 0-111)
COPY = {
    'micro_l': 'This is not just a club, is it?',
    'micro_r': 'join us if you think it is.',
    'top_l': 'UFCR', 'top_r': 'EVERYONE ELSE',
    'flash': 'FLASH WARNING',
    'not': 'Not a club',
    'title': 'PATRIOTS',
    'sub': ["IS THIS REALLY", "UF'S BEST CLUB?"],
}
SZ = {}


def sizes():
    if not SZ:
        SZ['micro'] = size_for('This is not the same is it?', 'fell', 288)
        SZ['top'] = size_for('QUALITY', 'fell', 212)
        SZ['flash'] = size_for('FLASH WARNING', 'fell', 696)
        SZ['not'] = size_for('Not Guilty', 'fell', 268)
        SZ['sub'] = size_for('QUALITY OVER QUANTITY?', 'hb', 788)
    return SZ


def top_line():
    """'UFCR <sym> EVERYONE ELSE': returns (left mask, right mask, gap) in the reference's type."""
    z = sizes()['top']
    return text(COPY['top_l'], 'fell', z), text(COPY['top_r'], 'fell', z)


def draw_top_line(C, r, val=1.0, op=1.0, blur=0.0):
    T = tracks('track_s1.json')
    qx, qy = T['quality'](r)
    L, Rm = top_line()
    sym = chevron()
    g1, g2, ws = 27, 39, 47
    tot = L.shape[1] + g1 + ws + g2 + Rm.shape[1]
    cx = qx + 181          # the reference line's centre sits 181 px right of QUALITY's centre
    x0 = cx - tot / 2
    y = qy
    place(C, L, x0, y, 'l', val=val, op=op, blur=blur)
    sx = x0 + L.shape[1] + g1 + ws / 2
    ang = 145 - 9.62 * (r - 5)
    place(C, sym, sx, y - 5, 'c', rot=-ang, val=val, op=op, blur=blur)
    place(C, Rm, x0 + L.shape[1] + g1 + ws + g2, y, 'l', val=val, op=op, blur=blur)


def title_layout():
    """Final PATRIOTS letters: list of (char, cx, cy, size, rot, grow) around the title centre (0, 0).
    Mixed sizes and baselines like the reference's jumbled title, kept readable."""
    spec = [('P', 1.00, -10, -4), ('A', 0.78, 30, 3), ('T', 1.18, -45, 0), ('R', 0.86, 25, -3),
            ('I', 1.00, 10, 2), ('O', 0.80, 42, 0), ('T', 1.12, -35, -3), ('S', 0.92, 25, 4)]
    base = 262
    out = []
    widths = []
    for ch, k, dy, rot in spec:
        m = big_letter(ch, base * k)
        widths.append(m.shape[1])
    gap = -20
    total = sum(widths) + gap * (len(spec) - 1)
    x = -total / 2
    for (ch, k, dy, rot), w in zip(spec, widths):
        out.append((ch, x + w / 2, dy, base * k, rot))
        x += w + gap
    return out


@functools.lru_cache(maxsize=None)
def big_letter(ch, size):
    m = text(ch, 'fell', size, grow=int(size / 55))
    return rough_edge(m, 0.8, 1.6, seed=ord(ch))


# letters scattered around "Not a club" before they assemble (ref frames 61-74)
RING = [  # char index in PATRIOTS, appear frame, (x, y) at appear, (x, y) at 74, rot0, rot74, size
    (0, 63, (388, 381), (372, 388), -8, 4, 120),     # P  (where the reference's G sits; popped on the 2.12 s onset)
    (1, 63, (441, 812), (510, 722), -60, -48, 116),  # A  (the reference's rotated u)
    (2, 69, (757, 382), (752, 392), -10, -18, 124),  # T
    (3, 72, (795, 322), (800, 318), 18, 26, 118),    # R
    (4, 69, (817, 833), (759, 796), 2, 0, 120),      # I
    (5, 72, (575, 300), (585, 292), -14, -6, 104),   # O
    (6, 72, (985, 430), (990, 425), 12, 20, 116),    # T
    (7, 72, (1095, 735), (1095, 735), 32, 26, 116),  # S  (the reference's Y)
]


def title_centre(r):
    """Title group centre: measured drift of the reference title (settles down 86-99)."""
    T = tracks('track_s3.json')['guilty']
    return T(min(r, 106))


def s_open(f, r):
    z = sizes()
    C = dark(f)
    T = tracks('track_s1.json')
    op_in = keys(r, [(0, 0.0), (1, 0.35), (2, 0.55), (3, 0.7), (4, 0.82), (5, 0.92), (6, 1.0)])
    stageB = r >= 75
    if not stageB:
        # corner micro text
        ml = text(COPY['micro_l'], 'fell', z['micro'])
        mr = text(COPY['micro_r'], 'fell', z['micro'])
        x, y = T['micro_l'](r)
        place(C, ml, x - 144, y, 'l', op=op_in)          # the reference's left line starts 144 px left of its centre
        x, y = T['micro_r'](r)
        place(C, mr, x + 123, y, 'r', op=op_in)          # and the right line ends 123 px right of its centre
        draw_top_line(C, r, op=op_in)
        # FLASH WARNING with the eye (fades and blurs away 28-33)
        if r < 34:
            fo = keys(r, [(27.5, 1.0), (29, 0.75), (30, 0.6), (31, 0.42), (32, 0.25), (33, 0.08), (34, 0.0)])
            fb = keys(r, [(27.5, 0.0), (29, 2.5), (30, 4.5), (31, 6.5), (32, 8.5), (33, 10.0)])
            fx, fy = T['flash'](min(r, 30))
            ex, ey = T['eye'](min(r, 30))
            if r > 30:
                fy -= (r - 30) * 2.0
                ey -= (r - 30) * 2.0
            place(C, text(COPY['flash'], 'fell', z['flash']), fx, fy, 'c', op=op_in * fo, blur=fb)
            place(C, eye_icon(), ex, ey, 'c', op=op_in * fo, blur=fb * 0.6)
        nx, ny = T['notg'](min(r, 66))
        if r > 66:
            ny -= (r - 66) * 7.7
        place(C, text(COPY['not'], 'fell', z['not']), nx, ny, 'c', op=op_in)
        # PATRIOTS letters appearing around it
        for idx, fa, p0, p1, r0, r1, sz in RING:
            if r < fa:
                continue
            u = clamp01((r - fa) / max(1, 74 - fa))
            x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
            ch = COPY['title'][idx]
            place(C, big_letter(ch, sz * 1.45), x, y, 'c', rot=lerp(r0, r1, u))
    else:
        # zoomed stage: letters fly into the PATRIOTS layout
        tcx, tcy = title_centre(r)
        lay = title_layout()
        for (idx, fa, p0, p1, r0, r1, sz), (ch, lx, ly, lsz, lrot) in zip(RING, lay):
            sx_, sy_ = 750 + (p1[0] - 750) * 1.45, 560 + (p1[1] - 560) * 1.45
            u = ease_out((r - 75) / 12.0, 2.2)
            wob = (1 - ease_out((r - 75) / 22.0, 2)) * math.sin((r - 75) * 0.45 + idx) * 6
            x = lerp(sx_, tcx + lx, u)
            y = lerp(sy_, tcy + ly, u)
            sz2 = lerp(sz * 1.45 * 2.3, lsz, u)
            rot = lerp(r1 * 1.1, lrot, ease_out((r - 75) / 16.0, 2)) + wob
            place(C, big_letter(ch, sz2), x, y, 'c', rot=rot)
        # subtitle
        S = tracks('track_s3.json')['sub']
        sx, sy = S(r)
        so = keys(r, [(76, 0.0), (78, 0.6), (80, 1.0)])
        sub = lines(COPY['sub'], 'hb', z['sub'], z['sub'] * 1.08)
        place(C, sub, sx - 392, sy, 'l', op=so)          # left edge 392 px left of the measured centre
    # zoom-out blur exit 106-111 (scale measured on the reference title)
    if r > 105:
        k = keys(r, [(105, 1.0), (106, 0.98), (108, 0.96), (109, 0.92), (110, 0.90), (112, 0.88)])
        M = cam_m(k, 0, 0, 714, 600)
        C = cv2.warpAffine(C, M[:2], (W, H), borderMode=cv2.BORDER_REFLECT)
    inv = 67 <= r < 71
    opt = dict(invert=inv)
    if 59 <= r < 67:
        # the reference's blur hit sat 2 frames ahead of the onset at 2.12 s; moved onto it
        opt['blur'] = keys(r, [(62.4, 0.0), (63, 11.6), (64, 9.5), (65, 4.7), (66, 1.7), (66.9, 0.0)])
    return C, opt


# ================================================================ photo assets (real imagery, B&W treated)
AS = f'{P}/assets'
LOGO = f'{FOOTAGE_ROOT}/Editor/UFCR_BACK/assets/logo/ufcr_shield_real.png'


def contrast(g, lo=2, hi=98, k=8.0, mid=0.5):
    """Normalise to percentiles then push through a steep curve: the reference's hard B&W look."""
    a, b = np.percentile(g, lo), np.percentile(g, hi)
    x = np.clip((g - a) / max(1e-6, b - a), 0, 1)
    return (1 / (1 + np.exp(-k * (x - mid)))).astype(np.float32)


def rgba(gray, alpha):
    return np.dstack([gray, gray, gray, alpha]).astype(np.float32)


def circle_mask(n, r, soft=1.5):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - (n - 1) / 2, yy - (n - 1) / 2)
    return np.clip((r - d) / soft + 0.5, 0, 1).astype(np.float32)


@functools.lru_cache(maxsize=None)
def asset_clock():
    """Tower clock dial (CC0 photo), rectified to a circle, hard B&W, with a white bezel ring."""
    im = cv2.imread(f'{AS}/commons/tower_clock.jpg', 0).astype(np.float32) / 255
    n, R0 = 1000, 470
    cx, cy, rx, ry = 1000, 1250, 617, 567
    M = np.array([[R0 / rx, 0, n / 2 - cx * R0 / rx], [0, R0 / ry, n / 2 - cy * R0 / ry]], np.float32)
    g = cv2.warpAffine(im, M, (n, n), flags=cv2.INTER_CUBIC, borderValue=0)
    g = contrast(g, 3, 97, 9.0, 0.45)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2)
    ring = ((d > R0 + 6) & (d < R0 + 24)).astype(np.float32)
    ticks = (np.cos(np.arctan2(yy - n / 2, xx - n / 2) * 60) > 0.6) & (d > R0 + 10) & (d < R0 + 20)
    g = np.where(d > R0 + 2, 0.02, g)
    g = np.maximum(g, ring)
    g = np.where(ticks, 0.0, g)
    a = circle_mask(n, R0 + 30)
    return rgba(cv2.GaussianBlur(g, (0, 0), 0.7), a)


@functools.lru_cache(maxsize=None)
def asset_bike():
    """CC0 side-view campus bike, cut out (BiRefNet mask), white line-art treatment."""
    im = cv2.imread(f'{AS}/prep/bike_side.png', 0).astype(np.float32) / 255
    m = cv2.imread(f'{AS}/prep/bike_side_mask.png', 0).astype(np.float32) / 255
    ys, xs = np.nonzero(m > 0.3)
    y0, y1, x0, x1 = ys.min() - 4, ys.max() + 4, xs.min() - 4, xs.max() + 4
    im, m = im[y0:y1, x0:x1], m[y0:y1, x0:x1]
    lum = contrast(im, 5, 99, 7.0, 0.55)
    e = cv2.Canny((im * 255).astype(np.uint8), 40, 110).astype(np.float32) / 255
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)), (0, 0), 0.6)
    g = np.clip(np.maximum(lum, e * 0.95), 0, 1)
    return rgba(g, np.clip(m * 1.2, 0, 1))


@functools.lru_cache(maxsize=None)
def asset_orange():
    """Sliced orange from the USDA Pomological Watercolor (public domain), B&W, round."""
    im = cv2.imread(f'{HOME}/UFCR_Q26_JOIN_FL/assets/orange_pom6318.jpg', 0).astype(np.float32) / 255
    cx, cy, r = 1332, 2588, 660
    c = im[cy - r:cy + r, cx - r:cx + r]
    c = cv2.resize(c, (800, 800), interpolation=cv2.INTER_AREA)
    g = contrast(c, 1, 99.5, 6.0, 0.30)
    g = 1 - (1 - g) * 0.55
    a = circle_mask(800, 392, 2.0)
    yy, xx = np.mgrid[0:800, 0:800].astype(np.float32)
    d = np.hypot(xx - 399.5, yy - 399.5)
    g = np.where(d > 382, 0.0, g)      # thin black outline like the reference's disc
    return rgba(g, a)


@functools.lru_cache(maxsize=None)
def asset_train():
    """Miami Metrorail side view (Florida stock clip, 4.5 s), hard B&W like the reference's train:
    white body, black windows, black underside."""
    im = cv2.imread(f'{AS}/frames/tram_4p5.png').astype(np.float32) / 255
    c = im[1122:1334, 250:3460]
    v = c.max(axis=2)
    g = contrast(v, 3, 97, 16.0, 0.56)
    rows = np.arange(c.shape[0])[:, None]
    under = rows > 146
    g = np.where(under, (g > 0.93).astype(np.float32) * 0.85, g)
    g[:4] = 0
    return np.ascontiguousarray(g)


@functools.lru_cache(maxsize=None)
def asset_skyline():
    """Century Tower at dusk (UF b-roll): faint grey city layer behind the train."""
    im = cv2.imread(f'{AS}/frames/ct_dusk_12p6.png', 0).astype(np.float32) / 255
    g = 1 - contrast(im, 1, 99, 5.0, 0.5)          # silhouettes light on a dark sky, like the reference's city
    fade = np.clip((np.arange(g.shape[0]) / g.shape[0] - 0.12) / 0.3, 0, 1)[:, None]
    return (g * fade).astype(np.float32)


@functools.lru_cache(maxsize=None)
def asset_shield(px):
    """Gator shield (true colours) as RGBA float, fitted to px tall."""
    im = cv2.imread(LOGO, cv2.IMREAD_UNCHANGED)
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    s = px / im.shape[0]
    im = cv2.resize(im, (max(1, int(im.shape[1] * s)), int(px)), interpolation=cv2.INTER_AREA)
    im[..., :3] = im[..., :3] * (im[..., 3:4] > 0) + 0
    return im


# ================================================================ S4: band collage (ref 112-151)
COPY.update({
    'last_clock': 'Last seen: Tuesday 6:30',   # the clock is a generic tower clock, so no place name under it
    'last_bike': 'Last seen: Turlington',
    'scroll': ['the next meeting', 'is on tuesday at', 'the next meeting', 'is on tuesday', 'next meeting',
               'tuesday at 6:30', 'is on tuesday at'],
    'newq': ['New', 'members?'],
})
PANEL_L = {144: 1416, 145: 1368, 146: 1294, 147: 1196, 148: 1060, 149: 880, 150: 613, 151: -39, 152: -395,
           153: -598, 154: -746, 155: -864, 156: -960, 157: -1041, 158: -1108, 159: -1168, 160: -1218,
           161: -1261, 162: -1299, 163: -1331, 164: -1358, 165: -1382, 166: -1401}


def panel_left(r):
    ks = sorted(PANEL_L)
    if r <= ks[0]:
        return 1440.0 + (ks[0] - r) * 30
    if r >= ks[-1]:
        return -1440.0
    return float(np.interp(r, ks, [PANEL_L[k] for k in ks]))


def pan_s4(r):
    T = tracks('track_s4.json', 0.6)['clock']
    return T(max(114, r))[0] - 1150


def callout(C, text_s, nchars, tx, ty, pts, op=1.0, size=26, cam=None, lw=2):
    """'Last seen:' callout: mono text typed on, with a thin elbow line."""
    if nchars > 0:
        m = text(text_s[:int(nchars)], 'mono', size)
        place(C, m, tx, ty, 'lb', op=op, cam=cam)
    p = np.array(pts, np.float64)
    if cam is not None:
        p = (cam @ np.vstack([p.T, np.ones(len(p))]))[:2].T
    lay = np.zeros((H, W), np.float32)
    cv2.polylines(lay, [np.round(p * 4).astype(np.int32)], False, 1.0, max(1, int(round(lw * (cam[0, 0] if cam is not None else 1)))), cv2.LINE_AA, shift=2)
    C += (1 - C) * (lay * op)[..., None]


@functools.lru_cache(maxsize=None)
def grunge_block_mask(w=460, h=440, edge=330, seed=7):
    """Black block with a torn, splattered right edge (layout px)."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n1 = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 18)
    n2 = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 3)
    n1 /= n1.std()
    n2 /= n2.std()
    d = (edge + n1 * 34 + n2 * 10) - xx
    m = np.clip(d / 3 + 0.5, 0, 1)
    sp = (rng.random((h, w)) > 0.985) & (xx > edge - 40) & (xx < edge + 110)
    sp = cv2.dilate(sp.astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = np.maximum(m, sp * (rng.random((h, w)) > 0.3))
    return np.clip(cv2.GaussianBlur(m, (0, 0), 0.8), 0, 1)


@functools.lru_cache(maxsize=None)
def scroll_glyphs():
    """Letters of the scrolling lines, each its own particle: (mask, x, y, t_detach, vx, vy, vr)."""
    rng = np.random.default_rng(11)
    out = []
    ys = [342, 396, 505, 572, 598, 641, 668, 730]
    xs0 = [-30, -18, 22, -60, -10, -40, -20, -52]
    for li, (y, x0) in enumerate(zip(ys, xs0)):
        s = COPY['scroll'][li % len(COPY['scroll'])]
        F = font('hb', 60)
        x = x0
        for ch in s:
            adv = F.getlength(ch)
            if ch != ' ':
                m = text(ch, 'hb', 60)
                td = 123 + rng.uniform(0, 1) ** 0.8 * 32 + (li % 3) * 2
                out.append((m, x + adv / 2, y, td, rng.uniform(-1.5, 5.5), rng.uniform(-3.5, 2.5), rng.uniform(-14, 14)))
            x += adv
    return out


def s_band(f, r):
    C = dark(f)
    pan = pan_s4(r)
    cam = cam_m(1.0, pan, 0)
    # clock (true photo, hard B&W)
    clk = asset_clock()
    place(C, clk, 1292, 560, 'c', s=880 / clk.shape[0], cam=cam)
    # bike + callouts (outside the band)
    bk = asset_bike()
    place(C, bk, -40, 828, 'lt', s=530 / bk.shape[1], cam=cam)
    nc = 11 + max(0, (r - 124.5) * 1.05)
    callout(C, COPY['last_clock'], min(len(COPY['last_clock']), nc), 529, 160,
            [(506, 170), (871, 170), (926, 215)], cam=cam)
    nb = 11 + max(0, (r - 121.5) * 1.1)
    callout(C, COPY['last_bike'], min(len(COPY['last_bike']), nb), 446, 855,
            [(801, 865), (436, 865), (396, 910)], cam=cam)
    # the band: a white strip in difference mode (inverts the clock and the dark paper under it)
    y0, y1 = 330, 750
    C[y0:y1] = 1.0 - C[y0:y1]
    # black torn block with breaking-apart lines of text
    bm = grunge_block_mask()
    blk = np.zeros((H, W, 3), np.float32)
    place(blk, bm, -10, 330, 'lt', cam=cam)
    a = blk[..., 0]
    lay = np.zeros((H, W, 3), np.float32)
    for m, gx, gy, td, vx, vy, vr in scroll_glyphs():
        t = max(0.0, r - td)
        x = gx + vx * t + 0.04 * t * t * vx
        y = gy + vy * t + 0.10 * t * t
        place(lay, m, x, y, 'c', rot=vr * t, cam=cam)
    C *= (1 - a)[..., None]
    C += lay * a[..., None]
    C[y0:y1] = np.clip(C[y0:y1], 0, 1)
    # small PATRIOTS title (black on the band)
    tcx, tcy = 645, 550
    for ch, lx, ly, lsz, lrot in title_layout():
        place(C, big_letter(ch, lsz), tcx + lx * 0.365, tcy + ly * 0.365, 'c', s=0.365, rot=lrot, val=0.0, cam=cam)
    z = sizes()
    sub = lines(COPY['sub'], 'hb', z['sub'], z['sub'] * 1.08)
    place(C, sub, 465, 667, 'l', s=0.40, val=0.0, cam=cam)
    # pan motion blur as the white panel arrives
    if r > 145:
        v = pan_s4(r + 0.5) - pan_s4(r - 0.5)
        if abs(v) > 3:
            C = motion_blur(C, (v * 2.6, 0))
    # white panel with "New members?"
    L = panel_left(r)
    if L < W:
        vL = panel_left(r + 0.5) - panel_left(r - 0.5)
        pnl = np.zeros((H, W, 3), np.float32)
        pa = np.zeros((H, W), np.float32)
        x0 = int(max(0, round(L)))
        pa[:, x0:] = 1.0
        C = C * (1 - pa[..., None]) + pa[..., None]
        nq = lines(COPY['newq'], 'hb', 52, 52)
        place(C, nq, L + 475, 495, 'lt', val=0.0)
    return C, {}


section(112, 151)(s_band)


# ================================================================ S5-S6: orange slice on the train, shield badges (ref 151-224)
COPY.update({
    'last_l': 'Last seen: the Swamp',
    'last_r': 'Last seen: Reitz Union',
    'city': 'This is not the same campus.. definitely',
    'bar': 'UFCR',
})
BADGES = [  # layout x, y (frame-205 screen), radius, rise offset, rise lag
    (240, 530, 140, 190, 0.0),
    (1106, 476, 132, 400, 2.0),
    (566, 800, 130, 300, 1.0),
]
BG_BADGES = [(940, 870, 100), (80, 920, 90)]


def disc_at(r):
    d = jload('disc.json')
    ks = sorted(int(k) for k in d if int(k) >= 155 and int(k) != 166 and int(k) != 167 and int(k) != 168)
    ks = [k for k in ks if not (k < 167 and k > 165)]
    if r < 155:
        cx = d['155']['cx'] + (155 - r) * 36
        return cx, 541.0, 686.0
    if r <= 165.99:
        k0 = [k for k in ks if k <= 165]
        return (float(np.interp(r, k0, [d[str(k)]['cx'] for k in k0])), 541.0,
                686.0)
    k1 = [k for k in ks if k >= 169]
    if r < 169:   # the zoom-out cut at 166: the reference's disc is ~333 px at 167
        return 795 - (r - 166) * 9, 541.0, 318 + (r - 166) * 27
    return (float(np.interp(r, k1, [d[str(k)]['cx'] for k in k1])),
            float(np.interp(r, k1, [d[str(k)]['cy'] for k in k1])),
            float(np.interp(r, k1, [d[str(k)]['d'] for k in k1])))


def cam_train(r):
    cx, cy, dd = disc_at(r)
    k = dd / 294.0
    return np.array([[k, 0, cx - k * 720], [0, k, cy - k * 541], [0, 0, 1]], np.float64), k


@functools.lru_cache(maxsize=None)
def badge(rad):
    """Black disc, white ring, gator shield (true colours) inside: replaces the reference's badges."""
    n = int(rad * 2 + 8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.hypot(xx - n / 2, yy - n / 2)
    a = np.clip(rad - d + 0.5, 0, 1)
    ring = np.clip(rad - d + 0.5, 0, 1) * np.clip(d - rad * 0.90 + 0.5, 0, 1)
    img = np.zeros((n, n, 4), np.float32)
    img[..., :3] = ring[..., None] * 0.97 + (1 - ring[..., None]) * 0.02
    img[..., 3] = a
    sh = asset_shield(int(rad * 1.18))
    sy, sx = sh.shape[:2]
    y0, x0 = (n - sy) // 2, (n - sx) // 2
    al = sh[..., 3:4]
    img[y0:y0 + sy, x0:x0 + sx, :3] = img[y0:y0 + sy, x0:x0 + sx, :3] * (1 - al) + sh[..., :3] * al
    return img


@functools.lru_cache(maxsize=None)
def bar_word():
    """'UFCR' in a wide black face with a wavy, ink-bleed distortion (the reference's bottom bar word)."""
    m = text(COPY['bar'], 'arialb', 120, track=12)
    m = cv2.resize(m, (int(m.shape[1] * 2.3), m.shape[0]), interpolation=cv2.INTER_LINEAR)
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mx = xx + 6 * np.sin(yy / 7.0) + 3 * np.sin(yy / 2.3)
    my = yy + 2 * np.sin(xx / 13.0)
    m = cv2.remap(m, mx, my, cv2.INTER_LINEAR)
    rng = np.random.default_rng(4)
    n = cv2.GaussianBlur(rng.normal(0, 1, m.shape).astype(np.float32), (0, 0), 1.0)
    return np.clip(m * (1 + 0.5 * n) - 0.15 * (n > 1.2), 0, 1)


def s_train(f, r):
    C = dark(f)
    M, k = cam_train(r)
    # faint campus skyline (Century Tower at dusk) behind and below the train
    sk = asset_skyline()
    lay = np.zeros((H, W, 3), np.float32)
    place(lay, sk * 0.15, 720, 1035, 'b', s=1700 / sk.shape[1], cam=M)
    C = np.maximum(C, gblur(lay, 3.5 * k))
    # background badges (out of focus)
    for bx, by, br in BG_BADGES:
        b = badge(br)
        place(C, b, bx, by, 'c', op=0.45, cam=M, blur=6 * k)
    # the train (static in the composition; pans a little faster than the disc 152-165)
    tr = asset_train()
    par = 0.0
    if r < 166:
        par = 0.55 * (disc_at(r)[0] - disc_at(165.9)[0]) / k
    place(C, tr, -1000 + par, 410, 'lt', s=240 / tr.shape[0], cam=M)
    # badges on poles rising into place
    for i, (bx, by, br, off, lag) in enumerate(BADGES):
        u = ease_out((r - 167 - lag) / (205 - 167 - lag), 2.6)
        y = by + off * (1 - u)
        pw = max(5, br * 0.05)
        rect(C, bx - pw / 2, y + br * 0.9, bx + pw / 2, 1040, 0.97, M=M)
        place(C, badge(br), bx, y, 'c', cam=M)
    # the disc: a sliced Florida orange, spinning
    org = asset_orange()
    place(C, org, 720, 541, 'c', s=294 / org.shape[0], rot=-(r - 150) * 9.0, cam=M)
    # callouts
    nr = max(0, (r - 171) * 0.75)
    callout(C, COPY['last_r'], min(len(COPY['last_r']), nr), 880, 322, [(1264, 336), (860, 336), (836, 390)], cam=M, size=24)
    nl = max(0, (r - 177) * 0.9)
    callout(C, COPY['last_l'], min(len(COPY['last_l']), nl), 150, 330, [(124, 344), (480, 344), (516, 390)], cam=M, size=24)
    # "This is not the same campus.. definitely" drops in from the top (soft, grey-white)
    if r >= 193:
        dy = keys(r, [(193, -170), (194, -100), (195, -40), (196, -10), (197, 0)])
        m = text(COPY['city'], 'hb', 66)
        place(C, m, 707, 144 + dy, 'c', s=min(1.0, 1366 / m.shape[1]), val=0.86, cam=M, blur=2.2 * k)
    # bottom white bar with the wavy UFCR word
    if r >= 197:
        rise = keys(r, [(197, 120), (200, 40), (203, 8), (206, 0)])
        rect(C, -400, 1010 + rise, 1840, 1200, 1.0, M=M)
        place(C, bar_word(), 760, 1052 + rise, 'c', s=0.62, val=0.0, cam=M, blur=0.8)
    # the white panel leaving to the left (sharp, on top)
    L = panel_left(r)
    if L > -1440:
        x1 = int(round(L + 1440))
        if x1 > 0:
            C[:, :min(W, x1)] = 1.0
            nq = lines(COPY['newq'], 'hb', 52, 52)
            place(C, nq, L + 475, 495, 'lt', val=0.0)
    opt = {}
    if 166 <= r < 180:
        opt['blur'] = keys(r, [(166, 30), (167, 22), (168, 17), (169, 15), (170, 14), (171, 11.5), (172, 9), (173, 7),
                               (174, 5.6), (175, 4.2), (176, 3.1), (177, 2.4), (178, 1.6), (179, 1.0), (180, 0)])
    return C, opt


section(151, 225)(s_train)


# ================================================================ S7: poster wall (ref 225-296)
FONTS['bebas'] = (f'{FD}/BebasNeue-Regular.ttf', 0)
FONTS['arialblk'] = (f'{SUP}/Arial Black.ttf', 0)
COPY.update({
    'more': 'The more', 'merrier': 'THE MERRIER', 'merrier_small': 'See you Tuesday at 6:30 PM.',
    'stack': ['JOIN', 'UFCR!', '<ARROWS>', 'DONT', 'MISS', 'OUT'],
    'friend': 'BRING A FRIEND!', 'again': 'AND ANOTHER.', 'and': 'AND',
    'foot': ['TUESDAYS', '6:30 PM'],
    'vert': 'UFCR > Everyone else',
    'big': 'UFCR',
})


@functools.lru_cache(maxsize=None)
def asset_scale():
    """MET balance scale (CC0), cut out, pushed dark with white highlights like the reference's scale."""
    im = cv2.imread(f'{AS}/prep/scale.png', 0).astype(np.float32) / 255
    m = cv2.imread(f'{AS}/prep/scale_mask.png', 0).astype(np.float32) / 255
    ys, xs = np.nonzero(m > 0.3)
    im, m = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    g = contrast(im, 2, 99.5, 8.0, 0.50)
    return rgba(g, m)


@functools.lru_cache(maxsize=None)
def arrows_row(w=210, h=88):
    """Row of three circular arrows (the reference's loop icons)."""
    S = 4
    im = Image.new('L', (w * S, h * S), 0)
    d = ImageDraw.Draw(im)
    for i in range(3):
        cx, cy, rr = (i + 0.5) * w * S / 3, h * S / 2, h * S * 0.36
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 40, 330, fill=255, width=int(h * S * 0.09))
        a = math.radians(40)
        px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
        t = h * S * 0.13
        d.polygon([(px - t, py - t * 0.2), (px + t, py - t * 0.2), (px + t * 0.1, py + t * 1.1)], fill=255)
    a = np.asarray(im, np.float32) / 255
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)


def clutter(C, x0, y0, x1, y1, seed, cam, letters='uf'):
    """White card full of jumbled lowercase letters that re-shuffle every two frames."""
    rect(C, x0, y0, x1, y1, 1.0, M=cam)
    rng = np.random.default_rng(seed)
    sub = np.ones((int(y1 - y0), int(x1 - x0), 3), np.float32)
    for _ in range(24):
        ch = letters[rng.integers(len(letters))] + (letters[rng.integers(len(letters))] if rng.random() < 0.6 else '')
        sz = rng.choice([30, 40, 52, 66])
        fn = 'hb' if rng.random() < 0.5 else 'h'
        m = text(ch, fn, float(sz))
        place(sub, m, rng.uniform(-10, x1 - x0), rng.uniform(0, y1 - y0), 'c', val=0.0)
    place(C, sub[..., 0] * 0 + 1, 0, 0, 'lt', op=0.0)  # (no-op keeps signature parity)
    ink = 1 - sub[..., 0]
    place(C, ink, x0, y0, 'lt', val=0.0, cam=cam)


def s_posters(f, r):
    C = dark(f)
    T = tracks('track_s7.json')['merrier']
    cx, cy = T(min(max(r, 231), 294) if r <= 294 else 294)
    if r > 294:
        cx += (r - 294) * -60
    cam = cam_m(1.0, cx - 536, cy - 209)
    # vertical white bar with its gap (the big word's T sits in the gap)
    rect(C, 1140, -600, 1292, 250, 1.0, M=cam)
    rect(C, 1146, 395, 1290, 1700, 1.0, M=cam)
    # scale photo, growing into place 231-256
    sc = asset_scale()
    g = keys(r, [(229, 0.90), (256, 1.0)], ease_out)
    place(C, sc, 1040, 430, 't', s=g * 940 / sc.shape[0], cam=cam)
    # big offset UFCR letters (white), letters nudged on a slow posterised wiggle
    step = int(r // 4)
    rng = np.random.default_rng(step)
    spec = [('U', 900, 350, 1.00, 0), ('F', 1035, 295, 0.82, 0), ('C', 1216, 322, 0.84, 0), ('R', 1362, 350, 1.0, 0)]
    for ch, x, y, k, rot in spec:
        m = text(ch, 'hb', 190 * k)
        place(C, m, x + rng.uniform(-4, 4), y + rng.uniform(-4, 4), 'c', cam=cam)
    # the cards
    clutter(C, 112, 157, 302, 347, 1000 + int(r // 2), cam)
    rect(C, 318, 112, 755, 362, 1.0, M=cam)
    place(C, text(COPY['more'], 'h', 40), 536, 200, 'c', val=0.0, cam=cam)
    place(C, text(COPY['merrier'], 'hb', 58), 536, 240, 'c', val=0.0, cam=cam)
    place(C, text(COPY['merrier_small'], 'hb', 15), 536, 345, 'c', val=0.0, cam=cam)
    # left stack: looping vertical marquee of poster words
    rect(C, 92, 388, 302, 755, 1.0, M=cam)
    stk = np.ones((367, 210, 3), np.float32)
    rows = []
    for wd in COPY['stack']:
        if wd == '<ARROWS>':
            rows.append(arrows_row())
        elif wd in ('DONT', 'MISS', 'OUT'):
            m = text(wd, 'arialblk', 64)
            rows.append(cv2.resize(m, (204, int(m.shape[0] * 0.95)), interpolation=cv2.INTER_AREA))
        else:
            m = text(wd, 'bebas', 120)
            rows.append(cv2.resize(m, (204, int(m.shape[0] * 0.9)), interpolation=cv2.INTER_AREA))
    tot = sum(m.shape[0] + 6 for m in rows)
    off = ((r - 225) * 5.5) % tot
    y = -off
    while y < 367:
        for i, m in enumerate(rows):
            if -m.shape[0] < y < 367:
                hx = 3 + 10 * math.sin(r * 0.21 + i)
                place(stk, m, hx, y, 'lt', val=0.0)
            y += m.shape[0] + 6
    place(C, 1 - stk[..., 0], 92, 388, 'lt', val=0.0, cam=cam)
    # BRING A FRIEND! poster
    rect(C, 322, 392, 618, 908, 1.0, M=cam)
    tm = text(COPY['friend'], 'bebas', 96)
    place(C, tm, 470, 436, 'c', s=min(1.0, 280 / tm.shape[1]), sy=min(1.0, 280 / tm.shape[1]) * 1.15, val=0.0, cam=cam)
    rect(C, 333, 483, 607, 858, 0.0, M=cam)
    inner = np.zeros((375, 274, 3), np.float32)
    andm = text(COPY['and'], 'hb', 120)
    sx = -((r - 225) * 7) % (andm.shape[1] + 60)
    for yy in (55, 320):
        for k in range(-1, 3):
            place(inner, andm, sx + k * (andm.shape[1] + 60) - 120, yy, 'l', val=0.85, blur=7)
    for i in range(5):
        tr_ = [1, 2, 6, 2, 1][i]
        m = text(COPY['again'], 'hb', 31, track=tr_)
        place(inner, m, 137, 128 + i * 25, 'c', s=min(1.0, 250 / m.shape[1]), val=1.0)
    place(C, inner[..., 0], 333, 483, 'lt', cam=cam)
    for (txt, ax, al) in ((COPY['foot'], 334, 'l'), (COPY['foot'], 607, 'r')):
        m = lines(txt, 'bebas', 22, 17, align=al)
        place(C, m, ax, 862, 'lt' if al == 'l' else 'rt', val=0.0, cam=cam)
    # vertical line of copy
    vm = text(COPY['vert'], 'hb', 36)
    place(C, vm, 657, 386, (0.0, 0.5), s=303 / vm.shape[1], rot=90, cam=cam)
    # bottom-right clutter card (behind the scale's chain)
    clutter(C, 638, 728, 760, 918, 2000 + int(r // 2), cam)
    # white wipe at the end (from the right)
    L = keys(r, [(295.4, 1440), (296.0, 706), (296.6, 0)])
    if L < 1440:
        C[:, int(max(0, L)):] = 1.0
    return C, {}


section(225, 297)(s_posters)


# ================================================================ S8-S9: PATRIOTS tiles and the DONT YOU WANT MORE collage (ref 297-376)
FONTS['kalam'] = (f'{FD}/Kalam-Bold.ttf', 0)
COPY.update({
    'mark': 'UFCR', 'prefer': ['PREFER', 'THIS'],
    'dont': ('DONT YOU ', 'WANT MORE?'), 'dont_small': 'UFCR > Everyone else',
    'then': 'THEN', 'join': 'JOIN', 'ufcr': 'UFCR',
    'pat_hand': 'PATRIOTS..',
    'seesaw': ['Show up more', 'to gain more.'],
    'rep_top': 'UFCR > ALL', 'rep_words': ['every', 'tuesday'], 'rep_bot': 'DONT SIT OUT.',
})
PAN9 = {320: -318, 323: -325, 326: -330, 330: -320, 334: -282, 336: -150, 338: -77, 340: -37, 342: -13, 344: 2,
        346: 10, 348: 13, 350: 9, 352: 0, 354: -14, 356: -35, 358: -63, 360: -100, 362: -146, 364: -205,
        366: -280, 368: -376, 370: -504, 372: -680, 374: -900, 377: -1300}
ZOOM9 = {301: (2.10, -730, -600), 302: (2.12, -1180, -612), 303: (2.15, -1332, -623), 306: (2.21, -1472, -653),
         310: (2.25, -1584, -673), 316: (2.26, -1662, -678), 320: (2.26, -1690, -678)}


def cam9(r):
    if r < 320:
        ks = sorted(ZOOM9)
        k = float(np.interp(r, ks, [ZOOM9[q][0] for q in ks]))
        ox = float(np.interp(r, ks, [ZOOM9[q][1] for q in ks]))
        oy = float(np.interp(r, ks, [ZOOM9[q][2] for q in ks]))
        return np.array([[k, 0, ox], [0, k, oy], [0, 0, 1]], np.float64)
    ks = sorted(PAN9)
    px = float(np.interp(r, ks, [PAN9[q] for q in ks]))
    return cam_m(1.0, px, 0)


@functools.lru_cache(maxsize=None)
def jumbled_patriots():
    """PATRIOTS set like the reference's jumbled tile word: doubled letters, thin bars, a big dot."""
    hgt, wid = 192, 600
    im = np.zeros((hgt, wid), np.float32)
    lay = np.zeros((hgt, wid, 3), np.float32)
    def put_(m, x, y, a='c', s=1.0, sx=None):
        place(lay, m, x, y, a, s=s, sx=sx)
    put_(text('P', 'hn', 62), 52, 58)
    put_(text('P', 'hnb', 78), 62, 108)
    put_(text('A', 'hn', 78), 128, 112)
    put_(text('T', 'hn', 120), 196, 104, sx=0.55)
    rect(lay, 236, 74, 241, 166, 1.0)
    put_(text('R', 'hn', 78), 280, 112)
    rect(lay, 330, 70, 335, 168, 1.0)
    put_(text('I', 'hn', 78), 362, 112)
    cv2.circle(lay, (362, 40), 16, (1, 1, 1), -1, cv2.LINE_AA)
    put_(text('O', 'hn', 70), 425, 114)
    put_(text('T', 'hn', 78), 492, 112)
    put_(text('S', 'hn', 78), 556, 114)
    return lay[..., 0]


@functools.lru_cache(maxsize=None)
def asset_flamingo():
    """Catesby's Flamingo (NGA open access, CC0), cut out, B&W engraving look."""
    im = cv2.imread(f'{AS}/prep/flamingo.png', 0).astype(np.float32) / 255
    m = cv2.imread(f'{AS}/prep/flamingo_mask.png', 0).astype(np.float32) / 255
    g = contrast(im, 2, 99.5, 6.0, 0.55)
    return rgba(g, m)


@functools.lru_cache(maxsize=None)
def asset_orange_whole():
    """Whole orange from the USDA Pomological Watercolor (public domain), B&W ball."""
    im = cv2.imread(f'{HOME}/UFCR_Q26_JOIN_FL/assets/orange_pom6318.jpg', 0).astype(np.float32) / 255
    cx, cy, r = 1333, 1117, 690
    c = cv2.resize(im[cy - r:cy + r, cx - r:cx + r], (200, 200), interpolation=cv2.INTER_AREA)
    g = contrast(c, 1, 99, 5.0, 0.5)
    return rgba(g, circle_mask(200, 96, 1.5))


def card(C, x0, y0, x1, y1, cam, dy=0.0, dx=0.0):
    rect(C, x0 + dx, y0 + dy, x1 + dx, y1 + dy, 1.0, M=cam)


def s_collage(f, r):
    C = dark(f)
    if r < 301:
        return white(), {}
    cam0 = cam9(r)
    px = cam0[0, 2]

    def camx(mult):
        """Cards leave at different speeds after 352 (the reference staggers the exit)."""
        if r <= 352 or r < 320:
            return cam0
        return cam_m(1.0, px * mult, 0)

    zoomed = r < 320
    then_dy = keys(r, [(320, -210), (321, -170), (323, -125), (326, -85), (330, -52), (334, -31), (340, -10), (348, 0)])
    dont_dy = keys(r, [(320, -140), (321, -100), (323, -63), (326, -40), (330, -26), (334, -14), (340, -4), (348, 0)])
    see_dy = keys(r, [(320, 190), (321, 156), (323, 117), (326, 82), (330, 52), (334, 33), (340, 10), (348, 0)])
    fl_dy = keys(r, [(320, 330), (321, 300), (323, 225), (326, 158), (330, 100), (334, 63), (340, 20), (348, 0)])
    rep_dx = keys(r, [(335, -200), (336, -166), (341, -131), (345, -52), (350, 0)])
    if zoomed:
        then_dy = dont_dy = -900.0
        see_dy = fl_dy = 900.0
    cT = camx(1.45)
    # DONT YOU WANT MORE?
    card(C, 720, 45, 1470, 175, cT, dont_dy)
    z = size_for('DONT YOU WANT MORE?', 'hnb', 690)
    d1 = text(COPY['dont'][0], 'hnl', z)
    d2 = text(COPY['dont'][1], 'hnb', z)
    place(C, d1, 742, 156 + dont_dy, 'lb', val=0.0, cam=cT)
    place(C, d2, 742 + d1.shape[1] + z * 0.22, 156 + dont_dy, 'lb', val=0.0, cam=cT)
    place(C, text(COPY['dont_small'], 'hb', 14), 1120, 66 + dont_dy, 'c', val=0.0, cam=cT)
    # THEN JOIN UFCR (JOIN stack scrolling)
    card(C, 720, 208, 1470, 347, cT, then_dy)
    th = text(COPY['then'], 'hnc', 86)
    place(C, th, 722, 278 + then_dy, 'l', s=166 / th.shape[1], val=0.0, cam=cT)
    jm = text(COPY['join'], 'hnc', 66)
    sub = np.zeros((139, jm.shape[1] + 4, 3), np.float32)
    # slot-machine stack: a row of JOIN snaps into the centre line every 10 frames
    ph = (r - 300) / 10.0
    stepf = math.floor(ph) + ease_io((ph - math.floor(ph) - 0.7) / 0.3)
    off = (stepf * 58) % 58
    for i in range(-2, 3):
        place(sub, jm, 2, 69.5 + i * 58 - off, 'l')
    place(C, sub[..., 0], 905, 208 + then_dy, 'lt', val=0.0, cam=cT)
    place(C, text(COPY['ufcr'], 'hnb', 92), 905 + jm.shape[1] + 34, 278 + then_dy, 'l', val=0.0, cam=cT)
    # < tile
    cL = camx(1.0)
    card(C, 600, 383, 833, 630, cL)
    place(C, lines(COPY['prefer'], 'hb', 21, 17), 619, 405, 'lt', val=0.0, cam=cL)
    lt = chevron(200, 210, 34)
    place(C, lt, 718, 507, 'c', rot=180, val=0.0, cam=cL)
    place(C, text(COPY['mark'], 'hb', 20), 619, 602, 'l', val=0.0, cam=cL)
    # PATRIOTS tile (from 369 it stretches into the full-screen white of the next section)
    cP = camx(1.13)
    if r <= 369:
        rect(C, 883, 405, 1800, 597, 1.0, M=cP)
    else:
        x0 = keys(r, [(369, 883 + cP[0, 2]), (372, 0)])
        t0 = keys(r, [(370, 405), (371, 380), (372, 340), (373, 323), (374, 280), (375, 250), (376, 160), (377, 60)])
        t1 = keys(r, [(370, 597), (371, 630), (372, 650), (373, 667), (374, 700), (375, 735), (376, 837), (377, 940)])
        C[int(t0):int(t1), int(max(0, x0)):] = 1.0
    jp = jumbled_patriots()
    jo = keys(r, [(368, 1.0), (370, 0.7), (372, 0.35), (374, 0.0)])
    jb = keys(r, [(368, 0.0), (370, 2.5), (372, 5.0), (374, 8.0)])
    place(C, jp, 1180, 501, 'c', val=0.0, op=jo, blur=jb, cam=cP)
    # flamingo sticker card
    cS = camx(1.45)
    card(C, 369, 663, 727, 993, cS, fl_dy)
    fla = asset_flamingo()
    stk = np.ones((330, 358, 3), np.float32)
    place(stk, fla, 104, 18, 't', s=560 / fla.shape[0])
    place(stk, text(COPY['pat_hand'], 'kalam', 34), 262, 110, 'c', rot=-2, val=0.0)
    place(stk, text(COPY['mark'], 'hb', 18), 152, 312, 'c', val=0.0)
    place(C, rgba(stk[..., 0], np.ones(stk.shape[:2], np.float32)), 369, 663 + fl_dy, 'lt', cam=cS)
    # seesaw card: oranges outweigh one
    card(C, 776, 661, 1400, 995, cS, see_dy)
    ss = np.ones((334, 624, 3), np.float32)
    beam = np.zeros((334, 624), np.float32)
    cv2.line(beam, (40, 240), (325, 112), 1.0, 6, cv2.LINE_AA)
    place(ss, beam, 0, 0, 'lt', val=0.0)
    ow = asset_orange_whole()
    for (ox, oy, s_) in ((70, 182, 0.30), (102, 205, 0.30), (62, 220, 0.30), (110, 165, 0.28)):
        place(ss, ow, ox, oy, 'c', s=s_)
    place(ss, ow, 286, 94, 'c', s=0.27)
    place(ss, ow, 196, 206, 'c', s=0.33)
    rng = np.random.default_rng(int(r))
    s1, s2 = COPY['seesaw']
    if r < 346:
        s1 = ''.join(c if rng.random() > 0.12 else ' ' for c in s1)
        s2 = ''.join(c if rng.random() > 0.12 else ' ' for c in s2)
    place(ss, lines([s1, s2], 'hb', 33, 38), 362, 158, 'lt', val=0.0)
    place(ss, text(COPY['mark'], 'hb', 18), 312, 300, 'c', val=0.0)
    place(C, rgba(ss[..., 0], np.ones(ss.shape[:2], np.float32)), 776, 661 + see_dy, 'lt', cam=cS)
    # every tuesday card sliding in from the left
    if 335 <= r:
        rc = np.ones((1080, 316, 3), np.float32)
        place(rc, text(COPY['rep_top'], 'dinc', 36), 30, 113, 'l', val=0.0)
        rng2 = np.random.default_rng(5)
        for li, wd in enumerate(COPY['rep_words']):
            x = 236 - li * 158
            y = 168
            F = font('hnc', 165)
            for ch in wd:
                m = big_rough(ch)
                adv = F.getlength(ch) * 0.98
                place(rc, m, x + rng2.uniform(-6, 6), y + adv / 2, 'c', rot=90 + rng2.uniform(-9, 9), val=0.0)
                y += adv
        place(rc, text(COPY['rep_bot'], 'dinc', 36), 22, 918, 'l', val=0.0)
        place(C, rgba(rc[..., 0], np.ones(rc.shape[:2], np.float32)), rep_dx, 0, 'lt', cam=camx(1.45))
    opt = {}
    v = 0.0
    if 301 <= r < 320:
        v = (cam9(r + 0.5)[0, 2] - cam9(r - 0.5)[0, 2])
    wipe = int(keys(r, [(301, 713), (302, 0)])) if r < 302 else 0

    def post(Cc, v=v, wipe=wipe):
        if abs(v) > 3:
            Cc = motion_blur(Cc, (v * 0.45, 0))
        if wipe > 0:
            Cc[:, :wipe] = 1.0
        return Cc
    opt['post'] = post
    return C, opt


@functools.lru_cache(maxsize=None)
def big_rough(ch):
    m = text(ch, 'hnc', 165)
    return rough_edge(m, 1.4, 1.2, seed=ord(ch) + 7)


section(297, 376)(s_collage)


# ================================================================ S10-S12: UF C R on white, morph to PATRIOTS NEEDED, card grid (ref 376-597)
FONTS['pfi'] = (f'{FD}/PlayfairDisplay-Italic-VF.ttf', 0, 600)
COPY.update({
    'sub10': 'UF College Republicans', 'sup': '26', 'clock': '6:30',
    'need': ['PATRIOTS', 'NEEDED'],
    'nomore': 'No more sitting out. Who needs it anyway?',
})
BAR_H = {395: 8, 396: 23, 397: 36, 398: 47, 399: 57, 400: 66, 401: 73, 402: 80, 403: 86, 404: 92, 405: 97, 406: 102,
         407: 106, 408: 111, 409: 114, 410: 118, 411: 121, 412: 124, 413: 127, 414: 129, 415: 132, 416: 134, 417: 136,
         418: 138, 419: 139, 420: 141, 422: 144, 424: 146, 426: 148, 428: 149, 430: 150, 433: 151, 435: 149, 437: 146,
         438: 143, 439: 139, 440: 134, 441: 129, 442: 122, 443: 112, 444: 100, 445: 86, 446: 68, 447: 40, 448: 0}


def bar_h(r):
    ks = sorted(BAR_H)
    if r < ks[0] or r > ks[-1]:
        return 0.0
    return float(np.interp(r, ks, [BAR_H[k] for k in ks]))


@functools.lru_cache(maxsize=None)
def wifi_icon(sz=64):
    S = 4
    im = Image.new('L', (sz * S, sz * S), 0)
    d = ImageDraw.Draw(im)
    c = (sz * S / 2, sz * S * 0.86)
    for k, rr in enumerate((0.78, 0.55, 0.32)):
        R_ = sz * S * rr
        d.arc([c[0] - R_, c[1] - R_, c[0] + R_, c[1] + R_], 225, 315, fill=255, width=int(sz * S * 0.09))
    d.ellipse([c[0] - sz * S * 0.07, c[1] - sz * S * 0.07, c[0] + sz * S * 0.07, c[1] + sz * S * 0.07], fill=255)
    return cv2.resize(np.asarray(im, np.float32) / 255, (sz, sz), interpolation=cv2.INTER_AREA)


@functools.lru_cache(maxsize=None)
def globe_icon(sz=58):
    S = 4
    im = Image.new('L', (sz * S, sz * S), 0)
    d = ImageDraw.Draw(im)
    w = int(sz * S * 0.07)
    m = w
    d.ellipse([m, m, sz * S - m, sz * S - m], outline=255, width=w)
    d.ellipse([sz * S * 0.3, m, sz * S * 0.7, sz * S - m], outline=255, width=w)
    d.line([(sz * S / 2, m), (sz * S / 2, sz * S - m)], fill=255, width=w)
    for y in (0.3, 0.5, 0.7):
        d.line([(m * 1.5, sz * S * y), (sz * S - m * 1.5, sz * S * y)], fill=255, width=w)
    return cv2.resize(np.asarray(im, np.float32) / 255, (sz, sz), interpolation=cv2.INTER_AREA)


def draw_status_bar(C, r):
    hb = bar_h(r)
    if hb < 1:
        return
    C[:int(round(hb))] = 0.0
    yb = hb
    place(C, text(COPY['clock'], 'hb', 46), 51, yb - 50, 'l')
    place(C, wifi_icon(), 720, yb - 46, 'c')
    place(C, globe_icon(), 1383, yb - 53, 'c')


def ufcr_groups():
    """The UF C R word: (mask, x, y, anchor, extra) in the big-state layout (frame 410)."""
    uf = text('UF', 'hnb', 227)
    c = text('C', 'pfi', 330)
    rr = text('R', 'hnbi', 250)
    sup = text(COPY['sup'], 'hb', 44)
    sub = text(COPY['sub10'], 'hnli', 44)
    return uf, c, rr, sup, sub


def s_white_word(f, r):
    C = dark(f)
    # the white sheet keeps opening until it fills the frame (ref 376-387)
    t0 = keys(r, [(376, 160), (377, 64), (378, 22), (379, 0)])
    t1 = keys(r, [(376, 837), (377, 937), (378, 979), (379, 1005), (380, 1023), (381, 1037), (382, 1048), (383, 1057),
                  (384, 1064), (385, 1071), (386, 1076), (387, 1080)])
    C[int(t0):int(math.ceil(t1))] = 1.0
    uf, c, rr, sup, sub = ufcr_groups()
    # group transform: small and sliding left while letters arrive, then a blur-zoom to full size at 393
    a = keys(r, [(376, 659), (383, 532), (388, 473), (392.5, 440)])
    k = 0.49
    if r >= 392.5:
        u = ease_io((r - 392.5) / 3.5)
        a = lerp(440, 0, u)
        k = lerp(0.49, 1.0, u)
        b = lerp(276, 0, u)
    else:
        b = 276
    drift = 1.0 + 0.025 * clamp01((r - 396) / 52)
    G = cam_m(drift, 0, 0, 720, 540) @ np.array([[k, 0, a], [0, k, b], [0, 0, 1]], np.float64)
    place(C, uf, 288, 620, 'lb', val=0.0, cam=G)
    if r >= 378:
        place(C, c, 735, 462 + 3 * math.sin(r * 0.15), 'c', val=0.0, cam=G)
    if r >= 380:
        sy = keys(r, [(380, 0.35), (381.5, 1.12), (383, 1.35)])
        place(C, rr, 905, 600, 'c', sx=1.0, sy=sy, val=0.0, cam=G)
    if r >= 395:
        place(C, sup, 1036, 452, 'c', val=0.0, cam=G)
        so = keys(r, [(395, 0.0), (397, 1.0)])
        place(C, sub, 284, 650, 'l', val=0.0, op=so, cam=G)
    draw_status_bar(C, r)
    return C, {}


section(376, 448)(s_white_word)


@functools.lru_cache(maxsize=None)
def need_word():
    """PATRIOTS / NEEDED with the reference's overlapping, doubled thin letters (on white, black ink)."""
    Wd, Hd = 1100, 520
    lay = np.zeros((Hd, Wd, 3), np.float32)
    F = 'hn'
    xs = [70, 185, 300, 415, 520, 590, 715, 840]
    big = 150
    for i, ch in enumerate(COPY['need'][0]):
        x = 70 + i * 112
        y = 210
        sz = big
        if ch == 'A':
            y -= 34
        if i == 7:
            sz = 196
            y -= 24
        place(lay, text(ch, F, sz), x, y, 'c')
    place(lay, text('P', F, big), 96, 260, 'c')          # doubled P, dropped
    place(lay, text('T', F, big), 306, 266, 'c', sy=0.9)  # second T crossing below
    rect(lay, 270, 215, 342, 223, 1.0)                    # extra crossbar
    place(lay, text('O', F, big), 640, 236, 'c', s=0.8)   # small O tucked into the big one
    for i, ch in enumerate(COPY['need'][1]):
        x = 205 + i * 104
        y = 408
        place(lay, text(ch, F, 132), x, y, 'c')
    place(lay, text('E', F, 132), 330, 440, 'c')          # doubled E
    a = lay[..., 0]
    ys, xs_ = np.nonzero(a > 0.05)
    return np.ascontiguousarray(a[ys.min() - 4:ys.max() + 5, xs_.min() - 4:xs_.max() + 5])


def s_morph(f, r):
    """ref 448-527: blur, black blocks sweep the word into PATRIOTS NEEDED, slow push-in, card shrinks."""
    C = white()
    uf, c, rr, sup, sub = ufcr_groups()
    nw = need_word()
    sweep = keys(r, [(449.5, 0), (450, 732), (452, 853), (454, 948), (457, 1147), (460, 1274), (461.5, 1500)])
    zoom = 1.0 + 0.06 * clamp01((r - 460) / 45)
    G = cam_m(1.025 * zoom, 0, 0, 720, 540)
    new = white()
    place(new, nw, 742, 560, 'c', s=1000 / nw.shape[1], val=0.0, cam=cam_m(zoom, 0, 0, 720, 540))
    if sweep < 1500:
        old = white()
        place(old, uf, 288, 620, 'lb', val=0.0, cam=G)
        place(old, c, 735, 462, 'c', val=0.0, cam=G)
        place(old, rr, 905, 600, 'c', sy=1.35, val=0.0, cam=G)
        place(old, sup, 1036, 452, 'c', val=0.0, cam=G)
        xi = int(max(0, min(W, sweep)))
        C = old.copy()
        C[:, :xi] = new[:, :xi]
        blocks = {450: (209, 732, 428, 673), 452: (559, 853, 428, 673), 454: (817, 948, 91, 973),
                  455: (817, 948, 91, 973), 457: (853, 1147, 418, 660), 458: (900, 1180, 418, 660),
                  460: (1095, 1274, 418, 660)}
        blocks[449] = blocks[450]   # the first block lands with the blur peak (ref 449)
        bk = blocks.get(int(round(r)))
        if bk and r >= 448.5:
            C[bk[2]:bk[3], bk[0]:bk[1]] = 0.0
    else:
        C = new
    # the page shrinks into a card on the dark paper (ref 500-527)
    opt = {}
    if r >= 500:
        opt['post'] = lambda Cc, r=r, f=f: shrink_card(Cc, r, f)
    return C, opt


CARD = {500: (5, 3, 1430, 1074), 502: (8, 6, 1424, 1068), 504: (12, 9, 1416, 1062), 506: (16, 12, 1408, 1056),
        508: (22, 16, 1396, 1048), 510: (28, 21, 1384, 1038), 512: (36, 27, 1368, 1026), 514: (45, 34, 1350, 1012),
        516: (57, 43, 1326, 994), 518: (73, 55, 1294, 970), 519: (84, 63, 1272, 954), 520: (97, 73, 1246, 934),
        521: (116, 87, 1208, 906), 522: (145, 109, 1150, 862), 523: (184, 138, 1072, 804), 524: (240, 191, 960, 698),
        525: (268, 218, 904, 644), 526: (290, 236, 860, 608), 527: (306, 250, 828, 580), 528: (319, 262, 802, 556),
        530: (340, 280, 760, 520), 532: (355, 293, 730, 494), 534: (368, 304, 704, 472), 536: (379, 313, 683, 455),
        538: (387, 320, 666, 440), 540: (395, 326, 650, 428), 542: (401, 331, 637, 418), 544: (406, 335, 627, 410),
        547: (412, 340, 613, 400), 550: (415, 344, 603, 392), 553: (417, 348, 595, 384), 556: (416, 349, 592, 382),
        559: (413, 350, 591, 380), 562: (409, 350, 590, 380)}


def card_at(r):
    ks = sorted(CARD)
    r_ = min(max(r, ks[0]), ks[-1])
    return tuple(float(np.interp(r_, ks, [CARD[k][i] for k in ks])) for i in range(4))


def shrink_card(Cc, r, f):
    """Map the full-frame page into the measured card rectangle over the dark paper."""
    x, y, w, h = card_at(r)
    out = dark(f)
    s = w / W
    M = np.array([[s, 0, x - 0 * s], [0, s, y + (h - H * s) / 2], [0, 0, 1]], np.float64)
    lay = cv2.warpAffine(Cc, M[:2], (W, H), flags=cv2.INTER_AREA, borderValue=(1, 1, 1))
    m = np.zeros((H, W), np.float32)
    m[int(round(y)):int(round(y + h)), int(round(x)):int(round(x + w))] = 1.0
    return out * (1 - m[..., None]) + lay * m[..., None]


section(448, 528)(s_morph)


TOPROW = {528: -40, 544: 56, 547: 103, 550: 145, 553: 182, 556: 213, 559: 242, 562: 270, 565: 297, 568: 322, 571: 346,
          574: 369, 577: 392, 580: 414, 583: 436, 586: 458, 589: 480, 592: 502, 595: 525, 598: 548}
MIDROW = {528: 319, 544: 406, 547: 412, 550: 415, 553: 417, 556: 416, 559: 413, 562: 409, 565: 405, 568: 399, 571: 392,
          574: 385, 577: 376, 580: 368, 583: 359, 586: 349, 589: 340, 592: 332, 595: 324, 598: 316}
NOBAR = {544: 1080, 545: 1030, 547: 1002, 550: 986, 553: 976, 556: 968, 559: 963, 562: 958, 565: 955, 568: 952,
         592: 952, 595: 973, 597: 1010, 598: 1080}


def s_grid(f, r):
    C = dark(f)
    _, _, cw, ch = card_at(r)
    nw = need_word()
    cardimg = white()
    place(cardimg, nw, 730, 560, 'c', s=1000 / nw.shape[1] * 1.2, val=0.0, cam=cam_m(1.0, 0, 0, 720, 540))
    s = cw / W
    pitch = 1.316 * cw
    gap = 0.33 * ch
    def tbl(T):
        ks = sorted(T)
        return float(np.interp(r, ks, [T[k] for k in ks]))
    xm = tbl(MIDROW)
    xt = tbl(TOPROW)
    if r < 544:
        xm = 720 - cw / 2
        xt = xm - 350 * cw / 627
    ym = keys(r, [(528, 262), (544, 335), (547, 340), (550, 344), (553, 348), (556, 349), (559, 350)])
    ym = ym if r >= 528 else ym
    ym = max(ym, 540 - ch / 2) if r < 544 else ym
    rows = [(xt, ym - gap - ch), (xm, ym), (xt, ym + ch + gap)]
    small = cv2.resize(cardimg, (max(2, int(round(cw))), max(2, int(round(cw * H / W)))), interpolation=cv2.INTER_AREA)
    oy = (small.shape[0] - ch) / 2
    crop = small[int(round(oy)):int(round(oy + ch))]
    for x0, y0 in rows:
        k0 = math.floor((-x0 - cw) / pitch)
        for kk in range(k0, k0 + 4):
            xx = x0 + kk * pitch
            X0, Y0 = int(round(xx)), int(round(y0))
            hh, ww = crop.shape[:2]
            a0, b0 = max(0, X0), max(0, Y0)
            a1, b1 = min(W, X0 + ww), min(H, Y0 + hh)
            if a1 > a0 and b1 > b0:
                C[b0:b1, a0:a1] = crop[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0]
    # black caption bar rising from the bottom
    yb = keys(r, sorted(NOBAR.items())) if r >= 544 else 1080
    if yb < 1080:
        C[int(yb):] = 0.0
        place(C, text(COPY['nomore'], 'hb', 33), 36, yb + 46, 'l')
        place(C, text(COPY['mark'], 'hb', 30), 1210, yb + 46, 'c')
    return C, {}


section(528, 598)(s_grid)


# ================================================================ S13-S15: dark caption, box on white, end card (ref 598-792)
COPY.update({
    'want': 'I want in.',
    'end_l': 'UFCR.ONLINE',
    'end_r': ['UF COLLEGE', 'REPUBLICANS'],
})
BOX = {634: (0, 0, 1440, 1080), 636: (36, 0, 1368, 1080), 638: (62, 46, 1316, 1034), 640: (118, 103, 1204, 874),
       642: (136, 163, 1168, 754), 644: (147, 203, 1146, 674), 646: (156, 234, 1128, 612), 648: (163, 259, 1114, 562),
       650: (169, 280, 1102, 520), 652: (174, 298, 1092, 484), 654: (178, 314, 1084, 452), 656: (182, 327, 1076, 426),
       658: (185, 338, 1070, 404), 660: (187, 347, 1066, 386), 662: (189, 355, 1062, 370), 664: (191, 362, 1058, 356),
       666: (192, 367, 1056, 346), 668: (193, 372, 1054, 336), 670: (194, 375, 1052, 330), 672: (195, 378, 1050, 324),
       674: (195, 379, 1050, 322), 676: (195, 379, 1050, 322)}


def caption_frame(f, r):
    """Dark page with the caption line and mark (ref 598-676, before the box shrink)."""
    C = dark(f)
    y = keys(r, [(598, 760), (600, 720), (605, 653), (610, 620), (615, 597), (620, 581), (625, 570), (630, 563),
                 (636, 558), (676, 556)])
    m = text(COPY['nomore'], 'hb', 33)
    place(C, m, 89, y, 'l', s=690 / m.shape[1])
    place(C, text(COPY['mark'], 'hb', 40), 1236, y - 10, 'c')
    return C


def s_caption(f, r):
    C = caption_frame(f, r)
    if r >= 634:
        ks = sorted(BOX)
        x, y, w, h = (float(np.interp(r, ks, [BOX[k][i] for k in ks])) for i in range(4))
        s = w / W
        M = np.array([[s, 0, x], [0, s, y + (h - H * s) / 2], [0, 0, 1]], np.float64)
        lay = cv2.warpAffine(C, M[:2], (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        out = white()
        y0, y1, x0, x1 = int(round(y)), int(round(y + h)), int(round(x)), int(round(x + w))
        out[y0:y1, x0:x1] = lay[y0:y1, x0:x1]
        wy = keys(r, [(639, 1110), (640, 1085), (642, 1040), (647, 990), (652, 975), (662, 958), (676, 951)])
        wz = size_for('I want quality.', 'hb', 536)
        ws = keys(r, [(640, 1.0), (650, 0.915), (670, 0.873)])
        place(out, text(COPY['want'], 'hb', wz), 720, wy, 'c', s=ws, val=0.0)
        C = out
    return C, {}


section(598, 676)(s_caption)


def s_end(f, r):
    C = dark(f)
    m = text(COPY['end_l'], 'hb', 60)
    place(C, m, 45, 543, 'l', s=330 / m.shape[1])
    sh = asset_shield(118)
    place(C, sh, 720, 540, 'c')
    r1 = text(COPY['end_r'][0], 'hnc', 70)
    r2 = text(COPY['end_r'][1], 'hnbi', 34)
    place(C, r1, 1265, 500, 'c', s=min(1.0, 290 / r1.shape[1]))
    rect(C, 1108, 541, 1430, 544, 1.0)
    place(C, r2, 1265, 572, 'c', s=min(1.0, 250 / r2.shape[1]))
    wo = keys(r, [(676, 0.90), (677, 0.63), (678, 0.53), (679, 0.45), (680, 0.40), (681, 0.35), (682, 0.31),
                  (683, 0.25), (684, 0.22), (685, 0.20), (686, 0.17), (687, 0.14), (688, 0.10), (690, 0.07),
                  (692, 0.04), (694, 0.02), (697, 0.0)])
    if wo > 0:
        C = C * (1 - wo) + wo
    return C, {}


section(676, 800)(s_end)


# ================================================================ dispatch, post, output
section(0, 112)(s_open)


def render(f):
    r = REF(f)
    fn = None
    for r0, r1, g in SECTIONS:
        if r0 <= r < r1:
            fn = g
            break
    if fn is None:
        C, opt = dark(f), {}
    else:
        C, opt = fn(f, r)
    b = opt.get('blur', ref_blur(f))
    C = gblur(C, b)
    if opt.get('invert'):
        C = 1.0 - C
    if 'post' in opt:
        C = opt['post'](C)
    return np.clip(C, 0, 1)


def to8(C):
    return (np.clip(C, 0, 1) * 255 + 0.5).astype(np.uint8)


def preview(frames):
    os.makedirs(f'{P}/work/prev', exist_ok=True)
    R = np.load(f'{P}/work/R.npy', mmap_mode='r')
    for f in frames:
        out = to8(render(f))
        ref = np.asarray(R[int(round(REF(f)))])
        sbs = np.hstack([cv2.resize(ref, (720, 540), interpolation=cv2.INTER_AREA),
                         cv2.resize(out, (720, 540), interpolation=cv2.INTER_AREA)])
        cv2.putText(sbs, f'ref {int(round(REF(f)))}', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 200, 0), 2)
        cv2.putText(sbs, f'out {f}', (728, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 200, 0), 2)
        cv2.imwrite(f'{P}/work/prev/sbs_{f:03d}.png', cv2.cvtColor(sbs, cv2.COLOR_RGB2BGR))
        cv2.imwrite(f'{P}/work/prev/out_{f:03d}.png', cv2.cvtColor(out, cv2.COLOR_RGB2BGR))


def full(out_path=OUT_MP4, f0=0, f1=N):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmp = out_path + '.part.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', REF_MP4, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium',
           '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    O = np.lib.format.open_memmap(f'{P}/work/O.npy', mode='w+', dtype=np.uint8, shape=(N, H, W, 3))
    for f in range(f0, f1):
        fr = to8(render(f))
        O[f] = fr
        p.stdin.write(fr.tobytes())
        if f % 50 == 0:
            print('frame', f, flush=True)
    O.flush()
    p.stdin.close()
    p.wait()
    os.replace(tmp, out_path)
    print('wrote', out_path)


def patch(frames, out_path=OUT_MP4):
    """Re-render only the listed frames into work/O.npy, then re-encode the whole film from it."""
    O = np.load(f'{P}/work/O.npy', mmap_mode='r+')
    for f in frames:
        O[f] = to8(render(f))
    O.flush()
    tmp = out_path + '.part.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', REF_MP4, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium',
           '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(np.ascontiguousarray(O[f]).tobytes())
    p.stdin.close()
    p.wait()
    os.replace(tmp, out_path)
    print('patched', frames, '->', out_path)


if __name__ == '__main__':
    if '--patch' in sys.argv:
        patch([int(x) for x in sys.argv[sys.argv.index('--patch') + 1].split(',')])
    elif '--frames' in sys.argv:
        fr = [int(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        preview(fr)
    else:
        full()
