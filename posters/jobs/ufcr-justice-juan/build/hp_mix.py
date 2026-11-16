"""Hyperpop carousel, final mix: trading-card cover (jk1) + the original varied slide styles
(manga panels, degree.exe, ICE.exe pop-ups, chrome take, finale), re-laid on one grid:
60px margins, centred axis, comic bubbles with real tails, footer on every slide.
python3 build/hp_mix.py -> build/jm2..jm6.html  (slide 1 = out/JFJ_jk1.jpg)
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from hyperpop import CSS, BG, SH  # noqa
from hp_covers import bubble, spk  # noqa
B = pathlib.Path(__file__).parent
N = 6
INK = '#1b0a3a'
SB = "text-shadow:5px 5px 0 #1b0a3a,-3px -3px 0 #1b0a3a,3px -3px 0 #1b0a3a,-3px 3px 0 #1b0a3a,10px 10px 0 {c}"


def page(i, bg, body, speed_at=None, tone=True, foot='#1b0a3a', speed_col='rgba(255,255,255,.55)'):
    sp = f'<div class="speed" style="background:repeating-conic-gradient(from 0deg at {speed_at},{speed_col} 0 1.2deg,transparent 1.2deg 4.5deg)"></div>' if speed_at else ''
    tn = '<div class="tone"></div>' if tone else ''
    ft = f'<div class="foot" style="color:{foot}"><span>ufcr ✦ {i}/{N}</span><span>{"swipe ▶▶" if i < N else ""}</span></div>'
    (B / f'jm{i}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}</style></head><body><div class="p" style="background:{bg}">{sp}{tn}{body}{ft}</div></body></html>')


def big(txt, size, c='#ff2e93', extra=''):
    return f'<span class="bub" style="font-size:{size}px;line-height:.95;{SB.format(c=c)};{extra}">{txt}</span>'


def cen(top, html):
    return f'<div class="ab" style="left:0;right:0;top:{top}px;text-align:center">{html}</div>'


def px(txt, bg=INK, fg='#c6ff3d', size=30):
    return f'<span class="px" style="display:inline-block;font-size:{size}px;background:{bg};color:{fg};padding:10px 22px">{txt}</span>'


# 2 manga panels: the visa  (grid: 60 margin, 24 gutter)
page(2, BG['lav'], f"""
<div class="ab" style="left:60px;top:60px;width:960px;height:560px;background:#fff;border:7px solid {INK};overflow:hidden">
  <div class="speed" style="background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(27,10,58,.14) 0 1deg,transparent 1deg 5deg)"></div>
  {cen(60, big('2019', 250, '#7a2cff'))}
  {cen(400, px('✈ tourist visa ✈', '#c6ff3d', INK, 46))}
</div>
<div class="ab" style="left:60px;top:644px;width:540px;height:540px;background:#ff9ad5;border:7px solid {INK};overflow:hidden">
  <div class="tone" style="background-size:12px 12px"></div>
  {bubble(30, 90, 466, 330, ['not a', 'STUDENT', 'visa??'], 72, 'bl')}
</div>
<div class="ab" style="left:624px;top:644px;width:396px;height:540px;background:{INK};border:7px solid {INK};display:flex;align-items:center;justify-content:center">
  <div style="text-align:center">{big('it ran<br>out.', 72, '#ff2e93')}<br><br>{big('he<br>stayed.', 72, '#ff2e93', 'color:#c6ff3d')}</div>
</div>""", tone=False)

# 3 degree.exe
bar = ''.join('<div style="flex:1;background:#ff2e93"></div>' for _ in range(7)) + '<div style="flex:1;background:repeating-linear-gradient(45deg,#fff 0 8px,#e9e4ff 8px 16px)"></div>'
page(3, BG['lime'], f"""
{spk([(60, 520, 60, '✦'), (970, 90, 50, '✧'), (980, 560, 70, '✦')])}
{cen(80, big('then he got<br>almost all<br>the way thru UF', 78, '#00b3ff'))}
<div class="win" style="left:60px;top:500px;width:960px">
  <div class="tb"><span>degree.exe</span><span style="display:flex;gap:8px"><i>_</i><i>×</i></span></div>
  <div style="padding:34px 36px">
    <div class="px" style="font-size:34px">chem engineering ✦ senior</div>
    <div style="margin-top:22px;height:80px;border:5px solid {INK};background:#fff;padding:6px;display:flex;gap:6px">{bar}</div>
    <div class="px" style="font-size:30px;margin-top:20px;display:flex;justify-content:space-between"><span>1 semester left</span><span>loading 7/8...</span></div>
  </div>
</div>
{bubble(560, 900, 440, 230, ['how did nobody', 'catch this?!'], 52, 'tl')}
<div class="ab px" style="left:60px;top:1150px;font-size:22px;opacity:.7">src: wcjb tv20</div>""", speed_at='50% 30%')

# 4 ICE.exe pop-ups
page(4, BG['hot'], f"""
{spk([(70, 1000, 70, '✦'), (980, 80, 50, '✧'), (960, 1080, 46, '✧')])}
<div class="win" style="left:60px;top:80px;width:700px">
  <div class="tb"><span>boarding_pass.exe</span><i>×</i></div>
  <div style="padding:28px 32px;font-family:'Silkscreen';font-size:44px;line-height:1.35">ATL ▶ GNV<br><span style="color:#ff2e93">status: not boarded</span></div>
</div>
<div class="win" style="left:200px;top:400px;width:820px">
  <div class="tb"><span>⚠ ICE.exe</span><i>×</i></div>
  <div style="padding:40px 40px 36px">
    {big('found him<br>at his gate.', 100)}
    <div class="px" style="font-size:30px;margin-top:30px">nov 3 ✦ atlanta airport</div>
    <div style="margin-top:30px;text-align:right"><span class="btn">OK</span></div>
  </div>
</div>
{bubble(60, 920, 400, 220, ['at the', 'GATE??'], 64, 'tl')}""", speed_at='60% 50%', tone=False, foot='#fff')

# 5 the take
page(5, BG['pink'], f"""
{spk([(70, 90, 70, '✦'), (980, 120, 50, '✧'), (60, 760, 46, '✧'), (970, 700, 70, '✦')])}
{cen(110, big("it shouldn't<br>take an", 104))}
{cen(360, '<span class="chrome" style="font-size:280px;line-height:1">Airport</span>')}
{cen(680, big('to get caught.', 104))}
{bubble(270, 930, 540, 230, ["he should've been gone", 'years before graduation'], 46, 'tl')}""", speed_at='50% 40%')

# 6 finale
page(6, BG['lav'], f"""
{spk([(60, 80, 70, '✦'), (980, 110, 50, '✧'), (60, 820, 46, '✧'), (980, 780, 70, '✦')])}
{cen(70, '<span class="chrome" style="font-size:170px;line-height:.95">Justice<br>was served</span>')}
{cen(440, big('now<br>deport', 190, '#ff2e93'))}
<div class="win" style="left:60px;top:900px;width:700px">
  <div class="tb"><span>gbm10.ics</span><i>×</i></div>
  <div class="px" style="padding:24px 30px;font-size:34px;line-height:1.45">tue 11/17 ✦ 6:30 pm<br><span style="color:#7a2cff">anderson hall 0013</span></div>
</div>
<img class="ab" src="{SH}" style="left:810px;top:900px;height:210px;transform:rotate(8deg);filter:drop-shadow(8px 8px 0 {INK})">""", speed_at='50% 40%')
print('ok')
