"""Er topo laziale in 3D, col pelo vero. Tela 360x300 come prima: x-180, z=300-y"""
from items3d import *
def fur(o,n,l,m2,seed=1,r=.42,child=14,cl=.35,grav=0.,lw=1.):
    """peli Cycles sull'oggetto o"""
    ps=o.modifiers.new('f','PARTICLE_SYSTEM').particle_system;s=ps.settings;s.type='HAIR';s.count=n;s.use_advanced_hair=True;s.hair_step=4;s.hair_length=l;s.child_type='INTERPOLATED';s.child_percent=2;s.rendered_child_count=child;s.clump_factor=.62;s.clump_shape=.2;s.roughness_2=1.4;s.roughness_2_size=1.;s.roughness_endpoint=1.2;s.root_radius=r;s.tip_radius=.04;s.radius_scale=1.;s.display_step=3;s.render_step=3;s.length_random=.4;s.factor_random=.10*l/4;s.object_align_factor=(0,-.05*l/4,-.42*l/4);ps.seed=seed
    o.data.materials.append(m2);s.material=len(o.data.materials);return ps
def hmat(c,rough=.55):
    k='h'+c
    if k in MATS:return MATS[k]
    m=bpy.data.materials.new('h');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*srgb(c),1);b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=.3;MATS[k]=m;return m
F,FD,FL='#6e647e','#423a4e','#978cab';PKC,PKD='#c87484','#8a4454'
def pt(x,y):return x-180,300-y
def E_(x,y,rx,ry,rz,m,dy=0.,**k):a,b=pt(x,y);return ell(a,dy,b,rx,ry,rz,m,**k)
def ratbust(m):
    skin=lambda c:mat(c,rough=.8);pk=mat(PKC,rough=.35,coat=.4,sss=.25);pkd=mat(PKD,rough=.45,sss=.2);K=mat('#0a060d',rough=.4);H1,H2,H3_=hmat(F),hmat(FD),hmat(FL)
    # corpo
    b=E_(180,282,160,70,108,skin(FD),dy=60,nu=60,nv=40);fur(b,5200,15,H2,1,.55)
    c=E_(180,300,84,40,76,skin('#7a7080'),dy=8,nu=50,nv=30);fur(c,2600,11,hmat('#8f8498'),2,.45)
    # orecchie
    for s in(-1,1):
        x=180+s*100;cut=lambda X,Y_,Z:(X,Y_,Z*(1-.42*math.exp(-((math.atan2(Z,X*s)-1.1)/.13)**2)-.30*math.exp(-((math.atan2(Z,X*s)-.35)/.10)**2)) if Z*Z+X*X>.2 else Z);e=E_(x,66,45,12,49,skin(FD),dy=34,rot=(0,s*.16,s*.42),nu=90,nv=60,f=lambda X,Y_,Z:((X*(1-.30*math.exp(-((math.atan2(Z,X*s)-.35)/.10)**2)),Y_,cut(X,Y_,Z)[2])));fur(e,1500,8,H1,3+s,.42);ix,iz=pt(x-s*5,72);ell(ix,24,iz,32,6,33,pkd,rot=(0,s*.16,s*.42));ell(ix-s*2,20,iz-3,23,4,25,pk,rot=(0,s*.16,s*.42))
        for q in range(3):a=pt(x-s*(14-q*9),94-q*9);tube([(a[0],16,a[1]),(a[0]+s*5,15,a[1]+22),(a[0]+s*8,17,a[1]+34)],[1.,.8,.2],pkd,nu=6)
    # testa
    h=E_(180,108,102,74,82,skin(F),dy=4,nu=70,nv=48,f=lambda x,y,z:(x*(1-.10*max(0,-z)),y,z));fur(h,7600,12,H1,7,.45)
    br=E_(180,64,60,40,28,skin(FL),dy=-28,nu=40,nv=26);fur(br,1700,10,H3_,8,.42)
    for s in(-1,1):ch=E_(180+s*66,140,36,38,34,skin(F),dy=-22,nu=36,nv=26);fur(ch,1700,14,H1,9+s,.45)
    mz=E_(180,134,52,56,34,skin(F),dy=-46,nu=48,nv=34);fur(mz,2400,7,H3_,12,.38)
    # cicatrici
    [tube([(pt(a,c)[0],y0,pt(a,c)[1]),(pt((a+b_)/2,(c+d)/2)[0],y0-6,pt((a+b_)/2,(c+d)/2)[1]),(pt(b_,d)[0],y0-4,pt(b_,d)[1])],[1.4,2.4,1.2],pk,nu=8) for a,c,b_,d,y0 in((102,70,128,126,-62),(108,96,126,88,-68),(114,112,132,104,-74))]
    # naso
    nx,nz=pt(180,130);ell(nx,-100,nz,17,13,12,mat('#d8627a',rough=.12,coat=1.));[ell(nx+s*7,-110,nz-4,3.6,3,3,K) for s in(-1,1)];ell(nx-5,-111,nz+5,4.5,2,2.4,mat('#ffc8d4',rough=.2,emit=.3))
    # bocca
    op={0:0,1:26,2:52}[m];tm=mat('#f4e6a4',rough=.25,coat=.8);tm2=mat('#dcc882',rough=.3,coat=.6)
    mxz=pt(180,162)[1];ell(0,-52,mxz-14-op*.5,58 if m else 52,30,14+op*.62,mat('#1a0408',rough=.6));
    if m:ell(0,-60,mxz-22-op,36,22,9+op*.12,mat('#a02a40',rough=.3,coat=.8));ell(0,-66,mxz-19-op,24,18,5+op*.1,mat('#d0506a',rough=.25,coat=.8))
    j=E_(180,196+op*.98,52,34,15,skin(F),dy=-46);fur(j,900,7,H1,21,.4)
    for s in(-1,1):box(s*9.2,-88,mxz-14-(6 if m else 2),16.4,7,36 if m else 30,tm if s<0 else tm2,bevel=3.4,rot=(.06,s*.05,0))
    for x,l in((25,21),(37,29),(48,22)):
        for s in(-1,1):cap((s*x,-78+x*.38,mxz+1),(s*x*.98,-81+x*.38,mxz-l),4.6,.5,tm,nu=14)
    for x,l in((11,15),(23,21),(35,26),(46,19)):
        for s in(-1,1):zz=mxz-24-op*1.18+x*.16;cap((s*x,-74+x*.36,zz-2),(s*x*.98,-77+x*.36,zz+l*(1 if m else .62)),4.2,.5,tm2,nu=14)
    if m:
        g=mat('#a8f05a',rough=.03,coat=1.,alpha=.9,emit=.25,ecol='#7ad020');[tube([(x,-86,mxz-6),(x+1,-87,mxz-22-op*.35),(x,-86,mxz-34-op*.6)],[1.8,.9,2.8],g,nu=10) for x in(-31,33)]
    # baffi
    [tube([(s*40,-84,nz+3-q*7),(s*92,-92,nz+13-q*13),(s*142,-84,nz+15-q*20)],[1.1,.7,.15],mat('#e4deec',rough=.4),nu=6) for s in(-1,1) for q in range(3)]
    # occhi
    for s in(-1,1):
        x=180+s*42;ex,ez=pt(x,96);ell(ex,-52,ez,31,17,25,K)
        if m==1:[cap((ex-14,-69,ez-12*q),(ex+14,-69,ez+12*q),3.4,3.4,neon('#ff4a3a',1.),nu=12) for q in(-1,1)]
        else:ell(ex,-57,ez-2,25,15,18.5,mat('#ff3a10',rough=.08,coat=1.,emit=.75,ecol='#ff2a08'));ell(ex,-67.5,ez-2,14.5,8,13,mat('#ffb81a',rough=.05,coat=1.,emit=.95,ecol='#ffa010'));ell(ex,-74.6,ez-2,2.8,3,11.4,K);ell(ex-7,-75.5,ez+4,3.4,1.6,2.8,mat('#ffffff',emit=1.))
        o=tube([(ex-s*36,-78,ez+0),(ex-s*8,-80,ez+20),(ex+s*38,-56,ez+44)],[7,8.5,5],skin(FD),nu=20);fur(o,900,6.5,H2,31+s,.42)
    # sciarpa
    y0=214 if m!=2 else 236;sk,wh=mat('#5ab0ec',rough=.85,sheen=.6,bump=.5,bscale=1.2),mat('#f0f5fc',rough=.85,sheen=.6,bump=.5,bscale=1.2);N=20
    def SC(u):a=math.pi*(1.07-1.14*u);return (math.cos(a)*128,26-math.sin(a)*80,300-y0-math.sin(a)*34+2.2*math.sin(u*23))
    for i in range(N):tube([SC((i+q/4)/N) for q in range(5)],[15.5,16.4,16.8,16.4,15.5],sk if i%2 else wh,nu=26,k=3,flat=.62,caps=False)
    for q in range(5):
        zz=300-y0-34-q*17;box(62+q*2.4,-62+q*2,zz,31,8,17.4,wh if q%2 else sk,bevel=2.6,rot=(0,.10,0))
    for q in range(7):cap((62+10-14+q*4.6,-54,300-y0-34-4*17-8),(62+11-14+q*4.8,-54,300-y0-34-4*17-22),1.4,1.1,sk if q%2 else wh,nu=8)
def paw():
    s=lambda c:mat(c,rough=.8);b=ell(0,0,6,28,22,23,s(F),nu=44,nv=30);fur(b,3000,9,hmat(F),3,.42);t=ell(-2,-2,16,18,16,10,s(FL),nu=30,nv=20);fur(t,900,7,hmat(FL),5,.4);pk=mat(PKC,rough=.35,coat=.5,sss=.25);cl=mat('#f0e2ac',rough=.2,coat=.9)
    for i in range(4):
        x=-21+i*14;ell(x,-17,-8,7.6,8.5,9,pk,nu=26,nv=18);ell(x,-22,-3,5.4,5,4.6,mat('#e0a0ac',rough=.35,coat=.5),nu=20,nv=14);cap((x,-21,-14),(x+.6,-25,-26),3.3,.35,cl,nu=14)
    ell(26,-10,0,7,7,8,pk,nu=22,nv=16);cap((29,-14,-5),(32,-18,-14),2.8,.35,cl,nu=12)
def arm_():
    b=ell(0,0,0,13.5,13.5,13.5,mat(FD,rough=.8),nu=32,nv=22);fur(b,1500,7.5,hmat(F),3,.42)
def rlight(k=1.):
    world('#6a6a94',.55*k);t=(0,0,160)
    area((-160,-330,330),t,180,3600000*k,'#fff0e0');area((260,-260,120),t,200,1300000*k,'#9ab0ff');area((-220,240,300),t,110,5200000*k,'#ff8a5a');area((240,240,260),t,110,4600000*k,'#7ad0ff');area((0,-180,-60),(0,0,120),160,560000*k,'#7aff4a')
def bust(ms=(0,1,2)):
    for m in ms:
        t=time.time();clear();ratbust(m);rlight();camera(0,150,384,312,dist=900,ppu=2.5);p=OUT+'_rat.png';render(p,40);im=outline(Image.open(p).convert('RGBA'),2.6,(12,7,15));im.save(FO+f'bigrat{m}.png');print('topo',m,im.size,round(time.time()-t),flush=True)
def bits():
    for n,f,w,h,cz in(('fist',paw,84,72,-1),('ratarm',arm_,48,48,0)):
        clear();f();studio(0,cz,k=.9,sc=1.3,rim='#ff9a6a',rim2='#7ad0ff');camera(0,cz,w,h,ppu=4.);p=OUT+'_rat2.png';render(p,48);im=Image.open(p).convert('RGBA');im=outline(im,2.6,(240,232,255) if n=='fist' else (12,7,15)) if n=='fist' else im;im.save(FO+n+'.png');print(n,im.size,flush=True)
if __name__=='__main__':
    reset()
    if sys.argv[1]=='t':
        clear();ratbust(int(sys.argv[2]));rlight();camera(0,150,384,312,dist=900,ppu=1.6);render('/tmp/a.png',14)
    else:bits();bust()
