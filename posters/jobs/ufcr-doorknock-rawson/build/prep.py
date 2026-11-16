import sys; sys.path.insert(0, '../../engine')
from PIL import Image
import fx
im = Image.open('assets/cut_rawson.png')
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
b = fx.bw(im, lo=0.08, hi=0.95, gamma=1.05, clahe=2.5)
fx.sticker(b, width=16, shadow=1, sdx=14, sdy=14).save('build/fx/rawson_sticker.png')
