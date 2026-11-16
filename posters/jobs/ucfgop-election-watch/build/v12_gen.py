"""V12: national map with every nominee's face pinned to their state."""
import re
from faces import WHO
ST = {'AK': (120, 505), 'AL': (655, 405), 'AR': (535, 370), 'FL': (772, 500), 'IA': (505, 205), 'KS': (430, 300), 'KY': (690, 300),
      'ME': (905, 85), 'NC': (785, 330), 'NH': (880, 125), 'OH': (712, 228), 'TN': (660, 345), 'TX': (395, 455)}
TOP = ['marshall', 'hinson', 'barr', 'ramaswamy', 'whatley', 'sununu', 'ayotte', 'collins']
BOT = ['sullivan', 'abbott', 'paxton', 'sanders', 'tuberville', 'blackburn', 'donalds', 'uthmeier', 'ingoglia']
MX, MY, MS = 80, 448, 920 / 959
red = 'ak al ar az fl ga ia id in ks ky la mi mo ms mt nc nd ne nv oh ok pa sc sd tn tx ut wi wv wy nh me'.split()
svg = open('usmap_inline.svg').read().replace('class="map"', 'class="map" style="position:absolute;left:%dpx;top:%dpx;width:%dpx"' % (MX, MY, 920))
badges, lines = [], []
def row(keys, y, size):
    n = len(keys); gap = (1080 - 2 * 46 - n * size) / (n - 1)
    for i, k in enumerate(keys):
        x = 46 + i * (size + gap); name, office, st = WHO[k]
        sx, sy = ST[st]; px, py = MX + sx * MS, MY + sy * MS
        cx = x + size / 2; cy = y + (size if y < MY else 0)
        lines.append(f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{px:.0f}" y2="{py:.0f}"/><circle cx="{px:.0f}" cy="{py:.0f}" r="5"/>')
        lab = f'<div class="lab"><b>{name.split()[-1].upper()}</b><span>{st} · {office.replace("Attorney General", "Atty Gen")}</span></div>'
        img = f'<div class="ph" style="width:{size}px;height:{size}px"><img src="fx/faces/bw_{k}.png"></div>'
        badges.append(f'<div class="bd {"t" if y < MY else "b"}" style="left:{x:.0f}px;top:{y}px;width:{size}px">' + (lab + img if y < MY else img + lab) + '</div>')
row(TOP, 300, 104); row(BOT, 1012, 98)
css = ''.join(f'.map path.{s}{{fill:#cf2a2f}}' for s in red)
html = open('v12_tpl.html').read().replace('/*MAPCSS*/', css).replace('<!--MAP-->', svg).replace('<!--LINES-->', ''.join(lines)).replace('<!--BADGES-->', ''.join(badges))
open('v12.html', 'w').write(html)
