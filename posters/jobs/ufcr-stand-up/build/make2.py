# v2 copy: small serif kicker (Liberty) over glowing condensed headline (Illini). Writes 4:5 (s*) and square (q*).
import sys
SL=[  # (kicker, headline, image html with {T} top and {H} height)
 ("", "THE GOP<br>FAILED.", '<img class="ph" src="fx/tattered.png" style="top:{T};height:{H};object-position:30% 55%">'),
 ("because of", "BROKEN<br>PROMISES.", '<img class="ph" src="fx/capitol.png" style="top:{T};height:{H};object-position:50% 20%">'),
 ("the answer isn’t", "“PULLING YOURSELF UP<br>BY YOUR BOOTSTRAPS.”", '<div class="pair" style="top:{T};height:{H}"><img class="vk" src="fx/vivek_bar.png"><img class="hl" src="fx/haley_bar.png"></div>'),
 ("the answer isn’t", "BECOMING A<br>DEMOCRAT.", '<img class="ph" src="fx/border.png" style="top:{T};height:{H};object-position:40% 60%">'),
 ("the answer is", "GOP<br>REFORM.", '<img class="ph" src="fx/lincoln.png" style="top:{T};height:{H};object-position:62% 25%">'),
 ("", "TAKE THE<br>REINS.", '<img class="ph" src="fx/washington_full.png" style="top:{T};height:{H};object-position:50% 0">'),
 ("", "RUN IT<br>YOURSELF.", '<img class="ph" src="fx/minuteman_full.png" style="filter:brightness(.85);-webkit-mask:linear-gradient(to bottom,transparent 0,#000 30%,#000 100%);top:{T};height:{H};object-position:50% 35%">'),
 ("", "FOR YOUR<br>NATION.", '<img class="ph" src="fx/iwo.png" style="top:{T};height:{H};object-position:50% 45%">'),
 ("", "FOR YOUR<br>FUTURE.", '<img class="ph" src="fx/apollo.png" style="top:{T};height:{H};object-position:50% 40%">'),
 ("", "FOR YOUR<br>CHILDREN.", '<img class="ph" src="fx/boy.png" style="top:{T};height:{H};object-position:40% 35%">'),
]
N=len(SL)+1
def page(H):
    sq=H==1080; hs=128 if sq else 146
    css=f"""html,body{{margin:0;background:#121012}}
.p{{width:1080px;height:{H}px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 60%,#231c21,#121012 70%)}}
.k{{position:absolute;left:62px;top:{50 if sq else 60}px;font-family:'CormorantGaramond-600';font-size:{36 if sq else 40}px;letter-spacing:.24em;text-transform:uppercase;color:#c9bec4;
 text-shadow:0 0 14px rgba(255,255,255,.25)}}
.h{{position:absolute;left:58px;right:40px;font-family:'Anton';text-transform:uppercase;color:#ece6e9;font-size:{hs}px;line-height:.98;word-spacing:.18em;letter-spacing:1px;
 text-shadow:0 0 6px rgba(255,255,255,.55),0 0 26px rgba(255,255,255,.35),0 0 60px rgba(255,240,250,.18);filter:blur(.5px);z-index:2}}
img.ph,.duo{{position:absolute;left:0;width:1080px;-webkit-mask:linear-gradient(to bottom,transparent 0,#000 18%,#000 100%)}}
img.ph{{object-fit:cover}}
.pair{{position:absolute;left:0;width:1080px}} .pair img{{position:absolute;bottom:0}} .pair .hl{{left:{165 if sq else 120}px;height:{92 if sq else 86}%;z-index:2;filter:brightness(.9) drop-shadow(16px 0 26px rgba(0,0,0,.75))}} .pair .vk{{right:-170px;height:100%;filter:drop-shadow(-18px 0 30px rgba(0,0,0,.7))}} .duo{{display:flex;gap:6px}} .duo img{{flex:1;min-width:0;height:100%;object-fit:cover}}
.n{{position:absolute;bottom:30px;left:62px;right:62px;display:flex;justify-content:space-between;font-family:'CormorantGaramond-600';font-size:22px;letter-spacing:.3em;color:#9a8e96;z-index:3}}
.stack{{position:absolute;left:0;right:0;top:{70 if sq else 90}px;text-align:center}}
.stack div{{font-family:'Anton';font-size:84px;line-height:1;white-space:nowrap;color:#ece6e9;transform:scaleY(1.45);margin:0 0 {40 if sq else 52}px;
 text-shadow:0 0 6px rgba(255,255,255,.55),0 0 26px rgba(255,255,255,.35);filter:blur(.5px)}}
.url{{position:absolute;left:0;right:0;top:{770 if sq else 1000}px;text-align:center;font-family:'Anton';font-size:{70 if sq else 76}px;letter-spacing:2px;color:#fff;
 text-shadow:0 0 8px rgba(255,255,255,.7),0 0 30px rgba(255,255,255,.4);filter:blur(.4px)}}
.url small{{display:block;font-family:'CormorantGaramond-600';font-size:30px;letter-spacing:.3em;color:#c9bec4;margin-bottom:6px;text-shadow:none}}
.shield{{position:absolute;left:50%;transform:translateX(-50%);bottom:{56 if sq else 70}px;width:{92 if sq else 110}px;filter:drop-shadow(0 0 22px rgba(255,255,255,.18))}}"""
    return '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>'+css+'</style></head><body><div class="p">'
for H,pre in ((1350,'s'),(1080,'q')):
    sq=H==1080
    for i,(k,t,img) in enumerate(SL,1):
        two='<br>' in t
        htop=(50 if sq else 60)+(52 if k else 0) if k else (54 if sq else 64)
        imtop=htop+(250 if two else 130)+(0 if sq else 20)
        img=img.replace('{T}',f'{imtop-40}px').replace('{H}',f'{H-imtop+40}px')
        kick=f'<div class="k">{k}</div>' if k else ''
        fs='' if len(t)<30 else f'font-size:{98 if sq else 104}px;'
        if fs: imtop-=40
        open(f'build/{pre}{i}.html','w').write(page(H)+img+kick+f'<div class="h" style="top:{htop}px;{fs}">{t}</div><div class="n"><span>UFCR</span><span>{i:02d} / {N:02d}</span></div></div></body></html>')
    open(f'build/{pre}{N}.html','w').write(page(H)+'<div class="stack">'+''.join('<div>THE PARTY OF AMERICA FIRST.</div>' for _ in range(5 if sq else 6))+f'</div><div class="url"><small>JOIN US</small>UFCR.ONLINE/JOIN</div><img class="shield" src="../../../brand/ufcr/shield.png"><div class="n"><span>UFCR</span><span>{N:02d} / {N:02d}</span></div></div></body></html>')
print(N)
