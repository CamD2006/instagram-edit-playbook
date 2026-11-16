"""Render a poster HTML to a finished IG-ready image.
usage: python3 render.py page.html out_basename [--size 1080x1350] [--grain 0.05] [--grain-size 1.6] [--q 93] [--safe]
Chrome headless at 2x -> Lanczos down to size -> luminance grain -> <out>.png + <out>.jpg (sRGB).
--safe also writes <out>_safe.jpg with the IG 3:4 grid crop and story UI zones drawn on top."""
import sys, os, subprocess, argparse, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def shoot(html, w, h, scale=2, query=''):
    tmp = tempfile.mktemp(suffix='.png'); prof = tempfile.mkdtemp(prefix='pm-chrome-')
    url = 'file://' + os.path.abspath(html) + (('?' + query) if query else '')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    f'--force-device-scale-factor={scale}', f'--window-size={w},{h}', '--virtual-time-budget=10000',
                    '--default-background-color=00000000', f'--user-data-dir={prof}', '--no-first-run', '--disable-extensions', f'--screenshot={tmp}', url]
    for attempt in range(3):  # headless Chrome sometimes exits 2 on launch; retry
        try:
            subprocess.run(cmd, check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); break
        except subprocess.CalledProcessError:
            if attempt == 2: raise
    return Image.open(tmp).convert('RGB')


def safe_overlay(im):
    im = im.copy(); d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size
    if h / w > 1.6:  # story
        d.rectangle([0, 0, w, 250], fill=(255, 0, 0, 70)); d.rectangle([0, h - 340, w, h], fill=(255, 0, 0, 70))
    else:  # feed: profile grid shows centred 3:4
        cw = round(h * 3 / 4)
        if cw < w:
            m = (w - cw) // 2; d.rectangle([0, 0, m, h], fill=(255, 0, 0, 70)); d.rectangle([w - m, 0, w, h], fill=(255, 0, 0, 70))
    d.rectangle([60, 60, w - 60, h - 60], outline=(0, 255, 255, 160), width=2)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('html'); ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350'); ap.add_argument('--grain', type=float, default=0.045)
    ap.add_argument('--grain-size', type=float, default=1.6); ap.add_argument('--q', type=int, default=93)
    ap.add_argument('--query', default=''); ap.add_argument('--safe', action='store_true')
    a = ap.parse_args()
    w, h = map(int, a.size.split('x'))
    im = shoot(a.html, w, h, 2, a.query).resize((w, h), Image.LANCZOS)
    if a.grain: im = fx.grain(im, a.grain, a.grain_size)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out + '.png'); im.save(a.out + '.jpg', quality=a.q, subsampling=0)
    if a.safe: safe_overlay(im).save(a.out + '_safe.jpg', quality=85)
    print(a.out + '.jpg', im.size)


if __name__ == '__main__':
    main()
