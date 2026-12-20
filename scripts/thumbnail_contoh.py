from PIL import Image, ImageDraw, ImageFont
FD="/usr/share/fonts/opentype/inter/"
def F(n,s): return ImageFont.truetype(FD+n+".otf",s)
def pump(d,x,y,s,col,w=8):
    d.rounded_rectangle([x,y,x+s*0.55,y+s],18,outline=col,width=w)
    d.rounded_rectangle([x+s*0.1,y+s*0.12,x+s*0.45,y+s*0.38],8,outline=col,width=w-2)
    d.line([(x+s*0.55,y+s*0.25),(x+s*0.8,y+s*0.25),(x+s*0.8,y+s*0.62)],fill=col,width=w)
    d.polygon([(x+s*0.74,y+s*0.62),(x+s*0.86,y+s*0.62),(x+s*0.82,y+s*0.74),(x+s*0.78,y+s*0.74)],fill=col)
def make(path,bg,l1,c1,l2,c2,tag,tagc,icon=True,ic=(255,255,255)):
    im=Image.new("RGB",(1280,720),bg); d=ImageDraw.Draw(im)
    d.rounded_rectangle([60,56,92,88],6,fill=tagc); d.text((106,52),"BEDAH LAPORAN",font=F("Inter-Bold",34),fill=tagc)
    f1=F("InterDisplay-Black",150); f2=F("InterDisplay-Black",200)
    while d.textlength(l1,font=f1)>(780 if icon else 1160): f1=F("InterDisplay-Black",f1.size-6)
    while d.textlength(l2,font=f2)>(820 if icon else 1160): f2=F("InterDisplay-Black",f2.size-6)
    d.text((60,170),l1,font=f1,fill=c1); d.text((52,170+f1.size+20),l2,font=f2,fill=c2)
    pass  # d.text((62,640),tag,font=F("Inter-SemiBold",34),fill=tagc)
    if icon: pump(d,920,170,380,ic,12)
    im.save(path,quality=92)
make("/home/claude/deliver/D1_thumbnail_utama.jpg",(10,46,74),"PERTALITE",(255,255,255),"Rp18.102",(255,196,0),"Harga keekonomian per liter · Kemenkeu",(255,196,0))
make("/home/claude/deliver/D1_thumbnail_varian_A.jpg",(245,165,36),"HARGA ASLI",(20,20,20),"Rp18.102",(20,20,20),"Pertalite per liter, Okt 2026",(20,20,20),ic=(20,20,20))
make("/home/claude/deliver/D1_thumbnail_varian_B.jpg",(120,18,24),"SUBSIDI",(255,255,255),"Rp475,3 T",(255,214,0),"Subsidi + kompensasi s.d. 30 Nov 2026",(255,214,0),icon=False)
s=Image.new("RGB",(1280,1080)); 
for i,n in enumerate(["utama","varian_A","varian_B"]): s.paste(Image.open(f"/home/claude/deliver/D1_thumbnail_{n}.jpg").resize((640,360)),((i%2)*640,(i//2)*360))
s.save("/home/claude/out/thumbs.jpg",quality=85)
