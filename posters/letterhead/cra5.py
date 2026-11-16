# The owner's pick (cra3 'capitol'), layout untouched, with FRAC elements worked into it:
# a striped sun setting between the dome and the tower, thin sunburst lines, a faint halftone David,
# glitch-crystal shards, a palm silhouette. Art is built here; the page reuses cra3's template exactly.
import sys, math, numpy as np, cv2
exec(open('/Users/YOU/FCR_LETTERHEAD/study/faint.py').read().split("# ---------------------------------------------------------------- versions")[0])
src = open('/Users/YOU/FCR_LETTERHEAD/study/cra3.py').read().split('\nRIGHT =')[0]
ns = {}; exec(src, ns); TPL, FONTS = ns['TPL'], ns['FONTS']

SUN = (765, 1335, 380)          # centre x, centre y, diameter: in the gap between dome and tower
DAVID = '/Users/YOU/FCR_LETTERHEAD/vibe/cut/david.png'


def rays(cx, cy, r0, r1, a0, a1, step):
    def d(lay, w):
        for ang in np.arange(a0, a1 + 1e-6, step):
            t = math.radians(ang)
            cv2.line(lay, (int(2 * (cx + r0 * math.cos(t))), int(2 * (cy + r0 * math.sin(t)))),
                     (int(2 * (cx + r1 * math.cos(t))), int(2 * (cy + r1 * math.sin(t)))), 255, w, cv2.LINE_AA)
    return d


def shard_full(pts, **kw):
    kw.setdefault('block', 5)
    s, (x, y) = frac.shard(pts, **kw)
    return s, x, y


def layers(sun_on=True, palm_on=True, david_op=0.10, crystals=True, sun_cols=('#fa5a2e', '#ffb33c')):
    """under: transparent layer drawn before the Capitol (sun, rays). over: after it (palm, crystals, David)."""
    under = np.zeros((H, W, 4), np.float32)
    cx, cy, d = SUN
    if sun_on:
        glow = np.zeros((H, W), np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        glow = np.exp(-(((xx - cx) / 420) ** 2 + ((yy - cy) / 300) ** 2))
        over(under, mono(glow, '#ff7a3a'), 0, 0, 0.35)
        over(under, sun(d, sun_cols[0], sun_cols[1], stripes=6), cx - d / 2, cy - d / 2)
    if crystals:
        # a crystal formation behind the skyline, right of the tower (FRAC's right-hand crystals)
        for pts, sd, pl, gl, tint, op in [([(1060, 1700), (1170, 1180), (1265, 1300), (1372, 1080), (1400, 1180), (1400, 1700)], 301, 6, 14, '#2a3f8a', 0.95),
                                          ([(1250, 1130), (1305, 1030), (1372, 1140)], 302, 2, 8, '#5f8fe0', 0.9)]:
            s_, x_, y_ = shard_full(pts, poly=pl, glitch=gl, seed=sd, tint=tint, alpha=1.0)
            over(under, s_, x_, y_, op)
    r = lines(rays(cx, cy, d / 2 + 30, 760, -172, -8, 6.5), 1)
    y = np.arange(H, dtype=np.float32)[:, None]
    r = r * np.clip((y - 1010) / 170, 0, 1)                       # rays live between the copy and the skyline
    over(under, mono(r, '#f4efe6'), 0, 0, 0.22)

    ov = np.zeros((H, W, 4), np.float32)
    if david_op:
        dv = screen_of(DAVID, w=640, cell=7.0, light=True, gamma=0.95)
        over(ov, mono(dv, '#f4efe6'), 742, 455, david_op)
    if palm_on:
        palm = silhouette(FC + 'palm_sabal3.png', h=470)
        over(ov, mono(palm, '#0a1230'), -150, H - 470 + 30, 0.92)
    return under, ov


CAP = ('<img class="a" src="art/capitol_dark.png" style="left:-60px;top:1080px;width:1470px">'
       '<div class="a" style="left:0;top:1520px;width:1350px;height:168px;background:linear-gradient(180deg,rgba(10,18,48,0),rgba(10,18,48,.85))"></div>')
BASE = dict(fg='#f4efe6', body='#e9e3d8', accent='#ff7a45', l0='#4a1a12', l1='#b8401f', l2='#f0562a',
            r1='', r2='', r3='', right='', gblend='overlay', gop='.32', extra='.sun { display: none; } .ring { display: none; }')
GRAD = 'linear-gradient(180deg, #0f1a40 0%, #0f1a40 52%, #2a2552 66%, #b4472f 82%, #f0703a 90%, #f59a55 100%)'
MAGENTA = 'linear-gradient(180deg, #0f1a40 0%, #10194a 48%, #34195a 60%, #a41d62 72%, #e2422f 84%, #f2763a 92%, #f7a052 100%)'

V = {
    'sunset':  dict(bg=GRAD, layers=dict()),
    'magenta': dict(bg=MAGENTA, layers=dict(), l0='#4a1030', l1='#c81d6f', l2='#f0562a'),
    'light':   dict(bg=GRAD, layers=dict(sun_on=False, palm_on=False, crystals=False, david_op=0.11)),
}

if __name__ == '__main__':
    for k, v in V.items():
        u, o = layers(**v['layers'])
        save(u, S + f'art/c5_{k}_under.png'); save(o, S + f'art/c5_{k}_over.png')
        args = dict(BASE); args.update({kk: vv for kk, vv in v.items() if kk != 'layers'})
        args['art'] = f'<img class="a" src="art/c5_{k}_under.png" style="left:0;top:0;width:1350px;height:1688px">' + CAP + \
                      f'<img class="a" src="art/c5_{k}_over.png" style="left:0;top:0;width:1350px;height:1688px">'
        open(S + f'cra5_{k}.html', 'w').write(TPL.format(name=k, fonts=FONTS, **args))
        print(k, flush=True)
