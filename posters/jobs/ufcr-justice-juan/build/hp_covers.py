"""Hyperpop cover variations (same kit as j01: cel sticker, chrome blackletter, bubble caps,
pixel tag, comic bubble, sparkles). Each a different but grid-locked composition.
python3 build/hp_covers.py -> build/jc2..jc6.html
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from hyperpop import CSS, BG, SH  # noqa (re-writes j*.html harmlessly)
B = pathlib.Path(__file__).parent
INK = '#1b0a3a'


def write(n, bg, body, foot='#1b0a3a', speed_at=None, speed_col='rgba(255,255,255,.55)', tone=True):
    sp = f'<div class="speed" style="background:repeating-conic-gradient(from 0deg at {speed_at},{speed_col} 0 1.2deg,transparent 1.2deg 4.5deg)"></div>' if speed_at else ''
    tn = '<div class="tone"></div>' if tone else ''
    ft = '' if n == 2 else f'<div class="foot" style="color:{foot}"><span>ufcr ✦ 1/6</span><span>swipe ▶▶</span></div>'
    (B / f'jc{n}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}</style></head><body><div class="p" style="background:{bg}">{sp}{tn}{body}{ft}</div></body></html>')


def bubble(x, y, w, h, lines, size=60, tail='bl', fill='#fff', ink=INK):
    """Comic speech bubble as SVG. tail: bl | br | tl."""
    tx = {'bl': f'M{w*.22} {h*.78} L{w*.04} {h*1.08} L{w*.38} {h*.84} Z', 'br': f'M{w*.78} {h*.78} L{w*.96} {h*1.08} L{w*.62} {h*.84} Z',
          'tl': f'M{w*.24} {h*.2} L{w*.06} {-h*.1} L{w*.4} {h*.14} Z'}[tail]
    ly = h / 2 - (len(lines) - 1) * size * .5 + size * .32
    t = ''.join(f'<text x="{w/2}" y="{ly + k*size:.0f}" text-anchor="middle" font-family="GochiHand" font-size="{size}" fill="{ink}">{s}</text>' for k, s in enumerate(lines))
    return (f'<svg class="ab" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:visible" viewBox="0 0 {w} {h}">'
            f'<path d="{tx}" fill="{fill}" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>'
            f'<ellipse cx="{w/2}" cy="{h/2}" rx="{w/2-6}" ry="{h/2-6}" fill="{fill}" stroke="{ink}" stroke-width="7"/>{t}</svg>')


def tag(y, text, bg=INK, fg='#c6ff3d', size=30):
    return f'<div class="ab" style="left:0;right:0;top:{y}px;text-align:center"><span class="px" style="display:inline-block;font-size:{size}px;background:{bg};color:{fg};padding:10px 22px">{text}</span></div>'


def spk(pts, color='#fff'):
    return ''.join(f'<div class="spk" style="left:{x}px;top:{y}px;font-size:{s}px;color:{color}">{c}</div>' for x, y, s, c in pts)


BUB = "text-shadow:5px 5px 0 #1b0a3a,-3px -3px 0 #1b0a3a,3px -3px 0 #1b0a3a,-3px 3px 0 #1b0a3a,10px 10px 0 {c}"
TAG = '★ detained by ice ★ nov 3 ★'

# 2 title on top, sticker anchored to the bottom edge, lime palette
write(2, BG['lime'], f"""
{spk([(70, 330, 70, '✦'), (950, 360, 50, '✧'), (90, 760, 46, '✧'), (930, 700, 80, '✦')])}
<div class="ab chrome" style="left:0;right:0;top:40px;text-align:center;font-size:170px;line-height:1">Justice for</div>
<div class="ab bub" style="left:0;right:0;top:230px;text-align:center;font-size:92px;white-space:nowrap;{BUB.format(c='#00b3ff')}">Juan Sanchez</div>
{tag(370, TAG, fg='#c6ff3d')}
<img class="ab" src="fx/hp_juan_lime.png" style="left:150px;top:520px;width:860px">
{bubble(40, 470, 300, 190, ['deport', 'him!!'], 56, 'br')}
""", speed_at='50% 72%', speed_col='rgba(255,255,255,.6)')

# 3 night mode: dark ground, sticker in a lime halo ring, tag on top
write(3, 'radial-gradient(circle at 50% 42%,#4a1d8f 0%,#1b0a3a 60%,#0d0420 100%)', f"""
<div class="ab" style="left:110px;top:120px;width:860px;height:860px;border-radius:50%;border:14px solid #c6ff3d;box-shadow:0 0 0 14px #ff2e93,0 0 80px #ff2e93"></div>
{spk([(80, 140, 80, '✦'), (930, 160, 54, '✧'), (60, 900, 50, '✧'), (950, 820, 84, '✦')], '#ffd6f1')}
{tag(50, TAG, bg='#c6ff3d', fg=INK)}
<img class="ab" src="fx/hp_juan.png" style="left:130px;top:190px;width:820px">
{bubble(700, 210, 330, 210, ['deport', 'him!!'], 60, 'bl')}
<div class="ab chrome" style="left:0;right:0;top:960px;text-align:center;font-size:150px;line-height:1">Justice for</div>
<div class="ab bub" style="left:0;right:0;top:1130px;text-align:center;font-size:92px;white-space:nowrap;{BUB.format(c='#ff2e93')}">Juan Sanchez</div>
""", foot='#ffd6f1', speed_at='50% 42%', speed_col='rgba(255,46,147,.22)', tone=False)

# 4 name huge behind the sticker (depth), chrome on top
write(4, BG['lav'], f"""
<div class="ab chrome" style="left:0;right:0;top:40px;text-align:center;font-size:170px;line-height:1">Justice for</div>
<div class="ab bub" style="left:0;right:0;top:230px;text-align:center;font-size:250px;line-height:.86;white-space:nowrap;{BUB.format(c='#ff2e93')}">JUAN</div>
<div class="ab bub" style="left:0;right:0;top:450px;text-align:center;font-size:178px;line-height:.86;white-space:nowrap;{BUB.format(c='#ff2e93')}">SANCHEZ</div>
<img class="ab" src="fx/hp_juan.png" style="left:220px;top:600px;width:640px">
{bubble(720, 880, 330, 190, ['deport', 'him!!'], 56, 'tl')}
{tag(1190, TAG)}
{spk([(60, 1000, 70, '✦'), (110, 1120, 40, '✧'), (960, 420, 60, '✦')])}
""", speed_at='50% 70%')

# 5 holo trading card
write(5, BG['hot'], f"""
<div class="ab" style="left:90px;top:70px;width:900px;height:1150px;border-radius:40px;padding:18px;
 background:linear-gradient(135deg,#c6ff3d,#7ef0ff,#ff9ad5,#ffe3a3,#b9a2ff,#c6ff3d);box-shadow:16px 16px 0 #1b0a3a;border:6px solid #1b0a3a">
 <div style="position:relative;width:100%;height:100%;border-radius:26px;background:#fff0fb;border:6px solid #1b0a3a;overflow:hidden">
  <div style="height:130px;display:flex;align-items:center;justify-content:space-between;padding:0 30px;border-bottom:6px solid #1b0a3a;background:#ffd6f1">
   <span class="chrome" style="font-size:96px;line-height:1">Justice for</span><span class="px" style="font-size:30px">ICE ★ 11/3</span></div>
  <div style="position:absolute;left:24px;right:24px;top:154px;height:650px;border:6px solid #1b0a3a;border-radius:14px;overflow:hidden;
   background:repeating-conic-gradient(from 0deg at 50% 45%,#ffb3e6 0 2deg,#ffe3f5 2deg 6deg)">
   <img src="fx/hp_juan.png" style="position:absolute;left:30px;top:40px;width:720px"></div>
  <div class="bub" style="position:absolute;left:0;right:0;top:830px;text-align:center;font-size:80px;white-space:nowrap;{BUB.format(c='#ff2e93')}">Juan Sanchez</div>
  <div class="px" style="position:absolute;left:40px;right:40px;top:960px;font-size:26px;line-height:1.5;border-top:4px dashed #1b0a3a;padding-top:14px;display:flex;justify-content:space-between">
   <span>visa: overstayed</span><span>caught: at gate</span></div>
 </div></div>
{bubble(700, 20, 330, 200, ['deport', 'him!!'], 58, 'bl')}
{spk([(30, 260, 70, '✦'), (980, 640, 60, '✦'), (40, 1000, 46, '✧')])}
""", foot='#fff')

# 6 Y2K window frame
write(6, BG['pink'], f"""
{spk([(50, 60, 80, '✦'), (970, 80, 50, '✧'), (40, 1000, 54, '✧'), (980, 1040, 76, '✦')])}
<div class="ab chrome" style="left:0;right:0;top:40px;text-align:center;font-size:160px;line-height:1">Justice for</div>
<div class="win" style="left:90px;top:230px;width:900px">
 <div class="tb" style="height:62px;font-size:30px"><span>juan_sanchez.jpg</span><span style="display:flex;gap:8px"><i>_</i><i>□</i><i>×</i></span></div>
 <div style="position:relative;height:720px;overflow:hidden;background:repeating-conic-gradient(from 0deg at 50% 50%,#ffb3e6 0 2deg,#ffe3f5 2deg 6deg)">
  <img src="fx/hp_juan.png" style="position:absolute;left:70px;top:50px;width:760px"></div>
</div>
{bubble(690, 170, 340, 210, ['deport', 'him!!'], 60, 'bl')}
<div class="ab bub" style="left:0;right:0;top:1060px;text-align:center;font-size:92px;white-space:nowrap">Juan Sanchez</div>
{tag(1190, TAG)}
""")
print('ok')
