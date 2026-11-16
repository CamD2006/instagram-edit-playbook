# Faint asset layers for the CRA-format releases (UFCR poster DNA, kept quiet behind the copy).
# Every faint asset is one colour at low opacity: cream on dark versions, navy on the cream version.
# Writes art/f_<v>_under.png (opaque: field, glows, faint sun) and art/f_<v>_over.png (RGBA, above the stripes).
import sys, math, numpy as np, cv2
from PIL import Image
sys.argv = sys.argv[:1] + sys.argv[1:]
exec(open('/Users/YOU/FCR_LETTERHEAD/study/prep.py').read().split("if __name__")[0])
sys.path.insert(0, '/Users/YOU/UFCR_FRAC_POSTER')
import frac

W, H = 1350, 1688
FC = '/Users/YOU/UFCR_FRAC_POSTER/cut/'


def field(stops, glows=(), seed=1, g=0.02):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ts = np.array([t for t, _ in stops], np.float32); cs = np.array([hexc(c) for _, c in stops])
    img = np.stack([np.interp(yy[:, 0] / H, ts, cs[:, k]) for k in range(3)], -1)[:, None, :].repeat(W, 1).astype(np.float32)
    for col, cx, cy, rx, ry, k in glows:
        w = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None] * k
        img = img * (1 - w) + hexc(col) * w
    return grain(img, g, seed)


def over(dst, src, x, y, op=1.0):
    """Alpha-over src (h,w,4) onto RGBA or RGB dst at (x,y)."""
    x, y = int(round(x)), int(round(y)); h, w = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; sa = s[..., 3:4] * op
    d = dst[y0:y1, x0:x1]
    if dst.shape[2] == 3:
        dst[y0:y1, x0:x1] = d * (1 - sa) + s[..., :3] * sa
    else:
        da = d[..., 3:4]; oa = sa + da * (1 - sa)
        dst[y0:y1, x0:x1, :3] = (s[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
        dst[y0:y1, x0:x1, 3:4] = oa
    return dst


def mono(alpha, color):
    return np.dstack([np.zeros(alpha.shape + (3,), np.float32) + hexc(color), alpha])


def sun(d, c0, c1, stripes=0):
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32) / d
    t = np.clip(yy * 0.8 + xx * 0.2, 0, 1)[..., None]
    col = hexc(c0) * (1 - t) + hexc(c1) * t
    a = np.clip((0.5 - np.sqrt((xx - .5) ** 2 + (yy - .5) ** 2)) * d, 0, 1)
    if stripes:
        for i in range(stripes):
            y0 = 0.58 + i * (0.40 / stripes); th = 0.008 + i * 0.009
            a = a * (1 - ((yy >= y0) & (yy < y0 + th)))
    return np.dstack([col, a])


def screen_of(path, h=None, w=None, cell=7.0, light=True, gamma=1.0, s=0.3, relight=0.0, angle=45):
    a = load(path); a = resize(a, w=w, h=h)
    L = tone(a[..., :3], a[..., 3], lo=2, hi=98, gamma=gamma, s=s)
    if relight:
        x = np.linspace(0, 1, L.shape[1], dtype=np.float32)[None, :]
        L = L * (1 - relight * np.clip((x - 0.35) / 0.6, 0, 1))
    cov = screen(1 - L if light else L, cell, angle)
    return cov * a[..., 3]


def lum_alpha(path, w, light=True, gamma=1.2, crop=None):
    """Photo as a one-colour ghost: alpha follows brightness (light) or darkness."""
    a = load(path)
    if crop:
        hh, ww = a.shape[:2]; x0, y0, x1, y1 = crop; a = a[int(y0 * hh):int(y1 * hh), int(x0 * ww):int(x1 * ww)]
    a = resize(a, w=w)
    L = tone(a[..., :3], a[..., 3], lo=1, hi=99.5, gamma=gamma)
    return (L if light else 1 - L) * a[..., 3]


def silhouette(path, w=None, h=None, flip=False):
    a = load(path); a = resize(a, w=w, h=h)
    al = a[..., 3]
    return al[:, ::-1] if flip else al


def lines(fn, width=2):
    lay = np.zeros((H * 2, W * 2), np.uint8); fn(lay, width * 2)
    return cv2.resize(lay, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def circles(specs):
    def d(lay, w):
        for cx, cy, r in specs: cv2.circle(lay, (int(2 * cx), int(2 * cy)), int(2 * r), 255, w, cv2.LINE_AA)
    return d


def pluses(pts, size=12):
    def d(lay, w):
        for x, y in pts:
            cv2.line(lay, (int(2 * (x - size)), int(2 * y)), (int(2 * (x + size)), int(2 * y)), 255, w, cv2.LINE_AA)
            cv2.line(lay, (int(2 * x), int(2 * (y - size))), (int(2 * x), int(2 * (y + size))), 255, w, cv2.LINE_AA)
    return d


def dotgrid(x0, y0, nx, ny, step=18, r=2.6):
    def d(lay, w):
        for i in range(nx):
            for j in range(ny): cv2.circle(lay, (int(2 * (x0 + i * step)), int(2 * (y0 + j * step))), int(2 * r), 255, -1, cv2.LINE_AA)
    return d


def florida(x0, y0, w):
    pts = frac.florida_pts(x0, y0, w)
    def d(lay, ww): cv2.polylines(lay, [np.int32(pts * 2)], True, 255, ww, cv2.LINE_AA)
    return d


STAR = [(0, -100), (23.5, -32.4), (95.1, -30.9), (38, 12.4), (58.8, 80.9), (0, 40), (-58.8, 80.9), (-38, 12.4), (-95.1, -30.9), (-23.5, -32.4)]
def stars(spec):
    lay = np.zeros((H * 2, W * 2), np.uint8)
    for cx, cy, s, rot in spec:
        c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        p = np.int32([((cx + (x * c - y * sn) * s / 100) * 2, (cy + (x * sn + y * c) * s / 100) * 2) for x, y in STAR])
        cv2.fillPoly(lay, [p], 255, cv2.LINE_AA)
    return cv2.resize(lay, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def shard_mono(pts, color, seed, poly=2, glitch=8):
    """Crystal shard, textured but reduced to one colour (luminance -> alpha)."""
    s, (x, y) = frac.shard(pts, poly=poly, glitch=glitch, seed=seed, alpha=1.0, block=5)
    L = s[..., :3].mean(2)
    L = (L - L.min()) / max(1e-6, L.max() - L.min())
    al = s[..., 3] * (0.35 + 0.65 * L)
    return mono(al, color), x, y


CRA_STARS = [(470, 92, 90, 0), (1260, 330, 130, -12), (130, 1130, 115, 8), (470, 1500, 125, 0), (1080, 1520, 140, -6), (860, 760, 80, 0)]


# ---------------------------------------------------------------- versions
def v_sunrise():
    """Navy, with the FRAC sun, David, ring, the Capitol on a faint orange horizon."""
    C = '#f4efe6'
    under = field([(0, '#0e1840'), (0.55, '#131c4c'), (0.82, '#1d1d52'), (1, '#2a1d4e')],
                  glows=[('#f0562a', 1010, 860, 520, 520, 0.16), ('#f0562a', 675, 1760, 900, 320, 0.30), ('#7a2b8a', 120, 700, 380, 520, 0.10)], seed=3)
    over(under, sun(760, '#f0562a', '#ffb347', stripes=7), 1010 - 380, 860 - 380, 0.24)
    ov = np.zeros((H, W, 4), np.float32)
    over(ov, mono(lines(circles([(1010, 860, 452), (1010, 860, 520), (1060, 900, 610)]), 2) , C), 0, 0, 0.13)
    dav = screen_of('/Users/YOU/FCR_LETTERHEAD/vibe/cut/david.png', w=860, cell=7.0, light=True, gamma=0.95)
    over(ov, mono(dav, C), 1010 - 470, 520, 0.15)
    cap = lum_alpha('/Users/YOU/FCR_LETTERHEAD/vibe/cut/capitol.png', 1500, light=True, gamma=1.3)
    hh = cap.shape[0]; y = np.arange(hh, dtype=np.float32)[:, None] / hh; cap = cap * np.clip((0.97 - y) / 0.25, 0, 1)
    over(ov, mono(cap, C), -80, 1688 - hh + 30, 0.13)
    palm = silhouette(FC + 'palm_sabal3.png', h=520)
    over(ov, mono(palm, '#070c26'), 1350 - palm.shape[1] + 120, 1688 - 520 + 40, 0.55)
    palm2 = silhouette(FC + 'palm_keywest.png', h=600, flip=True)
    over(ov, mono(palm2, '#070c26'), -160, 1688 - 600 + 60, 0.45)
    for pts, sd, pl, gl in [([(1160, 40), (1230, -20), (1330, 70), (1240, 160)], 21, 6, 14),
                            ([(30, 900), (90, 820), (150, 930), (80, 1000)], 22, 2, 8),
                            ([(560, 1450), (600, 1390), (650, 1460)], 23, 7, 3)]:
        s, x, yv = shard_mono(pts, C, sd, pl, gl); over(ov, s, x, yv, 0.20)
    over(ov, mono(stars(CRA_STARS), C), 0, 0, 0.05)
    over(ov, mono(lines(dotgrid(70, 470, 6, 5)), C), 0, 0, 0.16)
    over(ov, mono(lines(dotgrid(1180, 1230, 6, 5)), C), 0, 0, 0.14)
    over(ov, mono(lines(pluses([(70, 70), (1280, 70), (1280, 1300), (70, 1330), (675, 1388)])), C), 0, 0, 0.22)
    over(ov, mono(lines(florida(1080, 140, 190)), C), 0, 0, 0.14)
    return under, ov


def v_cream():
    """Cream paper: faint navy Alexander screen, an orange sun, the Capitol in navy, palms, Florida."""
    N = '#13204a'
    under = field([(0, '#f1ebdf'), (1, '#ebe3d4')], glows=[('#f6c49e', 1010, 860, 560, 560, 0.35)], seed=5, g=0.015)
    over(under, sun(740, '#f0562a', '#ffb347', stripes=7), 1010 - 370, 860 - 370, 0.20)
    ov = np.zeros((H, W, 4), np.float32)
    over(ov, mono(lines(circles([(1010, 860, 445), (1010, 860, 512), (1060, 900, 600)]), 2), N), 0, 0, 0.14)
    alx = screen_of(S + 'cut/alexander.png', h=1080, cell=7.0, light=False, gamma=1.1)
    over(ov, mono(alx, N), 1010 - alx.shape[1] / 2 + 30, 470, 0.10)
    cap = lum_alpha('/Users/YOU/FCR_LETTERHEAD/vibe/cut/capitol.png', 1500, light=False, gamma=0.9)
    hh = cap.shape[0]; y = np.arange(hh, dtype=np.float32)[:, None] / hh; cap = cap * np.clip((0.97 - y) / 0.25, 0, 1)
    over(ov, mono(cap, N), -80, 1688 - hh + 30, 0.09)
    palm = silhouette(FC + 'palm_sabal3.png', h=520)
    over(ov, mono(palm, N), 1350 - palm.shape[1] + 120, 1688 - 520 + 40, 0.10)
    palm2 = silhouette(FC + 'palm_keywest.png', h=600, flip=True)
    over(ov, mono(palm2, N), -160, 1688 - 600 + 60, 0.09)
    for pts, sd, pl, gl in [([(1160, 40), (1230, -20), (1330, 70), (1240, 160)], 31, 6, 14),
                            ([(30, 900), (90, 820), (150, 930), (80, 1000)], 32, 2, 8)]:
        s, x, yv = shard_mono(pts, N, sd, pl, gl); over(ov, s, x, yv, 0.14)
    over(ov, mono(stars(CRA_STARS), N), 0, 0, 0.045)
    over(ov, mono(lines(dotgrid(70, 470, 6, 5)), N), 0, 0, 0.14)
    over(ov, mono(lines(dotgrid(1180, 1230, 6, 5)), N), 0, 0, 0.12)
    over(ov, mono(lines(pluses([(70, 70), (1280, 70), (1280, 1300), (70, 1330), (675, 1388)])), N), 0, 0, 0.22)
    over(ov, mono(lines(florida(1080, 140, 190)), N), 0, 0, 0.16)
    return under, ov


def v_template():
    """The speaker-template palette, deepened: magenta into violet into navy; Antinous on a striped sun, shards."""
    C = '#f4efe6'
    under = field([(0, '#33103a'), (0.35, '#261552'), (0.7, '#14205a'), (1, '#0c1a46')],
                  glows=[('#e2245c', 200, 120, 520, 380, 0.22), ('#f0562a', 1010, 880, 480, 480, 0.14), ('#1a4fd0', 1300, 1500, 500, 400, 0.18)], seed=7)
    over(under, sun(740, '#fa5a2e', '#ffb33c', stripes=7), 1010 - 370, 880 - 370, 0.24)
    ov = np.zeros((H, W, 4), np.float32)
    over(ov, mono(lines(circles([(1010, 880, 445), (1010, 880, 512)]), 2), C), 0, 0, 0.13)
    ant = screen_of(FC + 'antinous.png', h=900, cell=7.0, light=True, gamma=0.9, relight=0.3)
    over(ov, mono(ant, C), 1010 - ant.shape[1] / 2, 560, 0.15)
    for pts, sd, pl, gl, op in [([(-30, 1500), (100, 1080), (210, 1250), (300, 1040), (470, 1500)], 41, 2, 8, 0.14),
                                ([(900, 1520), (1010, 1150), (1110, 1300), (1200, 1080), (1390, 1520)], 42, 6, 14, 0.16),
                                ([(1160, 40), (1230, -20), (1330, 70), (1240, 160)], 43, 7, 3, 0.2),
                                ([(30, 860), (90, 780), (150, 890), (80, 960)], 44, 2, 8, 0.18)]:
        s, x, yv = shard_mono(pts, C, sd, pl, gl); over(ov, s, x, yv, op)
    palm = silhouette(FC + 'palm_sabal3.png', h=480)
    over(ov, mono(palm, '#090a26'), 1350 - palm.shape[1] + 110, 1688 - 480 + 40, 0.5)
    over(ov, mono(stars(CRA_STARS), C), 0, 0, 0.05)
    over(ov, mono(lines(dotgrid(70, 470, 6, 5)), C), 0, 0, 0.16)
    over(ov, mono(lines(pluses([(70, 70), (1280, 70), (1280, 1300), (70, 1330), (675, 1388)])), C), 0, 0, 0.22)
    over(ov, mono(lines(florida(1080, 140, 190)), C), 0, 0, 0.14)
    return under, ov


VS = {'sunrise': v_sunrise, 'cream': v_cream, 'template': v_template}
if __name__ == '__main__':
    for k in (sys.argv[1:] or list(VS)):
        u, o = VS[k]()
        save(u, S + f'art/f_{k}_under.png'); save(o, S + f'art/f_{k}_over.png'); print(k, flush=True)
