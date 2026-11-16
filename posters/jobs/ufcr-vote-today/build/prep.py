import sys; sys.path.insert(0, '../../engine')
from PIL import Image, ImageDraw
import fx
# circular crop of the real "I Voted" sticker (Commons, CC0), keep its own white peel edge
im = Image.open('assets/ivoted.png').convert('RGBA')
s = im.width / 450
cx, cy, r = 300 * s, 220 * s, 72 * s
c = im.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r)))
m = Image.new('L', c.size, 0); ImageDraw.Draw(m).ellipse((2, 2, c.width - 3, c.height - 3), fill=255)
c.putalpha(m)
fx.sticker(c, width=14, shadow=1, sdx=12, sdy=12).save('build/fx/ivoted_sticker.png')
