"""Justice for Juan Sanchez, collage carousel (6 slides). Real article screenshots (Fox 5 Atlanta,
WCJB), highlighter + marker notes, taped photo, photocopy grunge. Copy: user's position; facts as reported.
python3 build/collage.py -> build/e01..e06.html
"""
import pathlib
B = pathlib.Path(__file__).parent
N = 6
SH = '../../../brand/ufcr/shield.png'
CSS = """::-webkit-scrollbar{display:none}*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}
.p{position:relative;width:1080px;height:1350px;overflow:hidden;background:#151515 url(fx/grunge_dark.jpg) 0 0/cover;color:#f1ece0}
.ab{position:absolute}
.shot{position:absolute;filter:drop-shadow(0 12px 14px rgba(0,0,0,.55))}
.shot img{display:block;width:100%}
.hl{position:absolute;background:#ffe733;mix-blend-mode:multiply;border-radius:3px 9px 4px 10px;opacity:.95}
.tape{position:absolute;width:190px;height:54px;background:rgba(232,224,196,.78);box-shadow:0 1px 2px rgba(0,0,0,.25)}
.mk{position:absolute;font-family:'PermanentMarker';color:#ff3b2f;line-height:1.05}
.big{font-family:'Anton';text-transform:uppercase;line-height:.88;letter-spacing:-.01em}
.r{color:#ff3b2f}
.foot{position:absolute;left:64px;right:64px;bottom:44px;display:flex;justify-content:space-between;font-family:'InterTight-800';font-size:20px;letter-spacing:.24em;text-transform:uppercase;color:#8d887d}
"""
def foot(i): return f'<div class="foot"><span>UFCR · {i}/{N}</span><span>{"swipe →" if i < N else ""}</span></div>'
def page(i, body): (B / f'e{i:02d}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}</style></head><body><div class="p">{body}{foot(i)}</div></body></html>')

def shot(src, left, top, width, rot, hls=(), tapes=((0.08, -0.12, -6), (0.78, -0.1, 5))):
    # hls: (x, y, w, h) as fractions of the image; tapes: (x, y, rot) fractions of width, y in fraction of height
    h = ''.join(f'<span class="hl" style="left:{x*100}%;top:{y*100}%;width:{w*100}%;height:{hh*100}%"></span>' for x, y, w, hh in hls)
    t = ''.join(f'<span class="tape" style="left:{x*100}%;top:{y*100}%;transform:rotate({r}deg)"></span>' for x, y, r in tapes)
    return f'<div class="shot" style="left:{left}px;top:{top}px;width:{width}px;transform:rotate({rot}deg)"><img src="fx/{src}">{h}{t}</div>'

# 1 cover: taped halftone photo, headline screenshot, marker
page(1, f"""
<div class="ab" style="left:120px;top:96px;width:840px;height:856px;background:url(fx/juan_ht_rect.jpg) center/cover;transform:rotate(-2.5deg);box-shadow:0 16px 30px rgba(0,0,0,.6)"></div>
<span class="tape" style="left:110px;top:70px;transform:rotate(-38deg)"></span><span class="tape" style="left:800px;top:80px;transform:rotate(32deg)"></span>
<div class="ab big" style="left:58px;top:900px;font-size:118px;transform:rotate(-1deg)">Justice for<br><span class="r">Juan Sanchez</span></div>
<div class="mk" style="left:620px;top:1146px;font-size:54px;transform:rotate(-6deg)">(deport him.)</div>
""")

# 2 the visa
page(2, f"""
<div class="ab big" style="left:64px;top:110px;font-size:120px">He came on a<br><span class="r">tourist</span> visa.</div>
{shot('fox_back2_torn.png', 30, 480, 1020, -1.6, hls=[(0.02, 0.51, 0.53, 0.30)], tapes=((-0.04,-0.28,-7),(0.86,-0.26,6)))}
<div class="mk" style="left:110px;top:780px;font-size:62px;transform:rotate(-4deg)">not a student visa.<br>&nbsp;&nbsp;then he just... stayed.</div>
<div class="ab" style="left:64px;top:1150px;font-family:'InterTight-800';font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:#8d887d">Fox 5 Atlanta, Nov. 12</div>
""")

# 3 a semester away
page(3, f"""
<div class="ab big" style="left:64px;top:110px;font-size:120px">Then he got<br>almost all<br>the way <span class="r">through UF.</span></div>
{shot('wcjb_sem2_torn.png', 30, 640, 1020, 1.4, hls=[(0.385, 0.27, 0.585, 0.50)], tapes=((-0.04,-0.28,-7),(0.86,-0.26,6)))}
<div class="mk" style="left:420px;top:840px;font-size:60px;transform:rotate(3deg)">how did nobody<br>catch this?</div>
<div class="ab" style="left:64px;top:1150px;font-family:'InterTight-800';font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:#8d887d">WCJB TV20, Nov. 13</div>
""")

# 4 at his gate
page(4, f"""
{shot('fox_head_torn.png', 50, 120, 980, -2.2, hls=[], tapes=((-0.09,-0.06,-28),(0.88,-0.07,7)))}
{shot('fox_gate2_torn.png', 30, 600, 1020, 1.2, hls=[(0.628, 0.27, 0.135, 0.52)], tapes=((-0.04,-0.28,-7),(0.86,-0.26,6)))}
<div class="mk" style="left:700px;top:500px;font-size:56px;transform:rotate(-5deg)">↓ this.</div>
<div class="ab big" style="left:64px;top:860px;font-size:132px">ICE found him<br>at his <span class="r">gate.</span></div>
""")

# 5 the point
page(5, f"""
<div class="ab big" style="left:64px;top:150px;font-size:150px">It shouldn't<br>take an<br><span class="r">airport</span><br>to get caught.</div>
<div class="mk" style="left:80px;top:870px;font-size:58px;transform:rotate(-3deg);color:#f1ece0">he should've been gone<br>years before graduation.</div>
""")

# 6 finale
page(6, f"""
<div class="ab big" style="left:64px;top:140px;font-size:150px">Justice<br>was served.</div>
<div class="ab big r" style="left:58px;top:470px;font-size:260px">Now<br>deport.</div>
<div class="ab" style="left:64px;right:64px;top:1060px;border-top:3px solid #f1ece0;padding-top:20px;display:flex;justify-content:space-between;align-items:center;font-family:'InterTight-800';font-size:28px;letter-spacing:.12em;text-transform:uppercase;line-height:1.4">
<div>GBM 10 · Tue 11/17 · 6:30 PM<br><span style="color:#8d887d">Anderson Hall 0013</span></div><img src="{SH}" style="height:120px"></div>
""")
print('ok')
