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

# ---- v5 (22 Des 2026): seri Sejarah — Tambora 1815 ----
# kind: volcano, collapse, stratos, globe, frost, ashfall, storm, draisine
import random as _rnd
_scene_v5prev = scene
_BG5 = {}
def _vgrad(w,h,top,bot):
    k=("g",w,h,top,bot)
    if k not in _BG5:
        im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im)
        for y in range(h):
            u=y/max(1,h-1); d.line([(0,y),(w,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*u) for i in range(3))+(255,))
        _BG5[k]=im
    return _BG5[k].copy()
def _glow(im,cx,cy,r,col,steps=40,amax=120):
    ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for i in range(steps,0,-1):
        rr=r*i/steps; a=int(amax*(1-i/steps)**1.6/ (steps/14) +3)
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=col+(a,))
    im.alpha_composite(ov)
def _fade(im,a):
    if a>=255: return im
    al=im.getchannel("A").point(lambda v:v*a//255); im.putalpha(al); return im
def _tag(d,w,h,G,txt="ilustrasi",side="r"):
    d.text((w-16 if side=="r" else 16,h-14),txt,font=G("semi",22),fill=(220,226,232,200),anchor="rm" if side=="r" else "lm")
def _mtn(w,h,peak_h,gy,crater=0.0):
    cx=w*0.5; base=w*0.42; top=gy-peak_h; cw=w*0.05+crater*w*0.06
    return [(cx-base,gy),(cx-base*0.55,gy-peak_h*0.35),(cx-cw*1.6,top+peak_h*0.06),(cx-cw,top),
            (cx-cw*0.4,top+crater*peak_h*0.10),(cx+cw*0.4,top+crater*peak_h*0.10),(cx+cw,top),
            (cx+cw*1.7,top+peak_h*0.07),(cx+base*0.6,gy-peak_h*0.30),(cx+base,gy)]

def scene(kind,w,h,k,t,A,W_,M,R,G):
    if kind not in ("volcano","collapse","stratos","globe","frost","ashfall","storm","draisine"):
        return _scene_v5prev(kind,w,h,k,t,A,W_,M,R,G)
    a=int(255*min(1,k/0.4)); rnd=_rnd.Random(7)
    if kind=="volcano":
        im=_vgrad(w,h,(10,12,28),(70,30,30)); d=ImageDraw.Draw(im)
        for i in range(90):
            x=rnd.random()*w; y=rnd.random()*h*0.45; tw=0.5+0.5*math.sin(t*2+i)
            d.point((x,y),fill=(255,255,255,int(140*tw)))
        gy=h*0.82; ph=h*0.36; cx=w*0.5; top=gy-ph
        # kolom letusan: partikel abu membesar dan naik
        grow=min(1,t/6.0)
        ov=Image.new("RGBA",(w,h),(0,0,0,0)); od=ImageDraw.Draw(ov)
        for i in range(160):
            s=rnd.random(); ph_=(t*0.18+s)%1.0
            yy=top-ph_*(top-20)*grow; spread=20+ph_*w*0.22*grow
            xx=cx+(rnd.random()-0.5)*spread*2+math.sin(t*0.7+i)*12
            r=18+ph_*70*grow*(0.6+rnd.random()*0.6)
            g=int(70+60*rnd.random()); al=int(150*(1-ph_)**0.8)
            od.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(g,g-8,g-14,al))
        im.alpha_composite(ov)
        # cahaya lava di kawah
        _glow(im,cx,top+6,140+20*math.sin(t*5),(255,110,20),amax=170)
        d=ImageDraw.Draw(im)
        # petir di dalam awan
        if int(t*3)%5==0 and grow>0.5:
            lx=cx+math.sin(t*7)*w*0.12; ly=top-h*0.35
            pts=[(lx,ly)]
            for j in range(6): pts.append((pts[-1][0]+rnd.uniform(-30,30),pts[-1][1]+h*0.04))
            d.line(pts,fill=(200,220,255,230),width=4)
        # bom lava melengkung
        for i in range(14):
            u=((t*0.6)+i/14)%1; vx=(rnd.random()-0.5)*w*0.5; vy=h*0.55*(0.6+rnd.random()*0.5)
            x=cx+vx*u; y=top-vy*u+h*0.9*u*u
            if y<gy: d.ellipse([x-6,y-6,x+6,y+6],fill=(255,150+int(80*(1-u)),40,230))
        # gunung + lereng lava
        d.polygon(_mtn(w,h,ph,gy),fill=(22,18,20,255))
        for j,off in enumerate((-0.07,0.05,0.12)):
            sx=cx+w*off*0.3; fl=min(1,max(0,(t-1.5-j*0.8)/4))
            if fl>0:
                ey=top+ph*0.15+ph*0.75*fl
                d.line([(sx,top+10),(sx+w*off*0.8,(top+ey)/2),(sx+w*off*1.6,ey)],fill=(255,90,20,220),width=7)
        # laut + pantulan
        d.rectangle([0,gy,w,h],fill=(14,20,34,255))
        ov2=Image.new("RGBA",(w,h),(0,0,0,0)); o2=ImageDraw.Draw(ov2)
        for i in range(22):
            y=gy+8+i*((h-gy)/22); ww=w*(0.03+0.12*rnd.random())*(1+0.15*math.sin(t*2+i))
            o2.line([(cx-ww,y),(cx+ww,y)],fill=(255,120,40,int(90*(1-i/22))),width=2)
        im.alpha_composite(ov2); d=ImageDraw.Draw(im)
        d.text((24,30),"Tambora, Sumbawa · April 1815",font=G("semi",max(24,int(w/60))),fill=(236,234,229,230),anchor="lm")
        _tag(d,w,h,G); return _fade(im,a)
    if kind=="collapse":
        im=_vgrad(w,h,(16,20,30),(30,36,48)); d=ImageDraw.Draw(im)
        gy=h*0.88; H1=h*0.72; H2=H1*2851/4300; cx=w*0.5
        u=min(1,max(0,(t-1.2)/3.5)); ph=H1+(H2-H1)*u
        d.polygon(_mtn(w,h,H1,gy),outline=(245,165,36,150),fill=None) if False else None
        old=_mtn(w,h,H1,gy)
        for i in range(len(old)-1):
            if i%1==0: d.line([old[i],old[i+1]],fill=(146,152,162,160),width=2)
        d.polygon(_mtn(w,h,ph,gy,crater=u),fill=(58,48,44,255))
        d.rectangle([0,gy,w,h],fill=(24,28,35,255))
        x0=w*0.12
        for val,hh,col in ((4300,H1,(146,152,162)),(2851,H2,(245,165,36))):
            y=gy-hh; d.line([(x0,y),(w*0.88,y)],fill=col+(200,),width=2)
            d.text((x0-10,y),f"± {val:,} m".replace(",","."),font=G("bold",max(26,int(w/50))),fill=col+(255,),anchor="rm")
        if u>0.6:
            _glow(im,cx,gy-ph+H1*0.04,90,(255,110,20),amax=90); d=ImageDraw.Draw(im)
        d.text((w*0.88,gy-H1-18),"sebelum 1815",font=G("semi",24),fill=(146,152,162,255),anchor="rb")
        d.text((w*0.88,gy-H2-18),"sesudah letusan",font=G("semi",24),fill=(245,165,36,255),anchor="rb")
        _tag(d,w,h,G,"ilustrasi, skala tinggi sesuai sumber"); return _fade(im,a)
    if kind=="stratos":
        im=_vgrad(w,h,(8,10,22),(40,70,110)); d=ImageDraw.Draw(im)
        gy=h*0.9; sy=h*0.42
        d.rectangle([0,sy-2,w,sy+2],fill=(120,140,170,120))
        d.text((24,sy-14),"STRATOSFER",font=G("bold",26),fill=(170,190,220,255),anchor="lb")
        d.text((24,sy+14),"troposfer",font=G("semi",22),fill=(170,190,220,200),anchor="lt")
        d.polygon([(w*0.12,gy),(w*0.2,gy-h*0.08),(w*0.24,gy),],fill=(30,26,26,255))
        d.rectangle([0,gy,w,h],fill=(20,24,30,255))
        cx=w*0.2; grow=min(1,t/4)
        for i in range(80):
            s=rnd.random(); u=(t*0.2+s)%1*grow
            y=gy-h*0.08-u*(gy-h*0.08-h*0.18); x=cx+math.sin(i+t)*20+u*60
            r=10+u*30; g=int(90+50*rnd.random())
            d.ellipse([x-r,y-r,x+r,y+r],fill=(g,g,g,int(170*(1-u*0.7))))
        # sabuk aerosol menyebar ke kanan
        sp=min(1,max(0,(t-2)/6))
        for i in range(260):
            x=cx+rnd.random()*(w*0.78)*sp; y=h*0.18+rnd.random()*h*0.16+math.sin(t+x/80)*6
            d.ellipse([x-3,y-3,x+3,y+3],fill=(250,215,110,int(200*rnd.random()+40)))
        d.text((cx+30,h*0.12),"SO₂ → tetesan asam sulfat",font=G("semi",max(24,int(w/62))),fill=(250,215,110,255),anchor="lm")
        # sinar matahari dipantulkan
        for j in range(5):
            x=w*0.55+j*w*0.08; y2=h*0.18+((t*120+j*40)%60)
            d.line([(x+w*0.05,0),(x,h*0.2)],fill=(255,235,150,170),width=3)
            d.line([(x,h*0.2),(x+w*0.05,h*0.02)],fill=(255,180,90,110),width=2)
        _tag(d,w,h,G); return _fade(im,a)
    if kind=="globe":
        im=_vgrad(w,h,(6,8,16),(14,18,30)); d=ImageDraw.Draw(im)
        for i in range(120):
            d.point((rnd.random()*w,rnd.random()*h),fill=(255,255,255,int(90+90*rnd.random())))
        R=min(w,h)*0.40; cx,cy=w*0.5,h*0.5
        _glow(im,cx,cy,R*1.25,(60,120,220),amax=60); d=ImageDraw.Draw(im)
        d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(22,60,110,255))
        rot=t*0.35
        # benua sederhana (bercak) berputar
        for i in range(26):
            lon=rnd.random()*6.28; lat=(rnd.random()-0.5)*2.4
            x3=math.cos(lat)*math.sin(lon+rot); z=math.cos(lat)*math.cos(lon+rot)
            if z>0:
                px=cx+R*x3; py=cy-R*math.sin(lat); rr=R*(0.05+0.1*rnd.random())*(0.4+0.6*z)
                d.ellipse([px-rr,py-rr*0.7,px+rr,py+rr*0.7],fill=(40,110,70,int(200*z+40)))
        for lat in (-60,-30,0,30,60):
            yy=cy-R*math.sin(math.radians(lat)); rx=R*math.cos(math.radians(lat))
            d.arc([cx-rx,yy-rx*0.12,cx+rx,yy+rx*0.12],0,180,fill=(120,170,230,90),width=1)
        # tabir aerosol: mula-mula sabuk khatulistiwa (2 minggu), lalu ke kedua belahan (>2 bulan)
        phase=min(1,max(0,(t-1)/7))
        ov=Image.new("RGBA",(w,h),(0,0,0,0)); od=ImageDraw.Draw(ov)
        band=0.12+0.88*phase
        for i in range(500):
            lat=(rnd.random()-0.5)*math.pi*band; lon=rnd.random()*6.28
            x3=math.cos(lat)*math.sin(lon+rot*1.3); z=math.cos(lat)*math.cos(lon+rot*1.3)
            if z>-0.1:
                px=cx+R*1.02*x3; py=cy-R*1.02*math.sin(lat)
                od.ellipse([px-4,py-4,px+4,py+4],fill=(235,200,120,int(70+90*max(0,z))))
        im.alpha_composite(ov); d=ImageDraw.Draw(im)
        # terminator bayangan
        sh=Image.new("RGBA",(w,h),(0,0,0,0)); sd=ImageDraw.Draw(sh)
        sd.ellipse([cx-R*0.55,cy-R,cx+R*1.45,cy+R],fill=(0,0,0,110))
        m=Image.new("L",(w,h),0); ImageDraw.Draw(m).ellipse([cx-R,cy-R,cx+R,cy+R],fill=255)
        sh.putalpha(Image.composite(sh.getchannel("A"),Image.new("L",(w,h),0),m)); im.alpha_composite(sh); d=ImageDraw.Draw(im)
        lab="± 2 minggu: sabuk khatulistiwa" if phase<0.35 else "> 2 bulan: kedua belahan bumi"
        d.text((cx,h-30),lab,font=G("semi",max(24,int(w/60))),fill=(235,200,120,255),anchor="mm")
        _tag(d,w,h,G,"ilustrasi","l"); return _fade(im,a)
    if kind=="frost":
        im=_vgrad(w,h,(70,84,100),(150,160,168)); d=ImageDraw.Draw(im)
        sx,sy=w*0.78,h*0.2
        _glow(im,sx,sy,90,(255,230,170),amax=60); d=ImageDraw.Draw(im)
        d.ellipse([sx-34,sy-34,sx+34,sy+34],fill=(240,225,190,160))
        for i in range(6):  # kabut
            y=h*0.12+i*30; x=((t*20+i*170)%(w+400))-200
            d.ellipse([x-220,y-30,x+220,y+30],fill=(190,196,204,60))
        gy=h*0.72
        d.rectangle([0,gy,w,h],fill=(96,86,58,255))
        for i in range(70):  # tangkai gandum layu, tertimbun salju
            x=(i+0.5)*w/70; sway=math.sin(t*1.5+i*0.4)*8; hh=h*0.16*(0.7+0.3*rnd.random())
            tip=(x+sway+hh*0.25,gy-hh*0.85)
            d.line([(x,gy),tip],fill=(150,130,70,255),width=3)
            d.ellipse([tip[0]-5,tip[1]-12,tip[0]+5,tip[1]+6],fill=(170,140,70,255))
            d.ellipse([tip[0]-6,tip[1]-14,tip[0]+6,tip[1]-6],fill=(240,244,248,230))
        snow=min(1,t/6); d.rectangle([0,gy+h*0.06-snow*h*0.02,w,h],fill=(236,240,244,int(150*snow)))
        for i in range(220):
            x=(rnd.random()*w+math.sin(t+i)*20)%w; y=(rnd.random()*h+t*70*(0.5+rnd.random()))%h
            r=2+rnd.random()*3; d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,220))
        # termometer turun
        tx,ty0,ty1=w*0.08,h*0.12,h*0.6; lvl=0.75-0.4*min(1,t/4)
        d.rounded_rectangle([tx-14,ty0,tx+14,ty1],14,fill=(255,255,255,200))
        d.rounded_rectangle([tx-7,ty0+(ty1-ty0)*(1-lvl),tx+7,ty1],7,fill=(80,150,230,255))
        d.ellipse([tx-26,ty1-10,tx+26,ty1+42],fill=(80,150,230,255))
        d.text((w*0.5,h*0.08),"Musim panas 1816",font=G("bold",max(28,int(w/48))),fill=(255,255,255,240),anchor="mm")
        _tag(d,w,h,G); return _fade(im,a)
    if kind=="ashfall":
        im=_vgrad(w,h,(60,52,46),(120,108,92)); d=ImageDraw.Draw(im)
        dark=min(1,t/5); d.rectangle([0,0,w,h],fill=(20,16,14,int(150*dark)))
        gy=h*0.70
        d.rectangle([0,gy,w,h],fill=(70,100,60,255))
        for r in range(4):  # petak sawah
            y=gy+r*(h-gy)/4; d.line([(0,y),(w,y)],fill=(110,140,80,255),width=2)
        for i in range(12):
            x=w*0.08+i*w*0.08; d.polygon([(x,gy-60),(x+50,gy-100),(x+100,gy-60)],fill=(110,70,50,255)); d.rectangle([x+10,gy-60,x+90,gy],fill=(150,120,90,255))
        acc=min(1,t/7)
        d.rectangle([0,gy-acc*h*0.04,w,h],fill=(150,146,140,int(170*acc)))
        for i in range(400):
            x=(rnd.random()*w+t*25)%w; y=(rnd.random()*h+t*90*(0.4+rnd.random()))%h
            d.point((x,y),fill=(210,205,198,230)); d.point((x+1,y),fill=(210,205,198,180))
        d.text((w*0.5,h*0.1),"Abu menutup sawah dan desa",font=G("bold",max(26,int(w/50))),fill=(245,240,232,240),anchor="mm")
        _tag(d,w,h,G); return _fade(im,a)
    if kind=="storm":
        im=_vgrad(w,h,(12,14,24),(28,30,44)); d=ImageDraw.Draw(im)
        flash=1 if (int(t*2.2)%7==0) else 0
        wx0,wy0,wx1,wy1=w*0.30,h*0.08,w*0.70,h*0.82
        d.rectangle([wx0,wy0,wx1,wy1],fill=(50+120*flash,60+120*flash,90+120*flash,255))
        if flash:
            pts=[(w*0.5,wy0)]
            for j in range(7): pts.append((pts[-1][0]+rnd.uniform(-40,40),pts[-1][1]+(wy1-wy0)/8))
            d.line(pts,fill=(255,255,255,255),width=5)
        for i in range(160):
            x=wx0+rnd.random()*(wx1-wx0); y=wy0+((rnd.random()*(wy1-wy0))+t*500)%(wy1-wy0)
            d.line([(x,y),(x-6,y+24)],fill=(170,190,230,160),width=2)
        d.rectangle([wx0,wy0,wx1,wy1],outline=(90,70,50,255),width=18)
        d.line([((wx0+wx1)/2,wy0),((wx0+wx1)/2,wy1)],fill=(90,70,50,255),width=12)
        d.line([(wx0,(wy0+wy1)/2),(wx1,(wy0+wy1)/2)],fill=(90,70,50,255),width=12)
        d.rectangle([0,wy1+10,w,h],fill=(40,30,24,255))
        cx,cy=w*0.82,wy1-10  # lilin
        _glow(im,cx,cy-60,150+10*math.sin(t*9),(255,190,90),amax=110); d=ImageDraw.Draw(im)
        d.rectangle([cx-12,cy-50,cx+12,cy+20],fill=(236,230,210,255))
        fl=6*math.sin(t*11); d.polygon([(cx,cy-95+fl),(cx-10,cy-55),(cx+10,cy-55)],fill=(255,200,90,255))
        bx=w*0.12; d.rectangle([bx,wy1-40,bx+200,wy1+10],fill=(120,40,30,255)); d.rectangle([bx+8,wy1-32,bx+192,wy1-28],fill=(220,200,150,255))
        d.text((w*0.5,h-30),"Villa Diodati, Juni 1816",font=G("semi",max(24,int(w/60))),fill=(236,234,229,230),anchor="mm")
        _tag(d,w,h,G); return _fade(im,a)
    # draisine
    im=_vgrad(w,h,(30,40,60),(80,90,100)); d=ImageDraw.Draw(im)
    gy=h*0.78
    for i in range(8):
        x=((i*w/6)-t*160)%(w+200)-100; d.polygon([(x,gy),(x+60,gy-h*0.25),(x+120,gy)],fill=(40,60,50,255))
    d.rectangle([0,gy,w,h],fill=(60,52,44,255))
    for i in range(30):
        x=((i*w/30)-t*300)%w; d.line([(x,gy+30),(x+30,gy+30)],fill=(90,80,66,255),width=3)
    cx=w*0.5; bob=math.sin(t*6)*4; r=h*0.13; wy=gy-r
    for wxp in (cx-r*1.6,cx+r*1.6):
        d.ellipse([wxp-r,wy-r,wxp+r,wy+r],outline=(200,170,110,255),width=8)
        for j in range(8):
            an=-t*4+j*math.pi/4; d.line([(wxp,wy),(wxp+r*math.cos(an),wy+r*math.sin(an))],fill=(200,170,110,200),width=3)
    d.line([(cx-r*1.6,wy),(cx-r*0.3,wy-r*0.9+bob),(cx+r*1.6,wy)],fill=(140,90,50,255),width=14)
    d.line([(cx+r*1.3,wy-r*1.6+bob),(cx+r*1.6,wy)],fill=(140,90,50,255),width=8)
    d.line([(cx+r*1.1,wy-r*1.6+bob),(cx+r*1.5,wy-r*1.6+bob)],fill=(140,90,50,255),width=8)
    d.text((w*0.5,h*0.1),"Draisine, cikal bakal sepeda",font=G("bold",max(26,int(w/50))),fill=(245,240,232,240),anchor="mm")
    _tag(d,w,h,G); return _fade(im,a)

# ---- v6 (22 Des 2026): kind "storyteller" — tokoh pencerita animasi (seri Sejarah) ----
_scene_v6prev = scene
def scene(kind,w,h,k,t,A,W_,M,R,G):
    if kind!="storyteller": return _scene_v6prev(kind,w,h,k,t,A,W_,M,R,G)
    a=int(255*min(1,k/0.4)); S=2; W2,H2=w*S,h*S
    im=_vgrad(W2,H2,(34,24,20),(60,40,30)); d=ImageDraw.Draw(im)
    # rak buku di belakang
    for r in range(3):
        y=H2*0.12+r*H2*0.2; d.rectangle([W2*0.05,y+H2*0.16,W2*0.42,y+H2*0.18],fill=(70,46,30,255))
        x=W2*0.06; rr=_rnd.Random(r)
        while x<W2*0.41:
            bw=W2*0.012*(1+rr.random()); bh=H2*0.13*(0.7+0.3*rr.random())
            c=rr.choice([(120,50,40),(60,80,110),(150,120,60),(70,100,70),(110,80,60)])
            d.rectangle([x,y+H2*0.16-bh,x+bw,y+H2*0.16],fill=c+(255,)); x+=bw+3
    # jendela malam dengan bulan
    d.rectangle([W2*0.62,H2*0.08,W2*0.92,H2*0.5],fill=(20,26,48,255),outline=(90,60,40,255),width=14)
    d.ellipse([W2*0.83,H2*0.12,W2*0.88,H2*0.12+W2*0.05],fill=(240,230,200,255))
    # meja
    ty=H2*0.74; d.rectangle([0,ty,W2,H2],fill=(80,52,34,255)); d.rectangle([0,ty,W2,ty+10],fill=(110,74,48,255))
    # lampu minyak + cahaya
    lx,ly=W2*0.80,ty-H2*0.02
    _glow(im,lx,ly-H2*0.16,H2*0.42+10*math.sin(t*7),(255,180,80),amax=120); d=ImageDraw.Draw(im)
    d.rectangle([lx-30,ly-20,lx+30,ly],fill=(150,110,50,255)); d.ellipse([lx-36,ly-110,lx+36,ly-20],fill=(255,240,200,90),outline=(200,170,110,255),width=4)
    fl=5*math.sin(t*12); d.polygon([(lx,ly-95+fl),(lx-12,ly-45),(lx+12,ly-45)],fill=(255,200,90,255))
    # tokoh: tubuh
    cx=W2*0.5; nod=math.sin(t*2.1)*4+math.sin(t*0.7)*3; hy=H2*0.36+nod
    d.polygon([(cx-W2*0.13,ty+6),(cx-W2*0.10,H2*0.52),(cx+W2*0.10,H2*0.52),(cx+W2*0.13,ty+6)],fill=(46,70,96,255))
    d.polygon([(cx-W2*0.03,H2*0.52),(cx,H2*0.6),(cx+W2*0.03,H2*0.52)],fill=(230,220,200,255))
    # tangan memberi isyarat
    g=math.sin(t*1.7)
    hx,hyy=cx+W2*0.15,ty-H2*0.08-g*H2*0.05
    d.line([(cx+W2*0.09,H2*0.56),(cx+W2*0.13,ty-H2*0.04),(hx,hyy)],fill=(46,70,96,255),width=int(W2*0.03))
    d.ellipse([hx-26,hyy-26,hx+26,hyy+26],fill=(196,146,110,255))
    # buku terbuka di meja
    bx,by=cx-W2*0.08,ty-10
    d.polygon([(bx-W2*0.09,by+20),(bx,by),(bx,by+40),(bx-W2*0.09,by+55)],fill=(236,226,200,255))
    d.polygon([(bx+W2*0.09,by+20),(bx,by),(bx,by+40),(bx+W2*0.09,by+55)],fill=(226,214,186,255))
    for j in range(4):
        d.line([(bx-W2*0.08,by+18+j*8),(bx-W2*0.01,by+4+j*8)],fill=(150,140,120,255),width=2)
    d.line([(bx-W2*0.08,by+52),(bx-W2*0.06,by+36)],fill=(150,140,120,255),width=2)
    # kepala
    hr=W2*0.065
    d.rectangle([cx-hr*0.35,hy+hr*0.8,cx+hr*0.35,hy+hr*1.4],fill=(180,132,98,255))
    d.ellipse([cx-hr,hy-hr*1.1,cx+hr,hy+hr*1.05],fill=(196,146,110,255))
    # peci
    d.rounded_rectangle([cx-hr*0.92,hy-hr*1.35,cx+hr*0.92,hy-hr*0.62],12,fill=(28,28,32,255))
    # rambut samping & janggut tipis
    d.chord([cx-hr*0.7,hy+hr*0.2,cx+hr*0.7,hy+hr*1.15],0,180,fill=(210,206,200,255))
    # mata berkedip
    blink=(t%4.2)<0.14
    for ex in (-0.38,0.38):
        x=cx+hr*ex; y=hy-hr*0.15
        if blink: d.line([(x-12,y),(x+12,y)],fill=(40,30,26,255),width=5)
        else: d.ellipse([x-11,y-11,x+11,y+11],fill=(40,30,26,255)); d.ellipse([x-3,y-7,x+3,y-1],fill=(255,255,255,220))
        d.line([(x-18,y-26),(x+18,y-28)],fill=(200,196,190,255),width=6)
    # kacamata
    for ex in (-0.38,0.38):
        x=cx+hr*ex; y=hy-hr*0.15; d.ellipse([x-26,y-24,x+26,y+24],outline=(150,120,60,255),width=4)
    d.line([(cx-hr*0.38+26,hy-hr*0.15),(cx+hr*0.38-26,hy-hr*0.15)],fill=(150,120,60,255),width=4)
    # mulut bicara
    op=abs(math.sin(t*9.0))*abs(math.sin(t*2.3+1))*0.9
    my=hy+hr*0.42; mw=hr*0.32
    d.ellipse([cx-mw,my-4,cx+mw,my+4+op*hr*0.30],fill=(90,40,40,255))
    im=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(im)
    d.text((16,h-14),"ilustrasi",font=G("semi",22),fill=(220,226,232,200),anchor="lm")
    return _fade(im,a)

# ---- v7 (22 Des 2026): "storyteller" semi-realistis (lukisan digital) ----
from PIL import ImageFilter as _IF
_scene_v7prev = scene
_ST = {}
def _soft(size,draw_fn,blur):
    L=Image.new("L",size,0); draw_fn(ImageDraw.Draw(L)); return L.filter(_IF.GaussianBlur(blur))
def _paint(base,mask,col,alpha=1.0):
    lay=Image.new("RGBA",base.size,col+(0,)); lay.putalpha(mask.point(lambda v:int(v*alpha))); base.alpha_composite(lay)
def _st_build(w,h):
    S=2; W2,H2=w*S,h*S
    bg=_vgrad(W2,H2,(30,22,18),(58,38,28)); d=ImageDraw.Draw(bg)
    for r in range(3):
        y=H2*0.10+r*H2*0.2; d.rectangle([W2*0.04,y+H2*0.16,W2*0.36,y+H2*0.18],fill=(66,44,30,255))
        x=W2*0.05; rr=_rnd.Random(r)
        while x<W2*0.35:
            bw=W2*0.011*(1+rr.random()); bh=H2*0.13*(0.7+0.3*rr.random())
            c=rr.choice([(110,46,38),(56,74,100),(140,112,58),(64,92,64),(100,74,56)])
            d.rectangle([x,y+H2*0.16-bh,x+bw,y+H2*0.16],fill=c+(255,)); d.line([(x+2,y+H2*0.16-bh+8),(x+2,y+H2*0.16-8)],fill=(255,255,255,40),width=2); x+=bw+3
    d.rectangle([W2*0.66,H2*0.08,W2*0.94,H2*0.48],fill=(16,22,42,255),outline=(84,56,38,255),width=14)
    d.ellipse([W2*0.85,H2*0.12,W2*0.895,H2*0.12+W2*0.045],fill=(236,226,196,255))
    ty=H2*0.76; d.rectangle([0,ty,W2,H2],fill=(74,48,32,255)); d.rectangle([0,ty,W2,ty+10],fill=(104,70,46,255))
    lx,ly=W2*0.84,ty
    _glow(bg,lx,ly-H2*0.18,H2*0.5,(255,176,80),amax=110); d=ImageDraw.Draw(bg)
    d.rectangle([lx-30,ly-20,lx+30,ly],fill=(140,104,48,255))
    # tubuh (kemeja batik gelap + jas)
    cx=W2*0.5; hr=H2*0.165
    body=Image.new("RGBA",(W2,H2),(0,0,0,0)); bd=ImageDraw.Draw(body)
    sh_y=H2*0.57
    bd.polygon([(cx-W2*0.15,ty+8),(cx-W2*0.13,sh_y+30),(cx-W2*0.07,sh_y),(cx+W2*0.07,sh_y),(cx+W2*0.13,sh_y+30),(cx+W2*0.15,ty+8)],fill=(40,52,70,255))
    bd.polygon([(cx-W2*0.04,sh_y),(cx,sh_y+H2*0.16),(cx+W2*0.04,sh_y)],fill=(120,70,40,255))
    for i in range(10):
        yy=sh_y+12+i*H2*0.016; bd.line([(cx-W2*0.03+i*2,yy),(cx+W2*0.03-i*2,yy)],fill=(170,110,60,255),width=3)
    bd.polygon([(cx-W2*0.07,sh_y),(cx-W2*0.025,sh_y+H2*0.2),(cx-W2*0.045,sh_y)],fill=(30,40,56,255))
    bd.polygon([(cx+W2*0.07,sh_y),(cx+W2*0.025,sh_y+H2*0.2),(cx+W2*0.045,sh_y)],fill=(30,40,56,255))
    m=_soft((W2,H2),lambda q:q.polygon([(cx+W2*0.05,sh_y),(cx+W2*0.15,ty),(cx+W2*0.06,ty)],fill=255),18)
    _paint(body,m,(0,0,0),0.35)
    # leher
    bd=ImageDraw.Draw(body); bd.rounded_rectangle([cx-hr*0.30,sh_y-hr*0.62,cx+hr*0.30,sh_y+10],20,fill=(160,112,82,255))
    # buku
    bx,by=cx-W2*0.06,ty-6
    bd.polygon([(bx-W2*0.1,by+24),(bx,by),(bx,by+44),(bx-W2*0.1,by+60)],fill=(232,222,196,255))
    bd.polygon([(bx+W2*0.1,by+24),(bx,by),(bx,by+44),(bx+W2*0.1,by+60)],fill=(220,208,180,255))
    for j in range(5): bd.line([(bx-W2*0.09,by+22+j*7),(bx-W2*0.01,by+5+j*7)],fill=(140,130,110,255),width=2); bd.line([(bx+W2*0.01,by+5+j*7),(bx+W2*0.09,by+22+j*7)],fill=(140,130,110,255),width=2)
    # kepala (lapisan terpisah agar bisa mengangguk)
    HW,HH=int(hr*2.6),int(hr*3.0); hc=(HW/2,HH*0.52)
    head=Image.new("RGBA",(HW,HH),(0,0,0,0)); hd=ImageDraw.Draw(head)
    fx0,fy0,fx1,fy1=hc[0]-hr*0.78,hc[1]-hr*1.0,hc[0]+hr*0.78,hc[1]+hr*1.02
    for ex in (-1,1):  # telinga
        ex0=hc[0]+ex*hr*0.80; hd.ellipse([ex0-hr*0.14,hc[1]-hr*0.18,ex0+hr*0.14,hc[1]+hr*0.28],fill=(176,124,90,255))
    hd.ellipse([fx0,fy0,fx1,fy1],fill=(190,138,102,255))
    fm=Image.new("L",(HW,HH),0); ImageDraw.Draw(fm).ellipse([fx0,fy0,fx1,fy1],fill=255)
    def clip(L): return Image.composite(L,Image.new("L",(HW,HH),0),fm)
    # gradasi: tepi gelap, sisi kanan diterangi lampu
    _paint(head,clip(_soft((HW,HH),lambda q:q.ellipse([fx0+hr*0.25,fy0+hr*0.2,fx1-hr*0.25,fy1-hr*0.25],fill=255),hr*0.25).point(lambda v:255-v)),(90,56,40),0.55)
    _paint(head,clip(_soft((HW,HH),lambda q:q.ellipse([hc[0],fy0+hr*0.3,fx1+hr*0.2,fy1-hr*0.4],fill=255),hr*0.3)),(255,200,140),0.28)
    # rongga mata, hidung, pipi
    for ex in (-0.34,0.34):
        _paint(head,_soft((HW,HH),lambda q,ex=ex:q.ellipse([hc[0]+hr*ex-hr*0.22,hc[1]-hr*0.30,hc[0]+hr*ex+hr*0.22,hc[1]-hr*0.02],fill=255),hr*0.07),(110,68,50),0.45)
        _paint(head,_soft((HW,HH),lambda q,ex=ex:q.ellipse([hc[0]+hr*ex*1.3-hr*0.16,hc[1]+hr*0.05,hc[0]+hr*ex*1.3+hr*0.16,hc[1]+hr*0.30],fill=255),hr*0.09),(200,100,90),0.25)
    _paint(head,_soft((HW,HH),lambda q:q.polygon([(hc[0]-hr*0.02,hc[1]-hr*0.18),(hc[0]-hr*0.13,hc[1]+hr*0.24),(hc[0]+hr*0.02,hc[1]+hr*0.27)],fill=255),hr*0.04),(110,68,50),0.55)
    _paint(head,_soft((HW,HH),lambda q:q.ellipse([hc[0]-hr*0.17,hc[1]+hr*0.18,hc[0]+hr*0.17,hc[1]+hr*0.32],fill=255),hr*0.03),(120,74,54),0.5)
    _paint(head,_soft((HW,HH),lambda q:q.ellipse([hc[0]+hr*0.02,hc[1]-hr*0.05,hc[0]+hr*0.09,hc[1]+hr*0.18],fill=255),hr*0.03),(255,220,190),0.4)
    hd=ImageDraw.Draw(head)
    for i in range(3):  # kerut dahi
        y=hc[1]-hr*(0.52+i*0.1); hd.arc([hc[0]-hr*0.4,y-hr*0.05,hc[0]+hr*0.4,y+hr*0.08],200,340,fill=(140,94,70,170),width=3)
    # rambut uban di sisi + peci
    for ex in (-1,1):
        hd.chord([hc[0]+ex*hr*0.78-hr*0.16,hc[1]-hr*0.6,hc[0]+ex*hr*0.78+hr*0.16,hc[1]+hr*0.15],90 if ex<0 else 270,270 if ex<0 else 90,fill=(205,200,194,255))
    hd.rounded_rectangle([hc[0]-hr*0.82,fy0-hr*0.38,hc[0]+hr*0.82,fy0+hr*0.36],hr*0.12,fill=(26,26,30,255))
    hd.chord([hc[0]-hr*0.82,fy0+hr*0.1,hc[0]+hr*0.82,fy0+hr*0.6],180,360,fill=(26,26,30,255))
    hd.line([(hc[0]-hr*0.78,fy0-hr*0.3),(hc[0]+hr*0.78,fy0-hr*0.3)],fill=(60,60,66,255),width=3)
    # alis
    for ex in (-1,1):
        x=hc[0]+ex*hr*0.34
        for j in range(9):
            hd.line([(x-ex*hr*0.2+ex*j*hr*0.045,hc[1]-hr*0.33+abs(j-4)*1.2),(x-ex*hr*0.2+ex*j*hr*0.045+ex*8,hc[1]-hr*0.38)],fill=(212,208,200,255),width=4)
    st={"bg":bg,"body":body,"head":head,"hc":hc,"hr":hr,"cx":cx,"hy":sh_y-hr*0.30-(hc[1]+hr*1.02),"S":S,"lamp":(lx,ly)}
    # lapisan atas: kumis & janggut uban + kacamata (digambar setelah mulut)
    top=Image.new("RGBA",(HW,HH),(0,0,0,0)); td=ImageDraw.Draw(top)
    rr=_rnd.Random(3)
    for i in range(160):
        u=rr.random(); x=hc[0]+(u-0.5)*hr*1.1; y=hc[1]+hr*(0.62+0.32*rr.random())-abs(u-0.5)*hr*0.4
        td.line([(x,y),(x+rr.uniform(-4,4),y+hr*0.08)],fill=(222,218,210,230),width=3)
    for ex in (-1,1):
        for j in range(14):
            x=hc[0]+ex*j*hr*0.022; td.line([(x,hc[1]+hr*0.34),(x+ex*hr*0.05,hc[1]+hr*0.46)],fill=(226,222,214,255),width=4)
    for ex in (-0.34,0.34):
        x=hc[0]+hr*ex; y=hc[1]-hr*0.16
        td.rounded_rectangle([x-hr*0.2,y-hr*0.14,x+hr*0.2,y+hr*0.14],hr*0.06,outline=(170,136,70,255),width=4)
    td.line([(hc[0]-hr*0.14,hc[1]-hr*0.18),(hc[0]+hr*0.14,hc[1]-hr*0.18)],fill=(170,136,70,255),width=4)
    st["top"]=top
    return st

def scene(kind,w,h,k,t,A,W_,M,R,G):
    if kind!="storyteller": return _scene_v7prev(kind,w,h,k,t,A,W_,M,R,G)
    key=(w,h)
    if key not in _ST: _ST[key]=_st_build(w,h)
    st=_ST[key]; a=int(255*min(1,k/0.4)); S=st["S"]
    im=st["bg"].copy(); d=ImageDraw.Draw(im)
    lx,ly=st["lamp"]; fl=6*math.sin(t*12)
    d.ellipse([lx-36,ly-120,lx+36,ly-20],fill=(255,240,200,255),outline=(200,170,110,255),width=4)
    d.polygon([(lx,ly-100+fl),(lx-13,ly-48),(lx+13,ly-48)],fill=(255,190,80,255))
    im.alpha_composite(st["body"])
    # tangan bergerak
    cx=st["cx"]; ty=im.size[1]*0.76; g=math.sin(t*1.6)
    hx,hy=cx+im.size[0]*0.17,ty-im.size[1]*0.10-g*im.size[1]*0.05
    d=ImageDraw.Draw(im)
    d.line([(cx+im.size[0]*0.11,im.size[1]*0.58),(cx+im.size[0]*0.15,ty-im.size[1]*0.03),(hx,hy)],fill=(40,52,70,255),width=int(im.size[0]*0.032))
    d.ellipse([hx-30,hy-34,hx+30,hy+30],fill=(184,132,98,255)); d.ellipse([hx-10,hy-46,hx+8,hy-20],fill=(184,132,98,255))
    # kepala + mata + mulut
    head=st["head"].copy(); hd=ImageDraw.Draw(head); hc=st["hc"]; hr=st["hr"]
    look=math.sin(t*0.5)*hr*0.03
    ph=t%4.3; lid=math.sin(math.pi*ph/0.32) if ph<0.32 else 0.0
    for ex in (-0.34,0.34):
        x=hc[0]+hr*ex; y=hc[1]-hr*0.16
        hd.ellipse([x-hr*0.12,y-hr*0.065,x+hr*0.12,y+hr*0.065],fill=(236,230,222,255))
        hd.ellipse([x-hr*0.06+look,y-hr*0.06,x+hr*0.06+look,y+hr*0.06],fill=(70,46,30,255))
        hd.ellipse([x-hr*0.03+look,y-hr*0.03,x+hr*0.03+look,y+hr*0.03],fill=(16,12,10,255))
        hd.ellipse([x+look,y-hr*0.04,x+hr*0.022+look,y-hr*0.018],fill=(255,255,255,230))
        if lid>0.02:
            hd.rectangle([x-hr*0.14,y-hr*0.08,x+hr*0.14,y-hr*0.08+lid*hr*0.16],fill=(176,124,92,255))
            hd.line([(x-hr*0.12,y-hr*0.08+lid*hr*0.16),(x+hr*0.12,y-hr*0.08+lid*hr*0.16)],fill=(90,56,44,255),width=3)
        hd.arc([x-hr*0.13,y-hr*0.09,x+hr*0.13,y+hr*0.02],200,340,fill=(110,70,54,255),width=4)
    op=0.45*math.sin(t*4.6)+0.30*math.sin(t*2.7+1.3)+0.15*math.sin(t*7.9+0.4)+0.25
    op=max(0.0,min(1.0,op))
    my=hc[1]+hr*0.50; mw=hr*0.19
    hd.ellipse([hc[0]-mw,my-hr*0.03,hc[0]+mw,my+hr*0.03+op*hr*0.14],fill=(80,34,34,255))
    if op>0.25: hd.rectangle([hc[0]-mw*0.6,my-hr*0.02,hc[0]+mw*0.6,my+hr*0.012],fill=(230,224,214,255))
    head.alpha_composite(st["top"])
    nod=math.sin(t*2.1)*5+math.sin(t*0.7)*4; tilt=math.sin(t*0.9)*2.2
    head=head.rotate(tilt,resample=Image.BICUBIC,center=hc)
    im.alpha_composite(head,(int(cx-hc[0]),int(st["hy"]+nod)))
    u=min(1.0,t/14.0); z=1+0.10*(u*u*(3-2*u))
    W2,H2=im.size; fy=st["hy"]+hc[1]
    cw,ch=W2/z,H2/z; x0=min(max(0,cx-cw/2),W2-cw); y0=min(max(0,fy-ch*0.42),H2-ch)
    out=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch))).resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(out)
    d.text((16,h-14),"ilustrasi",font=G("semi",22),fill=(220,226,232,200),anchor="lm")
    return _fade(out,a)
