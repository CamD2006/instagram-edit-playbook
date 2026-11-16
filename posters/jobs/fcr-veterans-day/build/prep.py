import sys; sys.path.insert(0,'../../engine')
from PIL import Image
import fx
O='build/fx/'
m=Image.open('assets/cut_v2.png').convert('RGBA')
m=m.resize((1300,int(m.height*1300/m.width)),Image.LANCZOS)
a=m.split()[3]
h=fx.halftone(fx.bw(m.convert('RGB'),lo=.04,hi=.95,gamma=1.05),cell=8,angle=45,ink='#14213d',paper='#efe8da').convert('RGBA'); h.putalpha(a)
h.save(O+'vet_ht.png')
