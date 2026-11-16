"""Hyperpop trading-card carousel (built on cover jc5). Every slide is the same card:
holo border -> header (chrome label + pixel no.) -> picture window -> name plate -> stat line,
with a comic bubble breaking out of the top-right corner.
python3 build/hp_card.py -> build/jk1..jk6.html
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from hyperpop import CSS, BG, SH  # noqa
from hp_covers import bubble, BUB, spk  # noqa
B = pathlib.Path(__file__).parent
N = 6
INK = '#1b0a3a'
WIN_BG = 'repeating-conic-gradient(from 0deg at 50% 45%,#ffb3e6 0 2deg,#ffe3f5 2deg 6deg)'
SB = "text-shadow:5px 5px 0 #1b0a3a,-3px -3px 0 #1b0a3a,3px -3px 0 #1b0a3a,-3px 3px 0 #1b0a3a,10px 10px 0 #ff2e93"
SPARKS = [[(30, 260, 70, '✦'), (980, 640, 60, '✦'), (40, 1000, 46, '✧')], [(990, 300, 60, '✦'), (30, 700, 70, '✦'), (980, 1010, 40, '✧')]]


def card(i, label, window, plate, stats, say, plate_size=76, say_size=None):
    l, r = stats
    body = f"""
<div class="ab" style="left:90px;top:70px;width:900px;height:1150px;border-radius:40px;padding:18px;
 background:linear-gradient(135deg,#c6ff3d,#7ef0ff,#ff9ad5,#ffe3a3,#b9a2ff,#c6ff3d);box-shadow:16px 16px 0 {INK};border:6px solid {INK}">
 <div style="position:relative;width:100%;height:100%;border-radius:26px;background:#fff0fb;border:6px solid {INK};overflow:hidden">
  <div style="height:130px;display:flex;align-items:center;justify-content:space-between;padding:0 30px;border-bottom:6px solid {INK};background:#ffd6f1">
   <span class="chrome" style="font-size:96px;line-height:1">{label}</span><span class="px" style="font-size:30px">{i:02d}/{N:02d}</span></div>
  <div style="position:absolute;left:24px;right:24px;top:154px;height:650px;border:6px solid {INK};border-radius:14px;overflow:hidden;background:{WIN_BG}">{window}</div>
  <div class="bub" style="position:absolute;left:0;right:0;top:830px;text-align:center;font-size:{plate_size}px;white-space:nowrap;{SB}">{plate}</div>
  <div class="px" style="position:absolute;left:40px;right:40px;top:960px;font-size:26px;line-height:1.5;border-top:4px dashed {INK};padding-top:14px;display:flex;justify-content:space-between">
   <span>{l}</span><span>{r}</span></div>
 </div></div>
{bubble(700, 20, 330, 200, say, say_size or (54 if max(len(s) for s in say) > 8 else 58), 'bl')}
{spk(SPARKS[i % 2])}"""
    foot = f'<div class="foot" style="color:#fff"><span>ufcr ✦ {i}/{N}</span><span>{"swipe ▶▶" if i < N else ""}</span></div>'
    (B / f'jk{i}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}</style></head><body><div class="p" style="background:{BG["hot"]}">{body}{foot}</div></body></html>')


def cen(top, html):
    return f'<div style="position:absolute;left:0;right:0;top:{top}px;text-align:center">{html}</div>'


BIG = lambda txt, size, shadow='#ff2e93': f'<span class="bub" style="font-size:{size}px;line-height:.95;{SB.replace("#ff2e93", shadow)}">{txt}</span>'
PX = lambda txt, bg=INK, fg='#c6ff3d', size=30: f'<span class="px" style="display:inline-block;font-size:{size}px;background:{bg};color:{fg};padding:10px 22px">{txt}</span>'

card(1, 'Justice for', '<img src="fx/hp_juan.png" style="position:absolute;left:30px;top:40px;width:720px">',
     'Juan Sanchez', ('visa: overstayed', 'caught: at gate'), ['deport', 'him!!'], 80)

card(2, 'The Visa',
     cen(50, BIG('2019', 230, '#7a2cff')) + cen(330, PX('✈ ecuador ▶ usa ✈')) + cen(430, BIG('it ran out.<br>he stayed.', 70)),
     'Tourist visa', ('not: a student visa', 'src: fox 5 atl'), ['not a', 'STUDENT', 'visa??'], say_size=48)

bar = ''.join(f'<div style="flex:1;background:#ff2e93"></div>' for _ in range(7)) + '<div style="flex:1;background:repeating-linear-gradient(45deg,#fff 0 8px,#e9e4ff 8px 16px)"></div>'
card(3, 'The Degree',
     cen(50, BIG('then he got<br>almost all<br>the way thru', 66, '#00b3ff'))
     + f'<div style="position:absolute;left:50px;right:50px;top:350px;height:90px;border:6px solid {INK};background:#fff;padding:8px;display:flex;gap:8px">{bar}</div>'
     + f'<div class="px" style="position:absolute;left:50px;right:50px;top:470px;font-size:30px;display:flex;justify-content:space-between"><span>degree.exe</span><span>loading 7/8...</span></div>'
     + cen(540, PX('chem engineering ★ senior')),
     'Senior at UF', ('left: 1 semester', 'src: wcjb tv20'), ['how did', 'nobody', 'catch it?!'], say_size=46)

card(4, 'The Gate',
     f"""<div class="win" style="left:40px;top:60px;width:740px">
  <div class="tb" style="height:62px;font-size:30px"><span>⚠ ICE.exe</span><i>×</i></div>
  <div style="padding:34px 36px 30px">{BIG('found him<br>at his gate.', 76)}
   <div class="px" style="font-size:28px;margin-top:26px">atl ▶ gnv ★ not boarded</div>
   <div style="margin-top:26px;text-align:right"><span class="btn">OK</span></div></div></div>""",
     'At his gate', ('date: nov 3', 'where: atl airport'), ['caught at', 'the GATE??'])

card(5, 'The Take',
     cen(50, BIG("it shouldn't<br>take an", 72)) + cen(225, '<span class="chrome" style="font-size:230px;line-height:1">Airport</span>')
     + cen(470, BIG('to get caught.', 72)),
     'Our take', ('verdict: deport', "should've: yrs ago"), ['gone years', 'ago!!'])

card(6, 'The Meeting',
     cen(50, '<span class="chrome" style="font-size:90px;line-height:1;white-space:nowrap">Justice was served</span>') + cen(210, BIG('now<br>deport', 140, '#c6ff3d'))
     + cen(490, f'<img src="{SH}" style="height:140px;transform:rotate(-6deg);filter:drop-shadow(6px 6px 0 {INK})">'),
     'GBM 10', ('tue 11/17 ★ 6:30 pm', 'anderson hall 0013'), ['be there!!'], 96)
print('ok')
