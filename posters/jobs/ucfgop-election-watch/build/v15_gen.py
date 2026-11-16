"""V15: 2026 trading-card set — 17 nominees + the watch-party card."""
from faces import WHO
ORDER = ['donalds', 'uthmeier', 'ingoglia', 'abbott', 'paxton', 'ramaswamy', 'blackburn', 'tuberville', 'sanders', 'ayotte', 'sununu', 'collins',
         'whatley', 'hinson', 'barr', 'sullivan', 'marshall']
COL = {'Governor': 'gov', 'Senate': 'sen', 'Attorney General': 'cab', 'CFO': 'cab'}
cards = []
for i, k in enumerate(ORDER):
    name, office, st = WHO[k]
    off = {'Attorney General': 'Atty. General'}.get(office, office)
    first, last = name.rsplit(' ', 1)
    cards.append(f'<div class="c {COL[office]}"><div class="no">{i+1:02d}</div><div class="st">{st}</div><div class="ph"><img src="fx/faces/bw_{k}.png"></div>'
                 f'<div class="nm"><small>{first}</small><b>{last}</b></div><div class="of">{off}</div></div>')
cards.append('<div class="c party"><div class="no">18</div><img class="sl" src="../../../brand/ucfgop/seal_w.png"><b>WATCH<br>PARTY</b><span>Tue 11.03<br>7:30 PM</span></div>')
open('v15.html', 'w').write(open('v15_tpl.html').read().replace('<!--C-->', ''.join(cards)))
