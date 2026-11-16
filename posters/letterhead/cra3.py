# CRA press-release format (layout, band geometry, type roles) rebuilt with the study's discipline.
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght,SOFT,WONK@9..144,300..900,0..100,0..1&family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR CRA {name}</title>{fonts}
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1350px; height: 1688px; }}
.p {{ position: relative; width: 1350px; height: 1688px; overflow: hidden; background: {bg}; color: {fg}; }}
.a {{ position: absolute; }}
.band {{ position: absolute; top: -300px; height: 2400px; transform: rotate(20deg); }}
.l0 {{ left: -260px; width: 200px; background: {l0}; }}
.l1 {{ left: -40px; width: 230px; background: {l1}; }}
.l2 {{ left: 120px; width: 200px; background: {l2}; }}
.l3 {{ left: 340px; width: 16px; background: {l2}; opacity: .55; }}
.r1 {{ left: 1110px; width: 320px; background: {r1}; }}
.r2 {{ left: 1300px; width: 230px; background: {r2}; top: 900px; height: 1500px; }}
.r3 {{ left: 1255px; width: 14px; background: {r3}; opacity: .5; top: 700px; height: 1700px; }}
.sun {{ left: -250px; top: 1420px; width: 560px; height: 560px; border-radius: 50%; background: #f0562a; }}
.ring {{ left: -310px; top: 1360px; width: 680px; height: 680px; border-radius: 50%; border: 1.5px solid {fg}; opacity: .25; }}
.k {{ left: 0; right: 0; top: 90px; text-align: center; font-family: Archivo; font-stretch: 112%; font-weight: 700; font-size: 24px; letter-spacing: .14em; }}
.h {{ left: 0; right: 0; top: 150px; text-align: center; font-family: Archivo; font-stretch: 100%; font-weight: 800; text-transform: uppercase; line-height: 1.04; letter-spacing: -.004em; }}
.h span {{ display: inline-block; white-space: nowrap; }}
.brush {{ left: 185px; top: 420px; width: 980px; height: 60px; filter: drop-shadow(0 5px 7px rgba(5,8,30,.55)); }}
.b {{ left: 120px; right: 120px; top: 528px; font-family: Fraunces; font-variation-settings: 'opsz' 30, 'SOFT' 0, 'WONK' 0; font-weight: 400; font-size: 47px; line-height: 1.42; color: {body}; }}
.b p + p {{ margin-top: 40px; }}
.b strong {{ font-weight: 650; color: {fg}; }}
.b .u {{ color: {fg}; font-weight: 650; text-decoration: underline; text-decoration-color: {accent}; text-decoration-thickness: 4px; text-underline-offset: 8px; }}
.foot {{ left: 110px; right: 104px; bottom: 96px; display: flex; align-items: center; justify-content: space-between; }}
.lock {{ display: flex; align-items: center; gap: 24px; }}
.lock img {{ width: 148px; filter: drop-shadow(0 6px 14px rgba(5,5,30,.35)); }}
.w1 {{ font-family: Archivo; font-stretch: 112%; font-weight: 800; font-size: 31px; line-height: 1.04; text-transform: uppercase; }}
.w3 {{ margin-top: 8px; font-family: Fraunces; font-style: italic; font-variation-settings: 'opsz' 30; font-size: 23px; }}
.c {{ text-align: right; font-family: Archivo; font-stretch: 112%; text-transform: uppercase; }}
.c .t {{ font-weight: 600; font-size: 18px; letter-spacing: .26em; margin-right: -.26em; opacity: .85; }}
.c .e {{ margin-top: 8px; font-weight: 800; font-size: 27px; letter-spacing: .02em; }}
.grain {{ position: absolute; inset: 0; background: url(art/grain.png); mix-blend-mode: {gblend}; opacity: {gop}; }}
{extra}
</style></head><body><div class="p">
<div class="band l0"></div><div class="band l1"></div><div class="band l2"></div><div class="band l3"></div>
{right}
{art}
<div class="a k">PRESS RELEASE &nbsp;|&nbsp; OCT. 4, 2026 &nbsp;|&nbsp; FOR IMMEDIATE RELEASE</div>
<div class="a h"><div><span class="same">Florida College</span></div><div><span id="fitline" data-fit="1090">Republicans Launches</span></div><div><span class="same">State Federation</span></div></div>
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
RIGHT = '<div class="band r1"></div><div class="band r3"></div><div class="band r2"></div>'
V = {
  'navy': dict(bg='#0f1a40', fg='#f4efe6', body='#e9e3d8', accent='#ff7a45', l0='#4a1a12', l1='#b8401f', l2='#f0562a',
               r1='#1d3672', r2='#4d68a6', r3='#d7dfee', right=RIGHT, gblend='overlay', gop='.32',
               art='<img class="a" src="art/antinous_light.png" style="left:705px;top:330px;height:1500px;opacity:.13">', extra=''),
  'cream': dict(bg='#efe8da', fg='#13204a', body='#1f2a52', accent='#d9441c', l0='#f6c9a6', l1='#f58a4a', l2='#f0562a',
                r1='#d3dbec', r2='#a9badc', r3='#13204a', right=RIGHT, gblend='multiply', gop='.22',
                art='<img class="a" src="art/alexander_dark.png" style="left:720px;top:360px;height:1500px;opacity:.11">',
                extra='.lock img { filter: drop-shadow(0 4px 10px rgba(19,32,74,.25)); } .ring { border-color: #13204a; }'),
  'capitol': dict(bg='linear-gradient(180deg, #0f1a40 0%, #0f1a40 52%, #2a2552 66%, #b4472f 82%, #f0703a 90%, #f59a55 100%)', fg='#f4efe6', body='#e9e3d8', accent='#ff7a45',
                  l0='#4a1a12', l1='#b8401f', l2='#f0562a', r1='', r2='', r3='', right='', gblend='overlay', gop='.32',
                  art='<img class="a" src="art/capitol_dark.png" style="left:-60px;top:1080px;width:1470px">'
                      '<div class="a" style="left:0;top:1520px;width:1350px;height:168px;background:linear-gradient(180deg,rgba(10,18,48,0),rgba(10,18,48,.85))"></div>',
                  extra='.sun { display: none; } .ring { display: none; }'),
}
for k, v in V.items():
    open(f'cra3_{k}.html', 'w').write(TPL.format(name=k, fonts=FONTS, **v))
