# Example build (scrubbed copy for the playbook).
# 21A COLLAGE. Reference: a collage edit on black (576x1024, 30 fps) with a statue, a phenakistoscope disc,
# a galleon under a sunburst, a B&W portrait flicker, cut-out soldiers, a world map and torn-stone masks.
# UFCR approach: same cuts, cut-out shapes, sunburst, disc spin and grades; Florida history and UFCR
# content, with the gator shield worked into every shot (the owner asked for heavy logo use).
# Shows: cached stages, per-channel histogram grading, rembg cut-outs, a disc spun one slot per step,
# face-print-checked portrait of Michael placed on the reference's face positions, review sheet.
# Paths go through HOME and FOOTAGE_ROOT. It needs the project's ref/, work/ and assets/ folders
# to run; read it for method.
"""UFCR 21A collage: the reference's collage edit on black (576 x 1024, 30 fps, 357 frames) remade with
Florida / UFCR content and the UFCR gator shield worked through every shot. Every cut, cut-out shape, the
sunburst, the disc spin, the torn-stone masks, the grades and the reference audio are kept.

Content sits in the reference's 576 x 576 square at y 224-800; above and below is black, as in the reference.

Shots (reference frames):
    0-32    green statue with a sword  -> the conquistador statue at St Augustine's US 1 north entrance, a 17th-c.
            rapier across it, the reference's light streaks, the gator shield growing down where the purple shape grew
    33-75   phenakistoscope disc        -> a disc of 13 phases of an Ocala racehorse stride, spun one slot per step
            so the horses gallop in place, the gator shield on the hub, an Ocala gallop double-exposed over it
    76-105  ship under a flaming sun    -> the Nao Trinidad galleon off St Augustine (flags painted out), the
            sunburst rebuilt around the gator shield
    106-159 sails close up + the sun    -> the Nao Trinidad's rigging close up from the drone pass, same sunburst
    160-179 B&W portrait flicker        -> Michael (face-print verified), Osceola (R. J. Curtis), Ponce de Leon,
            Pedro Menendez de Aviles, in the same B&W and the same face positions
    180-227 soldiers in the spiky cut-out -> St Augustine garrison reenactors in the same cut-out, coquina stone in
            its crown, the gator shield centred in it
    228-270 soldiers over a world map   -> the same garrison reenactors marching across the Castillo courtyard under
            Cary's 1806 map of the South, Florida washed red, a gator shield stamped on it as a seal
    271-356 torn stone heads            -> torn coquina cut-outs in the gator-shield shape with UFCR footage inside,
            ending on the full-colour shield with JOIN UFCR, fading to black on the reference's curve
"""
# ---- playbook path config: set FOOTAGE_ROOT to the drive that holds UFCR_BACK and the b-roll ----
import os as _os
HOME = _os.path.expanduser("~")
FOOTAGE_ROOT = _os.environ.get("FOOTAGE_ROOT", "/Volumes/FOOTAGE")
# -------------------------------------------------------------------------------------------------

import os, sys, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

P = f'{HOME}/UFCR_21A_EDIT'
REF = f'{P}/ref/ref.mp4'
RNPY = f'{P}/work/R.npy'
CACHE = f'{P}/work/cache'; os.makedirs(CACHE, exist_ok=True)
OUT = f'{P}/out/UFCR_21A_COLLAGE.mp4'
W, H, SQ, Y0 = 576, 1024, 576, 224          # frame, content square and its top
NF = 357

BACK = f'{FOOTAGE_ROOT}/Editor/UFCR_BACK'
LOGO = f'{BACK}/assets/logo/ufcr_shield_real.png'
TOWN = f'{BACK}/source/townhall.mp4'
UFEVENT = f'{BACK}/source/ufevent.mp4'
BALLROOM = f'{BACK}/source/tiktok/20260312_7616254995284888846.mp4'
LINEUP = f'{BACK}/source/tiktok/20260312_7616474886411734286.mp4'
SWAMP = f'{BACK}/broll/uf/swamp_crowd.mp4'
STK = f'{HOME}/UFCR_STOCK'
STATUES = f'{STK}/yt_q12/R8Ib3rSZE00.mp4'        # conquistador statues, US 1 north entrance to St Augustine
OCALA = f'{STK}/yt_fl14/ocala_stud_gallop.mp4'    # Ocala thoroughbred farm, gallop on the training track
GALLEON = f'{STK}/yt_q12/hd/AYFWfVD1Ejw.mp4'      # Nao Trinidad entering St Augustine (drone)
GARRISON = f'{STK}/yt_fl/sta_spanish_soldiers.mp4'  # St Augustine garrison reenactors at the Castillo
RAPIER = f'{P}/assets/commons/rapier_173990.jpg'  # Met Museum rapier, CC0
CARY = f'{HOME}/UFCR_FLHISTORY/assets/antique_cary.jpg'
CASTILLO = f'{STK}/highsmith/hi/castillo_tower.jpg'  # Carol Highsmith (LOC), public domain: coquina walls
CASTILLO2 = f'{STK}/highsmith/hi/castillo.jpg'
OSCEOLA = f'{STK}/commons_fl18/curtis_osceola.jpg'
PONCE = f'{STK}/commons_fl/ponce.jpg'
MENENDEZ = f'{HOME}/UFCR_FLHISTORY/assets/menendez.jpg'
MREF = f'{HOME}/UFCR_ANDRE_SWAP/work/michael_ref.npy'
sys.path.insert(0, f'{HOME}/UFCR_ANDRE_SWAP/tools')

R = np.load(RNPY, mmap_mode='r')
_rs = {}


# ---------------------------------------------------------------- basic io
def refsq(f):
    return np.asarray(R[f, Y0:Y0 + SQ])


def cached(name, fn):
    p = f'{CACHE}/{name}.npy'
    if os.path.exists(p):
        return np.load(p, mmap_mode='r')
    a = fn()
    np.save(p, a)
    return np.load(p, mmap_mode='r')


def grab(src, t, n, fps=30, vf=None, size=None, speed=1.0):
    """n frames from t at fps (source time advances speed/fps per frame); optional extra filter and output size"""
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split('\n')[0].split(',')
    w, h = int(pr[0]), int(pr[1])
    f = [f'setpts=PTS/{speed}' if speed != 1.0 else None, f'fps={fps}', vf]
    if size:
        f.append(f'scale={size[0]}:{size[1]}:flags=lanczos'); w, h = size
    elif vf:
        w = h = None
    f = ','.join(x for x in f if x)
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-vf', f, '-frames:v', str(n),
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    if w is None:
        raise ValueError('pass size when using vf')
    b = subprocess.run(cmd, capture_output=True).stdout
    a = np.frombuffer(b, np.uint8)
    k = a.size // (w * h * 3)
    a = a[:k * w * h * 3].reshape(k, h, w, 3)
    if k < n:
        a = np.concatenate([a, np.repeat(a[-1:], n - k, 0)])
    return a


def imread(p):
    return np.asarray(Image.open(p).convert('RGB'))


def matte(rgb, model='u2net_human_seg'):
    from rembg import new_session, remove
    if model not in _rs:
        _rs[model] = new_session(model)
    return np.asarray(remove(Image.fromarray(rgb), session=_rs[model], only_mask=True)).astype(np.float32) / 255


def logo_rgba():
    a = np.asarray(Image.open(LOGO).convert('RGBA')).astype(np.float32)
    return a                                       # 2145 x 1999, straight alpha, real colours


def logo_at(w):
    """the gator shield scaled to width w: (rgb float, alpha 0..1)"""
    a = logo_rgba()
    h = int(round(a.shape[0] * w / a.shape[1]))
    s = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    return s[..., :3], s[..., 3] / 255


# ---------------------------------------------------------------- image helpers
def paste(dst, src, a, x, y):
    """alpha-composite float src (h,w,3) with alpha a (h,w) onto float dst at (x, y), clipped to dst"""
    h, w = a.shape
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; al = a[y0 - y:y1 - y, x0 - x:x1 - x, None]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - al) + s * al
    return dst


def place(dst, rgb, a, cx, cy, scale=1.0, ang=0.0, op=1.0):
    """rgb/alpha element centred at (cx, cy), scaled and rotated (degrees, counter-clockwise on screen)"""
    h, w = a.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale)
    d = int(np.hypot(w, h) * scale) + 4
    M[0, 2] += d / 2 - w / 2; M[1, 2] += d / 2 - h / 2
    r = cv2.warpAffine(rgb.astype(np.float32), M, (d, d), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(a.astype(np.float32), M, (d, d), flags=cv2.INTER_LINEAR)
    return paste(dst, r, np.clip(al * op, 0, 1), int(round(cx - d / 2)), int(round(cy - d / 2)))


def cover(img, w, h, cx=0.5, cy=0.5, zoom=1.0):
    """crop img to aspect w:h around (cx, cy) (fractions) with zoom, resized to w x h"""
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    x0 = np.clip(cx * iw - cw / 2, 0, iw - cw); y0 = np.clip(cy * ih - ch / 2, 0, ih - ch)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def crop_sq(img, cx, cy, side, out=SQ):
    """square crop of side px centred at pixel (cx, cy), resized to out"""
    s = out / side
    M = np.float32([[s, 0, out / 2 - cx * s], [0, s, out / 2 - cy * s]])
    return cv2.warpAffine(img, M, (out, out), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def hist_match(src, ref, mask_s=None, mask_r=None, amt=1.0):
    """per-channel histogram matching of src to ref (uint8), optional masks, blended by amt"""
    out = src.astype(np.float32).copy()
    for c in range(3):
        s = src[..., c][mask_s] if mask_s is not None else src[..., c].ravel()
        r = ref[..., c][mask_r] if mask_r is not None else ref[..., c].ravel()
        sq = np.percentile(s, np.linspace(0, 100, 101)); rq = np.percentile(r, np.linspace(0, 100, 101))
        sq = np.maximum.accumulate(sq + np.arange(101) * 1e-4)
        out[..., c] = np.interp(src[..., c].astype(np.float32), sq, rq)
    return np.clip(src * (1 - amt) + out * amt, 0, 255)


def lab_match(src, ref, amt=1.0, mask_s=None, mask_r=None):
    s = cv2.cvtColor(np.clip(src, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    r = cv2.cvtColor(np.clip(ref, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    ss = s[mask_s] if mask_s is not None else s.reshape(-1, 3)
    rr = r[mask_r] if mask_r is not None else r.reshape(-1, 3)
    o = (s - ss.mean(0)) / (ss.std(0) + 1e-3) * rr.std(0) + rr.mean(0)
    o = s * (1 - amt) + o * amt
    return cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)


def luma(a):
    a = np.asarray(a, np.float32)
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def screen(a, b, op=1.0):
    s = 255 - (255 - a) * (255 - b) / 255
    return a * (1 - op) + s * op


def multiply(a, b, op=1.0):
    return a * (1 - op) + a * b / 255 * op


def grain(img, amt=5, seed=0):
    rng = np.random.default_rng(seed)
    return np.clip(img + rng.normal(0, amt, img.shape[:2])[..., None], 0, 255)


def fbm(h, w, seed=0, scales=(8, 16, 32, 64), amp=(1, .6, .35, .2)):
    """smooth fractal noise in about -1..1"""
    rng = np.random.default_rng(seed)
    n = np.zeros((h, w), np.float32)
    for s, a in zip(scales, amp):
        g = rng.normal(0, 1, (h // s + 3, w // s + 3)).astype(np.float32)
        n += cv2.resize(g, (w + 3 * s, h + 3 * s), interpolation=cv2.INTER_CUBIC)[s:s + h, s:s + w] * a
    return n / sum(amp)


def halftone_dots(h=SQ, w=SQ, cell=4):
    """faint print dot screen (the reference's dot texture over the ship shots), 0..1"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c = np.cos(2 * np.pi * (xx + yy) / (cell * 1.41)) * np.cos(2 * np.pi * (xx - yy) / (cell * 1.41))
    return (c * 0.5 + 0.5).astype(np.float32)


def u8(a):
    return np.clip(a, 0, 255).astype(np.uint8)


# ================================================================ shot 1 (0-32): the statue with the sword
# reference: a statue with its arm raised (hand top right) under a second statue photo double-exposed as a tilted
# rectangle (its edges faintly visible), a dark dagger across at y 235 with its pommel at the right, static diagonal
# light streaks, all in a hazy green-teal grade with a beige floor; a purple stone-textured shape grows down over
# the head from y 158 (bottom edge 325 at frame 0, 433 at 16, 483 at 32). Static apart from a slow 0.2% push.
# ours: the conquistador statue at St Augustine's US 1 north entrance, his sword raised at the top left,
# the Ponce de Leon statue in the Plaza double-exposed as the tilted rectangle, a Met Museum rapier across at the
# dagger's place, the same streaks and grade, and the gator shield growing down where the purple shape grew
# (a little right of it, so the statue's face stays clear below it).
def s1_layers():
    def make():
        a = np.ascontiguousarray(grab(STATUES, 31.6, 1)[0])
        al = matte(a, 'isnet-general-use')
        base = crop_sq(a, 612, 252, 360)
        am = crop_sq(np.repeat(al[..., None] * 255, 3, 2), 612, 252, 360)
        base = np.dstack([base, am[..., :1]])
        p = imread(f'{STK}/highsmith/hi/ponce_staug.jpg')
        l2 = crop_sq(p, 2075, 770, 440, 520)
        l2 = np.dstack([cv2.resize(l2, (SQ, SQ)), np.zeros((SQ, SQ, 1), np.uint8)])
        return np.stack([base.astype(np.uint8), l2])
    return cached('s1_layers', make)


def s1_streaks():
    rng = np.random.default_rng(11)
    t = np.zeros((SQ, SQ), np.float32)
    for _ in range(70):
        x = rng.uniform(-100, SQ + 100); y = rng.uniform(-50, SQ); L = rng.uniform(60, 260)
        ang = np.radians(rng.uniform(70, 80)); w = rng.uniform(0.15, 0.6)
        x2, y2 = x - np.cos(ang) * L, y + np.sin(ang) * L
        cv2.line(t, (int(x * 4), int(y * 4)), (int(x2 * 4), int(y2 * 4)), w, 1, cv2.LINE_AA, 2)
    return cv2.GaussianBlur(t, (0, 0), 0.8)


def s1_sword():
    """the rapier turned point-left, hilt at the reference pommel (x 545, y 232), dark steel"""
    s = imread(RAPIER).astype(np.float32)
    al = cv2.imread(f'{CACHE}/rapier_alpha.png', 0).astype(np.float32) / 255
    s = s[40:1680, 90:450]; al = al[40:1680, 90:450]
    s = np.rot90(s, 1).copy(); al = np.rot90(al, 1).copy()           # hilt now at the left -> flip
    s = s[:, ::-1].copy(); al = al[:, ::-1].copy()
    L = luma(s)
    lo, hi = np.percentile(L[al > 0.5], [5, 99])
    t = np.clip((L - lo) / (hi - lo), 0, 1)
    col = np.array([14, 24, 26], np.float32)[None, None] + t[..., None] ** 1.6 * np.array([75, 92, 92], np.float32)
    return col, al


def shot_statue(a, b):
    lay = s1_layers()
    ref = refsq(16)
    base = lay[0][..., :3].astype(np.float32)
    sa = cv2.GaussianBlur(lay[0][..., 3].astype(np.float32) / 255, (0, 0), 1.5)[..., None]
    # local contrast on the bronze (the 720p source is soft), then the bright haze behind it
    lab = cv2.cvtColor(u8(base), cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.createCLAHE(2.5, (6, 6)).apply(lab[..., 0])
    base = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).astype(np.float32)
    base = base + (base - cv2.GaussianBlur(base, (0, 0), 2)) * 0.8
    haze = cv2.GaussianBlur(base, (0, 0), 8) * 0.25 + 175
    base = base * sa + haze * (1 - sa)
    # the second statue, a tilted rectangle at ~42%, its edge just visible
    l2 = lay[1][..., :3].astype(np.float32)
    rect = np.ones((SQ, SQ), np.float32)
    rect[:3] = rect[-3:] = 0.0; rect[:, :3] = rect[:, -3:] = 0.0
    comp = base.copy()
    place(comp, l2 * 0.95 + 10, rect, 300, 300, 0.92, -14, 0.24)
    # grade to the reference: histogram match outside the purple shape and the dagger
    m = np.ones((SQ, SQ), bool); m[150:490, 240:440] = False; m[205:265, :] = False
    rf = ref.copy(); rf[0:490, 240:500] = cv2.GaussianBlur(ref, (0, 0), 30)[0:490, 240:500]
    g = grade_field(comp, rf, 45, 0.12, m, 0.7)
    g = screen(g, s1_streaks()[..., None] * 255, 0.22)
    lr, la = logo_at(212)
    sw, sa = s1_sword()
    st = 600 / sw.shape[1]
    sw = cv2.resize(sw, None, fx=st, fy=st, interpolation=cv2.INTER_AREA); sa = cv2.resize(sa, None, fx=st, fy=st)
    noise = fbm(lr.shape[0], lr.shape[1], 5, (4, 8, 16), (1, .5, .3)) * 9
    out = []
    for k, f in enumerate(range(a, b)):
        u = k / max(1, b - a - 1)
        # the reference's growth curve: bottom edge 325 -> 433 (f16) -> 483 (f32) on a 158..483 shape
        yb = np.interp(f, [0, 16, 32], [325, 433, 483])
        r = (yb - 158) / (483 - 158)
        fr = g.copy()
        rows = np.arange(lr.shape[0], dtype=np.float32)[:, None]
        rev = np.clip((r * lr.shape[0] + noise - rows) / 3 + 0.5, 0, 1)
        if r >= 0.999:
            rev[:] = 1
        paste(fr, sw, sa * 0.92, 576 - sw.shape[1] + 18, 232 - sw.shape[0] // 2)
        paste(fr, lr, la * rev, 392 - lr.shape[1] // 2, 112)
        # the slow push
        s = 1 + 0.0021 * u
        M = np.float32([[s, 0, (1 - s) * 288 - 1.2 * u], [0, s, (1 - s) * 288 - 2.2 * u]])
        fr = cv2.warpAffine(fr, M, (SQ, SQ), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        out.append(u8(grain(fr, 2.5, f)))
    return out


def grade_field(img, ref, sigma=40, own=0.15, mask=None, lamt=1.0):
    """heavy stylised grade: lightness histogram-matched to the reference frame, colour taken from the reference's
    smoothed chroma field (keeps where it is green and where it is beige), plus a little of our own chroma"""
    s = cv2.cvtColor(u8(img), cv2.COLOR_RGB2LAB).astype(np.float32)
    r = cv2.cvtColor(u8(ref), cv2.COLOR_RGB2LAB).astype(np.float32)
    m = mask if mask is not None else np.ones(s.shape[:2], bool)
    sq = np.percentile(s[..., 0][m], np.linspace(0, 100, 101)); rq = np.percentile(r[..., 0][m], np.linspace(0, 100, 101))
    sq = np.maximum.accumulate(sq + np.arange(101) * 1e-4)
    if lamt == 'std':
        sl, rl = s[..., 0][m], r[..., 0][m]
        L = (s[..., 0] - sl.mean()) / (sl.std() + 1e-3) * rl.std() + rl.mean()
    else:
        L = np.interp(s[..., 0], sq, rq) * lamt + s[..., 0] * (1 - lamt)
    ab = np.stack([cv2.GaussianBlur(r[..., c], (0, 0), sigma) for c in (1, 2)], -1)
    ab = ab + (s[..., 1:] - 128) * own
    o = np.dstack([L, ab])
    return cv2.cvtColor(u8(o), cv2.COLOR_LAB2RGB).astype(np.float32)


# ================================================================ shot 2 (33-75): the phenakistoscope disc
# reference: a white speckled paper disc (centre 286,287, radius 295) on dark grey (43) with a ring of small ink
# animals near the rim and a black flame-sun with a hub in the middle; the disc steps one figure-slot per new frame,
# so the animals run in place, and some frames are held (the reference's own step pattern below). A Muybridge
# horse and rider is multiplied over everything, galloping one photograph per step, with its darker ground band
# showing on the grey below the disc.
# ours: the same disc with 13 phases of one stride of an Ocala thoroughbred and rider (training-track gallop,
# matted) round the rim, a black flame-sun with the gator shield on the hub (upright, the hub does not turn), and
# the same Ocala gallop multiplied over it as a light plate with the horse dark, as the Muybridge plate was.
DSC = (286, 287); DR = 295; NPH = 13
S2_NEW = [33, 35, 37, 38, 40, 42, 43, 44, 45, 46, 47, 48, 49, 50, 52, 54, 55, 57, 59, 61, 62, 63, 64, 66, 67, 69,
          70, 71, 72, 73, 74, 75]                  # frames where the reference shows a new step (others are holds)


def ocala_gallop():
    """45 frames from 14.85 s (30 fps): rgb and horse+rider matte"""
    def make():
        fr = grab(OCALA, 14.85, 45)
        al = np.stack([matte(np.ascontiguousarray(f), 'isnet-general-use') for f in fr])
        return np.concatenate([fr, (al[..., None] * 255).astype(np.uint8)], -1)
    return cached('ocala_gallop', make)


def ink_figure(rgb, al):
    """a matted horse and rider as a dark ink figure with pale engraved highlights (the reference's ring animals)"""
    g = luma(rgb); m = al > 0.5
    lo, hi = np.percentile(g[m], [3, 97])
    t = np.clip((g - lo) / (hi - lo + 1e-3), 0, 1)
    hp = g - cv2.GaussianBlur(g, (0, 0), 3)
    hl = np.clip((t - 0.62) * 3.0, 0, 1) * 0.8 + np.clip(hp / 25, 0, 1) * 0.5
    v = 18 + 190 * np.clip(hl, 0, 1)
    return np.repeat(v[..., None], 3, 2), np.clip(al * 1.3 - 0.15, 0, 1)


def flame_sun(S, c, r0, r1, n=18, col=(16, 16, 16), seed=3):
    """black flame-shaped sun rays (wavy, alternating long and short) drawn into an S x S alpha"""
    al = np.zeros((S * 4, S * 4), np.uint8)
    rng = np.random.default_rng(seed)
    for k in range(n):
        th0 = 2 * np.pi * k / n
        L = r1 if k % 2 == 0 else r0 + (r1 - r0) * 0.68
        ts = np.linspace(0, 1, 24)
        wob = np.sin(ts * np.pi * 2.2 + k) * 0.10 * (1 - ts * 0.3)
        wid = (2 * np.pi / n) * 0.42 * (1 - ts) ** 1.15
        left = [(c + (r0 + (L - r0) * t) * np.cos(th0 + w - d), c + (r0 + (L - r0) * t) * np.sin(th0 + w - d))
                for t, w, d in zip(ts, wob, wid)]
        right = [(c + (r0 + (L - r0) * t) * np.cos(th0 + w + d), c + (r0 + (L - r0) * t) * np.sin(th0 + w + d))
                 for t, w, d in zip(ts, wob, wid)]
        pts = np.array(left + right[::-1]) * 4
        cv2.fillPoly(al, [pts.astype(np.int32)], 255, cv2.LINE_AA)
    cv2.circle(al, (int(c * 4), int(c * 4)), int(r0 * 4 + 10), 255, -1, cv2.LINE_AA)
    return cv2.resize(al, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def disc_art():
    S = 2 * DR + 2; c = S / 2
    rng = np.random.default_rng(21)
    art = np.full((S, S, 3), 236, np.float32)
    art += (fbm(S, S, 4, (2, 4, 8, 32), (1, .6, .4, .5)) * 10)[..., None]
    sp = (rng.random((S, S)) > 0.9975).astype(np.float32)               # ink speckles and splatter
    sp = cv2.dilate(sp, np.ones((2, 2), np.uint8)) + cv2.GaussianBlur((rng.random((S, S)) > 0.9993).astype(np.float32), (0, 0), 1.2) * 3
    art -= np.clip(sp, 0, 1)[..., None] * 150
    for _ in range(14):                                                 # faint vertical scratches
        x = int(rng.uniform(0, S)); y0 = int(rng.uniform(0, S * 0.6)); L = int(rng.uniform(40, 220))
        cv2.line(art, (x, y0), (x + int(rng.uniform(-6, 6)), y0 + L), (150, 150, 150), 1, cv2.LINE_AA)
    # the black sun with fine engraved ray lines behind it
    for k in range(120):
        th = 2 * np.pi * k / 120
        p0 = (c + 70 * np.cos(th), c + 70 * np.sin(th)); p1 = (c + 140 * np.cos(th), c + 140 * np.sin(th))
        cv2.line(art, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), (120, 120, 120), 1, cv2.LINE_AA, 2)
    sun = flame_sun(S, c, 62, 128, 18)
    art = art * (1 - sun[..., None]) + 16 * sun[..., None]
    g = ocala_gallop()
    span = stride_frames()
    for j in range(NPH):
        f = g[span[j]]
        rgb, al = ink_figure(f[..., :3].astype(np.float32), f[..., 3].astype(np.float32) / 255)
        ys, xs = np.nonzero(al > 0.3)
        cx, cy, bh = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, ys.max() - ys.min()
        th = -90 + j * 360 / NPH
        x, y = c + np.cos(np.radians(th)) * DR * 0.845, c + np.sin(np.radians(th)) * DR * 0.845
        sc = 64 / bh
        # move the figure centre to the element centre, then rotate so its feet point to the hub (as the
        # reference's animals stand: upright at the top, upside down at the bottom), running clockwise
        M = np.float32([[1, 0, al.shape[1] / 2 - cx], [0, 1, al.shape[0] / 2 - cy]])
        rgb = cv2.warpAffine(rgb, M, (al.shape[1], al.shape[0])); al = cv2.warpAffine(al, M, (al.shape[1], al.shape[0]))
        place(art, rgb, al, x, y, sc, -(th + 90))
    return art


def stride_frames():
    """NPH frame indices covering exactly one stride of the gallop clip (period found by silhouette match)"""
    g = ocala_gallop()
    sil = []
    for f in g:
        a = f[..., 3] > 128
        ys, xs = np.nonzero(a)
        sil.append(cv2.resize(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32), (120, 100)))
    errs = [np.mean([np.abs(sil[i] - sil[i + p]).mean() for i in range(len(sil) - p)]) for p in range(9, 19)]
    per = 9 + int(np.argmin(errs))
    return [int(round(j * per / NPH)) for j in range(NPH)]


def muybridge_plate(f):
    """one Ocala gallop frame as a light photographic plate with the horse and rider dark and a darker ground
    band below (what the reference's multiplied Muybridge plate looks like), stabilised on the horse"""
    rgb = f[..., :3].astype(np.float32); al = f[..., 3].astype(np.float32) / 255
    g = luma(rgb)
    m = al > 0.5
    lo, hi = np.percentile(g[m], [2, 98])
    t = np.clip((g - lo) / (hi - lo + 1e-3), 0, 1)
    horse = 34 + 84 * t ** 1.3
    ys, xs = np.nonzero(m)
    cx, top, bot = (xs.min() + xs.max()) / 2, ys.min(), ys.max()
    s = 410 / (bot - top)                       # rider's head to hooves ~410 px, as the reference's horse
    plate = np.full((SQ, SQ), 238, np.float32)
    M = np.float32([[s, 0, 290 - cx * s], [0, s, 22 - top * s]])
    hw = cv2.warpAffine(horse, M, (SQ, SQ), flags=cv2.INTER_CUBIC)
    aw = cv2.warpAffine(cv2.GaussianBlur(al, (0, 0), 0.8), M, (SQ, SQ), flags=cv2.INTER_LINEAR)
    plate = plate * (1 - aw) + hw * aw
    yy = np.arange(SQ, dtype=np.float32)[:, None]
    plate *= 1 - 0.28 * np.clip((yy - 525) / 12, 0, 1)    # the plate's ground band
    return plate


def shot_disc(a, b):
    art = cached('disc_art', disc_art)
    g = ocala_gallop()
    S = art.shape[0]
    yy, xx = np.mgrid[0:S, 0:S]
    dm = np.clip(DR - np.hypot(xx - S / 2 + 0.5, yy - S / 2 + 0.5) + 0.5, 0, 1).astype(np.float32)
    lr, la = logo_at(132)
    out = []; step = -1
    for f in range(a, b):
        if f in S2_NEW:
            step += 1
            M = cv2.getRotationMatrix2D((S / 2, S / 2), step * 360 / NPH, 1.0)
            r = cv2.warpAffine(np.asarray(art, np.float32), M, (S, S), flags=cv2.INTER_CUBIC)
            fr = np.full((SQ, SQ, 3), 43, np.float32)
            paste(fr, r, dm, int(DSC[0] - S / 2), int(DSC[1] - S / 2))
            pl = muybridge_plate(g[min(step, len(g) - 1)])
            fr = fr * pl[..., None] / 238
            # hub: a pale engraved disc under the shield, then the shield, upright
            cv2.circle(fr, DSC, 70, (228, 226, 220), -1, cv2.LINE_AA)
            cv2.circle(fr, DSC, 70, (30, 30, 30), 2, cv2.LINE_AA)
            paste(fr, lr, la, DSC[0] - lr.shape[1] // 2, DSC[1] - lr.shape[0] // 2 + 2)
            fr = u8(grain(fr, 4, f))
        out.append(fr)
    return out


# ================================================================ shots 3-4 (76-159): the galleon and the sunburst
# reference: a ship at sea (static camera, deep blue grade) and then its sails close up (camera turning and
# climbing), with the same engraved flame-sun fixed over both, centred at (292, 290): 22 wavy rays, orange to red with
# a pink-purple side, dark navy outlines, a white glow on its left, and a centre disc (r 67) that shows the scene
# through a cream wash inside a thin ring. A faint print dot screen lies over both shots.
# ours: the Nao Trinidad (a working replica galleon) in the bay off St Augustine, then its rigging and furled lateen
# sail close up from the same drone pass, flags painted out; the sunburst rebuilt with the gator shield in its disc.
SUNC = (292, 290)


def sunburst(purple_deg=0.0, seed=7):
    """the flame sun as (rgb, alpha) 440 x 440, centre 220; purple_deg = screen angle of its pink-purple side"""
    S = 440; c = S / 2; k4 = 4
    al = np.zeros((S * k4, S * k4), np.uint8); edge = np.zeros_like(al); hatch = np.zeros_like(al)
    n = 22
    for k in range(n):
        th0 = 2 * np.pi * k / n + 0.07
        L = 168 if k % 2 == 0 else 128
        ts = np.linspace(0, 1, 40)
        wob = np.sin(ts * np.pi * 2.4 + k * 1.7) * 0.13 * ts + 0.09 * ts ** 2
        wid = (2 * np.pi / n) * 0.62 * (1 - ts) ** 1.25 + 0.003
        rr = 66 + (L - 66) * ts
        lp = [(c + r * np.cos(th0 + w - d), c + r * np.sin(th0 + w - d)) for r, w, d in zip(rr, wob, wid)]
        rp = [(c + r * np.cos(th0 + w + d), c + r * np.sin(th0 + w + d)) for r, w, d in zip(rr, wob, wid)]
        pts = (np.array(lp + rp[::-1]) * k4).astype(np.int32)
        cv2.fillPoly(al, [pts], 255, cv2.LINE_AA)
        cv2.polylines(edge, [pts], True, 255, 7, cv2.LINE_AA)
        for q in (-0.45, 0.0, 0.45):                              # engraved lines along the flame
            hp = [(c + r * np.cos(th0 + w + q * d), c + r * np.sin(th0 + w + q * d)) for r, w, d in zip(rr[2:-6], wob[2:-6], wid[2:-6])]
            cv2.polylines(hatch, [(np.array(hp) * k4).astype(np.int32)], False, 255, 3, cv2.LINE_AA)
    al, edge, hatch = [cv2.resize(x, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 for x in (al, edge, hatch)]
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.hypot(xx - c, yy - c); ang = np.degrees(np.arctan2(yy - c, xx - c))
    t = np.clip((r - 66) / 100, 0, 1)[..., None]
    base = np.array([252, 214, 120], np.float32) * (1 - t) + np.array([226, 112, 44], np.float32) * t
    base = base * (1 - t ** 3) + np.array([170, 50, 40], np.float32) * t ** 3
    dpur = np.abs((ang - purple_deg + 180) % 360 - 180)
    pw = np.clip(1 - dpur / 75, 0, 1)[..., None] * 0.75
    base = base * (1 - pw) + np.array([214, 120, 210], np.float32) * pw
    glow = np.clip(1 - np.hypot(xx - (c - 70), yy - (c + 10)) / 120, 0, 1)[..., None] ** 1.5
    base = base * (1 - glow * 0.7) + 255 * glow * 0.7
    rgb = base * (1 - hatch[..., None] * 0.45) + np.array([60, 30, 50], np.float32) * hatch[..., None] * 0.45
    rgb = rgb * (1 - edge[..., None]) + np.array([18, 20, 62], np.float32) * edge[..., None]
    a = np.clip(np.maximum(al, edge) * 0.9, 0, 1)
    return rgb, a


def put_sun(fr, purple_deg, cream=0.42):
    """composite the sunburst and its centre disc (cream wash, rings, gator shield) onto a 576 square"""
    rgb, a = sunburst(purple_deg)
    paste(fr, rgb, a, SUNC[0] - 220, SUNC[1] - 220)
    yy, xx = np.mgrid[0:SQ, 0:SQ].astype(np.float32)
    d = np.clip(67.5 - np.hypot(xx - SUNC[0], yy - SUNC[1]), 0, 1)[..., None]
    fr[:] = fr * (1 - d * cream) + np.array([244, 230, 186], np.float32) * d * cream
    cv2.circle(fr, SUNC, 67, (96, 62, 40), 2, cv2.LINE_AA)
    cv2.circle(fr, SUNC, 61, (150, 110, 80), 1, cv2.LINE_AA)
    lr, la = logo_at(100)
    paste(fr, lr, la, SUNC[0] - 50, SUNC[1] - lr.shape[0] // 2 + 2)
    return fr


def deflag(img, region):
    """paint out flags (saturated red / yellow cloth) inside region (x0, y0, x1, y1) from the sky around them"""
    x0, y0, x1, y1 = region
    sub = img[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_RGB2HSV).astype(np.int16)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = ((s > 95) & (v > 70) & ((h < 12) | (h > 165) | ((h > 15) & (h < 38)))).astype(np.uint8)
    m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((7, 7), np.uint8))
    out = img.copy()
    out[y0:y1, x0:x1] = cv2.inpaint(np.ascontiguousarray(sub), m * 255, 5, cv2.INPAINT_TELEA)
    return out


def sun_mask():
    yy, xx = np.mgrid[0:SQ, 0:SQ]
    return np.hypot(xx - SUNC[0], yy - SUNC[1]) > 185


def shot_ship(a, b):
    """76-105: the galleon in the bay, St Augustine's skyline behind; frame 76 is the reference's one wider,
    lighter frame before the shot settles"""
    raw = np.load(f'{CACHE}/gal_wide_raw.npy', mmap_mode='r') if os.path.exists(f'{CACHE}/gal_wide_raw.npy') \
        else cached('gal_wide_raw', lambda: grab(GALLEON, 84.5, 30))
    m = sun_mask(); dots = halftone_dots()
    out = []
    for k, f in enumerate(range(a, b)):
        src = deflag(np.ascontiguousarray(raw[min(k, len(raw) - 1)]), (695, 520, 770, 610))
        fr = crop_sq(src, 900, 584, 760).astype(np.float32)
        ref = refsq(max(f, 77))
        fr = lut_grade(fr, ref, m, 0.2)
        fr = put_sun(fr, 0.0, 0.62)
        if f == a:                                   # the wider, lighter first frame
            s = 0.85
            M = np.float32([[s, 0, (1 - s) * SUNC[0]], [0, s, (1 - s) * SUNC[1]]])
            fr = cv2.warpAffine(fr, M, (SQ, SQ), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            fr = fr * 0.8 + 255 * 0.2 * np.array([0.42, 0.40, 0.55], np.float32) * 1.9
        fr = multiply(fr, 200 + dots[..., None] * 55, 0.5)
        out.append(u8(grain(fr, 3, f)))
    return out


S4_STEPS = list(range(106, 158, 3))


def ref_step_motion():
    """per-step affine of the reference's sails footage (features outside the sun), accumulated: list of 2x3"""
    def g(f):
        return cv2.cvtColor(refsq(f), cv2.COLOR_RGB2GRAY)
    yy, xx = np.mgrid[0:SQ, 0:SQ]
    mask = (np.hypot(xx - SUNC[0], yy - SUNC[1]) > 185).astype(np.uint8) * 255
    A = [np.eye(3)]
    for f in S4_STEPS[:-1]:
        p0 = cv2.goodFeaturesToTrack(g(f), 500, 0.01, 7, mask=mask)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(g(f), g(f + 3), p0, None, winSize=(31, 31), maxLevel=4)
        ok = st[:, 0] == 1
        M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=3)
        A.append(np.vstack([M, [0, 0, 1]]) @ A[-1])
    return A


def sails_steps():
    """the drone pass at 10 fps steps, stabilised on the rigging (so only the reference's camera move remains),
    as a 576 x 800 canvas whose rows 224-800 are the first view"""
    def make():
        fr = grab(GALLEON, 104.0, len(S4_STEPS), fps=10)
        out = []
        g0 = None
        for i, f in enumerate(fr):
            c = cv2.resize(np.ascontiguousarray(f[0:625, 500:950]), (576, 800), interpolation=cv2.INTER_CUBIC)
            gr = cv2.cvtColor(c, cv2.COLOR_RGB2GRAY)
            if g0 is None:
                g0 = gr; out.append(c); continue
            p0 = cv2.goodFeaturesToTrack(gr, 600, 0.01, 7)
            p1, st, _ = cv2.calcOpticalFlowPyrLK(gr, g0, p0, None, winSize=(31, 31), maxLevel=4)
            ok = st[:, 0] == 1
            M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=3)
            out.append(cv2.warpAffine(c, M, (576, 800), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))
        return np.stack(out)
    return cached('sails_steps', make)


def shot_sails(a, b):
    can = sails_steps(); A = ref_step_motion()
    m = sun_mask(); dots = halftone_dots()
    out = []; cur = None
    for f in range(a, b):
        if f in S4_STEPS:
            k = S4_STEPS.index(f)
            T = (A[k] @ np.array([[1, 0, 0], [0, 1, -224], [0, 0, 1]], np.float64))[:2].astype(np.float32)
            fr = cv2.warpAffine(np.ascontiguousarray(can[k]), T, (SQ, SQ), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            fr = lut_grade(fr, refsq(f), m, 0.25)
            fr = put_sun(fr, 125.0, 0.5)
            fr = multiply(fr, 200 + dots[..., None] * 55, 0.5)
            cur = u8(grain(fr, 3, f))
        out.append(cur)
    return out


def lut_grade(img, ref, mask=None, own=0.25):
    """gradient-map grade: our luma histogram-matched to the reference's, then coloured with the reference's mean
    colour at each luma level (keeps its blue darks and white highlights), plus a little of our own chroma"""
    s = luma(img); r = luma(ref)
    m = mask if mask is not None else np.ones(s.shape, bool)
    sq = np.maximum.accumulate(np.percentile(s[m], np.linspace(0, 100, 101)) + np.arange(101) * 1e-4)
    rq = np.percentile(r[m], np.linspace(0, 100, 101))
    L = np.interp(s, sq, rq)
    rv = r[m].astype(np.int32).clip(0, 255); rc = np.asarray(ref, np.float32)[m]
    cnt = np.bincount(rv, minlength=256).astype(np.float32)
    lut = np.stack([np.bincount(rv, rc[:, c], 256) for c in range(3)], -1)
    k = cv2.getGaussianKernel(31, 6).ravel()
    cs = np.convolve(cnt, k, 'same')[:, None]; ls = np.stack([np.convolve(lut[:, c], k, 'same') for c in range(3)], -1)
    lut = ls / np.maximum(cs, 1e-3)
    lut = lut - luma(lut[None])[0][:, None] + np.arange(256, dtype=np.float32)[:, None]   # keep luma exact
    li = np.clip(L, 0, 255)
    i0 = np.floor(li).astype(np.int32).clip(0, 254); t = (li - i0)[..., None]
    out = lut[i0] * (1 - t) + lut[i0 + 1] * t
    chroma = np.asarray(img, np.float32) - s[..., None]
    return np.clip(out + chroma * own, 0, 255)


# ================================================================ shot 5 (160-179): the B&W portrait flicker
# reference: thirteen black-and-white portraits cut every one to two frames, each placed so the eyes sit in the
# same spot (one face recurs in variants, the others are interleaved). ours: Michael is the recurring face
# (town hall, face-print verified, smiling or calm three-quarter moments); Osceola (Robert John Curtis, 1838),
# Ponce de Leon (engraving) and Pedro Menendez de Aviles (engraving) take the others' slots; each is turned to
# B&W, aligned eye-to-eye on the reference face of its slot and matched to that frame's tones.
# Michael stills were checked at full size for eyes and mouth (closed mouth, closed smile or grin, eyes open, no
# mid-word, parted-lip or eyes-down frames): 8517.3 calm, 8513.65 closed smile, 8.05 closed smile, 1.75 grin,
# 8.15 closed smile, 8513.85 grin, 1.6 grin
S5_SEGS = [(160, 161, 'M', 8517.3), (161, 163, 'M', 8513.65), (163, 165, 'M', 8.05), (165, 166, 'M', 1.75),
           (166, 167, 'osceola', 0), (167, 169, 'osceola', 1), (169, 171, 'ponce', 0), (171, 172, 'ponce', 1),
           (172, 174, 'menendez', 0), (174, 175, 'menendez', 1), (175, 177, 'M', 8.15), (177, 178, 'M', 8513.85),
           (178, 180, 'M', 1.6)]
STILL_EYES = {'osceola': (OSCEOLA, (940, 621), (1085, 615)), 'ponce': (PONCE, (402, 407), (552, 437)),
              'menendez': (MENENDEZ, (943, 860), (999, 862))}
FACE_LOG = f'{P}/work/michael_scores.json'


def michael_frame(t):
    """town hall frame at t with Michael's eye landmarks; refuses anything under the 0.45 face-print match"""
    import faceid
    ref = np.load(MREF)
    im = faceid.frame(TOWN, t)
    best = None
    for d in faceid.detect(im, 0.5):
        s = float(np.dot(faceid.embed(im, d), ref))
        if best is None or s > best[0]:
            best = (s, d)
    assert best is not None and best[0] > 0.45, f'no verified Michael at {t}'
    d = best[1]
    log = json.load(open(FACE_LOG)) if os.path.exists(FACE_LOG) else {}
    log[f'townhall {t}s'] = round(best[0], 3); json.dump(log, open(FACE_LOG, 'w'), indent=1)
    return im, (d[4], d[5]), (d[6], d[7])


def align_eyes(img, e1, e2, t1, t2, extra=1.0):
    e1, e2, t1, t2 = [np.array(p, np.float64) for p in (e1, e2, t1, t2)]
    v, u = e2 - e1, t2 - t1
    s = np.linalg.norm(u) / np.linalg.norm(v) * extra
    ang = np.arctan2(u[1], u[0]) - np.arctan2(v[1], v[0])
    c, si = np.cos(ang) * s, np.sin(ang) * s
    mid_e, mid_t = (e1 + e2) / 2, (t1 + t2) / 2
    M = np.array([[c, -si, 0], [si, c, 0]])
    M[:, 2] = mid_t - M[:, :2] @ mid_e
    return cv2.warpAffine(img, M.astype(np.float32), (SQ, SQ), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def ref_eyes(f):
    import faceid
    d = max(faceid.detect(np.ascontiguousarray(refsq(f)), 0.3), key=lambda x: x[2] * x[3])
    return (d[4], d[5]), (d[6], d[7])


def soften_skin(g):
    """gentle B&W skin smoothing that keeps edges (eyes, mouth, hair)"""
    b = cv2.bilateralFilter(g.astype(np.float32), 9, 18, 6)
    return g * 0.45 + b * 0.55


def shot_portraits(a, b):
    out = [None] * (b - a)
    for (s0, s1, who, t) in S5_SEGS:
        t1, t2 = ref_eyes(s0)
        if who == 'M':
            im, e1, e2 = michael_frame(t)
            g = soften_skin(luma(im))
            # a portrait ground like the paintings': the town hall's white wall replaced by dark grey paint
            mt = matte(im)
            mt = cv2.GaussianBlur(cv2.erode(mt, np.ones((7, 7), np.uint8)), (0, 0), 1.6)
            h_, w_ = g.shape
            yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
            vig = np.clip(1 - np.hypot((xx - e1[0]) / w_, (yy - e1[1]) / h_) * 1.4, 0, 1)
            ground = 52 + 46 * vig + fbm(h_, w_, int(t * 10) % 97, (16, 32, 64, 128), (1, .7, .5, .4)) * 14
            edge = np.clip(1 - np.abs(mt - 0.5) * 2, 0, 1)            # wall light caught in the hair edge
            g = g * (1 - edge * 0.5) + np.minimum(g, ground + 30) * edge * 0.5
            g = g * mt + ground * (1 - mt)
            extra = 1.0
        else:
            path, e1, e2 = STILL_EYES[who]
            g = luma(imread(path))
            extra = 1.0 + 0.08 * t                    # the variant slot is the same portrait a touch closer
        al = align_eyes(g, e1, e2, t1, t2, extra)
        ref = luma(refsq(s0))
        # tones: mean / spread matched to the reference frame inside the face box, then a soft S-curve
        fm = np.zeros((SQ, SQ), bool); fm[120:400, 110:300] = True
        al = (al - al[fm].mean()) / (al[fm].std() + 1e-3) * ref[fm].std() + ref[fm].mean()
        al = 255 / (1 + np.exp(-(np.clip(al, 0, 255) - 128) / 60)) * 1.12 - 15
        fr = np.repeat(al[..., None], 3, 2)
        for f in range(s0, s1):
            out[f - a] = u8(grain(fr, 4, f))
    return out


# ================================================================ shot 6 (180-227): soldiers in the spiky cut-out
# reference: a red-coated column marching (handheld, following), cut out on black with a dark falloff at the
# edges, below a spiky crown of grey stonework centred above their heads. ours: St Augustine's British garrison
# reenactors (Change of Flags, the 1763 handover) filing out of the Castillo de San Marcos with muskets, cut out the
# same way below a spiky sunburst cut from the Castillo's coquina wall, the gator shield centred in it.
CROWN_C = (288, 150)


def coquina(w, h, seed=0):
    """a w x h patch of real coquina wall (Castillo de San Marcos, Highsmith photo), cropped at random"""
    im = imread(CASTILLO2)
    rng = np.random.default_rng(seed)
    k = min(1.6, 800 / h, 2200 / w)                      # source px per output px, within the wall face
    x0 = int(rng.uniform(450, 2700 - k * w)); y0 = int(rng.uniform(1080, 1880 - k * h))
    return cv2.resize(im[y0:y0 + int(k * h), x0:x0 + int(k * w)], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)


def stone_crown():
    """coquina sunburst crown (rgb, alpha) on the 576 square"""
    S = SQ; k4 = 4
    al = np.zeros((S * k4, S * k4), np.uint8)
    c = np.array(CROWN_C, np.float64)
    n = 14
    for k in range(n):
        th = np.pi * 2 * k / n - np.pi / 2
        L = 215 if k % 2 == 0 else 165
        wd = 2 * np.pi / n * 0.55
        pts = [c + 90 * np.array([np.cos(th - wd), np.sin(th - wd)]), c + L * np.array([np.cos(th), np.sin(th)]),
               c + 90 * np.array([np.cos(th + wd), np.sin(th + wd)])]
        cv2.fillPoly(al, [(np.array(pts) * k4).astype(np.int32)], 255, cv2.LINE_AA)
    cv2.circle(al, (int(c[0] * k4), int(c[1] * k4)), 116 * k4, 255, -1, cv2.LINE_AA)
    al = cv2.resize(al, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    # rough, chipped edges
    n1 = fbm(S, S, 31, (4, 8, 16), (1, .6, .3))
    al = np.clip((cv2.GaussianBlur(al, (0, 0), 2.5) - 0.5 + n1 * 0.18) * 6 + 0.5, 0, 1)
    tex = coquina(S, S, 4)
    g = luma(tex)
    g = (g - g.mean()) * 1.5 + 92                                    # dark, contrasty grey stone, as the reference
    tex = np.repeat(np.clip(g, 8, 255)[..., None], 3, 2) * np.array([0.93, 0.97, 1.0], np.float32)
    # shading: lit from the top left, darker towards the tips
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.hypot(xx - c[0], yy - c[1])
    tex *= (1.0 - np.clip((r - 90) / 150, 0, 1) * 0.55)[..., None]
    return tex, al


FLAGS_CLIP = f'{HOME}/UFCR_STOCK/yt_fl/sta_change_of_flags.mp4'   # St Augustine Change of Flags reenactment


def garrison_march():
    """the British garrison's redcoats filing out of the Castillo's sally port (14.02-15.12 s, the take before the
    courtyard march used for the map shot), slowed 0.69x with minterpolate to fill 48 frames; with person mattes"""
    def make():
        fr = grab(FLAGS_CLIP, 14.02, 48, vf='trim=duration=1.12,setpts=PTS/0.69,minterpolate=fps=30:mi_mode=mci',
                  size=(1920, 1080))
        out = []
        for f in fr:
            c = cv2.resize(np.ascontiguousarray(f[280:820, 800:1340]), (SQ, SQ), interpolation=cv2.INTER_AREA)
            a = matte(c)
            out.append(np.dstack([c, (a * 255).astype(np.uint8)]))
        return np.stack(out)
    return cached('garrison_march', make)


def shot_crown(a, b):
    fr4 = garrison_march()
    tex, cal = stone_crown()
    yy, xx = np.mgrid[0:SQ, 0:SQ].astype(np.float32)
    fall = np.clip(1.25 - np.hypot((xx - 300) / 330, (yy - 330) / 360) * 1.1, 0.1, 1)[..., None]
    ref_m = None
    out = []
    for k, f in enumerate(range(a, b)):
        ref = refsq(f)
        rm = luma(ref) > 14
        src = fr4[k][..., :3].astype(np.float32); al = fr4[k][..., 3].astype(np.float32) / 255
        al = np.clip((al - 0.15) * 1.4, 0, 1)
        al *= np.clip((540 - xx) / 70, 0, 1)                   # a bystander at the right edge stays in the dark
        sm = al > 0.5
        # tones: luma spread matched to the reference's lit area, colour kept and pushed (its punchy grade)
        L = luma(src)
        Ln = (L - L[sm].mean()) / (L[sm].std() + 1e-3) * luma(ref)[rm].std() * 1.2 + luma(ref)[rm].mean() * 0.85
        col = src - L[..., None]
        g = np.clip(Ln[..., None] + col * 1.5, 0, 255) * fall ** 1.6
        fr = np.zeros((SQ, SQ, 3), np.float32)
        ang = 0.06 * k
        M = cv2.getRotationMatrix2D(CROWN_C, ang, 1.0)
        t2 = cv2.warpAffine(tex, M, (SQ, SQ), flags=cv2.INTER_LINEAR)
        a2 = cv2.warpAffine(cal, M, (SQ, SQ), flags=cv2.INTER_LINEAR)
        paste(fr, t2 * 0.85, a2, 0, 0)
        paste(fr, g, al, 0, 0)
        # the gator shield centred in the crown, in front of the column (the reference's crown centre is clear)
        lr, la = logo_at(128)
        place(fr, lr, la, CROWN_C[0], CROWN_C[1] - 22, 1.0, ang)
        out.append(u8(grain(fr, 3, f)))
    return out


# ================================================================ shot 7 (228-270): soldiers marching under a map
# reference: red-coated soldiers marching past a fort wall (camera tracking), with everything above the wall's
# top (the top ~45%) replaced by a static antique world map with the British Empire's lands washed red.
# ours: the British garrison's redcoats marching across the Castillo de San Marcos courtyard in St Augustine's
# Change of Flags reenactment (the 1763 handover), under John Cary's 1806 map of the Southeast with Florida washed
# red and the gator shield stamped on it as a seal. A small Union flag on a pole is painted out; the clip's
# caption is cropped away below the frame.
MAP_LINE = 262                                     # the map's lower edge in the square (the wall top in ours)


def cary_florida():
    """the map band (576 x 300) with Florida (the yellow-washed East Florida and the pink West Florida strip)
    washed red like the reference's empire, and its red mask"""
    def make():
        im = imread(CARY)
        x0, y0, x1, y1 = 40, 1330, 3800, 3110
        c = im[y0:y1, x0:x1].astype(np.float32)
        hsv = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_RGB2HSV).astype(np.int16)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        yellow = (h > 14) & (h < 32) & (s > 38) & (v > 150)
        pink = ((h < 10) | (h > 160)) & (s > 30) & (v > 150)
        yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
        # East Florida: the yellow wash; West Florida: the pink strip south of Georgia, west of the peninsula
        ef = yellow & (xx > 1600) & (xx < 2750) & (yy > 180)
        wf = pink & (xx > 280) & (xx < 1720) & (yy > 180) & (yy < 520)
        m = (ef | wf).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        keep = np.zeros_like(m)
        for j in range(1, n):
            if st[j, 4] > 20000:
                keep[lab == j] = 1
        keep = cv2.morphologyEx(keep, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)).astype(np.float32)
        out = cv2.resize(c, (576, 272), interpolation=cv2.INTER_AREA)
        km = cv2.resize(keep, (576, 272), interpolation=cv2.INTER_AREA)
        return np.dstack([out, km[..., None] * 255]).astype(np.float32)
    return cached('cary_florida', make)


def map_layer():
    """map band with the red wash (ink lines kept by multiplying) and the gator seal, 576 x 272"""
    mp = np.asarray(cary_florida(), np.float32)
    rgb = mp[..., :3].copy(); m = cv2.GaussianBlur(mp[..., 3] / 255, (0, 0), 0.8)
    red = np.array([226, 34, 38], np.float32)
    paper = rgb / np.maximum(luma(rgb)[..., None], 1) * 0 + luma(rgb)[..., None] / 235
    rgb = rgb * (1 - m[..., None]) + red * np.clip(paper, 0, 1.05) * m[..., None]
    # the seal: a red ink double ring with the gator shield, stamped in the Atlantic beside the peninsula
    sx, sy = 452, 132
    ring = np.zeros(rgb.shape[:2], np.float32)
    cv2.circle(ring, (sx * 4, sy * 4), 46 * 4, 1.0, 5, cv2.LINE_AA, 2)
    cv2.circle(ring, (sx * 4, sy * 4), 40 * 4, 1.0, 3, cv2.LINE_AA, 2)
    for k in range(24):
        th = 2 * np.pi * k / 24
        cv2.circle(ring, (int((sx + 43 * np.cos(th)) * 4), int((sy + 43 * np.sin(th)) * 4)), 4, 1.0, -1, cv2.LINE_AA, 2)
    ring *= np.clip(0.75 + fbm(*ring.shape, 9, (2, 4, 8), (1, .5, .3)) * 0.5, 0, 1)   # uneven stamp ink
    rgb = multiply(rgb, 255 - ring[..., None] * (255 - np.array([150, 20, 24], np.float32)), 1.0)
    lr, la = logo_at(62)
    place(rgb, lr, la * 0.95, sx, sy + 1, 1.0, 8)
    return rgb


def redcoats():
    """the 43 marching frames (15.19 s), Union flag painted out, cropped to the square, with person mattes"""
    def make():
        raw = np.load(f'{CACHE}/redcoats_raw.npy', mmap_mode='r') if os.path.exists(f'{CACHE}/redcoats_raw.npy') \
            else grab(f'{HOME}/UFCR_STOCK/yt_fl/sta_change_of_flags.mp4', 15.19, 43, fps=30000 / 1001)
        # the camera is locked off: a clean plate of the wall behind the flag takes, per pixel, the frame where it
        # is least like flag cloth (least saturated, not glaring white); the flag is then whatever differs from
        # the plate above the men's hats, and is replaced by the plate
        Y0_, Y1_, X0_, X1_ = 180, 418, 480, 840
        stack = np.stack([np.asarray(f[Y0_:Y1_, X0_:X1_]) for f in raw])
        hsv = np.stack([cv2.cvtColor(np.ascontiguousarray(x), cv2.COLOR_RGB2HSV) for x in stack]).astype(np.float32)
        cost = hsv[..., 1] + np.maximum(0, hsv[..., 2] - 200) * 3
        order = np.argsort(cost, 0)[:8]                                     # the 8 least flag-like frames
        plate = np.take_along_axis(stack, order[..., None].repeat(3, -1), 0).astype(np.float32)
        plate = np.median(plate, 0)
        out = []
        for i, f in enumerate(raw):
            f = np.array(f)
            sub = f[Y0_:Y1_, X0_:X1_].astype(np.float32)
            d = np.abs(cv2.GaussianBlur(sub, (0, 0), 2) - cv2.GaussianBlur(plate, (0, 0), 2)).max(-1)
            m = (d > 28).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)), np.ones((11, 11), np.uint8))
            mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]
            mm[-6:] *= np.linspace(1, 0, 6)[:, None, None]                  # fade out above the hats
            f[Y0_:Y1_, X0_:X1_] = u8(sub * (1 - mm) + plate * mm)
            c = cv2.resize(f[0:840, 330:1170], (SQ, SQ), interpolation=cv2.INTER_AREA)
            a = matte(c)
            out.append(np.dstack([c, (a * 255).astype(np.uint8)]))
        return np.stack(out)
    return cached('redcoats', make)


def shot_map(a, b):
    rc = redcoats(); mp = map_layer()
    yy = np.arange(SQ, dtype=np.float32)[:, None]
    out = []
    for k, f in enumerate(range(a, b)):
        ref = refsq(f)
        src = rc[min(k, len(rc) - 1)][..., :3].astype(np.float32)
        al = rc[min(k, len(rc) - 1)][..., 3].astype(np.float32) / 255
        lo = np.zeros((SQ, SQ), bool); lo[MAP_LINE + 10:] = True
        g = lab_match(src, ref, 0.85, lo, lo)
        # the map over everything above the line; the soldiers (hats, muskets) stay in front of it
        line = MAP_LINE + 3 * np.sin(np.arange(SQ) / 37.0)[None, :]
        mmask = np.clip((line - yy) / 2 + 0.5, 0, 1)
        front = np.clip((al - 0.3) * 2, 0, 1) * (yy > 150)
        mm = mmask * (1 - front)
        mpf = np.zeros((SQ, SQ, 3), np.float32); mpf[:272] = mp
        mpf = lab_match(mpf, ref, 0.35, mmask > 0.5, mmask > 0.5) * 0.5 + mpf * 0.5
        fr = g * (1 - mm[..., None]) + mpf * mm[..., None]
        out.append(u8(grain(fr, 3, f)))
    return out


# ================================================================ shot 8 (271-356): torn stone with footage inside
# reference: torn stone cut-outs (carved Roman heads and reliefs) on black, morphing from piece to piece, each with
# a band of battle footage across its middle (~34-66% of its height) and a matted gladiator breaking out of the
# band over the stone; the whole fades to black over 333-339 and stays black to the end.
# ours: torn coquina slabs cut in the gator-shield shape with the shield's gator and stars carved into the stone,
# a band of UFCR footage across each (the 11 March ballroom, its crowd, the night flag lineup, the Swamp), Michael
# Michael breaking out of the first and last bands (drawn above every other layer, so nothing crosses his face), then
# the full-colour gator shield with a small JOIN UFCR once he has gone, faded out on the reference's own curve.
# His runs are clean on every frame (closed smile into a grin): town hall 8513.63-8513.93 s at 0.6x and
# 8.00-8.20 s at 0.5x, slowed with minterpolate after choosing the run.
S8_PIECES = [  # (first, last, band source, start s, band crop centre y, Michael town hall s, his speed, seed)
    (271, 287, UFEVENT, 440.0, 0.45, 8513.63, 0.6, 1), (284, 298, BALLROOM, 129.0, 0.5, None, 1, 2),
    (295, 308, LINEUP, 4.0, 0.33, None, 1, 3), (305, 319, SWAMP, 2.0, 0.5, None, 1, 4),
    (316, 329, BALLROOM, 140.0, 0.55, 8.0, 0.5, 5)]
S8_LAST_OUT = 328                                  # the last piece (and Michael) is gone by this frame
S8_END = (328, 340)                                # the full-colour shield with JOIN UFCR, after Michael has gone
S8_FADE = {332: 1.0, 333: 0.89, 334: 0.75, 335: 0.6, 336: 0.43, 337: 0.32, 338: 0.18, 339: 0.07, 340: 0.0}
PW = 450                                           # slab width (the reference's pieces are ~400 wide)


def torn_shield(w, seed):
    """the gator shield's silhouette at width w with torn, chipped edges: alpha (h, w)"""
    _, la = logo_at(w)
    h = la.shape[0]
    pad = 24
    a = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); a[pad:pad + h, pad:pad + w] = la
    n1 = fbm(*a.shape, seed, (3, 6, 12, 24), (1, .7, .4, .25))
    d = cv2.GaussianBlur(a, (0, 0), 5)
    t = np.clip((d - 0.5 + n1 * 0.30) * 9 + 0.5, 0, 1)
    return t


def carved_slab(w, seed):
    """coquina slab in the shield shape with the gator and stars carved in relief: (rgb, alpha)"""
    al = torn_shield(w, seed)
    H_, W_ = al.shape
    tex = coquina(W_, H_, seed + 10)
    g = luma(tex)
    tex = tex * 0.55 + np.repeat(g[..., None], 3, 2) * 0.45                   # weathered, greyer stone
    tex = tex * np.array([0.86, 0.95, 1.04], np.float32)                      # the reference's cool stone
    lr, la = logo_at(w)
    pad = (W_ - w) // 2
    emb = np.zeros((H_, W_), np.float32)
    # carved: the gator, stars and letters (anything darker than the white field) cut into the stone
    ink = np.clip((235 - luma(lr)) / 120, 0, 1) * la
    emb[pad:pad + ink.shape[0], pad:pad + w] = ink
    e = cv2.GaussianBlur(emb, (0, 0), 1.6)
    gx = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=3)
    shade = (gx + gy) * 60                                                    # lit from the top left
    tex = tex * (1 - e[..., None] * 0.28) + shade[..., None]
    # rim of the shield carved as a bevel
    rim = cv2.GaussianBlur(al, (0, 0), 3)
    rx = cv2.Sobel(rim, cv2.CV_32F, 1, 0, ksize=3); ry = cv2.Sobel(rim, cv2.CV_32F, 0, 1, ksize=3)
    tex = tex + ((rx + ry) * 40)[..., None]
    return np.clip(tex, 0, 255), al


def band_frames(src, t, n, key, speed=0.6):
    def make():
        if src == TOWN:
            # the town hall, slowed (minterpolate) for Michael's breakout
            return grab(TOWN, t, n, vf=f'setpts=PTS/{speed},minterpolate=fps=30:mi_mode=mci', size=(1920, 1080))
        big = src in (UFEVENT, SWAMP)
        return grab(src, t, n, size=(1920, 1080) if big else (1280, 720))
    return cached(f'band_{key}', make)


def michael_breakout(fr):
    """Michael's matted figure from a town hall frame, face-print checked, cropped to head and shoulders"""
    import faceid
    ref = np.load(MREF)
    im = np.ascontiguousarray(fr)
    best = None
    for d in faceid.detect(im, 0.5):
        s = float(np.dot(faceid.embed(im, d), ref))
        if best is None or s > best[0]:
            best = (s, d)
    assert best is not None and best[0] > 0.45
    d = best[1]
    cx, cy, fh = d[0] + d[2] / 2, d[1] + d[3] / 2, d[3]
    x0, y0 = int(cx - fh * 2.2), int(cy - fh * 1.1)
    S = int(fh * 4.4)
    c = im[max(0, y0):y0 + S, max(0, x0):x0 + S]
    a = matte(np.ascontiguousarray(c))
    # keep only Michael: the matte component under his face
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
    fx, fy = int(cx - max(0, x0)), int(cy - max(0, y0))
    j = lab[min(fy, lab.shape[0] - 1), min(fx, lab.shape[1] - 1)]
    if j > 0:
        keep = cv2.dilate((lab == j).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
        a = a * cv2.GaussianBlur(keep, (0, 0), 2)
    return c.astype(np.float32), a, best[0]


def s8_piece(k, p, j):
    """frame j of piece k: (rgb, alpha) of the slab with its band, and Michael's breakout layer (rgb, alpha) on the
    same canvas or None"""
    f0, f1, src, t, bcy, mt, msp, seed = p
    n = f1 - f0
    slab, sa = carved_slab(PW, seed)
    sa = sa.copy()
    H_, W_ = sa.shape
    canvas = slab.copy()
    b0, b1 = int(H_ * 0.36), int(H_ * 0.64)
    fr = band_frames(src, t, n + 2, f'{seed}')
    band = cover(np.asarray(fr[min(j, len(fr) - 1)]), W_, b1 - b0, 0.5, bcy).astype(np.float32)
    bl = luma(band)
    band = band * 0.6 + bl[..., None] * 0.4                                    # the reference's muted band
    band = band * np.array([1.06, 1.0, 0.86], np.float32)                     # warm, as its battle footage
    n1 = fbm(H_, W_, seed + 50, (2, 4, 8), (1, .6, .3))                        # torn band edges
    yy = np.arange(H_, dtype=np.float32)[:, None]
    bm = np.clip((yy - b0 - n1 * 5) / 1.5, 0, 1) * np.clip((b1 - yy + n1 * 5) / 1.5, 0, 1)
    full = np.zeros_like(canvas); full[b0:b1] = band
    canvas = canvas * (1 - bm[..., None]) + full * bm[..., None]
    if mt is not None:
        mf = band_frames(TOWN, mt, n + 2, f'm{seed}_{mt}_{msp}', msp)
        mrgb, ma, sc = michael_breakout(mf[min(j, len(mf) - 1)])
        log = json.load(open(FACE_LOG)) if os.path.exists(FACE_LOG) else {}
        log.setdefault(f'townhall {mt}s ({msp}x)', []).append(round(sc, 3))
        json.dump(log, open(FACE_LOG, 'w'), indent=1)
        big = k == len(S8_PIECES) - 1
        s = (H_ * (0.92 if big else 0.72)) / mrgb.shape[0]
        mr = cv2.resize(mrgb, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        mal = cv2.resize(ma, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        mal *= np.clip((mal.shape[0] - np.arange(mal.shape[0], dtype=np.float32)) / (0.3 * mal.shape[0]), 0, 1)[:, None]
        mr = mr * 0.8 + luma(mr)[..., None] * 0.2
        x = int(W_ * (0.46 if big else 0.32) - mr.shape[1] / 2); y = int(H_ * (0.02 if big else 0.14))
        mc = np.zeros((H_, W_, 3), np.float32); paste(mc, mr, mal, x, y)
        tmp = np.zeros((H_, W_, 3), np.float32); paste(tmp, np.ones_like(mr), mal, x, y)
        return canvas, sa, (mc, tmp[..., 0])
    return canvas, sa, None


def end_card():
    """the full-colour gator shield with a small JOIN UFCR under it, on black: (rgb, alpha) on the square"""
    fr = np.zeros((SQ, SQ, 3), np.float32); al = np.zeros((SQ, SQ), np.float32)
    lr, la = logo_at(300)
    glow = cv2.GaussianBlur(np.pad(la, 40), (0, 0), 18) * 0.35
    paste(fr, np.full(glow.shape + (3,), 255, np.float32) * np.array([1.0, 0.86, 0.62], np.float32), glow,
          288 - 150 - 40, 250 - lr.shape[0] // 2 - 40)
    paste(fr, lr, la, 288 - 150, 250 - lr.shape[0] // 2)
    im = Image.new('L', (SQ * 2, 120), 0); d = ImageDraw.Draw(im)
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Copperplate.ttc', 54)
    txt = 'J O I N   U F C R'
    tw = d.textlength(txt, font=font)
    d.text(((SQ * 2 - tw) / 2, 20), txt, font=font, fill=255)
    t = cv2.resize(np.asarray(im, np.float32) / 255, (SQ, 60), interpolation=cv2.INTER_AREA)
    y = 250 + lr.shape[0] // 2 + 28
    fr[y:y + 60] = fr[y:y + 60] * (1 - t[..., None]) + np.array([244, 238, 226], np.float32) * t[..., None]
    al = np.clip(luma(fr) / 30, 0, 1)
    return fr, al


def shot_stone(a, b):
    out = []
    endc = end_card()
    for f in range(a, b):
        fr = np.zeros((SQ, SQ, 3), np.float32)
        if f >= 340:
            out.append(u8(fr)); continue
        layers = []
        for k, p in enumerate(S8_PIECES):
            f0, f1 = p[0], p[1]
            if not (f0 <= f < f1):
                continue
            w = 1.0
            if k > 0 and f < S8_PIECES[k - 1][1]:
                w = (f - f0 + 1) / (S8_PIECES[k - 1][1] - f0 + 1)
            if k + 1 < len(S8_PIECES) and f >= S8_PIECES[k + 1][0]:
                w = 1 - (f - S8_PIECES[k + 1][0] + 1) / (f1 - S8_PIECES[k + 1][0] + 1)
            if k == len(S8_PIECES) - 1:
                w *= np.clip((S8_LAST_OUT - f) / 3, 0, 1)
            layers.append((k, p, f - f0, w))
        tops = []
        for k, p, j, w in layers:
            rgb, al, mich = s8_piece(k, p, j)
            u = j / max(1, p[1] - p[0] - 1)
            sc = (1.0 + 0.06 * u) * (1.0 if k % 2 == 0 else 1.04)
            ang = (-2.0 + 3.0 * u) * (1 if k % 2 == 0 else -1)
            cx, cy = 300 + (k % 3 - 1) * 8 - 6 * u, 286 + 4 * u
            tmp = np.zeros((SQ, SQ, 3), np.float32); place(tmp, rgb, al, cx, cy, sc, ang)
            ta = np.zeros((SQ, SQ, 3), np.float32); place(ta, np.ones_like(rgb), al, cx, cy, sc, ang)
            fr = fr * (1 - ta * w) + tmp * w
            if mich is not None and w >= 0.5:
                tops.append((mich, cx, cy, sc, ang, 1.0))
        # Michael above every slab, always at full opacity (he enters and leaves at the dissolves' midpoints), so no
        # carved lettering ever shows through his face
        for (mrgb, mal), cx, cy, sc, ang, w in tops:
            tmp = np.zeros((SQ, SQ, 3), np.float32); place(tmp, mrgb, mal, cx, cy, sc, ang)
            ta = np.zeros((SQ, SQ, 3), np.float32); place(ta, np.ones_like(mrgb), mal, cx, cy, sc, ang)
            fr = fr * (1 - ta * w) + tmp * w
        # tone: the lit area's mean brought near the reference frame's
        ref = refsq(f); rm = luma(ref) > 14; om = luma(fr) > 14
        if rm.sum() > 500 and om.sum() > 500 and f < S8_END[0]:
            g = np.clip(luma(ref)[rm].mean() / max(1, luma(fr)[om].mean()), 0.75, 1.3)
            fr = fr * g
        if f >= S8_END[0]:
            assert not tops, 'the end card must not appear while Michael is on screen'
            we = min(1, (f - S8_END[0] + 1) / 4)
            fr = fr * (1 - endc[1][..., None] * we) + endc[0] * endc[1][..., None] * we
        gain = np.interp(f, list(S8_FADE), list(S8_FADE.values())) if f >= 332 else 1.0
        out.append(u8(grain(fr * gain, 2.5, f) * (gain > 0)))
    return out


# ================================================================ assembly
SHOTS = [(0, 33, 'statue'), (33, 76, 'disc'), (76, 106, 'ship'), (106, 160, 'sails'), (160, 180, 'portraits'),
         (180, 228, 'crown'), (228, 271, 'map'), (271, 357, 'stone')]


def render_all(only=None):
    frames = {}
    for a, b, name in SHOTS:
        p = f'{CACHE}/shot_{name}.npy'
        if only is None or name in only or not os.path.exists(p):
            out = globals()['shot_' + name](a, b)
            np.save(p, np.stack(out))
            print('rendered', name, a, b, flush=True)
        frames[name] = np.load(p, mmap_mode='r')
    return frames


def encode(frames):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
           '-i', REF, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
           '-c:a', 'copy', '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    blank = np.zeros((H, W, 3), np.uint8)
    for a, b, name in SHOTS:
        sh = frames[name]
        assert len(sh) == b - a, (name, len(sh))
        for k in range(b - a):
            fr = blank.copy(); fr[Y0:Y0 + SQ] = sh[k]
            pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    print('wrote', OUT)


def review(frames):
    """reference and ours side by side at each shot's middle (plus a second frame for the long ones)"""
    picks = []
    for a, b, name in SHOTS:
        ms = [(a + b) // 2] if b - a < 45 else [a + (b - a) // 4, a + 3 * (b - a) // 4]
        if name == 'stone':
            ms = [278, 300, 316, 330]
        picks += [(a, b, name, m) for m in ms]
    tw = 220; cols = 4
    rows = (len(picks) + cols - 1) // cols
    im = Image.new('RGB', (cols * (2 * tw + 12), rows * (tw + 20)), 'white'); d = ImageDraw.Draw(im)
    for i, (a, b, name, m) in enumerate(picks):
        x, y = (i % cols) * (2 * tw + 12), (i // cols) * (tw + 20)
        im.paste(Image.fromarray(refsq(m)).resize((tw, tw)), (x, y + 16))
        im.paste(Image.fromarray(np.asarray(frames[name][m - a])).resize((tw, tw)), (x + tw, y + 16))
        d.text((x + 2, y + 2), f'{a}-{b - 1} {name}  f{m}  ref | ours', fill='black')
    im.save(f'{P}/work/review.png')


if __name__ == '__main__':
    only = set(sys.argv[1:]) or None
    if only == {'encode'}:                         # re-encode from the cached shots
        only = set()
    if only is None and os.path.exists(FACE_LOG):
        os.remove(FACE_LOG)
    fr = render_all(only)
    encode(fr)
    review(fr)
