import sys; sys.path.insert(0,'../../engine')
from PIL import Image, ImageOps
import fx
A='assets/'; O='build/fx/'
t=Image.open(A+'cut_trio1.png').convert('RGBA'); t=t.crop(t.getbbox())
t=t.resize((1400,int(t.height*1400/t.width)),Image.LANCZOS)
bw=fx.bw(t)                                   # B&W keeps alpha
bw.save(O+'trio_bw.png')
fx.sticker(bw,width=16,color='#ffffff',shadow=0).save(O+'trio_sticker.png')
fx.linescreen(t,period=6,angle=0,ink='#111111',paper='#e9e3d6',lo=.04,hi=.95).save(O+'trio_ls.png')
c=Image.open('build/fx/crowd_strip.jpg').convert('RGB')
fx.bw(c,lo=.05,hi=.9).convert('RGB').save(O+'crowd_bw.jpg')
g=Image.open(A+'grok2.jpg').convert('RGB'); fx.bw(g,lo=.06,hi=.9).convert('RGB').save(O+'crowd_full_bw.jpg')
fx.grunge((1080,1350),base='#151515',ink='#2a2a2a',seed=5,scratches=80,density=.55).save(O+'grunge.png')
