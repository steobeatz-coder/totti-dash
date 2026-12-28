from rp import *
from PIL import ImageFilter,ImageDraw
W_=lambda:mat('#ffffff',rough=.25,coat=.6,emit=.55)
def arc(R,r,a0,a1,m,rot,nu=80,nv=18,flat=1.):       # pezzo di anello
    V=[((R+r*math.cos(b))*math.cos(a),r*flat*math.sin(b),(R+r*math.cos(b))*math.sin(a)) for a in np.linspace(a0,a1,nu+1) for b in [2*math.pi*j/nv for j in range(nv)]];F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+(j+1)%nv,i*nv+(j+1)%nv) for i in range(nu) for j in range(nv)];return obj(V,F,m,M=ST[-1]@TR(0,0,0,*rot))
PCOL=dict(grav='#ffd01a',norm='#2a8aff',fly='#ff9410',run='#2fe070',fast='#ff4a18',slow='#7acbff',dj='#38f07a',djoff='#98a2c0',dt='#ff3ab4',dtoff='#98a2c0',ball='#ff3a4a',spider='#a848ff')
PHI=1.318;RR=74.
def portal(k,near):
    c=PCOL[k];rot=(0,0,PHI);d=mat(mixc(c,'#14082a',.62),rough=.2,metal=.85,coat=.6);e=neon(c,1.0);w=neon(lt(c,.55),1.0);a0,a1=(-math.pi/2,math.pi/2) if near else (math.pi/2,1.5*math.pi)
    arc(RR,5.2,a0,a1,d,rot,flat=1.7);arc(RR-4.4,1.5,a0,a1,e,rot,flat=3.);arc(RR+4.6,.9,a0,a1,w,rot,flat=2.)
    for i in range(12):
        a=i/12*6.283+.26
        if (math.cos(a)>0)!=near:continue
        with push(TR(0,0,0,*rot)):
            with push(TR(math.cos(a)*RR,0,math.sin(a)*RR,0,-a,0)):box(0,0,0,13.4,21,6.4,mat('#e8ecf6',rough=.18,metal=1.),bevel=1.6);box(6.2,0,0,1.6,12,3.2,e,bevel=.5)
def symbol(k):
    w=W_();c=PCOL[k]
    def chev(z,s,u):P=[(-s,-u*s*.42),(0,u*s*.55),(s,-u*s*.42),(s,-u*s*.42-u*s*.55),(0,u*s*.0),(-s,-u*s*.42-u*s*.55)];ext(P if u<0 else P[::-1],3.4,w,z=z,bevel=.7)
    if k in('grav','norm'):[chev(z,9.4,1 if k=='grav' else -1) for z in(-13,1,15)]
    elif k in('fast','slow'):
        s=1 if k=='fast' else -1
        for x in((-7,4) if k=='fast' else (0,)):P=[(x-5*s,-11),(x+1*s,-11),(x+9*s,0),(x+1*s,11),(x-5*s,11),(x+3*s,0)];ext(P if s>0 else P[::-1],3.4,w,bevel=.7)
    elif k in('dj','dt'):
        text('x2',11,3,w,z=-9,bevel=.4)
        if k=='dj':chev(8,8.6,1);chev(18,8.6,1)
        else:[box(x,0,12,3.6,3.4,15,w,bevel=1.) for x in(-4.4,4.4)]
    elif k in('djoff','dtoff'):box(0,0,0,19,3.6,5.4,w,bevel=1.4)
    elif k=='fly':ell(0,0,12,7.4,2.6,10,GOLD());ell(0,-1.8,12.4,5.4,1.6,7.6,mat('#a86a08',rough=.2,metal=1.));tube([(0,0,3),(0,0,-10),(0,0,-20)],[1.5,1.3,2.1],GOLD())
    elif k=='run':
        b=mat('#1c1a28',rough=.2,coat=.8);ell(1,0,-3,11,5,5,b,f=lambda x,y,z:(x,y,max(z,-.5)));tube([(-6,0,-2),(-6.4,0,6),(-6.8,0,11)],[4.6,4.4,4.2],b);torus(-6.8,0,11,4.2,1.,mat('#ffb41c',rough=.3));ell(1.4,0,-6,11.4,5.2,1.3,w);[ell(x,0,-8,1.2,1.2,1.4,w) for x in(-7,-2,4,9)]
        for q in(-1,1):box(2.5+q*2.2,-4.9,-1.5,1.1,.8,5,mat('#ffb41c',rough=.3),bevel=.2,rot=(0,.4,0))
    elif k=='ball':football(0,0,0,13,c2='#b01428',rot=(.3,.2,.5))
    else:
        b=mat('#c8f050',rough=.2,coat=1.,emit=.4);ell(0,0,-3,7,6,8,b);ell(0,-1,7.4,4.6,4.4,4.6,b)
        for s in(-1,1):
            ell(s*1.9,-5,8.6,1.2,.8,1.4,mat('#1a0a2a'))
            for q in range(4):a=.95-q*.55;tube([(s*4,0,2-q*2.4),(s*12,0,2+math.sin(a)*13),(s*16,0,-4+math.sin(a-.5)*15)],[1.3,1.1,.5],b)
def port(ks):
    for k in ks.split(',') if isinstance(ks,str) else ks:
        ims=[]
        for half in(False,True):ims.append(go('_h',64,176,0,0,3,lambda:portal(k,half),spp=36,ol=2.,sc=1.6))
        s=go('_h',64,176,0,0,3,lambda:symbol(k),spp=36,ol=2.4,sc=.9,front=.4)
        c=np.array([int(PCOL[k][i:i+2],16) for i in(1,3,5)],float);Y,X=np.mgrid[0:528,0:192];r=np.hypot((X-95.5)/(18.*3),(Y-263.5)/(71.*3));sp=.5+.5*np.sin(np.arctan2((Y-263.5)/71,(X-95.5)/18.)*3+r*9);al=np.clip((1-r)*14,0,1)*(.30+.42*r**2+.16*sp*r)
        a=Image.fromarray(np.dstack([np.clip(c*(.55+.45*r[...,None])+40*sp[...,None]*r[...,None],0,255),al*255]).astype('uint8'),'RGBA');b=Image.new('RGBA',a.size);b.alpha_composite(a);b.alpha_composite(ims[0]);b.alpha_composite(s)
        o=Image.new('RGBA',(384,528));o.paste(b,(0,0));o.paste(ims[1],(192,0));o.save(FO+f'portal_{k}.png')
def orb(b):
    c1,c2,cr=('#ffe27a','#c86a08','#ffc21c') if not b else ('#bfe4ff','#1452c8','#2f9aff')
    torus(0,0,0,17,2.6,mat(cr,rough=.18,metal=.5,coat=1.,emit=.3),rot=(math.pi/2,0,0));football(0,0,0,11.2,c1=c1,c2=c2,cs=mixc(c1,c2,.5),emit=.25,e2=.15,coat=1.,rough=.18)
    for i in range(4):
        a=i*math.pi/2+math.pi/4
        with push(TR(math.cos(a)*17,-1.4,math.sin(a)*17,0,-a,0)):
            if b:ext([(-3.4,-3.6),(3.8,0),(-3.4,3.6)],3,W_(),rot=(0,-math.pi/2,0),bevel=.5)
            else:ell(0,0,0,2.9,2.9,2.9,W_(),nu=24,nv=16)
def pad():
    box(0,0,1.7,32,14,3.4,mat('#4a3a6a',rough=.3,metal=.7),bevel=1.2)
    n=70;[tube([(s*8.5+math.cos(q/n*6.283*3.2)*3.6,math.sin(q/n*6.283*3.2)*3.6,3+q/n*7) for q in range(n)],.85,STEEL(),nu=10,k=2) for s in(-1,1)]
    box(0,0,11.4,35,16,3.8,GOLD(),bevel=1.5);box(0,-1,13.4,29,12,1.4,mat('#ff5a1c',rough=.3,coat=.8,emit=.3),bevel=.6)
def spoon():
    ST.append(ST[-1]@TR(0,0,0,.95,0,0));g=mat('#ffc638',rough=.13,metal=.8,coat=.6);ell(17,0,0,15,8.6,5.6,g,f=lambda x,y,z:(x,y,z if z<.22 else .22));ell(17,-.6,1.7,12.4,7.0,2.6,mat('#c47a0e',rough=.1,metal=1.),f=lambda x,y,z:(x,y,min(z,.02)));torus(17,0,1.2,1,.055,g,sx=15.2,sy=8.8,flat=16)
    tube([(3,0,.4),(-8,0,1.0),(-22,0,.6),(-33,0,0)],[2.2,1.6,1.8,2.9],g,flat=1.4);ell(-34.5,0,0,3.6,3.4,3.2,g);torus(-29,0,.2,2.6,.6,g,rot=(0,math.pi/2,0));[ell(17+x,-7.6,z+1.4,1.2,.6,1.,mat('#ffffff',rough=.1,metal=1.)) for x,z in((-6,0),)]
def goal():
    w=mat('#fbfcff',rough=.22,coat=.9);nt=mat('#eef2ff',rough=.7,emit=.15);Hh,Wd,De=132,150,62
    with push(TR(-14,0,-78,0,0,-.86)):
        for y in(-Wd/2,Wd/2):cap((0,y,0),(0,y,Hh),3.9,3.9,w,nu=28);cap((0,y,Hh),(De*.42,y,Hh),1.5,1.5,w);cap((De*.42,y,Hh),(De,y,0),1.5,1.5,w);cap((0,y,0),(De,y,0),1.5,1.5,w)
        cap((0,-Wd/2-1,Hh),(0,Wd/2+1,Hh),3.9,3.9,w,nu=28);cap((De*.42,-Wd/2,Hh),(De*.42,Wd/2,Hh),1.3,1.3,w);cap((De,-Wd/2,0),(De,Wd/2,0),1.5,1.5,w)
        B=lambda v:(De*.42+(De-De*.42)*(1-v),v*Hh);n=15
        for i in range(n+1):y=-Wd/2+Wd*i/n;cap((*[B(1)[0]][:1],y,Hh),(De,y,0),.55,.55,nt,nu=6);cap((0,y,Hh),(De*.42,y,Hh),.55,.55,nt,nu=6)
        for j in range(1,13):
            v=j/13;x=B(v)[0];cap((x,-Wd/2,v*Hh),(x,Wd/2,v*Hh),.55,.55,nt,nu=6)
            for y in(-Wd/2,Wd/2):cap((0,y,v*Hh),(x,y,v*Hh),.55,.55,nt,nu=6)
        for i in range(1,6):
            x=De*i/6
            for y in(-Wd/2,Wd/2):cap((x,y,0),(x,y,min(Hh,(1-(x-De*.42)/(De-De*.42))*Hh)),.55,.55,nt,nu=6)
            if x<De*.42:cap((x,-Wd/2,Hh),(x,Wd/2,Hh),.55,.55,nt,nu=6)
def rollball():
    football(0,0,0,19.6,c2='#b01428',rot=(.5,.3,.9));torus(0,0,8.4,1,.085,mat('#15151d',rough=.35,coat=.4),sx=18.2,sy=18.2,flat=20)
    for x in(-5,7):ell(x,-16.6,1.6,4.2,3.6,4.8,mat('#ffffff',rough=.12,coat=1.));ell(x+.8,-19.6,1.2,2.5,1.2,3.1,mat('#2f7ab8',rough=.1,coat=1.));ell(x+.8,-20.4,1.2,1.4,.7,1.8,mat('#0a0c16',rough=.08));ell(x,-21,2.6,.8,.3,.8,mat('#fff',emit=1.) if 0 else mat('#ffffff',emit=1.))
    hd=mat('#4a270f',rough=.5);tube([(-9.4,-16.8,8.2),(-5,-19.4,6.6),(-1.4,-19.6,5.4)],1.15,hd);tube([(11.4,-16.2,8.2),(7,-18.8,6.6),(3.4,-19.6,5.4)],1.15,hd);ell(1.4,-17.2,-7.4,6.6,3.,4.2,mat('#460a18'),f=lambda x,y,z:(x,y,min(z,.4)));ell(1.4,-18.8,-6.2,5.4,1.8,1.1,mat('#ffffff',rough=.2))
def fireball():
    football(0,0,0,15.4,c1='#ff8a1a',c2='#7a0c06',cs='#ffe27a',emit=.75,rough=.5,coat=.3)
def ropeend():
    g=mat('#e8a83a',rough=.2,metal=1.);torus(0,0,-1,6.4,1.7,g,rot=(math.pi/2,0,0));cyl(0,0,7.6,2.6,4.4,mat('#8a5a24',rough=.5));ell(0,0,10.2,2.4,2.4,1.6,g)
def bossball(m):
    r=70;football(0,0,0,r,c1='#fff2dc' if m!=1 else '#ffb09a',c2='#231c30' if m!=1 else '#7a1420',cs='#a89c98',nu=260,nv=180,rot=(.32,.16,.35))
    y=lambda x,z:-math.sqrt(max(1,r*r-x*x-z*z));K=mat('#120a14',rough=.3);wh=mat('#ffffff',rough=.1,coat=1.)
    for s in(-1,1):
        x,z=s*24,13;a=y(x,z)
        ell(x,a+4,z,17,9,19,K,rot=(0,0,s*.35))
        if m==1:
            for q in(-1,1):cap((x-9,a-6,z-9*q),(x+9,a-6,z+9*q),2.6,2.6,mat('#ff5a4a',emit=.6))
        else:ell(x,a+1,z,14.6,8.6,16.6,wh,rot=(0,0,s*.35));ell(x-s*3.4,a-6.4,z-2,7.6,3,9.4,mat('#e01a2e',rough=.1,coat=1.,emit=.35),rot=(0,0,s*.3));ell(x-s*3.4,a-8.8,z-2,3.4,1.8,5.6,K);ell(x-s*3.4-3,a-10.2,z+4,2.2,.8,2.4,mat('#ffffff',emit=1.))
        tube([(x+s*18,y(x+s*18,z+24)-2,z+27),(x,a-8,z+17.5),(x-s*15,a-10,z+9)],[4.6,6.2,3.6],K)
    ell(0,-r-1,-3,9.4,8.6,8.6,mat('#ff6a5a',rough=.2,coat=1.))
    mu=mat('#5a2c10',rough=.45,coat=.4);[tube([(s*2,-r-3,-13),(s*16,-r+1,-15),(s*31,-r+11,-9),(s*40,-r+21,2)],[5.6,6.6,4.4,.5],mu) for s in(-1,1)]
    dm=mat('#3a0814',rough=.4)
    if m==2:ell(0,-r+11,-39,23,13,19,dm);ell(0,-r+3,-50,14,8,8,mat('#ff5a7a',rough=.3));box(0,-r+3.5,-25.5,30,8,6.4,wh,bevel=2)
    elif m==1:ell(0,-r+7,-37,12,9,10,dm)
    else:
        ell(0,-r+9,-33,27,12,15,dm,f=lambda x,y,z:(x,y,min(z,.25)));[box(-18+i*7.2,-r+2+abs(i-2.5)*1.3,-31.6,6.4,6,7,wh,bevel=1.5) for i in range(6)]
    g=GOLD();torus(0,0,60,1,.075,g,sx=42,sy=42,flat=46)
    for i in range(9):
        a=i/9*6.283-math.pi/2;x_,y_=math.cos(a)*42,math.sin(a)*42;cap((x_,y_,61),(x_*1.12,y_*1.12,86),7.4,1.2,g,nu=20);ell(x_*1.13,y_*1.13,88,3.7,3.7,3.7,g);ell(x_*1.05,y_*1.05,60,3.2,3.2,4.,mat(['#ff1a3a','#1a7aff','#22d060'][i%3],rough=.05,coat=1.,emit=.3))
def star3(R,r,m,d=5,n=5):P=[];[P.extend([(math.cos(math.pi/2+i*6.283/n)*R,math.sin(math.pi/2+i*6.283/n)*R),(math.cos(math.pi/2+(i+.5)*6.283/n)*r,math.sin(math.pi/2+(i+.5)*6.283/n)*r)]) for i in range(n)];return ext(P,d,m,bevel=min(1.6,d*.4),seg=4)
def heart(k,m,z=0):
    P=[]
    for i in range(48):t=i/48*6.283;P.append((16*math.sin(t)**3*k,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*k))
    return ext(P[::-1],9*k,m,z=z,bevel=3.4*k,seg=6)
def icon(i):
    g=GOLD()
    if i==0:
        with push(TR(0,0,0,.42,0,.0)):
            box(0,0,0,42,30,4,mat('#2f9a44',rough=.6),bevel=1.6);w=mat('#ffffff',rough=.4,emit=.2);z=2.2
            for a,b in(((-18,-12),(18,-12)),((-18,12),(18,12)),((-18,-12),(-18,12)),((18,-12),(18,12)),((0,-12),(0,12))):cap((*a,z),(*b,z),.6,.6,w)
            torus(0,0,z,5.4,.6,w);[ [cap((s*18,y,z),(s*18,y,z+9),.9,.9,w) for y in(-5,5)]+[cap((s*18,-5,z+9),(s*18,5,z+9),.9,.9,w)] for s in(-1,1)];football(7,-3,z+4.4,4.4)
    elif i==1:
        with push(TR(0,0,-17,0,0,.2,1.1)):spike(0)
    elif i==2:
        with push(TR(0,0,0,0,.2,.0,.82)):saw(0)
    elif i==3:football(0,0,0,18)
    elif i==4:
        with push(TR(1,0,-47.5,0,0,0,1.36)):draw('capitano',legs=((0,0),(0,0)),arms=((.2,.2),(-.2,-.2)),face='smile')
    elif i in(5,14):
        lathe([(0,8.6),(9.8,9.4),(10.6,13.4),(11.6,17.4),(10.8,17.4),(9.6,10),(6,2),(2.6,-4),(2.2,-8),(5.4,-11),(5.4,-12),(0,-12)][::-1],g,rot=(0,0,0),sub=1);lathe([(11.8,17.6),(11.2,9),(8,1.4),(3,-4.6),(2.2,-9),(6,-12)],g,sub=1);[torus(s*12.4,0,8.4,5.6,1.5,g,rot=(math.pi/2,0,0)) for s in(-1,1)];cyl(0,0,-15,8.4,6,mat('#3a1c10',rough=.3,coat=.8),bevel=1.);box(0,-8.4,-15,8,1,3,g,bevel=.3)
        with push(TR(0,-9.6,8,0,0,0)):star3(5.4,2.3,mat('#ffffff',rough=.2,emit=.35),2)
    elif i==6:
        s=STEEL();tube([(-8,0,0),(-8,0,8),(-5.6,0,14),(0,0,16.4),(5.6,0,14),(8,0,8),(8,0,0)],2.6,s);box(0,0,-6.4,28,11,21,g,bevel=3.4,seg=5);k=mat('#2a0c16',rough=.4);cyl(0,-5.6,-4,3.4,1.6,k,rot=(math.pi/2,0,0));box(0,-5.8,-9.6,2.8,1.4,8,k,bevel=.5)
    elif i==7:
        P=[]
        for q in range(8):
            for da,rr in((-.24,13),(-.17,18.5),(.17,18.5),(.24,13)):a=q/8*6.283+da;P.append((math.cos(a)*rr,math.sin(a)*rr))
        ext(P,9,mat('#b4c2da',rough=.22,metal=1.),bevel=1.3);cyl(0,-1.4,0,10.4,9,mat('#e4ebf8',rough=.2,metal=1.),rot=(math.pi/2,0,0),bevel=1.4);cyl(0,-3,0,5.2,8,mat('#3a1030',rough=.3,coat=.8),rot=(math.pi/2,0,0),bevel=.8)
    elif i==8:heart(1.12,mat('#ff2a50',rough=.16,coat=1.),z=2)
    elif i==9:
        with push(TR(0,0,0,.35,0,0)):
            box(0,3,0,32,5,24,mat('#c88a4a',rough=.4,coat=.5),bevel=2.3);[ell(x,-.4,z,4.2,2.2,4.2,mat(c,rough=.12,coat=1.)) for x,z,c in((-10,6,'#ff3a4a'),(0,7,'#ffc21c'),(10,6,'#2f9aff'),(-9,-5,'#2fd070'))]
        with push(TR(5,-6,-3,0,.75,0)):cap((0,0,-17),(0,0,4),1.7,2.1,mat('#a8122a',rough=.3,coat=.8));cyl(0,0,6.4,2.7,5,STEEL());tube([(0,0,9),(0,0,13.4),(1,0,18.4)],[2.8,3.2,.3],mat('#ffc21c',rough=.4,coat=.5))
    elif i in(10,11,12):
        c={10:'#ffc02a',11:'#dfe6f2',12:'#d8834a'}[i];m=mat(c,rough=.2,metal=1.)
        for s in(-1,1):ext([(s*2,20),(s*11,20),(s*4.6,2),(-s*3.4,2)][::s],1.6,mat('#c8182e' if s<0 else '#ffb41c',rough=.6,sheen=.5),y=1+s,bevel=.3)
        cyl(0,-1,-5,13.6,4.4,m,rot=(math.pi/2,0,0),bevel=1.5);torus(0,-3.4,-5,11.2,.9,mat(dk(c,.25),rough=.25,metal=1.),rot=(math.pi/2,0,0));text('10',10.5,2,mat(lt(c,.4),rough=.2,metal=.6),y=-3.8,z=-5,bevel=.5)
    elif i==13:star3(19,8.8,mat('#ffc21c',rough=.18,metal=.4,coat=1.,emit=.12),8)
    elif i==15:
        P=[(3,20),(-11,-1),(-2,-1),(-5,-20),(11,4),(2,4)];ext(P,7,mat('#ffd21c',rough=.18,coat=1.,emit=.25),bevel=1.5)
def coin(a):
    with push(TR(0,0,0,0,0,a)):
        g=mat('#ffc02a',rough=.2,metal=1.);cyl(0,0,0,12,3.4,g,rot=(math.pi/2,0,0),bevel=.9)
        for s in(-1,1):torus(0,s*1.9,0,10.4,.8,mat('#fff0a8',rough=.2,metal=.8),rot=(math.pi/2,0,0));text('?',13,1.2,mat('#a8122a',rough=.3,coat=.6),y=s*2.1,rot=(math.pi/2,0,0 if s<0 else math.pi),bevel=.25)
def small():
    go('ball',40,40,0,0,4,lambda:football(0,0,0,15.4),front=.4);go('ball_big',40,40,0,0,10,lambda:football(0,0,0,15.4),ol=5,front=.2);go('goldball',40,40,0,0,4,lambda:football(0,0,0,15.4,c1='#ffd23a',c2='#b0580a',cs='#fff0b0',metal=.55,rough=.2,emit=.12),front=.4)
    go('orb',48,48,0,0,4,lambda:orb(0),front=.7);go('gorb',48,48,0,0,4,lambda:orb(1),front=.7);go('pad',48,24,0,7,4,pad);go('spoon',88,32,0,0,4,spoon,ol=2.6);go('goal',208,192,0,0,3,goal,ol=2.2,spp=40);go('rollball',48,48,0,0,4,rollball,front=.6);go('fireball',40,40,0,0,4,fireball,front=.5);go('ropeend',28,32,0,2,4,ropeend)
def sheets():
    o=Image.new('RGBA',(1536,384))
    for i in range(16):o.paste(go('_i',48,48,0,0,4,lambda:icon(i),spp=48,front=.25),(i%8*192,i//8*192))
    o.save(FO+'icons.png');o=Image.new('RGBA',(12*112,112))
    for i in range(12):o.paste(go('_i',28,28,0,0,4,lambda:coin(i/12*6.283),spp=32,front=.3),(i*112,0))
    o.save(FO+'segreto.png');o=Image.new('RGBA',(512,64));Y,X=np.mgrid[0:64,0:64];r=np.hypot(X-31.5,Y-31.5)/30
    q=lambda a:Image.fromarray(np.dstack([np.full((64,64,3),255,'uint8'),(np.clip(np.nan_to_num(a),0,1)*255).astype('uint8')]),'RGBA');o.paste(q(np.clip(1-r,0,1)**1.1*1.25),(0,0))
    P=lambda f,ol=2:go('_i',24,24,0,0,64/24,f,spp=48,ol=ol,front=.4)
    o.paste(P(lambda:star3(10.4,4.9,mat('#ffffff',rough=.3,emit=.45),4)),(64,0));o.paste(P(lambda:football(0,0,0,9.6)),(128,0));o.paste(P(lambda:heart(.62,mat('#ff2a50',rough=.16,coat=1.),z=1)),(192,0))
    def pizza():
        ext([(-9.6,7),(9.6,7),(0,-10.6)][::-1],2.4,mat('#ffc23a',rough=.35,coat=.5),bevel=.6);cap((-9.6,0,7.6),(9.6,0,7.6),2.4,2.4,mat('#d08a3a',rough=.6));[ell(x,-1.4,z,2.3,.8,2.3,mat('#d8240e',rough=.3,coat=.5)) for x,z in((-3.6,3.4),(3.8,3.2),(0,-3))];[ell(x,-1.6,z,1.5,.4,.8,mat('#3aa02a',rough=.4),rot=(0,a,0)) for x,z,a in((.4,4.6,.5),(-1.4,-6,1.),(2.2,-.8,2.))]
    o.paste(P(pizza),(256,0))
    def leaf():
        for s in(-1,1):ell(s*3.4,0,1,2.6,1.,6.4,mat('#ffd23a',rough=.25,metal=.7),rot=(0,s*.5,0))
        ell(0,-.6,3,2.4,1.,6.8,mat('#ffe27a',rough=.25,metal=.7));cap((0,0,-9),(0,0,0),.6,.6,mat('#b07a10',metal=.7,rough=.3))
    o.paste(P(leaf),(320,0));f=np.exp(-(np.abs(X-31.5)/1.9)**1.05)*np.clip(1-np.abs(Y-31.5)/30,0,1)+np.exp(-(np.abs(Y-31.5)/1.9)**1.05)*np.clip(1-np.abs(X-31.5)/30,0,1)+np.clip(1-r*2.4,0,1)**1.5;o.paste(q(f),(384,0));o.paste(P(lambda:(cyl(0,0,0,9.6,3,GOLD(),rot=(math.pi/2,0,0),bevel=.9),torus(0,-1.7,0,7.8,.7,mat('#fff0a8',metal=.7,rough=.2),rot=(math.pi/2,0,0)),box(0,-1.9,0,2.2,1,8,mat('#c97a0a',metal=.8,rough=.3),bevel=.3))),(448,0));o.save(FO+'parts.png')
    n=192;Y,X=np.mgrid[0:n,0:n];r=np.hypot(X-95.5,Y-95.5)/95.5;v=np.clip(1-r,0,1);a=np.clip(.62*v**2.2+.38*v**5,0,1);a=a+np.random.default_rng(1).uniform(-.5,.5,a.shape)/255*(a>0);Image.fromarray(np.dstack([np.full((n,n,3),255,'uint8'),(np.clip(a,0,1)*255).astype('uint8')]),'RGBA').save(FO+'glow.png')
def boss():
    for m in range(3):go(f'boss{m}',184,184,0,10,3,lambda:bossball(m),ol=3.4,spp=48,sc=2.6)
if __name__=='__main__':
    reset()
    for a in sys.argv[1:]:
        if a.startswith('port'):port(a.split(':')[1] if ':' in a else list(PCOL))
        else:globals()[a]()
