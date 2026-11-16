# Writes s1..s7.html. Moves: glowing condensed headline + B&W doc photo + repeat-stack finale (Illini);
# statues on black, mauve-graded B&W, period-ended declaratives (Liberty).
CSS="""html,body{margin:0;background:#121012}
.p{width:1080px;height:1080px;position:relative;overflow:hidden;
 background:radial-gradient(ellipse at 50% 60%,#231c21,#121012 70%)}
.h{position:absolute;left:58px;right:58px;top:54px;font-family:'Anton';text-transform:uppercase;color:#ece6e9;
 font-size:128px;line-height:.98;word-spacing:.18em;letter-spacing:1px;
 text-shadow:0 0 6px rgba(255,255,255,.55),0 0 26px rgba(255,255,255,.35),0 0 60px rgba(255,240,250,.18);filter:blur(.5px)}
.h.c{text-align:center}
img.ph{position:absolute;left:0;width:1080px;object-fit:cover;
 -webkit-mask:linear-gradient(to bottom,transparent 0,#000 22%,#000 100%)}
img.cut{position:absolute;object-fit:contain}
.n{position:absolute;bottom:34px;left:58px;right:58px;display:flex;justify-content:space-between;
 font-family:'CormorantGaramond-600';font-size:22px;letter-spacing:.3em;color:#8d8189}
.stack{position:absolute;left:0;right:0;top:70px;text-align:center}
.stack div{font-family:'Anton';font-size:84px;line-height:1;white-space:nowrap;color:#ece6e9;transform:scaleY(1.45);margin:0 0 40px;
 text-shadow:0 0 6px rgba(255,255,255,.55),0 0 26px rgba(255,255,255,.35);filter:blur(.5px)}
.shield{position:absolute;left:50%;transform:translateX(-50%);bottom:70px;width:118px;filter:drop-shadow(0 0 22px rgba(255,255,255,.18))}
"""
S=[
 ("THE GOP<br>FAILED.", '<img class="ph" src="fx/tattered.png" style="top:300px;height:780px;object-position:30% 55%">'),
 ("TAKE THE<br>REINS.", '<img class="ph" src="fx/washington_full.png" style="top:230px;height:850px;object-position:50% 0;-webkit-mask:linear-gradient(to bottom,transparent 0,#000 12%,#000 100%)">'),
 ("RUN IT<br>YOURSELF.", '<img class="ph" src="fx/minuteman_full.png" style="top:250px;height:830px;object-position:50% 35%">'),
 ("FOR YOUR<br>NATION.", '<img class="ph" src="fx/iwo.png" style="top:300px;height:780px;object-position:50% 45%">'),
 ("FOR YOUR<br>FUTURE.", '<img class="ph" src="fx/apollo.png" style="top:300px;height:780px;object-position:50% 40%">'),
 ("FOR YOUR<br>CHILDREN.", '<img class="ph" src="fx/boy.png" style="top:300px;height:780px;object-position:40% 35%">'),
]
head='<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>'+CSS+'</style></head><body><div class="p">'
for i,(t,img) in enumerate(S,1):
    open(f'build/q{i}.html','w').write(head+img+f'<div class="h">{t}</div><div class="n"><span>UFCR</span><span>0{i} / 07</span></div></div></body></html>')
open('build/q7.html','w').write(head+'<div class="stack">'+''.join('<div>THE PARTY OF AMERICA FIRST.</div>' for _ in range(5))+'</div><img class="shield" src="../../../brand/ufcr/shield.png"><div class="n"><span>UFCR</span><span>07 / 07</span></div></div></body></html>')
