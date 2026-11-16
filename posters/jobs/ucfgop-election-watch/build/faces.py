"""Midterm GOP nominee faces -> build/fx/faces/{bw,ht,st,lin}_<key>.png (head & shoulders, normalised)."""
import sys, os
from PIL import Image
sys.path.insert(0, '/Volumes/FOOTAGE/Editor/poster-master/engine'); import fx
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'assets', 'faces', 'cut'); O = os.path.join(HERE, 'fx', 'faces')
os.makedirs(O, exist_ok=True)
# key: (name, office, state)
WHO = {'donalds': ('Byron Donalds', 'Governor', 'FL'), 'ramaswamy': ('Vivek Ramaswamy', 'Governor', 'OH'), 'blackburn': ('Marsha Blackburn', 'Governor', 'TN'),
       'tuberville': ('Tommy Tuberville', 'Governor', 'AL'), 'sanders': ('Sarah Huckabee Sanders', 'Governor', 'AR'), 'abbott': ('Greg Abbott', 'Governor', 'TX'),
       'ayotte': ('Kelly Ayotte', 'Governor', 'NH'), 'collins': ('Susan Collins', 'Senate', 'ME'), 'paxton': ('Ken Paxton', 'Senate', 'TX'),
       'whatley': ('Michael Whatley', 'Senate', 'NC'), 'hinson': ('Ashley Hinson', 'Senate', 'IA'), 'barr': ('Andy Barr', 'Senate', 'KY'),
       'sununu': ('John E. Sununu', 'Senate', 'NH'), 'sullivan': ('Dan Sullivan', 'Senate', 'AK'), 'marshall': ('Roger Marshall', 'Senate', 'KS'),
       'uthmeier': ('James Uthmeier', 'Attorney General', 'FL'), 'ingoglia': ('Blaise Ingoglia', 'CFO', 'FL')}
if __name__ == '__main__':
    for k in WHO:
        im = Image.open(f'{SRC}/{k}.png').convert('RGBA')
        w = 700; im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        im = im.crop((0, 0, w, min(im.height, int(w * 1.2))))  # head & shoulders
        b = fx.bw(im, lo=.03, hi=.95, clahe=2.2); b.save(f'{O}/bw_{k}.png')
        fx.halftone(b, cell=6, angle=45, ink='#111111').save(f'{O}/ht_{k}.png')
        fx.sticker(b, width=10, shadow=1, sdx=7, sdy=7).save(f'{O}/st_{k}.png')
        print(k, end=' ')
