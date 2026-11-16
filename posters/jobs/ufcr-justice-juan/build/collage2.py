"""Justice for Juan Sanchez, collage carousel (6 slides). Real article screenshots (Fox 5 Atlanta,
WCJB), highlighter + marker notes, taped photo, photocopy grunge. Copy: user's position; facts as reported.
python3 build/collage2.py -> build/k01..k06.html (E2: printed strips, no template footer)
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
import random
def foot(i):
    if i == N: return ''
    r = random.Random(i); return f'<div class="mk" style="right:{r.randint(50,120)}px;bottom:{r.randint(40,70)}px;font-size:40px;color:#f1ece0;opacity:.85;transform:rotate({r.uniform(-7,4):.1f}deg)">swipe →</div>'
def strips(lines, left, top, size, seed=1, gap=12):
    """Headline as printed paper strips, each glued a little crooked. lines: [(text, 'w'|'r'|'k')]."""
    r = random.Random(seed); col = {'w': ('#efe9dc', '#121212'), 'r': ('#ff3b2f', '#121212'), 'k': ('#121212', '#efe9dc')}
    out = ''
    for t, c in lines:
        bg, fg = col[c]
        out += (f'<div style="display:table;background:{bg};color:{fg};padding:{size*.06:.0f}px {size*.14:.0f}px 0;margin:0 0 {gap}px {r.randint(-10,24)}px;'
                f'transform:rotate({r.uniform(-2.2,1.8):.2f}deg);box-shadow:0 6px 10px rgba(0,0,0,.45);font-size:{size}px">{t}</div>')
    return f'<div class="ab big" style="left:{left}px;top:{top}px">{out}</div>'
def page(i, body): (B / f'k{i:02d}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{CSS}</style></head><body><div class="p">{body}{foot(i)}</div></body></html>')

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
{strips([('He came on a','w'),('tourist visa.','r')], 50, 100, 120, 3)}
{shot('fox_back2_torn.png', 30, 480, 1020, -1.6, hls=[(0.02, 0.51, 0.53, 0.30)], tapes=((-0.04,-0.28,-7),(0.86,-0.26,6)))}
<div class="mk" style="left:110px;top:780px;font-size:62px;transform:rotate(-4deg)">not a student visa.<br>&nbsp;&nbsp;then he just... stayed.</div>
<div class="ab" style="left:64px;top:1150px;font-family:'InterTight-800';font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:#8d887d">Fox 5 Atlanta, Nov. 12</div>
""")

# 3 a semester away
page(3, f"""
{strips([('Then he got','w'),('almost all the way','w'),('through UF.','r')], 46, 90, 112, 4)}
{shot('wcjb_sem2_torn.png', 30, 640, 1020, 1.4, hls=[(0.385, 0.27, 0.585, 0.50)], tapes=((-0.04,-0.28,-7),(0.86,-0.26,6)))}
<div class="mk" style="left:420px;top:840px;font-size:60px;transform:rotate(3deg)">how did nobody<br>catch this?</div>
<div class="ab" style="left:64px;top:1150px;font-family:'InterTight-800';font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:#8d887d">WCJB TV20, Nov. 13</div>
""")

# 4 at his gate
page(4, f"""
{shot('fox_head_torn.png', 50, 120, 980, -2.2, hls=[], tapes=((-0.09,-0.06,-28),(0.88,-0.07,7)))}
{shot('fox_gate2_torn.png', 30, 600, 1020, 1.2, hls=[(0.628, 0.27, 0.135, 0.52)], tapes=((-0.04,-0.28,-7),(0.86,-0.26,6)))}
<div class="mk" style="left:700px;top:500px;font-size:56px;transform:rotate(-5deg)">↓ this.</div>
{strips([('ICE found him','w'),('at his gate.','r')], 50, 880, 132, 5)}
""")

# 5 the point
page(5, f"""
{strips([("It shouldn't",'w'),('take an','w'),('airport','r'),('to get caught.','w')], 46, 130, 150, 6)}
<div class="mk" style="left:80px;top:870px;font-size:58px;transform:rotate(-3deg);color:#f1ece0">he should've been gone<br>years before graduation.</div>
""")

# 6 finale
page(6, f"""
{strips([('Justice','w'),('was served.','w')], 46, 110, 150, 7)}
{strips([('Now','r'),('deport.','r')], 40, 480, 240, 8, 18)}
<div class="ab" style="left:70px;top:1010px;width:640px;padding:34px 40px 30px;background:#efe9dc;color:#121212;transform:rotate(-2.5deg);box-shadow:0 10px 16px rgba(0,0,0,.5);
clip-path:polygon(0 4%,6% 0,14% 3%,23% 0,31% 2%,42% 0,55% 3%,63% 0,74% 2%,86% 0,94% 3%,100% 0,100% 96%,92% 100%,81% 97%,70% 100%,58% 98%,47% 100%,36% 97%,24% 100%,13% 98%,4% 100%,0 97%);
font-family:'SpecialElite';font-size:38px;line-height:1.35">GBM 10<br>Tues. 11/17 &mdash; 6:30 PM<br>Anderson Hall 0013</div>
<span class="tape" style="left:300px;top:985px;transform:rotate(4deg)"></span>
<img class="ab" src="{SH}" style="left:790px;top:1000px;height:210px;transform:rotate(9deg);filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))">
""")
print('ok')
