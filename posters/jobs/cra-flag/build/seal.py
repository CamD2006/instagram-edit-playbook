# Rebuilds the full CRA seal (ring text, stars, band) as SVG around the hi-res elephant so it prints sharp at flag size.
# 600-unit geometry traced from assets/cra_logo.png.
import math,sys
def star(cx,cy,r,fill):
    p=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*.4
        p.append(f'{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}')
    return f'<polygon points="{" ".join(p)}" fill="{fill}"/>'
def seal(C,font="Times New Roman"):
    # C: rim, topband, toptext, botband, bottext, hair, star, inner(img)
    st=''.join(star(x,y,12,C['star'])+star(600-x,y,12,C['star']) for x,y in ((62,330),(78,383),(102,432)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">
<defs><clipPath id="low"><rect x="0" y="306" width="600" height="300"/></clipPath>
<path id="top" d="M 82 300 A 218 218 0 1 1 518 300"/>
<path id="bot" d="M 32 300 A 268 268 0 0 0 568 300"/></defs>
<circle cx="300" cy="300" r="298" fill="{C['rim']}"/>
<circle cx="300" cy="300" r="283" fill="{C['topband']}"/>
<circle cx="300" cy="300" r="283" fill="{C['botband']}" clip-path="url(#low)"/>
<circle cx="300" cy="300" r="290" fill="none" stroke="{C['hair']}" stroke-width="3.2"/>
<text font-family="{font}" font-weight="700" font-size="74" fill="{C['toptext']}"><textPath href="#top" startOffset="50%" text-anchor="middle" textLength="668" lengthAdjust="spacingAndGlyphs">COLLEGE REPUBLICANS</textPath></text>
<text font-family="{font}" font-weight="700" font-size="78" fill="{C['bottext']}"><textPath href="#bot" startOffset="50%" text-anchor="middle" textLength="470" lengthAdjust="spacingAndGlyphs">OF&#160;&#160;AMERICA</textPath></text>
{st}
<image href="data:image/png;base64,{__import__('base64').b64encode(open('build/fx/'+C['inner'],'rb').read()).decode()}" x="102" y="104" width="396" height="396"/>
</svg>'''
DARK=dict(rim='#0B0B0D',topband='#0B0B0D',toptext='#FFFFFF',botband='#0B0B0D',bottext='#FFFFFF',hair='#FFFFFF',star='#A3D3F3',inner='seal_dark.png')
ORIG=dict(rim='#011A3C',topband='#FFFFFF',toptext='#011A3C',botband='#011A3C',bottext='#FFFFFF',hair='#FFFFFF',star='#A3D3F3',inner='seal_orig.png')
open('build/fx/seal_dark.svg','w').write(seal(DARK)); open('build/fx/seal_orig.svg','w').write(seal(ORIG))
