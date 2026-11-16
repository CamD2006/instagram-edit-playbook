# CRA placement and lines, futuristic finish: light-beam stripes, a glowing underline bar, HUD labels.
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@400..900&family=Sora:wght@300..700&family=JetBrains+Mono:wght@400..700&display=block" rel="stylesheet">'
TPL = '''<!doctype html><html><head><meta charset="utf-8"><title>FCR release future {k}</title>{fonts}
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1350px; height: 1688px; }}
.p {{ position: relative; width: 1350px; height: 1688px; overflow: hidden; color: #f4efe6; background: #050817; }}
.a {{ position: absolute; }}
.L {{ position: absolute; left: 0; top: 0; width: 1350px; height: 1688px; }}
.band {{ position: absolute; top: -300px; height: 2400px; transform: rotate(20deg); }}
.glow {{ filter: blur(22px); opacity: .55; }}
.la {{ left: 60px; width: 120px; background: linear-gradient(180deg, {a1} 0%, {a1} 30%, transparent 60%); }}
.lb {{ left: 200px; width: 40px; background: linear-gradient(180deg, {a2} 0%, {a2} 28%, transparent 56%); }}
.lh {{ left: 262px; width: 4px; background: linear-gradient(180deg, #fff 0%, {a2} 24%, transparent 52%); opacity: .9; }}
.ra {{ left: 1170px; width: 130px; background: linear-gradient(0deg, {b1} 0%, {b1} 28%, transparent 58%); }}
.rb {{ left: 1322px; width: 44px; background: linear-gradient(0deg, {b2} 0%, {b2} 30%, transparent 60%); }}
.rh {{ left: 1142px; width: 4px; background: linear-gradient(0deg, #fff 0%, {b2} 22%, transparent 48%); opacity: .45; }}
.k {{ left: 0; right: 0; top: 92px; text-align: center; font-family: 'JetBrains Mono'; font-weight: 600; font-size: 22px; letter-spacing: .16em; }}
.h {{ left: 0; right: 0; top: 150px; text-align: center; font-family: Unbounded; font-weight: 700; text-transform: uppercase; line-height: 1.1; text-shadow: 0 0 28px {hglow}; }}
.h span {{ display: inline-block; white-space: nowrap; }}
.bar {{ left: 175px; width: 1000px; top: 444px; height: 6px; border-radius: 3px; background: linear-gradient(90deg, rgba(255,90,31,0) 0%, {a1} 14%, {a2} 60%, rgba(255,179,71,0) 100%); box-shadow: 0 0 18px {a1}, 0 0 42px {a1}; }}
.bar2 {{ left: 175px; width: 1000px; top: 462px; height: 1px; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55) 30%, rgba(255,255,255,0)); }}
.tick {{ top: 434px; width: 2px; height: 26px; background: #f4efe6; opacity: .7; }}
.b {{ left: 120px; right: 120px; top: 528px; font-family: Sora; font-weight: 300; font-size: 44px; line-height: 1.46; color: #ece6dc; }}
.b p + p {{ margin-top: 38px; }}
.b strong {{ font-weight: 600; color: #fff; }}
.b .u {{ color: #fff; font-weight: 600; text-decoration: underline; text-decoration-color: {a1}; text-decoration-thickness: 4px; text-underline-offset: 9px; }}
.foot {{ left: 110px; right: 104px; bottom: 96px; display: flex; align-items: center; justify-content: space-between; }}
.lock {{ display: flex; align-items: center; gap: 24px; }}
.lock img {{ width: 140px; filter: drop-shadow(0 0 18px rgba(255,90,31,.35)); }}
.w1 {{ font-family: Unbounded; font-weight: 700; font-size: 26px; line-height: 1.12; text-transform: uppercase; }}
.w3 {{ margin-top: 10px; font-family: 'JetBrains Mono'; font-weight: 500; font-size: 15px; letter-spacing: .14em; text-transform: uppercase; opacity: .8; }}
.c {{ text-align: right; }}
.c .t {{ font-family: 'JetBrains Mono'; font-weight: 500; font-size: 16px; letter-spacing: .22em; text-transform: uppercase; opacity: .8; }}
.c .e {{ margin-top: 8px; font-family: Unbounded; font-weight: 600; font-size: 23px; text-transform: uppercase; }}
.mono {{ font-family: 'JetBrains Mono'; font-weight: 500; font-size: 13px; letter-spacing: .18em; text-transform: uppercase; color: #f4efe6; opacity: .5; }}
.grain {{ position: absolute; inset: 0; background: url(art/grain.png); mix-blend-mode: overlay; opacity: .28; }}
</style></head><body><div class="p">
<img class="L" src="art/u_{k}_under.png">
<div class="band la glow"></div><div class="band lb glow"></div><div class="band ra glow"></div><div class="band rb glow"></div>
<div class="band la"></div><div class="band lb"></div><div class="band lh"></div>
<div class="band ra"></div><div class="band rb"></div><div class="band rh"></div>
<img class="L" src="art/u_{k}_over.png">
<div class="a mono" style="left:96px;top:42px">FCR // SYS.01</div>
<div class="a mono" style="right:96px;top:42px;text-align:right">30.4381&deg;N &nbsp;84.2816&deg;W</div>
<div class="a mono" style="left:96px;bottom:40px">Est. 2026 // Statewide</div>
<div class="a mono" style="right:96px;bottom:40px;text-align:right">State Federation // 01</div>
<div class="a k">PRESS RELEASE &nbsp;|&nbsp; OCT. 4, 2026 &nbsp;|&nbsp; FOR IMMEDIATE RELEASE</div>
<div class="a h"><div><span class="same">Florida College</span></div><div><span id="fitline" data-fit="1090">Republicans Launches</span></div><div><span class="same">State Federation</span></div></div>
<div class="a bar"></div><div class="a bar2"></div>
<div class="a tick" style="left:175px"></div><div class="a tick" style="left:1173px"></div>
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
  'orbit':       dict(a1='#ff5a1f', a2='#ffb347', b1='#2f6bff', b2='#6fa8ff', hglow='rgba(255,110,50,.30)'),
  'blueprint':   dict(a1='#ff5a1f', a2='#ffb347', b1='#3d7bff', b2='#8fb8ff', hglow='rgba(140,180,255,.30)'),
  'ultraviolet': dict(a1='#ff3d7f', a2='#ff8a3a', b1='#2f6bff', b2='#3fd0ff', hglow='rgba(255,80,160,.30)'),
}
for k, v in V.items():
    open(f'fut_{k}.html', 'w').write(TPL.format(k=k, fonts=FONTS, **v))
