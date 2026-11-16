# CRA format (placement, 20deg stripes, underline, type roles) over the faint UFCR layer.
# Stripes: two bands + a hairline per corner, even gaps, each fading along its length (cleaner than CRA's five).
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght,SOFT,WONK@9..144,300..900,0..100,0..1&family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR release {k}</title>{fonts}
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1350px; height: 1688px; }}
.p {{ position: relative; width: 1350px; height: 1688px; overflow: hidden; color: {fg}; }}
.a {{ position: absolute; }}
.L {{ position: absolute; inset: 0; width: 1350px; height: 1688px; }}
.band {{ position: absolute; top: -300px; height: 2400px; transform: rotate(20deg); }}
.la {{ left: 40px; width: 150px; background: linear-gradient(180deg, {a1} 0%, {a1} 34%, transparent 64%); }}
.lb {{ left: 212px; width: 58px; background: linear-gradient(180deg, {a2} 0%, {a2} 30%, transparent 58%); }}
.lh {{ left: 292px; width: 6px; background: linear-gradient(180deg, {a1} 0%, {a1} 26%, transparent 52%); opacity: .8; }}
.ra {{ left: 1150px; width: 170px; background: linear-gradient(0deg, {b1} 0%, {b1} 30%, transparent 60%); }}
.rb {{ left: 1342px; width: 64px; background: linear-gradient(0deg, {b2} 0%, {b2} 34%, transparent 62%); }}
.rh {{ left: 1122px; width: 6px; background: linear-gradient(0deg, {bh} 0%, {bh} 24%, transparent 50%); opacity: .35; }}
.ring {{ left: 0; top: 0; width: 1350px; height: 1688px; }}
.k {{ left: 0; right: 0; top: 90px; text-align: center; font-family: Archivo; font-stretch: 118%; font-weight: 700; font-size: 23px; letter-spacing: .16em; }}
.h {{ left: 0; right: 0; top: 150px; text-align: center; font-family: Archivo; font-stretch: 116%; font-weight: 850; text-transform: uppercase; line-height: 1.04; }}
.h span {{ display: inline-block; white-space: nowrap; }}
.brush {{ left: 185px; top: 420px; width: 980px; height: 60px; filter: drop-shadow(0 5px 7px rgba(5,8,30,{bsh})); }}
.b {{ left: 120px; right: 120px; top: 528px; font-family: Fraunces; font-variation-settings: 'opsz' 30, 'SOFT' 0, 'WONK' 0; font-weight: 400; font-size: 47px; line-height: 1.42; color: {body}; }}
.b p + p {{ margin-top: 40px; }}
.b strong {{ font-weight: 650; color: {fg}; }}
.b .u {{ color: {fg}; font-weight: 650; text-decoration: underline; text-decoration-color: {ul}; text-decoration-thickness: 4px; text-underline-offset: 8px; }}
.foot {{ left: 110px; right: 104px; bottom: 96px; display: flex; align-items: center; justify-content: space-between; }}
.lock {{ display: flex; align-items: center; gap: 24px; }}
.lock img {{ width: 148px; filter: drop-shadow(0 6px 14px rgba(5,5,30,.35)); }}
.w1 {{ font-family: Archivo; font-stretch: 116%; font-weight: 850; font-size: 31px; line-height: 1.04; text-transform: uppercase; }}
.w3 {{ margin-top: 8px; font-family: Fraunces; font-style: italic; font-variation-settings: 'opsz' 30; font-size: 23px; }}
.c {{ text-align: right; font-family: Archivo; font-stretch: 116%; text-transform: uppercase; }}
.c .t {{ font-weight: 600; font-size: 18px; letter-spacing: .26em; margin-right: -.26em; opacity: .85; }}
.c .e {{ margin-top: 8px; font-weight: 800; font-size: 27px; letter-spacing: .02em; }}
.grain {{ position: absolute; inset: 0; background: url(art/grain.png); mix-blend-mode: {gb}; opacity: {go}; }}
</style></head><body><div class="p">
<img class="L" src="art/f_{k}_under.png">
<div class="band la"></div><div class="band lb"></div><div class="band lh"></div>
<div class="band ra"></div><div class="band rb"></div><div class="band rh"></div>
<img class="L" src="art/f_{k}_over.png">

<div class="a k">PRESS RELEASE &nbsp;|&nbsp; OCT. 4, 2026 &nbsp;|&nbsp; FOR IMMEDIATE RELEASE</div>
<div class="a h"><div><span class="same">Florida College</span></div><div><span id="fitline" data-fit="1100">Republicans Launches</span></div><div><span class="same">State Federation</span></div></div>
<img class="a brush" src="art/brush_110.png">
<div class="a b">
<p><strong>Florida College Republicans</strong> is officially launching as a statewide federation, chartered by the Republican Party of Florida and part of College Republicans of America.</p>
<p>We are Florida patriots training the next generation of conservative leaders and staffing Republican campaigns, offices and organizations.</p>
<p>New chapters are forming now. Join or start one at <span class="u">flcollegegop.com</span></p>
</div>
<div class="a foot">
<div class="lock"><img src="art/crest.png"><div><div class="w1">Florida College<br>Republicans</div><div class="w3">Chartered by the RPOF</div></div></div>
<div class="c"><div class="t">Media Contact</div><div class="e">flcollegegop@gmail.com</div></div>
</div>
<div class="grain"></div>
</div><script src="fit.js"></script>
<script>document.fonts.ready.then(function(){{setTimeout(function(){{var f=document.getElementById('fitline').style.fontSize;document.querySelectorAll('.same').forEach(function(e){{e.style.fontSize=f}})}},60)}});</script>
</body></html>'''
V = {
  'sunrise': dict(fg='#f4efe6', body='#e9e3d8', a1='#f0562a', a2='#ff9a3a', b1='#2b4fa0', b2='#4d6dc0', bh='#f4efe6', ul='#f0562a', bsh='.55', gb='overlay', go='.3', rcx=1010, rcy=860, rr=486, rop='.32'),
  'cream':   dict(fg='#13204a', body='#1f2a52', a1='#f0562a', a2='#f7a066', b1='#a9badc', b2='#cfd9ee', bh='#7f97c8', ul='#f0562a', bsh='.25', gb='multiply', go='.2', rcx=1010, rcy=860, rr=478, rop='.35'),
  'template':dict(fg='#f4efe6', body='#ebe4dc', a1='#e2245c', a2='#f0562a', b1='#1a4fd0', b2='#4a72dc', bh='#f4efe6', ul='#f0562a', bsh='.55', gb='overlay', go='.3', rcx=1010, rcy=880, rr=478, rop='.32'),
}
for k, v in V.items():
    v = dict(v); v['rd'] = 2 * v['rr']
    open(f'cra4_{k}.html', 'w').write(TPL.format(k=k, fonts=FONTS, **v))
