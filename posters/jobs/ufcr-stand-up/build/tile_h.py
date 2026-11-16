# Split the 30x20 in horizontal board poster into 3x3 landscape US-letter pages (150 dpi) with 1/4 in overlap strips and trim lines.
from PIL import Image, ImageDraw, ImageFont
DPI=150; PW,PH=int(11*DPI),int(8.5*DPI); COLS,ROWS=3,3; OV=int(.25*DPI)
poster=Image.open('out/UFCR_PressConf_Board_30x20.png').convert('RGB').resize((30*DPI,20*DPI),Image.LANCZOS)
TW,TH=poster.width//COLS,poster.height//ROWS
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22); big=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',30)
pages=[]
for r in range(ROWS):
    for c in range(COLS):
        x0,y0=c*TW,r*TH
        w=TW+(OV if c<COLS-1 else 0); h=TH+(OV if r<ROWS-1 else 0)
        tile=poster.crop((x0,y0,x0+w,y0+h))
        pg=Image.new('RGB',(PW,PH),'white'); ox=(PW-w)//2; oy=(PH-h)//2
        pg.paste(tile,(ox,oy)); d=ImageDraw.Draw(pg)
        g=(150,150,150)
        # trim lines: cut LEFT + TOP on every sheet; last column/row also cut right/bottom at the poster edge
        d.line([(ox,oy-60),(ox,oy+h+60)],fill=g,width=2); d.line([(ox-60,oy),(ox+w+60,oy)],fill=g,width=2)
        if c==COLS-1: d.line([(ox+w,oy-60),(ox+w,oy+h+60)],fill=g,width=2)
        if r==ROWS-1: d.line([(ox-60,oy+h),(ox+w+60,oy+h)],fill=g,width=2)
        # ticks where the next sheet's edge lands (start of the overlap strip)
        if c<COLS-1:
            for yy in (oy-30,oy+h+6): d.line([(ox+TW,yy),(ox+TW,yy+24)],fill=(220,30,50),width=3)
        if r<ROWS-1:
            for xx in (ox-30,ox+w+6): d.line([(xx,oy+TH),(xx+24,oy+TH)],fill=(220,30,50),width=3)
        lab=f'{"ABC"[r]}{c+1}'
        d.text((14,oy+4),lab,fill=(60,60,60),font=big)
        txt=Image.new('RGB',(h,34),'white'); ImageDraw.Draw(txt).text((0,4),f'{lab}  ·  row {r+1}, column {c+1}  ·  cut on gray lines  ·  red ticks = where next sheet lines up',fill=(120,120,120),font=font)
        pg.paste(txt.rotate(90,expand=True),(18,oy+50))
        pages.append(pg)
pages[0].save('out/UFCR_PressConf_Board_30x20_TILES_letter.pdf',save_all=True,append_images=pages[1:],resolution=DPI)
sheet=Image.new('RGB',(PW*3//4*COLS+40,PH*3//4*ROWS+40),(80,80,80))
for i,p in enumerate(pages): sheet.paste(p.resize((PW*3//4,PH*3//4)),(20+(i%COLS)*PW*3//4,20+(i//COLS)*PH*3//4))
sheet.thumbnail((1400,1400)); sheet.save('tiles_h.jpg')
print(len(pages),TW,TH)
