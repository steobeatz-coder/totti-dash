from totti3d import *
sys.path.insert(0,PROJ+'tools')
SK.update({'vulcano':dict(shirt='#2c2530',trim='#ff7a1a',shorts='#231c28',socks='#2c2530',skin='#4a3c44',hair='#ff5a14',iris='#ffcf3a',nohair=1,noband=1,nobeard=1,band=0,temit=1.1,nonum=1),
 'skater':dict(shirt='#34343f',trim='#24242c',shorts='#2a2a33',socks='#2a2a33',skin='#d9a27c',hair='#5a3826',nohair=1,noband=1,nobeard=1,band=0,nonum=1,plain=1,iris='#4a2a18')})
def lava_mat(base,k=1.,sc=.22):
    m=mat(base,rough=.85,bump=.5,bscale=.5);nt=m.node_tree
    if m.get('lv'):return m
    m['lv']=1;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');v=nt.nodes.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=sc;nt.links.new(tc.outputs['Object'],v.inputs['Vector']);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.012;r.color_ramp.elements[1].position=.055;r.color_ramp.elements[0].color=(1,.20,.015,1);r.color_ramp.elements[1].color=(0,0,0,1);nt.links.new(v.outputs['Distance'],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.7*k;return m
def flame_mat():
    if 'flame' in MATS:return MATS['flame']
    m=bpy.data.materials.new('fl');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');w=nt.nodes.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.38;r=nt.nodes.new('ShaderNodeValToRGB');R=r.color_ramp
    R.elements[0].position=.0;R.elements[0].color=(*srgb('#fff2a0'),1);R.elements[1].position=1.;R.elements[1].color=(*srgb('#8a0c04'),1)
    for p,c in((.16,'#ffcf2a'),(.42,'#ff8010'),(.72,'#e8300a')):q=R.elements.new(p);q.color=(*srgb(c),1)
    nt.links.new(w.outputs['Facing'],r.inputs[0]);nt.links.new(r.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.;nt.links.new(e.outputs[0],o.inputs[0]);MATS['flame']=m;return m
def flame_hair(hb,cx,cz,yaw):
    r=random.Random(int(hb*50)+9);
    with push(TR(cx,0,cz,0,0,yaw)):
        for c,g,e in(('#d8200a',1.,.75),('#ff6a0c',.74,1.15),('#ffc22a',.46,1.5)):
            m=flame_mat()
            for j in range(15):
                a=-1.5+j*3./14;ca,sa=math.cos(a),math.sin(a);w=r.uniform(-1,1)
                tube([(5.4*ca-1.5,sa*7.6,5.2-1.2*sa*sa+(1-g)*1.2),(1.6*ca-2.2,sa*8.8,9.0*(.6+.4*g)-2*sa*sa),(-3.6-hb*.5,sa*8.8+w,(12.6+w*1.6)*(.45+.55*g)-3*sa*sa),(-8.6-hb*1.4-w,sa*7.4+w*.6,(15.0+w*3-abs(sa)*5)*(.35+.65*g))],[2.2*g+.3,3.2*g,2.3*g,.1],m,nu=12,k=6)
            for s in(-1,1):
                for q in range(4):tube([(1.4-q*3,s*8.4,3.6),(-1.4-q*2.9,s*(9.2+g*.7),-.8),(-6.0-q*2.4-hb,s*(9.4+g*.7),-3.0+q*1.2+r.uniform(-1,1)),(-10.5-q*1.8-hb*2,s*8.6,-1.0+q*2.2)],[1.6*g,2.3*g,1.6*g,.1],m,nu=12,k=6)
def curly(hb,cx,cz,yaw):
    r=random.Random(4);C=[mat('#5a3826',rough=.55,coat=.15),mat('#6e4830',rough=.5,coat=.2),mat('#3c241a',rough=.6)]
    with push(TR(cx,0,cz,0,0,yaw)):
        ell(-1.4,0,2.6,9.3,9.4,8.4,C[2]);n=0
        for i in range(170):
            z=1-2*(i+.5)/170;a=i*2.39996;q=math.sqrt(1-z*z);x,y=q*math.cos(a),q*math.sin(a)
            if z<-.42 or (x>.52 and z<.44) or (x>.2 and z<.0):continue
            R_=r.uniform(1.9,2.9);px,py,pz=x*9.6-1.4,y*9.7,z*8.9+2.8+hb*.12;n+=1
            with push(TR(px,py,pz,r.uniform(0,6),r.uniform(0,6),r.uniform(0,6))):torus(0,0,0,R_*.62,R_*.42,C[r.choice([0,0,1,2])],nu=16,nv=9)
def hoodie(k,B):
    pass
def person(sk,**k):
    i=sk['id'];dy,lean,hb=k.get('dy',0),k.get('lean',0),k.get('hairb',0);cx,cz=-.3+lean*4,34.9-dy;yaw=-.62
    if i=='vulcano':
        o0=set(bpy.data.objects);human(sk,**k);L_=lava_mat('#3a2f38');L2=lava_mat('#231c28',.8,.3)
        for o in set(bpy.data.objects)-o0:
            if o.type!='MESH' or not o.data.materials:continue
            m=o.data.materials[0];c=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
            if m in(MATS.get(q) for q in list(MATS) if q[0] in('#4a3c44','#2c2530')):o.data.materials[0]=L_
            elif m in(MATS.get(q) for q in list(MATS) if q[0]=='#231c28'):o.data.materials[0]=L2
        with push(TR(0,0,0,0,0,yaw)):flame_hair(hb,cx,cz,-.26)
    elif i=='skater':
        human(sk,**k)
        with push(TR(0,0,0,0,0,yaw)):
            curly(hb,cx,cz,-.26);h=mat('#34343f',rough=.8,sheen=.4)
            torus(lean*3-1.6,0,28.0-dy,6.0,2.3,h,rot=(0,.28,0),sx=.95,sy=1.12,flat=.8)       # cappuccio
            for s in(-1,1):cap((4.9+lean*3,s*1.7,26.6-dy),(5.6+lean*3,s*1.9,21.8-dy),.34,.34,mat('#c8c8d2'))
            with push(TR(cx,0,cz,0,0,-.26)):                                              # mascherina
                w=mat('#f4f3f0',rough=.75,bump=.06,bscale=2.);ell(3.4,0,-4.6,7.3,7.5,5.0,w,f=lambda x,y,z:(max(x,-.15),y*(1-.12*max(0,-z)),z));tube([(9.9,-3.6,-3.4),(10.9,0,-3.5),(9.9,3.6,-3.4)],.28,mat('#d2d0d4'));tube([(9.2,-3.8,-6.2),(10.2,0,-6.4),(9.2,3.8,-6.2)],.28,mat('#d2d0d4'))
                for s in(-1,1):tube([(3.4,s*7.4,-3.0),(1.2,s*8.7,-1.2),(-.4,s*8.9,-.2)],.32,w)
    else:human(sk,**k)
def cubo(sk,face='ok',blink=False,**k):
    f=mat('#f7b01c',rough=.22,metal=.85);red=mat('#a8122a',rough=.35,coat=.6);sn=mat(SKIN,rough=.42,sss=.1,coat=.25);hr=mat('#6e3d1a',rough=.4,coat=.3);hd=mat('#4a270f',rough=.45)
    with push(TR(0,0,16)):
        box(0,3,0,31.6,22,31.6,red,bevel=3.2,seg=5)
        for s in(-1,1):box(0,-7.4,s*14.3,32,5.4,3.6,f,bevel=1.3);box(s*14.3,-7.4,0,3.6,5.4,32,f,bevel=1.3)
        for a in(-1,1):
            for b in(-1,1):ell(a*14.2,-10.2,b*14.2,1.5,.9,1.5,mat('#fff0b0',rough=.2,metal=1.),nu=18,nv=12)
        ell(1.6,-6,-2.0,13,5.4,12.4,sn,nu=56,nv=36,f=lambda x,y,z:(math.copysign(abs(x)**.62,x)*.98,y,math.copysign(abs(z)**.62,z)*.96))
        with push(TR(0,-7.5,0)):
            for q in range(6):tube([(-12.6+q*4.6,.6,5.0),(-11.5+q*4.7,-2.8,8.8),(-9.4+q*4.6,-1.2,12.2)],[2.4,2.9,2.2],hr if q%3 else mat(lt('#6e3d1a',.16),rough=.38,coat=.3),nu=14)
            for q in range(4):tube([(-10.9+q*1.1,-1.2,6),(-11.6+q*.9,-3.4,-1.5),(-11.4+q*.7,-1.8,-11.0+q*2.6)],[2.0,2.1,.5],hr if q%2 else hd,nu=14)
            tube([(-12.8,-2.4,5.2),(0,-5.0,5.6),(12.8,-2.4,5.0)],1.25,mat('#15151d',rough=.35,coat=.4),flat=1.5)
            b=mat(mixc(SKIN,'#6e3d1a',.42),rough=.6);ell(2.6,-1.2,-8.8,9.8,3.4,3.6,b)
            for q in(-1.8,6.6):
                if face=='dead':
                    for s in(-1,1):cap((q-2,-5.4,.2-2*s),(q+2,-5.4,.2+2*s),.6,.6,mat('#1a0c14',rough=.3))
                elif blink:tube([(q-2.4,-4.6,.2),(q,-5.2,-.6),(q+2.4,-4.6,.2)],.5,hd)
                else:ell(q,-3.8,.4,2.8,1.6,3.2,mat('#ffffff',rough=.12,coat=1.));ell(q+.6,-5.1,.2,1.75,.7,2.2,mat('#2f7ab8',rough=.1,coat=1.));ell(q+.6,-5.6,.2,1.0,.4,1.35,mat('#0a0c16',rough=.08,coat=1.));ell(q-.1,-6.0,1.2,.6,.2,.6,mat('#ffffff',emit=1.2),nu=14,nv=10)
                bz=4.0+(.6 if face in('open','smile') else 0);s=1 if q>0 else -1;w=1.5 if face=='focus' else -.4;tube([(q-2.4,-4.8,bz+(w if s>0 and 0 else (0 if s>0 else w))*.5),(q,-5.3,bz+.2),(q+2.4,-4.8,bz)],.8,hd,nu=12)
            ell(3.4,-5.0,-2.6,1.6,1.4,1.5,sn,nu=24,nv=16);dm=mat('#460a18',rough=.4)
            if face=='smile':ell(3.4,-3.7,-6.4,4.6,1.4,3.4,dm,f=lambda x,y,z:(x,y,min(z,.35)));ell(3.4,-4.5,-5.7,3.9,.9,.9,mat('#ffffff',rough=.2,coat=.6));ell(3.6,-4.4,-8.3,2.2,.8,.9,mat('#f0606e',rough=.4))
            elif face in('open','dead'):ell(3.4,-4.0,-7.0,2.7,1.2,2.6,dm);ell(3.6,-4.7,-8.2,1.7,.7,1.1,mat('#f0606e',rough=.4))
            else:tube([(.4,-4.6,-6.6),(3.4,-5.1,-7.0),(6.4,-4.6,-6.5)],.55,mat('#7a2a22'))
def pixel(sk,**k):
    import gen_styles as GS
    k={q:v for q,v in k.items() if q!='look'};im=np.array(GS.totti(1,dict(GS.BASE,id='pixel'),**k))[::2,::2];G=['#0f3a1e','#2f7a34','#8cc43a','#e6ff8a'];V=[[] for _ in G];F=[[] for _ in G]
    pal=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in('#12301c','#2f6a30','#7fae2a','#d4ec7a')])
    with push(TR(0,0,0,0,0,.42)):
        for y in range(24):
            for x in range(24):
                if im[y,x,3]<100:continue
                q=int(np.abs(pal-im[y,x,:3]).sum(1).argmin());cx,cz=(x-11.5)*2,46-y*2;dp=2.1+q*.35 if y>9 else 3.2+q*.35
                n=len(V[q]);h=.93;V[q]+=[(cx+a*h,b*dp,cz+c*h) for a in(-1,1) for b in(-1,1) for c in(-1,1)];F[q]+=[tuple(n+i for i in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
        for q,c in enumerate(G):
            if V[q]:obj(V[q],F[q],mat(c,rough=.35,coat=.5,emit=[.05,.1,.22,.4][q]),smooth=False,M=ST[-1].copy(),bevel=.22,seg=2)
def robot(sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',blink=False,hairb=0,**k):
    m=mat('#b9c4d8',rough=.24,metal=.9);d=mat('#59637a',rough=.35,metal=.9);red=mat('#b8142c',rough=.25,coat=.8);y=mat('#ffb41c',rough=.3,coat=.5);dark=mat('#1a1c28',rough=.4,metal=.6);c='#ff3a3a' if face=='dead' else '#3af0ff';em=mat(c,emit=5.)
    HX,HZ=-.6,11.6-dy
    with push(TR(0,0,0,0,0,-.55)):
        for i,s in((1,1),(0,-1)):
            o=(HX,s*3.1,HZ);k_,f=limb(o,legs[i][0],4.7,legs[i][1],4.9);ell(*o,2.1,2.1,2.1,d,nu=24,nv=16);cap(o,k_,1.5,1.4,m);ell(*k_,1.9,1.9,1.9,d,nu=24,nv=16);cap(k_,f,1.5,1.9,m)
            with push(TR(f[0],f[1],f[2]-.6,0,-legs[i][1]*.45,0)):box(1.3,0,-.7,7.2,4.6,2.7,red,bevel=1.1);box(1.3,0,-1.9,7.4,4.8,.9,dark,bevel=.4)
        tx=lean*3;tz=21.4-dy;box(tx*.6,0,tz,11.4,12.6,12.2,red,bevel=2.2,seg=4);box(tx*.6,0,tz-5.4,11.8,13,1.7,y,bevel=.6);cyl(HX,0,HZ+1.6,4.2,3,d)
        em2=empty(ST[-1]@TR(tx*.6,0,tz+.6));box(tx*.6+5.4,0,tz+.8,1.2,9.4,7.0,mat('#7a0e20',rough=.3,coat=.5),bevel=.5);text('10',5.4,.8,mat('#ffb41c',emit=1.4),x=tx*.6+6.2,y=0,z=tz+.6,rot=(math.pi/2,0,math.pi/2),bevel=.1)
        for s in(-1,1):
            for a in(-1,1):ell(tx*.6+5.6,s*5.3,tz+a*4.4,.5,.6,.6,m,nu=12,nv=8)
        cx,cz=lean*3.4,35.2-dy;cyl(cx-.4,0,cz-8.6,2.6,3,d)
        with push(TR(cx,0,cz,0,-lean*.08,-.22)):
            box(0,0,0,17.4,18.6,15.6,m,bevel=3.0,seg=5);box(8.1,0,-.4,2.0,14.6,10.6,dark,bevel=1.6,seg=4);box(8.9,0,-.4,.9,13.2,9.2,mat('#08131f',rough=.08,coat=1.),bevel=.8)
            for s in(-1,1):
                if face=='dead':
                    for q in(-1,1):cap((9.6,s*3.4-1.3,1.0-1.3*q),(9.6,s*3.4+1.3,1.0+1.3*q),.5,.5,em)
                elif blink:box(9.6,s*3.4,.8,.5,3.2,.8,em,bevel=.2)
                else:box(9.6,s*3.4,.9,.5,2.9,3.6,em,bevel=.24)
                cyl(0,s*10.0,-.4,3.2,2.2,d,rot=(math.pi/2,0,0),bevel=.6);cyl(0,s*11.0,-.4,1.9,1.2,mat('#ffb41c',emit=.8),rot=(math.pi/2,0,0))
            if face in('open','dead'):box(9.6,0,-3.4,.5,3.4,1.9,em,bevel=.24)
            else:
                for q in range(-3,4):box(9.6,q*1.05,-3.2+(q*q*.14 if face=='smile' else 0),.5,.85,.85,em,bevel=.12)
            hr=mat('#6e3d1a',rough=.35,coat=.6)
            for q in range(5):tube([(5.6,-6.6+q*3.3,7.4),(1.6,-7+q*3.5,10.6),(-5,-7+q*3.5,9.8),(-9.6-hairb*.6,-7+q*3.5,4.4)],[1.7,2.4,2.3,.9],hr if q%2 else mat(lt('#6e3d1a',.16),rough=.35,coat=.6),nu=14)
            box(0,0,5.9,18.3,19.5,2.2,mat('#15151d',rough=.35,coat=.4),bevel=.7);cap((-6,-7,8),(-8-hairb,-7.4,16.5),.45,.4,d);ell(-8-hairb,-7.4,17.4,1.5,1.5,1.5,mat('#ff2a3a' if hairb<=1 else '#ffd23a',emit=6.),nu=20,nv=14)
        for i,s in((1,1),(0,-1)):
            o=(tx*.7,s*7.6,tz+3.6);up=max(0,min(1,(abs(arms[i][1])-1.9)/.8));k_,h=limb(o,arms[i][0],5.0+up*2,arms[i][1],5.0+up*2.4);k_=(k_[0],k_[1]+s*up*4.2,k_[2]);h=(h[0],h[1]+s*(.6+up*6.4),h[2]);ell(*o,2.7,2.5,2.7,d,nu=24,nv=16);cap(o,k_,1.35,1.3,m);ell(*k_,1.8,1.8,1.8,y,nu=20,nv=14);cap(k_,h,1.7,2.1,m);v=(Vector(h)-Vector(k_)).normalized();p=Vector(h)+v*1.6;ell(*p,2.3,2.0,2.3,red,nu=24,nv=16)
def ghost(sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',blink=False,hairb=0,**k):
    w=mat('#eef4ff',rough=.35,sss=.4,emit=.42,ecol='#9ab8ff',coat=.3);ph=legs[0][0]*2.2+hairb;n=64;pr=[(0,46.5),(5,45.7),(8.6,43),(10.9,38.5),(11.6,33),(11.4,26),(11.6,19),(12.3,13),(13.2,8)]
    V=[];nv=len(pr)
    with push(TR(0,0,-dy,0,lean*.12,-.92)):
        for r_,z in pr:
            for j in range(n):
                a=j/n*6.283;t=max(0,(24-z)/16);q=1+.10*t*math.sin(a*7+ph);dz=-3.2*t*max(0,math.cos(a*7+ph))-1.2*t*math.sin(a*2+ph);V.append((r_*q*math.cos(a)-(t**2)*(3.2+hairb*1.1+lean*3),r_*q*math.sin(a),z+dz))
        F=[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j) for a in range(nv-1) for j in range(n)];obj(V,F,w,M=ST[-1].copy(),sub=1,solid=.8)
        for i,s in((1,1),(0,-1)):a=arms[i];o=(1.,s*9.6,25);k_,h=limb(o,a[0]*.8,4.2,a[1]*.8,4.6);h=(h[0],h[1]+s*3.4,h[2]);tube([o,(k_[0],k_[1]+s*1.6,k_[2]),h],[3.4,3.0,2.2],w,nu=20)
        sk2=dict(hseed=5);em=empty(ST[-1]@TR(0,0,20,0,0,-.1))
        with push(TR(-.4,0,35.6,0,0,-.26)):
            with push(TR(0,0,.6,0,0,0,1.06)):hair(sk2,mat('#6e3d1a',rough=.42,coat=.25),mat(lt('#6e3d1a',.16),rough=.38,coat=.3),mat('#4a270f',rough=.5),hairb)
            for s in(-1,1):
                if face=='dead':
                    for q in(-1,1):cap((11.2,s*4-1.5,-.4-1.5*q),(11.2,s*4+1.5,-.4+1.5*q),.6,.6,mat('#0c0a1c'))
                elif blink:tube([(10.6,s*4-2.2,-.6),(11.2,s*4,-1.3),(10.6,s*4+2.2,-.6)],.55,mat('#0c0a1c'))
                else:ell(9.5,s*4,-.4,1.8,2.3,3.4,mat('#0c0a1c',rough=.06,coat=1.),rot=(0,0,s*.3));ell(11.3,s*4-.6,1.0,.4,.75,.85,mat('#ffffff',emit=1.5),nu=14,nv=10)
                ell(9.0,s*6.8,-4.6,.8,1.7,1.1,mat('#ff9ab8',rough=.6),rot=(0,0,s*.6),nu=20,nv=12)
            ell(10.4,0,-6.0,1.2,2.1,2.8 if face in('open','dead','smile') else 1.2,mat('#1c0a24',rough=.3))
        text('10',6.4,.7,mat('#a8122a',rough=.5),x=11.4,y=0,z=19.4,rot=(math.pi/2,0,math.pi/2),bevel=.1)
def suppli(sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',blink=False,hairb=0,**k):
    c=mat('#c8691e',rough=.75,bump=.9,bscale=.9,noise=.35,nscale=.35,ncol='#8a3f0e');skin=mat(SKIN,rough=.42,sss=.12,coat=.25);boot=mat('#17171f',rough=.25,coat=.6);sole=mat('#f2f2f6',rough=.4);rc=random.Random(6)
    with push(TR(0,0,0,0,lean*.10,-.80)):
        for i,s in((1,1),(0,-1)):
            o=(-.4,s*4.2,10.6-dy);k_,f=limb(o,legs[i][0],4.0,legs[i][1],4.6);cap(o,k_,1.9,1.8,skin);cap(k_,f,1.8,1.7,skin);tube([L3(k_,f,.5),L3(k_,f,1.)],[2.1,2.0],mat('#a8122a',rough=.7),nu=20);
            with push(TR(f[0],f[1],f[2]-.5,0,-legs[i][1]*.45,0)):ell(1.5,0,-.5,3.9,2.25,1.75,boot,f=lambda x,y,z:(x,y,max(z,-.62)));ell(1.6,0,-1.45,4.0,2.3,.55,sole)
        with push(TR(0,0,24-dy)):
            ell(0,0,0,12.2,12.0,16.8,c,nu=64,nv=44)
            for i in range(260):
                z=1-2*(i+.5)/260;a=i*2.39996;q=math.sqrt(1-z*z);x,y=q*math.cos(a),q*math.sin(a);s=rc.uniform(.45,1.05);ell(x*12.3,y*12.1,z*16.9,s,s*rc.uniform(.7,1.2),s*.8,mat(rc.choice(['#e8953c','#b85a16','#f2b058','#9a4a12']),rough=.8),rot=(rc.uniform(0,3),rc.uniform(0,3),0),nu=8,nv=6)
            with push(TR(-.2,0,9.4,0,0,-.2,1.12)):hair(dict(hseed=5),mat('#6e3d1a',rough=.42,coat=.25),mat(lt('#6e3d1a',.16),rough=.38,coat=.3),mat('#4a270f',rough=.5),hairb)
            with push(TR(0,0,5,0,0,-.2)):
                for s in(-1,1):
                    ex,ey,ez=11.0,s*4.0,.3
                    if face=='dead':
                        for q in(-1,1):cap((ex+1.2,ey-1.8,ez-1.8*q),(ex+1.2,ey+1.8,ez+1.8*q),.6,.6,mat('#1a0c14',rough=.3))
                    elif blink:tube([(ex+.6,ey-2.4,ez),(ex+1.4,ey,ez-.7),(ex+.6,ey+2.4,ez)],.5,mat('#3b2010'))
                    else:ell(ex,ey,ez,1.6,2.7,3.3,mat('#ffffff',rough=.12,coat=1.));ell(ex+1.1,ey-s*.4,ez-.1,.7,1.7,2.2,mat('#2f7ab8',rough=.1,coat=1.));ell(ex+1.5,ey-s*.4,ez-.1,.5,1.0,1.4,mat('#0a0c16',rough=.08,coat=1.));ell(ex+1.9,ey-s*.4-.6,ez+.9,.25,.55,.6,mat('#ffffff',emit=1.2),nu=14,nv=10)
                    br={'focus':-.42,'open':.30,'smile':.18}.get(face,.06);z0=ez+4.3;tube([(ex+.4,ey-s*2.2,z0+br*1.9),(ex+1.0,ey,z0+.4),(ex,ey+s*2.4,z0-br*1.8)],[.7,.8,.5],mat('#4a270f'),nu=12)
                dm=mat('#460a18',rough=.4)
                if face=='smile':ell(11.0,0,-6.0,1.5,4.2,3.2,dm,f=lambda x,y,z:(x,y,min(z,.35)));ell(11.7,0,-5.3,1.0,3.6,.8,mat('#ffffff',rough=.2,coat=.6))
                elif face in('open','dead'):ell(11.0,0,-6.4,1.4,2.4,2.5,dm)
                else:tube([(11.4,-2.8,-6.0),(12.1,0,-6.5),(11.4,2.8,-6.0)],.5,mat('#7a2a22'))
            # morso: riso al sugo e mozzarella che fila
            with push(TR(9.2,-4.8,-8.6,0,.5,-.45)):
                ell(0,0,0,3.4,5.2,4.2,mat('#d8320e',rough=.4,coat=.3))
                for i in range(46):a=rc.uniform(0,6.28);q=math.sqrt(rc.random());ell(2.8*(1-q*q*.6)+.4,math.cos(a)*q*4.6,math.sin(a)*q*3.7,.55,.95,.5,mat(rc.choice(['#ff7a3a','#ffb27a','#e84a1a','#ffd2a0']),rough=.35,coat=.4),rot=(rc.uniform(0,3),0,0),nu=10,nv=7)
                mz=mat('#fff8e6',rough=.22,coat=.7,sss=.2);ell(3.2,.4,.2,1.4,2.6,1.7,mz);tube([(4.,0,-.6),(5.2-hairb*.4,.4,-5.0),(4.6-hairb*.9,.2,-10.0),(5.0-hairb*1.4,.3,-13.2)],[1.3,.62,.5,.95],mz,nu=14)
        for i,s in((1,1),(0,-1)):
            a=arms[i];o=(.6,s*11.0,22.5-dy);k_,h=limb(o,a[0],4.6,a[1],4.8);h=(h[0],h[1]+s*.8,h[2]);cap(o,k_,1.7,1.6,skin);cap(k_,h,1.6,1.5,skin);v=(Vector(h)-Vector(k_)).normalized();p=Vector(h)+v;ell(*p,2.1,1.8,2.1,skin,nu=24,nv=16)
CUSTOM=dict(cubo=cubo,pixel=pixel,robot=robot,fantasma=ghost,suppli=suppli)
ALL=['capitano','cubo','pixel','gladiatore','robot','fantasma','vulcano','imperatore','oro','spaziale','ragno','suppli','skater']
SK['imperatore']['cape']=1
def draw(i,**k):
    if i in CUSTOM:CUSTOM[i](None,**k)
    else:person(dict(SK[i],id=i),**k)
if __name__=='__main__':
    reset();W=sys.argv[1:] or ALL
    for i in W:
        for j,p in enumerate([dict(legs=((.35,.1),(-.2,-.1)),arms=((.9,2.2),(-.9,-.5)),face='smile'),dict(legs=((1.05,.5),(-1.05,-1.9)),arms=((-1.1,.3),(1.1,2.5)),dy=-1.4,lean=.6,face='focus',hairb=2)]):
            clear();draw(i,**p);studio();camera(0,24,64,64,ppu=5);render(OUT+f't_{i}{j}.png',32)
        print(i,flush=True)
