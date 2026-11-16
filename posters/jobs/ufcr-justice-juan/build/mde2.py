"""MDE-style covers, punchier pass: one big message each, photo big, max 2 text levels.
python3 build/mde2.py -> build/n1..n6.html  (n4 deep-fried after render via build/fry.py)
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from mde import WA, BASE, SH  # noqa (re-writes m*.html harmlessly)
B = pathlib.Path(__file__).parent
IMP = "font-family:'Impact';text-transform:uppercase;color:#fff;-webkit-text-stroke:10px #000;paint-order:stroke fill;line-height:.95"


def write(n, css, body):
    (B / f'n{n}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{BASE}{WA}{css}</style></head><body><div class="p">{body}</div></body></html>')


PHOTO = "background:url(../assets/juan_wide.jpg) 50% 30%/auto 100%"

# 1 public access: big photo, giant WordArt, one burst
write(1, ".p{background:#1a1aa8}", f"""
<div class="ab" style="inset:0 0 520px 0;{PHOTO};filter:saturate(1.3) contrast(1.1)"></div>
<div class="ab" style="left:36px;top:30px;font-family:'VT323';font-size:70px;color:#fff;text-shadow:4px 4px 0 #000">PLAY ▶</div>
<div class="ab" style="left:0;right:0;top:800px;bottom:0;background:linear-gradient(180deg,#2d4fff,#0a0a6e)"></div>
<div class="ab wa" style="left:0;right:0;top:850px;text-align:center;font-size:190px;line-height:.9">Deport<br>Juan</div>
<div class="burst" style="left:700px;top:560px;width:360px;height:330px;background:#ff1a1a;transform:rotate(-12deg)">
 <div style="font-family:'Impact';font-size:58px;line-height:.95;color:#ffff00;-webkit-text-stroke:2px #000">CAUGHT<br>BY ICE!!</div></div>
<div class="scan"></div>""")

# 2 Win95: one huge error box over the photo
write(2, ".p{background:#008080}", f"""
<div class="ab" style="inset:0;{PHOTO};opacity:.9"></div>
<div class="w95" style="left:50px;top:620px;width:980px">
 <div class="t" style="height:60px;font-size:34px"><span>⚠ ICE.exe</span><span class="x" style="width:44px;height:40px;font-size:30px">×</span></div>
 <div style="padding:34px 40px 14px;font-family:'Arial Black';font-size:76px;line-height:1.02;color:#000">Juan Sanchez<br>was caught<br>at his gate.</div>
 <div style="padding:20px 40px 40px;display:flex;gap:30px"><span class="b95" style="font-family:'Arial Black';font-size:52px;padding:16px 50px;outline:3px dotted #000;outline-offset:-10px">DEPORT</span><span class="b95" style="font-family:'Arial Black';font-size:52px;padding:16px 50px">DEPORT</span></div>
</div>""")

# 3 geocities: giant rainbow DEPORT HIM over starfield
write(3, ".p{background:#000 radial-gradient(circle,#fff 1.4px,transparent 1.8px) 0 0/60px 60px}", f"""
<div class="ab" style="left:240px;top:60px;width:600px;height:660px;border-radius:50%;{PHOTO};background-size:auto 110%;border:14px ridge #ffd700;box-shadow:0 0 60px #ff00ff"></div>
<div class="ab" style="left:70px;top:120px;font-size:130px">✨</div><div class="ab" style="left:870px;top:480px;font-size:130px">🇺🇸</div>
<div class="ab wa" style="left:0;right:0;top:770px;text-align:center;font-size:220px;line-height:.88">Deport<br>Him</div>
<div class="ab" style="left:0;right:0;top:1180px;text-align:center;font-family:'Comic Sans MS Bold','Comic Sans MS';font-weight:700;font-size:62px;color:#00ff00">caught by ICE at his gate!!!</div>""")

# 4 deep-fried: two lines of Impact
write(4, ".p{background:#ff6a00}", f"""
<div class="ab" style="inset:0;{PHOTO};filter:saturate(2.4) contrast(1.5)"></div>
<div class="ab" style="left:0;right:0;top:40px;text-align:center;{IMP};font-size:170px">Caught at<br>the gate</div>
<div class="ab" style="left:0;right:0;bottom:60px;text-align:center;{IMP};font-size:200px">Now deport</div>
<div class="ab" style="left:820px;top:560px;font-size:170px;transform:rotate(12deg)">💯</div>""")

# 5 VHS news: one big chyron
write(5, ".p{background:#000}", f"""
<div class="ab" style="inset:0 0 420px 0;{PHOTO};filter:saturate(1.3) contrast(1.15) blur(.6px)"></div>
<div class="ab" style="left:0;right:0;top:360px;height:24px;background:rgba(255,255,255,.18);filter:blur(2px)"></div>
<div class="ab" style="left:40px;top:40px;font-family:'Arial Black';font-size:50px;color:#fff;background:#d10000;padding:6px 22px;border:3px solid #fff">● LIVE</div>
<div class="ab" style="left:0;right:0;top:860px">
 <div style="margin-left:40px;display:inline-block;background:linear-gradient(180deg,#ffef7a,#e0a800);font-family:'Arial Black';font-size:52px;padding:6px 26px;border:3px solid #000;color:#000">BREAKING</div>
 <div style="background:linear-gradient(180deg,#2d4fff 0%,#0a1a9e 50%,#06106a 100%);border-top:5px solid #fff;border-bottom:5px solid #fff;padding:24px 40px 30px">
  <div style="font-family:'Arial Black';font-size:98px;line-height:1;color:#fff;text-shadow:5px 5px 0 #000;white-space:nowrap">ICE CAUGHT HIM</div>
  <div class="gold" style="font-size:96px;line-height:1.1;white-space:nowrap">at his gate. Deport.</div></div>
</div>
<img class="ab" src="{SH}" style="right:40px;top:30px;height:150px">
<div class="scan"></div>""")

# 6 PowerPoint: title + photo + one WordArt word
write(6, ".p{background:linear-gradient(180deg,#fff 0%,#dfe9ff 100%)}", f"""
<div class="ab" style="left:0;right:0;top:0;height:170px;background:linear-gradient(90deg,#00205b,#2a6bd1);border-bottom:10px solid #ffcc00"></div>
<div class="ab gold" style="left:50px;top:30px;font-size:110px;line-height:1">Justice for Juan</div>
<div class="ab" style="left:190px;top:240px;width:700px;height:560px;{PHOTO};border:8px solid #00205b;box-shadow:18px 18px 20px rgba(0,0,0,.45);transform:rotate(-3deg)"></div>
<div class="ab wa" style="left:0;right:0;top:880px;text-align:center;font-size:200px;transform:perspective(700px) rotateX(16deg)">Deport.</div>
<div class="ab" style="right:50px;bottom:30px;font-family:'Verdana';font-size:28px;color:#666">Slide 1 of 6</div>""")
print('ok')
