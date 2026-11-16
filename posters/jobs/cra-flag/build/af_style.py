# CRA flag styled after the America First flag: black field, thick white ring, bold sans ring text,
# broken red inner arc, the CRA elephant seal centred (white + red).
import math,base64
from PIL import Image
exec(open('build/recolor.py').read().split("b=Image.open")[0])
BLK=[11,11,13]; WH=[255,255,255]; RED=[200,16,46]
recolor(Image.open('assets/seal_hi.png'),[BLK,WH,BLK,RED]).save('build/fx/ele_af.png')
ele=base64.b64encode(open('build/fx/ele_af.png','rb').read()).decode()
def arc(r,a0,a1):
    p=lambda a:(300+r*math.cos(math.radians(a)),300+r*math.sin(math.radians(a)))
    (x0,y0),(x1,y1)=p(a0),p(a1); big=1 if (a1-a0)%360>180 else 0
    return f'M {x0:.1f} {y0:.1f} A {r} {r} 0 {big} 1 {x1:.1f} {y1:.1f}'
def star(cx,cy,r):
    return '<polygon fill="#FFFFFF" points="%s"/>'%' '.join('%.1f,%.1f'%(cx+(r if i%2==0 else r*.4)*math.cos(-math.pi/2+i*math.pi/5),cy+(r if i%2==0 else r*.4)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10))
F="ArchivoBlack"
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="1300" height="1300">
<defs><path id="t" d="{arc(229,180,0)}"/><path id="b" d="M 38 300 A 262 262 0 0 0 562 300"/></defs>
<circle cx="300" cy="300" r="281" fill="#0B0B0D" stroke="#FFFFFF" stroke-width="20"/>
<text font-family="{F}" font-size="40" letter-spacing="3" fill="#FFFFFF"><textPath href="#t" startOffset="50%" text-anchor="middle">COLLEGE REPUBLICANS</textPath></text>
<text font-family="{F}" font-size="40" letter-spacing="6" fill="#FFFFFF"><textPath href="#b" startOffset="50%" text-anchor="middle">OF AMERICA</textPath></text>
{star(46,300,13)}{star(554,300,13)}
<path d="{arc(203,198,342)}" fill="none" stroke="#C8102E" stroke-width="11" stroke-linecap="butt"/>
<path d="{arc(203,18,162)}" fill="none" stroke="#C8102E" stroke-width="11" stroke-linecap="butt"/>
<image href="data:image/png;base64,{ele}" x="122" y="122" width="356" height="356"/>
</svg>'''
open('build/fx/seal_af.svg','w').write(svg)
open('build/flag7_af.html','w').write('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>*{margin:0}html,body{width:3000px;height:1800px;overflow:hidden;background:#0B0B0D}.s{position:absolute;left:850px;top:250px}</style></head><body><div class="s">'+svg+'</div></body></html>')
