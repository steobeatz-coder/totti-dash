from styles3d import *
from chars import outline
import time
PH=(1+5**.5)/2;ICO=[]
for a in(-1,1):
    for b in(-PH,PH):ICO+=[Vector((0,a,b)).normalized(),Vector((a,b,0)).normalized(),Vector((b,0,a)).normalized()]
def football(x,y,z,r,c1='#f6f3ec',c2='#1c1a26',cs='#8a8694',rough=.32,metal=0.,emit=0.,rot=(.35,.2,.3),nu=150,nv=100,coat=.5,e2=0.):
    R_=Euler(rot).to_matrix();P=np.array([tuple(R_@v) for v in ICO]);V,F=_sphere_(nu,nv);A=np.array(V);D=np.sort(A@P.T,1);d1=D[:,-1];sm=D[:,-1]-D[:,-2]
    pe=np.clip((d1-.918)/.004+.5,0,1);sg=1-np.clip((sm-.024)/.010+.5,0,1);sg=np.maximum(sg*(d1<.918),np.clip(1-np.abs(d1-.918)/.010,0,1));k=1-.022*sg
    m=mat(c1,rough=rough,metal=metal,coat=coat);key='fb'+c1+c2+cs+str((rough,metal,emit,e2,coat))
    if key in MATS:m=MATS[key]
    else:
        m=bpy.data.materials.new('fb');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];I=b.inputs;I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12
        a=[nt.nodes.new('ShaderNodeAttribute') for _ in(0,1)];a[0].attribute_name='d1';a[1].attribute_name='sm'
        def rng(o,lo,hi):q=nt.nodes.new('ShaderNodeMapRange');q.clamp=True;q.inputs[1].default_value=lo;q.inputs[2].default_value=hi;nt.links.new(o,q.inputs[0]);return q.outputs[0]
        def mx(f,A_,B_):
            q=nt.nodes.new('ShaderNodeMix');q.data_type='RGBA';nt.links.new(f,q.inputs[0])
            for s_,v in((6,A_),(7,B_)):
                if isinstance(v,str):q.inputs[s_].default_value=(*srgb(v),1)
                else:nt.links.new(v,q.inputs[s_])
            return q.outputs[2]
        c=mx(rng(a[0].outputs['Fac'],.916,.920),mx(rng(a[1].outputs['Fac'],.030,.022),c1,cs),c2);nt.links.new(c,I['Base Color'])
        if emit or e2:nt.links.new(c,I['Emission Color']);I['Emission Strength'].default_value=max(emit,e2)
        MATS[key]=m
    o=obj((A*k[:,None]*r).tolist(),F,m,M=ST[-1]@TR(x,y,z))
    for n,v in(('d1',d1),('sm',sm)):o.data.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',v.astype('f'))
    return o
from lib import _sphere as _sphere_
def crystal(x,z0,h,r,m,tilt=0.,n=6,y=0,a0=.3):
    V=[(math.cos(a0+q/n*6.283)*r*k,math.sin(a0+q/n*6.283)*r*k,zz) for k,zz in((.82,0),(1.,h*.62)) for q in range(n)]+[(0,0,h)];F=[(q,(q+1)%n,(q+1)%n+n,q+n) for q in range(n)]+[(q+n,(q+1)%n+n,2*n) for q in range(n)];return obj(V,F,m,smooth=False,M=ST[-1]@TR(x,y,z0,0,tilt,0),bevel=.35,seg=2)
def flame(x,z,h,w,y=0,seed=1):
    r=random.Random(seed)
    for j,(dx,k) in enumerate(((0,1.),(-.42,.72),(.42,.70),(-.18,.86),(.2,.84))):tube([(x+dx*w,y-j*.4,z),(x+dx*w*1.5,y-j*.4,z+h*k*.32),(x+dx*w*.7+r.uniform(-1,1),y-j*.4,z+h*k*.68),(x+dx*w*1.2,y-j*.4,z+h*k)],[w*.42,w*.62*k,w*.36*k,.05],flame_mat(),nu=16)
def neon(c,k=.92):return mat(dk(c,.8),rough=.35,emit=k,ecol=c)
STEEL=lambda:mat('#cfd8e6',rough=.2,metal=1.)
TILE=[0]
def GOLD():return mat('#ffb826',rough=.28,metal=.15,coat=.8) if TILE[0] else mat('#ffc638',rough=.2,metal=.72,coat=.5)
def spike(t):
    if t==0:
        o,w=mat('#ff5a0c',rough=.3,coat=.6),mat('#fbfaf6',rough=.35,coat=.4)
        with push(TR(0,0,0,0,0,.5)):box(0,0,1.7,24,24,3.4,o,bevel=1.2)
        R=lambda z:9.6-(z-3)*.272
        for a,b,m in((3,9,o),(9,14.5,w),(14.5,20,o),(20,24.5,w),(24.5,31.6,o)):lathe([(R(a),a),(R(a)+.25,a+.3),(R(b)+.25,b-.3),(R(b),b)],m)
        ell(0,0,31.6,1.9,1.9,1.5,o)
    elif t==1:
        cyl(0,0,1.6,12,3.2,mat('#565066',rough=.35,metal=.8));cyl(0,0,8,5.6,11,mat('#d01a2e',rough=.3,coat=.7));[torus(0,0,z,5.6,.9,GOLD()) for z in(4.2,8.4,12.6)];flame(0,13,19,9)
    elif t==2:
        box(0,0,1.9,29,9,3.8,mat('#a01224',rough=.35,coat=.5),bevel=1.1);box(0,0,3.9,29.4,9.4,1.1,GOLD(),bevel=.4)
        for x,h in((-9.6,22),(0,32),(9.6,22)):
            cap((x,0,3),(x,0,h-10),1.25,1.15,mat('#7a4418',rough=.6));torus(x,0,h-10.4,1.5,.7,GOLD());V=[(x,0,h),(x-3.4,0,h-7),(x,-1.7,h-7.5),(x+3.4,0,h-7),(x,1.7,h-7.5),(x,0,h-11.5)];obj(V,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],STEEL(),smooth=False,M=ST[-1].copy(),bevel=.15,seg=2)
    elif t==3:
        def tri(s,z,r=.0):return [(-15.4*s,z+1.4*(1-s)*8),(15.4*s,z+1.4*(1-s)*8),(1.*s,z+29.4*s+(1-s)*9),(-1.*s,z+29.4*s+(1-s)*9)]
        ext(tri(1.,2),3.4,mat('#e01a2c',rough=.28,coat=.7),bevel=1.2);ext(tri(.70,2.2),1.2,mat('#ffe08a',rough=.4),y=-1.9,bevel=.4);k=mat('#16141e',rough=.4);cap((0,-2.8,20),(0,-2.8,14.6),1.5,1.05,k);ell(0,-2.8,10.2,1.5,.9,1.5,k)
        for x in(-10,10):box(x,0,1.5,3,8,3,mat('#4a4a5a',metal=.7,rough=.4),bevel=.6)
    elif t==4:
        w=mat('#f8f4ec',rough=.35,coat=.4);cap((0,0,2),(0,0,31),1.35,1.2,w)
        for s,c,z in((-1,'#ffb41c',30),(1,'#d0182e',27)):
            V=[];n=8
            for i in range(n+1):u=i/n;V+=[(s*(1+u*13.4),math.sin(u*5+s)*1.4*u,z-u*6.2),(s*(1+u*13.4),math.sin(u*5+s)*1.4*u,z-12.6+u*6.0)]
            obj(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],mat(c,rough=.6,sheen=.5),M=ST[-1].copy(),solid=.7)
        crystal(0,0,14,11,GOLD(),n=4,a0=.785);ell(0,0,31.6,1.8,1.8,1.8,GOLD())
    elif t==5:
        a,b,c=mat('#5ab4ff',rough=.08,coat=1.,emit=.35,ecol='#2a8aff'),mat('#2a78f0',rough=.1,coat=1.,emit=.3),mat('#d4f0ff',rough=.05,coat=1.,emit=.45,ecol='#8ad0ff');crystal(0,0,32,7.4,a);crystal(-9.6,0,19,4.8,b,-.2,y=-2);crystal(9.8,0,18,4.8,b,.22,y=-2);crystal(-4.6,0,13,3.4,c,-.12,y=-5);crystal(5.4,0,11,3.1,c,.16,y=-5)
    elif t==6:
        r=mat('#a01224',rough=.35,coat=.5);box(0,0,1.8,28,12,3.6,r,bevel=1.);box(0,0,4.4,20,10,2,GOLD(),bevel=.6)
        V=[(-7,-4,5),(7,-4,5),(7,4,5),(-7,4,5),(-4.6,-2.8,24),(4.6,-2.8,24),(4.6,2.8,24),(-4.6,2.8,24),(0,0,32)];obj(V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1)],mat('#ffdf94',rough=.45,bump=.1),smooth=False,M=ST[-1].copy(),bevel=.4);obj(V,[(4,5,8),(5,6,8),(6,7,8),(7,4,8),(4,7,6,5)],mat('#ff4a1c',rough=.25,metal=.6,emit=.5),smooth=False,M=ST[-1].copy(),bevel=.3)
        for z in(10,15,20):box(0,-4+(z-5)*.063,z,5.4,1.2,1.5,r,bevel=.3)
    elif t==7:
        def T3(s):return [(-14.6*s,0),(14.6*s,0),(0,30.5*s)]
        ext(T3(1.),2,mat('#1c0634',rough=.12,coat=1.),z=1,bevel=.6)
        for s,z,c,r_ in((.97,1.4,'#ff2d8e',1.35),(.52,5.2,'#27e8ff',1.05)):
            P=[(x,-2.2,y+z) for x,y in T3(s)];[cap(P[i],P[(i+1)%3],r_,r_,neon(c)) for i in range(3)]
        crystal(0,6.6,7,2.4,mat('#ffffff',emit=1.2),y=-2.4)
    elif t==8:
        a,b=mat('#a884e8',rough=.12,coat=1.,emit=.22,ecol='#8a5af0'),mat('#6a40b8',rough=.15,coat=1.,emit=.2);crystal(0,0,32,7.2,a,n=5);crystal(-9.4,0,17,4.8,b,-.2,n=5,y=-2);crystal(9.4,0,19,4.8,b,.18,n=5,y=-2);crystal(4.2,0,12,3.2,mat('#c4f060',rough=.1,coat=1.,emit=.8),.1,y=-6);crystal(-4.8,0,9,2.8,mat('#c4f060',rough=.1,coat=1.,emit=.8),-.1,y=-6)
    else:
        g=mat('#2fae5a',rough=.06,coat=1.,emit=.12,ecol='#4aff8a');V=[];n=14;r=random.Random(5);H=[22+9*((i%3)==0)+r.uniform(-5,2) for i in range(n)]
        lathe([(8.4,2),(8.4,14),(7.6,16)],g)
        for i in range(n):
            a,b=i/n*6.283,(i+1)/n*6.283;h=min(32,H[i]);obj([(8.2*math.cos(a),8.2*math.sin(a),13),(8.2*math.cos(b),8.2*math.sin(b),13),(7*math.cos((a+b)/2),7*math.sin((a+b)/2),h)],[(0,1,2)],g,smooth=False,M=ST[-1].copy(),solid=.9)
        s=mat('#8ae830',rough=.08,coat=1.,emit=.35,ecol='#6ad020')
        for x,y,q in((0,-3,1.),(-8,0,.7),(8,-1,.75),(-3,-7,.6),(4,-7,.55)):ell(x,y,1.2,7.5*q+2,5*q+1,4.4*q,s)
        [ell(x,-10,z,r_,r_,r_,s,nu=16,nv=10) for x,z,r_ in((-10,5,1.2),(9,7,1.),(2,5.4,.8))]
SAWC=[('#dfe6f0','#7a8aa4'),('#ffc83a','#b86a08'),('#e0a83a','#7a4a1c'),('#ff8a3a','#a83a10'),('#ffffff','#c8182e'),('#c4e6ff','#1f5fd0'),('#ffd040','#b01224'),('#ff2d8e','#5a12a8'),('#8af03a','#1f8a2a'),('#c8d0dc','#5a6074')]
def saw(t):
    a,b=SAWC[t];neon=t in(7,8);A=mat(a,rough=.2,metal=0 if t in(4,7,8) else 1.,coat=.6,emit=.55 if neon else 0);B_=mat(b,rough=.3,metal=.6 if not neon else 0,coat=.5,emit=.25 if neon else 0);P=[];n=10 if t!=9 else 8
    for i in range(n):
        q=i/n*2*math.pi
        if t==9:P+=[(math.cos(q-.24)*17,math.sin(q-.24)*17),(math.cos(q)*24,math.sin(q)*24),(math.cos(q+.24)*17,math.sin(q+.24)*17)]
        else:P+=[(math.cos(q-.20)*15.6,math.sin(q-.20)*15.6),(math.cos(q+.06)*24,math.sin(q+.06)*24),(math.cos(q+.17)*23,math.sin(q+.17)*23),(math.cos(q+.36)*15.6,math.sin(q+.36)*15.6)]
    ext(P,4,A,bevel=.7);cyl(0,-1.6,0,15.4,5,B_,rot=(math.pi/2,0,0),bevel=1.2);torus(0,-4,0,14.2,1.3,A,rot=(math.pi/2,0,0))
    if t==9:
        for x in range(-10,11,5):cap((x,-4.4,-math.sqrt(150-x*x)),(x,-4.4,math.sqrt(150-x*x)),1.,1.,A)
        box(0,-5.6,0,19,2.4,9,B_,bevel=1.);text('SQ',8,1,mat('#f0f4fa',metal=.8,rough=.3),y=-7,bevel=.15)
    else:
        for i in range(5):q=i/5*6.283+.3;cyl(math.cos(q)*12.2,-4.4,math.sin(q)*12.2,1.3,1.6,A,rot=(math.pi/2,0,0),nu=16)
        football(0,-3.4,0,9.8,rot=(.2,.1,t*.7),c2='#1c1a26' if t not in(4,6) else '#a81226')
def rep(f,P=32.):                # ripete il motivo ai lati cosi' il pezzo si incastra
    for i in(-2,-1,0,1,2):
        with push(TR(i*P,0,0)):f(i)
def brick(x,z,w,h,m,d=4.,b=.7,y=0):box(x,y,z,w,d,h,m,bevel=b,seg=2)
def shade(cs,r,**k):return mat(r.choice(cs),**k)
def block(t):                    # 48x48, bordi 8: l'interno si ripete ogni 32
    x0,z0=0,24
    def frame(m,m2,top=7.,side=4.,bot=4.):
        old=set(bpy.data.objects)
        box(0,-4,48-top/2,48.0,10,top,m,bevel=1.3);box(0,-3.6,bot/2,48.0,9,bot,m,bevel=1.);[box(s*(24-side/2),-3.4,24,side,8.6,48,m2,bevel=1.) for s in(-1,1)]
        for o in set(bpy.data.objects)-old:o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
    r=random.Random(t)
    if t==0:
        w=mat('#fbfcff',rough=.22,coat=.8);nt=mat('#eef4ff',rough=.6)
        for z in(43.6,):cap((-40,-3,z),(40,-3,z),4.0,4.0,w,nu=28)
        for s in(-1,1):cap((s*20.4,-3,-6),(s*20.4,-3,54),3.4,3.4,w,nu=28)
        for i in range(-12,13):cap((i*8-60,4,-24),(i*8+60,4,96),.5,.5,nt,nu=8);cap((i*8+60,4.6,-24),(i*8-60,4.6,96),.5,.5,nt,nu=8)
        box(0,8,24,60,1,60,mat('#0c3a26',rough=.9,alpha=.55),bevel=0);return
    if t in(1,8,9):
        C={1:(['#4a3a78','#54418a','#41326c'],'#f7b41c',1.),8:(['#454468','#4d4c74','#3b3a5c'],'#a8e02c',0.),9:(['#33684f','#3c7859','#2b5a44'],'#7ad83a',0.)}[t]
        def f(i):
            rr=random.Random(7)
            for j in range(-1,7):
                for q in range(2):brick(-16+q*16+(8 if j%2 else 0),j*8+4,15.1,7.1,mat(C[0][(j*3+q)%3],rough=.75,bump=.25,bscale=.6),y=2)
        rep(f);m=mat(C[1],rough=.25,metal=C[2],coat=.6);frame(m,m if t==1 else mat(dk(C[1],.45),rough=.4,coat=.4))
        if t==9:
            s=mat('#8ae830',rough=.06,coat=1.,emit=.3,ecol='#6ad020');[tube([(x,-9,43),(x,-9.4,43-l*.6),(x+.3,-9,43-l)],[2.,1.5,1.9],s) for x,l in((-13,8),(-5,13),(4,7),(12,11))]
    elif t==2:
        def f(i):
            for q in range(4):cap((-12+q*8,3,-10),(-12+q*8,3,60),3.5,3.5,mat('#f4e6c8',rough=.5,bump=.08),nu=24)
        rep(f);box(0,7,24,200,2,200,mat('#c9b48a',rough=.8),bevel=0);m=mat('#fff4dc',rough=.38,coat=.2);frame(m,m,8,5,5);box(0,-9,41.4,48,1.6,1.8,GOLD(),bevel=.5)
    elif t==3:
        def f(i):
            for j in range(-1,7):
                for q in range(2):brick(-16+q*16+(8 if j%2 else 0),j*8+4,15.0,7.0,mat(['#d8743a','#e08448','#c9632e'][(j*2+q)%3],rough=.8,bump=.3,bscale=.5),y=2)
        rep(f);w=mat('#8a3a1c',rough=.6);frame(mat('#f0e2cc',rough=.55),mat('#e8d4b8',rough=.6),4,4,4)
        for q in range(-1,8):cyl(-20+q*8,-6,44.6,4.0,12,mat('#c8502a' if q%2 else '#dc6a3c',rough=.5),rot=(math.pi/2,0,0),bevel=1.1,nu=28);cyl(-20+q*8,-12.4,44.6,2.3,.8,mat('#6e2410',rough=.8),rot=(math.pi/2,0,0),bevel=.2,nu=24)
    elif t in(4,5):
        c,g=(('#c0142c','#ffb41c') if t==4 else ('#1a56d0','#f0f6ff'))
        def f(i):box(0,2,24,30,6,30,mat(c,rough=.22,coat=.9),bevel=3.2,seg=4);[ell(a*16,0,24+b*16,2,1.6,2,mat(g,rough=.2,metal=1. if t==4 else .4)) for a in(-1,1) for b in(-1,1)]
        rep(f);box(0,7,24,200,2,200,mat(dk(c,.55),rough=.6),bevel=0);m=mat(g,rough=.2,metal=.15,coat=.8);frame(m,m)
        for j in(-1,1):
            for i in(-1,0,1):box(i*32,2,24+j*32,30,6,30,mat(c,rough=.22,coat=.9),bevel=3.2,seg=4)
    elif t==6:
        c=mat('#5a1226',rough=.5,bump=.1);box(0,6,24,200,4,200,c,bevel=0);g=mat('#e09a30',rough=.3,metal=.15,coat=.7)
        def f(i):
            for j in(-1,0,1):
                P=[(-16,-11),(11,-11),(11,11),(-9,11),(-9,-3),(3,-3),(3,4)]
                for a,b in zip(P,P[1:]):cap((a[0],2,24+j*32+a[1]),(b[0],2,24+j*32+b[1]),1.3,1.3,g,nu=10)
        rep(f);m=GOLD();frame(m,mat('#a01224',rough=.3,coat=.7))
    else:
        box(0,6,24,200,4,200,mat('#1a0a3a',rough=.12,coat=1.),bevel=0);p=neon('#8a3aff',.7)
        def f(i):
            for q in(-8,8):cap((q,2.6,-20),(q,2.6,80),.5,.5,p,nu=8)
            for j in range(-1,5):cap((-17,2.6,j*16),(17,2.6,j*16),.5,.5,p,nu=8)
        rep(f);m=mat('#2a1060',rough=.15,coat=1.);frame(m,m);e=neon('#27e8ff')
        for z in(43.4,2):cap((-30,-9.4,z),(30,-9.4,z),1.2,1.2,e)
        for s in(-1,1):cap((s*22,-8.2,-4),(s*22,-8.2,52),1.,1.,e)
def grass(top,tip,lo,seed,n=5200,h=(3.,6.8),wd=256.):
    r=random.Random(seed);G=[[],[],[]];Fs=[[],[],[]]
    for i in range(n):
        x=r.uniform(-wd/2,wd/2);y=r.uniform(-9,7);z=r.uniform(*h)*(1.15 if y>0 else 1);l=r.uniform(-1.6,1.6);w=r.uniform(.35,.62);k=r.randrange(3)
        for d in(-wd,0,wd):
            if abs(x+d)>wd/2+12:continue
            b=len(G[k]);fz=-2.2 if y<-7 else -.6;G[k]+=[(x+d-w,y,fz),(x+d+w,y,fz),(x+d+l*.45+w*.6,y-.3,z*.55),(x+d+l*.45-w*.6,y-.3,z*.55),(x+d+l,y-.7,z)];Fs[k]+=[(b,b+1,b+2,b+3),(b+3,b+2,b+4)]
    for k,c in enumerate((top,tip,lo)):obj(G[k],Fs[k],mat(c,rough=.55,sheen=.2),smooth=False,M=ST[-1].copy())
def wrap(f,wd=256.):
    for d in(-wd,0,wd):
        with push(TR(d,0,0)):f()
def ground(t):                   # 256 x 128, linea di terra a z=0, sopra 8 unita' per l'erba
    r=random.Random(t+20)
    def rows(cs,h=15.4,w=30.8,b=1.4,bump=.3,**k):
        L=[(j,q,r.randrange(len(cs)),r.uniform(-.5,.5)) for j in range(9) for q in range(8)]
        def f():
            for j,q,c,d in L:brick(-128+q*32+(16 if j%2 else 0)+16,-6-h/2-j*(h+.8)-.6,w,h-.5,mat(cs[c],rough=.75,bump=bump,bscale=.35,**k),d=8,b=b,y=d)
        wrap(f);box(0,8,-75,900,2,140,mat(dk(cs[0],.75),rough=.9),bevel=0)
    def trim(m,h=6.,y=-7,z=0,b=1.4):box(0,y+3,z-h/2,900,14,h,m,bevel=b)
    if t in(0,4,5):
        g={0:('#4cc04a','#8cf06a','#2f9a3c'),4:('#2f9a4a','#5ad06a','#1f7a3a'),5:('#2f8ae8','#7ac4ff','#1f62c0')}[t];so={0:'#6a4224',4:'#46301f',5:'#24406e'}[t]
        box(0,3,-66,900,10,130,mat(so,rough=.95,bump=.7,bscale=.12,noise=.4,nscale=.05),bevel=0);box(0,-1,-3.4,900,14,6.4,mat(g[2],rough=.8,bump=.4,bscale=.6),bevel=2.);grass(*g,seed=t)
        L=[(r.uniform(-120,120),-r.uniform(14,118),r.uniform(2,6.5),r.uniform(.5,.9)) for _ in range(46)]
        def f():
            for x,z,s,k in L:ell(x,-3,z,s,2.4,s*k,mat(lt(so,.18+.2*(s/7)),rough=.8,bump=.3),nu=14,nv=10)
            if t==0:football(-70,-3.5,-44,9,rot=(.3,.5,.9));tube([(38,-3,-26),(44,-3,-34),(40,-3,-44),(47,-3,-54)],[1.4,1.1,.8,.3],mat(lt(so,.25)))
            wt=mat('#c86a38' if t!=5 else '#6a8ac8',rough=.6)        # anfora sepolta
            with push(TR(62,-2,-62,0,.5,0)):lathe([(1,-13),(4,-10),(7.4,-2),(7.8,3),(5,9),(2.8,12),(3.8,15)],wt);torus(5.6,0,10,3.4,.9,wt,rot=(math.pi/2,0,0));torus(-5.6,0,10,3.4,.9,wt,rot=(math.pi/2,0,0))
            b=mat('#efe6d0',rough=.6)                                    # osso
            with push(TR(-14,-3,-74,0,-.35,0)):cap((-9,0,0),(9,0,0),1.7,1.7,b);[ell(s*10,0,q*1.7,2.3,1.8,2.1,b) for s in(-1,1) for q in(-1,1)]
        wrap(f);box(0,-7.6,-1.6,900,2.2,2.6,mat('#ffffff',rough=.6),bevel=.8) if t!=5 else box(0,-7.6,-1.6,900,2.2,2.6,mat('#dff2ff',rough=.6,emit=.3),bevel=.8)
    elif t==1:rows(['#4b3a7c','#41326e','#55438c','#3b2d64']);m=GOLD();trim(mat('#2c2050',rough=.4,coat=.4),9);box(0,-10,-1.6,900,4,3.2,m,bevel=.9);[box(-256+i*16,-10.6,-6.2,8,2,2.4,m,bevel=.6) for i in range(33)]
    elif t==2:rows(['#e4c890','#d8b878','#ecd6a4','#cfac6a'],bump=.45);trim(mat('#fff2d8',rough=.4,coat=.15),6);box(0,-7,-8,900,8,3,mat('#e8cf9c',rough=.5),bevel=.8)
    elif t==3:
        L=[(q,j,r.choice(['#7d7a88','#8a8796','#6e6b7a','#95929f'])) for j in range(3) for q in range(21)]
        def f():
            for q,j,c in L:brick(-128+q*12.19+(6.1 if j%2 else 0)+6,-5.4-j*10.4,11.2,9.6,mat(c,rough=.5,bump=.2,bscale=.5,coat=.15),d=9,b=3.0)
            pp=mat('#c8602a',rough=.4,metal=.7);
        wrap(f);box(0,8,-20,900,4,40,mat('#2a2834',rough=.9),bevel=0);box(0,2,-82,900,8,96,mat('#4a4050',rough=.95,bump=.6,bscale=.15,noise=.3,nscale=.06),bevel=0)
        for z,c,R_ in((-50,'#c8602a',4.6),(-68,'#3a8ab8',3.2)):cap((-400,-3,z),(400,-3,z),R_,R_,mat(c,rough=.35,metal=.6));[torus(-256+i*64+(20 if R_<4 else 0),-3,z,R_,1.3,mat(lt(c,.2),rough=.35,metal=.6),rot=(0,math.pi/2,0)) for i in range(9)]
        trim(mat('#c9c4d2',rough=.5,bump=.1),3.2,b=1.2)
    elif t==6:rows(['#6e1c34','#5c162a','#7c223c','#4e1224']);m=GOLD();trim(m,4.4,b=1.2);trim(mat('#a01224',rough=.35,coat=.5),9,y=-5,z=-4);[box(-256+i*16,-9.6,-8.6,9,2,3.2,m,bevel=.7,rot=(0,.785,0)) for i in range(33)]
    elif t==7:
        box(0,6,-73,900,4,140,mat('#10062a',rough=.1,coat=1.),bevel=0);p=neon('#ff2d8e');p2=neon('#6a1ad0',.7)
        for j in range(1,8):cap((-450,1,-j*16),(450,1,-j*16),.7,.7,p if j<3 else p2,nu=8)
        for i in range(-16,17):
            for j in range(8):x=i*32+(16 if j%2 else 0);cap((x,1,-j*16),(x,1,-j*16-16),.6,.6,p if j<2 else p2,nu=8)
        trim(mat('#2a0c5a',rough=.12,coat=1.),5);cap((-450,-9.6,-1.4),(450,-9.6,-1.4),1.5,1.5,neon('#ff4aa4',1.))
    elif t==8:
        rows(['#3a3a60','#33335a','#434370','#2c2c4c'],bump=.5);trim(mat('#4a4a7a',rough=.5),6);cap((-450,-9.4,-1.6),(450,-9.4,-1.6),1.3,1.3,neon('#b4f03c',.9));b=mat('#ded6c4',rough=.6);k=mat('#0c0a18',rough=.9)
        def f():
            for x,z in((-84,-42),(20,-74),(92,-42)):       # loculi col teschio
                box(x,-3.2,z,22,4,17,k,bevel=3);ell(x,-5.6,z+1.2,5.6,3.6,5.4,b);box(x,-6,z-4.4,6.4,4.4,4.4,b,bevel=1.4);[ell(x+s*2.2,-9.,z+.8,1.5,1.,1.7,k) for s in(-1,1)];ell(x,-9.4,z-1.8,.7,.6,.9,k)
        wrap(f)
    else:
        rows(['#4e6656','#445a4c','#587262','#3a4e42']);trim(mat('#64806e',rough=.45),6);s=mat('#8ae830',rough=.05,coat=1.,emit=.32,ecol='#6ad020');D_=[(r.uniform(-126,126),r.uniform(5,30),r.uniform(1.8,3.6)) for _ in range(17)]
        def f():
            for x,l,w in D_:tube([(x,-9.4,-1),(x,-10,-1-l*.55),(x+.4,-9.6,-1-l)],[w,w*.7,w*.95],s)
        wrap(f);cap((-450,-8.6,-1.4),(450,-8.6,-1.4),2.5,2.5,s)
