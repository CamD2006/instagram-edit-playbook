# CRA press-release content inside the FRAC sun: body copy flows in the circle (CSS shape-outside).
import math
CX, CY, R = 675, 900, 510
def arc_pts(side, n=72):
    pts = []
    if side == 'L':   # region left of the circle, in the left float's own box (0..R wide)
        pts = [(0, 0), (R, 0)]
        for i in range(n + 1):
            a = math.radians(270 - 180 * i / n)
            pts.append((R + R * math.cos(a), R + R * math.sin(a)))
        pts += [(R, 2 * R), (0, 2 * R)]
    else:             # region right of the circle, in the right float's own box
        pts = [(0, 0), (R, 0), (R, 2 * R), (0, 2 * R)]
        for i in range(n + 1):
            a = math.radians(90 - 180 * i / n)
            pts.append((R * math.cos(a), R + R * math.sin(a)))
    return 'polygon(' + ', '.join(f'{x:.1f}px {y:.1f}px' for x, y in pts) + ')'

rr = 534
def arc(d0, d1):
    p = lambda d: (CX + rr * math.cos(math.radians(d)), CY + rr * math.sin(math.radians(d)))
    (x0, y0), (x1, y1) = p(d0), p(d1)
    return f'M {x0:.1f} {y0:.1f} A {rr} {rr} 0 0 1 {x1:.1f} {y1:.1f}', 2 * math.pi * rr * ((d1 - d0) % 360) / 360
lp, ll = arc(168, 246)
rp, rl = arc(294, 372)

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR release sun {v}</title>{fonts}
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1350px; height: 1688px; }}
.p {{ position: relative; width: 1350px; height: 1688px; overflow: hidden; color: #0d0d10; }}
.a {{ position: absolute; }}
.L {{ position: absolute; left: 0; top: 0; width: 1350px; height: 1688px; }}
.x {{ font-family: Archivo; font-stretch: 125%; text-transform: uppercase; white-space: nowrap; }}
.k {{ left: 0; right: 0; top: 72px; text-align: center; font-weight: 700; font-size: 19px; letter-spacing: .3em; color: #fff; }}
.k span {{ margin-right: -.3em; }}
.l1 {{ left: 0; right: 0; top: 112px; text-align: center; font-weight: 900; line-height: .84; }}
.l2 {{ left: 0; right: 0; top: 208px; text-align: center; font-weight: 700; letter-spacing: .34em; color: #fff; line-height: 1; }}
.l2 span {{ margin-right: -.34em; }}
.l3 {{ left: 0; right: 0; top: 272px; text-align: center; font-weight: 900; line-height: .84; }}
[data-fit] {{ display: inline-block; }}
.brush {{ left: 245px; top: 340px; width: 860px; height: 46px; }}
.sunbox {{ left: {sx}px; top: {sy}px; width: {d}px; height: {d}px; }}
.fl {{ float: left; width: {r}px; height: {d}px; shape-outside: {pl}; shape-margin: 50px; }}
.fr {{ float: right; width: {r}px; height: {d}px; shape-outside: {pr}; shape-margin: 50px; }}
.tx {{ padding-top: {pt}px; text-align: center; font-family: Archivo; font-stretch: 100%; font-weight: 500; font-size: {fs}px; line-height: 1.36; }}
.tx p + p {{ margin-top: 24px; }}
.orn {{ font-size: 22px; letter-spacing: .2em; margin: 0 0 22px; color: #0d0d10; }}
.tx strong {{ font-weight: 800; }}
.tx .u {{ font-weight: 800; text-decoration: underline; text-decoration-color: #fff; text-decoration-thickness: 4px; text-underline-offset: 7px; }}
.ring {{ left: 0; top: 0; width: 1350px; height: 1688px; }}
.foot {{ left: 92px; right: 92px; bottom: 70px; display: flex; align-items: center; justify-content: space-between; color: #fff; }}
.lock {{ display: flex; align-items: center; gap: 22px; }}
.lock img {{ width: 132px; filter: drop-shadow(0 6px 14px rgba(5,5,30,.4)); }}
.w1 {{ font-weight: 800; font-size: 23px; line-height: 1.15; letter-spacing: .08em; }}
.w3 {{ margin-top: 10px; font-weight: 700; font-size: 13px; letter-spacing: .32em; opacity: .85; }}
.c {{ text-align: right; }}
.c .t {{ font-weight: 700; font-size: 14px; letter-spacing: .34em; margin-right: -.34em; opacity: .85; }}
.c .e {{ margin-top: 10px; font-weight: 800; font-size: 21px; letter-spacing: .1em; margin-right: -.1em; }}
.grain {{ position: absolute; inset: 0; background: url(art/grain.png); mix-blend-mode: overlay; opacity: .3; }}
</style></head><body><div class="p">
<img class="L" src="art/fs_{v}_bg.png">
<svg class="a ring" viewBox="0 0 1350 1688"><defs><path id="rl" d="{lp}"/><path id="rr" d="{rp}"/></defs>
<g font-family="Archivo" font-stretch="118%" font-weight="600" font-size="17" fill="#fff" fill-opacity=".92">
<text><textPath href="#rl" textLength="{ll:.0f}" lengthAdjust="spacing">FLORIDA COLLEGE REPUBLICANS</textPath></text>
<text><textPath href="#rr" textLength="{rl:.0f}" lengthAdjust="spacing">STATE FEDERATION &#8226; OCT. 2026</textPath></text></g></svg>
<div class="a sunbox"><div class="fl"></div><div class="fr"></div>
<div class="tx"><div class="orn">&#9733; &nbsp; &#9733; &nbsp; &#9733;</div>
<p><strong>Florida&nbsp;College&nbsp;Republicans</strong> is officially launching as a statewide federation, chartered by the Republican Party of Florida and part of College Republicans of America.</p>
<p>We are Florida patriots training the next generation of conservative leaders.</p>
<p>New chapters are forming now. Join or start one at <span class="u">flcollegegop.com</span></p>
</div></div>
<img class="L" src="art/fs_{v}_fg.png">
<div class="a x k"><span>Press Release &nbsp;|&nbsp; Oct. 4, 2026 &nbsp;|&nbsp; For Immediate Release</span></div>
<div class="a x l1"><span data-fit="1120">Florida College</span></div>
<div class="a x l2"><span data-fit="1150">Republicans Launches</span></div>
<div class="a x l3"><span data-fit="760">State Federation</span></div>
<img class="a brush" src="art/brush_110_white.png">
<div class="a foot x">
<div class="lock"><img src="art/crest.png"><div><div class="w1">Florida College<br>Republicans</div><div class="w3">Chartered by the RPOF</div></div></div>
<div class="c"><div class="t">Media Contact</div><div class="e">flcollegegop@gmail.com</div></div>
</div>
<div class="grain"></div>
</div><script src="fit.js"></script></body></html>'''
import sys
fs = float(sys.argv[1]) if len(sys.argv) > 1 else 36
pt = int(sys.argv[2]) if len(sys.argv) > 2 else 70
for v in ['main', 'capitol']:
    open(f'fs_{v}.html', 'w').write(TPL.format(v=v, fonts=FONTS, sx=CX - R, sy=CY - R, d=2 * R, r=R, pl=arc_pts('L'), pr=arc_pts('R'),
                                               pt=pt, fs=fs, lp=lp, ll=ll, rp=rp, rl=rl))
