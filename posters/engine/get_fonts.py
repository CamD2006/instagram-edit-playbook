"""Download the poster font library from Google Fonts into ../fonts (static TTF, one per family/style)."""
import os, re, sys, urllib.parse, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
FAMS = """Anton|Bebas Neue|League Gothic|Oswald:wght@700|Archivo Black|Archivo:wdth,wght@62,900|Archivo:wdth,wght@125,900|Big Shoulders Display:wght@900|Big Shoulders Display:wght@700|
Inter:wght@400|Inter:wght@600|Inter:wght@800|Inter Tight:wght@500|Inter Tight:wght@800|Space Grotesk:wght@500|Space Grotesk:wght@700|Instrument Serif|Instrument Serif:ital@1|
Fraunces:opsz,wght@144,900|Fraunces:ital,opsz,wght@1,144,400|Playfair Display:wght@900|Playfair Display:ital,wght@1,700|DM Serif Display|DM Serif Display:ital@1|Bodoni Moda:opsz,wght@96,800|
Syne:wght@800|Unbounded:wght@900|Unbounded:wght@500|Dela Gothic One|Rubik Mono One|Bungee|Familjen Grotesk:wght@700|Schibsted Grotesk:wght@900|Hanken Grotesk:wght@800|
Bricolage Grotesque:opsz,wdth,wght@96,75,800|Climate Crisis|Six Caps|Saira Extra Condensed:wght@900|Barlow Condensed:wght@800|Barlow Condensed:wght@500|Teko:wght@700|Alfa Slab One|Ultra|
Abril Fatface|Permanent Marker|Rock Salt|Special Elite|IBM Plex Mono:wght@500|JetBrains Mono:wght@700|Space Mono|Space Mono:wght@700|Major Mono Display|Cormorant Garamond:wght@600|
Cormorant Garamond:ital,wght@1,500|EB Garamond:wght@500|Libre Caslon Display|Italiana|Darker Grotesque:wght@900|Tilt Warp|Gloock|Young Serif|Bowlby One SC|Staatliches|Monoton|
Syncopate:wght@700|Krona One|Lexend Zetta:wght@900|Michroma|Orbitron:wght@900|Shrikhand|Bungee Shade|Rubik Glitch|VT323|Silkscreen|UnifrakturMaguntia|Pirata One|Grenze Gotisch:wght@800|
Caveat:wght@700|Reenie Beanie|Gochi Hand|Kanit:wght@900|Kanit:ital,wght@1,900|Chivo:wght@900|Chivo Mono:wght@500|Red Hat Display:wght@900|Newsreader:opsz,wght@72,600|Passion One:wght@900|
Fjalla One|Archivo Narrow:wght@700|Sora:wght@800|Manrope:wght@800|Roboto Condensed:wght@800|Roboto:wght@900|Montserrat:wght@900|Poppins:wght@900|Righteous|Rammetto One|Zen Dots|
Bebas Neue|Antonio:wght@700|Smooch Sans:wght@900|Mona Sans:wdth,wght@125,900|Mona Sans:wdth,wght@75,900|Gasoek One|Tektur:wdth,wght@75,900|Sometype Mono:wght@700|Instrument Sans:wght@600|Jost:ital,wght@1,800|Jost:wght@800|Jost:wght@500"""
os.makedirs(OUT, exist_ok=True)
ok = miss = 0
for f in [x.strip() for x in FAMS.replace('\n', '').split('|') if x.strip()]:
    fam, _, axes = f.partition(':')
    tag = re.sub(r'[^A-Za-z0-9]', '', fam)
    if axes:
        k, v = axes.split('@'); d = dict(zip(k.split(','), v.split(',')))
        if d.get('ital') == '1': tag += '-Italic'
        if 'wdth' in d and d['wdth'] != '100': tag += f"-w{d['wdth']}"
        if 'wght' in d: tag += f"-{d['wght']}"
    dst = os.path.join(OUT, tag + '.ttf')
    if os.path.exists(dst): ok += 1; continue
    url = 'https://fonts.googleapis.com/css2?family=' + urllib.parse.quote(f, safe=':@,;')
    try:
        css = urllib.request.urlopen(url, timeout=20).read().decode()  # urllib UA -> TTF urls
        src = re.findall(r'url\((https://[^)]+)\)', css)[-1]  # last block = latin subset
        urllib.request.urlretrieve(src, dst); ok += 1
    except Exception as e:
        miss += 1; print('MISS', f, e, file=sys.stderr)
print(ok, 'fonts,', miss, 'missed')
