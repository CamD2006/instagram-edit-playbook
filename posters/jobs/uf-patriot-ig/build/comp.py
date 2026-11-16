import sys
from PIL import Image, ImageFilter
A='assets/'
W=int(sys.argv[1]); ang=float(sys.argv[2]); cx=int(sys.argv[3]); by=int(sys.argv[4]); out=sys.argv[5]
g=Image.open(A+'cut_gator.png').convert('RGBA')
h=Image.open(A+'cut_hat.png').convert('RGBA'); al=h.getchannel('A').point(lambda v:255 if v>200 else 0); h.putalpha(Image.composite(h.getchannel('A'),Image.new('L',h.size,0),al.filter(ImageFilter.MaxFilter(5)))); h=h.crop(al.getbbox())
h=h.resize((W,int(h.height*W/h.width)),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC); h=h.crop(h.getchannel('A').point(lambda v:255 if v>200 else 0).getbbox())
pad=1200
c=Image.new('RGBA',(g.width+pad,g.height+pad),(0,0,0,0))
c.alpha_composite(g,(pad//2,pad))
px,py=pad//2+cx-h.width//2, pad+by-h.height
# contact shadow
s=Image.new('RGBA',h.size,(0,0,0,0)); s.putalpha(h.getchannel('A').point(lambda v:int(v*.55)))
s=s.filter(ImageFilter.GaussianBlur(18))
sh=Image.new('RGBA',c.size,(0,0,0,0)); sh.alpha_composite(s,(px+10,py+28))
m=Image.new('L',c.size,0); m.paste(g.getchannel('A'),(pad//2,pad))
sh.putalpha(Image.composite(sh.getchannel('A'),Image.new('L',c.size,0),m))
c.alpha_composite(sh); c.alpha_composite(h,(px,py))
c=c.crop(c.getbbox()); c.save('build/fx/gator_hat.png')
bg=Image.new('RGBA',c.size,(250,70,22,255)); bg.alpha_composite(c); bg.convert('RGB').resize((c.width*500//c.height,500)).save(out)
