"""Print-craft image treatments for posters. Every function takes/returns PIL images.
CLI: python3 fx.py <op> in out [key=value ...]   e.g.  python3 fx.py halftone a.png b.png cell=10 angle=45 ink=#111
ops: bw, halftone, linescreen, photocopy, duotone, sticker, shadow, grunge, grain, cutout, riso"""
import sys, os, math
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageOps

RNG = np.random.default_rng(11)


def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _split(im):
    im = im.convert('RGBA'); a = np.asarray(im)[..., 3].astype(np.float32) / 255
    g = np.asarray(im.convert('L')).astype(np.float32) / 255
    return g, a


def _ink(cov, alpha, ink, paper=None):
    """coverage 0..1 -> RGBA: ink where covered, paper (or transparent) elsewhere."""
    h, w = cov.shape; ink = np.array(hexrgb(ink), np.float32)
    if paper is None:
        rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = ink; rgba[..., 3] = (cov * alpha * 255).clip(0, 255)
    else:
        p = np.array(hexrgb(paper), np.float32)
        rgb = p * (1 - cov[..., None]) + ink * cov[..., None]
        rgba = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def levels(g, lo=0.06, hi=0.94, gamma=1.0):
    return (((g - lo) / (hi - lo)).clip(0, 1)) ** gamma


def bw(im, lo=0.04, hi=0.92, gamma=1.0, clahe=2.0):
    """Contrasty editorial black & white (keeps alpha)."""
    im = im.convert('RGBA'); a = im.getchannel('A')
    g = np.asarray(im.convert('L'))
    if clahe: g = cv2.createCLAHE(clipLimit=float(clahe), tileGridSize=(8, 8)).apply(g)
    g = (levels(g / 255., float(lo), float(hi), float(gamma)) * 255).astype(np.uint8)
    out = Image.fromarray(g).convert('RGBA'); out.putalpha(a); return out


def halftone(im, cell=10, angle=45, ink='#111111', paper=None, lo=0.05, hi=0.95, gamma=1.0, shape='dot'):
    """AM halftone with rotated screen. Dark -> big dots. shape=dot|square."""
    cell = float(cell); g, a = _split(im)
    g = levels(g, float(lo), float(hi), float(gamma)); dark = 1 - g
    h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = math.radians(float(angle)); u = xx * math.cos(t) + yy * math.sin(t); v = -xx * math.sin(t) + yy * math.cos(t)
    fu = (u / cell) % 1 - .5; fv = (v / cell) % 1 - .5
    # sample tone at cell centres (blurred tone is close enough and avoids moire)
    tone = cv2.GaussianBlur(dark, (0, 0), cell / 2.5)
    if shape == 'square':
        d = np.maximum(np.abs(fu), np.abs(fv)) * 2; r = np.sqrt(tone)
    else:
        d = np.sqrt(fu ** 2 + fv ** 2) * 2; r = np.sqrt(tone) * 1.42
    aa = 1.5 / cell
    cov = ((r - d) / aa + .5).clip(0, 1)
    return _ink(cov, a, ink, paper)


def linescreen(im, period=9, angle=0, ink='#111111', paper=None, lo=0.05, hi=0.95, gamma=1.0, wave=0.0):
    """Engraved line screen: line thickness follows darkness (the Chauvin-poster look)."""
    period = float(period); g, a = _split(im)
    dark = 1 - levels(cv2.GaussianBlur(g, (0, 0), period / 4), float(lo), float(hi), float(gamma))
    h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = math.radians(float(angle)); v = -xx * math.sin(t) + yy * math.cos(t)
    if float(wave): v = v + float(wave) * np.sin(xx / (period * 6))
    f = np.abs((v / period) % 1 - .5) * 2  # 0 at line centre .. 1 between lines
    aa = 1.5 / period
    cov = ((dark - f) / aa + .5).clip(0, 1)
    return _ink(cov, a, ink, paper)


def photocopy(im, thresh=0.5, noise=0.08, ink='#141414', paper=None, blur=0.8, speckle=0.0015):
    """Xerox: crushed threshold with toner noise and speckle."""
    g, a = _split(im)
    g = cv2.GaussianBlur(g, (0, 0), float(blur)) + RNG.normal(0, float(noise), g.shape).astype(np.float32)
    cov = (g < float(thresh)).astype(np.float32)
    sp = RNG.random(g.shape) < float(speckle); cov[sp] = 1
    cov = cv2.GaussianBlur(cov, (0, 0), .6)
    return _ink(cov, a, ink, paper)


def duotone(im, dark='#101820', light='#f2ead8', lo=0.03, hi=0.97, gamma=1.0):
    g, a = _split(im); g = levels(g, float(lo), float(hi), float(gamma))
    d = np.array(hexrgb(dark), np.float32); l = np.array(hexrgb(light), np.float32)
    rgb = d * (1 - g[..., None]) + l * g[..., None]
    return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')


def sticker(im, width=14, color='#ffffff', shadow=0, shadow_color='#000000', sdx=10, sdy=10, smooth=3):
    """Die-cut sticker border around an RGBA cutout (+ optional hard offset shadow)."""
    im = im.convert('RGBA'); width = int(width); pad = width + int(max(abs(int(sdx)), abs(int(sdy)))) + 8
    big = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); big.paste(im, (pad, pad), im)
    a = np.asarray(big)[..., 3]
    m = (a > 100).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (width * 2 + 1, width * 2 + 1))
    m = cv2.dilate(m, k); m = cv2.GaussianBlur(m, (0, 0), int(smooth)); m = ((m > 127) * 255).astype(np.uint8)
    m = cv2.GaussianBlur(m, (0, 0), .7)
    out = Image.new('RGBA', big.size, (0, 0, 0, 0))
    if int(shadow):
        sh = Image.new('RGBA', big.size, hexrgb(shadow_color) + (0,)); sh.putalpha(Image.fromarray(m))
        out.paste(sh, (int(sdx), int(sdy)), sh)
    border = Image.new('RGBA', big.size, hexrgb(color) + (0,)); border.putalpha(Image.fromarray(m))
    out = Image.alpha_composite(out, border); out = Image.alpha_composite(out, big)
    return out.crop(out.getbbox())


def shadow(im, dx=12, dy=12, color='#000000', blur=0):
    """Hard (print) offset shadow under an RGBA layer."""
    im = im.convert('RGBA'); dx, dy = int(dx), int(dy); pad = max(abs(dx), abs(dy)) + int(float(blur) * 3) + 2
    out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, hexrgb(color) + (0,)); sh.putalpha(im.getchannel('A'))
    if float(blur): sh = sh.filter(ImageFilter.GaussianBlur(float(blur)))
    out.paste(sh, (pad + dx, pad + dy), sh); out.paste(im, (pad, pad), im)
    return out.crop(out.getbbox())


def grunge(size=(1080, 1350), base='#1c1c1c', ink='#3a3a3a', seed=3, scratches=60, density=0.5):
    """Procedural photocopy/grunge ground: mottled toner clouds + streaks + scratches + specks."""
    w, h = [int(x) for x in size]; r = np.random.default_rng(int(seed))
    def cloud(s):
        n = r.random((h // s + 2, w // s + 2)).astype(np.float32)
        return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    c = cloud(180) * .5 + cloud(60) * .3 + cloud(14) * .2
    c = (c - c.min()) / (c.max() - c.min())
    m = ((c > 1 - float(density)) * (c - (1 - float(density))) / float(density)).astype(np.float32)
    fine = r.random((h, w)).astype(np.float32); m = m * (0.55 + 0.45 * (fine > .35))
    streak = cv2.GaussianBlur(r.random((h, 1)).astype(np.float32).repeat(w, 1), (0, 0), 1.2)
    m += (streak > .985) * .35
    sc = np.zeros((h, w), np.float32)
    for _ in range(int(scratches)):
        x0, y0 = r.integers(0, w), r.integers(0, h); L = r.integers(30, 260); ang = r.normal(1.57, .35)
        cv2.line(sc, (int(x0), int(y0)), (int(x0 + L * math.cos(ang)), int(y0 + L * math.sin(ang))), float(r.uniform(.3, .9)), 1, cv2.LINE_AA)
    m += sc; m += (r.random((h, w)) < .0012) * 1.0
    m = cv2.GaussianBlur(m.clip(0, 1), (0, 0), .6)
    b = np.array(hexrgb(base), np.float32); i = np.array(hexrgb(ink), np.float32)
    rgb = b * (1 - m[..., None]) + i * m[..., None]
    return Image.fromarray(rgb.clip(0, 255).astype(np.uint8))


def grain(im, amount=0.06, size=1.6, mono=True):
    """Luminance-weighted clumpy film grain (survives IG compression at size 1.5-2)."""
    im = im.convert('RGB'); a = np.asarray(im).astype(np.float32) / 255; h, w = a.shape[:2]
    s = float(size); n = RNG.normal(0, 1, (int(h / s) + 1, int(w / s) + 1)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]
    L = a.mean(2, keepdims=True); wgt = 0.35 + 2.6 * L * (1 - L)
    out = a + n * float(amount) * wgt
    return Image.fromarray((out.clip(0, 1) * 255).astype(np.uint8))


def riso(layers, paper='#f3eee2', offsets=None):
    """Overprint RGBA ink layers with multiply + misregistration. layers: [(img, '#hex')]"""
    base = None
    for k, (im, colr) in enumerate(layers):
        im = im.convert('RGBA')
        if base is None: base = np.ones((im.height, im.width, 3), np.float32) * np.array(hexrgb(paper), np.float32) / 255
        dx, dy = (offsets or [(0, 0), (3, -2), (-2, 3), (2, 2)])[k % 4]
        a = np.roll(np.roll(np.asarray(im)[..., 3].astype(np.float32) / 255, dy, 0), dx, 1)
        a *= 0.82 + 0.18 * RNG.random(a.shape).astype(np.float32)
        ink = np.array(hexrgb(colr), np.float32) / 255
        base = base * (1 - a[..., None] + a[..., None] * ink)
    return Image.fromarray((base * 255).clip(0, 255).astype(np.uint8))


def torn(im, rough=14, seed=5, edges='tblr'):
    """Torn-paper edge: noisy alpha along chosen edges (t,b,l,r) + a thin paper-white fibre rim."""
    im = im.convert('RGBA'); w, h = im.size; r = np.random.default_rng(int(seed)); rough = float(rough)
    def prof(n):
        p = cv2.resize(r.random((1, n // 12 + 2)).astype(np.float32), (n, 1), interpolation=cv2.INTER_CUBIC)[0]
        return (p * .7 + r.random(n).astype(np.float32) * .3) * rough
    m = np.ones((h, w), np.float32); yy, xx = np.mgrid[0:h, 0:w]
    rim = np.zeros((h, w), np.float32)
    for e in edges:
        if e in 'tb':
            p = prof(w); d = yy if e == 't' else (h - 1 - yy); cut = d < p[None, :]
            rimz = (d < p[None, :] + 5) & ~cut
        else:
            p = prof(h); d = xx if e == 'l' else (w - 1 - xx); cut = d < p[:, None]; rimz = (d < p[:, None] + 5) & ~cut
        m[cut] = 0; rim[rimz] = 1
    a = np.asarray(im).astype(np.float32); rgb = a[..., :3]
    rgb = rgb * (1 - rim[..., None] * .85) + 245 * rim[..., None] * .85
    al = a[..., 3] * m
    return Image.fromarray(np.dstack([rgb, al]).clip(0, 255).astype(np.uint8), 'RGBA')


def posterize(im, colors=('#112b45', '#d7262d', '#70a0b1', '#f7e3a8'), cuts=(0.3, 0.52, 0.72), smooth=2.0):
    """Fairey-style flat tone separation: luminance -> N flat inks (dark->light), smoothed shapes."""
    g, a = _split(im)
    g = cv2.bilateralFilter((g * 255).astype(np.uint8), 9, 40, 9).astype(np.float32) / 255
    if float(smooth): g = cv2.GaussianBlur(g, (0, 0), float(smooth))
    idx = np.digitize(g, [float(c) for c in cuts])
    pal = np.array([hexrgb(c) for c in colors], np.uint8)
    rgb = pal[idx]
    return Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), 'RGBA')


def _kv(args):
    out = {}
    for s in args:
        k, v = s.split('=', 1); out[k] = v
    return out


if __name__ == '__main__':
    op, *rest = sys.argv[1:]
    if op == 'grunge':
        out, kw = rest[0], _kv(rest[1:])
        if 'size' in kw: kw['size'] = kw['size'].split('x')
        grunge(**kw).save(out); sys.exit()
    src, out, kw = rest[0], rest[1], _kv(rest[2:])
    if op == 'cutout':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cutout import cutout
        cutout(src, out, float(kw.get('feather', 1.2))); sys.exit()
    im = Image.open(src)
    if 'width' in kw and op != 'sticker':
        w = int(kw.pop('width')); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    res = globals()[op](im, **kw)
    res.save(out)
    print(out, res.size)
