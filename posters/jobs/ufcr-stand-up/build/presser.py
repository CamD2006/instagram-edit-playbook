# Press conference poster in the GOP-carousel style, centred: serif kicker, glowing Anton, flag + Andre head-on fading to black.
def page(H):
    sq=H==1080
    L=dict(k=46,h=92,hs=118,ft=140,fh=760,at=196,ah=640,sub=800,when=866,ws=88,sh=984,sw=62) if sq else dict(k=60,h=116,hs=146,ft=250,fh=900,at=410,ah=720,sub=1046,when=1118,ws=100,sh=1256,sw=72)
    css=f"""html,body{{margin:0;background:#121012}}
.p{{width:1080px;height:{H}px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 55%,#231c21,#121012 70%);text-align:center}}
.k{{position:absolute;left:0;right:0;top:{L['k']}px;font-family:'CormorantGaramond-600';font-size:{32 if sq else 38}px;letter-spacing:.24em;text-transform:uppercase;color:#c9bec4;text-shadow:0 0 14px rgba(255,255,255,.25);z-index:3}}
.k i{{display:inline-block;width:13px;height:13px;border-radius:50%;background:#d8263a;margin-right:16px;vertical-align:4px;box-shadow:0 0 12px #d8263a}}
.h{{position:absolute;left:0;right:0;top:{L['h']}px;font-family:'Anton';text-transform:uppercase;color:#ece6e9;font-size:{L['hs']}px;line-height:.98;word-spacing:.18em;letter-spacing:1px;white-space:nowrap;
 text-shadow:0 0 6px rgba(255,255,255,.55),0 0 26px rgba(255,255,255,.35),0 0 60px rgba(255,240,250,.18);filter:blur(.5px);z-index:3}}
.flag{{position:absolute;left:0;top:{L['ft']}px;width:1080px;height:{L['fh']}px;object-fit:cover;object-position:50% 40%;opacity:.6;
 -webkit-mask:radial-gradient(ellipse 52% 44% at 50% 38%,#000 40%,transparent 100%)}}
.an{{position:absolute;left:50%;transform:translateX(-50%);top:{L['at']}px;height:{L['ah']}px;z-index:2;filter:drop-shadow(0 0 40px rgba(0,0,0,.8));
 -webkit-mask:linear-gradient(to bottom,#000 50%,transparent 90%),linear-gradient(to right,transparent 0,#000 14%,#000 86%,transparent 100%);-webkit-mask-composite:source-in}}
.sub{{position:absolute;left:40px;right:40px;top:{L['sub']}px;font-family:'CormorantGaramond-600';font-size:{26 if sq else 30}px;line-height:1.35;letter-spacing:.14em;text-transform:uppercase;color:#c9bec4;z-index:3}}
.when{{position:absolute;left:0;right:0;top:{L['when']}px;font-family:'Anton';font-size:{L['ws']}px;letter-spacing:2px;color:#fff;z-index:3;
 text-shadow:0 0 8px rgba(255,255,255,.7),0 0 30px rgba(255,255,255,.4);filter:blur(.4px)}}
.shield{{position:absolute;left:50%;transform:translateX(-50%);top:{L['sh']}px;width:{L['sw']}px;filter:drop-shadow(0 0 22px rgba(255,255,255,.18));z-index:3}}"""
    head='THE GOP FAILED.' if sq else 'THE GOP<br>FAILED.'
    return ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>'+css+'</style></head><body><div class="p">'
      '<img class="flag" src="fx/flag.png"><img class="an" src="fx/washington.png">'
      f'<div class="k"><i></i>Live press conference</div><div class="h">{head}</div>'
      '<div class="sub">On the state of the GOP<br>&amp; instructions for the future of the right</div>'
      '<div class="when">5:30 PM · TURLINGTON</div>'
      '<img class="shield" src="../../../brand/ufcr/shield.png"></div></body></html>')
for H,n in ((1350,'presser_45'),(1080,'presser_sq')): open(f'build/{n}.html','w').write(page(H))
