# Image prep for the study set. One palette across everything:
#   NAVY #13204a   ORANGE #f0562a   CREAM #efe8da   INK #121212
import sys, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, '/Users/YOU/UFCR_FRAC_POSTER')
import frac

S = '/Users/YOU/FCR_LETTERHEAD/study/'
V = '/Users/YOU/FCR_LETTERHEAD/vibe/'
NAVY, ORANGE, CREAM, INK = '#13204a', '#f0562a', '#efe8da', '#121212'


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def load(p):
    return np.array(Image.open(p).convert('RGBA')).astype(np.float32) / 255


def save(a, p):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), 'RGBA' if a.shape[2] == 4 else 'RGB').save(p)


def tone(rgb, mask=None, lo=2, hi=98, gamma=1.0, s=0.0):
    """Luminance, normalised on the subject's own percentiles, with an optional S-curve."""
    L = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    vals = L[mask > 0.5] if mask is not None else L.ravel()
    a, b = np.percentile(vals, lo), np.percentile(vals, hi)
    L = np.clip((L - a) / (b - a), 0, 1) ** gamma
    if s: L = L + s * (L - 0.5) * (1 - np.abs(2 * L - 1))
    return np.clip(L, 0, 1)


def gradient_map(L, stops):
    ts = np.array([t for t, _ in stops], np.float32); cs = np.array([hexc(c) for _, c in stops])
    return np.stack([np.interp(L, ts, cs[:, k]) for k in range(3)], -1)


def grain(img, amt, seed=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amt, img.shape[:2]).astype(np.float32)[..., None]
    return np.clip(img + n, 0, 1)


def resize(a, w=None, h=None):
    H, W = a.shape[:2]
    if w and not h: h = round(H * w / W)
    if h and not w: w = round(W * h / H)
    return cv2.resize(a, (int(w), int(h)), interpolation=cv2.INTER_AREA)


def screen(L, cell, angle=45, ss=3):
    """Clean round-dot AM screen. Returns ink coverage 0..1 (1 = ink)."""
    H, W = L.shape
    Ls = cv2.resize(L, (W * ss, H * ss), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:H * ss, 0:W * ss].astype(np.float32) / ss
    t = np.radians(angle)
    u = (xx * np.cos(t) + yy * np.sin(t)) / cell; v = (-xx * np.sin(t) + yy * np.cos(t)) / cell
    fu, fv = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    d = np.sqrt(fu ** 2 + fv ** 2) / 0.7071          # 0 at dot centre .. 1 at cell corner
    ink = (d < np.sqrt(np.clip(1 - Ls, 0, 1))).astype(np.float32)     # dark = big dot
    return cv2.resize(ink, (W, H), interpolation=cv2.INTER_AREA)


# 1. Alexander, smooth navy duotone on cream (the paper colour), cut-out alpha kept
def alexander_duo():
    a = load(S + 'cut/alexander.png'); a = resize(a, h=1500)
    L = tone(a[..., :3], a[..., 3], lo=1.5, hi=99.0, gamma=1.35, s=0.6)
    rgb = gradient_map(L, [(0, '#0e1838'), (0.42, '#4a5680'), (0.78, '#c9c3bd'), (1, CREAM)])
    rgb = grain(rgb, 0.035, 3)
    save(np.dstack([rgb, a[..., 3]]), S + 'art/alexander_duo.png')


# 2. Capitol: building monotone navy to cream, keyed sky replaced by a designed dusk gradient
def capitol():
    a = load(V + 'cut/capitol.png')
    L = tone(a[..., :3], a[..., 3], lo=1, hi=99.7, gamma=1.15, s=0.25)
    rgb = gradient_map(L, [(0, '#0b1433'), (0.45, '#3d4a78'), (0.8, '#d9c9b4'), (1, '#f6ead8')])
    rgb = grain(rgb, 0.03, 5)
    save(np.dstack([rgb, a[..., 3]]), S + 'art/capitol_mono.png')


# 3. Antinous and David as black ink halftone with transparent paper (for a two-colour riso look)
def ink_halftone(src, out, h, cell, angle=45, gamma=1.0, lo=2, hi=98, s=0.2, relight=0.0):
    a = load(src); a = resize(a, h=h)
    L = tone(a[..., :3], a[..., 3], lo=lo, hi=hi, gamma=gamma, s=s)
    if relight:
        x = np.linspace(0, 1, L.shape[1], dtype=np.float32)[None, :]
        L = L * (1 - relight * np.clip((x - 0.35) / 0.6, 0, 1))
    ink = screen(L, cell, angle)
    ink = np.maximum(ink, (L < 0.06).astype(np.float32))
    al = ink * a[..., 3]
    save(np.dstack([np.zeros(L.shape + (3,), np.float32) + hexc(INK), al]), out)


if __name__ == '__main__':
    alexander_duo(); print('alexander')
    capitol(); print('capitol')
    ink_halftone('/Users/YOU/UFCR_FRAC_POSTER/cut/antinous.png', S + 'art/antinous_ink.png', 1500, 7.0, gamma=1.15, s=0.3, relight=0.35)
    print('antinous')
    ink_halftone(V + 'cut/david.png', S + 'art/david_ink.png', 900, 6.0, gamma=1.1, s=0.25)
    print('david')
