import random
random.seed(9)
FONTS = ["Anton", "AbrilFatface", "SpecialElite", "ArchivoBlack", "PlayfairDisplay-900", "Bungee", "Ultra", "SpaceMono-700", "AlfaSlabOne", "Fraunces-900", "Staatliches"]
STY = [('#111', '#f4f2ec'), ('#f4f2ec', '#111'), ('#d42a2f', '#fff'), ('#e9d9a6', '#111'), ('#fff', '#d42a2f')]
def ransom(word, size):
    out = []
    for ch in word:
        if ch == ' ': out.append('<i style="width:%dpx"></i>' % (size // 3)); continue
        bg, fg = random.choice(STY); f = random.choice(FONTS); r = random.uniform(-8, 8); s = size * random.uniform(.85, 1.12)
        out.append(f'<b style="background:{bg};color:{fg};font-family:\'{f}\';font-size:{s:.0f}px;transform:rotate({r:.1f}deg) translateY({random.uniform(-8,8):.0f}px)">{ch}</b>')
    return ''.join(out)
FACES = [('donalds', 40, 300, 330, -4), ('ramaswamy', 380, 330, 250, 3), ('blackburn', 640, 290, 240, -2), ('abbott', 860, 360, 200, 5),
         ('sanders', 30, 700, 230, 3), ('tuberville', 270, 640, 220, -5), ('collins', 500, 680, 210, 2), ('paxton', 720, 640, 200, -3), ('hinson', 900, 700, 170, 6),
         ('whatley', 120, 950, 200, -2), ('ayotte', 690, 930, 190, 4), ('sullivan', 880, 960, 180, -6)]
faces = ''.join(f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)"><img src="fx/faces/xer_{k}.png"><u class="tp" style="transform:rotate({random.uniform(-25,25):.0f}deg)"></u></div>' for k, x, y, w, r in FACES)
h = open('v17_tpl.html').read().replace('<!--R1-->', ransom('ELECTION', 92)).replace('<!--R2-->', ransom('NIGHT', 120)).replace('<!--R3-->', ransom('WATCH PARTY', 64)).replace('<!--F-->', faces)
open('v17.html', 'w').write(h)
