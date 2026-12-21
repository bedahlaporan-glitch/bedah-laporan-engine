# Ilustrasi animasi untuk seri "Cara Kerja" (ditempel ke Builder bedah_engine)
import math
from PIL import Image, ImageDraw
BODY=(232,236,240); STRIPE=(214,48,49); WIN=(40,52,70); DARK=(60,68,80); WIRE=(150,158,170)
def _train(d,x,y,L,h,cars=8,pant=True,wire_y=None,col=BODY,amber=(245,165,36)):
    nose=int(h*2.2); cl=(L-2*nose)/max(1,cars-2)
    # body
    d.polygon([(x,y+h),(x+nose,y),(x+L-nose,y),(x+L,y+h)],fill=col)
    d.rectangle([x+nose*0.35,y+h*0.25,x+L-nose*0.35,y+h],fill=col)
    d.rectangle([x+nose*0.3,y+h*0.62,x+L-nose*0.3,y+h*0.72],fill=STRIPE)
    # windows
    d.polygon([(x+nose*0.45,y+h*0.42),(x+nose*0.95,y+h*0.12),(x+nose*1.05,y+h*0.12),(x+nose*1.05,y+h*0.42)],fill=WIN)
    d.polygon([(x+L-nose*0.45,y+h*0.42),(x+L-nose*0.95,y+h*0.12),(x+L-nose*1.05,y+h*0.12),(x+L-nose*1.05,y+h*0.42)],fill=WIN)
    xx=x+nose*1.15
    while xx< x+L-nose*1.2:
        d.rounded_rectangle([xx,y+h*0.22,xx+h*0.38,y+h*0.45],3,fill=WIN); xx+=h*0.55
    for i in range(1,cars):
        cx=x+nose+cl*(i-1) if i>1 else x+nose
        if 1<i<cars: d.line([(x+nose+cl*(i-1),y+h*0.1),(x+nose+cl*(i-1),y+h)],fill=(190,196,204),width=2)
    # bogies
    for i in range(cars):
        bx=x+(L/cars)*(i+0.5)
        for dx in (-h*0.35,h*0.35):
            d.ellipse([bx+dx-h*0.13,y+h-2,bx+dx+h*0.13,y+h+h*0.24],fill=DARK)
    if pant and wire_y is not None:
        px=x+L*0.38; d.line([(px,y),(px+h*0.5,(y+wire_y)/2),(px,wire_y)],fill=amber,width=3)
        d.line([(px-h*0.3,wire_y),(px+h*0.3,wire_y)],fill=amber,width=4)
def scene(kind,w,h,k,t,A,W_,M,R,G):
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    a=int(255*min(1,k/0.4))
    if kind=="train":
        ty=h-40; wy=40; th=int(h*0.22)
        d.line([(0,ty+th*0.5+8),(w,ty+th*0.5+8)],fill=WIRE+(a,),width=4)
        for mx in range(30,w,260):
            d.line([(mx,wy-10),(mx,ty+th*0.5+8)],fill=(80,88,100,a),width=5)
        d.line([(0,wy),(w,wy)],fill=WIRE+(a,),width=2); d.line([(0,wy-14),(w,wy-14)],fill=(100,108,120,a),width=1)
        L=int(w*0.62); sp=w*0.55
        x=((t*sp)%(w+L+200))-L-100
        for i in range(6):
            yy=ty-th*0.6+i*th*0.22; ln=120+40*(i%3)
            d.line([(x-ln-20,yy),(x-20,yy)],fill=(245,165,36,90),width=3)
        _train(d,x,ty-th*0.5,L,th*0.9,wire_y=wy)
    elif kind=="consist":
        n=8; gap=10; cw=(w-gap*(n-1))/n; y=h*0.3; ch=h*0.35
        for i in range(n):
            ki=min(1,max(0,(k*1.6-i*0.1)/0.3))
            if ki<=0: continue
            x=i*(cw+gap); mot=i in (1,2,5,6)
            col=(245,165,36,int(255*ki)) if mot else (120,128,140,int(255*ki))
            d.rounded_rectangle([x,y,x+cw,y+ch],10,fill=(30,36,45,int(255*ki)),outline=col,width=4)
            d.text((x+cw/2,y+ch/2),"M" if mot else "T",font=G("black",56),fill=col,anchor="mm")
            for dx in (0.25,0.75): d.ellipse([x+cw*dx-12,y+ch+4,x+cw*dx+12,y+ch+28],fill=(80,88,100,int(255*ki)))
        d.text((0,h*0.85),"M = gerbong bermotor   T = gerbong tanpa motor   (urutan ilustrasi)",font=G("reg",26),fill=(146,152,162,a))
    elif kind=="power":
        # gardu -> catenary -> pantograf -> kereta
        gy=h*0.62; wy=h*0.18; gx=60
        d.rounded_rectangle([gx-50,gy-70,gx+130,gy+40],12,fill=(30,36,45,a),outline=(245,165,36,a),width=3)
        d.text((gx+40,gy-15),"Gardu\ntraksi",font=G("semi",26),fill=(236,234,229,a),anchor="mm",align="center")
        d.line([(gx+40,gy-70),(gx+40,wy),(w-40,wy)],fill=WIRE+(a,),width=4)
        d.text((w*0.45,wy-30),"Kabel di atas jalur (catenary) · 25 kV AC",font=G("semi",26),fill=(245,165,36,a),anchor="mm")
        L=int(w*0.5); x=w*0.42; th=int(h*0.2)
        d.line([(0+180,gy+th*0.5+10),(w,gy+th*0.5+10)],fill=WIRE+(a,),width=4)
        _train(d,x,gy-th*0.4,L,th*0.9,wire_y=wy)
        # flowing dots
        path=[(gx+40,gy-70),(gx+40,wy),(x+L*0.38,wy),(x+L*0.38,gy-th*0.4)]
        segs=[]; tot=0
        for p,q in zip(path,path[1:]):
            l=math.dist(p,q); segs.append((p,q,l)); tot+=l
        for j in range(9):
            s=((t*260)+j*tot/9)%tot
            for p,q,l in segs:
                if s<=l:
                    fx=p[0]+(q[0]-p[0])*s/l; fy=p[1]+(q[1]-p[1])*s/l
                    d.ellipse([fx-8,fy-8,fx+8,fy+8],fill=(245,165,36,a)); break
                s-=l
    elif kind=="terrain":
        gy=h*0.78
        d.rectangle([0,gy,w,h],fill=(34,40,50,a))
        hx0,hx1=w*0.58,w*0.92
        d.polygon([(hx0-60,gy),(hx0+(hx1-hx0)*0.35,h*0.12),(hx0+(hx1-hx0)*0.7,h*0.25),(hx1+60,gy)],fill=(52,62,56,a))
        ty=h*0.5
        for px in range(40,int(w*0.5),110):
            d.rectangle([px,ty+18,px+22,gy],fill=(90,98,112,a))
        d.rectangle([0,ty+8,w*0.55,ty+20],fill=(120,128,140,a))
        d.line([(w*0.55,ty+14),(w,ty+14)],fill=(120,128,140,a),width=6)
        L=int(w*0.34); th=int(h*0.16); x=((t*w*0.32)%(w+L))-L
        _train(d,x,ty-th*0.95,L,th*0.9,pant=False)
        # tunnel overlay (front part of hill hides train)
        tun=Image.new("RGBA",(w,h),(0,0,0,0)); td=ImageDraw.Draw(tun)
        td.polygon([(hx0,gy),(hx0+(hx1-hx0)*0.35,h*0.18),(hx0+(hx1-hx0)*0.7,h*0.3),(hx1,gy)],fill=(52,62,56,a))
        td.chord([hx0-40,ty-th*1.2,hx0+40,ty+40],90,270,fill=(15,18,22,a))
        im.alpha_composite(tun)
        d=ImageDraw.Draw(im)
        d.text((w*0.25,gy+30),"Jalur layang (viaduk)",font=G("semi",26),fill=(236,234,229,a),anchor="mm")
        d.text((w*0.75,gy+30),"Terowongan",font=G("semi",26),fill=(236,234,229,a),anchor="mm")
    elif kind=="atp":
        ty=h*0.55; th=int(h*0.16); L=int(w*0.28)
        d.line([(0,ty+th*0.5+10),(w,ty+th*0.5+10)],fill=WIRE+(a,),width=4)
        cyc=(t%8)/8
        fx=w*0.62+cyc*w*0.06
        rx=w*0.02+min(cyc/0.55,1)*w*0.22+max(0,cyc-0.55)*w*0.04
        # zones behind front train
        d.rectangle([fx-w*0.12,ty+th*0.5+16,fx,ty+th*0.5+30],fill=(239,83,80,a))
        d.rectangle([fx-w*0.24,ty+th*0.5+16,fx-w*0.12,ty+th*0.5+30],fill=(245,165,36,a))
        d.rectangle([0,ty+th*0.5+16,fx-w*0.24,ty+th*0.5+30],fill=(76,195,120,a))
        _train(d,fx,ty-th*0.4,L,th*0.9,pant=False)
        _train(d,rx-L*0.6,ty-th*0.4,L,th*0.9,pant=False)
        inzone=rx>fx-w*0.24
        d.text((rx-L*0.6+L/2,ty-th*0.9),"ATP: memperlambat / mengerem otomatis" if inzone else "Jarak aman",font=G("semi",26),fill=((239,83,80,a) if inzone else (76,195,120,a)),anchor="mm")
        d.text((w/2,h*0.95),"Ilustrasi prinsip jarak antar-kereta",font=G("reg",22),fill=(146,152,162,a),anchor="mm")
    elif kind in ("rain","wind","object","quake"):
        cx,cy=w/2,h*0.42
        if kind=="rain":
            d.ellipse([cx-90,cy-80,cx+10,cy+10],fill=(120,128,140,a)); d.ellipse([cx-40,cy-100,cx+80,cy+10],fill=(140,148,160,a))
            for i in range(10):
                x=cx-80+i*17; yy=cy+20+((t*160+i*37)%110)
                d.line([(x,yy),(x-6,yy+18)],fill=(79,195,247,a),width=3)
        elif kind=="wind":
            d.line([(cx,cy-60),(cx,cy+90)],fill=(150,158,170,a),width=5)
            ang=t*6
            for j in range(3):
                th_=ang+j*2.094; ex,ey=cx+60*math.cos(th_),cy-60+60*math.sin(th_)
                d.line([(cx,cy-60),(ex,ey)],fill=(236,234,229,a),width=4); d.ellipse([ex-9,ey-9,ex+9,ey+9],fill=(245,165,36,a))
            for i in range(3):
                off=((t*200+i*80)%240)-120; yy=cy-90+i*40
                d.arc([cx+off-60,yy-20,cx+off+60,yy+20],200,340,fill=(146,152,162,a),width=3)
        elif kind=="object":
            d.line([(cx-150,cy+70),(cx+150,cy+70)],fill=WIRE+(a,),width=5)
            d.rectangle([cx+20,cy+30,cx+70,cy+70],fill=(150,150,160,a))
            for i in range(3):
                r=30+((t*90+i*40)%120)
                d.arc([cx-120-r,cy-r,cx-120+r,cy+r],-40,40,fill=(245,165,36,int(a*(1-(r-30)/120))),width=4)
            d.rectangle([cx-140,cy-20,cx-110,cy+20],fill=(30,36,45,a),outline=(245,165,36,a),width=3)
        else:
            for i in range(4):
                y=cy+i*25; ph=t*8+i
                pts=[(x, y+12*math.sin(ph+x/18)*(1 if (t%3)<1.5 else 0.3)) for x in range(int(cx-150),int(cx+150),6)]
                d.line(pts,fill=(239,83,80,a) if i==0 else (146,152,162,a),width=3)
        lab={"rain":"Sensor hujan","wind":"Sensor angin","object":"Sensor benda asing","quake":"Deteksi gempa"}[kind]
        d.text((cx,h*0.9),lab,font=G("semi",30),fill=(236,234,229,a),anchor="mm")
    elif kind=="occ":
        bx,by=w*0.5,h*0.45
        d.rounded_rectangle([bx-150,by-70,bx+150,by+70],16,fill=(30,36,45,a),outline=(245,165,36,a),width=4)
        d.text((bx,by),"OCC\nPusat Kendali Operasi",font=G("semi",28),fill=(236,234,229,a),anchor="mm",align="center")
        srcs=[(w*0.08,h*0.15,"Hujan"),(w*0.08,h*0.45,"Angin"),(w*0.08,h*0.75,"Benda asing"),(w*0.92,h*0.45,"Kereta")]
        for i,(sx,sy,lb) in enumerate(srcs):
            d.rounded_rectangle([sx-90,sy-30,sx+90,sy+30],10,fill=(22,27,34,a),outline=(120,128,140,a),width=2)
            d.text((sx,sy),lb,font=G("semi",24),fill=(236,234,229,a),anchor="mm")
            tx=bx-150 if i<3 else bx+150
            d.line([(sx+(90 if i<3 else -90),sy),(tx,by)],fill=(80,88,100,a),width=2)
            ph=((t*0.7+i*0.25)%1)
            if i==3: ph=1-ph
            px=sx+(90 if i<3 else -90)+((tx-(sx+(90 if i<3 else -90)))*ph); py=sy+(by-sy)*ph
            d.ellipse([px-8,py-8,px+8,py+8],fill=(245,165,36,a))
    elif kind=="speed":
        cx,cy,r=w/2,h*0.62,min(w,h)*0.5
        d.arc([cx-r,cy-r,cx+r,cy+r],180,360,fill=(44,51,62,a),width=26)
        v=350*min(1,k/0.8) if t<99 else 350
        ang=180+180*v/420
        d.arc([cx-r,cy-r,cx+r,cy+r],180,ang,fill=(245,165,36,a),width=26)
        for mk,lb in ((350,"350"),(420,"420")):
            an=math.radians(180+180*mk/420); d.text((cx+(r+40)*math.cos(an),cy+(r+40)*math.sin(an)),lb,font=G("bold",28),fill=(146,152,162,a),anchor="mm")
        d.text((cx,cy-40),f"{int(v)}",font=G("black",110),fill=(236,234,229,a),anchor="mm")
        d.text((cx,cy+30),"km/jam",font=G("semi",30),fill=(146,152,162,a),anchor="mm")
    return im

# ---- v3 (17 Des 2026): kind "grid" (pembangkit->transmisi->gardu->rumah) & "money" (arus kas masuk/keluar) ----
_scene_v2 = scene
def scene(kind,w,h,k,t,A,W_,M,R,G):
    if kind not in ("grid","money"): return _scene_v2(kind,w,h,k,t,A,W_,M,R,G)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    a=int(255*min(1,k/0.4))
    box=(30,36,45,max(a,1)) if False else (30,36,45,a); ol=(245,165,36,a); tx=(236,234,229,a); mu=(146,152,162,a)
    if kind=="grid":
        labs=["Pembangkit","Transmisi","Gardu induk","Distribusi","Pelanggan"]
        n=len(labs); y=h*0.5; bw=min(220,w/(n*1.35)); xs=[w*(i+0.5)/n for i in range(n)]
        for i in range(n-1):
            d.line([(xs[i]+bw/2,y),(xs[i+1]-bw/2,y)],fill=(80,88,100,a),width=4)
        L=xs[-1]-xs[0]
        for j in range(12):
            s=((t*220)+j*L/12)%L; px=xs[0]+s
            d.ellipse([px-7,y-7,px+7,y+7],fill=(245,165,36,a))
        for i,(x,lb) in enumerate(zip(xs,labs)):
            d.rounded_rectangle([x-bw/2,y-60,x+bw/2,y+60],14,fill=box,outline=ol,width=3)
            d.text((x,y),lb,font=G("semi",26),fill=tx,anchor="mm")
        d.text((w/2,y+110),"ilustrasi",font=G("semi",24),fill=mu,anchor="mm")
    else:
        bx,by=w/2,h*0.5
        d.rounded_rectangle([bx-140,by-70,bx+140,by+70],16,fill=box,outline=ol,width=4)
        d.text((bx,by),"Kas perusahaan",font=G("semi",28),fill=tx,anchor="mm")
        for side,lb,col in ((-1,"Kas masuk",(76,195,120,a)),(1,"Kas keluar",(239,83,80,a))):
            x0=bx+side*(w*0.42); x1=bx+side*140
            d.line([(x0,by),(x1,by)],fill=(80,88,100,a),width=3)
            d.text((x0,by-50),lb,font=G("semi",26),fill=tx,anchor="mm")
            for j in range(6):
                ph=((t*0.6)+j/6)%1
                px=x0+(x1-x0)*ph if side<0 else x1+(x0-x1)*ph
                d.ellipse([px-8,by-8,px+8,by+8],fill=col)
        d.text((w/2,by+120),"ilustrasi",font=G("semi",24),fill=mu,anchor="mm")
    return im

# ---- v4 (20 Des 2026): kind "subsidi" (APBN -> Pertamina / PLN, aliran dana) & "pump" (SPBU, tetes BBM) ----
_scene_v3 = scene
def scene(kind,w,h,k,t,A,W_,M,R,G):
    if kind not in ("subsidi","pump"): return _scene_v3(kind,w,h,k,t,A,W_,M,R,G)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    a=int(255*min(1,k/0.4))
    box=(30,36,45,a); ol=(245,165,36,a); tx=(236,234,229,a); mu=(146,152,162,a)
    if kind=="subsidi":
        sx,sy=w*0.2,h*0.5
        d.rounded_rectangle([sx-150,sy-70,sx+150,sy+70],16,fill=box,outline=ol,width=4)
        d.text((sx,sy),"APBN",font=G("black",48),fill=tx,anchor="mm")
        for lb,ty in (("Pertamina",h*0.24),("PLN",h*0.76)):
            tx0=w*0.8
            d.rounded_rectangle([tx0-150,ty-55,tx0+150,ty+55],14,fill=box,outline=(80,88,100,a),width=3)
            d.text((tx0,ty),lb,font=G("semi",34),fill=tx,anchor="mm")
            p0=(sx+150,sy); p1=(tx0-150,ty)
            d.line([p0,p1],fill=(80,88,100,a),width=3)
            for j in range(7):
                ph=((t*0.45)+j/7)%1
                px=p0[0]+(p1[0]-p0[0])*ph; py=p0[1]+(p1[1]-p0[1])*ph
                d.ellipse([px-8,py-8,px+8,py+8],fill=(245,165,36,a))
        d.text((w/2,h-24),"ilustrasi aliran dana",font=G("semi",24),fill=mu,anchor="mm")
    else:
        px,py=w*0.38,h*0.52
        d.rounded_rectangle([px-90,py-140,px+90,py+150],18,fill=box,outline=ol,width=4)
        d.rounded_rectangle([px-60,py-110,px+60,py-40],8,fill=(11,14,19,a),outline=(80,88,100,a),width=2)
        d.text((px,py-75),"BBM",font=G("bold",30),fill=(245,165,36,a),anchor="mm")
        d.line([(px+90,py-60),(px+170,py-60),(px+170,py+20)],fill=(150,158,170,a),width=8)
        d.polygon([(px+155,py+20),(px+185,py+20),(px+178,py+50),(px+162,py+50)],fill=(150,158,170,a))
        tk=(px+120,py+110,px+320,py+150)
        d.rounded_rectangle(tk,10,fill=(30,36,45,a),outline=(80,88,100,a),width=3)
        for j in range(5):
            ph=((t*1.2)+j/5)%1; yy=py+55+ph*50
            d.ellipse([px+164,yy-6,px+176,yy+6],fill=(245,165,36,int(a*(1-ph*0.6))))
        d.text((w*0.72,py-60),"ilustrasi",font=G("semi",24),fill=mu,anchor="mm")
    return im

# ---- v5 (21 Des 2026): kind "hydro" (penampang PLTA), "turbine" (turbin+generator), "cascade" (kaskade Citarum),
#      "peak" (kurva beban kualitatif), "pumped" (pumped storage), "floatpv" (PLTS terapung) ----
_scene_v4 = scene
def _water(a): return (64,140,200,a)
def _drop(d,x,y,r,col): d.ellipse([x-r,y-r,x+r,y+r],fill=col)
def _path_pt(pts,u):
    seg=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]; L=sum(seg); s=(u%1)*L
    for i,sl in enumerate(seg):
        if s<=sl:
            f=s/sl if sl else 0; return (pts[i][0]+(pts[i+1][0]-pts[i][0])*f, pts[i][1]+(pts[i+1][1]-pts[i][1])*f)
        s-=sl
    return pts[-1]
def _runner(d,cx,cy,r,ang,a,col=(245,165,36)):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(80,88,100,a),width=4)
    for i in range(8):
        an=ang+i*math.pi/4
        p1=(cx+r*0.25*math.cos(an),cy+r*0.25*math.sin(an))
        p2=(cx+r*0.92*math.cos(an+0.5),cy+r*0.92*math.sin(an+0.5))
        pm=(cx+r*0.7*math.cos(an+0.15),cy+r*0.7*math.sin(an+0.15))
        d.line([p1,pm,p2],fill=col+(a,),width=max(3,int(r*0.08)))
    d.ellipse([cx-r*0.22,cy-r*0.22,cx+r*0.22,cy+r*0.22],fill=(30,36,45,a),outline=col+(a,),width=3)
def scene(kind,w,h,k,t,A,W_,M,R,G):
    if kind not in ("hydro","turbine","cascade","peak","pumped","floatpv"): return _scene_v4(kind,w,h,k,t,A,W_,M,R,G)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    a=int(255*min(1,k/0.4))
    box=(30,36,45,a); ol=(245,165,36,a); tx=(236,234,229,a); mu=(146,152,162,a); gr=(80,88,100,a)
    fs=G("semi",max(20,int(min(w,1700)/62))); fsm=G("semi",22)
    if kind=="hydro":
        gy=h*0.42  # permukaan tanah
        # tanah
        d.rectangle([0,gy,w,h],fill=(24,28,35,a)); d.line([(0,gy),(w,gy)],fill=gr,width=3)
        # waduk
        dx=w*0.30
        wl=gy-h*0.28+math.sin(t*1.6)*3
        d.polygon([(0,wl),(dx,wl),(dx,gy+h*0.08),(0,gy+h*0.08)],fill=_water(a))
        for i in range(5):
            xx=(i*w*0.07+t*30)%(dx-30); d.arc([xx,wl-6,xx+40,wl+6],0,180,fill=(150,200,235,a),width=2)
        d.text((dx*0.45,wl+h*0.12),"Waduk",font=fs,fill=tx,anchor="mm")
        # bendungan
        d.polygon([(dx,gy-h*0.33),(dx+w*0.035,gy-h*0.33),(dx+w*0.11,gy+h*0.08),(dx,gy+h*0.08)],fill=(110,116,126,a))
        d.text((dx+w*0.06,gy-h*0.38),"Bendungan",font=fs,fill=tx,anchor="mm")
        # pipa pesat ke rumah pembangkit bawah tanah
        ph=(w*0.62,h*0.80)
        pts=[(dx-10,gy+h*0.02),(dx+w*0.14,gy+h*0.10),(ph[0]-w*0.07,ph[1])]
        d.line(pts,fill=(150,158,170,a),width=max(10,int(h*0.04)),joint="curve")
        d.text((dx+w*0.19,gy+h*0.12),"Pipa pesat",font=fs,fill=tx,anchor="lm")
        # rumah pembangkit
        bw,bh=w*0.16,h*0.30
        d.rounded_rectangle([ph[0]-bw/2,ph[1]-bh*0.75,ph[0]+bw/2,ph[1]+bh*0.25],12,fill=box,outline=ol,width=3)
        _runner(d,ph[0],ph[1],h*0.075,t*5,a)
        d.rectangle([ph[0]-4,ph[1]-bh*0.55,ph[0]+4,ph[1]-h*0.075],fill=(150,158,170,a))
        d.rounded_rectangle([ph[0]-w*0.04,ph[1]-bh*0.72,ph[0]+w*0.04,ph[1]-bh*0.52],6,fill=(60,68,80,a),outline=ol,width=2)
        d.text((ph[0]+bw/2+12,ph[1]-bh*0.62),"Generator",font=fs,fill=tx,anchor="lm")
        d.text((ph[0]-bw/2-12,ph[1]),"Turbin",font=fs,fill=tx,anchor="rm")
        d.text((ph[0],ph[1]+bh*0.25+22),"Rumah pembangkit (bawah tanah)",font=fsm,fill=mu,anchor="mm")
        # saluran buang
        out=[(ph[0]+bw/2,ph[1]+h*0.03),(w*0.98,ph[1]+h*0.03)]
        d.line(out,fill=_water(a),width=max(8,int(h*0.03)))
        d.text((w*0.92,ph[1]+h*0.03-26),"Saluran buang",font=fsm,fill=mu,anchor="mm")
        for j in range(10):
            x,y=_path_pt(pts,t*0.35+j/10); _drop(d,x,y,6,(150,200,235,a))
        for j in range(6):
            x,y=_path_pt(out,t*0.5+j/6); _drop(d,x,y,5,(150,200,235,a))
        # kabel listrik ke atas
        lx=ph[0]; d.line([(lx,ph[1]-bh*0.72),(lx,gy-h*0.25),(w*0.97,gy-h*0.25)],fill=gr,width=3)
        for j in range(6):
            x,y=_path_pt([(lx,ph[1]-bh*0.72),(lx,gy-h*0.25),(w*0.97,gy-h*0.25)],t*0.6+j/6); _drop(d,x,y,6,ol)
        d.text((w*0.86,gy-h*0.25-26),"Ke jaringan",font=fsm,fill=tx,anchor="mm")
        d.text((w*0.06,h-18),"ilustrasi",font=fsm,fill=mu,anchor="lm")
    elif kind=="turbine":
        cy=h*0.52; tx0=w*0.22; gx=w*0.52; r=min(h*0.30,w*0.13)
        # air masuk
        for j in range(7):
            ph_=((t*0.8)+j/7)%1; x=tx0-r*2.2+ph_*r*1.4
            d.line([(x,cy-r*0.9),(x+30,cy-r*0.9)],fill=_water(a),width=6)
        d.text((max(tx0-r*1.6,90),cy-r*1.25),"Air bertekanan" if w>1200 else "Air",font=fsm,fill=tx,anchor="mm")
        _runner(d,tx0,cy,r,t*4,a,(150,200,235))
        d.text((tx0,cy+r+30),"Turbin berputar" if w>1200 else "Turbin",font=fs,fill=tx,anchor="mm")
        d.line([(tx0+r,cy),(gx-r*1.05,cy)],fill=(150,158,170,a),width=12)
        d.text(((tx0+gx)/2,cy-r*0.55),"Poros",font=fsm,fill=mu,anchor="mm")
        # generator: stator + rotor magnet
        d.ellipse([gx-r*1.05,cy-r*1.05,gx+r*1.05,cy+r*1.05],outline=ol,width=5)
        for i in range(12):
            an=i*math.pi/6; d.rectangle([gx+r*0.92*math.cos(an)-7,cy+r*0.92*math.sin(an)-7,gx+r*0.92*math.cos(an)+7,cy+r*0.92*math.sin(an)+7],fill=(184,115,51,a))
        ang=t*4
        for i in range(4):
            an=ang+i*math.pi/2; col=(214,48,49,a) if i%2==0 else (64,140,200,a)
            d.pieslice([gx-r*0.7,cy-r*0.7,gx+r*0.7,cy+r*0.7],math.degrees(an)-35,math.degrees(an)+35,fill=col)
            d.text((gx+r*0.45*math.cos(an),cy+r*0.45*math.sin(an)),"N" if i%2==0 else "S",font=G("bold",24),fill=tx,anchor="mm")
        d.text((gx,cy+r+30),"Generator: magnet berputar di dalam kumparan" if w>1200 else "Generator",font=fsm,fill=tx,anchor="mm")
        # gelombang listrik
        x0=gx+r*1.4; x1=w*0.97; pts=[]
        for i in range(80):
            x=x0+(x1-x0)*i/79; pts.append((x,cy+math.sin(i/79*4*math.pi-t*6)*r*0.45))
        d.line(pts,fill=ol,width=4)
        d.text(((x0+x1)/2,cy-r*0.85),"Arus listrik bolak-balik" if w>1200 else "Arus listrik",font=fsm,fill=tx,anchor="mm")
        d.text((w*0.03,h-18),"ilustrasi",font=fsm,fill=mu,anchor="lm")
    elif kind=="cascade":
        names=[("Saguling","hulu"),("Cirata","tengah"),("Jatiluhur","hilir")]
        n=3; steps=[]
        for i in range(n):
            x0=w*(0.04+i*0.32); x1=x0+w*0.26; y=h*(0.30+i*0.20)
            steps.append((x0,x1,y))
            d.polygon([(x0,y),(x1,y),(x1,h),(x0,h)],fill=(24,28,35,a))
            d.rectangle([x0,y-h*0.08+math.sin(t*1.5+i)*2,x1-w*0.03,y],fill=_water(a))
            d.polygon([(x1-w*0.03,y-h*0.12),(x1,y-h*0.12),(x1+w*0.03,y),(x1-w*0.03,y)],fill=(110,116,126,a))
            d.text(((x0+x1)/2-w*0.015,y-h*0.08-34),names[i][0],font=G("bold",max(26,int(w/48))),fill=tx,anchor="mm")
            d.text(((x0+x1)/2-w*0.015,y+30),names[i][1],font=fsm,fill=mu,anchor="mm")
        for i in range(n-1):
            x0,x1,y=steps[i]; nx,_,ny=steps[i+1]
            p=[(x1+w*0.03,y),(nx+w*0.01,ny-h*0.08)]
            d.line(p,fill=_water(a),width=6)
            for j in range(5):
                x,yy=_path_pt(p,t*0.6+j/5); _drop(d,x,yy,6,(150,200,235,a))
        d.text((w*0.5,h*0.10),"Sungai Citarum mengalir dari hulu ke hilir",font=fs,fill=tx,anchor="mm")
        d.text((w*0.97,h-18),"ilustrasi, bukan skala",font=fsm,fill=mu,anchor="rm")
    elif kind=="peak":
        x0,x1=w*0.08,w*0.95; y0,y1=h*0.85,h*0.15
        d.line([(x0,y0),(x1,y0)],fill=gr,width=3); d.line([(x0,y0),(x0,y1)],fill=gr,width=3)
        for lb,f in (("Pagi",0.25),("Siang",0.5),("Malam",0.8)):
            d.text((x0+(x1-x0)*f,y0+26),lb,font=fsm,fill=mu,anchor="mm")
        d.text((x0-10,y1),"Kebutuhan listrik",font=fsm,fill=mu,anchor="lm")
        def f_(u): return 0.38+0.14*math.exp(-((u-0.45)/0.14)**2)+0.42*math.exp(-((u-0.79)/0.07)**2)
        pts=[(x0+(x1-x0)*i/120,y0-(y0-y1)*f_(i/120)*0.95) for i in range(121)]
        base=y0-(y0-y1)*0.62
        poly=[(x,min(y,base)) for x,y in pts]
        d.polygon(poly+[(x1,base),(x0,base)],fill=(245,165,36,int(a*0.28)))
        d.line([(x0,base),(x1,base)],fill=(146,152,162,a),width=2)
        d.text((x0+(x1-x0)*0.14,base-18),"beban dasar",font=fsm,fill=mu,anchor="lm")
        d.line(pts,fill=tx,width=4)
        u=(t*0.12)%1; cx,cy_=pts[int(u*120)]
        d.line([(cx,y0),(cx,y1)],fill=(80,88,100,a),width=2); _drop(d,cx,cy_,9,ol)
        on=cy_<base
        bx,by=x0+(x1-x0)*0.60,y1+10
        d.rounded_rectangle([bx-130,by-30,bx+130,by+30],12,fill=box,outline=ol if on else gr,width=3)
        d.text((bx,by),"PLTA masuk" if on else "PLTA siaga",font=fs,fill=ol if on else mu,anchor="mm")
        d.text((x1,h-14),"ilustrasi, bukan data",font=fsm,fill=mu,anchor="rm")
    elif kind=="pumped":
        up=(w*0.70,h*0.22); lo=(w*0.22,h*0.78)
        for (cx,cy_),lb in ((up,"Waduk atas"),(lo,"Waduk bawah")):
            d.rounded_rectangle([cx-w*0.14,cy_-h*0.09,cx+w*0.14,cy_+h*0.09],14,fill=_water(a))
            d.text((cx,cy_-h*0.09-24),lb,font=fs,fill=tx,anchor="mm")
        p=[(lo[0]+w*0.14,lo[1]),(w*0.48,lo[1]),(w*0.48,up[1]),(up[0]-w*0.14,up[1])]
        d.line(p,fill=(150,158,170,a),width=14)
        mode=int((t/4.0)%2)
        mx,my=w*0.48,h*0.5
        d.rounded_rectangle([mx-80,my-40,mx+80,my+40],12,fill=box,outline=ol,width=3)
        _runner(d,mx,my,30,t*(6 if mode else -6),a)
        for j in range(8):
            u=t*0.35+j/8; x,y=_path_pt(p if mode==0 else p[::-1],u)
            _drop(d,x,y,7,ol if mode==0 else (150,200,235,a))
        lb=("Listrik berlebih: air DIPOMPA ke atas" if mode==0 else "Kebutuhan naik: air TURUN, listrik dibangkitkan")
        d.text((w*0.5,h-26),lb,font=fs,fill=ol if mode==0 else tx,anchor="mm")
        d.text((w*0.97,h*0.5),"ilustrasi",font=fsm,fill=mu,anchor="rm")
    else:  # floatpv
        wy=h*0.55
        d.rectangle([0,wy,w,h],fill=(40,90,135,a))
        sx,sy=w*0.85,h*0.16; d.ellipse([sx-38,sy-38,sx+38,sy+38],fill=ol)
        for i in range(10):
            an=t*0.6+i*math.pi/5; d.line([(sx+50*math.cos(an),sy+50*math.sin(an)),(sx+72*math.cos(an),sy+72*math.sin(an))],fill=ol,width=4)
        for row in range(3):
            for c in range(9):
                x=w*0.05+c*w*0.075+row*w*0.03; y=wy+h*0.06+row*h*0.12+math.sin(t*1.8+c*0.7+row)*4
                d.polygon([(x,y),(x+w*0.06,y),(x+w*0.05,y-h*0.06),(x-w*0.01,y-h*0.06)],fill=(40,60,95,a),outline=(150,158,170,a))
        for j in range(6):
            u=((t*0.25)+j/6)%1; x=w*0.45+(w*0.70-110-w*0.45)*u; y=wy-h*0.02-(h*0.23)*u
            _drop(d,x,y,5,(245,200,90,a))
        d.rounded_rectangle([w*0.70-110,wy-h*0.32,w*0.70+60,wy-h*0.18],10,fill=box,outline=gr,width=2)
        d.text((w*0.70-25,wy-h*0.25),"Jaringan 150 kV",font=fsm,fill=tx,anchor="mm")
        d.text((w*0.03,h-18),"ilustrasi",font=fsm,fill=(220,226,232,a),anchor="lm")
    return im
