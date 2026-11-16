import sys, os
from PIL import Image, ImageOps
sys.path.insert(0,'/Volumes/FOOTAGE/Editor/poster-master/engine'); import fx
O='build/fx/'
def load(p,w):
    im=Image.open(p).convert('RGBA'); return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
def inv(im):
    a=im.getchannel('A'); r=ImageOps.invert(im.convert('RGB')).convert('RGBA'); r.putalpha(a); return r
G=load(O+'gator_hat.png',1400)
B=fx.bw(G,lo=.05,hi=.92,gamma=1.05,clahe=2.6)
fx.linescreen(inv(B),period=7,angle=-12,ink='#f4eedf').save(O+'gator_lines_cream.png')
fx.linescreen(B,period=7,angle=-12,ink='#111111').save(O+'gator_lines_black.png')
H=fx.halftone(B,cell=9,angle=45,ink='#111111')
fx.sticker(fx.bw(G,lo=.05,hi=.92,clahe=2.4),width=18,color='#ffffff',shadow=1,shadow_color='#000000',sdx=14,sdy=14).save(O+'gator_sticker.png')
M=Image.open('assets/cut_minuteman.png').convert('RGBA'); M=M.crop((0,0,M.width,int(M.height*.47))); M=M.crop(M.getbbox())
M=M.resize((700,int(M.height*700/M.width)),Image.LANCZOS)
fx.sticker(fx.bw(M,lo=.05,hi=.9,clahe=2.4),width=14,color='#ffffff',shadow=1,shadow_color='#000000',sdx=10,sdy=10).save(O+'minuteman_sticker.png')
fx.grunge((1080,1080),base='#151515',ink='#2c2c2a',seed=6,density=.55).save(O+'grunge_sq.png')
fx.grunge((1080,1350),base='#151515',ink='#2c2c2a',seed=7,density=.5).save(O+'grunge_post.png')
print('ok')
