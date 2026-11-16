# The owner's pick (cra3 'capitol') reworked: whole Capitol in frame, press-release copy, founding chapters.
import sys
CAP = sys.argv[1] if len(sys.argv) > 1 else 'art/capitol_dark3.png'
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT,WONK@0,9..144,300..900,0..100,0..1;1,9..144,300..900,0..100,0..1&family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR launch release {k}</title>{fonts}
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
.col {{ left: 120px; right: 120px; top: {ty}px; }}
.b {{ font-family: Fraunces; font-variation-settings: 'opsz' 30, 'SOFT' 0, 'WONK' 0; font-weight: 400; font-size: {fs}px; line-height: 1.42; color: #ebe5da; }}
.b p {{ text-wrap: pretty; }}
.b p + p {{ margin-top: {pg}px; }}
.b strong {{ font-weight: 650; color: #fff; }}
.b .u {{ text-decoration: underline; text-decoration-color: #f0562a; text-decoration-thickness: 4px; text-underline-offset: 8px; }}
.dl {{ font-family: Archivo; font-stretch: 112%; font-weight: 800; font-size: .62em; letter-spacing: .12em; color: #ffffff; margin-right: .5em; vertical-align: .12em; }}
.fc {{ margin-top: {fcg}px; }}
.fc .lab {{ display: flex; align-items: center; gap: 18px; font-family: Archivo; font-stretch: 112%; font-weight: 700; font-size: 17px; letter-spacing: .3em; color: #ff8a52; }}
.fc .lab::before, .fc .lab::after {{ content: ""; flex: 1; height: 1.5px; background: rgba(244,239,230,.35); }}
.fc .names {{ margin-top: 16px; display: flex; justify-content: center; align-items: center; gap: 20px; font-family: Archivo; font-stretch: 108%; font-weight: 700; font-size: 21px; letter-spacing: .06em; text-transform: uppercase; white-space: nowrap; }}
.fc .names i {{ font-style: normal; color: #f0562a; font-size: 15px; }}
.fc .cta {{ margin-top: 14px; text-align: center; font-family: Fraunces; font-style: italic; font-variation-settings: 'opsz' 30; font-size: 27px; color: #ebe5da; }}
.fc .cta b {{ font-style: normal; font-weight: 650; color: #fff; text-decoration: underline; text-decoration-color: #f0562a; text-decoration-thickness: 3px; text-underline-offset: 7px; }}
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
{under}<img class="a cap" src="{cap}"><div class="a capfade"></div>
<div class="a k">PRESS RELEASE &nbsp;|&nbsp; OCT. 5, 2026 &nbsp;|&nbsp; FOR IMMEDIATE RELEASE</div>
<div class="a h"><div><span class="same">Florida College</span></div><div><span id="fitline" data-fit="{hf}">Republicans Launches</span></div><div><span class="same">State Federation</span></div></div>
<img class="a brush" src="art/brush_110.png">
<div class="a col">
<div class="b">
<p><span class="dl">ORLANDO, FLA.</span><strong>Florida College Republicans</strong> is officially launching as a statewide federation, chartered by the Republican Party of Florida at its quarterly meeting and part of College Republicans of America. Its founding chapters are at the University of Florida, Florida State University and Saint Leo University.</p>
<p>We thank Chairman Evan Power and the entire Republican Party of Florida for their dedication to preserving College Republicans&nbsp;in&nbsp;our&nbsp;state.</p>
<p>We will not waver. We are 100% dedicated to fulfilling the roles required of us: training the next generation of Republicans and activating them to work on campaigns, in offices and in organizations, starting now. Join or start a chapter at <strong class="u">flcollegegop.com</strong>.</p>
</div>
</div>
<div class="a foot">
<div class="lock"><img src="art/crest.png"><div><div class="w1">Florida College<br>Republicans</div><div class="w3">Chartered by the RPOF</div></div></div>
<div class="c"><div class="t">Media Contact</div><div class="e">flcollegegop@gmail.com</div></div>
</div>
<div class="grain"></div>
</div><script src="fit.js"></script>
<script>document.fonts.ready.then(function(){{setTimeout(function(){{var f=document.getElementById('fitline').style.fontSize;document.querySelectorAll('.same').forEach(function(e){{e.style.fontSize=f}});
var c=document.querySelector('.col').getBoundingClientRect();document.title='colbottom='+Math.round(c.bottom);}},80)}});</script>
</body></html>'''
V = dict(cx=110, cy=1200, cw=1200, by=384, ty=462, fs=35, pg=22, fcg=34, hf=1000)
open('cra6_main.html', 'w').write(TPL.format(k='main', fonts=FONTS, cap=CAP, under='', **V))
open('cra6_sunset.html', 'w').write(TPL.format(k='sunset', fonts=FONTS, cap=CAP, under='<img class="a" src="art/c6_sun.png" style="left:0;top:0;width:1350px;height:1688px">', **V))
