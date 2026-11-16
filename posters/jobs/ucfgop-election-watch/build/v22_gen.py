from faces import WHO
ORDER = ['donalds', 'uthmeier', 'ingoglia', 'abbott', 'paxton', 'ramaswamy', 'blackburn', 'tuberville', 'sanders', 'ayotte', 'sununu', 'collins',
         'whatley', 'hinson', 'barr', 'sullivan', 'marshall']
SN = {'FL': 'Florida', 'TX': 'Texas', 'OH': 'Ohio', 'TN': 'Tennessee', 'AL': 'Alabama', 'AR': 'Arkansas', 'NH': 'New Hampshire', 'ME': 'Maine',
      'NC': 'N. Carolina', 'IA': 'Iowa', 'KY': 'Kentucky', 'AK': 'Alaska', 'KS': 'Kansas'}
OF = {'Governor': 'Governor', 'Senate': 'U.S. Senate', 'Attorney General': 'Atty. General', 'CFO': 'CFO'}
cells = ''.join(f'<div class="c"><div class="ph"><img src="fx/pro/{k}.png"></div><b>{WHO[k][0].replace("Sarah Huckabee", "Sarah H.").replace("John E.", "John")}</b><span>{SN[WHO[k][2]]}<br>{OF[WHO[k][1]]}</span></div>' for k in ORDER)
cells += '<div class="c you"><div class="ph"><img src="../../../brand/ucfgop/seal_w.png"></div><b>You</b><span>Be there<br>Tue 7:30 PM</span></div>'
open('v22.html', 'w').write(open('v22_tpl.html').read().replace('<!--C-->', cells))
