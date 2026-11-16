# Cross-stitch sampler: text is rasterised to a cell grid from a pixel font, each cell drawn as a thread X on aida cloth.
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,C=1080,1350,9               # canvas and stitch cell (px)
random.seed(7)
F='../../fonts/Silkscreen.ttf'
cloth=Image.new('RGB',(W,H),(236,227,207)); d=ImageDraw.Draw(cloth)
for x in range(0,W,C): d.line([(x,0),(x,H)],fill=(222,211,188),width=2)
for y in range(0,H,C): d.line([(0,y),(W,y)],fill=(222,211,188),width=2)
for _ in range(9000):                                  # weave holes and fibre noise
    x=random.randrange(0,W//C)*C; y=random.randrange(0,H//C)*C
    d.point((x,y),fill=(198,186,160))
cloth=cloth.filter(ImageFilter.GaussianBlur(.6))
cells={}
def text(s,size,cx,cy,col,center=True):
    f=ImageFont.truetype(F,size); bb=f.getbbox(s); w,h=bb[2]-bb[0],bb[3]-bb[1]
    m=Image.new('L',(w+4,h+4),0); ImageDraw.Draw(m).text((2-bb[0],2-bb[1]),s,font=f,fill=255)
    gw=W//C; x0=cx-(w+4)//2 if center else cx
    for y in range(m.height):
        for x in range(m.width):
            if m.getpixel((x,y))>128: cells[(x0+x,cy+y)]=col
    return w,h
RED=(176,32,38); NAVY=(30,44,92); ORG=(232,92,26); GRN=(52,104,60); BRN=(110,72,40)
gw,gh=W//C,H//C                                       # 90 x 112 cells
# border: running hearts in red on a navy rule
for x in range(3,gw-3):
    for y in (3,gh-4): cells[(x,y)]=NAVY
for y in range(3,gh-3):
    for x in (3,gw-4): cells[(x,y)]=NAVY
heart=["0110110","1111111","1111111","0111110","0011100","0001000"]
for i,hx in enumerate(range(9,gw-12,14)):
    for yy,row in enumerate(heart):
        for xx,ch in enumerate(row):
            if ch=='1': cells[(hx+xx,6+yy)]=RED; cells[(hx+xx,gh-13+yy)]=RED
text("HOME SWEET HOME",8,gw//2,20,NAVY)
# little house motif
house=["0000011000000","0000111100000","0001111110000","0011111111000","0111111111100","0011000011000","0011011011000","0011011011000","0011000011000","0011111111000"]
for yy,row in enumerate(house):
    for xx,ch in enumerate(row):
        if ch=='1': cells[(gw//2-6+xx,34+yy)]=BRN if yy>4 else RED
for xx in range(-20,21):                               # grass
    if (xx%3)!=0: cells[(gw//2+xx,44)]=GRN
text("ARREST",16,gw//2,56,RED); text("THE",16,gw//2,74,RED); text("HOMELESS?",16,gw//2,92,RED)
text("THU 11.12  1:30 PM",8,gw//2,113,NAVY); text("TIGERT HALL",8,gw//2,122,ORG)
# draw stitches
st=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(st)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); shd=ImageDraw.Draw(sh)
for (x,y),col in cells.items():
    if not(0<=x<gw and 0<=y<gh): continue
    px,py=x*C,y*C; j=lambda v: max(0,min(255,v+random.randint(-14,14)))
    c=tuple(j(v) for v in col); hi=tuple(min(255,v+55) for v in c)
    for (a,b) in (((px+1,py+1),(px+C-1,py+C-1)),((px+C-1,py+1),(px+1,py+C-1))):
        shd.line([(a[0]+2,a[1]+2),(b[0]+2,b[1]+2)],fill=(60,40,20,90),width=5)
        sd.line([a,b],fill=c+(255,),width=5); sd.line([(a[0],a[1]-1),(b[0],b[1]-1)],fill=hi+(120,),width=1)
out=cloth.convert('RGBA'); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.5))); out.alpha_composite(st)
out.convert('RGB').save('build/fx/sampler.png'); print(len(cells))
