"""Search / fetch Wikimedia Commons images (real photos, PD/CC) for poster source art.
usage: python3 commons.py search "query" [n]     |  python3 commons.py get "File:Name.jpg" out.jpg [width]"""
import sys, json, urllib.parse, urllib.request
API = 'https://commons.wikimedia.org/w/api.php?'
UA = {'User-Agent': 'poster-master/1.0 (design research)'}


def q(params):
    req = urllib.request.Request(API + urllib.parse.urlencode(params), headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=30))


def search(text, n=12):
    r = q({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': f'{text} filetype:bitmap',
           'gsrlimit': n, 'prop': 'imageinfo', 'iiprop': 'size|extmetadata', 'iiextmetadatafilter': 'LicenseShortName'})
    for p in sorted(r.get('query', {}).get('pages', {}).values(), key=lambda p: p['index']):
        ii = p['imageinfo'][0]
        lic = ii.get('extmetadata', {}).get('LicenseShortName', {}).get('value', '?')
        print(f"{ii['width']}x{ii['height']}\t{lic}\t{p['title']}")


def get(title, out, width=2400):
    r = q({'action': 'query', 'format': 'json', 'titles': title, 'prop': 'imageinfo', 'iiprop': 'url', 'iiurlwidth': width})
    ii = next(iter(r['query']['pages'].values()))['imageinfo'][0]
    url = ii.get('thumburl') or ii['url']
    open(out, 'wb').write(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
    print(out, url)


if __name__ == '__main__':
    if sys.argv[1] == 'search': search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    else: get(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2400)
