"""Assets for J (hyperpop) and E2.  python3 build/prep3.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import fx
from PIL import Image
B = pathlib.Path(__file__).parent; A = B.parent / 'assets'; O = B / 'fx'
cut = Image.open(A / 'cut_juan.png').convert('RGBA')
big = cut.resize((cut.width * 2, cut.height * 2), Image.LANCZOS)
cel = fx.posterize(fx.bw(big, clahe=3), colors=('#1b0a3a', '#7a2cff', '#ff4fb8', '#ffe3f5'), cuts=(.14, .3, .52), smooth=4)
fx.sticker(cel, width=22, color='#ffffff', shadow=1, shadow_color='#1b0a3a', sdx=16, sdy=16).save(O / 'hp_juan.png')
cel2 = fx.posterize(fx.bw(big, clahe=3), colors=('#0b1640', '#00b3ff', '#c6ff3d', '#f6fff0'), cuts=(.14, .3, .52), smooth=4)
fx.sticker(cel2, width=22, color='#ffffff').save(O / 'hp_juan_lime.png')
print('ok')
cel3 = fx.posterize(fx.bw(big, clahe=2.5), colors=('#1b0a3a', '#7a2cff', '#ff4fb8', '#ffe3f5'), cuts=(.16, .33, .56), smooth=7)
cel3.save(O / 'hp_juan_flat.png')
print('ok3')
