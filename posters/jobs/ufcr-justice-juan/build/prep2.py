"""Assets for styles F-I.  python3 build/prep2.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import fx
from PIL import Image, ImageOps
B = pathlib.Path(__file__).parent; A = B.parent / 'assets'; O = B / 'fx'
cut = Image.open(A / 'cut_juan.png').convert('RGBA')
big = cut.resize((cut.width * 2, cut.height * 2), Image.LANCZOS)
fx.halftone(fx.bw(big, clahe=3), cell=12, angle=45, ink='#0078bf', lo=.0, hi=.8, gamma=.6).save(O / 'riso_blue.png')
fx.halftone(fx.bw(big, clahe=3), cell=12, angle=15, ink='#ff48b0', lo=.0, hi=.45, gamma=1.0).save(O / 'riso_pink.png')
wide = Image.open(A / 'juan_wide.jpg').convert('RGB')
fx.bw(wide).convert('RGB').save(O / 'news_bw.jpg', quality=92)
fx.halftone(fx.bw(wide), cell=6, angle=45, ink='#1a1a1a', paper='#ebe5d6').convert('RGB').save(O / 'news_ht.jpg', quality=92)
print('ok')
