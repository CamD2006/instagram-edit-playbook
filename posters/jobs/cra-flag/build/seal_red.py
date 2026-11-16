# Black + dark red recolors of the rebuilt CRA seal for the solid-black flag.
from PIL import Image
exec(open('build/recolor.py').read().split("b=Image.open")[0])
exec(open('build/seal.py').read().split("DARK=dict")[0])
BLK=[11,11,13]; DR=[158,20,36]; DR2=[74,9,16]; DR3=[38,6,9]
s=Image.open('assets/seal_hi.png')
# order: navy, white, light blue, red
recolor(s,[BLK,DR,BLK,DR]).save('build/fx/seal_red1.png')     # one colour: dark red on black
recolor(s,[BLK,DR,DR3,DR2]).save('build/fx/seal_red2.png')      # tonal reds
R1=dict(rim='#0B0B0D',topband='#0B0B0D',toptext='#9E1424',botband='#0B0B0D',bottext='#9E1424',hair='#9E1424',star='#9E1424',inner='seal_red1.png')
R2=dict(rim='#0B0B0D',topband='#0B0B0D',toptext='#9E1424',botband='#0B0B0D',bottext='#9E1424',hair='#4A0910',star='#4A0910',inner='seal_red2.png')
open('build/fx/seal_red1.svg','w').write(seal(R1)); open('build/fx/seal_red2.svg','w').write(seal(R2))
# White + red (3D medallion flag)
RED=[200,16,46]; DRK=[110,10,24]
recolor(s,[BLK,[255,255,255],DRK,RED]).save('build/fx/seal_wr.png')
WR=dict(rim='#0B0B0D',topband='#0B0B0D',toptext='#FFFFFF',botband='#0B0B0D',bottext='#FFFFFF',hair='#C8102E',star='#C8102E',inner='seal_wr.png')
open('build/fx/seal_wr.svg','w').write(seal(WR))
