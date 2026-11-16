import sys; sys.path.insert(0,'../../engine')
from PIL import Image, ImageOps
import fx
A='assets/'; O='build/fx/'
h=Image.open(A+'cut_cuffs1.png').convert('RGBA'); h=h.crop(h.getbbox())
al=h.split()[3]; hb=fx.bw(h.convert('RGB'),lo=.0,hi=.8,gamma=.65).convert('RGBA'); hb.putalpha(al)
ls=fx.linescreen(hb,period=5,angle=35,ink='#111111',paper='#ffffff',lo=.12,hi=1.0,gamma=1.0)
r=ls.rotate(90,expand=True)              # arms enter from the right, hands point left
r.save(O+'cuffs_right.png'); ImageOps.mirror(r).save(O+'cuffs_left.png')
a=Image.open(A+'arrest1.jpg').convert('RGB')
fx.photocopy(fx.bw(a,lo=.0,hi=.7,gamma=.8).convert('RGB'),thresh=.5,noise=.06,ink='#0c0c0c',paper='#f4f4f2',blur=.6).convert('RGB').save(O+'arrest_band.jpg')
