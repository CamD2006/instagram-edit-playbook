"""Justice for Juan Sanchez, cover variations inspired by Sam Hyde / MDE-era graphics
(cheap-software, public-access TV, geocities, deep-fried). Moves only; branded UFCR.
python3 build/mde.py -> build/m1..m6.html   (m4 gets deep-fried after render: build/fry.py)
"""
import pathlib
B = pathlib.Path(__file__).parent
SH = '../../../brand/ufcr/shield.png'
BASE = "::-webkit-scrollbar{display:none}*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}.p{position:relative;width:1080px;height:1350px;overflow:hidden}.ab{position:absolute}"
# beveled rainbow WordArt
WA = """.wa{font-family:'Arial Black';text-transform:uppercase;line-height:.95;letter-spacing:-.02em;
 background:linear-gradient(180deg,#ff0000 0%,#ff9900 20%,#ffff00 40%,#00ff00 60%,#00a2ff 80%,#cc00ff 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 -webkit-text-stroke:3px #000;filter:drop-shadow(2px 2px 0 #444) drop-shadow(2px 2px 0 #444) drop-shadow(2px 2px 0 #444) drop-shadow(2px 2px 0 #444) drop-shadow(2px 2px 0 #444) drop-shadow(2px 2px 0 #222)}
.gold{font-family:'Times New Roman Bold','Times New Roman';font-weight:700;background:linear-gradient(180deg,#fff7c2 0%,#ffd23f 40%,#a86b00 55%,#ffe58a 75%,#8a5200 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 -webkit-text-stroke:2px #3a2200;filter:drop-shadow(4px 4px 0 #000)}
.scan{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.28) 0 2px,transparent 2px 5px);pointer-events:none}
.burst{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;
 clip-path:polygon(50% 0,58% 18%,75% 6%,74% 26%,94% 22%,84% 40%,100% 50%,84% 60%,94% 78%,74% 74%,75% 94%,58% 82%,50% 100%,42% 82%,25% 94%,26% 74%,6% 78%,16% 60%,0 50%,16% 40%,6% 22%,26% 26%,25% 6%,42% 18%)}
.w95{position:absolute;background:#c0c0c0;border:3px solid;border-color:#fff #404040 #404040 #fff;box-shadow:inset -3px -3px 0 #808080,inset 3px 3px 0 #dfdfdf}
.w95 .t{background:linear-gradient(90deg,#000080,#1084d0);color:#fff;font-family:'Verdana Bold','Verdana';font-weight:700;font-size:26px;height:44px;display:flex;align-items:center;justify-content:space-between;padding:0 6px 0 12px;margin:4px}
.w95 .x{width:34px;height:30px;background:#c0c0c0;color:#000;border:2px solid;border-color:#fff #404040 #404040 #fff;display:flex;align-items:center;justify-content:center;font-size:22px}
.b95{display:inline-block;min-width:170px;text-align:center;padding:12px 24px;background:#c0c0c0;border:3px solid;border-color:#fff #000 #000 #fff;box-shadow:inset -2px -2px 0 #808080;font-family:'Verdana';font-size:28px;color:#000}
"""


def write(n, css, body):
    (B / f'm{n}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{BASE}{WA}{css}</style></head><body><div class="p">{body}</div></body></html>')


# 1 public-access infomercial
write(1, ".p{background:radial-gradient(ellipse at 50% 40%,#3b6bff 0%,#1a1aa8 45%,#05052e 100%)}", f"""
<div class="ab" style="inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 60px,transparent 60px 120px),repeating-linear-gradient(0deg,rgba(255,255,255,.05) 0 60px,transparent 60px 120px)"></div>
<div class="ab" style="left:40px;top:34px;font-family:'VT323';font-size:64px;color:#fff;text-shadow:3px 3px 0 #000">PLAY ▶</div>
<div class="ab" style="right:40px;top:34px;font-family:'VT323';font-size:64px;color:#fff;text-shadow:3px 3px 0 #000">NOV 03 2026</div>
<div class="ab" style="left:150px;top:150px;width:780px;height:560px;border:10px solid;border-color:#ffe066 #a87b00 #a87b00 #ffe066;background:url(../assets/juan_wide.jpg) center 30%/cover;box-shadow:12px 12px 0 #000"></div>
<div class="ab" style="left:150px;top:150px;width:780px;height:560px;background:radial-gradient(circle at 78% 22%,rgba(255,255,255,.95) 0 14px,rgba(255,240,180,.5) 30px,transparent 120px)"></div>
<div class="ab wa" style="left:0;right:0;top:760px;text-align:center;font-size:118px">Justice for<br>Juan Sanchez</div>
<div class="burst" style="left:690px;top:1030px;width:340px;height:300px;background:#ff1a1a;transform:rotate(-12deg)">
 <div style="font-family:'Impact';font-size:52px;line-height:.95;color:#ffff00;-webkit-text-stroke:2px #000">DEPORT<br>HIM<br>NOW!!</div></div>
<div class="ab" style="left:50px;top:1080px;font-family:'Arial Black';font-size:44px;color:#fff;text-shadow:3px 3px 0 #000;line-height:1.2">CAUGHT AT THE GATE<br><span style="color:#ffff00">BY ICE · ATLANTA</span></div>
<div class="ab" style="left:50px;top:1250px;font-family:'VT323';font-size:44px;color:#fff;text-shadow:2px 2px 0 #000">UFCR PUBLIC ACCESS · CH. 3</div>
<div class="scan"></div>""")

# 2 Win95 desktop
write(2, ".p{background:#008080}", f"""
<div class="ab" style="left:36px;top:40px;width:130px;text-align:center;font-family:'Verdana';font-size:22px;color:#fff;line-height:1.3">
 <div style="font-size:84px;line-height:1">🗑️</div>Recycle Bin<br><br><div style="font-size:84px;line-height:1">📁</div>visa_2019<br><br><div style="font-size:84px;line-height:1">✈️</div>ATL_GNV</div>
<div class="w95" style="left:210px;top:40px;width:820px">
 <div class="t"><span>juan_sanchez.jpg - Paint</span><span class="x">×</span></div>
 <div style="margin:6px 10px 10px;height:560px;background:url(../assets/juan_wide.jpg) center 30%/cover;border:3px solid;border-color:#404040 #fff #fff #404040"></div>
</div>
<div class="w95" style="left:90px;top:700px;width:900px">
 <div class="t"><span>ICE.exe</span><span class="x">×</span></div>
 <div style="display:flex;gap:30px;padding:30px 34px 10px;align-items:center">
  <div style="flex:none;width:96px;height:96px;border-radius:50%;background:#ff0000;color:#fff;font-family:'Arial Black';font-size:70px;display:flex;align-items:center;justify-content:center;border:3px solid #800000">✕</div>
  <div style="font-family:'Verdana';font-size:34px;line-height:1.35;color:#000">juan_sanchez.exe has overstayed its session and must be closed.<br><b>Detained at gate. Nov. 3.</b></div></div>
 <div style="text-align:center;padding:20px 0 30px;display:flex;justify-content:center;gap:30px"><span class="b95" style="outline:2px dotted #000;outline-offset:-8px">Deport</span><span class="b95">Deport</span></div>
</div>
<div class="ab wa" style="left:40px;top:1100px;font-size:96px;transform:rotate(-3deg)">Justice for Juan</div>
<div class="ab" style="left:0;right:0;bottom:0;height:56px;background:#c0c0c0;border-top:3px solid #fff;display:flex;align-items:center;gap:14px;padding:0 8px">
 <span class="b95" style="min-width:0;padding:4px 14px;font-family:'Verdana Bold','Verdana';font-weight:700;font-size:24px">🇺🇸 Start</span>
 <span style="margin-left:auto;font-family:'Verdana';font-size:22px;border:2px solid;border-color:#808080 #fff #fff #808080;padding:4px 14px">UFCR 6:30 PM</span></div>""")

# 3 geocities
write(3, ".p{background:#000 radial-gradient(circle,#fff 1.2px,transparent 1.6px) 0 0/60px 60px}", f"""
<div class="ab" style="inset:0;background:radial-gradient(circle,#9cf 1px,transparent 1.5px) 30px 30px/90px 90px"></div>
<div class="ab" style="left:0;right:0;top:30px;text-align:center;font-family:'Comic Sans MS Bold','Comic Sans MS';font-weight:700;font-size:44px;color:#00ff00">~*~ WeLcOmE tO tHe UFCR HoMePaGe ~*~</div>
<div class="ab wa" style="left:0;right:0;top:110px;text-align:center;font-size:150px;line-height:.9">Justice<br>for Juan</div>
<div class="ab" style="left:300px;top:430px;width:480px;height:560px;border-radius:50%;background:url(../assets/juan_wide.jpg) 52% 30%/auto 115%;border:12px ridge #ffd700;box-shadow:0 0 40px #ff00ff"></div>
<div class="ab" style="left:60px;top:470px;font-size:120px">✨</div><div class="ab" style="left:860px;top:560px;font-size:110px">💫</div>
<div class="ab" style="left:80px;top:800px;font-size:110px">🦅</div><div class="ab" style="left:860px;top:860px;font-size:110px">🇺🇸</div>
<div class="ab" style="left:0;right:0;top:1020px;text-align:center;font-family:'Comic Sans MS Bold','Comic Sans MS';font-weight:700;font-size:58px;color:#ff00ff;text-shadow:3px 3px 0 #00ffff">he got caught at the gate!!!<br><span style="color:#ffff00">DEPORT HIM</span></div>
<div class="ab" style="left:0;right:0;top:1200px;display:flex;justify-content:center;align-items:center;gap:20px;font-family:'Times New Roman';font-size:30px;color:#fff">
 you are visitor # <span style="font-family:'VT323';font-size:48px;background:#000;color:#0f0;border:3px inset #888;padding:0 12px;letter-spacing:.2em">0000003</span></div>
<div class="ab" style="left:0;right:0;top:1270px;text-align:center;font-family:'Times New Roman';font-size:26px;color:#0ff;text-decoration:underline">sign my guestbook @ GBM 10 · Tue 11/17 · 6:30 PM</div>""")

# 4 deep-fried meme (fried after render)
write(4, ".p{background:#ff6a00}", f"""
<div class="ab" style="inset:0;background:url(../assets/juan_wide.jpg) center 30%/auto 100%;filter:saturate(2.4) contrast(1.5)"></div>
<div class="ab" style="left:0;right:0;top:30px;text-align:center;font-family:'Impact';font-size:150px;line-height:1;color:#fff;-webkit-text-stroke:8px #000;paint-order:stroke fill;text-transform:uppercase">Justice for juan</div>
<div class="ab" style="left:0;right:0;bottom:60px;text-align:center;font-family:'Impact';font-size:120px;line-height:1.02;color:#fff;-webkit-text-stroke:8px #000;paint-order:stroke fill;text-transform:uppercase">caught at the gate<br>now deport him</div>
<div class="ab" style="left:60px;top:300px;font-size:150px;transform:rotate(-14deg)">💯</div>
<div class="ab" style="left:840px;top:330px;font-size:150px;transform:rotate(12deg)">🇺🇸</div>
<div class="ab" style="left:820px;top:700px;font-size:140px">✈️</div>
<div class="ab" style="left:70px;top:720px;font-size:140px">😤</div>""")

# 5 late-night local news / VHS
write(5, ".p{background:#000}", f"""
<div class="ab" style="inset:0;background:url(../assets/juan_wide.jpg) center 28%/auto 100%;filter:saturate(1.3) contrast(1.15) blur(.6px)"></div>
<div class="ab" style="left:0;right:0;top:420px;height:26px;background:rgba(255,255,255,.18);filter:blur(2px);transform:skewX(-30deg)"></div>
<div class="ab" style="left:0;right:0;top:640px;height:14px;background:rgba(255,255,255,.12);filter:blur(1px)"></div>
<div class="ab" style="left:40px;top:40px;font-family:'Arial Black';font-size:42px;color:#fff;background:#d10000;padding:6px 18px;border:3px solid #fff;box-shadow:4px 4px 0 #000">● LIVE</div>
<div class="ab" style="right:40px;top:40px;width:150px;opacity:.85"><img src="{SH}" style="width:100%"></div>
<div class="ab" style="left:0;right:0;top:860px">
 <div style="margin-left:40px;display:inline-block;background:linear-gradient(180deg,#ffef7a,#e0a800);font-family:'Arial Black';font-size:40px;padding:6px 22px;border:3px solid #000;color:#000">BREAKING</div>
 <div style="background:linear-gradient(180deg,#2d4fff 0%,#0a1a9e 50%,#06106a 100%);border-top:4px solid #fff;border-bottom:4px solid #fff;padding:18px 40px">
  <div class="gold" style="font-size:80px;line-height:1.05;white-space:nowrap">Justice for Juan Sanchez</div>
  <div style="font-family:'Arial Black';font-size:33px;color:#fff;margin-top:6px;white-space:nowrap">UF STUDENT DETAINED BY ICE AT ATLANTA GATE</div></div>
 <div style="background:#000;color:#ffff00;font-family:'Arial Black';font-size:36px;padding:10px 40px;white-space:nowrap;overflow:hidden">TOURIST VISA 2019 ★ OVERSTAYED ★ ONE SEMESTER FROM A UF DEGREE ★ DEPORT</div>
</div>
<div class="ab" style="left:40px;top:120px;font-family:'VT323';font-size:56px;color:#fff;text-shadow:3px 3px 0 #000">SP ▶ 0:03:17</div>
<div class="scan"></div>""")

# 6 office-PowerPoint 2003
write(6, ".p{background:linear-gradient(180deg,#fff 0%,#dfe9ff 100%)}", f"""
<div class="ab" style="left:0;right:0;top:0;height:150px;background:linear-gradient(90deg,#00205b,#2a6bd1);border-bottom:8px solid #ffcc00"></div>
<div class="ab gold" style="left:50px;top:24px;font-size:96px;line-height:1">Justice for Juan</div>
<div class="ab" style="left:50px;top:200px;width:520px;height:520px;background:url(../assets/juan_wide.jpg) 50% 30%/auto 100%;border:6px solid #00205b;box-shadow:16px 16px 18px rgba(0,0,0,.45);transform:rotate(-4deg)"></div>
<div class="ab" style="left:620px;top:210px;width:420px;font-family:'Times New Roman';font-size:48px;line-height:1.35;color:#00205b">
 ▪ 2019: tourist visa<br>▪ Overstayed<br>▪ Went to UF<br>▪ Caught at the gate<br>▪ <b style="color:#c00000">Next step: ?</b></div>
<div class="ab" style="left:600px;top:560px;font-family:'Comic Sans MS Bold','Comic Sans MS';font-weight:700;font-size:40px;color:#c00000;transform:rotate(-6deg)">(deport him)</div>
<div class="ab wa" style="left:0;right:0;top:820px;text-align:center;font-size:170px;transform:perspective(600px) rotateX(18deg)">Deport.</div>
<div class="ab" style="left:50px;bottom:40px;font-family:'Verdana';font-size:26px;color:#00205b">UFCR · GBM 10 · Tue 11/17 · 6:30 PM · Anderson Hall 0013</div>
<div class="ab" style="right:50px;bottom:30px;font-family:'Verdana';font-size:26px;color:#666">Slide 1 of 6</div>
<img class="ab" src="{SH}" style="right:50px;top:20px;height:110px">""")
print('ok')
