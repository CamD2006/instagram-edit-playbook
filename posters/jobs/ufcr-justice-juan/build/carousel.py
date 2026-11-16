"""Justice for Juan Sanchez, IG carousel (1080x1350, 7 slides). One line per slide.
Facts only from the reporting (WCJB, Fox 5 Atlanta, The Alligator, Nov 12-13 2026):
tourist visa 2019, overstayed, UF chem-eng senior, detained by ICE Nov 3 at his gate in Atlanta,
waiting for a flight to Gainesville.  python3 build/carousel.py  -> build/c01..c07.html
"""
import pathlib
B = pathlib.Path(__file__).parent
N = 7

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
.p{position:relative;width:1080px;height:1350px;background:#0a0a0a;color:#f2efe8;overflow:hidden}
.cap{font-family:'Anton';text-transform:uppercase;line-height:.9;letter-spacing:-.01em}
.red{color:#e8241c}
.ghost{position:absolute;font-family:'Anton';color:#161616;line-height:.8;letter-spacing:-.03em;white-space:nowrap}
.foot{position:absolute;left:72px;right:72px;bottom:54px;display:flex;justify-content:space-between;align-items:center;
  font-family:'InterTight-800';font-size:22px;letter-spacing:.24em;text-transform:uppercase;color:#8a877f}
.foot img{height:46px}
.k{font-family:'InterTight-800';font-size:26px;letter-spacing:.26em;text-transform:uppercase;color:#e8241c}
.stamp{position:absolute;border:7px solid currentColor;padding:18px 30px;font-family:'Anton';text-transform:uppercase;line-height:1;
  letter-spacing:.04em;opacity:.92;mix-blend-mode:normal}
.stamp small{display:block;font-family:'InterTight-800';font-size:22px;letter-spacing:.3em;margin-top:10px}
"""

def foot(i, swipe=True):
    right = 'Swipe →' if swipe and i < N else ''
    return f'<div class="foot"><span>UFCR · {i:02d}/{N:02d}</span><span>{right}</span></div>'

def page(i, body, extra_css=''):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}{extra_css}</style></head>
<body><div class="p">{body}</div></body></html>"""

S = {}

# 1 cover: full-bleed photo, red tape bar, name
S[1] = page(1, f"""
<div style="position:absolute;left:0;top:0;width:1080px;height:1108px;background:url(fx/juan_cover.jpg) center top/cover"></div>
<div style="position:absolute;left:0;top:560px;width:1080px;height:560px;background:linear-gradient(180deg,rgba(10,10,10,0) 0%,#0a0a0a 92%)"></div>
<div style="position:absolute;left:-40px;top:64px;width:1160px;height:96px;background:#e8241c;transform:rotate(-4deg);display:flex;align-items:center;justify-content:center;
  font-family:'Anton';font-size:58px;letter-spacing:.06em;color:#0a0a0a;text-transform:uppercase;box-shadow:0 10px 0 rgba(0,0,0,.35)">Detained by ICE · Nov. 3</div>
<div class="cap" style="position:absolute;left:66px;top:830px;font-size:112px;color:#e8241c">Justice for</div>
<div class="cap" style="position:absolute;left:62px;top:930px;font-size:178px;white-space:nowrap">Juan Sanchez</div>
{foot(1)}""", ".p{background:#0a0a0a}")

# 2 tourist visa, with a visa stamp
S[2] = page(2, f"""
<div class="ghost" style="left:-30px;top:120px;font-size:560px">2019</div>
<div class="stamp" style="left:560px;top:250px;color:#f2efe8;font-size:72px;transform:rotate(7deg)">B-2 Tourist<small>Ecuador → USA · 2019</small></div>

<div class="cap" style="position:absolute;left:68px;top:740px;font-size:176px">He came on a<br><span class="red">tourist</span> visa.</div>
{foot(2)}""")

# 3 expired
S[3] = page(3, f"""
<div class="stamp" style="left:110px;top:200px;color:#3a3a3a;font-size:72px;transform:rotate(7deg)">B-2 Tourist<small>Ecuador → USA · 2019</small></div>
<div class="stamp" style="left:330px;top:300px;color:#e8241c;font-size:150px;transform:rotate(-9deg);border-width:10px">Expired</div>
<div class="cap" style="position:absolute;left:68px;top:760px;font-size:200px">It expired.<br><span class="red">He stayed.</span></div>
{foot(3)}""")

# 4 enrolled at UF
S[4] = page(4, f"""
<div class="ghost" style="left:-20px;top:110px;font-size:720px;color:#141414">UF</div>
<div class="k" style="position:absolute;left:72px;top:640px">Chemical engineering · senior</div>
<div class="cap" style="position:absolute;left:68px;top:700px;font-size:190px">Then he<br>enrolled<br>at <span class="red">UF.</span></div>
{foot(4)}""")

# 5 airport gate, boarding-pass stub
S[5] = page(5, f"""
<div style="position:absolute;left:150px;top:130px;width:780px;height:400px;background:#f2efe8;color:#0a0a0a;transform:rotate(-3deg);border-radius:14px;padding:34px 44px;
  box-shadow:0 14px 0 rgba(0,0,0,.4)">
  <div style="font-family:'InterTight-800';font-size:20px;letter-spacing:.3em;color:#6b6860">BOARDING PASS</div>
  <div style="display:flex;align-items:baseline;gap:28px;margin-top:8px">
    <span style="font-family:'Anton';font-size:150px;line-height:1">ATL</span><span style="font-family:'Anton';font-size:70px;color:#9a978f">→</span>
    <span style="font-family:'Anton';font-size:150px;line-height:1">GNV</span></div>
  <div style="position:absolute;right:46px;bottom:30px;font-family:'Anton';font-size:58px;color:#e8241c;border:6px solid #e8241c;padding:6px 18px;transform:rotate(-8deg)">NOT BOARDED</div>
</div>
<div class="k" style="position:absolute;left:72px;top:640px">Nov. 3 · Atlanta airport</div>
<div class="cap" style="position:absolute;left:68px;top:700px;font-size:176px">ICE found him<br>at his <span class="red">gate.</span></div>
{foot(5)}""")

# 6 the point
S[6] = page(6, f"""
<div class="cap" style="position:absolute;left:68px;top:250px;font-size:168px">It shouldn't<br>take an<br><span class="red">airport</span><br>to get caught.</div>
<div style="position:absolute;left:72px;top:1010px;width:820px;font-family:'Inter-600';font-size:32px;line-height:1.35;color:#b9b6ad">
  He should have been removed years ago, long before a UF degree.</div>
{foot(6)}""")

# 7 finale
S[7] = page(7, f"""
<div style="position:absolute;left:0;top:0;width:1080px;height:1350px;background:url(fx/juan_cover.jpg) center 20%/cover;opacity:.16;filter:grayscale(1)"></div>
<div class="cap" style="position:absolute;left:68px;top:210px;font-size:180px">Justice<br>was served.</div>
<div class="cap red" style="position:absolute;left:68px;top:600px;font-size:230px">Now<br>deport.</div>
<div style="position:absolute;left:72px;right:72px;top:1080px;border-top:3px solid #f2efe8;padding-top:22px;display:flex;justify-content:space-between;align-items:center">
  <div style="font-family:'InterTight-800';font-size:28px;letter-spacing:.14em;text-transform:uppercase;line-height:1.4">GBM 10 · Tue 11/17 · 6:30 PM<br><span style="color:#8a877f">Anderson Hall 0013</span></div>
  <img src="../../../brand/ufcr/shield.png" style="height:120px"></div>
<div class="foot" style="bottom:40px"><span>UFCR · 07/07</span><span></span></div>""")

for i, html in S.items():
    (B / f'c{i:02d}.html').write_text(html)
print('wrote', len(S))
