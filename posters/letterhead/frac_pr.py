# The FRAC main poster's look (owner's design) in the CRA press-release format.
# Orange into blue gradient, black wide caps on orange, spaced white caps, halftone David on an orange sun
# with ring text, grey second bust, a colour Florida aerial, dark blue glitch crystals, a pale crystal frame,
# thin sunbursts and orbit circles. Body copy sits on the orange in black, as FRAC sets its black type.
import sys, math, numpy as np, cv2
exec(open('/Users/YOU/FCR_LETTERHEAD/study/faint.py').read().split("# ---------------------------------------------------------------- versions")[0])
sys.path.insert(0, '/Users/YOU/FCR_LETTERHEAD/vibe')
import vibe

SUN_C, SUN_D = (675, 1345), 440


def rays(cx, cy, r0, r1, a0, a1, step):
    def d(lay, w):
        for ang in np.arange(a0, a1 + 1e-6, step):
            t = math.radians(ang)
            cv2.line(lay, (int(2 * (cx + r0 * math.cos(t))), int(2 * (cy + r0 * math.sin(t)))),
                     (int(2 * (cx + r1 * math.cos(t))), int(2 * (cy + r1 * math.sin(t)))), 255, w, cv2.LINE_AA)
    return d


def shard_rgba(pts, **kw):
    kw.setdefault('block', 4)
    s, (x, y) = frac.shard(pts, **kw)
    return s, x, y


def fade_edges(a, top=0, bottom=0, left=0, right=0):
    h, w = a.shape[:2]
    y = np.arange(h, dtype=np.float32)[:, None]; x = np.arange(w, dtype=np.float32)[None, :]
    m = np.ones((h, w), np.float32)
    if top: m *= np.clip(y / top, 0, 1)
    if bottom: m *= np.clip((h - y) / bottom, 0, 1)
    if left: m *= np.clip(x / left, 0, 1)
    if right: m *= np.clip((w - x) / right, 0, 1)
    a[..., 3] *= m
    return a


def build(variant='main'):
    stops = [(0, '#f7962f'), (0.22, '#f37a2c'), (0.45, '#ec5a26'), (0.60, '#e4472b'), (0.68, '#b84a5a'),
             (0.75, '#5a58a2'), (0.82, '#2c5aac'), (1, '#1b4b9c')]
    glows = [('#ffb04a', 1300, 60, 420, 300, 0.45), ('#e8341b', 675, 820, 520, 360, 0.25), ('#3d7fd0', 1250, 1600, 420, 300, 0.35)]
    if variant == 'deep':
        stops = [(0, '#f58a2e'), (0.25, '#ee6a2a'), (0.48, '#e04a2a'), (0.60, '#b8333f'), (0.70, '#4a3f8f'),
                 (0.80, '#1f3f8c'), (1, '#132e6e')]
    c = field(stops, glows=glows, seed=91, g=0.03)
    C = '#f4efe6'
    # thin line work
    over(c, mono(lines(rays(675, -60, 70, 330, 20, 160, 11)), C), 0, 0, 0.20)
    over(c, mono(lines(rays(675, 1760, 110, 360, -160, -20, 11)), C), 0, 0, 0.18)
    over(c, mono(lines(circles([(SUN_C[0], SUN_C[1], 300), (SUN_C[0] - 30, SUN_C[1] - 10, 365), (SUN_C[0] + 40, SUN_C[1] - 60, 540)]), 1), C), 0, 0, 0.30)
    M = variant == 'capitol'
    mx = (lambda pts: [(W - x, y) for x, y in pts]) if M else (lambda pts: pts)
    # pale crystal frame, top corner (behind the headline's edge)
    s, x, y = shard_rgba(mx([(-40, 250), (190, 215), (380, 300), (330, 520), (90, 610), (-40, 560)]), poly=7, glitch=3, seed=93, tint='#dfe6ff', alpha=0.62, light=1.3)
    over(c, s, x, y)
    # the landscape piece: a colour Florida aerial (FRAC's hill town), or the Capitol in colour
    if M:
        pc = load(S + '../vibe/cut/capitol.png'); pc = pc[:int(pc.shape[0] * 0.86)]
        pc = resize(pc, w=820); pc[..., :3] = grain(pc[..., :3], 0.03, 4)
        pc = fade_edges(pc, bottom=110, left=200)
        over(c, pc, W - 820 + 120, 1490 - pc.shape[0])
    else:
        pc = load(S + '../vibe/src/mb_fabulous.jpg'); ph = pc.shape[0]; pc = pc[int(ph * 0.10):int(ph * 0.93)]
        pc = resize(pc, w=760); pc[..., :3] = grain(pc[..., :3], 0.04, 4)
        pc = fade_edges(pc, top=110, bottom=120, right=220)
        over(c, pc, -110, 1130)
    # dark blue glitch crystals (behind the lockup or contact block's upper area)
    for pts, sd, pl, gl, tint, al in [(mx([(920, 1520), (1040, 1120), (1150, 1270), (1255, 990), (1400, 1210), (1400, 1520)]), 95, 6, 14, '#2a3f8a', 0.97),
                                      (mx([(1190, 1000), (1265, 850), (1360, 1040)]), 96, 2, 8, '#5f8fe0', 0.9)]:
        s, x, y = shard_rgba(pts, poly=pl, glitch=gl, seed=sd, tint=tint, alpha=al, light=0.9)
        frac.shadow(c, s, x, y, dx=8, dy=12, blur=12, strength=0.4); over(c, s, x, y)
    # orange sun
    over(c, sun(SUN_D, '#fa5a2e', '#ffb33c'), SUN_C[0] - SUN_D / 2, SUN_C[1] - SUN_D / 2)
    # grey second bust, left, in front of the aerial
    g = vibe.ht('antinous.png', w=270, cell=3.4, **dict(vibe.BUST, relight=0.35))
    g = vibe.duo(g, paper='#b9bfcc', ink='#2a2e3a'); g = fade_edges(g, bottom=110)
    gx = 70
    frac.shadow(c, g, gx, 1110, dx=8, dy=12, blur=12, strength=0.3); over(c, g, gx, 1110)
    # blue footer field so the lockup and contact sit on solid blue, as FRAC's date block does
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    t = np.clip((yy - 1470) / 90, 0, 1) * 0.92
    c = c * (1 - t) + hexc('#1b4b9c') * t
    c = grain(c, 0.025, 92)
    # David, on his own layer above the ring text
    fg = np.zeros((H, W, 4), np.float32)
    dav = vibe.tint(vibe.ht('david.png', w=470, cell=4.6, **vibe.DAVID), start=0.42)
    dav = fade_edges(dav, bottom=90)
    hh, ww = dav.shape[:2]
    sx, sy = SUN_C[0] - ww / 2 + 30, SUN_C[1] - SUN_D / 2 + 10
    a2 = np.zeros((hh + 60, ww + 60), np.float32); a2[30:30 + hh, 30:30 + ww] = dav[..., 3]
    a2 = cv2.GaussianBlur(a2, (0, 0), 10) * 0.35
    over(fg, np.dstack([np.zeros(a2.shape + (3,), np.float32) + hexc('#07081c'), a2]), sx - 30 + 8, sy - 30 + 12)
    over(fg, dav, sx, sy)
    return c, fg


if __name__ == '__main__':
    for v in (sys.argv[1:] or ['main', 'capitol']):
        c, fg = build(v)
        save(c, S + f'art/fr_{v}_bg.png'); save(fg, S + f'art/fr_{v}_fg.png'); print(v, flush=True)
