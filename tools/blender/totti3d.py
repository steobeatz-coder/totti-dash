from lib import *
from PIL import Image,ImageDraw
SKIN='#eba878'
SK={
 'capitano':dict(shirt='#a8122a',trim='#ffb41c',shorts='#f6f1e8',socks='#a8122a'),
 'gladiatore':dict(shirt='#8a5226',trim='#d9a441',shorts='#8a1424',socks='#8a5226',acc='helmet'),
 'imperatore':dict(shirt='#f8f2e6',trim='#8b1fa0',shorts='#e8dcc4',socks='#d9a441',acc='wreath'),
 'oro':dict(shirt='#f7b61e',trim='#fff0a0',shorts='#e0931a',socks='#f7b61e',acc='crown',skin='#ffc850',hair='#c97a10',gold=1),
 'spaziale':dict(shirt='#3a1488',trim='#27e8ff',shorts='#1a0c3c',socks='#ff3ea5',acc='visor',hair='#ff3ea5'),
 'ragno':dict(shirt='#3f1a6e',trim='#b8f03c',shorts='#1c1030',socks='#3f1a6e',acc='visor2'),
}
def face_dec(face,beard,W=512):          # barba e bocca dipinte, proiettate sul viso (visto di fronte)
    im=Image.new('RGBA',(W*2,W*2),(0,0,0,0));d=ImageDraw.Draw(im);k=W*2/20.;c=W
    def P(x,z):return (c+x*k,c-z*k)
    def el(x,z,rx,rz,col):a,b=P(x-rx,z+rz);e,f=P(x+rx,z-rz);d.ellipse([a,b,e,f],fill=col)
    if beard:
        b=tuple(int(beard[i:i+2],16) for i in(1,3,5));bb=(*b,170)
        q=Image.new('RGBA',im.size,(0,0,0,0));qd=ImageDraw.Draw(q);a,bz=P(-8.8,-.8);e,f=P(8.8,-12);qd.ellipse([a,bz,e,f],fill=bb);a,bz=P(-5.2,1.6);e,f=P(5.2,-4.4);qd.ellipse([a,bz,e,f],fill=(0,0,0,0))
        a,bz=P(-3.6,-2.0);e,f=P(3.6,-5.4);qd.ellipse([a,bz,e,f],fill=bb)
        from PIL import ImageFilter
        im.alpha_composite(q.filter(ImageFilter.GaussianBlur(k*.35)));d=ImageDraw.Draw(im)
    z=-4.6
    if face=='smile':
        a,b=P(-3.7,z+3.0);e,f=P(3.7,z-2.9);d.chord([a,b,e,f],0,180,fill=(70,10,24,255));a,b=P(-3.2,z+2.6);e,f=P(3.2,z-1.3);d.chord([a,b,e,f],4,176,fill=(255,255,255,255));el(.2,z-2.2,1.7,.7,(240,96,110,255))
    elif face=='open':el(0,z-.5,2.1,2.3,(70,10,24,255));el(0,z-1.6,1.4,1.,(240,96,110,255))
    elif face=='dead':el(0,z-.6,2.9,2.4,(70,10,24,255));el(.6,z-2.6,1.6,1.9,(255,120,135,255))
    elif face=='focus':a,b=P(-2.8,z+1.6);e,f=P(2.8,z-1.4);d.arc([a,b,e,f],200,340,fill=(90,30,26,255),width=int(k*.75))
    else:a,b=P(-3,z+1.9);e,f=P(3,z-.9);d.arc([a,b,e,f],20,160,fill=(90,30,26,255),width=int(k*.7))
    for s in(-1,1):
        q=Image.new('RGBA',im.size,(0,0,0,0));a,b=P(s*6.4-1.7,-1.9+1.2);e,f=P(s*6.4+1.7,-1.9-1.2);ImageDraw.Draw(q).ellipse([a,b,e,f],fill=(255,90,80,70));im.alpha_composite(q)
    return im.resize((W,W),Image.LANCZOS)
DEC={}
def num_dec(col):
    from PIL import ImageFont
    im=Image.new('RGBA',(256,256),(0,0,0,0));d=ImageDraw.Draw(im);f=ImageFont.truetype(PROJ+'assets/fonts/title.ttf',120);d.text((128,128),'10',font=f,fill=col,anchor='mm');return im
def dec(k,f,*a):
    if k not in DEC:DEC[k]=f(*a)
    return DEC[k]
def limb(o,a1,l1,a2,l2):
    k=(o[0]+math.sin(a1)*l1,o[1],o[2]-math.cos(a1)*l1);return k,(k[0]+math.sin(a2)*l2,k[1],k[2]-math.cos(a2)*l2)
def L3(a,b,t):return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def human(sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',thumb=False,blink=False,hairb=0,yaw=-.62,tilt=0.,look=0.):
    """stessi parametri della versione 2D. x avanti, z in alto, -y verso la camera."""
    g=sk.get('gold');met=1. if g else 0.
    def M_(c,**k):
        if g:k.update(metal=1.,rough=.22,coat=0,sheen=0,sss=0,bump=0)
        return mat(c,**k)
    sn=sk.get('skin',SKIN);skin=M_(sn,rough=.42,sss=.12,coat=.25);cl=lambda c:M_(c,rough=.7,sheen=.35,bump=.08,bscale=3.)
    sh,tr=cl(sk['shirt']),M_(sk['trim'],rough=.5,emit=sk.get('temit',0));shorts=cl(sk['shorts']);sock=cl(sk['socks']);boot=M_('#17171f' if not g else '#fff0b0',rough=.25,coat=.6);sole=M_('#f2f2f6' if not g else '#fff6d0',rough=.4)
    hc=sk.get('hair','#6e3d1a');hairm=M_(hc,rough=.42,coat=.25);hair2=M_(lt(hc,.16),rough=.38,coat=.3);hair3=M_(dk(hc,.3),rough=.5)
    HX,HZ=-1.,11.6-dy
    with push(TR(0,0,0,0,tilt,yaw)):
        # ---- gambe
        for i,s in((1,1),(0,-1)):
            a=legs[i];o=(HX,s*2.9,HZ);k,f=limb(o,a[0],4.7,a[1],4.9)
            cap(o,k,2.7,2.3,skin);tube([o,L3(o,k,.45),L3(o,k,.86)],[3.5,3.6,3.75],shorts,nu=24);torus(*L3(o,k,.88),3.5,.38,tr,rot=(0,-a[0],0),nu=28,nv=8) if not sk.get('plain') else None
            cap(k,f,2.25,1.95,skin);m0=L3(k,f,.22);tube([m0,L3(k,f,.6),L3(k,f,1.02)],[2.35,2.45,2.1],sock,nu=22);torus(*L3(k,f,.27),2.3,.42,tr,rot=(0,-a[1],0),nu=28,nv=8)
            an=a[1]*.45
            with push(TR(f[0],f[1],f[2]-.5,0,-an,0)):ell(1.5,0,-.5,3.9,2.25,1.75,boot,f=lambda x,y,z:(x,y*(1-.12*max(0,-x)),max(z,-.62)));ell(1.6,0,-1.45,4.0,2.3,.55,sole);[ell(q,0,-1.9,.55,.6,.5,sole,nu=12,nv=8) for q in(-.9,3.9)]
        # ---- busto
        lx=lean*3;tz=21.5-dy
        def B(t):return (HX+(lx-HX*.4)*t,HZ+(tz+5.8-HZ)*t)
        S=[(-.06,4.9,5.4),(.05,5.1,5.8),(.3,4.75,5.5),(.62,5.1,6.2),(.84,4.7,6.3),(.95,3.6,5.3),(1.03,2.2,3.0)]
        em=empty(ST[-1]@TR(B(.62)[0],0,B(.62)[1],0,0,0));num=[] if sk.get('nonum') else [(dec('n'+sk['trim'],num_dec,sk['trim']),em,8.,8.)]
        shd=mat(sk['shirt'],rough=.7 if not g else .22,metal=met,sheen=0 if g else .35,bump=0 if g else .08,bscale=3.,decal=num) if num else sh
        loft([(B(t)[0],0,B(t)[1],a,b) for t,a,b in S],shd)
        torus(B(.0)[0],0,B(.0)[1]+.3,1,.07,tr,sx=4.95,sy=5.6,flat=9.);torus(B(.98)[0]+.2,0,B(.98)[1],2.6,.75,tr,sx=1.05,sy=1.2)
        ell(HX,0,HZ+.2,4.9,5.5,2.6,shorts)
        # ---- testa
        cx,cz=-.3+lean*4,34.9-dy;H=TR(cx,0,cz,0,-lean*.10,sk.get('hyaw',-.26))
        with push(H):
            de=empty(ST[-1]@TR(1.2,0,0));fd=dec('f'+face+str(sk.get('beard',hc)),face_dec,face,None if sk.get('nobeard') else sk.get('beard',hc))
            hm=mat(sn,rough=.42 if not g else .22,metal=met,sss=0 if g else .12,coat=0 if g else .25,decal=[(fd,de,20.,20.)])
            ell(1.2,0,-.9,8.7,8.5,9.0,hm,nu=56,nv=40,f=lambda x,y,z:(x*(1-.10*max(0,-z)),y*(1-.20*max(0,-z)**1.5),z*(1+.04*max(0,-z))))
            for s in(-1,1):ell(-.2,s*8.3,-1.4,1.3,1.2,2.1,skin,nu=20,nv=14)
            ell(9.9,0,-2.0,1.25,1.25,1.1,skin,nu=24,nv=16)                     # naso
            # occhi
            for s in(-1,1):
                ex,ey,ez=8.45,s*3.4,.1
                if face=='dead':
                    for q in(-1,1):cap((ex+.75,ey-1.5,ez-1.5*q),(ex+.75,ey+1.5,ez+1.5*q),.48,.48,M_('#1a0c14',rough=.3))
                    continue
                if blink:tube([(ex+.8,ey-1.9,ez-.2),(ex+1.1,ey,ez-.8),(ex+.8,ey+1.9,ez-.2)],.42,M_('#3b2010'));continue
                with push(TR(ex,ey,ez,0,0,s*.30)):
                    ell(0,0,0,1.15,2.15,2.65,mat('#ffffff',rough=.12,coat=1.));ell(.74,-s*.35+look*2,-.1,.62,1.42,1.85,mat(sk.get('iris','#2f7ab8'),rough=.1,coat=1.));ell(1.02,-s*.35+look*2,-.1,.42,.82,1.15,mat('#0a0c16',rough=.08,coat=1.));ell(1.28,-s*.35-.55,.75,.2,.48,.52,mat('#ffffff',emit=1.2),nu=14,nv=10)
                br={'focus':-.42,'open':.30,'smile':.18}.get(face,.06);z0=ez+3.3+(.7 if face in('open','smile') else 0)
                tube([(ex+.9,ey-s*1.9,z0+br*1.7),(ex+1.35,ey,z0+.45),(ex+.55,ey+s*2.1,z0-br*1.6)],[.62,.72,.45],hair3,nu=12)
            hair(sk,hairm,hair2,hair3,hairb);acc(sk,M_,hairb)
        # ---- braccia
        for i,s in((1,1),(0,-1)):
            a=arms[i];o=(B(.86)[0],s*6.0,B(.86)[1]-.2);up=max(0,min(1,(abs(a[1])-1.9)/.8));k,h=limb(o,a[0],4.8+up*.9,a[1],4.9+up*1.6);k=(k[0],k[1]+s*(1.0+up*3.4),k[2]);h=(h[0],h[1]+s*(.5+up*(7.2 if not(thumb and s<0) else 0)),h[2])
            if thumb and s<0:k=(k[0]+1,-9.5,k[2]-1);h=(8.6,-5.2,cz-7.6)
            cap(k,h,1.75,1.55,skin);tube([o,L3(o,k,.5),L3(o,k,1.02)],[2.5,2.55,2.6],sh,nu=24);torus(*L3(o,k,1.0),2.35,.42,tr,rot=(0,-a[0],0),nu=28,nv=8)
            if sk.get('band',1) and s<0 and not g:torus(*L3(o,k,.55),2.35,.5,mat('#ffffff',rough=.5),rot=(0,-a[0],0),nu=28,nv=8,flat=2.2)
            d=Vector(h)-Vector(k);d.normalize();p=Vector(h)+d*1.0;ell(*p,2.05,1.75,2.05,skin,nu=24,nv=16)
            if thumb and s<0:cap(tuple(p+Vector((.2,-.3,1))),tuple(p+Vector((.5,-.4,3.6))),.8,.75,skin)
            else:ell(p.x+.9,p.y-s*.9,p.z+1.0,.9,.75,1.1,skin,nu=14,nv=10)
        if sk.get('cape'):cape(sk,B,lean,hairb)
def hair(sk,m,m2,m3,hb):
    if sk.get('nohair'):return
    ell(-1.5,0,1.2,9.7,9.75,9.5,m3,nu=48,nv=32,f=lambda x,y,z:(x*(1-.16*max(0,x)*max(0,-z+.25)*3),y,z))
    r=random.Random(sk.get('hseed',5));b=hb*.75;U=lambda k:r.uniform(-k,k)
    # ciocche grosse pettinate all'indietro, tenute dalla fascetta
    for j,(a,w,h,mm) in enumerate([(-1.12,2.5,.2,m),(-.78,2.7,.9,m2),(-.44,2.9,1.5,m),(-.12,3.1,2.0,m),(.2,2.9,1.7,m2),(.5,2.9,1.4,m),(.82,2.6,.8,m),(1.14,2.5,.2,m2)]):
        ca,sa=math.cos(a),math.sin(a)
        P=[(6.3*ca-1.0,sa*8.0,6.5-1.5*sa*sa),(3.4*ca-1.4,sa*8.8,8.5+h*.8-2.4*sa*sa+U(.3)),(-3.6,sa*9.3+U(.6),9.4+h*.6-3.0*sa*sa),(-8.6-b*.3,sa*8.9+U(.6),5.2+U(.8)-1.5*sa*sa),(-11.0-b*.9,sa*8.0,-.2+U(.8)),(-10.8-b*1.7,sa*7.8+U(.6),-5.6+b*.5+U(.9)),(-12.9-b*2.3,sa*8.4,-9.2+b*1.0+U(1.))]
        tube(P,[1.5,w,w+.35,w+.2,w-.1,w*.68,.25],mm,nu=16,k=6)
    for s in(-1,1):          # lati: onde fino alle spalle, punte in fuori
        for q,(x,l,w) in enumerate([(2.7,.0,1.7),(.1,1.6,2.0),(-2.8,2.4,2.2),(-5.8,2.9,2.3)]):
            P=[(x+1.2,s*8.0,5.4),(x,s*9.6,2.2),(x-1.1-b*.3,s*(10.1+.2*q),-1.8),(x-1.2-b*.9,s*(9.5+.2*q),-5.4-l*.6),(x-2.9-b*1.5,s*(10.3+.3*q),-8.0-l+b*.5)];tube(P,[1.0,w,w*1.02,w*.72,.22],[m,m2,m,m3][q],nu=14,k=6)
    for j,y in enumerate((-6.,-3.,0.,3.,6.)):P=[(-8.8,y,2),(-11.2-b*.5,y*1.08,-2.4),(-10.9-b*1.2,y*1.05,-6.6+b*.3),(-13.2-b*2.1,y*1.2,-10.0+b*.8+U(.8))];tube(P,[2.4,2.5,1.8,.22],[m,m3,m2,m,m3][j],nu=14,k=6)
    if sk.get('acc') is None and not sk.get('noband'):torus(-1.0,0,4.7,1,.085,mat('#15151d',rough=.35,coat=.4),rot=(0,-.26,0),sx=9.7,sy=9.75,flat=10.5)
def acc(sk,M_,hb):
    a=sk.get('acc');gold=mat('#f0b030',rough=.24,metal=1.);
    if a=='helmet':
        ell(-1,0,2.2,10.9,10.8,10.4,gold,nu=56,nv=40,f=lambda x,y,z:(x,y,max(z,-.12+.75*max(0,-x)*-1)));torus(-1,0,1.6,1,.075,gold,sx=11.3,sy=11.2,flat=11.);
        for s in(-1,1):ext([(-3,2),(5.4,2),(5.0,-6),(1.5,-9),(-1.5,-5)],1.1,gold,y=s*9.9,bevel=.4)
        box(9.6,0,2.0,1.2,2.2,6.,gold,bevel=.5)
        for i in range(30):t=i/29;an=-.35+t*2.55;x,z=math.cos(an)*11.2-1,math.sin(an)*10.9+2.2;l=5.4+1.3*math.sin(t*3.1);cap((x,0,z),(x+math.cos(an+hb*.06)*l,0,z+math.sin(an)*l),1.05,1.35,mat('#d01c34' if i%2 else '#a8122a',rough=.8,sheen=.6),nu=10)
        tube([(math.cos(q)*11.4-1,0,math.sin(q)*11.1+2.2) for q in np.linspace(-.35,2.2,9)],1.25,gold)
    elif a=='wreath':
        for i in range(26):
            t=i/26*6.283;s=1 if i%2 else -1;q=mat('#f5c02c' if i%3 else '#ffe27a',rough=.28,metal=1.);ell(math.cos(t)*9.9-.8,math.sin(t)*10.1,4.6+s*1.0-math.cos(t)*.9,.55,2.3,1.15,q,rot=(s*.45,0,t),nu=18,nv=12)
        torus(-.8,0,4.5,1,.05,gold,rot=(0,.09,0),sx=9.7,sy=9.9,flat=8)
    elif a=='crown':
        g=mat('#ffd23c',rough=.16,metal=1.);torus(-1,0,6.6,8.1,.9,g,flat=1.9)
        for i in range(8):
            t=i/8*6.283+.39;x,y=math.cos(t)*8.1-1,math.sin(t)*8.1;cap((x,y,7),(x*1.08,y*1.1,13.2),1.9,.35,g,nu=12);ell(x*1.09,y*1.11,13.8,1.1,1.1,1.1,g,nu=16,nv=10);ell(x*1.09,y*1.09,6.6,.8,.8,.95,mat(['#ff2a4a','#2a8aff'][i%2],rough=.05,coat=1.,emit=.35),nu=14,nv=10)
    elif a in('visor','visor2'):
        c='#27e8ff' if a=='visor' else '#b8f03c'
        V=[];n=24
        for i in range(n+1):
            t=-1.25+2.5*i/n
            for z,k in((3.6,1.),(3.9,1.06),(-1.7,1.1),(-2.0,1.02)):V.append((math.cos(t)*10.4*k-.2,math.sin(t)*10.2*k,z*(1-.35*abs(t/1.25)**3)))
        F=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(n) for j in range(4)];obj(V,F,mat(c,rough=.05,coat=1.,emit=1.5),M=ST[-1].copy())
        torus(-.6,0,1.2,1,.05,mat('#8892b0',metal=1.,rough=.3),sx=10.4,sy=10.4,flat=14)
def cape(sk,B,lean,hb):
    n,mv=14,12;V=[]
    for i in range(n+1):
        u=i/n;y=-6.6+13.2*u
        for j in range(mv+1):
            v=j/mv;V.append((B(.93)[0]-4.0-v*(4.5+hb*2.2+lean*4)-1.2*math.sin(u*9+v*3)*v,y*(1+.45*v),B(.93)[1]+.6-v*(15.5-hb*.9)+.9*math.sin(u*7)*v))
    F=[(i*(mv+1)+j,(i+1)*(mv+1)+j,(i+1)*(mv+1)+j+1,i*(mv+1)+j+1) for i in range(n) for j in range(mv)];obj(V,F,mat('#8b1fa0',rough=.55,sheen=.8),M=ST[-1].copy(),sub=1,solid=.6)
if __name__=='__main__':
    import time;reset();T0=time.time()
    P=[dict(legs=((.35,.1),(-.2,-.1)),arms=((.7,1.5),(-.9,-.5)),face='smile'),dict(legs=((1.05,.5),(-1.05,-1.9)),arms=((-1.1,.3),(1.1,2.5)),dy=-1.4,lean=.6,face='focus',hairb=2)]
    for q,sk in enumerate(sys.argv[1:] or ['capitano']):
        for i,p in enumerate(P):
            clear();human(dict(SK[sk],id=sk),**p);studio();camera(0,24,64,64,ppu=8);t=time.time();render(OUT+f't_{sk}{i}.png',48);print(sk,i,'build',round(t-T0,1),'render',round(time.time()-t,1));T0=time.time()
