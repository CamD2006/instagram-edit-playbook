from faces import WHO
SN = {'FL': 'Florida', 'TX': 'Texas', 'OH': 'Ohio', 'TN': 'Tennessee', 'AL': 'Alabama', 'AR': 'Arkansas', 'NH': 'New Hampshire', 'ME': 'Maine',
      'NC': 'North Carolina', 'IA': 'Iowa', 'KY': 'Kentucky', 'AK': 'Alaska', 'KS': 'Kansas'}
def row(k, extra=''):
    n, o, st = WHO[k]
    return f'<div class="r"><i class="ov"></i><div class="ph"><img src="fx/pro/{k}.png"></div><div class="t"><b>{n}</b><span>{SN[st]}{extra}</span></div><em>REP</em></div>'
gov = ''.join(row(k) for k in ['donalds', 'abbott', 'ramaswamy', 'blackburn', 'tuberville', 'sanders', 'ayotte'])
cab = row('uthmeier', ' · Attorney General') + row('ingoglia', ' · Chief Financial Officer')
sen = ''.join(row(k) for k in ['paxton', 'collins', 'whatley', 'hinson', 'barr', 'sununu', 'sullivan', 'marshall'])
open('v24.html', 'w').write(open('v24_tpl.html').read().replace('<!--GOV-->', gov).replace('<!--CAB-->', cab).replace('<!--SEN-->', sen))
