"""Justice for Juan Sanchez: four carousel styles x 7 slides (1080x1350).
Facts only from the reporting (WCJB, Fox 5 Atlanta, The Alligator, Nov 12-13 2026).
python3 build/styles.py  ->  build/{a,b,c,d}{01..07}.html
"""
import pathlib, html
B = pathlib.Path(__file__).parent
N = 7
E = html.escape
SHIELD = '../../../brand/ufcr/shield.png'
HEAD = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../../../engine/fonts.css"><style>'
BASE = '::-webkit-scrollbar{display:none}*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}.p{position:relative;width:1080px;height:1350px;overflow:hidden}.ab{position:absolute}'

BEATS = {  # slide: (kicker, main lines, red word)
    2: ('Ecuador → USA · 2019', ['He came on a', 'tourist visa.'], 'tourist'),
    3: ('The visa', ['It expired.', 'He stayed.'], 'He stayed.'),
    4: ('Chemical engineering · senior', ['Then he', 'enrolled at UF.'], 'UF.'),
    5: ('Nov. 3 · Atlanta airport', ['ICE found him', 'at his gate.'], 'gate.'),
    6: ('', ['It shouldn\'t take', 'an airport to', 'get caught.'], 'airport'),
}
GBM = ('GBM 10', 'Tue 11/17 · 6:30 PM', 'Anderson Hall 0013')

def red(line, word, cls='r'):
    s = E(line)
    w = E(word)
    return s.replace(w, f'<span class="{cls}">{w}</span>', 1) if w and w in s else s

def write(prefix, i, css, body):
    (B / f'{prefix}{i:02d}.html').write_text(f'{HEAD}{BASE}{css}</style></head><body><div class="p">{body}</div></body></html>')

# ───────────────────────── A · line-screen on paper ─────────────────────────
def style_a():
    css = """.p{background:#efe9dc;color:#111}
.r{color:#d3201a}
.rep{left:64px;font-family:'Archivo-w125-900';font-size:44px;line-height:1.06;letter-spacing:-.02em;text-transform:uppercase;color:#d3201a;white-space:nowrap}
.m{left:66px;white-space:nowrap;font-family:'Archivo-w125-900';text-transform:uppercase;letter-spacing:-.03em;line-height:.92}
.k{left:72px;font-family:'InterTight-800';font-size:24px;letter-spacing:.24em;text-transform:uppercase;color:#d3201a}
.no{right:64px;top:56px;font-family:'Archivo-w125-900';font-size:30px;color:#111}
.hd{left:72px;top:60px;font-family:'InterTight-800';font-size:22px;letter-spacing:.24em;text-transform:uppercase}
.rule{left:72px;right:72px;height:4px;background:#111}
.foot{left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;font-family:'InterTight-800';font-size:20px;letter-spacing:.24em;text-transform:uppercase;color:#77736a}"""
    def foot(i): return f'<div class="ab foot"><span>UF College Republicans</span><span>{"Swipe →" if i < N else ""}</span></div>'
    def hd(i): return f'<div class="ab hd">Justice for Juan</div><div class="ab no">{i:02d}/{N:02d}</div><div class="ab rule" style="top:104px"></div>'
    rep = ''.join(f'<div>Justice for Juan Sanchez</div>' for _ in range(9))
    write('a', 1, css, f"""
<div class="ab rep" style="top:130px;opacity:.95">{rep}</div>
<img class="ab" src="fx/juan_ls.png" style="left:110px;top:430px;width:1000px">
<div class="ab" style="left:0;right:0;bottom:0;height:200px;background:#efe9dc"></div>
<div class="ab m" style="top:1150px;font-size:74px">Detained by ICE.</div>
<div class="ab" style="left:72px;top:60px;font-family:'InterTight-800';font-size:22px;letter-spacing:.24em;text-transform:uppercase">UFCR · Nov. 2026</div><img class="ab" src="{SHIELD}" style="right:64px;top:30px;height:66px">
<div class="ab rule" style="top:104px"></div>

{foot(1)}""")
    ALINES = {2: ['He came on', 'a tourist', 'visa.'], 3: ['It expired.', 'He stayed.'], 4: ['Then he', 'enrolled', 'at UF.'],
              5: ['ICE found', 'him at', 'his gate.'], 6: ["It shouldn't", 'take an', 'airport to', 'get caught.']}
    for i, (k, lines, w) in BEATS.items():
        body = '<br>'.join(red(l, w) for l in ALINES[i])
        fs = 92 if i == 6 else 110
        write('a', i, css, f"""{hd(i)}
<div class="ab" style="left:72px;top:150px;font-family:'Archivo-w125-900';font-size:420px;line-height:.8;color:#e2dbcb;letter-spacing:-.05em">{i:02d}</div>
{f'<div class="ab k" style="top:620px">{E(k)}</div>' if k else ''}
<div class="ab m" style="top:680px;font-size:{fs}px">{body}</div>
{foot(i)}""")
    write('a', 7, css, f"""{hd(7)}
<img class="ab" src="fx/juan_ls.png" style="left:330px;top:400px;width:760px;opacity:.9">
<div class="ab m" style="top:170px;font-size:104px">Justice<br>was served.</div>
<div class="ab" style="left:40px;top:640px;transform:rotate(-8deg);border:12px solid #d3201a;color:#d3201a;font-family:'Archivo-w125-900';font-size:170px;line-height:1;padding:8px 30px 18px;text-transform:uppercase;background:rgba(239,233,220,.55)">Deport.</div>
<div class="ab" style="left:72px;right:72px;top:1080px;border-top:4px solid #111;padding-top:20px;display:flex;justify-content:space-between;align-items:center;font-family:'InterTight-800';font-size:28px;letter-spacing:.12em;text-transform:uppercase;line-height:1.35">
<div>{GBM[0]} · {GBM[1]}<br><span style="color:#77736a">{GBM[2]}</span></div><img src="{SHIELD}" style="height:110px"></div>
{foot(7)}""")

# ───────────────────────── B · case file ─────────────────────────
def style_b():
    css = """.p{background:#23262b}
.fold{left:70px;top:120px;width:940px;height:1150px;background:#d8b97a;border-radius:6px 22px 6px 6px;box-shadow:0 18px 40px rgba(0,0,0,.45)}
.tab{left:70px;top:72px;width:420px;height:70px;background:#d8b97a;border-radius:16px 16px 0 0;font-family:'SpecialElite';font-size:30px;color:#3a2c12;padding:18px 26px}
.sheet{left:110px;top:170px;width:860px;height:1060px;background:#f4f0e6;box-shadow:0 2px 0 rgba(0,0,0,.15)}
.t{font-family:'SpecialElite';color:#1d1d1d}
.r{color:#b3161b}
.stamp{font-family:'BlackOpsOne','Staatliches';text-transform:uppercase;color:#b3161b;border:8px solid #b3161b;padding:6px 26px;line-height:1;letter-spacing:.04em;opacity:.88;mix-blend-mode:multiply}
.bar{height:26px;background:#141414;margin:16px 0}
.foot{left:110px;right:110px;bottom:20px;display:flex;justify-content:space-between;font-family:'SpecialElite';font-size:24px;color:#9aa0a8}"""
    def frame(i, inner, tab='CASE FILE · SANCHEZ, J.'):
        return f"""<div class="ab tab">{tab}</div><div class="ab fold"></div><div class="ab sheet"></div>{inner}
<div class="ab foot"><span>UFCR · {i:02d}/{N:02d}</span><span>{"swipe →" if i < N else ""}</span></div>"""
    write('b', 1, css, frame(1, f"""
<div class="ab t" style="left:150px;top:210px;font-size:26px;letter-spacing:.06em">SUBJECT: SANCHEZ, JUAN &nbsp;·&nbsp; UF, CHEMICAL ENGINEERING</div>
<div class="ab" style="left:150px;top:270px;width:520px;height:600px;background:#fff;padding:22px 22px 90px;transform:rotate(-3deg);box-shadow:0 10px 24px rgba(0,0,0,.25)">
  <div style="width:100%;height:100%;background:url(fx/juan_bw.jpg) 55% 25%/cover"></div></div>
<div class="ab" style="left:600px;top:240px;width:60px;height:150px;border:7px solid #8c8f94;border-radius:30px;transform:rotate(12deg)"></div>
<div class="ab stamp" style="left:560px;top:720px;font-size:96px;transform:rotate(-11deg)">Detained</div>
<div class="ab t" style="left:150px;top:960px;font-size:118px;line-height:.95;letter-spacing:-.02em">Justice for<br><span class="r">Juan Sanchez</span></div>"""))
    stamps = {2: 'B-2 Tourist', 3: 'Overstayed', 4: 'Enrolled', 5: 'Detained', 6: 'Too late'}
    for i, (k, lines, w) in BEATS.items():
        body = '<br>'.join(red(l, w) for l in lines)
        write('b', i, css, frame(i, f"""
<div class="ab t" style="left:150px;top:210px;font-size:26px;letter-spacing:.06em">ITEM {i-1:02d} {('· ' + E(k).upper()) if k else ''}</div>
<div class="ab" style="left:150px;top:270px;width:780px"><div class="bar" style="width:92%"></div><div class="bar" style="width:70%"></div><div class="bar" style="width:84%"></div></div>
<div class="ab t" style="left:150px;top:520px;width:780px;font-size:{86 if i==6 else 96}px;line-height:1.02">{body}</div>
<div class="ab stamp" style="left:{440 if i%2 else 170}px;top:{980 if i!=6 else 1010}px;font-size:84px;transform:rotate({-9 if i%2 else 7}deg)">{stamps[i]}</div>"""))
    write('b', 7, css, frame(7, f"""
<div class="ab t" style="left:150px;top:210px;font-size:26px;letter-spacing:.06em">DISPOSITION</div>
<div class="ab t" style="left:150px;top:300px;font-size:104px;line-height:1">Justice<br>was served.</div>
<div class="ab stamp" style="left:160px;top:600px;font-size:200px;transform:rotate(-7deg);border-width:12px">Deport</div>
<div class="ab t" style="left:150px;top:960px;font-size:34px;line-height:1.45">{GBM[0]} · {GBM[1]}<br>{GBM[2]}</div>
<img class="ab" src="{SHIELD}" style="right:150px;top:960px;height:130px">""", tab='CASE CLOSED?'))

# ───────────────────────── C · departures board ─────────────────────────
def flaps(text, size=84, color='#ffd23f', w=None):
    out = []
    for ch in text:
        if ch == ' ':
            out.append(f'<i style="width:{int(size*.42)}px"></i>')
        else:
            out.append(f'<b style="font-size:{size}px;color:{color}">{E(ch)}</b>')
    return '<div class="fl">' + ''.join(out) + '</div>'

def style_c():
    css = """.p{background:#0b0c0e;color:#e9e6dd}
.fl{display:flex;gap:6px;margin-bottom:12px}
.fl b{display:inline-flex;align-items:center;justify-content:center;font-family:'Antonio-700';font-weight:normal;min-width:.62em;height:1.18em;padding:0 .06em;
  background:linear-gradient(180deg,#1d1f23 0 49%,#0b0c0e 49% 51%,#17191c 51% 100%);border-radius:5px;line-height:1;text-transform:uppercase}
.fl i{display:inline-block}
.hd{left:72px;right:72px;top:60px;display:flex;justify-content:space-between;align-items:center;font-family:'InterTight-800';font-size:26px;letter-spacing:.3em;text-transform:uppercase;color:#ffd23f;border-bottom:3px solid #2a2c31;padding-bottom:22px}
.row{left:72px;right:72px;display:grid;grid-template-columns:150px 1fr 220px;gap:20px;font-family:'JetBrainsMono-700';font-size:30px;color:#e9e6dd;padding:16px 0;border-bottom:2px solid #1f2125}
.row .s{color:#ffd23f;text-align:right}
.row .x{color:#ff4a3d;text-align:right}
.foot{left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;font-family:'JetBrainsMono-700';font-size:22px;color:#6c6f76}"""
    def hd(): return '<div class="ab hd"><span>✈ Departures</span><span>GNV</span></div>'
    def foot(i): return f'<div class="ab foot"><span>UFCR · {i:02d}/{N:02d}</span><span>{"swipe →" if i < N else ""}</span></div>'
    write('c', 1, css, f"""{hd()}
<div class="ab row" style="top:150px"><span>UF19</span><span>QUITO, ECUADOR</span><span class="s">ON TIME</span></div>
<div class="ab row" style="top:226px"><span>UF20</span><span>JUAN SANCHEZ</span><span class="x">DETAINED</span></div>
<div class="ab" style="left:72px;top:360px;width:500px;height:560px;background:url(fx/juan_duo.jpg) 46% 30%/cover;filter:grayscale(1) contrast(1.15)"></div>
<div class="ab" style="left:72px;top:360px;width:500px;height:560px;box-shadow:inset 0 0 0 6px #ffd23f"></div>
<div class="ab" style="left:610px;top:380px;font-family:'JetBrainsMono-700';font-size:28px;line-height:1.7;color:#9da0a7">PASSENGER<br><span style="color:#e9e6dd">SANCHEZ/JUAN</span><br><br>STATUS<br><span style="color:#ff4a3d">HELD · ICE</span><br><br>SINCE<br><span style="color:#e9e6dd">NOV 03</span></div>
<div class="ab" style="left:72px;top:980px">{flaps('JUSTICE FOR', 84)}{flaps('JUAN SANCHEZ', 84)}</div>
{foot(1)}""")
    status = {2: ('ARRIVED', 's'), 3: ('EXPIRED', 'x'), 4: ('ENROLLED', 's'), 5: ('DETAINED', 'x'), 6: ('DELAYED', 'x')}
    for i, (k, lines, w) in BEATS.items():
        size = 82 if i == 6 else 96
        fl = ''.join(flaps(l.upper(), size, '#ff4a3d' if w in l and i in (3,) and l == w else '#ffd23f') for l in lines)
        st, cls = status[i]
        write('c', i, css, f"""{hd()}
<div class="ab row" style="top:150px"><span>UF{18+i}</span><span>{E(k.upper()) if k else 'GAINESVILLE'}</span><span class="{cls}">{st}</span></div>
<div class="ab" style="left:72px;top:{470 if i!=6 else 430}px">{fl}</div>
{foot(i)}""")
    write('c', 7, css, f"""{hd()}
<div class="ab row" style="top:150px"><span>UF26</span><span>QUITO, ECUADOR</span><span class="s">NOW BOARDING</span></div>
<div class="ab" style="left:72px;top:330px">{flaps('JUSTICE WAS', 84)}{flaps('SERVED.', 84)}</div>
<div class="ab" style="left:72px;top:620px">{flaps('NOW DEPORT.', 110, '#ff4a3d')}</div>
<div class="ab row" style="top:930px"><span>GBM10</span><span>ANDERSON HALL 0013</span><span class="s">TUE 18:30</span></div>
<div class="ab" style="left:72px;top:1040px;font-family:'JetBrainsMono-700';font-size:26px;color:#9da0a7">Tue 11/17 · 6:30 PM · bring a friend</div>
<img class="ab" src="{SHIELD}" style="right:72px;top:1040px;height:120px">
{foot(7)}""")

# ───────────────────────── D · editorial magazine ─────────────────────────
def style_d():
    css = """.p{background:#ece6d8;color:#141414}
.r{color:#b0141b;font-style:italic;font-family:'InstrumentSerif-Italic';margin-right:.08em}
.sf{font-family:'InstrumentSerif';line-height:.95;letter-spacing:-.02em}
.it{font-family:'InstrumentSerif-Italic'}
.k{font-family:'InterTight-800';font-size:22px;letter-spacing:.3em;text-transform:uppercase}
.foot{left:72px;right:72px;bottom:50px;display:flex;justify-content:space-between;font-family:'InterTight-800';font-size:20px;letter-spacing:.24em;text-transform:uppercase;color:#7d776a}"""
    def foot(i): return f'<div class="ab foot"><span>UFCR Review · No. {i:02d}</span><span>{"Swipe →" if i < N else ""}</span></div>'
    write('d', 1, css, f"""
<div class="ab" style="inset:0;background:url(fx/juan_duo.jpg) 46% 0/cover"></div>
<div class="ab" style="left:0;right:0;top:0;height:330px;background:linear-gradient(180deg,rgba(14,20,32,.85),rgba(14,20,32,0))"></div>
<div class="ab" style="left:0;right:0;bottom:0;height:640px;background:linear-gradient(0deg,rgba(14,20,32,.96) 35%,rgba(14,20,32,0))"></div>
<div class="ab sf" style="left:66px;top:46px;font-size:190px;color:#ece6d8;letter-spacing:-.04em">UFCR</div>
<div class="ab k" style="right:72px;top:96px;color:#ece6d8;text-align:right;line-height:1.6">Review<br>Nov. 2026</div>
<div class="ab k" style="left:72px;top:880px;color:#e2a93b">Detained by ICE · Nov. 3</div>
<div class="ab sf" style="left:68px;top:930px;font-size:150px;color:#ece6d8">Justice for<br><span class="it" style="color:#ff6a52">Juan Sanchez.</span></div>
<div class="ab foot" style="color:#c8c1b2"><span>No. 01</span><span>Swipe →</span></div>""")
    for i, (k, lines, w) in BEATS.items():
        body = '<br>'.join(red(l, w) for l in lines)
        write('d', i, css, f"""
<div class="ab" style="left:72px;right:72px;top:72px;border-top:2px solid #141414;border-bottom:1px solid #141414;padding:14px 0;display:flex;justify-content:space-between" ><span class="k">Justice for Juan</span><span class="k">{i:02d}</span></div>
<div class="ab sf it" style="left:52px;top:150px;font-size:520px;color:#ddd5c3;line-height:.8">{i-1}</div>
{f'<div class="ab k" style="left:72px;top:640px;color:#b0141b">{E(k)}</div>' if k else ''}
<div class="ab sf" style="left:68px;top:700px;font-size:{124 if i==6 else 140}px">{body}</div>
{foot(i)}""")
    write('d', 7, css, f"""
<div class="ab" style="left:72px;right:72px;top:72px;border-top:2px solid #141414;border-bottom:1px solid #141414;padding:14px 0;display:flex;justify-content:space-between"><span class="k">The verdict</span><span class="k">07</span></div>
<div class="ab sf" style="left:68px;top:220px;font-size:150px">Justice<br>was served.</div>
<div class="ab sf it" style="left:62px;top:560px;font-size:260px;color:#b0141b">Now, deport.</div>
<div class="ab" style="left:72px;right:72px;top:1060px;border-top:2px solid #141414;padding-top:22px;display:flex;justify-content:space-between;align-items:center">
<div class="sf" style="font-size:44px;line-height:1.15">{GBM[0]}, {GBM[1]}<br><span class="it" style="color:#7d776a">{GBM[2]}</span></div><img src="{SHIELD}" style="height:120px"></div>
<div class="ab foot"><span>UFCR Review · No. 07</span><span></span></div>""")

for f in (style_a, style_b, style_c, style_d):
    f()
print('ok')
