"""Justice for Juan Sanchez, J: anime / hyperpop carousel (6 slides, 1080x1350).
Cel-shaded sticker of the real photo (posterize, not AI), manga speed lines + screentone,
chrome/outlined type, Y2K windows. Same facts as the other versions.
python3 build/hyperpop.py -> build/j01..j06.html
"""
import pathlib, random
B = pathlib.Path(__file__).parent
N = 6
SH = '../../../brand/ufcr/shield.png'
CSS = """::-webkit-scrollbar{display:none}*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}
.p{position:relative;width:1080px;height:1350px;overflow:hidden;color:#1b0a3a}
.ab{position:absolute}
.speed{position:absolute;inset:-300px;background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(255,255,255,.55) 0 1.2deg,transparent 1.2deg 4.5deg)}
.tone{position:absolute;inset:0;background:radial-gradient(circle,rgba(27,10,58,.28) 2.6px,transparent 3px) 0 0/14px 14px}
.bub{font-family:'RubikMonoOne';text-transform:uppercase;line-height:.92;word-spacing:-.35em;color:#fff;
  text-shadow:0 0 0 #1b0a3a,5px 5px 0 #1b0a3a,-3px -3px 0 #1b0a3a,3px -3px 0 #1b0a3a,-3px 3px 0 #1b0a3a,10px 10px 0 #ff2e93}
.chrome{font-family:'UnifrakturMaguntia';background:linear-gradient(180deg,#ffffff 0%,#c9d3ff 38%,#5a5f8a 50%,#f3f6ff 62%,#aab4e8 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:3px #1b0a3a;filter:drop-shadow(6px 6px 0 #1b0a3a)}
.px{font-family:'Silkscreen';text-transform:uppercase;letter-spacing:.06em}
.spk{position:absolute;color:#fff;font-family:'Inter-800';line-height:1;text-shadow:0 0 18px rgba(255,255,255,.9)}
.say{position:absolute;background:#fff;border:6px solid #1b0a3a;border-radius:50%;display:flex;align-items:center;justify-content:center;text-align:center;
  font-family:'GochiHand';color:#1b0a3a;line-height:1.05}
.say:after{content:'';position:absolute;width:0;height:0;border:28px solid transparent}
.win{position:absolute;background:#e9e4ff;border:5px solid #1b0a3a;box-shadow:12px 12px 0 #1b0a3a}
.win .tb{height:58px;background:linear-gradient(90deg,#ff2e93,#7a2cff);border-bottom:5px solid #1b0a3a;display:flex;align-items:center;justify-content:space-between;padding:0 16px;
  font-family:'Silkscreen';font-size:26px;color:#fff}
.win .tb i{font-style:normal;width:34px;height:34px;border:3px solid #1b0a3a;background:#fff;color:#1b0a3a;display:flex;align-items:center;justify-content:center;font-size:22px}
.btn{display:inline-block;border:4px solid #1b0a3a;background:#fff;padding:10px 34px;font-family:'Silkscreen';font-size:28px;box-shadow:5px 5px 0 #1b0a3a}
.foot{position:absolute;left:56px;right:56px;bottom:40px;display:flex;justify-content:space-between;font-family:'Silkscreen';font-size:24px;color:#1b0a3a}
"""
BG = {
    'pink': 'linear-gradient(160deg,#ff9ad5 0%,#ffc6ec 40%,#c9b6ff 100%)',
    'lime': 'linear-gradient(160deg,#e6ff6b 0%,#b8ff8a 45%,#7ef0ff 100%)',
    'lav':  'linear-gradient(160deg,#b9a2ff 0%,#ffb3e6 60%,#ffe3a3 100%)',
    'hot':  'linear-gradient(160deg,#ff2e93 0%,#ff6ad5 50%,#7a2cff 100%)',
}


def sparkles(seed, n=9, area=(0, 0, 1080, 1250)):
    r = random.Random(seed); out = ''
    for _ in range(n):
        x = r.randint(area[0], area[2] - 60); y = r.randint(area[1], area[3] - 60); s = r.choice([40, 54, 70, 90])
        out += f'<div class="spk" style="left:{x}px;top:{y}px;font-size:{s}px">{r.choice("✦✧✦★")}</div>'
    return out


def page(i, bg, body, speed=False, tone=True, foot_color='#1b0a3a'):
    layers = (f'<div class="speed"></div>' if speed else '') + ('<div class="tone"></div>' if tone else '')
    foot = f'<div class="foot" style="color:{foot_color}"><span>ufcr ✦ {i}/{N}</span><span>{"swipe ▶▶" if i < N else ""}</span></div>'
    (B / f'j{i:02d}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}</style></head><body><div class="p" style="background:{BG[bg]}">{layers}{body}{foot}</div></body></html>')


# 1 cover: one centre axis. sticker -> chrome "Justice for" tucked over its base -> name -> label.
BUBBLE = """<svg class="ab" style="left:680px;top:70px;width:360px;height:280px;overflow:visible" viewBox="0 0 360 280">
<path d="M70 200 L20 270 L120 215 Z" fill="#fff" stroke="#1b0a3a" stroke-width="7" stroke-linejoin="round"/>
<ellipse cx="185" cy="120" rx="170" ry="108" fill="#fff" stroke="#1b0a3a" stroke-width="7"/>
<path d="M78 196 L122 212" stroke="#fff" stroke-width="12"/>
<text x="185" y="105" text-anchor="middle" font-family="GochiHand" font-size="64" fill="#1b0a3a">deport</text>
<text x="185" y="168" text-anchor="middle" font-family="GochiHand" font-size="64" fill="#1b0a3a">him!!</text></svg>"""
SPK = ''.join(f'<div class="spk" style="left:{x}px;top:{y}px;font-size:{s}px">{c}</div>' for x, y, s, c in
              [(70, 110, 90, '✦'), (150, 300, 46, '✧'), (900, 420, 70, '✦'), (960, 560, 40, '✧'), (60, 640, 60, '✦')])
page(1, 'pink', f"""
<div class="speed" style="background:repeating-conic-gradient(from 0deg at 50% 44%,rgba(255,255,255,.55) 0 1.2deg,transparent 1.2deg 4.5deg)"></div>
{SPK}
<img class="ab" src="fx/hp_juan.png" style="left:100px;top:90px;width:880px">
{BUBBLE}
<div class="ab chrome" style="left:0;right:0;top:830px;text-align:center;font-size:160px;line-height:1">Justice for</div>
<div class="ab bub" style="left:0;right:0;top:1010px;text-align:center;font-size:92px;white-space:nowrap">Juan Sanchez</div>
<div class="ab" style="left:0;right:0;top:1160px;text-align:center"><span class="px" style="display:inline-block;font-size:30px;background:#1b0a3a;color:#c6ff3d;padding:10px 22px">★ detained by ice ★ nov 3 ★</span></div>
""", speed=False)

# 2 manga panels: the visa
page(2, 'lav', f"""
<div class="ab" style="left:40px;top:40px;width:1000px;height:560px;background:#fff;border:7px solid #1b0a3a;overflow:hidden">
  <div class="speed" style="background:repeating-conic-gradient(from 0deg at 30% 55%,rgba(27,10,58,.16) 0 1deg,transparent 1deg 5deg)"></div>
  <div class="ab bub" style="left:40px;top:60px;font-size:250px;text-shadow:6px 6px 0 #1b0a3a,-4px -4px 0 #1b0a3a,4px -4px 0 #1b0a3a,-4px 4px 0 #1b0a3a,14px 14px 0 #7a2cff">2019</div>
  <div class="ab px" style="left:50px;top:400px;font-size:46px;background:#c6ff3d;border:4px solid #1b0a3a;padding:10px 20px">✈ tourist visa ✈</div>
</div>
<div class="ab" style="left:40px;top:630px;width:560px;height:560px;background:#ff9ad5;border:7px solid #1b0a3a;overflow:hidden">
  <div class="tone" style="background-size:12px 12px"></div>
  <div class="say" style="left:30px;top:60px;width:500px;height:330px;font-size:74px;transform:rotate(-4deg)">not a<br>STUDENT<br>visa??</div>
</div>
<div class="ab" style="left:630px;top:630px;width:410px;height:560px;background:#1b0a3a;border:7px solid #1b0a3a;display:flex;align-items:center;justify-content:center;padding:30px">
  <div class="bub" style="font-size:66px;line-height:1.05;text-align:left;text-shadow:6px 6px 0 #ff2e93">it ran<br>out.<br><span style="color:#c6ff3d">he<br>stayed.</span></div>
</div>
""", tone=False)

# 3 UF progress bar
page(3, 'lime', f"""{sparkles(7, 8)}
<div class="ab bub" style="left:56px;top:110px;font-size:100px;text-shadow:5px 5px 0 #1b0a3a,-3px -3px 0 #1b0a3a,3px -3px 0 #1b0a3a,-3px 3px 0 #1b0a3a,10px 10px 0 #00b3ff">then he<br>got almost<br>all the way<br>thru UF</div>
<div class="win" style="left:56px;top:660px;width:968px">
  <div class="tb"><span>degree.exe</span><span style="display:flex;gap:8px"><i>_</i><i>×</i></span></div>
  <div style="padding:34px 36px">
    <div class="px" style="font-size:34px">chem engineering ✦ senior</div>
    <div style="margin-top:22px;height:70px;border:5px solid #1b0a3a;background:#fff;padding:6px;display:flex;gap:6px">
      {''.join('<div style="flex:1;background:#ff2e93"></div>' for _ in range(7))}<div style="flex:1;background:repeating-linear-gradient(45deg,#fff 0 8px,#e9e4ff 8px 16px)"></div></div>
    <div class="px" style="font-size:30px;margin-top:20px;display:flex;justify-content:space-between"><span>1 semester left</span><span>loading...</span></div>
  </div>
</div>
<div class="say" style="left:560px;top:1020px;width:440px;height:200px;font-size:52px;transform:rotate(-5deg)">how did nobody<br>catch this?!</div>
""")

# 4 Y2K error windows: the gate
page(4, 'hot', f"""{sparkles(11, 10)}
<div class="win" style="left:150px;top:90px;width:760px;transform:rotate(3deg)">
  <div class="tb"><span>boarding_pass.exe</span><i>×</i></div>
  <div style="padding:30px 34px;font-family:'Silkscreen';font-size:40px">ATL ▶ GNV<br><span style="color:#ff2e93">status: not boarded</span></div>
</div>
<div class="win" style="left:60px;top:400px;width:960px;transform:rotate(-2deg)">
  <div class="tb"><span>⚠ ICE.exe</span><i>×</i></div>
  <div style="padding:40px 40px 36px">
    <div class="bub" style="font-size:96px;line-height:1;text-shadow:5px 5px 0 #1b0a3a,-3px -3px 0 #1b0a3a,3px -3px 0 #1b0a3a,-3px 3px 0 #1b0a3a,10px 10px 0 #ff2e93">found him<br>at his gate.</div>
    <div class="px" style="font-size:30px;margin-top:30px">nov 3 ✦ atlanta airport</div>
    <div style="margin-top:30px;text-align:right"><span class="btn">OK</span></div>
  </div>
</div>
""", speed=True, tone=False, foot_color='#fff')

# 5 the take
page(5, 'pink', f"""{sparkles(19, 12)}
<div class="ab bub" style="left:56px;top:150px;font-size:96px">it shouldn't<br>take an</div>
<div class="ab chrome" style="left:44px;top:390px;font-size:250px;line-height:1">Airport</div>
<div class="ab bub" style="left:56px;top:690px;font-size:96px">to get<br>caught.</div>
<div class="say" style="left:470px;top:960px;width:560px;height:250px;font-size:50px;transform:rotate(-4deg)">he should've been gone<br>years before graduation</div>
""", speed=True)

# 6 finale
page(6, 'lav', f"""{sparkles(23, 12, (0, 0, 1080, 900))}
<div class="ab chrome" style="left:50px;top:90px;font-size:170px;line-height:.95">Justice<br>was served</div>
<div class="ab bub" style="left:50px;top:520px;font-size:170px;line-height:.92;text-shadow:7px 7px 0 #1b0a3a,-4px -4px 0 #1b0a3a,4px -4px 0 #1b0a3a,-4px 4px 0 #1b0a3a,16px 16px 0 #ff2e93">now<br>deport</div>
<div class="win" style="left:56px;top:930px;width:700px;transform:rotate(-2deg)">
  <div class="tb"><span>gbm10.ics</span><i>×</i></div>
  <div class="px" style="padding:24px 30px;font-size:34px;line-height:1.45">tue 11/17 ✦ 6:30 pm<br><span style="color:#7a2cff">anderson hall 0013</span></div>
</div>
<img class="ab" src="{SH}" style="left:820px;top:930px;height:200px;transform:rotate(8deg);filter:drop-shadow(0 0 0 #fff) drop-shadow(8px 8px 0 #1b0a3a)">
""", speed=True)
print('ok')
