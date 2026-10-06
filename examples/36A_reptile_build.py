# Example build (scrubbed copy for the playbook).
# 36A REPTILE. Reference: a 15 fps reptile macro montage (glowing eye, gecko foot, line-art sketch,
# chameleon colour shift) ending on the creator's mark.
# UFCR approach: Florida reptiles (gator eye and foot, anoles, house geckos), the creator mark replaced
# by a glowing gator shield. Output rendered at 30 fps so every cut can land on a measured onset.
# Shows: output-frame to reference-frame anchors, onset-snapped cuts, gradient-map grading,
# posterised palettes by brightness rank, a review stage.
# Paths go through HOME and FOOTAGE_ROOT. It needs the project's ref/, work/ and assets/ folders
# to run; read it for method.
"""36A: UFCR remake of the reference reptile macro montage, with Florida reptiles.

Usage (run with ~/UFCR_CHARTER_EDIT/.venv/bin/python under nice -n 5):
  build.py cache            decode every source window into work/cache/*.npy
  build.py matte            rembg mattes for the tokay (open-mouth shot)
  build.py test f1 f2 ...   render single output frames to work/test/
  build.py render           render all frames, encode out/UFCR_36A_REPTILE.mp4 with the reference audio copied
  build.py review           work/review.png: reference vs ours for every shot

The output is 1920x1080 at 30 fps (the reference is 15 fps) so cuts can land on the audio onsets;
same duration (590 frames = 19.667 s); the reference audio stream is copied unchanged.
"""
# ---- playbook path config: set FOOTAGE_ROOT to the drive that holds UFCR_BACK and the b-roll ----
import os as _os
HOME = _os.path.expanduser("~")
FOOTAGE_ROOT = _os.environ.get("FOOTAGE_ROOT", "/Volumes/FOOTAGE")
# -------------------------------------------------------------------------------------------------

import os, sys, json, subprocess
import numpy as np, cv2

ROOT = os.path.expanduser("~/UFCR_36A_EDIT")
REF = f"{ROOT}/ref/ref.mp4"
YT = f"{ROOT}/assets/yt"
CACHE = f"{ROOT}/work/cache"
OUT = f"{ROOT}/out/UFCR_36A_REPTILE.mp4"
LOGO = f"{FOOTAGE_ROOT}/Editor/UFCR_BACK/assets/logo/ufcr_shield_real.png"
FONTS = os.path.expanduser("~/UFCR_STOCK/fonts")
W, H, FPS, N = 1920, 1080, 30, 590
os.makedirs(CACHE, exist_ok=True)

# ---------------------------------------------------------------- timeline
# Anchors: output frame (30 fps) -> reference frame (15 fps). Cuts kept where the reference cut sits within
# one output frame (33 ms) of the measured onset; others snapped to floor(onset * 30). See work/cuts.json.
ANCHORS = [(0, 0), (40, 20), (70, 34), (108, 54), (160, 80), (190, 95), (228, 114), (235, 117), (248, 124),
           (280, 138), (286, 143), (309, 153), (347, 173), (354, 178), (400, 200), (430, 215), (468, 234),
           (474, 237), (488, 244), (520, 258), (548, 273), (550, 274), (571, 285), (584, 292), (590, 295)]
AF = np.array([a for a, _ in ANCHORS], float); AR = np.array([r for _, r in ANCHORS], float)


def rof(f):
    """Reference frame (float) equivalent to output frame f."""
    return float(np.interp(f, AF, AR))


# Shots on output frames [a, b) with the pass they belong to.
SHOTS = [("eye", 0, 70, 1), ("foot", 70, 108, 1), ("sketch", 108, 166, 1), ("green", 166, 190, 1),
         ("mouth", 190, 228, 1), ("contrast", 228, 235, 1), ("lick", 235, 280, 1), ("cham", 280, 309, 1),
         ("foot", 309, 347, 2), ("glitch", 347, 354, 2), ("sketch", 354, 404, 2), ("green", 404, 430, 2),
         ("mouth", 430, 468, 2), ("contrast", 468, 474, 2), ("lick", 474, 520, 2), ("cham", 520, 550, 2),
         ("end", 550, 590, 2)]


def shot_of(f):
    for name, a, b, p in SHOTS:
        if a <= f < b:
            return name, a, b, p
    raise ValueError(f)


# ---------------------------------------------------------------- reference frames
_R = None
def ref_frame(k):
    global _R
    if _R is None:
        _R = np.load(f"{ROOT}/work/R.npy", mmap_mode="r")
    return np.asarray(_R[int(np.clip(round(k), 0, len(_R) - 1))])


# ---------------------------------------------------------------- source caches
# name: (file, t0, t1, fps, ffmpeg crop/scale filter or None, note)
SOURCES = {
    "eye":    (f"{YT}/KcILztm_jXM.mp4", 6.6, 9.9, 29.97, "crop=1320:760:480:120", "alligator eye blink (played reversed: the eye opens)"),
    "foot":   (f"{YT}/r5cqJTU5D5I.mp4", 127.05, 128.75, 29.97, "scale=1920:1080", "gecko toe pads on glass, on black"),
    "sketch": (f"{YT}/r5cqJTU5D5I.mp4", 62.7, 64.9, 29.97, None, "day gecko toes on glass (4K, for the line-art pan)"),
    "green":  (f"{YT}/aDDhzN07J7Q.mp4", 196.8, 198.0, 30, "scale=1920:1080", "house gecko head macro"),
    "mouth":  (f"{YT}/rsLEMvdby3g.mp4", 1.9, 3.6, 29.97, None, "tokay gecko gaping"),
    "lick":   (f"{YT}/CqueQGiZhU4.mp4", 33.6, 38.6, 29.97, None, "gecko licking its eye, macro slow motion"),
    "cham":   (f"{YT}/O4FyzYjlU5A.mp4", 18.6, 25.4, 5, None, "green anole changing colour (sampled at 5 fps = 6x)"),
}


def cache(name):
    path, t0, t1, fps, vf, _ = SOURCES[name]
    out = f"{CACHE}/{name}.npy"
    if os.path.exists(out):
        return np.load(out, mmap_mode="r")
    filt = [f"fps={fps}"] + ([vf] if vf else [])
    probe = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-i", path, "-frames:v", "1", "-vf", ",".join(filt),
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    h, w = cv2.imdecode(np.frombuffer(probe, np.uint8), 1).shape[:2]
    n = int(round((t1 - t0) * fps))
    arr = np.lib.format.open_memmap(out + ".tmp.npy", "w+", np.uint8, (n, h, w, 3))
    p = subprocess.Popen(["nice", "-n", "5", "ffmpeg", "-v", "error", "-ss", f"{t0}", "-i", path, "-t", f"{t1 - t0 + 0.2}",
                          "-vf", ",".join(filt), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    i = 0
    while i < n:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        arr[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3); i += 1
    p.stdout.close(); p.wait()
    arr.flush(); del arr
    a = np.load(out + ".tmp.npy", mmap_mode="r")[:i]
    np.save(out, a); os.remove(out + ".tmp.npy")
    print(f"cache {name}: {i} frames {w}x{h}")
    return np.load(out, mmap_mode="r")


def src_at(arr, idx):
    """Frame at fractional index idx (linear blend of the two neighbours)."""
    idx = float(np.clip(idx, 0, len(arr) - 1))
    i = int(np.floor(idx)); t = idx - i
    a = np.asarray(arr[i]).astype(np.float32)
    if t < 1e-3 or i + 1 >= len(arr):
        return a
    return a * (1 - t) + np.asarray(arr[i + 1]).astype(np.float32) * t


# ---------------------------------------------------------------- image helpers (float32 RGB, 0-255)
def place(img, scale, src_c, out_c=(W / 2, H / 2), rot=0.0, flip=False, border=cv2.BORDER_CONSTANT, size=(W, H)):
    """Scale/rotate img about src_c and put that point at out_c in a size frame."""
    if flip:
        img = img[:, ::-1]; src_c = (img.shape[1] - 1 - src_c[0], src_c[1])
    M = cv2.getRotationMatrix2D((float(src_c[0]), float(src_c[1])), rot, scale)
    M[0, 2] += out_c[0] - src_c[0]; M[1, 2] += out_c[1] - src_c[1]
    interp = cv2.INTER_AREA if scale < 0.8 else cv2.INTER_CUBIC
    return cv2.warpAffine(np.ascontiguousarray(img, dtype=np.float32), M, size, flags=interp, borderMode=border)


def gauss(img, s):
    return img if s <= 0.05 else cv2.GaussianBlur(img, (0, 0), s)


def lum(img):
    return img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114


def cdf_lut(src_px, ref_px, strength=1.0, smooth=2.0):
    """Per-channel histogram-matching LUT (3 x 256)."""
    lut = np.zeros((3, 256), np.float32)
    for c in range(3):
        sv = np.sort(src_px[:, c]); rv = np.sort(ref_px[:, c])
        sq = np.searchsorted(sv, np.arange(256), side="right") / len(sv)
        m = np.maximum.accumulate(np.interp(sq, np.linspace(0, 1, len(rv)), rv))
        m = cv2.GaussianBlur(m.astype(np.float32).reshape(1, -1), (0, 0), smooth).ravel()
        lut[c] = np.clip((1 - strength) * np.arange(256) + strength * m, 0, 255)
    return lut


def apply_lut(img, lut):
    x = np.clip(img, 0, 255)
    i = x.astype(np.int32); i = np.minimum(i, 254); t = x - i
    out = np.empty_like(x)
    for c in range(3):
        l = lut[c]; out[..., c] = l[i[..., c]] * (1 - t[..., c]) + l[i[..., c] + 1] * t[..., c]
    return out


def gmap_table(ref_img, mask=None, bins=96):
    """Brightness rank -> mean colour of the reference pixels at that rank."""
    px = ref_img.reshape(-1, 3).astype(np.float32)
    if mask is not None:
        px = px[mask.reshape(-1) > 0]
    L = px @ np.float32([.299, .587, .114]); order = np.argsort(L)
    return np.stack([px[c].mean(0) for c in np.array_split(order, bins)])


def apply_gmap(img, table, ref_rank=None):
    """Gradient map by brightness rank (ref_rank: optional precomputed sorted source luminance for stable ranks)."""
    L = lum(img)
    if ref_rank is None:
        ref_rank = np.sort(L.ravel()[:: max(1, L.size // 200000)])
    q = np.searchsorted(ref_rank, L.ravel()).reshape(L.shape) / len(ref_rank) * (len(table) - 1)
    lo = np.floor(q).astype(int); hi = np.minimum(lo + 1, len(table) - 1); f = (q - lo)[..., None]
    return table[lo] * (1 - f) + table[hi] * f


def motion_blur(img, dx, dy):
    n = int(round(max(abs(dx), abs(dy))))
    if n < 2:
        return img
    k = np.zeros((2 * n + 1, 2 * n + 1), np.float32)
    cv2.line(k, (int(n - dx / 2), int(n - dy / 2)), (int(n + dx / 2), int(n + dy / 2)), 1.0, 1)
    k /= k.sum()
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REPLICATE)


def screen(a, b):
    return 255 - (255 - np.clip(a, 0, 255)) * (255 - np.clip(b, 0, 255)) / 255


def ring_kernel(r, rim=0.35):
    """Bokeh kernel: a disc with a brighter rim (the reference's ring-shaped highlights)."""
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.sqrt(x * x + y * y) / r
    k = np.clip((1.02 - d) * 12, 0, 1) * (rim + (1 - rim) * np.clip((d - 0.7) / 0.25, 0, 1) * 2.5)
    return k / k.sum()


def bokeh(img, r, gain=1.6):
    """Lens blur with ring bokeh: highlights bloom into rings."""
    x = (np.clip(img, 0, 255) / 255.0) ** 2.2 * gain
    small = cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    b = cv2.filter2D(small, -1, ring_kernel(max(2, int(r / 2))), borderType=cv2.BORDER_REFLECT)
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip(b / gain, 0, 1) ** (1 / 2.2) * 255


def flare(img, x, y, amt, col=(150, 255, 190)):
    """Anamorphic lens flare: a hot core, a long horizontal streak and a faint vertical spike."""
    if amt <= 0.01:
        return img
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - x); dy = (yy - y)
    core = np.exp(-(dx ** 2 + dy ** 2) / (2 * 16 ** 2))
    glow = np.exp(-(dx ** 2 + dy ** 2) / (2 * 70 ** 2)) * 0.4
    streak = np.exp(-dy ** 2 / (2 * 4.0 ** 2)) * np.exp(-np.abs(dx) / 480) * 0.9
    streak2 = np.exp(-dy ** 2 / (2 * 14 ** 2)) * np.exp(-np.abs(dx) / 260) * 0.25
    spike = np.exp(-dx ** 2 / (2 * 2.0 ** 2)) * np.exp(-np.abs(dy) / 90) * 0.45
    m = (core * 1.2 + glow + streak + streak2 + spike) * amt
    c = np.float32(col)
    out = screen(img, np.clip(m[..., None] * c, 0, 255))
    return np.clip(out + np.clip(core[..., None] * amt * 255 - 60, 0, 255) * 0.5, 0, 255)


def edges(img, sig, k):
    """Find-edges: per-channel Sobel magnitude, max over channels (high = strong edge)."""
    g = gauss(img, sig)
    ex = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); ey = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    return np.clip(np.sqrt(ex ** 2 + ey ** 2).max(2) * k, 0, 255)


def grey3(g):
    return np.repeat(g[..., None], 3, 2).astype(np.float32)


# ---------------------------------------------------------------- audio-spectrum layer (the reference's waveform line)
_SPEC = None
def spectrum_heights():
    """Per output frame: 127 spike half-heights (px) across the line, a scrolling view of the reference audio's
    transients (half a second either side of the frame), like the reference's thin waveform line."""
    global _SPEC
    if _SPEC is not None:
        return _SPEC
    import wave
    w = wave.open(f"{ROOT}/work/audio.wav"); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hp = np.diff(x, prepend=0)                                  # transients stand out, sustained tones stay low
    env = np.abs(hp)
    span = int(0.5 * sr); cols = 127
    gmax = np.percentile(env, 99.97)
    hs = np.zeros((N, cols), np.float32)
    for k in range(N):
        c = int(k / FPS * sr)
        seg = env[max(0, c - span): c + span]
        seg = np.pad(seg, (max(0, span - c), 2 * span - len(seg) - max(0, span - c)))
        v = seg[: (len(seg) // cols) * cols].reshape(cols, -1).max(1) / gmax
        hs[k] = np.clip(v, 0, 1) ** 2.5 * 38
    _SPEC = hs
    return hs


def waveform_layer(img, f, amt=1.0, gain=1.0):
    """Thin centre line with thin spikes at the bottom centre, lighten blend (vanishes on bright frames)."""
    if amt <= 0.01:
        return img
    hs = np.minimum(spectrum_heights()[f] * gain, 46)
    lay = np.zeros((100, 400), np.float32)
    cv2.line(lay, (10, 50), (389, 50), 58, 1, cv2.LINE_AA)
    xs = np.linspace(10, 389, len(hs))
    for x0, h in zip(xs, hs):
        if h >= 1.0:
            cv2.line(lay, (int(round(x0)), int(50 - h)), (int(round(x0)), int(50 + h)), 70, 1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.6) * amt
    out = img.copy()
    roi = out[957:1057, 760:1160]
    np.maximum(roi, lay[..., None], out=roi)
    return out


# ---------------------------------------------------------------- shot: alligator eye (out 0-69)
EYE_Z = [1.0, 1.01, 1.019, 1.03, 1.041, 1.049, 1.06, 1.071, 1.078, 1.09, 1.102, 1.109, 1.121, 1.132, 1.139, 1.151,
         1.163, 1.169, 1.188, 1.293, 1.329, 1.353, 1.365, 1.372, 1.384, 1.397, 1.403, 1.423, 1.437, 1.444, 1.457,
         1.471, 1.446, 1.597]                     # cumulative zoom of the reference eye shot, per reference frame
EYE_C = (640.0, 344.0)                            # eye centre in the cached crop
_eye = {}


def eye_src_time(f):
    if f < 37:
        return 8.10 - f * 0.05 / 37               # half shut, the lid barely moving (reversed)
    if f < 43:
        return 8.05 - (f - 37) * 0.30 / 6         # the eye opens on the beat (reversed blink, ~2x)
    return 7.75 - (f - 43) / 29.97 * 0.8


def eye_setup():
    if _eye:
        return _eye
    a = cache("eye")
    closed = gauss(np.asarray(a[69]).astype(np.float32), 2)
    yy, xx = np.mgrid[0:a.shape[1], 0:a.shape[2]].astype(np.float32)
    prior = np.clip(1.25 - np.sqrt(((xx - EYE_C[0]) / 150) ** 2 + ((yy - EYE_C[1]) / 62) ** 2), 0, 1)
    prior = np.clip(prior * 4, 0, 1)
    # angular streaks for the iris (the reference's radial texture)
    rng = np.random.default_rng(36)
    ang = np.arctan2(yy - 347.0, xx - 667.0)
    nb = 240; noise = cv2.GaussianBlur(rng.random((1, nb)).astype(np.float32), (0, 0), 1.2).ravel()
    noise = (noise - noise.min()) / (noise.max() - noise.min())
    streak = 0.55 + 0.9 * np.interp((ang + np.pi) / (2 * np.pi) * nb, np.arange(nb), noise)
    rn = np.sqrt(((xx - EYE_C[0] - 8) / 112) ** 2 + ((yy - EYE_C[1]) / 100) ** 2)
    # background grade: the reference's dark teal skin, from the region outside its glowing iris
    R0 = ref_frame(26).astype(np.float32)
    ry, rx = np.mgrid[0:H, 0:W]
    out_iris = (((rx - 965) / 420.0) ** 2 + ((ry - 480) / 330.0) ** 2) > 1
    src = np.asarray(a[35]).astype(np.float32)
    lut = cdf_lut(src[::3, ::3].reshape(-1, 3), R0[out_iris][::7], 1.0, 3)
    _eye.update(a=a, closed=closed, prior=prior, streak=streak, rn=rn, lut=lut)
    return _eye


def iris_palette(rn, g):
    """g = 0 closed (red/orange glow), 1 open (green centre, yellow ring, red rim)."""
    red = np.stack([np.interp(rn, [0, .5, 1, 1.4], [255, 235, 150, 60]),
                    np.interp(rn, [0, .5, 1, 1.4], [90, 55, 20, 5]),
                    np.interp(rn, [0, .5, 1, 1.4], [30, 15, 5, 0])], -1)
    grn = np.stack([np.interp(rn, [0, .25, .5, .62, .78, .95, 1.15, 1.5], [20, 30, 60, 200, 235, 220, 170, 60]),
                    np.interp(rn, [0, .25, .5, .62, .78, .95, 1.15, 1.5], [90, 215, 235, 230, 205, 90, 25, 5]),
                    np.interp(rn, [0, .25, .5, .62, .78, .95, 1.15, 1.5], [40, 50, 45, 40, 30, 15, 8, 0])], -1)
    return red * (1 - g) + grn * g


EYE_OPEN_T = [7.6, 7.75, 7.9, 8.05, 8.2, 8.35, 8.5, 8.65, 8.8, 9.0]   # source time -> how open the eye is
EYE_OPEN_V = [1.0, 1.0, 0.85, 0.65, 0.45, 0.3, 0.18, 0.1, 0.05, 0.0]
EYE_P = (667.0, 347.0)                                                # pupil (slit) centre in the crop


def eye_lens(o, shape):
    """Visible eyeball: between the fixed upper lid arc and the lower lid, which rises as the eye shuts."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    u = np.clip(1 - ((xx - 650) / 112) ** 2, 0, 1) ** 0.5
    yu = 349 - 41 * u; yl = 349 + 41 * u
    ylo = yu + o * (yl - yu)
    m = np.clip((yy - yu + 1.5) / 3, 0, 1) * np.clip((ylo - yy + 1.5) / 3, 0, 1) * (u > 0)
    return gauss(m.astype(np.float32), 2.0), xx, yy


def render_eye(f):
    e = eye_setup(); a = e["a"]
    st = eye_src_time(f)
    src = src_at(a, (st - SOURCES["eye"][1]) * 29.97)
    r = rof(f)
    z = float(np.interp(r, np.arange(len(EYE_Z)), EYE_Z))
    scale = 1.85 * z
    o = float(np.interp(st, EYE_OPEN_T, EYE_OPEN_V))
    vis, xx, yy = eye_lens(o, src.shape[:2])
    g = float(np.clip((f - 39.0) / 1.5, 0, 1))
    rn = np.sqrt(((xx - EYE_P[0]) / 82) ** 2 + ((yy - EYE_P[1]) / 82) ** 2)
    Ls = lum(gauss(src, 1.2)); loc = gauss(Ls, 18) + 1
    detail = np.clip(Ls / loc, 0.6, 1.4) ** 0.8
    slit = 1 - 0.92 * np.exp(-((xx - EYE_P[0]) / (7 + 6 * o)) ** 2) * np.clip(1 - np.abs(yy - EYE_P[1]) / 46, 0, 1)
    col = iris_palette(rn, g) * (detail * e["streak"] * slit)[..., None] * 0.92
    bg = apply_lut(src, e["lut"]) * 0.9
    comp = bg * (1 - vis[..., None]) + col * vis[..., None]
    lit = col * vis[..., None]
    glow = gauss(lit, 14) * 0.35 + gauss(lit, 40) * 0.4
    halo = (gauss(vis, 24) * (1 - vis))[..., None] * np.float32([170, 14, 4]) * 1.3   # red rim glow outside the eye
    comp = screen(screen(comp, glow * (1 - 0.6 * vis[..., None])), halo)
    comp *= (1 - vis * (1 - slit) * 0.8)[..., None]
    out = place(comp, scale, EYE_P, (965.0, 478.0), border=cv2.BORDER_REFLECT)
    if r > 32.2:                                                # the reference's punch-in on the last frames
        out = np.clip(out * 1.18, 0, 255)
    return out


# ---------------------------------------------------------------- shot: gecko foot on black (out 70-107, 309-346)
FOOT_PADS = [((350, 180), (175, 170)), ((830, 670), (200, 175)), ((1680, 580), (190, 170))]
_foot = {}


def foot_setup():
    if _foot:
        return _foot
    a = cache("foot")
    src = np.asarray(a[20]).astype(np.float32)
    h, w = src.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pad = np.zeros((h, w), np.float32)
    for (cx, cy), (ax, ay) in FOOT_PADS:
        pad = np.maximum(pad, np.clip((1.15 - np.sqrt(((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2)) * 4, 0, 1))
    pad = gauss(pad, 18)
    L = lum(src); fg = L > 30
    R0 = ref_frame(45).astype(np.float32); RL = lum(R0)
    blue_m = (R0[..., 2] > R0[..., 0] + 25) & (RL > 25)
    org_m = (R0[..., 0] > R0[..., 2] + 30) & (RL > 25)
    _foot.update(a=a, pad=pad,
                 tb=gmap_table(R0, blue_m), to=gmap_table(R0, org_m),
                 rb=np.sort(L[fg & (pad > 0.5)]), ro=np.sort(L[fg & (pad < 0.5)]))
    return _foot


FOOT_X = [(48.0, 0), (49, -11), (50, -50), (51, -136), (52, -250), (53, -420), (54, -560)]


def foot_frame(idx, r):
    """Graded foot at source index idx, camera from reference frame r (first-pass numbering, 34-54)."""
    e = foot_setup()
    src = src_at(e["a"], idx)
    L = lum(src)
    fg = np.clip((L - 16) / 22, 0, 1)[..., None]
    lc = (L - gauss(L, 5)) * 2.2 * e["pad"]                       # bring out the lamellae stripes on the pads
    src = np.clip(src + lc[..., None], 0, 255)
    blue = apply_gmap(src, e["tb"], e["rb"]); org = apply_gmap(src, e["to"], e["ro"])
    pad = e["pad"][..., None]
    img = np.float32([8, 8, 12]) * (1 - fg) + fg * (blue * pad + org * (1 - pad))
    # camera: blur-in from a zoomed, defocused first frame, then still, then a whip to the left
    z = float(np.interp(r, [34, 34.5, 35, 35.6], [1.25, 1.12, 1.04, 1.0]))
    sig = float(np.interp(r, [34, 34.5, 35, 35.6], [22, 10, 4, 0]))
    xs = [p[0] for p in FOOT_X]; vs = [p[1] for p in FOOT_X]
    x = float(np.interp(r, xs, vs)); v = float(np.interp(r + 0.5, xs, vs) - np.interp(r - 0.5, xs, vs)) / 2
    z *= float(np.interp(r, [51, 54], [1.0, 1.08]))
    out = place(img, 1.02 * z, (960, 470), (960 + x, 520), flip=True, border=cv2.BORDER_REPLICATE)
    out = gauss(out, sig)
    if abs(v) > 3:
        out = motion_blur(out, v * 0.9, 0)
    return out


def render_foot(f):
    name, a, b, p = shot_of(f)
    r = rof(f) - (119 if p == 2 else 0)
    return foot_frame((f - a) * 29.97 / 30, r)


# ---------------------------------------------------------------- shot: white line-art toe pads (out 108-165, 354-403)
# per reference frame (first pass), how the content moved to the next frame (output px), from optical flow
SK_D = {54: (-250, -12), 55: (-128, -2), 56: (-66, 0), 57: (-33, 0), 58: (-12, 5), 59: (-156, 88), 60: (-113, 42),
        61: (-42, 23), 62: (-44, 51), 63: (-90, 84), 64: (-79, 90), 65: (-71, 99), 66: (-66, 61), 67: (-45, 37),
        68: (-28, 26), 69: (-15, 16), 70: (-12, 12), 71: (-11, 12), 72: (-12, 13), 73: (-10, 13), 74: (-11, 14),
        75: (-12, 16), 76: (-26, 44), 77: (-75, 110), 78: (-110, 150), 79: (-130, 170), 80: (-130, 170),
        81: (-130, 170), 82: (-130, 170)}
SK_R = np.arange(54, 84)
SK_CX = np.concatenate([[0], np.cumsum([SK_D[k][0] for k in range(54, 83)])]).astype(float)
SK_CY = np.concatenate([[0], np.cumsum([SK_D[k][1] for k in range(54, 83)])]).astype(float)
SK_W0 = (60.0, 1040.0)                          # window top-left in the 4K source at the first sketch frame
_sk = {}


def pass1(f):
    """Reference frame in first-pass numbering (the second pass repeats the first, 120 reference frames later)."""
    name, a, b, p = shot_of(f)
    r = rof(f)
    if p == 2 and name != "end":
        r -= 119 if name == "foot" else 120
    return r


def sketch_frame(r1):
    a = cache("sketch")
    idx = (r1 - 54) * 2 * 29.97 / 30
    cx = float(np.interp(r1, SK_R, SK_CX)); cy = float(np.interp(r1, SK_R, SK_CY))
    x0 = SK_W0[0] - cx; y0 = SK_W0[1] - cy
    i = int(np.clip(round(idx), 0, len(a) - 1))
    xi, yi = int(np.clip(x0, 0, a.shape[2] - W)), int(np.clip(y0, 0, a.shape[1] - H))
    crop = np.asarray(a[i, yi:yi + H, xi:xi + W]).astype(np.float32)
    e = edges(crop, 2.4, 1.15)
    g = 255 - e
    g = cv2.erode(g, np.ones((3, 3), np.uint8))
    g = g * (0.8 + 0.2 * np.clip(lum(crop) / 210, 0, 1))
    rng = np.random.default_rng(int(r1 * 10))
    if "blot" not in _sk:                        # soft grey blotches, like the reference's wet glass
        b0 = np.random.default_rng(5).random((2600, 4200)).astype(np.float32)
        _sk["blot"] = np.clip(1 - 0.5 * np.clip(gauss(b0, 40) * 9 - 4.0, 0, 1) - 0.25 * np.clip(gauss(b0, 9) * 5 - 2.2, 0, 1), 0, 1)
    bx, by = int(x0) % 2000, int(y0) % 1400
    g = g * (0.82 + 0.18 * _sk["blot"][by:by + H, bx:bx + W])
    g = g + gauss(rng.normal(0, 10, g.shape).astype(np.float32), 0.8)
    if "lut" not in _sk:
        R0 = ref_frame(64).astype(np.float32)
        _sk["lut"] = cdf_lut(grey3(g)[::3, ::3].reshape(-1, 3), R0[::3, ::3].reshape(-1, 3), 1.0, 2)
    out = apply_lut(grey3(np.clip(g, 0, 255)), _sk["lut"])
    sig = float(np.interp(r1, [54, 55, 56, 57], [14, 9, 4, 0]))
    return gauss(out, sig)


def match_stats(img, ref, s=1.0):
    m1 = img.reshape(-1, 3).mean(0); s1 = img.reshape(-1, 3).std(0) + 1e-3
    m2 = ref.reshape(-1, 3).mean(0); s2 = ref.reshape(-1, 3).std(0)
    out = (img - m1) * (s2 / s1) + m2
    return img * (1 - s) + out * s


def render_sketch(f):
    r1 = pass1(f)
    if r1 < 78:
        return sketch_frame(r1)
    # blur transition into the green line-art (reference 78-83)
    sig = float(np.interp(r1, [78, 79, 80, 81, 82, 83], [3, 18, 30, 30, 16, 0]))
    mix = float(np.interp(r1, [78, 79.5, 80.5, 82], [0, 0.15, 0.6, 1.0]))
    A = gauss(sketch_frame(min(r1, 79.5)), sig)
    B = gauss(green_frame(83.0), sig) if mix > 0 else A
    img = A * (1 - mix) + B * mix
    return match_stats(img, ref_frame(rof(f)).astype(np.float32), float(np.interp(r1, [78, 79, 82, 83], [0.3, 1, 1, 0.5])))


# ---------------------------------------------------------------- shot: green line-art gecko head with a flare (out 166-189, 404-429)
GREEN_EYE = (990.0, 720.0)                     # house gecko eye in the cached source
GREEN_COL = np.float32([95, 163, 90])
_gr = {}


def green_frame(r1):
    a = cache("green")
    idx = (r1 - 83) * 2
    src = src_at(a, idx)
    if "fade" not in _gr:
        h, w = src.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _gr["fade"] = np.clip((w - 30 - xx) / 260, 0, 1) * np.clip((h - 20 - yy) / 200, 0, 1) * \
            np.clip((xx - 10) / 120, 0, 1) * np.clip((yy - 10) / 120, 0, 1)
    L = lum(src)
    d1 = gauss(L, 1.1) - gauss(L, 3.2)
    line = np.clip((-d1 - 1.0) / 4.0, 0, 1)
    line = np.maximum(line, np.clip(edges(src, 1.4, 0.3) / 255 * 1.6 - 0.12, 0, 1))
    line *= _gr["fade"] * np.clip((L - 40) / 60, 0.3, 1)
    z = float(np.interp(r1, [92, 93, 94, 95], [1.0, 1.08, 1.18, 1.25]))
    line = place(line[..., None].repeat(3, 2), 0.86 * z, GREEN_EYE, (600.0, 420.0))[..., 0]
    img = GREEN_COL[None, None] * (1 - 0.8 * np.clip(line, 0, 1))[..., None]
    return img


GREEN_FLARE = [(89.5, 440, 355, 0.0), (90, 460, 355, 0.3), (91, 552, 356, 0.75), (92, 590, 355, 1.0),
               (93, 611, 359, 1.0), (94, 628, 364, 0.8), (95, 650, 370, 0.9), (96, 681, 388, 0.8),
               (97, 697, 400, 0.4), (98, 705, 405, 0.0)]


def flare_at(img, r1):
    ks = [p[0] for p in GREEN_FLARE]
    if r1 <= ks[0] or r1 >= ks[-1]:
        return img
    x = float(np.interp(r1, ks, [p[1] for p in GREEN_FLARE])); y = float(np.interp(r1, ks, [p[2] for p in GREEN_FLARE]))
    amt = float(np.interp(r1, ks, [p[3] for p in GREEN_FLARE]))
    col = (150, 255, 190) if r1 < 95 else (210, 255, 90)
    return flare(img, x, y, amt, col)


def render_green(f):
    r1 = pass1(f)
    img = green_frame(r1)
    if r1 >= 92.5:                               # darken and defocus into the bokeh frame
        img = gauss(img, float(np.interp(r1, [93, 94, 95], [1.5, 22, 30])))
        img = match_stats(img, ref_frame(rof(f)).astype(np.float32), float(np.interp(r1, [92.5, 93.5], [0.0, 1.0])))
    return flare_at(img, r1)


# ---------------------------------------------------------------- shot: tokay gaping, gold grade (out 190-234, 428-473)
MOUTH_EYE = (1110.0, 240.0)                     # tokay eye in the source (before the flip)
_mo = {}


def mouth_base(r1):
    """Tokay cut out on black (flipped to face left), keeping a dim hint of its perch, before grading."""
    a = cache("mouth")
    if "m" not in _mo:
        _mo["m"] = np.load(f"{CACHE}/mouth_mask.npy", mmap_mode="r")
    idx = (r1 - 95) * 2 * 29.97 / 30
    i = int(np.clip(round(idx), 0, len(a) - 1))
    src = np.asarray(a[i]).astype(np.float32)
    m = np.asarray(_mo["m"][i]).astype(np.float32) / 255
    m = np.clip((m - 0.15) / 0.7, 0, 1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    h = src.shape[0]
    perch = np.clip((np.arange(h, dtype=np.float32) - 700) / 300, 0, 1)[:, None] * 0.35 + 0.06
    keep = np.maximum(m, perch * (1 - m))
    img = src * keep[..., None]
    return place(img, 1.15, MOUTH_EYE, (640.0, 375.0), flip=True)


def mouth_graded(r1):
    img = mouth_base(r1)
    if "lut" not in _mo:
        R0 = ref_frame(105).astype(np.float32)
        _mo["lut"] = cdf_lut(img[::3, ::3].reshape(-1, 3), R0[::3, ::3].reshape(-1, 3), 1.0, 2)
        _mo["tab"] = gmap_table(R0, bins=128)
        _mo["rank"] = np.sort(lum(img)[::2, ::2].ravel())
    Ls = lum(img)
    loc = (Ls - gauss(Ls, 5)) * 1.2
    g = apply_gmap(np.clip(img + loc[..., None], 0, 255), _mo["tab"], _mo["rank"])
    out = apply_lut(img, _mo["lut"]) * 0.3 + g * 0.7
    Lo = lum(out)[..., None]
    out = Lo + (out - Lo) * 1.35                   # the reference's richer gold
    return 255 * np.clip(out / 255, 0, 1) ** 1.2


def render_mouth(f):
    r1 = pass1(f)
    if r1 < 96:                                   # the bokeh frame between the green line-art and the gecko
        img = bokeh(mouth_graded(96.0), 46, gain=2.4)
        img = match_stats(img, ref_frame(rof(f)).astype(np.float32), 0.7)
    else:
        img = mouth_graded(r1)
    return flare_at(img, r1)


def render_contrast(f):
    r1 = pass1(f)
    img = mouth_base(r1)
    if "tab2" not in _mo:
        R0 = ref_frame(115).astype(np.float32)
        _mo["tab2"] = gmap_table(R0, bins=128)
        _mo["rank2"] = np.sort(lum(img)[::2, ::2].ravel())
    Ls = lum(img)
    loc = (Ls - gauss(Ls, 4)) * 2.5
    return apply_gmap(np.clip(img + loc[..., None], 0, 255), _mo["tab2"], _mo["rank2"])


# ---------------------------------------------------------------- shot: gecko licking its eye (out 235-279, 474-519)
LICK_EYE = (840.0, 435.0)
_lk = {}


def lick_idx(r1):
    if r1 < 124:                                   # the tongue sweep, sped up ~5x from the slow-motion source
        return float(np.interp(r1, [117, 124], [18, 90]))
    return 90 + (r1 - 124) * 2 * 29.97 / 30


def render_lick(f):
    r1 = pass1(f)
    a = cache("lick")
    src = src_at(a, lick_idx(r1))
    if "tab" not in _lk:
        s0 = np.asarray(a[100]).astype(np.float32)
        _lk["tab"] = gmap_table(ref_frame(128).astype(np.float32), bins=128)
        _lk["rank"] = np.sort(lum(s0)[::2, ::2].ravel())
    Ls = lum(src)
    loc = (Ls - gauss(Ls, 6)) * 1.4 + (Ls - gauss(Ls, 40)) * 0.5   # local contrast so the scales read like the reference
    img = apply_gmap(np.clip(src + loc[..., None], 0, 255), _lk["tab"], _lk["rank"])
    # keep the tongue pink (the gradient map would turn it gold); the eye itself is excluded
    if "eyem" not in _lk:
        yy, xx = np.mgrid[0:src.shape[0], 0:src.shape[1]].astype(np.float32)
        _lk["eyem"] = (np.hypot(xx - LICK_EYE[0], yy - LICK_EYE[1]) > 285).astype(np.float32)
    if "plate" not in _lk:                         # the camera is locked off: the tongue is what differs from a clean frame
        _lk["plate"] = gauss(np.asarray(a[100]).astype(np.float32), 3)
    sb = gauss(src, 3)
    diff = np.abs(sb - _lk["plate"]).max(2)
    redness = sb[..., 0] - 0.5 * (sb[..., 1] + sb[..., 2])
    tm = np.clip((diff - 30) / 30, 0, 1) * np.clip((redness - 20) / 30, 0, 1) * np.clip((Ls - 45) / 25, 0, 1)
    tm *= _lk["eyem"]
    tm = cv2.morphologyEx(np.clip(tm * 1.6, 0, 1), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    tm = gauss(tm, 5)[..., None]
    t = np.clip((Ls + loc * 0.5 - 30) / 150, 0, 1)[..., None]
    pink = np.float32([140, 55, 75]) * (1 - t) + np.float32([252, 190, 200]) * t
    img = img * (1 - tm) + pink * tm
    z = 1.25 * float(np.interp(r1, [123.3, 124, 124.7], [1.0, 1.05, 1.0]))
    z *= float(np.interp(r1, [135.5, 136.5, 137.5], [1.0, 1.04, 1.12]))
    out = place(img, z, LICK_EYE, (1350.0, 400.0 + (r1 - 124) * 1.5), flip=True, border=cv2.BORDER_REFLECT)
    sig = float(np.interp(r1, [135.5, 136.5, 137.5], [0, 5, 14]))
    return gauss(out, sig)


# ---------------------------------------------------------------- shot: posterised cyan/pink green anole (out 280-308, 520-549)
CHAM_EYE = (1110.0, 225.0)
# posterise palette by brightness rank inside the animal: dark brown, gold, cyan, pink, pale pink (as the reference)
CHAM_PAL = np.float32(np.concatenate([np.tile([[45, 28, 18]], (12, 1)), np.tile([[170, 125, 60]], (12, 1)),
                                      np.tile([[70, 205, 222]], (28, 1)), np.tile([[238, 158, 176]], (30, 1)),
                                      np.tile([[252, 222, 214]], (18, 1))]))                      # anole eye in the source (faces right; flipped to face left)
_ch = {}


def deborder(img, n=4):
    img = img.copy()
    img[:n] = img[n]; img[-n:] = img[-n - 1]; img[:, :n] = img[:, n:n + 1]; img[:, -n:] = img[:, -n - 1:-n]
    return img


def cham_frame(r1):
    a = cache("cham")
    idx = (r1 - 138) * (len(a) - 1) / 15.0       # the colour change, about 3.4x real time
    src = deborder(src_at(a, idx))
    if "mk" not in _ch:
        _ch["mk"] = np.load(f"{CACHE}/cham_mask.npy", mmap_mode="r")
    i = int(np.clip(round(idx), 0, len(a) - 1))
    m = gauss(np.clip((np.asarray(_ch["mk"][i]).astype(np.float32) / 255 - 0.2) / 0.6, 0, 1), 2)
    if "tg" not in _ch:
        R0 = ref_frame(146).astype(np.float32)
        cyan = (R0[..., 2] > R0[..., 0] + 40) & (R0[..., 1] > R0[..., 0] + 40)
        _ch["tg"] = gmap_table(R0, ~cyan, bins=128)
        _ch["tb"] = gmap_table(R0, cyan, bins=64)
        mid = len(a) // 2
        s0 = deborder(np.asarray(a[mid]).astype(np.float32)); m0 = np.asarray(_ch["mk"][mid]) > 128
        L0 = lum(s0)
        q0 = np.round(gauss(L0, 1.5) / 16.0) * 16.0 + (L0 - gauss(L0, 6)) * 3.0
        _ch["rg"] = np.sort(q0[m0][::2]); _ch["rb"] = np.sort(gauss(L0, 6)[~m0][::4])
    L = lum(src)
    # anole: posterised contour bands with the reference's warm head / pink-cyan body colours
    q = np.round(gauss(L, 1.5) / 16.0) * 16.0 + (L - gauss(L, 6)) * 3.0
    rk = np.searchsorted(_ch["rg"], q.ravel()).reshape(q.shape) / len(_ch["rg"])
    g = cv2.filter2D(np.ascontiguousarray(CHAM_PAL[np.clip((rk * 99).astype(int), 0, 99)]), -1, np.ones((3, 3), np.float32) / 9)
    Ls = lum(src)[..., None]
    vivid = np.clip(Ls + (src - Ls) * 2.2, 0, 255)          # the anole's own colour change shows through
    g = g * 0.8 + vivid * 0.2
    # background: smooth cyan with wavy darker contour lines
    Lb = gauss(L, 6)
    lv = Lb / 5.5
    ripple = np.abs(lv - np.round(lv))
    lines = np.clip((0.12 - ripple) / 0.12, 0, 1)
    bgc = apply_gmap(grey3(Lb), _ch["tb"], _ch["rb"])
    bgc = bgc * (1 - 0.12 * lines[..., None])
    img = bgc * (1 - m[..., None]) + g * m[..., None]
    halo = gauss(m, 10) * (1 - m)                     # thin dark-cyan outline around the animal, as in the reference
    img *= (1 - 0.25 * halo)[..., None]
    drift = (r1 - 143) * np.float32([2.0, 4.0])
    out = place(img, 1.55, CHAM_EYE, (760.0 + drift[0], 390.0 + drift[1]), flip=True, border=cv2.BORDER_REFLECT)
    sig = float(np.interp(r1, [138, 140, 141, 142, 143], [70, 55, 22, 6, 0]))
    return gauss(out, sig)


def render_cham(f):
    r1 = pass1(f)
    if r1 >= 151.5 and shot_of(f)[3] == 2:       # second pass: blur-out into the end card (reference 271-273)
        k = float(np.interp(r1, [151, 152, 153], [0, 18, 40]))
        img = gauss(cham_frame(r1), k)
        return img * float(np.interp(r1, [151, 152.5, 153], [1, 0.6, 0.08]))
    img = cham_frame(r1)
    if r1 > 150:                                  # the reference softens and flattens before the cut
        img = gauss(img, float(np.interp(r1, [150, 152, 153], [0, 5, 8])))
        img = match_stats(img, ref_frame(rof(f)).astype(np.float32), float(np.interp(r1, [150, 152], [0, 0.6])))
    return img


# ---------------------------------------------------------------- shot: foot echo before the second sketch (out 347-353)
def render_glitch(f):
    r = rof(f)                                    # reference 173-178
    t = float(np.clip((r - 173) / 4.5, 0, 1))
    base = foot_frame(18.0, 40.0)
    off = 420 * (1 - t) ** 1.5
    A = np.roll(base, int(off), axis=1); B = np.roll(base, -int(off * 0.35), axis=1)
    img = A * 0.55 + B * 0.55 if off > 8 else base
    return gauss(img, 26 * (1 - t) ** 1.2)


# ---------------------------------------------------------------- end card: the UFCR gator shield in the reference's glow (out 550-589)
_end = {}


def end_layers():
    if _end:
        return _end
    from PIL import Image, ImageDraw, ImageFont
    lg = Image.open(LOGO).convert("RGBA")
    hh = 370; ww = int(lg.size[0] * hh / lg.size[1])
    lg = lg.resize((ww, hh), Image.LANCZOS)
    canvas = np.zeros((H, W, 4), np.float32)
    x0, y0 = 960 - ww // 2, 500 - hh // 2                     # shield spans y 315-685
    canvas[y0:y0 + hh, x0:x0 + ww] = np.asarray(lg).astype(np.float32)
    # JOIN UFCR below the shield (clear gap, never touching it)
    txt = Image.new("L", (W, H), 0); d = ImageDraw.Draw(txt)
    font = ImageFont.truetype(f"{ROOT}/assets/fonts/ArchivoBlack-Regular.ttf", 46)
    word = "JOIN UFCR"; sp = 9
    widths = [d.textlength(ch, font=font) for ch in word]
    tw = sum(widths) + sp * (len(word) - 1); x = 960 - tw / 2
    for ch, wch in zip(word, widths):
        d.text((x, 735), ch, font=font, fill=255); x += wch + sp
    t = np.asarray(txt).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    panel = np.zeros((H, W), np.float32)
    inside = (xx >= 555) & (xx < 1365)
    rad = np.sqrt(((xx - 960) / 520) ** 2 + ((yy - 520) / 620) ** 2)
    panel[inside] = np.clip(17 * (1.05 - rad[inside]) + 3, 2, 17)[...]
    _end.update(logo=canvas[..., :3], a=canvas[..., 3:] / 255, text=t, panel=panel)
    return _end


def render_end(f):
    e = end_layers()
    r = rof(f)
    k = float(np.interp(f, [550, 551, 552, 553], [9, 5, 2.2, 1.2]))          # blur-in, then the soft glow
    a = gauss(e["a"][..., 0], k)[..., None]
    logo = gauss(e["logo"] * e["a"], k) / np.maximum(gauss(e["a"][..., 0], k)[..., None], 1e-3)
    mark = logo * 0.86 * a
    halo = gauss(e["a"][..., 0], 16) * 70 + gauss(e["a"][..., 0], 45) * 45
    tx = gauss(e["text"], k * 0.6 + 0.4)
    txt_halo = gauss(e["text"], 9) * 60
    bg = grey3(e["panel"])
    img = bg * (1 - a) + mark
    img = screen(img, grey3(halo + txt_halo))
    img = img * (1 - tx[..., None]) + np.float32([225, 225, 225]) * tx[..., None]
    fade = float(np.interp(f, [574, 588, 589], [1.0, 0.1, 0.05]))
    img *= fade
    # the reference's horizontal tear glitches (snapped to the onsets)
    if f in (571, 575, 584):
        rng = np.random.default_rng(f)
        out = img.copy()
        for y in range(380, 720, 4):
            sh = int(rng.normal(0, 16 if f != 575 else 8))
            out[y:y + 4] = np.roll(img[y:y + 4], sh, axis=1)
        out[..., 0] = np.roll(out[..., 0], 6, axis=1); out[..., 2] = np.roll(out[..., 2], -6, axis=1)
        smear = cv2.blur(out, (41, 1))
        img = out * 0.7 + smear * 0.3
    return img


# ---------------------------------------------------------------- frame dispatcher and tests
def render_frame(f):
    name, a, b, p = shot_of(f)
    fn = globals().get(f"render_{name}")
    img = fn(f) if fn else np.zeros((H, W, 3), np.float32)
    img = waveform_layer(img, f, gain=1.6 if f >= 550 else 1.0)
    return np.clip(img, 0, 255).astype(np.uint8)


def test(*fs):
    os.makedirs(f"{ROOT}/work/test", exist_ok=True)
    for s in fs:
        f = int(s)
        ours = render_frame(f)
        ref = ref_frame(rof(f))
        both = np.concatenate([cv2.resize(ref, (960, 540), interpolation=cv2.INTER_AREA),
                               cv2.resize(ours, (960, 540), interpolation=cv2.INTER_AREA)], 1)
        cv2.putText(both, f"ref {rof(f):.1f}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 0), 2)
        cv2.putText(both, f"ours {f}", (968, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 0), 2)
        cv2.imwrite(f"{ROOT}/work/test/t{f:03d}.jpg", both[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        cv2.imwrite(f"{ROOT}/work/test/full{f:03d}.jpg", ours[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("ok", fs)


def sheet(*fs):
    """Stack test comparisons into one image work/test/sheet.jpg."""
    ims = [cv2.imread(f"{ROOT}/work/test/t{int(s):03d}.jpg") for s in fs]
    ims = [cv2.resize(i, (1280, 360)) for i in ims if i is not None]
    cv2.imwrite(f"{ROOT}/work/test/sheet.jpg", np.concatenate(ims), [cv2.IMWRITE_JPEG_QUALITY, 85])


# ---------------------------------------------------------------- full render and encode
FRAMES = f"{ROOT}/work/frames.npy"


def render_part(i, n, a=0, b=N):
    i, n, a, b = int(i), int(n), int(a), int(b)
    arr = np.load(FRAMES, mmap_mode="r+")
    for f in range(a + i, b, n):
        arr[f] = render_frame(f)
        if f % 40 == i:
            print(f"part {i}: frame {f}", flush=True)
    arr.flush()


def render(*args):
    if not (args and args[0] == "encode-only"):
        np.lib.format.open_memmap(FRAMES, "w+", np.uint8, (N, H, W, 3)).flush()
        procs = [subprocess.Popen(["nice", "-n", "5", sys.executable, __file__, "render_part", str(i), "2"]) for i in range(2)]
        for p in procs:
            p.wait()
        assert all(p.returncode == 0 for p in procs), "a render worker failed"
    encode()


def rerender(*ranges):
    """Re-render output frame ranges ("a-b", end exclusive) into the existing frame store with 2 workers, then encode."""
    for rg in ranges:
        a, b = rg.split("-")
        procs = [subprocess.Popen(["nice", "-n", "5", sys.executable, __file__, "render_part", str(i), "2", a, b])
                 for i in range(2)]
        for p in procs:
            p.wait()
        assert all(p.returncode == 0 for p in procs), "a render worker failed"
    encode()


def encode():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    arr = np.load(FRAMES, mmap_mode="r")
    cmd = ["nice", "-n", "5", "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", REF, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
           "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(np.ascontiguousarray(arr[f]).tobytes())
    p.stdin.close(); p.wait()
    print("wrote", OUT)


# ---------------------------------------------------------------- review sheet
def review():
    """work/review.png: reference (left) and ours (right) at the middle of every shot, labelled with frame ranges."""
    arr = np.load(FRAMES, mmap_mode="r")
    tiles = []
    for name, a, b, p in SHOTS:
        m = (a + b) // 2
        if name == "end":
            m = 562
        ref = cv2.resize(ref_frame(rof(m)), (480, 270), interpolation=cv2.INTER_AREA)
        if name == "end":                         # the reference creator's mark is not reproduced here
            ref = ref.copy(); ref[95:190, 160:330] = cv2.GaussianBlur(ref[95:190, 160:330], (0, 0), 14)
        ours = cv2.resize(np.asarray(arr[m]), (480, 270), interpolation=cv2.INTER_AREA)
        row = np.concatenate([ref, np.zeros((270, 6, 3), np.uint8), ours], 1).copy()
        lab = f"{name} p{p}  ref {rof(a):.0f}-{rof(b) - 0.5:.0f} at 15fps | ours {a}-{b - 1} at 30fps (mid {m})"
        cv2.rectangle(row, (0, 0), (966, 22), (0, 0, 0), -1)
        cv2.putText(row, lab, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1, cv2.LINE_AA)
        tiles.append(row)
    cols = 2
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.concatenate([t for pair in zip(tiles[i:i + cols], [np.zeros((270, 12, 3), np.uint8)] * cols) for t in pair], 1)
            for i in range(0, len(tiles), cols)]
    sheet = np.concatenate([np.concatenate([r, np.zeros((10, r.shape[1], 3), np.uint8)]) for r in rows])
    cv2.imwrite(f"{ROOT}/work/review.png", sheet[..., ::-1])
    print("wrote work/review.png", sheet.shape)


# ================================================================ main (kept at the end of the file)
def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "render"
    if cmd == "cache":
        for k in (sys.argv[2:] or SOURCES):
            cache(k)
    elif cmd in globals() and callable(globals()[cmd]):
        globals()[cmd](*sys.argv[2:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
