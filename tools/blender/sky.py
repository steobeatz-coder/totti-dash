"""Cieli 1280x720 e nuvole 3D"""
from bg3d import *
from scipy import ndimage as ND
rg=np.random.default_rng(5);WS,HS=1280,720
def fbm(w,h,oct_=6,s0=4,seed=0,wrap=True,ax=1.):
    r=np.random.default_rng(seed);o=np.zeros((h,w));a=1.;t=0
    for k in range(oct_):
        n=s0*2**k;ny=max(2,int(n*h/w*ax));g=r.random((ny+1,n));g=np.concatenate([g,g[:,:1]],1);x=np.linspace(0,n,w,endpoint=False);y=np.linspace(0,ny,h,endpoint=False);xi,yi=x.astype(int),y.astype(int);fx,fy=x-xi,y-yi;fx=fx*fx*(3-2*fx);fy=(fy*fy*(3-2*fy))[:,None];A=g[yi][:,xi]*(1-fx)+g[yi][:,xi+1]*fx;B=g[yi+1][:,xi]*(1-fx)+g[yi+1][:,xi+1]*fx;o+=a*(A*(1-fy)+B*fy);t+=a;a*=.5
    return o/t
H3=lambda c:np.array([int(c.lstrip('#')[i:i+2],16) for i in(0,2,4)],float)
def grad(cs):
    t=np.linspace(0,1,HS)*1.0;ps=np.linspace(0,1,len(cs));C=np.array([H3(c) for c in cs]);return np.repeat(np.stack([np.interp(t,ps,C[:,k]) for k in range(3)],-1)[:,None],WS,1)
Y,X=np.mgrid[0:HS,0:WS].astype(float)
def addl(a,m,c,k=1.):return a+(H3(c)*k)*m[...,None]
def over(a,m,c):return a*(1-m[...,None])+H3(c)*m[...,None]
def halo(x,y,r,p=2.):return np.clip(1-np.hypot(X-x,Y-y)/r,0,1)**p
def stars(a,n,hmax,seed=1,big=.06):
    r=np.random.default_rng(seed)
    for i in range(n):
        x,y=r.integers(2,WS-2),int(r.random()**1.3*hmax);b=r.random()**3*.9+.1;c=H3(['#ffffff','#ffe9c0','#c0d4ff'][r.integers(3)]);a[y,x]+=c*b
        if r.random()<big:
            for d in range(1,5):
                for q,w in((0,1),(1,0)):a[y+q*d if y+q*d<HS else y,x+w*d if x+w*d<WS else x]+=c*b*.5/d;a[y-q*d,x-w*d]+=c*b*.5/d
    return a
def moon(a,x,y,r,c,hc):
    a=addl(a,halo(x,y,r*5.5,2.4),hc,.55);d=np.hypot(X-x,Y-y);m=np.clip(r-d+.5,0,1);n=fbm(WS,HS,6,18,9);cr=np.zeros_like(X);R=np.random.default_rng(3)
    for i in range(26):
        q=R.uniform(0,r*.9);t=R.uniform(0,6.28);cx,cy=x+q*math.cos(t),y+q*math.sin(t);cs=R.uniform(.04,.20)*r;e=np.hypot(X-cx,Y-cy)/cs;cr+=np.where(e<1,-.10,0)+np.exp(-((e-1)/.16)**2)*.07*np.sign((cx-X)+(cy-Y)+1e-6)
    z=np.sqrt(np.clip(1-(d/r)**2,0,1));sh=np.clip(.42+.62*(z*.75-(X-x)/r*.35-(Y-y)/r*.35),0,1.15)*(.86+.34*(n-.5)*2+cr);return a*(1-m[...,None])+H3(c)*sh[...,None]*m[...,None]
def fin(a,n):
    a=a+rg.uniform(-.9,.9,a.shape[:2])[...,None];Image.fromarray(a.clip(0,255).astype('uint8')).save(FO+f'bg_{n}_sky.png')
def wisps(a,c,k,seed,y0,y1,ax=5.,th=.5):n=fbm(WS,HS,7,3,seed,ax=ax);m=np.clip((n-th)*4,0,1)*np.clip((Y-y0)/60,0,1)*np.clip((y1-Y)/90,0,1);return a*(1-(m*k)[...,None])+H3(c)*(m*k)[...,None]
def rays(a,x,y,c,k,n=9,seed=2):
    r=np.random.default_rng(seed);t=np.arctan2(Y-y,X-x);m=np.zeros_like(X)
    for i in range(n):q=r.uniform(.1,3.04);m+=np.exp(-((t-q)/r.uniform(.03,.09))**2)*r.uniform(.4,1)
    return addl(a,m*np.clip(1-np.hypot(X-x,Y-y)/1100,0,1)**1.4,c,k)
def skies():
    a=grad(['#1f6fd6','#3f9af0','#8cccf8','#d8f0ff','#fff0d0']);a=addl(a,halo(250,90,900,2.6),'#fff4d0',.62);a=addl(a,halo(250,90,120,1.4),'#ffffff',1.);a=wisps(a,'#ffffff',.35,4,40,420);a=rays(a,250,90,'#fff8e0',.10);fin(a,'0')
    a=grad(['#070720','#14124a','#3a1c6a','#7a2a72','#c84a6a']);a=stars(a,900,470,2);a=wisps(a,'#3a2a7a',.45,8,60,560,4.);a=moon(a,960,150,70,'#fff0cc','#b8a0ff');fin(a,'1')
    a=grad(['#c83a24','#f0703a','#ffa64a','#ffd47a','#fff0c4']);a=addl(a,halo(660,360,820,1.8),'#ffd070',.7);d=np.hypot(X-660,Y-350);a=over(a,np.clip(118-d+.5,0,1),'#fff6d4');a=addl(a,halo(660,350,300,1.6),'#ffe6a0',.5);a=wisps(a,'#ff8a5a',.55,14,60,440,9.,.47);a=rays(a,660,350,'#ffe0a0',.10,12);fin(a,'2')
    a=grad(['#2a80dc','#58b0f0','#a4dcf8','#ffe8c8','#ffc89a']);a=addl(a,halo(1010,130,800,2.4),'#fff0c8',.55);a=addl(a,halo(1010,130,110,1.4),'#ffffff',1.);a=wisps(a,'#ffffff',.4,21,40,420,5.);fin(a,'3')
    a=grad(['#04020f','#0e0628','#2a0c3a','#5a1440','#8a1c3a']);a=stars(a,420,330,4);a=wisps(a,'#5a1a4a',.4,31,60,640,3.);[0 for _ in()];a=addl(a,halo(640,700,900,1.6),'#ff5a3a',.35);fin(a,'4')
    a=grad(['#020818','#061c4a','#0f3f92','#2a74d0','#7ac4f4']);a=stars(a,520,360,5);a=wisps(a,'#1a4aa0',.45,41,60,640,3.);a=addl(a,halo(640,720,900,1.6),'#7ad0ff',.35);fin(a,'5')
    a=grad(['#0a0206','#2c0410','#7a0c18','#d8341a','#ff9a2a']);d=np.hypot(X-640,Y-330);a=addl(a,halo(640,330,760,1.9),'#ff6a1a',.8);s=np.clip(150-d+.5,0,1);t=np.clip((Y-180)/300,0,1);sl=np.where((Y>330)&(((Y-330)%26)<(Y-330)*.085),0,1.);C=H3('#fff0a0')*(1-t[...,None])+H3('#ff5a1a')*t[...,None];a=a*(1-(s*sl)[...,None])+C*(s*sl)[...,None];a=wisps(a,'#1c040c',.8,51,0,560,6.,.45);fin(a,'6')
    a=grad(['#02010a','#0a0424','#240a52','#5a0f7a','#b01a86']);n1,n2=fbm(WS,HS,7,3,61,ax=1.6),fbm(WS,HS,7,4,62,ax=1.4);a=addl(a,np.clip((n1-.46)*3.4,0,1)**1.5*np.clip(1-Y/660,0,1),'#c02aff',.55);a=addl(a,np.clip((n2-.5)*4,0,1)**1.5*np.clip(1-Y/600,0,1),'#1ab0ff',.45);a=stars(a,1300,640,6,.09);fin(a,'7')
    a=grad(['#03040f','#080c26','#101a44','#1a2a62','#22346e']);a=wisps(a,'#2a3f8a',.5,71,80,720,3.);fin(a,'8')
    a=grad(['#020806','#06140f','#0c241c','#123428','#184434']);a=wisps(a,'#1f5a44',.5,81,80,720,3.);fin(a,'9')
    a=grad(['#120830','#3a1260','#8a2464','#e0583c','#ffb45a']);a=stars(a,420,260,7);a=addl(a,halo(640,640,900,1.7),'#ffb04a',.5);a=wisps(a,'#ff7a6a',.5,91,60,520,7.,.48);a=moon(a,1060,130,46,'#fff4dc','#ff9ac8');a=rays(a,640,600,'#ffc87a',.08,14,3);fin(a,'menu')
def cloud(x,z,s,seed,m):
    r=random.Random(seed);n=int(70+s*1.2)
    for i in range(n):
        t=r.uniform(-1,1);w=(1-t*t)**.5;rr=s*(r.random()**2*.24+.09)*(.45+.75*w);zz=z+r.uniform(0,.46)*s*w
        ell(x+t*s*1.15,r.uniform(-.3,.3)*s,max(zz,z+rr*.35),rr*1.12,rr,rr*.94,m,nu=22,nv=15)
def clouds():
    for n,c,sd,sp,sc,w,wk in(('0','#ffffff',(-.6,.7,-.7),3.4,'#fff4e0','#b8d4ff',1.1),('2','#ffd8b8',(-.4,.5,.25),3.2,'#ffb060','#c86a6a',.7),('3','#ffffff',(.6,.7,-.7),3.4,'#fff0dc','#c0dcff',1.1),('menu','#f0b0c8',(-.2,.6,.5),3.0,'#ff9a5a','#6a3a8a',.7),('1','#5a4a9a',(.5,.6,-.6),1.6,'#c8b8ff','#2a2060',.6),('6','#4a1420',(0,.5,.8),3.0,'#ff6a1a','#2a0610',.6)):
        clear();world(w,wk);sun(sd,sp,sc,.2);m=mat(c,rough=1.,sss=.25,bump=.25,bscale=.10);r=random.Random(ord(n[0]))
        def f():
            for i,(x,z,s) in enumerate(((-390,60,58),(-210,16,34),(-60,74,46),(110,30,64),(290,84,38),(400,22,42))):cloud(x+r.uniform(-14,14),z,s,i*7+ord(n[0]),m)
        c_=proto(f);[inst(c_,d) for d in(-PW,0,PW)];camera(0,65,PW,140,dist=700,ppu=2.);p=OUT+'_cl.png';render(p,32);im=np.array(Image.open(p).convert('RGBA')).astype(float);al=im[...,3:]/255;pm=im[...,:3]*al;g=lambda q,k:np.stack([ND.gaussian_filter(np.pad(q[...,j],((0,0),(40,40)),mode='wrap'),k)[:,40:-40] for j in range(q.shape[-1])],-1);A1,P1=g(al,3.2),g(pm,3.2);A2,P2=g(al,9.),g(pm,9.);A=np.clip(A1*.85+A2*.3,0,1);im=np.dstack([(P1*.85+P2*.3)/np.maximum(A1*.85+A2*.3,1e-3),A*np.clip(A1*1.6,0,1)*255]);Image.fromarray(im.clip(0,255).astype('uint8'),'RGBA').save(FO+f'bg_{n}_clouds.png');print('clouds',n,flush=True)
def planet():
    clear();world('#5a2a8a',.5);sun((-.7,.6,-.35),4.2,'#ffd0a0',.1);sun((.8,.2,.4),1.2,'#ff2d8e',.2);football(0,0,0,70,c1='#ffcf8a',c2='#8a1c5a',cs='#fff0c8',nu=200,nv=140,rot=(.5,.3,.8),coat=.3)
    for R_,r_,c in((98,3.2,'#ff5aa8'),(108,4.6,'#ffc84a'),(119,2.4,'#5ae0ff')):torus(0,0,0,R_,r_,mat(c,rough=.5,emit=.35),rot=(.30,.26,0),flat=.14,nu=160)
    camera(0,0,260,170,ppu=3.);render(OUT+'_pl.png',48);Image.open(OUT+'_pl.png').save(FO+'planet.png')
if __name__=='__main__':
    reset();clouds()
