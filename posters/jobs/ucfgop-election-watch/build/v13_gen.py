"""V13: every nominee as a die-cut B&W sticker, piled on a red field."""
import random
from faces import WHO
random.seed(4)
ROWS = [['collins', 'sununu', 'ayotte', 'hinson', 'marshall', 'barr'],
        ['ramaswamy', 'whatley', 'blackburn', 'tuberville', 'sanders', 'sullivan'],
        ['abbott', 'paxton', 'uthmeier', 'donalds', 'ingoglia']]
items = []; z = 1
for r, keys in enumerate(ROWS):
    n = len(keys); w = 205 if n == 6 else 228; y = 300 + r * 268
    span = 1080 + 40; step = (span - w) / (n - 1)
    for i, k in enumerate(keys):
        x = -20 + i * step + random.uniform(-10, 10); rot = random.uniform(-6, 6)
        ww = w * (1.25 if k == 'donalds' else 1); yy = y + random.uniform(-14, 14) - (12 if k == 'donalds' else 0); xx = x - (ww - w) / 2
        name, office, st = WHO[k]
        z += 1; zz = 50 if k == 'donalds' else (3 - r) * 100 + (n - i)
        items.append(f'<div class="s" style="left:{xx:.0f}px;top:{yy:.0f}px;width:{ww:.0f}px;transform:rotate({rot:.1f}deg);z-index:{zz}">'
                     f'<img src="fx/faces/st_{k}.png"><i style="transform:rotate({-rot*1.4:.1f}deg)">{name.split()[-1].upper()} · {st}</i></div>')
open('v13.html', 'w').write(open('v13_tpl.html').read().replace('<!--S-->', ''.join(items)))
