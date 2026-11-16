# FRAC style, CRA press-release content, one composition: the sun is the centre of the page and holds the
# body copy; David rises inside its lower edge; the grey bust, landscape and crystals wrap its rim.
import sys, math, numpy as np, cv2
exec(open('/Users/YOU/FCR_LETTERHEAD/study/frac_pr.py').read().split("def build(")[0])

CX, CY, R = 675, 900, 510


def build(variant='main'):
    stops = [(0, '#f7962f'), (0.18, '#f27229'), (0.38, '#e94f25'), (0.56, '#e0402b'), (0.70, '#b0465c'),
             (0.79, '#4f5aa6'), (0.87, '#2a5aac'), (1, '#1b4b9c')]
    glows = [('#ffb04a', 1300, 40, 420, 280, 0.45), ('#3d7fd0', 1250, 1640, 420, 280, 0.35)]
    c = field(stops, glows=glows, seed=191, g=0.03)
    C = '#f4efe6'
    M = variant == 'capitol'
    mx = (lambda pts: [(W - x, y) for x, y in pts]) if M else (lambda pts: pts)
    # sunburst behind the sun, orbit circles, FRAC's top and bottom fans
    over(c, mono(lines(rays(CX, CY, R + 60, R + 300, 0, 360, 7.5)), C), 0, 0, 0.13)
    over(c, mono(lines(rays(675, -60, 70, 300, 20, 160, 11)), C), 0, 0, 0.18)
    over(c, mono(lines(circles([(CX, CY, R + 44), (CX - 20, CY + 10, R + 110), (CX + 30, CY - 30, R + 190)]), 1), C), 0, 0, 0.30)
    # pale crystal frame behind the headline's corner
    s, x, y = shard_rgba(mx([(-40, 262), (170, 255), (300, 300), (270, 500), (60, 600), (-40, 560)]), poly=7, glitch=3, seed=193, tint='#dfe6ff', alpha=0.62, light=1.3)
    over(c, s, x, y)
    # landscape piece behind the lower rim
    if M:
        pc = load(S + '../vibe/cut/capitol.png'); pc = pc[:int(pc.shape[0] * 0.86)]
        pc = resize(pc, w=700); pc[..., :3] = grain(pc[..., :3], 0.03, 4)
        pc = fade_edges(pc, bottom=110, left=120)
        over(c, pc, 841, 1495 - pc.shape[0])
    else:
        pc = load(S + '../vibe/src/mb_fabulous.jpg'); ph = pc.shape[0]; pc = pc[int(ph * 0.10):int(ph * 0.93)]
        pc = resize(pc, w=760); pc[..., :3] = grain(pc[..., :3], 0.04, 4)
        pc = fade_edges(pc, top=120, bottom=120, right=220)
        over(c, pc, -120, 1110)
    # dark crystals at the rim
    for pts, sd, pl, gl, tint, al in [(mx([(930, 1530), (1040, 1090), (1150, 1250), (1260, 960), (1400, 1190), (1400, 1530)]), 195, 6, 14, '#2a3f8a', 0.97),
                                      (mx([(1215, 940), (1285, 790), (1375, 980)]), 196, 2, 8, '#5f8fe0', 0.9)]:
        if M and sd == 195:
            pts = [(x, y) for x, y in pts]
        s, x, y = shard_rgba(pts, poly=pl, glitch=gl, seed=sd, tint=tint, alpha=al, light=0.9)
        frac.shadow(c, s, x, y, dx=8, dy=12, blur=12, strength=0.4); over(c, s, x, y)
    # the sun: the page's centre and the body copy's ground
    sn = sun(2 * R, '#ffd780', '#ff8f3e')
    frac.shadow(c, sn, CX - R, CY - R, dx=0, dy=16, blur=26, strength=0.35)
    over(c, sn, CX - R, CY - R)
    over(c, mono(lines(circles([(CX, CY, R)]), 1), C), 0, 0, 0.55)
    # grey second bust at the lower left rim
    g = vibe.ht('antinous.png', w=285, cell=3.4, **dict(vibe.BUST, relight=0.35))
    g = vibe.duo(g, paper='#b9bfcc', ink='#2a2e3a'); g = fade_edges(g, bottom=120)
    frac.shadow(c, g, 40, 1050, dx=8, dy=12, blur=12, strength=0.3); over(c, g, 40, 1050)
    # blue footer field
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    t = np.clip((yy - 1475) / 90, 0, 1) * 0.92
    c = c * (1 - t) + hexc('#1b4b9c') * t
    c = grain(c, 0.025, 192)
    # David rises inside the sun's lower edge, on his own layer above the ring text
    fg = np.zeros((H, W, 4), np.float32)
    dav = vibe.tint(vibe.ht('david.png', w=560, cell=4.8, **vibe.DAVID), start=0.45)
    dav = fade_edges(dav, bottom=110)
    hh, ww = dav.shape[:2]
    sx, sy = CX - ww / 2 + 40, 1046
    a2 = np.zeros((hh + 60, ww + 60), np.float32); a2[30:30 + hh, 30:30 + ww] = dav[..., 3]
    a2 = cv2.GaussianBlur(a2, (0, 0), 10) * 0.35
    over(fg, np.dstack([np.zeros(a2.shape + (3,), np.float32) + hexc('#3a1408'), a2]), sx - 30 + 8, sy - 30 + 12)
    over(fg, dav, sx, sy)
    return c, fg


if __name__ == '__main__':
    for v in (sys.argv[1:] or ['main', 'capitol']):
        c, fg = build(v)
        save(c, S + f'art/fs_{v}_bg.png'); save(fg, S + f'art/fs_{v}_fg.png'); print(v, flush=True)
