"""Justice for Juan Sanchez, four more carousel styles (6 slides each, 1080x1350).
F notes app · G riso print · H campus explainer · I tabloid front.
Same facts as the other versions (Fox 5 Atlanta, WCJB, The Alligator, Nov 12-13 2026).
python3 build/styles2.py -> build/{f,g,h,i}01..06.html
"""
import pathlib
B = pathlib.Path(__file__).parent
N = 6
SH = '../../../brand/ufcr/shield.png'
BASE = "::-webkit-scrollbar{display:none}*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}.ab{position:absolute}"
GBM = ('GBM 10', 'Tue 11/17 · 6:30 PM', 'Anderson Hall 0013')


def write(name, css, body):
    (B / f'{name}.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>{BASE}{css}</style></head><body><div class="p">{body}</div></body></html>')


# ---------------------------------------------------------------- F: notes app
FC = """.p{position:relative;width:1080px;height:1350px;background:#fff;color:#1c1c1e;font-family:'Inter-400'}
.bar{position:absolute;left:0;right:0;top:0;height:150px;display:flex;align-items:flex-end;justify-content:space-between;padding:0 40px 26px}
.back{font-family:'Inter-400';font-size:44px;color:#e0a100;display:flex;align-items:center;gap:6px}
.back b{font-family:'Inter-400';font-size:70px;line-height:.6;margin-top:-6px}
.ic{display:flex;gap:34px;align-items:center}
.ic span{width:50px;height:50px;border:4px solid #e0a100;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#e0a100;font-size:30px;font-family:'Inter-800';line-height:1}
.dt{position:absolute;left:0;right:0;top:172px;text-align:center;font-size:28px;color:#8e8e93}
.body{position:absolute;left:56px;right:56px;top:236px}
.t{font-family:'Inter-800';font-size:78px;line-height:1.08;letter-spacing:-.02em;margin-bottom:26px}
.x{font-size:54px;line-height:1.32;margin-bottom:22px}
.x b{font-family:'Inter-800'}
.ck{display:flex;align-items:center;gap:30px;font-size:54px;line-height:1.2;margin-bottom:40px}
.ck i{flex:none;width:64px;height:64px;border-radius:50%;border:4px solid #c7c7cc}
.ck.on i{background:#e0a100;border-color:#e0a100;position:relative}
.ck.on i:after{content:'';position:absolute;left:18px;top:9px;width:13px;height:26px;border:solid #fff;border-width:0 6px 6px 0;transform:rotate(45deg)}
.ck.on span{color:#8e8e93}
.ph{width:100%;height:600px;border-radius:22px;background:url(../assets/juan_wide.jpg) center 30%/cover;margin:10px 0 30px}
.pg{position:absolute;right:56px;bottom:46px;font-size:26px;color:#c7c7cc;font-family:'Inter-600'}
"""


def fbody(i, inner):
    return f"""<div class="bar"><div class="back"><b>‹</b>Notes</div><div class="ic"><span>↑</span><span>⋯</span></div></div>
<div class="dt">November 14, 2026 at 9:41 PM</div><div class="body">{inner}</div><div class="pg">{i}/{N}</div>"""


def ck(text, on=True):
    return f'<div class="ck{" on" if on else ""}"><i></i><span>{text}</span></div>'


F = {
    1: """<div class="t">justice for juan sanchez</div>
<div class="x">a UF student who overstayed his <b>tourist visa</b> was detained by ICE on Nov. 3.</div>
<div class="ph"></div><div class="x" style="color:#8e8e93">how it happened →</div>""",
    2: '<div class="t">the timeline</div>' + ck('2019: comes on a tourist visa') + ck('visa runs out') + ck('stays anyway')
       + ck('enrolls at UF') + ck('one semester from a degree') + ck('gets caught', False),
    3: '<div class="t">the timeline</div>' + ck('2019: comes on a tourist visa') + ck('visa runs out') + ck('stays anyway')
       + ck('enrolls at UF') + ck('one semester from a degree') + ck('<b style="color:#1c1c1e;font-family:Inter-800">gets caught at his airport gate</b>')
       + '<div class="x" style="margin-top:40px">ICE picked him up in Atlanta, waiting on a flight back to Gainesville.</div>',
    4: """<div class="t">the part that gets me</div>
<div class="x" style="font-family:'Inter-800';font-size:92px;line-height:1.05;letter-spacing:-.03em;margin-top:30px">it shouldn't take an airport to get caught.</div>
<div class="x" style="margin-top:40px">he should've been gone years before graduation. not a semester away from a UF diploma.</div>""",
    5: """<div class="x" style="font-family:'Inter-800';font-size:150px;line-height:1;letter-spacing:-.04em;margin-top:260px">justice was served.</div>
<div class="x" style="font-family:'Inter-800';font-size:150px;line-height:1;letter-spacing:-.04em;color:#e0a100;margin-top:20px">now deport.</div>""",
    6: f"""<div class="t">talk about it with us</div>
{ck(GBM[0], False)}{ck(GBM[1], False)}{ck(GBM[2], False)}
<div class="x" style="margin-top:30px">bring a friend who thinks this was unfair.</div>
<img src="{SH}" style="height:260px;margin-top:60px">""",
}

# ---------------------------------------------------------------- G: riso print
GC = """.p{position:relative;width:1080px;height:1350px;background:#f1ead9 url(fx/grunge_paper.jpg) 0 0/cover;overflow:hidden}
.p:before{content:'';position:absolute;inset:0;background:#f1ead9;opacity:.72}
.bl{color:#0078bf}.pk{color:#ff48b0}
.ink{position:absolute;mix-blend-mode:multiply}
.h{font-family:'BowlbyOneSC';text-transform:uppercase;line-height:.88;letter-spacing:-.01em}
.s{font-family:'SpaceMono-700';text-transform:uppercase;letter-spacing:.04em}
.foot{position:absolute;left:60px;right:60px;bottom:44px;display:flex;justify-content:space-between;font-family:'SpaceMono-700';font-size:24px;color:#0078bf;mix-blend-mode:multiply;text-transform:uppercase}
"""


def gfoot(i): return f'<div class="foot"><span>UFCR · {i}/{N}</span><span>{"swipe →" if i < N else ""}</span></div>'


def two(txt, cls, left, top, size, dx=7, dy=-5, a='bl', b='pk', extra=''):
    """Same text in two inks, slightly out of register."""
    return (f'<div class="ink {cls} {a}" style="left:{left}px;top:{top}px;font-size:{size}px;{extra}">{txt}</div>'
            f'<div class="ink {cls} {b}" style="left:{left+dx}px;top:{top+dy}px;font-size:{size}px;{extra};opacity:.85">{txt}</div>')


G = {
    1: f"""<img class="ink" src="fx/riso_blue.png" style="left:40px;top:120px;width:1000px">
<img class="ink" src="fx/riso_pink.png" style="left:52px;top:112px;width:1000px;opacity:.9">
<div class="ink s pk" style="left:64px;top:70px;font-size:30px">Detained by ICE · Nov. 3</div>
<div class="ink h pk" style="left:56px;top:950px;font-size:104px">Justice for</div>
<div class="ink h bl" style="left:52px;top:1045px;font-size:112px;white-space:nowrap">Juan Sanchez</div>""",
    2: f"""{two('B-2', 'h', 40, 110, 400, 12, -8, 'pk', 'bl', extra='white-space:nowrap')}
<div class="ink h bl" style="left:64px;top:600px;font-size:100px">He came on a<br>tourist visa.</div>
<div class="ink s pk" style="left:64px;top:840px;font-size:40px;line-height:1.35">Not a student visa.<br>It ran out. He stayed.</div>
<div class="ink s bl" style="left:64px;top:1160px;font-size:22px;opacity:.8">Per his family, Fox 5 Atlanta, Nov. 12</div>""",
    3: f"""<div class="ink h" style="left:20px;top:10px;font-size:760px;color:transparent;-webkit-text-stroke:6px #0078bf">UF</div>
<div class="ink h pk" style="left:64px;top:640px;font-size:96px">Then he got<br>almost all<br>the way<br>through.</div>
<div class="ink s bl" style="left:64px;top:1040px;font-size:38px;line-height:1.35">Chem. engineering senior.<br>One semester from a degree.</div>""",
    4: f"""<div class="ink s bl" style="left:64px;top:90px;font-size:40px">ATL · Nov. 3 · Gate</div>
{two('→', 'h', 40, 120, 520, 10, 8)}
<div class="ink h bl" style="left:64px;top:700px;font-size:130px">ICE found<br>him at his</div>
<div class="ink h pk" style="left:58px;top:960px;font-size:200px">gate.</div>""",
    5: f"""<div class="ink h bl" style="left:64px;top:130px;font-size:118px">It shouldn't<br>take an</div>
{two('airport', 'h', 56, 360, 196, 9, -6, 'pk', 'bl')}
<div class="ink h bl" style="left:64px;top:580px;font-size:118px">to get<br>caught.</div>
<div class="ink s pk" style="left:64px;top:900px;font-size:38px;line-height:1.35">He should've been gone years<br>before graduation.</div>""",
    6: f"""<div class="ink h bl" style="left:64px;top:110px;font-size:118px">Justice<br>was served.</div>
{two('Now<br>deport.', 'h', 56, 400, 200, 10, -7, 'pk', 'bl')}
<div class="ink s bl" style="left:64px;top:1040px;font-size:34px;line-height:1.45">{GBM[0]} · {GBM[1]}<br>{GBM[2]}</div>
<img class="ink" src="{SH}" style="right:64px;top:1020px;height:130px">""",
}

# ---------------------------------------------------------------- H: campus explainer
HC = """.p{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:'InstrumentSans-600'}
.nv{background:#0d1b3d;color:#f4efe6}.cr{background:#f4efe6;color:#0d1b3d}.rd{background:#c8281f;color:#fff}
.top{position:absolute;left:72px;right:72px;top:64px;display:flex;justify-content:space-between;align-items:center;font-family:'InterTight-800';font-size:24px;letter-spacing:.16em;text-transform:uppercase}
.pill{border:3px solid currentColor;border-radius:40px;padding:10px 22px}
.n{font-family:'InstrumentSerif-Italic';font-size:150px;line-height:1;opacity:.35}
.h{font-family:'InterTight-800';letter-spacing:-.035em;line-height:.98}
.sf{font-family:'InstrumentSerif-Italic';font-weight:400;letter-spacing:-.01em}
.sub{font-family:'InstrumentSans-600';font-size:46px;line-height:1.3;opacity:.82}
.src{position:absolute;left:72px;bottom:60px;font-family:'InterTight-500';font-size:22px;letter-spacing:.08em;text-transform:uppercase;opacity:.6}
.dots{position:absolute;right:72px;bottom:66px;display:flex;gap:10px}
.dots i{width:14px;height:14px;border-radius:50%;background:currentColor;opacity:.3}.dots i.on{opacity:1}
.r{color:#c8281f}.nv .r{color:#ff5b4a}
"""


def htop(): return '<div class="top"><span class="pill">Explainer</span><span>UFCR</span></div>'


def dots(i): return '<div class="dots">' + ''.join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(1, N + 1)) + '</div>'


H = {
    1: ('nv', f"""{htop()}
<div class="ab" style="left:72px;top:170px;width:936px;height:640px;border-radius:28px;background:url(fx/juan_cover.jpg) center 22%/cover"></div>
<div class="ab h" style="left:72px;top:860px;font-size:118px">Justice for<br><span class="sf r" style="font-size:132px">Juan Sanchez</span></div>
<div class="ab sub" style="left:72px;top:1130px;width:860px">The UF student ICE detained on Nov. 3, explained.</div>"""),
    2: ('cr', f"""{htop()}<div class="ab n" style="left:66px;top:150px">01</div>
<div class="ab h" style="left:72px;top:360px;font-size:136px">He came on a<br><span class="sf r" style="font-size:150px">tourist</span> visa.</div>
<div class="ab sub" style="left:72px;top:740px;width:900px">In 2019, from Ecuador. Not a student visa. It ran out, and he stayed.</div>
<div class="src">Source: his family, via Fox 5 Atlanta</div>"""),
    3: ('cr', f"""{htop()}<div class="ab n" style="left:66px;top:150px">02</div>
<div class="ab h" style="left:72px;top:360px;font-size:136px">Then he made it<br>to <span class="sf r" style="font-size:150px">senior year</span><br>at UF.</div>
<div class="ab sub" style="left:72px;top:860px;width:900px">Chemical engineering. One semester away from a degree.</div>
<div class="src">Source: WCJB TV20</div>"""),
    4: ('cr', f"""{htop()}<div class="ab n" style="left:66px;top:150px">03</div>
<div class="ab h" style="left:72px;top:360px;font-size:136px">ICE found him<br>at his <span class="sf r" style="font-size:150px">gate.</span></div>
<div class="ab sub" style="left:72px;top:740px;width:900px">Nov. 3, Atlanta's airport, waiting on a flight back to Gainesville.</div>
<div class="src">Source: Fox 5 Atlanta</div>"""),
    5: ('nv', f"""{htop()}
<div class="ab sf" style="left:66px;top:200px;font-size:300px;line-height:.8;color:#ff5b4a">“</div>
<div class="ab h" style="left:72px;top:400px;font-size:120px">It shouldn't take<br>an airport to<br>get caught.</div>
<div class="ab sub" style="left:72px;top:820px;width:900px">He should have been removed years ago, long before a UF degree.</div>
<div class="src">Our take</div>"""),
    6: ('rd', f"""{htop()}
<div class="ab h" style="left:72px;top:250px;font-size:150px">Justice was<br>served.</div>
<div class="ab sf" style="left:68px;top:560px;font-size:230px;line-height:.9">Now deport.</div>
<div class="ab" style="left:72px;right:72px;top:1000px;border-top:3px solid #fff;padding-top:26px;display:flex;justify-content:space-between;align-items:center">
<div style="font-family:'InterTight-800';font-size:34px;line-height:1.35">{GBM[0]} · {GBM[1]}<br><span style="opacity:.75">{GBM[2]}</span></div><img src="{SH}" style="height:130px"></div>"""),
}

# ---------------------------------------------------------------- I: tabloid front
IC = """.p{position:relative;width:1080px;height:1350px;overflow:hidden;background:#ebe5d6 url(fx/grunge_paper.jpg) 0 0/cover;color:#141414}
.p:before{content:'';position:absolute;inset:0;background:#ebe5d6;opacity:.6}
.mast{position:absolute;left:50px;right:50px;top:40px;text-align:center;font-family:'UnifrakturMaguntia';font-size:110px;line-height:1}
.dl{position:absolute;left:50px;right:50px;top:170px;border-top:3px solid #141414;border-bottom:1px solid #141414;padding:8px 0 6px;display:flex;justify-content:space-between;font-family:'Newsreader-600';font-size:24px;text-transform:uppercase;letter-spacing:.08em}
.dl2{position:absolute;left:50px;right:50px;top:214px;border-top:1px solid #141414}
.hd{font-family:'LeagueGothic';text-transform:uppercase;line-height:.84;letter-spacing:.005em}
.dk{font-family:'Newsreader-600';font-size:38px;line-height:1.25}
.cap{font-family:'Newsreader-600';font-size:22px;font-style:italic;color:#4a463f}
.red{background:#c8191e;color:#fff;font-family:'Anton';text-transform:uppercase;padding:6px 18px;letter-spacing:.04em}
.bd{font-family:'Newsreader-600';font-size:36px;line-height:1.4;text-align:justify;hyphens:auto}
.col{column-count:2;column-gap:40px;font-family:'Newsreader-600';font-size:27px;line-height:1.4;text-align:justify}
.col p:first-child:first-letter{font-family:'LeagueGothic';float:left;font-size:120px;line-height:.8;margin:6px 10px 0 0}
"""


def ihead(i, sec):
    return f"""<div class="mast">The UFCR Dispatch</div>
<div class="dl"><span>UFCR · Opinion</span><span>{sec}</span><span>Page {i}</span></div><div class="dl2"></div>"""


I = {
    1: f"""{ihead(1, 'Saturday, Nov. 14, 2026')}
<div class="ab red" style="left:50px;top:244px;font-size:40px">Detained by ICE</div>
<div class="ab hd" style="left:50px;top:310px;font-size:250px;width:980px">Caught<br>at the gate</div>
<div class="ab" style="left:50px;top:740px;width:560px;height:430px;background:url(fx/news_ht.jpg) center 30%/cover;border:2px solid #141414"></div>
<div class="ab cap" style="left:50px;top:1180px;width:560px">Juan Sanchez, 23. Photo: family GoFundMe.</div>
<div class="ab dk" style="left:640px;top:740px;width:390px">UF senior on an overstayed tourist visa picked up by ICE at Atlanta's airport.</div>
<div class="ab hd" style="left:640px;top:1010px;font-size:96px;color:#c8191e">Justice<br>served.</div>""",
    2: f"""{ihead(2, 'How it happened')}
<div class="ab hd" style="left:50px;top:250px;font-size:236px;width:1000px;white-space:nowrap">Came on a<br><span style="color:#c8191e">tourist</span> visa</div>
<div class="ab dk" style="left:50px;top:700px;width:980px;font-size:46px;border-bottom:2px solid #141414;padding-bottom:26px">Not a student visa. It expired. He stayed and went to college anyway.</div>
<div class="ab bd" style="left:50px;top:900px;width:980px">Sanchez came to the U.S. from Ecuador in 2019 on a tourist visa with his mother and sister, according to his family. The family overstayed it. By this fall he was a senior at the University of Florida.</div>""",
    3: f"""{ihead(3, 'How it happened')}
<div class="ab hd" style="left:50px;top:250px;font-size:220px;width:980px">One semester<br>from a <span style="color:#c8191e">UF</span><br>degree</div>
<div class="ab dk" style="left:50px;top:830px;width:980px;font-size:46px;border-bottom:2px solid #141414;padding-bottom:26px">A chemical engineering senior. Nobody stopped it.</div>
<div class="ab bd" style="left:50px;top:990px;width:980px">He was heading back to Gainesville after a job interview when federal agents took him into custody at his gate in Atlanta on Nov. 3.</div>""",
    4: f"""{ihead(4, 'Editorial')}
<div class="ab hd" style="left:50px;top:250px;font-size:236px;width:1000px;white-space:nowrap">It shouldn't<br>take an<br><span style="color:#c8191e">airport</span></div>
<div class="ab dk" style="left:50px;top:880px;width:980px;font-size:50px">to get caught. He should have been removed years before he ever reached graduation.</div>""",
    5: f"""{ihead(5, 'Editorial')}
<div class="ab red" style="left:50px;top:260px;font-size:44px">Justice was served</div>
<div class="ab hd" style="left:46px;top:340px;font-size:400px;width:1000px">Now<br><span style="color:#c8191e">deport.</span></div>
<div class="ab dk" style="left:50px;top:1040px;width:980px;font-size:50px">It happened at that gate. Finish the job.</div>""",
    6: f"""{ihead(6, 'Meeting notice')}
<div class="ab hd" style="left:50px;top:260px;font-size:270px;width:980px">Talk about<br>it with us</div>
<div class="ab" style="left:50px;right:50px;top:790px;border:4px solid #141414;padding:40px 44px;display:flex;justify-content:space-between;align-items:center">
<div class="hd" style="font-size:120px;line-height:.95">{GBM[0]}<br><span style="font-size:80px">{GBM[1]}</span><br><span style="font-size:80px;color:#c8191e">{GBM[2]}</span></div>
<img src="{SH}" style="height:240px"></div>""",
}

for i in range(1, N + 1):
    write(f'f{i:02d}', FC, fbody(i, F[i]))
    write(f'g{i:02d}', GC, G[i] + gfoot(i))
    cls, body = H[i]
    write(f'h{i:02d}', HC.replace('.p{position', f'.p{{position'), body + (dots(i) if i < N else ''))
    ift = f'<div class="ab" style="left:50px;right:50px;bottom:40px;border-top:2px solid #141414;padding-top:12px;display:flex;justify-content:space-between;font-family:Newsreader-600;font-size:24px;text-transform:uppercase;letter-spacing:.08em"><span>ufcr.online</span><span>{"Continued →" if i < N else ""}</span></div>'
    write(f'i{i:02d}', IC, I[i] + ift)
# H needs the background class on .p
for i in range(1, N + 1):
    f = B / f'h{i:02d}.html'
    f.write_text(f.read_text().replace('<div class="p">', f'<div class="p {H[i][0]}">', 1))
print('ok')
