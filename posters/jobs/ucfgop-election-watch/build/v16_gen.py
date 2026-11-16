from faces import WHO
ORDER = ['donalds', 'ramaswamy', 'blackburn', 'abbott', 'tuberville', 'sanders', 'collins', 'paxton', 'ayotte', 'whatley', 'hinson', 'barr']
cells = ''.join(f'<div class="cell"><img src="fx/faces/riso_{k}.png"><span>{WHO[k][0].split()[-1].upper()} · {WHO[k][2]}</span></div>' for k in ORDER)
open('v16.html', 'w').write(open('v16_tpl.html').read().replace('<!--G-->', cells))
