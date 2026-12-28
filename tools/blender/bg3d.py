"""Fondali 3D: ogni strato e' largo 960 unita' e si ripete senza stacchi."""
from props3d import *
from PIL import ImageFilter,ImageFont,ImageDraw
FO=ROOT+'out/';PW=960.
def proto(f,*a):
    ST.append(Matrix.Identity(4));old=set(bpy.context.scene.collection.objects);f(*a);sc=bpy.context.scene.collection;new=[o for o in sc.objects if o not in old];ST.pop();c=bpy.data.collections.new('p')
    for o in new:sc.objects.unlink(o);c.objects.link(o)
    return c
def inst(c,x=0,y=0,z=0,s=1.,rz=0,rx=0,ry=0):
    e=bpy.data.objects.new('i',None);e.instance_type='COLLECTION';e.instance_collection=c;e.matrix_world=ST[-1]@TR(x,y,z,rx,ry,rz,s);bpy.context.scene.collection.objects.link(e);return e
def per(f):                       # copie ai lati per la ripetizione
    c=proto(f)
    for d in(-PW,0,PW):inst(c,d)
def bay(w,h,aw,ah,d,m,z=0,x=0,y=0,rz=0,n=14,bev=0.):   # campata con arco
    r=aw/2;P=[(-w/2,0),(-r,0)]+[(-r*math.cos(math.pi*i/n),ah-r+r*math.sin(math.pi*i/n)) for i in range(n+1)]+[(r,0),(w/2,0),(w/2,h),(-w/2,h)];return ext(P,d,m,x,y,z,rot=(0,0,rz),bevel=bev,seg=1)
def fluted(r,h,m,z=0,x=0,y=0,n=14,taper=.86):
    V=[];N=n*4;R=[(0,1.),(.33,.995),(.66,.95),(1.,taper)]
    for t,k in R:
        for j in range(N):a=j/N*6.283;q=r*k*(1-.075*(.5+.5*math.cos(j/4*6.283)));V.append((math.cos(a)*q,math.sin(a)*q,t*h))
    F=[(a*N+j,a*N+(j+1)%N,(a+1)*N+(j+1)%N,(a+1)*N+j) for a in range(len(R)-1) for j in range(N)];return obj(V,F,m,M=ST[-1]@TR(x,y,z))
def column(x,y,z,r,h,m,mc=None,ionic=True):
    mc=mc or m;box(x,y,z+r*.22,r*2.9,r*2.9,r*.44,mc,bevel=r*.06);torus(x,y,z+r*.7,r*1.05,r*.24,mc,nu=32,nv=8);fluted(r,h-r*2.1,m,z+r*.9,x,y);torus(x,y,z+h-r*1.15,r*.92,r*.13,mc,nu=32,nv=8);cyl(x,y,z+h-r*.85,r*1.18,r*.5,mc,bevel=r*.14,nu=28);box(x,y,z+h-r*.3,r*2.7,r*2.7,r*.6,mc,bevel=r*.08)
    if ionic:[cyl(x+s*r*1.12,y-r*.2,z+h-r*.82,r*.44,r*2.1,mc,rot=(math.pi/2,0,0),bevel=r*.05,nu=18) for s in(-1,1)]
def temple(x,y,z,w,h,m,md,n=6,roof='#c8683a'):
    d=w*.5;[box(x,y,z+2.+i*3.6,w+22-i*7,d+22-i*7,3.6,m,bevel=.5) for i in range(3)];z+=10.8;r=w/n*.21
    for i in range(n):column(x-w/2+r*1.6+i*(w-3.2*r)/(n-1),y-d/2+r*1.4,z,r,h,m)
    box(x,y+4,z+h/2,w*.84,d*.7,h,md,bevel=.5);bay(w*.2,h*.7,w*.13,h*.62,2,mat('#3a2418',rough=.8),z=z,x=x,y=y+4-d*.36)
    box(x,y,z+h+2.6,w+4,d+4,5.2,m,bevel=.6);box(x,y,z+h+7,w+1,d+1,3.8,md,bevel=.3);[box(x-w/2+i*w/(n*3),y-d/2-.8,z+h+7,w/(n*6),1.4,3.2,m,bevel=.3) for i in range(n*3+1)];box(x,y,z+h+10,w+9,d+9,2.4,m,bevel=.7)
    rh=w*.17;ext([(-w/2-5,0),(w/2+5,0),(0,rh)],d+6,m,x,y,z+h+11,bevel=.8);ext([(-w/2+6,1.6),(w/2-6,1.6),(0,rh-3)],1.4,md,x,y-d/2-3.2,z+h+11,bevel=.4);ell(x,y-d/2-4.4,z+h+11+rh*.36,rh*.26,1.8,rh*.26,m,nu=24,nv=14)
    for s in(-1,1):o=ext([(0,0),(w/2+7,-rh-1.6),(w/2+7,-rh+1.2),(0,2.8)][::1 if s>0 else 1] if s>0 else [(0,0),(0,2.8),(-w/2-7,-rh+1.2),(-w/2-7,-rh-1.6)],d+10,mat(roof,rough=.7,bump=.2,bscale=.4),x,y,z+h+11+rh,bevel=.4)
def pine(x,y,z,h,c='#3f7a34',seed=1,trunk='#6e4a30'):
    r=random.Random(seed);t=mat(trunk,rough=.85,bump=.5,bscale=.3);ln=r.uniform(-6,6);tube([(x,y,z),(x+ln*.3,y,z+h*.4),(x+ln,y,z+h*.72)],[h*.036,h*.028,h*.022],t,nu=10,k=4)
    for i in range(6):a=i/6*6.283+r.random();q=h*r.uniform(.2,.32);tube([(x+ln*.8,y,z+h*.62),(x+ln+math.cos(a)*q*.5,y+math.sin(a)*q*.5,z+h*.76),(x+ln+math.cos(a)*q,y+math.sin(a)*q,z+h*.86)],[h*.016,h*.012,h*.006],t,nu=7,k=3)
    G=[mat(c,rough=.8,bump=.9,bscale=.22),mat(lt(c,.12),rough=.8,bump=.9,bscale=.25),mat(dk(c,.3),rough=.85,bump=.9,bscale=.22)]
    for i in range(26):
        a=i*2.4;q=math.sqrt((i+.5)/26);R_=h*.37*q;k=h*(.15-.05*q)*r.uniform(.85,1.2);ell(x+ln+math.cos(a)*R_,y+math.sin(a)*R_*.8,z+h*(.95-.09*q*q)+r.uniform(-1.5,1.5),k*1.15,k*1.05,k*.62,G[0 if i%3 else 1] if math.sin(a)<.4 else G[2],nu=16,nv=11)
def cypress(x,y,z,h,c='#2f5a34',seed=1):
    r=random.Random(seed);g=[mat(c,rough=.85,bump=.9,bscale=.25),mat(lt(c,.1),rough=.85,bump=.9,bscale=.25)]
    for i in range(22):t=i/21;w=h*.105*math.sin(math.pi*min(1,t*.86+.12))**.8;a=i*2.4;ell(x+math.cos(a)*w*.45,y+math.sin(a)*w*.45,z+h*(.06+.88*t),w,w,h*.085,g[i%2],nu=12,nv=9)
def dome(x,y,z,R,m,md,lit=None):
    cyl(x,y,z+R*.36,R*1.08,R*.72,m,bevel=R*.03);n=18
    for i in range(n):a=-math.pi*i/(n-1);cap((x+math.cos(a)*R*1.12,y+math.sin(a)*R*1.12,z+R*.08),(x+math.cos(a)*R*1.12,y+math.sin(a)*R*1.12,z+R*.62),R*.045,R*.042,m,nu=8);b=a+math.pi/(n-1)/2;box(x+math.cos(b)*R*1.075,y+math.sin(b)*R*1.075,z+R*.34,R*.10,R*.04,R*.30,lit or md,bevel=0,rot=(0,0,b+math.pi/2))
    torus(x,y,z+R*.72,R*1.12,R*.05,m);P=[(R*1.02*math.cos(t)**.92,R*1.18*math.sin(t)) for t in np.linspace(0,1.42,18)];lathe([(a,b) for a,b in P],md,x,y,z+R*.76)
    for i in range(12):a=-math.pi*i/11;tube([(x+math.cos(a)*p*1.012,y+math.sin(a)*p*1.012,z+R*.76+q) for p,q in P[::3]],R*.026,m,nu=6,k=2)
    zz=z+R*1.92;cyl(x,y,zz+R*.03,R*.22,R*.08,m);[cap((x+math.cos(a)*R*.13,y+math.sin(a)*R*.13,zz+.05*R),(x+math.cos(a)*R*.13,y+math.sin(a)*R*.13,zz+R*.27),R*.025,R*.025,m,nu=7) for a in np.linspace(0,6.28,9)[:-1]];cyl(x,y,zz+R*.16,R*.09,R*.24,lit or md,nu=16);lathe([(R*.17,0),(R*.13,R*.07),(R*.05,R*.13),(R*.02,R*.24)],m,x,y,zz+R*.28);ell(x,y,zz+R*.55,R*.05,R*.05,R*.05,m,nu=12,nv=8);cap((x,y,zz+R*.58),(x,y,zz+R*.76),R*.013,R*.013,m,nu=6);cap((x-R*.055,y,zz+R*.69),(x+R*.055,y,zz+R*.69),R*.013,R*.013,m,nu=6)
def colosseum(x,y,z,R,H,m,md,glow=None,hole='#1a0e14',broken=True,edge=None):
    """anfiteatro: tre ordini di archi, attico, il lato destro crollato come quello vero"""
    N=30;hs=[.25,.25,.24,.26];zz=z;kd=.55;ho=mat(hole,rough=1.) if not glow else glow
    for st in range(4):
        h=H*hs[st];w=math.pi*R/N*1.02
        if st<3:
            B=proto(lambda:(bay(w,h*.86,w*.58,h*.70,R*.05,m,n=10),box(0,-R*.03,h*.93,w*1.02,R*.09,h*.14,m,bevel=.3),cap((-w*.42,-R*.034,h*.02),(-w*.42,-R*.034,h*.82),w*.075,w*.068,m,nu=8)))
        else:B=proto(lambda:(box(0,0,h*.46,w*1.02,R*.05,h*.92,m,bevel=.2),box(0,-R*.03,h*.5,w*.2,R*.02,h*.24,ho,bevel=0),box(0,-R*.03,h*.95,w*1.03,R*.1,h*.10,m,bevel=.3),box(-w*.45,-R*.03,h*.45,w*.12,R*.03,h*.86,m,bevel=.2)))
        for i in range(N):
            a=-math.pi*(i+.5)/N;fx=math.cos(a)
            lim=[2,.93,.55,.30][st] if broken else 2
            if fx>lim:continue
            inst(B,x+math.cos(a)*R,y+math.sin(a)*R*kd,zz,rz=math.atan2(math.sin(a)/kd,math.cos(a))+math.pi/2)
        zz+=h
    # muro interno e fondo buio (o luce calda)
    V=[];n=40;Hin=H*.60
    for i in range(n+1):a=-math.pi*i/n;V+=[(math.cos(a)*R*.90,math.sin(a)*R*.90*kd,0),(math.cos(a)*R*.90,math.sin(a)*R*.90*kd,Hin if broken or 1 else H)]
    obj(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],ho,M=ST[-1]@TR(x,y,z))
    if broken:                    # anello interno piu' basso, visibile dove manca il muro
        w=math.pi*R*.86/N*1.05;B=proto(lambda:(bay(w,H*.23,w*.55,H*.17,R*.05,md,n=8),bay(w,H*.24,w*.55,H*.17,R*.05,md,z=H*.23,n=8)))
        for i in range(N):
            a=-math.pi*(i+.5)/N
            if math.cos(a)>.2:inst(B,x+math.cos(a)*R*.93,y+math.sin(a)*R*.93*kd,z+(H*.02),rz=math.atan2(math.sin(a)/kd,math.cos(a))+math.pi/2)
        r=random.Random(4)
        for i in range(26):a=-r.uniform(.05,1.1);box(x+math.cos(a)*R*(1.0+r.random()*.08),y+math.sin(a)*R*kd*1.08-3,z+r.uniform(1,4),r.uniform(4,10),6,r.uniform(3,8),m,bevel=.8,rot=(0,r.uniform(-.4,.4),r.random()))
def palazzo(x,y,z,w,h,c,r,sh='#2f7a4a',roof='#a84a2a',lit=None,shop=True,plain=False,trim='#fff0dc',p=.5):
    m=mat(c,rough=.85,bump=.15,bscale=.3,noise=.12,nscale=.02);tr=mat(trim,rough=.7);d=60
    box(x,y+d/2,z+h/2,w,d,h,m,bevel=.8);box(x,y+d/2,z+h+1.6,w+6,d+6,3.2,tr,bevel=.7);box(x,y+d/2,z+h+4.6,w+9,d+9,2.8,mat(roof,rough=.75),bevel=.8)
    if plain!='far':[cyl(x-w/2-2+i*5.2,y-3.6,z+h+4.4,2.4,10,mat(roof,rough=.7),rot=(math.pi/2,0,0),nu=12,bevel=.3) for i in range(int((w+6)/5.2)+1)]
    nx=max(2,int(w//27));fh=33.;nz=int((h-44)//fh)+(1 if (h-44)%fh>26 else 0);W0=13.;gl=mat('#8ac4e4',rough=.08,coat=1.,metal=.3);k=mat('#2a2030',rough=.6)
    for j in range(nz):
        for i in range(nx):
            wx=x-w/2+w*(i+.5)/nx;wz=z+44+j*fh;on=lit and r.random()<p;q=mat(r.choice(lit),emit=.95) if on else (gl if not lit else k)
            box(wx,y-.4,wz+9,W0+3.4,2.2,21.6,tr,bevel=.5);box(wx,y-1.2,wz+9,W0,1.6,18,q,bevel=0);box(wx,y-2.2,wz+9,1.1,1.2,18,tr,bevel=.2);box(wx,y-2.2,wz+11,W0,1.2,1.1,tr,bevel=.2);box(wx,y-2.6,wz-2.4,W0+7,5,2.2,tr,bevel=.5)
            if not plain:
                op=r.random()<.75
                for s in(-1,1):
                    with push(TR(wx+s*(W0/2+1.2),y-1.8,wz+9,0,0,s*(.18 if op else 1.35)*-1)):
                        box(s*4.2,0,0,8.0,1.3,20,mat(sh,rough=.55),bevel=.35);[box(s*4.2,-.8,zq,6.2,.8,1.3,mat(dk(sh,.22),rough=.6),bevel=.1) for zq in range(-8,9,3)]
                if j and r.random()<.30:
                    box(wx,y-7,wz-3.4,W0+16,13,2.4,tr,bevel=.6);[cap((wx-14+i2*3.5,y-12.6,wz-2),(wx-14+i2*3.5,y-12.6,wz+7),.45,.45,k,nu=6) for i2 in range(9)];cap((wx-15,y-12.6,wz+7),(wx+15,y-12.6,wz+7),.7,.7,k,nu=6)
                    for q2 in range(3):ell(wx-9+q2*9,y-11,wz+3.4,4,3,3.6,mat('#3f9a44',rough=.8,bump=.8,bscale=.5),nu=12,nv=8);[ell(wx-9+q2*9+r.uniform(-3,3),y-13.6,wz+4+r.uniform(-1.6,2.6),.9,.8,.9,mat(r.choice(['#ff3a5a','#ff7ac0','#ffd23a']),rough=.6),nu=8,nv=6) for _ in range(5)]
    if shop:
        box(x,y-.6,z+31,w,2.4,2.6,tr,bevel=.5);n=max(1,int(w//52))
        for i in range(n):
            sx=x-w/2+w*(i+.5)/n;sw=min(40,w/n-9);dr=r.random()<.35
            if dr:bay(sw*.62,30,sw*.44,26,2.6,tr,z=z,x=sx,y=y-.8);bay(sw*.42,25,.1,.1,1.4,mat(r.choice(['#5a2a18','#2a4a3a','#6a1a22']),rough=.5),z=z,x=sx,y=y-.2)
            else:
                box(sx,y-.6,z+12.6,sw,2,25,mat('#ffd890' if lit else '#4a5a6a',rough=.1,coat=1.,emit=.9 if lit else .0),bevel=.4);[box(sx+s*sw/2,y-1.4,z+13,2,2.6,26,tr,bevel=.3) for s in(-1,0,1)]
                a,b=r.choice([('#d8203a','#fff4e4'),('#2f8a4a','#fff4e4'),('#f0a81c','#c8182e'),('#2a6ac8','#fff4e4')]);ns=8
                for q in range(ns):
                    with push(TR(sx-sw/2-2+(sw+4)*(q+.5)/ns,y-6.6,z+27.4,.62,0,0)):box(0,0,0,(sw+4)/ns*.98,14,1.1,mat(a if q%2 else b,rough=.7),bevel=.2)
def fan(shirt,skin,hair,up,scarf):
    r=random.Random(shirt+skin+str(up));b=mat(shirt,rough=.8);tube([(0,0,0),(0,0,5.4),(0,0,7.4)],[2.5,2.9,1.5],b,nu=8,k=2);ell(0,-.3,10.4,2.25,2.2,2.5,mat(skin,rough=.6),nu=9,nv=7);ell(0,.5,11.3,2.4,2.2,2.1,mat(hair,rough=.8),nu=9,nv=6)
    if up==1:[cap((s*2.4,0,6.6),(s*4.0,-.6,13.6),.85,.75,b if s>0 else mat(skin,rough=.6),nu=6) for s in(-1,1)]
    elif up==2:cap((2.4,0,6.6),(3.6,-.8,14.4),.85,.75,mat(skin,rough=.6),nu=6)
    if scarf:
        for i in range(6):box(-6.25+i*2.5,-1.4,14.6+.5*math.sin(i*1.7),2.5,.7,2.8,mat(['#c8142c','#ffb41c'][i%2] if scarf==1 else ['#1a5ad0','#ffffff'][i%2],rough=.8),bevel=.15)
    else:torus(0,0,8,2.0,.75,mat(['#ffb41c','#c8142c'][r.randrange(2)] if scarf is not None else '#ffffff',rough=.8),nu=10,nv=6)
HAIR=['#2a1a10','#4a2c16','#1a1210','#7a5228','#c8a050','#8a8a90'];SKN=['#f0b88c','#e0a070','#c88458','#8a5434','#f4c8a0']
def crowd(rows,z0,y0,cols,ph,seed,dz=7.2,dy=9.,gap=120,scarves=1,pf=.07):
    r=random.Random(seed);K=[]
    for i in range(34):K.append(proto(fan,r.choice(cols),r.choice(SKN),r.choice(HAIR),r.choice([0,0,1,1,2]),scarves if r.random()<pf*2.4 else 0))
    for j in range(rows):
        n=int(PW/7.4)
        for i in range(n):
            x=(i+.5*(j%2))*PW/n+r.uniform(-.9,.9);g=r.random()<.5;c=r.randrange(len(K));s=r.uniform(.92,1.12);u=r.random();t=r.uniform(-.12,.12)
            if gap and (x%gap)<11:continue
            if u<.03:continue
            e=[(3.4 if g else 0),1.7,(0 if g else 3.4)][ph]*(1 if u>.25 else .15)
            for d in(-PW,0,PW):
                if -PW/2-14<x+d-PW/2+0<PW/2+14:inst(K[c],x+d-PW/2,y0+j*dy,z0+j*dz+e,s=s,rz=t)
def flag(x,y,z,w,h,cs,ph=0.,pole=24,ang=.12):
    with push(TR(x,y,z,0,ang,0)):
        cap((0,0,-pole),(0,0,h/2+3),.8,.7,mat('#8a6a4a'),nu=6);n=14
        for q,c in enumerate(cs):
            V=[];k=len(cs)
            for i in range(n+1):u=i/n;yy=3.4*math.sin(u*7+ph)*u;zz=1.6*math.sin(u*5+ph)*u-u*u*2.5;V+=[(u*w,yy,h/2-h*q/k+zz),(u*w,yy,h/2-h*(q+1)/k+zz)]
            obj(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],mat(c,rough=.65,sheen=.3),M=ST[-1].copy(),solid=.35)
def ledtext(s,x,y,z,h,c,bgc='#0a0612',w=None,k=1.,fs=1.):
    w=w or len(s)*h*.62+h*.6;box(x,y,z,w,2,h,mat(bgc,rough=.25,coat=.8),bevel=.3);text(s,h*.58*fs,.4,neon(c,k),x=x,y=y-1.3,z=z,bevel=0,res=0)
def stands_low(cols,ph,seat,led,sc,words,night):
    st=mat(seat,rough=.8);rows=10
    for j in range(rows):box(0,40+j*9+4.5,22+j*7.2-3.6,PW*3,9,7.2,mat(mixc(seat,'#ffffff',.06*(j%2)),rough=.8),bevel=.2)
    crowd(rows,22,40,cols,ph,11,scarves=sc)
    def f():
        for x in range(0,960,120):
            for j in range(rows):box(x-480+5.5,40+j*9,22+j*7.2-1.6,10,9,3.4,mat('#cfc8d4' if not night else '#8a84a0',rough=.7),bevel=.2)
            for s in(0,11):tube([(x-480+s,36,33),(x-480+s,40+9*9,33+7.2*9)],.5,mat('#ffb41c' if sc==1 else '#dfe8f8',rough=.3,metal=.3),nu=6,k=2)
        n=len(words);w=PW/n
        for i,t in enumerate(words):c,b=led[i%len(led)];ledtext(t,-480+w*(i+.5),30,10.5,20,c,b,w=w-2.5,k=.95,fs=min(1.,w/(len(t)*13.5)))
    per(f);box(0,34,10,PW*3,4,22,mat('#1c1626',rough=.5),bevel=.4);cap((-1500,30,21.4),(1500,30,21.4),1.1,1.1,mat('#e8e4f0',rough=.3,metal=.5))
def stands_up(cols,ph,seat,sc,night,roofc='#e8ecf4'):
    rows=9;z0=112;y0=170;con=mat('#b8b2c4' if not night else '#4a4260',rough=.8)
    box(0,y0-6,z0-13,PW*3,8,26,con,bevel=.8);cap((-1500,y0-11,z0-3),(1500,y0-11,z0-3),1.2,1.2,mat('#e8e4f0',rough=.3,metal=.5))
    for j in range(rows):box(0,y0+j*9+4.5,z0+j*7.2-3.6,PW*3,9,7.2,mat(mixc(seat,'#ffffff',.06*(j%2)),rough=.8),bevel=.2)
    crowd(rows,z0,y0,cols,ph,23,scarves=sc)
    def f():
        for x in range(60,960,120):
            bay(26,22,14,18,3,mat('#1a1424',rough=.9),z=z0-25,x=x-480,y=y0-10.6)
        for x in range(0,960,80):
            q=x-480;m=mat('#f2f4fa' if not night else '#8a86a4',rough=.35,metal=.35);cap((q,y0+82,z0+40),(q,y0+82,z0+118),2.4,2.0,m,nu=10);cap((q,y0+82,z0+116),(q,y0-60,z0+96),2.0,1.5,m,nu=8);cap((q,y0+82,z0+100),(q,y0-56,z0+90),1.2,1.0,m,nu=7)
            for s in range(6):cap((q,y0+70-s*22,z0+98.4-s*1.7+.4),(q+40,y0+70-s*22-11,z0+114-s*3.2),.8,.8,m,nu=5);cap((q+80,y0+70-s*22,z0+98.4-s*1.7+.4),(q+40,y0+70-s*22-11,z0+114-s*3.2),.8,.8,m,nu=5)
        for x in range(40,960,160):       # fari
            q=x-480;box(q,y0-62,z0+86,46,4,14,mat('#2a2638',rough=.5,metal=.5),bevel=1.)
            for i in range(6):
                for j in(0,1):ell(q-18.5+i*7.4,y0-64.6,z0+82.8+j*6.6,2.8,1.2,2.8,mat('#fffbe8',emit=1.25 if night else .9),nu=12,nv=8)
    per(f)
    with push(TR(0,y0+12,z0+110,-.14,0,0)):box(0,0,0,PW*3,150,2.4,mat(roofc,rough=.4,coat=.3),bevel=.4);[box(-1440+i*40,-1,1.6,1.8,150,1.6,mat(dk(roofc,.25),rough=.5),bevel=.2) for i in range(73)]
    box(0,y0-64,z0+100,PW*3,4,7,mat(roofc,rough=.35,coat=.4),bevel=1.4)
