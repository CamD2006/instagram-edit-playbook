# CRA format, FRAC poster styling.
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR release FRAC {v}</title>{fonts}
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1350px; height: 1688px; }}
.p {{ position: relative; width: 1350px; height: 1688px; overflow: hidden; color: #0d0d10; }}
.a {{ position: absolute; }}
.L {{ position: absolute; left: 0; top: 0; width: 1350px; height: 1688px; }}
.x {{ font-family: Archivo; font-stretch: 125%; text-transform: uppercase; white-space: nowrap; }}
.k {{ left: 0; right: 0; top: 84px; text-align: center; font-weight: 700; font-size: 19px; letter-spacing: .3em; color: #fff; }}
.k span {{ margin-right: -.3em; }}
.l1 {{ left: 0; right: 0; top: 132px; text-align: center; font-weight: 900; line-height: .84; }}
.l2 {{ left: 0; right: 0; top: 232px; text-align: center; font-weight: 700; letter-spacing: .34em; color: #fff; line-height: 1; }}
.l2 span {{ margin-right: -.34em; }}
.l3 {{ left: 0; right: 0; top: 298px; text-align: center; font-weight: 900; line-height: .84; }}
[data-fit] {{ display: inline-block; }}
.brush {{ left: 205px; top: 374px; width: 940px; height: 54px; }}
.b {{ left: 120px; right: 120px; top: 468px; font-family: Archivo; font-stretch: 100%; font-weight: 500; font-size: 42px; line-height: 1.42; }}
.b p + p {{ margin-top: 34px; }}
.b strong {{ font-weight: 800; }}
.b .u {{ font-weight: 800; text-decoration: underline; text-decoration-color: #fff; text-decoration-thickness: 4px; text-underline-offset: 8px; }}
.ring {{ left: 0; top: 0; width: 1350px; height: 1688px; }}
.foot {{ left: 92px; right: 92px; bottom: 76px; display: flex; align-items: center; justify-content: space-between; color: #fff; }}
.lock {{ display: flex; align-items: center; gap: 22px; }}
.lock img {{ width: 136px; filter: drop-shadow(0 6px 14px rgba(5,5,30,.4)); }}
.w1 {{ font-weight: 800; font-size: 24px; line-height: 1.15; letter-spacing: .08em; }}
.w3 {{ margin-top: 10px; font-weight: 700; font-size: 13px; letter-spacing: .32em; opacity: .85; }}
.c {{ text-align: right; }}
.c .t {{ font-weight: 700; font-size: 14px; letter-spacing: .34em; margin-right: -.34em; opacity: .85; }}
.c .e {{ margin-top: 10px; font-weight: 800; font-size: 21px; letter-spacing: .1em; margin-right: -.1em; }}
.grain {{ position: absolute; inset: 0; background: url(art/grain.png); mix-blend-mode: overlay; opacity: .3; }}
</style></head><body><div class="p">
<img class="L" src="art/fr_{v}_bg.png">
<svg class="a ring" viewBox="0 0 1350 1688"><defs><path id="r" d="M 418.9 1399.5 A 262 262 0 1 1 931.1 1399.5"/></defs>
<text font-family="Archivo" font-weight="600" font-size="17" letter-spacing="1.5" fill="#fff" fill-opacity=".92"><textPath href="#r" startOffset="0" textLength="930" lengthAdjust="spacing">FLORIDA COLLEGE REPUBLICANS &#8226; STATE FEDERATION &#8226; OCT. 2026</textPath></text></svg>
<img class="L" src="art/fr_{v}_fg.png">
<div class="a x k"><span>Press Release &nbsp;|&nbsp; Oct. 4, 2026 &nbsp;|&nbsp; For Immediate Release</span></div>
<div class="a x l1"><span data-fit="1120">Florida College</span></div>
<div class="a x l2"><span data-fit="1150">Republicans Launches</span></div>
<div class="a x l3"><span data-fit="760">State Federation</span></div>
<img class="a brush" src="art/brush_110_white.png">
<div class="a b">
<p><strong>Florida College Republicans</strong> is officially launching as a statewide federation, chartered by the Republican Party of Florida and part of College Republicans of America.</p>
<p>We are Florida patriots training the next generation of conservative leaders.</p>
<p>New chapters are forming now. Join or start one at <span class="u">flcollegegop.com</span></p>
</div>
<div class="a foot x">
<div class="lock"><img src="art/crest.png"><div><div class="w1">Florida College<br>Republicans</div><div class="w3">Chartered by the RPOF</div></div></div>
<div class="c"><div class="t">Media Contact</div><div class="e">flcollegegop@gmail.com</div></div>
</div>
<div class="grain"></div>
</div><script src="fit.js"></script></body></html>'''
for v in ['main', 'capitol']:
    open(f'fr_{v}.html', 'w').write(TPL.format(v=v, fonts=FONTS))
