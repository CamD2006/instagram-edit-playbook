# Statement: UWF charters a chapter of Florida College Republicans. Same family as the launch release (cra6).
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT,WONK@0,9..144,300..900,0..100,0..1;1,9..144,300..900,0..100,0..1&family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR statement UWF</title>{fonts}
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1350px; height: 1688px; }}
.p {{ position: relative; width: 1350px; height: 1688px; overflow: hidden; color: #f4efe6;
  background: linear-gradient(180deg, #0f1a40 0%, #0f1a40 54%, #2a2552 67%, #b4472f 82%, #f0703a 90%, #f59a55 100%); }}
.a {{ position: absolute; }}
.band {{ position: absolute; top: -300px; height: 2400px; transform: rotate(20deg); }}
.l0 {{ left: -260px; width: 200px; background: #4a1a12; }}
.l1 {{ left: -40px; width: 230px; background: #b8401f; }}
.l2 {{ left: 120px; width: 200px; background: #f0562a; }}
.l3 {{ left: 340px; width: 16px; background: #f0562a; opacity: .55; }}
.cap {{ left: {cx}px; top: {cy}px; width: {cw}px; }}
.capfade {{ left: 0; top: 1500px; width: 1350px; height: 188px; background: linear-gradient(180deg, rgba(10,18,48,0), rgba(10,18,48,.86)); }}
.k {{ left: 0; right: 0; top: 88px; text-align: center; font-family: Archivo; font-stretch: 112%; font-weight: 700; font-size: 23px; letter-spacing: .14em; }}
.h {{ left: 0; right: 0; top: 142px; text-align: center; font-family: Archivo; font-stretch: 100%; font-weight: 800; text-transform: uppercase; line-height: 1.04; }}
.h span {{ display: inline-block; white-space: nowrap; }}
.brush {{ left: 205px; top: {by}px; width: 940px; height: 56px; filter: drop-shadow(0 5px 7px rgba(5,8,30,.55)); }}
.logos {{ left: 0; right: 0; top: {ly}px; display: flex; justify-content: center; gap: 34px; }}
.lg {{ width: {bd}px; text-align: center; }}
.lg img {{ width: {bd}px; height: {bd}px; border-radius: 50%; box-shadow: 0 10px 24px rgba(4,8,30,.5); }}
.lg .n {{ margin-top: 14px; font-family: Archivo; font-stretch: 112%; font-weight: 800; font-size: 19px; letter-spacing: .18em; margin-right: -.18em; }}
.lg.new img {{ box-shadow: 0 0 0 6px #f0562a, 0 10px 28px rgba(4,8,30,.55); }}
.lg.new .n {{ color: #ff8a52; }}
.col {{ left: 120px; right: 120px; top: {ty}px; }}
.b {{ font-family: Fraunces; font-variation-settings: 'opsz' 30, 'SOFT' 0, 'WONK' 0; font-weight: 400; font-size: {fs}px; line-height: 1.42; color: #ebe5da; }}
.b p {{ text-wrap: pretty; }}
.b p + p {{ margin-top: {pg}px; }}
.b strong {{ font-weight: 650; color: #fff; }}
.b .u {{ text-decoration: underline; text-decoration-color: #f0562a; text-decoration-thickness: 4px; text-underline-offset: 8px; }}
.dl {{ font-family: Archivo; font-stretch: 112%; font-weight: 800; font-size: .62em; letter-spacing: .12em; color: #ffffff; margin-right: .5em; vertical-align: .12em; }}
.foot {{ left: 110px; right: 104px; bottom: 96px; display: flex; align-items: center; justify-content: space-between; }}
.lock {{ display: flex; align-items: center; gap: 24px; }}
.lock img {{ width: 148px; filter: drop-shadow(0 6px 14px rgba(5,5,30,.35)); }}
.w1 {{ font-family: Archivo; font-stretch: 112%; font-weight: 800; font-size: 31px; line-height: 1.04; text-transform: uppercase; }}
.w3 {{ margin-top: 8px; font-family: Fraunces; font-style: italic; font-variation-settings: 'opsz' 30; font-size: 23px; }}
.c {{ text-align: right; font-family: Archivo; font-stretch: 112%; text-transform: uppercase; }}
.c .t {{ font-weight: 600; font-size: 18px; letter-spacing: .26em; margin-right: -.26em; opacity: .85; }}
.c .e {{ margin-top: 8px; font-weight: 800; font-size: 27px; letter-spacing: .02em; }}
.grain {{ position: absolute; inset: 0; background: url(art/grain.png); mix-blend-mode: overlay; opacity: .32; }}
</style></head><body><div class="p">
<div class="band l0"></div><div class="band l1"></div><div class="band l2"></div><div class="band l3"></div>
<img class="a cap" src="art/capitol_dark3.png"><div class="a capfade"></div>
<div class="a k">STATEMENT &nbsp;|&nbsp; NOV. 15, 2026 &nbsp;|&nbsp; FOR IMMEDIATE RELEASE</div>
<div class="a h"><div><span id="fitline" data-fit="{hf}">Florida College Republicans</span></div><div><span class="same">Founds Chapter at the</span></div><div><span class="same">University of West Florida</span></div></div>
<img class="a brush" src="art/brush_110.png">
<div class="a logos">
  <div class="lg"><img src="art/badge_uf.png"><div class="n">UF</div></div>
  <div class="lg"><img src="art/badge_fsu.png"><div class="n">FSU</div></div>
  <div class="lg"><img src="art/badge_saintleo.png"><div class="n">SAINT LEO</div></div>
  <div class="lg"><img src="art/badge_ucf.png"><div class="n">UCF</div></div>
  <div class="lg new"><img src="art/badge_uwf.png"><div class="n">UWF</div></div>
</div>
<div class="a col"><div class="b">
<p><span class="dl">PENSACOLA, FLA.</span>Florida College Republicans has founded <strong>West Florida College Republicans</strong>, a new chapter at the University of West Florida, bringing Florida&rsquo;s newest state federation to the Panhandle.</p>
<p>It joins our chapters at the University of Florida, Florida State University, Saint Leo University and the University of Central Florida. We welcome every founding member and look forward to training and activating them on campaigns, in offices and in organizations across&nbsp;Florida.</p>
<p>Join or start a chapter at <strong class="u">flcollegegop.com</strong>.</p>
</div></div>
<div class="a foot">
<div class="lock"><img src="art/crest.png"><div><div class="w1">Florida College<br>Republicans</div><div class="w3">Chartered by the RPOF</div></div></div>
<div class="c"><div class="t">Media Contact</div><div class="e">flcollegegop@gmail.com</div></div>
</div>
<div class="grain"></div>
</div><script src="fit.js"></script>
<script>document.fonts.ready.then(function(){{setTimeout(function(){{var f=document.getElementById('fitline').style.fontSize;document.querySelectorAll('.same').forEach(function(e){{e.style.fontSize=f}});
var c=document.querySelector('.col').getBoundingClientRect();document.title='colbottom='+Math.round(c.bottom);}},80)}});</script>
</body></html>'''
V = dict(cx=110, cy=1228, cw=1200, by=322, ly=410, bd=168, ty=666, fs=36, pg=24, hf=960)
open('uwf_statement.html', 'w').write(TPL.format(fonts=FONTS, **V))
