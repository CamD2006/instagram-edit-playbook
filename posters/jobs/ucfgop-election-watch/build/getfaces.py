"""Pick a portrait per nominee from Commons (prefer PD 'official' portrait-oriented) and download it."""
import sys, json, urllib.parse, urllib.request, re
sys.path.insert(0, '/Volumes/FOOTAGE/Editor/poster-master/engine'); import commons
PEOPLE = [('donalds', 'Byron Donalds official photo'), ('ramaswamy', 'Vivek Ramaswamy'), ('blackburn', 'Marsha Blackburn official portrait'),
          ('tuberville', 'Tommy Tuberville official portrait'), ('sanders', 'Sarah Huckabee Sanders official portrait'), ('abbott', 'Greg Abbott portrait'),
          ('ayotte', 'Kelly Ayotte official portrait'), ('collins', 'Susan Collins official portrait'), ('paxton', 'Ken Paxton'),
          ('whatley', 'Michael Whatley'), ('hinson', 'Ashley Hinson official portrait'), ('barr', 'Andy Barr official portrait'),
          ('sununu', 'John E. Sununu official portrait'), ('sullivan', 'Dan Sullivan official portrait senator'), ('marshall', 'Roger Marshall official portrait')]
def pick(q, sur):
    r = commons.q({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': q + ' filetype:bitmap', 'gsrlimit': 20,
                   'prop': 'imageinfo', 'iiprop': 'size|extmetadata', 'iiextmetadatafilter': 'LicenseShortName|Artist'})
    best = None
    for p in sorted(r.get('query', {}).get('pages', {}).values(), key=lambda p: p['index']):
        ii = p['imageinfo'][0]; t = p['title']; lic = ii.get('extmetadata', {}).get('LicenseShortName', {}).get('value', '')
        if sur.lower() not in t.lower() or ii['height'] < ii['width'] or ii['height'] < 700: continue
        score = (('Public domain' in lic) * 4 + ('official' in t.lower()) * 3 + ('crop' in t.lower()) * 1 - ('with' in t.lower()) * 3)
        if not best or score > best[0]: best = (score, t, lic, re.sub('<[^>]+>', '', ii.get('extmetadata', {}).get('Artist', {}).get('value', '')))
    return best
for key, q in PEOPLE:
    b = pick(q, key if key != 'sanders' else 'Sanders')
    if not b: print('NONE', key); continue
    commons.get(b[1], f'{key}.jpg', 1400); print(f'{key}\t{b[2]}\t{b[3][:40]}\t{b[1]}')
