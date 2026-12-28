"""scenes.py <qualita' f|b> <nome:strato> ...   (b = bozza)"""
from bg3d import *
RY=['#c8142c','#c8142c','#a8122a','#ffb41c','#ffc84a','#f4efe6','#8a0e20'];BL=['#1a5ad0','#1a5ad0','#0f3f9a','#f4f8ff','#2fa84a','#e03a3a','#7ab4ff']
SKYL={}
def cfg(name):   # luci: colore cielo, forza, sole(dir,forza,colore), secondo, foschia (colore, quanto far, quanto mid)
    return {
    '0':('#a8c8f4',1.0,(-.5,.7,-.85),3.6,'#fff0d4','#bfe0ff',.16,.03),'menu':('#5a3a72',.75,(-.55,.8,-.55),2.6,'#ff9a5a','#8a3a5a',.26,.06),
    '4':('#3a2a5e',.55,(-.2,.6,-1.),1.5,'#ffe4c8','#3a1238',.30,.10),'5':('#2a4a9a',.65,(-.2,.6,-1.),1.7,'#dfeaff','#123a86',.26,.06),
    '1':('#3a3480',.55,(-.5,.8,-.5),.9,'#8a9aff','#4a2a72',.42,.08),'2':('#d89a8a',.55,(-.75,.55,-.42),3.3,'#ffb45a','#ffb884',.40,.04),
    '3':('#b4d4f8',1.0,(-.6,.8,-.75),3.6,'#fff0cc','#d4e6f4',.46,.03),'6':('#8a2a3a',.6,(.35,.9,-.3),1.6,'#ff8a3a','#b8321e',.40,.10),
    '7':('#2a1060',.45,(-.3,.7,-.6),.7,'#c86aff','#3a0a6a',.34,.05),'8':('#3a4488',.95,(-.4,.7,-.8),1.0,'#8aa4ff','#1c2250',.40,.08),
    '9':('#2a5a46',.8,(-.3,.7,-.8),.9,'#b4ffc8','#143a2c',.34,.05)}[name]
def SNEAR(n):
    def f():
        w=mat('#eef2fa',rough=.3,metal=.3);k=mat('#1c1a28',rough=.5);gl=mat('#a8d4f0',rough=.05,coat=1.,alpha=.35);A,B_=('#1a5ad0','#f4f8ff') if n=='5' else ('#c8142c','#ffb41c')
        for x in(-330,110):
            box(x,16,1.5,150,26,3,k,bevel=.8);[cap((x+s*74,28,0),(x+s*74,26,34),1.4,1.3,w,nu=10) or tube([(x+s*74,26,34),(x+s*74,16,42),(x+s*74,2,41)],1.2,w,nu=8) for s in(-1,1)];V=[(x-74,26,34),(x+74,26,34),(x+74,16,42),(x-74,16,42),(x+74,2,41),(x-74,2,41)];obj(V,[(0,1,2,3),(3,2,4,5)],gl,smooth=False,M=ST[-1].copy(),solid=.8);cap((x-75,2,41),(x+75,2,41),1.5,1.5,w);box(x,29,17,150,1.2,32,gl,bevel=0)
            for i in range(9):
                q=x-64+i*16;c=mat(A if i%2 else B_,rough=.4,coat=.4);box(q,18,8.5,12,10,2.2,c,bevel=.8);box(q,23,16,12,2.2,14,c,bevel=.9)
                if i in(1,2,4,6,7):
                    with push(TR(q-1,15,.6,0,0,-.5,.52)):pass
                    with push(TR(q,13,9.6,0,0,0,1.35)):fan(['#1a5ad0','#f4f8ff'][i%2] if n=='5' else ['#c8142c','#ffb41c'][i%2],SKN[i%5],HAIR[i%5],1 if i in(4,7) else 0,0)
        for x in(-120,330):          # cameraman
            with push(TR(x,10,0,0,0,0,2.2)):fan('#2a2a38',SKN[x%4],HAIR[1],0,0)
            [cap((x+16,6,24),(x+16+a*7,6+b*4,0),.9,.8,k,nu=7) for a,b in((-1,0),(1,0),(0,1))];box(x+18,6,29,19,8,9,k,bevel=1.4);cyl(x+31,6,29,4,8,k,rot=(0,math.pi/2,0),bevel=.8);box(x+13,6,35,6,5,4,mat('#5a5a6e',rough=.4),bevel=.8);ell(x+9,1.6,31,.9,.5,.9,mat('#ff2a2a',emit=1.4),nu=8,nv=6)
        for x in(-200,-40,240,440):cap((x,8,0),(x,8,30),.9,.8,mat('#ffffff',rough=.4),nu=8);flag(x,8,25,15,10,[B_ if n!='5' else A],x*.3,pole=1,ang=0)
        for x,q in((-225,0),(-212,1),(208,2),(222,0),(400,1)):football(x,3,5,5,rot=(q,.3,.5),nu=60,nv=40)
        for x in(-446,180):lathe([(6,0),(7,2),(7,15),(6,17),(4,18.4)],mat('#ff7a1a',rough=.4,coat=.5),x,6,0,nu=24);cyl(x,6,20,4.4,3,mat('#ffffff',rough=.4),nu=20)
    per(f)
def STADIUM(n,lay,ph):
    if lay=='near':return SNEAR(n)
    night=n!='0';cols=BL if n=='5' else RY;sc=2 if n=='5' else 1;seat={'0':'#8a2438','menu':'#7a1c34','4':'#6a1428','5':'#123a7a'}[n]
    if lay=='far':stands_up(cols,ph,seat,sc,night,'#eef2fa' if n!='5' else '#cfe0ff')
    else:
        W={'0':['DAJE!','TRATTORIA','ER 10','SUPPLI E FIORI','CAPITANO'],'menu':['TOTTI DASH','DAJE!','2027','TRATTORIA','ER 10'],'4':['LA FINALE','IL CUCCHIAIO','DAJE!','10 - 9','ER 10'],'5':['BERLINO 2006','DAJE!','CAMPIONI','AZZURRI','ER 10']}[n]
        L=[('#ffcf3a','#8a0e20'),('#ffffff','#1a1020'),('#7a0a1c','#ffb41c')] if n!='5' else [('#ffffff','#0f3f9a'),('#0f3f9a','#f0f6ff')]
        stands_low(cols,ph,seat,L,sc,W,night)
        def f():
            r=random.Random(3);cs=[['#c8142c','#ffb41c'],['#ffb41c','#c8142c'],['#a8122a','#ffc84a','#a8122a']] if n!='5' else [['#2fa84a','#ffffff','#e03a3a'],['#1a5ad0','#ffffff'],['#ffffff','#1a5ad0']]
            for i in range(9):flag(-440+i*106+r.uniform(-20,20),30+r.uniform(0,40),62+r.uniform(-8,26),r.uniform(30,46),r.uniform(18,26),r.choice(cs),ph*2.1+i,ang=r.uniform(-.25,.35))
        per(f)
def LUX(n):
    c=cfg(n);world(c[0],c[1]);sun(c[2],c[3],c[4],.12);sun((.7,.5,.2),c[3]*.25,'#a8c0ff',.3)
def warm(x,y,z,p,s=20,c='#ffb45a',t=None):area((x,y,z),t or (x,y+40,z+40),s,p,c)
def S1(lay,ph):
    r=random.Random(12)
    if lay=='far':
        L=['#ffcf5a','#ffb03a','#ffe9a8','#ff9a4a'];x=-480;W=[52,70,46,64,58,80,50,66,44,72,60,54,76,48,60,60]
        def f():
            x=-480
            for i,w in enumerate(W):h=[84,128,98,150,90,120,146,104,92,134,110,152,96,124,88,116][i];palazzo(x+w/2,40+(i%3)*30,-14,w-2,h,['#5a4a9a','#6a4a8a','#4a4488','#74508e'][i%4],r,sh='#3a3a6a',roof='#4a2a5a',lit=L,shop=False,plain=True,trim='#7a68b4',p=.5);x+=w
            dome(-150,190,120,56,mat('#c8a4d0',rough=.7),mat('#8a78b8',rough=.6),mat('#ffcf5a',emit=1.));dome(330,200,126,26,mat('#a890c8',rough=.7),mat('#7a68a8',rough=.6),mat('#ffcf5a',emit=1.))
        per(f)
        for d in(-PW,0,PW):warm(d-150,90,150,260000,50,'#ffb870',(d-150,190,200))
    elif lay=='mid':
        def f():
            colosseum(-120,120,0,178,176,mat('#c89a74',rough=.8,bump=.4,bscale=.12),mat('#9a6a4a',rough=.85,bump=.3,bscale=.12),glow=mat('#5a2400',emit=1.,ecol='#ffb42a'))
            for x,h,s in((122,150,1),(212,118,2),(-374,138,3),(452,128,4)):pine(x,60,-4,h,'#2f5a4a',s,'#3a2a34')
            for x in(160,290,400,-330,-440):       # lampioni
                k=mat('#2a2438',rough=.4,metal=.6);tube([(x,20,0),(x,20,60),(x,20,72)],[1.9,1.2,1.0],k,nu=8);cyl(x,20,2,3.6,5,k,nu=16);[tube([(x,20,68),(x+s*6,20,74),(x+s*11,20,70)],.8,k,nu=6) or ell(x+s*11,20,66,3.4,3.4,4.4,mat('#ffe6a0',emit=1.3),nu=14,nv=10) for s in(-1,1)]
        per(f);box(0,30,-3,PW*3,60,6,mat('#4a3a6a',rough=.8),bevel=1)
        for d in(-PW,0,PW):[warm(d-120+a*110,-150-20*(1-abs(a)),30,430000,90,'#ff9a4a',(d-120+a*90,60,110)) for a in(-1,0,1)];[warm(d+x,-4,74,26000,8,'#ffe0a0',(d+x,30,0)) for x in(160,290,400,-330,-440)]
    else:
        def f():
            rr=random.Random(5);w=mat('#6a5a94',rough=.8,bump=.3,bscale=.3)
            for i in range(24):box(-480+i*40+20,10,11+(i%2),39,12,22,mat(['#6a5a94','#72629e','#62528a'][i%3],rough=.8,bump=.3,bscale=.3),bevel=1.2)
            box(0,8,24.4,960,18,3.4,mat('#8a7ab4',rough=.6),bevel=.8)
            for x in(-400,-250,-90,60,210,370):
                for q in range(7):ell(x+rr.uniform(-20,20),2+rr.uniform(-3,3),6+rr.uniform(0,7),rr.uniform(7,12),7,rr.uniform(6,10),mat(rr.choice(['#2a5a4a','#326a54','#244e40']),rough=.85,bump=.9,bscale=.3),nu=14,nv=10)
            text('DAJE!',17,.5,mat('#ff5a4a',rough=.8),x=-165,y=3.2,z=12.4,bevel=0);text('ER 10 E UNO SOLO',9.4,.5,mat('#ffcf3a',rough=.8),x=135,y=3.2,z=12,bevel=0)
        per(f)
def STATUE(x,y,z,s,seed=0):
    m=mat('#f0e4cc',rough=.55,bump=.12,bscale=.6);box(x,y,z+5,30*s/1.6,26*s/1.6,10,m,bevel=1);box(x,y,z+22,24*s/1.6,20*s/1.6,26,m,bevel=.8);box(x,y,z+36,29*s/1.6,25*s/1.6,4,m,bevel=1)
    old=set(bpy.data.objects)
    with push(TR(x,y,z+37,0,0,0,s)):draw('imperatore',legs=((.2,.05),(-.25,-.2)),arms=((2.6,2.95),(-.35,.35)) if seed%2 else ((1.3,1.7),(-.35,.35)),face='ok')
    for o in set(bpy.data.objects)-old:
        if o.type in('MESH','FONT') and o.data.materials:o.data.materials[0]=m
def brazier(x,y,z,s=1.):
    k=mat('#7a4a24',rough=.35,metal=.9);[cap((x+math.cos(a)*7*s,y+math.sin(a)*5*s,z),(x+math.cos(a)*3*s,y+math.sin(a)*2*s,z+24*s),1.*s,.9*s,k,nu=7) for a in(-2.6,-.5,1.57)];lathe([(2,0),(8,2.4),(11,8),(11.8,8),(8.6,1),(2,-1.4)],k,x,y,z+24*s,sub=1)
    with push(TR(x,y,z+28*s,0,0,0,s)):flame(0,0,26,9)
def S2(lay,ph):
    m,md=mat('#f4dcb0',rough=.7,bump=.15,bscale=.3),mat('#d8b080',rough=.75,bump=.15,bscale=.3)
    if lay=='far':
        def f():
            r=random.Random(4)
            for i in range(9):ell(-480+i*120+r.uniform(-20,20),320,-30,r.uniform(110,160),60,r.uniform(80,130),mat(['#c89a64','#b88a58','#d0a470'][i%3],rough=.95,bump=.6,bscale=.05),nu=40,nv=24)
            B=proto(lambda:(bay(40,74,27,64,12,md,n=12,bev=.3),box(0,-1,76,41,15,4,m,bevel=.6),[bay(20,30,13,25,12,md,z=78,x=s*10,n=10) for s in(-1,1)],box(0,-1,109.6,41,15,3.6,m,bevel=.6)))
            [inst(B,-460+i*40,170,0) for i in range(24)]
            temple(-300,120,-6,120,58,m,md,6);temple(120,110,-6,150,66,m,md,6)
            for x,h,s in((-190,96,1),(20,88,2),(260,104,3),(400,84,4),(-420,90,5)):cypress(x,90,-6,h,'#5a7a40',s)
            dome(330,140,0,46,m,md)
        per(f)
    elif lay=='mid':
        def f():
            temple(-300,90,0,236,122,m,md,7);temple(196,110,0,176,96,m,md,6)
            for x,h,s in((-116,176,1),(330,160,2),(60,128,5)):pine(x,70,-4,h,'#6a8a3a',s,'#7a4a2a')
            for x,h,s in((408,112,1),(436,128,2),(-464,120,3)):cypress(x,60,-4,h,'#4a7038',s)
            STATUE(-50,30,0,1.9,1);STATUE(372,26,0,1.9,0)
            for x,h in((84,96),(110,54)):r=9;column(x,30,0,r,h,m)       # rovine
            with push(TR(142,24,8,0,math.pi/2-.05,.12)):fluted(8.4,54,m)
        per(f);box(0,60,-4,PW*3,160,8,md,bevel=1)
    else:
        def f():
            r=random.Random(8)
            for i in range(48):lathe([(3.4,0),(2,3),(4.4,9),(2.6,15),(1.8,17),(3.2,19)],m,-480+i*20+10,8,4,nu=16)
            box(0,8,2,960,12,4.4,m,bevel=.8);box(0,8,24.6,960,13,4,m,bevel=1.)
            for x in(-480+160,0,320):box(x,7,16,18,18,32,m,bevel=1.);box(x,7,33.4,22,22,4,m,bevel=1.)
            for x in(-320,320):brazier(x,7,34,.9)
            wt=mat('#c8683a',rough=.5)
            with push(TR(0,7,49)):lathe([(1,-13),(5,-11),(8.6,-2),(9,3),(5.6,9),(3,12),(4.2,16)],wt);[torus(s*6.2,0,9.6,3.8,1.,wt,rot=(math.pi/2,0,0)) for s in(-1,1)]
        per(f);
        for d in(-PW,0,PW):[warm(d+x,-20,60,40000,10,'#ff9a3a',(d+x,10,20)) for x in(-320,320)]
def laundry(x,y,z,w,r):
    k=mat('#4a4048');P=[(x+w*i/8,y,z-7*math.sin(math.pi*i/8)) for i in range(9)];tube(P,.5,k,nu=5,k=2);n=int(w//17)
    for i in range(n):
        t=(i+.5)/n;px=x+w*t;pz=z-7*math.sin(math.pi*t)-.6;c=r.choice(['#c8142c','#ffb41c','#ffffff','#5aa8e8','#c8142c','#f4efe6'])
        if i%3!=2:ext([(-4.4,0),(4.4,0),(8,-3.4),(6,-6.6),(4.2,-5),(4.4,-15),(-4.4,-15),(-4.2,-5),(-6,-6.6),(-8,-3.4)][::-1],1.,mat(c,rough=.8),px,y-.6,pz,rot=(r.uniform(-.1,.1),r.uniform(-.08,.08),r.uniform(-.2,.2)),bevel=.3);text('10',6,.3,mat('#ffcf3a' if c=='#c8142c' else '#a8122a'),px,y-1.6,pz-9,bevel=0) if c in('#c8142c','#ffb41c','#ffffff') else None
        else:box(px,y-.6,pz-8,12,.9,16,mat(c,rough=.8),bevel=.3)
def vespa(x,y,z,c='#6ad0b4',s=1.):
    with push(TR(x,y,z,0,0,0,s)):
        b=mat(c,rough=.18,coat=1.);k=mat('#17171f',rough=.6);w=mat('#cfd4e0',rough=.25,metal=.9);[torus(q,0,5,3.8,1.7,k,rot=(math.pi/2,0,0),nu=28) or cyl(q,0,5,2.6,2.4,w,rot=(math.pi/2,0,0),nu=20) for q in(-11,12)]
        ell(-9,0,10,9.4,4.4,6,b);ell(-9,-3.4,8.6,6,2.2,4.4,b);box(2,0,5.4,14,7,1.8,b,bevel=.7);tube([(9,0,5.4),(10.6,0,12),(9.6,0,22)],[2.6,2.4,1.9],b,nu=14,flat=2.);ell(12.6,0,9.4,4.6,2.4,3.,b);ell(9.6,0,23.4,3.,2.6,2.5,b);ell(12.4,0,23.6,1.4,1.7,1.7,mat('#fff6d0',emit=.8));tube([(-15,0,15.4),(-8,0,16.6),(-1,0,15.8)],[2,2.6,1.6],mat('#6a3018',rough=.5),nu=12,flat=1.3);cap((9.4,-6,25.4),(9.4,6,25.4),.8,.8,k)
def S3(lay,ph):
    r=random.Random(31)
    if lay=='far':
        def f():
            x=-480
            for i,w in enumerate([70,88,64,96,72,84,60,92,76,82,90,86]):h=[190,226,176,240,204,166,232,196,218,180,236,202][i];palazzo(x+w/2,60+(i%2)*40,-20,w-2,h,['#e8a874','#d88a64','#f0bc84','#e0986e'][i%4],r,sh='#6a8a7a',roof='#b0603c',shop=False,plain=True,trim='#fbe8d0');x+=w
            for i in range(10):q=-440+i*94;cap((q,60,200),(q,60,268),.8,.6,mat('#6a5a64'),nu=5);[cap((q-9+j,60,250+j*5),(q+9-j,60,250+j*5),.5,.5,mat('#6a5a64'),nu=5) for j in range(4)]
            dome(60,240,150,50,mat('#f0e0d0',rough=.7),mat('#a8b4c4',rough=.6))
        per(f)
    elif lay=='mid':
        def f():
            x=-480;W=[118,96,132,104,86,124,110,92,98];C=['#f0a03a','#e0603a','#ffc45a','#d8483a','#f4b088','#e88a48','#f0c878','#c8503a','#f2a45a'];Hh=[176,140,196,158,128,184,150,204,144];S=['#2f7a4a','#3a6a8a','#2f7a4a','#5a7a3a','#2f7a4a','#7a3a2a','#2f7a4a','#3a7a6a','#2f7a4a']
            for i,w in enumerate(W):palazzo(x+w/2,30+(i%3)*7,0,w-1.5,Hh[i],C[i],r,sh=S[i]);x+=w
            for x,z,w in((-400,128,104),(-150,118,120),(130,150,96),(330,116,110)):laundry(x,14,z,w,r)
            box(-60,22,226,1,1,1,mat('#ffffff'))
        per(f);box(0,30,-2,PW*3,80,4,mat('#a89aa8',rough=.8),bevel=.6)
    else:
        def f():
            k=mat('#2a3a34',rough=.4,metal=.5)
            for x in(-360,-40,280):tube([(x,14,0),(x,14,70),(x,14,86)],[2.2,1.4,1.1],k,nu=8);cyl(x,14,3,4.4,7,k,nu=16);tube([(x,14,84),(x+10,14,92),(x+18,14,86)],.9,k,nu=6);lathe([(5.4,0),(4,5),(1,7)],k,x+18,14,81);ell(x+18,14,80,3.6,3.6,3.2,mat('#fff4d0',emit=.7),nu=14,nv=9)
            vespa(-250,8,0,'#6ad0b4',1.25);vespa(96,8,0,'#e8283a',1.25);vespa(410,8,0,'#ffc83a',1.25)
            for x in(-160,-120,190,226):   # tavolini del bar
                w=mat('#f4efe6',rough=.4);cyl(x,10,17,9,1.4,w,nu=28);cap((x,10,1),(x,10,17),.9,.9,k,nu=8);cyl(x,10,.8,5,1.4,k,nu=20);[box(x+s*14,10,9,9,9,1.4,mat('#c8142c',rough=.5),bevel=.4) or box(x+s*18,10,16,1.4,9,13,mat('#c8142c',rough=.5),bevel=.4) or [cap((x+s*14+a,10+b,0),(x+s*14+a,10+b,9),.6,.6,k,nu=6) for a in(-3.6,3.6) for b in(-3.4,3.4)] for s in(-1,1)]
            for x in(-140,208):cap((x,14,0),(x,14,52),1.1,1.,mat('#e8e0d0'));[ext([(0,0),(9.2,-9),(-0.01,-9)][::-1],0.8,mat('#c8142c' if q%2 else '#ffffff',rough=.7),0,0,0) if 0 else None for q in range(2)];lathe([(0,14),(16,6),(30,0),(30,-1)],mat('#d8203a',rough=.7),x,14,46,nu=8)
            r2=random.Random(2)
            for x in(-440,-300,20,150,350,460):       # vasi
                lathe([(5,0),(7,10),(7.8,12),(6.6,12)],mat('#c8602c',rough=.7),x,8,0,nu=24);[ell(x+r2.uniform(-5,5),8,15+r2.uniform(0,8),5.4,5,5.4,mat(r2.choice(['#3f9a44','#4aa84e','#2f8238']),rough=.85,bump=.9,bscale=.4),nu=12,nv=9) for _ in range(6)];[ell(x+r2.uniform(-8,8),2.6,16+r2.uniform(-1,8),1.3,1.1,1.3,mat(r2.choice(['#ff3a6a','#ffcf3a','#ff7ac0'])),nu=8,nv=6) for _ in range(9)]
        per(f)
def banner(x,y,z,w,h,c='#a8122a',s='10'):
    g=GOLD();cap((x-w/2-4,y,z),(x+w/2+4,y,z),1.5,1.5,g);[ell(x+q*(w/2+5),y,z,2.6,2.6,2.6,g,nu=14,nv=10) for q in(-1,1)];V=[];n,mv=12,14
    for i in range(n+1):
        for j in range(mv+1):u,v=i/n,j/mv;V.append((x-w/2+w*u,y-1.2-1.8*math.sin(u*9+v*2)*v,z-v*(h-(0 if abs(u-.5)>.499 else h*.16*(1-abs(u-.5)*2)))))
    obj(V,[(i*(mv+1)+j,(i+1)*(mv+1)+j,(i+1)*(mv+1)+j+1,i*(mv+1)+j+1) for i in range(n) for j in range(mv)],mat(c,rough=.7,sheen=.4),M=ST[-1].copy(),solid=.8);[cap((x+q*w*.42,y-3.4,z-3),(x+q*w*.42,y-3.8,z-h*.8),.8,.8,g,nu=6) for q in(-1,1)];text(s,w*.42,1.2,g,x,y-5,z-h*.42,bevel=.4)
def S6(lay,ph):
    c,cd=mat('#8a2438',rough=.7,bump=.2,bscale=.2),mat('#5a1426',rough=.75,bump=.2,bscale=.2);g=GOLD()
    if lay=='far':
        def f():
            colosseum(170,150,-4,170,170,mat('#a8303a',rough=.8),mat('#7a1c2c',rough=.8),glow=mat('#ffa02a',emit=.95));dome(-250,170,40,74,mat('#9a2c3a',rough=.7),mat('#7a1c30',rough=.6),mat('#ffb43a',emit=1.));box(-250,190,20,260,60,80,cd,bevel=1)
            B=proto(lambda:(bay(40,62,27,54,12,cd,n=12),box(0,-1,64,41,15,4,c,bevel=.6)));[inst(B,-460+i*40,60,-6) for i in range(24)]
        per(f)
    elif lay=='mid':
        def f():
            for x in(-400,-160,80,320):column(x,60,0,19,216,mat('#6a1a2e',rough=.4,coat=.4),g);box(x,60,230,64,64,14,cd,bevel=2);box(x,56,221,70,70,5,g,bevel=1)
            for x in(-280,-40,200,440):banner(x,50,206,56,120)
            [ (cyl(x,46,60,24,5,mat('#a8122a',rough=.3,coat=.7),rot=(math.pi/2,0,0)),torus(x,43,60,23,2,g,rot=(math.pi/2,0,0)),text('SPQR',12,2,g,x,41,60,bevel=.3)) for x in(-280,200)]
            for x in(-40,440):brazier(x,30,0,1.7)
        per(f);box(0,60,246,PW*3,90,20,cd,bevel=2);box(0,56,235,PW*3,94,4,g,bevel=1);box(0,60,-3,PW*3,120,6,cd,bevel=1)
        for d in(-PW,0,PW):[warm(d+x,-30,80,160000,20,'#ff8a2a',(d+x,50,90)) for x in(-40,440)];[warm(d+x,-120,60,90000,60,'#ff6a3a',(d+x,50,120)) for x in(-280,200)]
    else:
        def f():
            for i in range(24):box(-480+i*40+20,10,9,38,12,18,mat(['#7a1c30','#8a2438','#6a1428'][i%3],rough=.7,bump=.2,bscale=.3),bevel=1.3)
            box(0,8,20,960,16,3.6,g,bevel=.9)
            for x in(-360,-120,120,360):box(x,8,14,22,20,30,cd,bevel=1.4);box(x,8,30,26,24,4,g,bevel=1.);brazier(x,8,32,.8)
        per(f);
        for d in(-PW,0,PW):[warm(d+x,-24,54,50000,10,'#ff8a2a',(d+x,10,10)) for x in(-360,-120,120,360)]
def neonbox(x,y,z,w,h,c,r,cs):
    box(x,y+20,z+h/2,w,40,h,mat('#120828',rough=.15,coat=1.),bevel=.6);e=neon(c,1.);[cap((x+s*w/2,y-.6,z),(x+s*w/2,y-.6,z+h),.9,.9,e,nu=6) for s in(-1,1)];cap((x-w/2,y-.6,z+h),(x+w/2,y-.6,z+h),.9,.9,e,nu=6);nx,nz=int(w//9),int(h//11)
    for i in range(nx):
        for j in range(nz):
            if r.random()<.42:box(x-w/2+w*(i+.5)/nx,y-.6,z+6+j*11,4.6,1,6,neon(r.choice(cs),r.uniform(.45,1.)),bevel=0)
def S7(lay,ph):
    r=random.Random(70);C=['#27e8ff','#ff2d8e','#ffc83a','#8a5aff']
    if lay=='far':
        def f():
            x=-480
            for i,w in enumerate([66,84,58,90,72,64,96,60,78,88,70,62,72]):h=[130,196,160,232,150,250,180,120,214,168,240,140,190][i];neonbox(x+w/2,40+(i%3)*20,-8,w-8,h,C[i%4],r,C);x+=w
        per(f)
    elif lay=='mid':
        def f():
            p=neon('#ff2d8e',1.);b=mat('#1c0a44',rough=.2,coat=1.);R_,H_,N=176,166,22;hs=[.27,.27,.25,.21];zz=0
            for st in range(4):
                h=H_*hs[st]
                for i in range(N):
                    a=-math.pi*(i+.5)/N
                    if math.cos(a)>[2,.93,.55,.3][st]:continue
                    w=math.pi*R_/N*1.02;x,y=-80+math.cos(a)*R_,110+math.sin(a)*R_*.55;rz=math.atan2(math.sin(a)/.55,math.cos(a))+math.pi/2
                    with push(TR(x,y,zz,0,0,rz)):
                        if st<3:
                            bay(w,h,w*.6,h*.74,5,b,n=10);q=w*.3;tube([(-q,-3.4,0),(-q,-3.4,h*.74-q)]+[(-q*math.cos(t),-3.4,h*.74-q+q*math.sin(t)) for t in np.linspace(.4,2.74,6)]+[(q,-3.4,h*.74-q),(q,-3.4,0)],.95,neon('#27e8ff' if st==1 else '#ff2d8e',1.),nu=6,k=2)
                        else:box(0,0,h/2,w,5,h,b,bevel=.2);box(0,-3,h*.5,w*.22,1,h*.3,neon('#ffc83a',1.),bevel=0)
                        cap((-w/2,-3.6,h),(w/2,-3.6,h),1.,1.,p,nu=6)
                zz+=h
            for x,h in((190,236),(300,170),(420,214),(-390,190)):
                ext([(-24,0),(24,0),(8,h),(-8,h)],20,b,x,70,0,bevel=1.);[cap((x+s*24,59,0),(x+s*8,59,h),1.1,1.1,neon('#27e8ff',1.)) for s in(-1,1)];[cap((x-24+16*t,59,h*t),(x+24-16*t,59,h*t),.9,.9,neon(C[int(t*10)%4],1.)) for t in(.2,.4,.6,.8,1.)];ell(x,64,h+9,6,6,6,neon('#ff2d8e',1.))
            ledtext('ER 10',246,40,120,40,'#ffc83a','#1a0634',k=1.);ledtext('2027',-330,40,150,34,'#27e8ff','#1a0634',k=1.)
        per(f);box(0,60,-3,PW*3,120,6,mat('#12062c',rough=.1,coat=1.),bevel=.5)
    else:
        def f():
            b=mat('#241052',rough=.2,coat=1.)
            for i in range(16):
                x=-480+i*60+30;ext([(-27,0),(27,0),(23,22),(-23,22)],8,b,x,10,0,bevel=1.);[cap((x-20,5,z),(x+20,5,z),1.,1.,neon(C[(i+q)%2],1.),nu=6) for q,z in enumerate((6,15))]
            for x in(-330,-90,150,390):cap((x,14,0),(x,14,74),1.6,1.2,b);torus(x,14,80,7,1.2,neon('#ff2d8e' if x%4 else '#27e8ff',1.),rot=(math.pi/2,0,0));ell(x,14,80,3.4,3.4,3.4,neon('#ffffff',1.))
        per(f)
def web(x,y,z,R_,a0,a1,m):
    n=6;A=[a0+(a1-a0)*i/n for i in range(n+1)];[cap((x,y,z),(x+math.cos(a)*R_,y,z+math.sin(a)*R_),.35,.3,m,nu=4) for a in A]
    for k in(.25,.42,.6,.78,.95):
        for a,b in zip(A,A[1:]):mm=(a+b)/2;tube([(x+math.cos(a)*R_*k,y,z+math.sin(a)*R_*k),(x+math.cos(mm)*R_*k*.9,y,z+math.sin(mm)*R_*k*.9),(x+math.cos(b)*R_*k,y,z+math.sin(b)*R_*k)],.28,m,nu=4,k=3,caps=False)
def spider(x,y,z,s,line=0.):
    b=mat('#241a3e',rough=.4,coat=.6);ell(x,y,z,7*s,6*s,8*s,b);ell(x,y-2*s,z+9*s,4.4*s,4*s,4.2*s,b)
    for q in(-1,1):
        ell(x+q*1.8*s,y-5.6*s,z+9.6*s,1.2*s,.8*s,1.2*s,mat('#ff4a2a',emit=1.2),nu=10,nv=8)
        for i in range(4):a=1.0-i*.5;tube([(x+q*4*s,y,z+4*s-i*2*s),(x+q*13*s,y,z+2*s+math.sin(a)*15*s),(x+q*17*s,y,z-6*s+math.sin(a-.6)*17*s)],[1.1*s,.9*s,.3*s],b,nu=7,k=4)
    if line:cap((x,y,z+12*s),(x,y,z+line),.35,.35,mat('#c8ccf0'),nu=4)
    text('10',6*s,.4,mat('#ffc83a',emit=.5),x,y-6.4*s,z-.5*s,bevel=0)
def S8(lay,ph):
    a,b=mat('#4a5490',rough=.85,bump=.5,bscale=.12),mat('#38407a',rough=.85,bump=.5,bscale=.12);wb=mat('#c8d0f4',rough=.6,emit=.15)
    if lay=='far':
        B=proto(lambda:(bay(120,150,78,128,26,b,n=20,bev=.6),box(0,-3,153,121,32,7,a,bevel=1.),[bay(60,84,36,66,26,b,z=157,x=s*30,n=16,bev=.5) for s in(-1,1)],box(0,-3,244,121,32,7,a,bevel=1.),[cap((s*60,-15,0),(s*60,-15,150),6,5.4,a,nu=12) for s in(-1,1)]))
        def f():[inst(B,-420+i*120,60,0) for i in range(8)];[web(-420+i*240+37,40,128,46,2.0,3.9,wb) for i in range(4)]
        per(f);box(0,190,130,PW*3,4,300,mat('#141a40',rough=1.),bevel=0)
        for d in(-PW,0,PW):[area((d-300+i*240,150,60),(d-300+i*240,60,90),60,240000,'#6a8aff') for i in range(4)]
    elif lay=='mid':
        def f():
            for i,x in enumerate((-420,-180,60,300)):
                [box(x,50,14+j*28,54-(j%2)*3,44,27,mat(['#5a649e','#525c94','#626ca8'][(i+j)%3],rough=.85,bump=.5,bscale=.15),bevel=1.8) for j in range(9)];box(x,48,204,72,58,10,a,bevel=2)
                k=mat('#8a6a3a',rough=.35,metal=.9);tube([(x,28,112),(x,14,116),(x,10,124)],[1.6,1.4,1.2],k,nu=8);lathe([(2,0),(5,2),(6,7),(5,7)],k,x,10,122);
                with push(TR(x,10,126)):flame(0,0,20,5.4)
                web(x+26,20,196,64,3.5,4.72,wb);web(x-26,20,196,52,4.72,5.9,wb)
            for x,z,s in((-300,150,1.2),(170,118,1.5),(400,170,1.)):spider(x,30,z,s,130)
            r=random.Random(3)
            for x in(-330,150,420):      # ossa
                for _ in range(9):
                    px,pz=x+r.uniform(-26,26),4+r.uniform(0,9);bn=mat('#e4dcc8',rough=.6);ell(px,24+r.uniform(-6,6),pz+2,5.4,5,5.6,bn,nu=16,nv=12);[ell(px+s*2,18.4,pz+2.4,1.5,1.,1.7,mat('#0c0a18'),nu=8,nv=6) for s in(-1,1)]
        per(f);box(0,60,-3,PW*3,120,6,b,bevel=1)
        for d in(-PW,0,PW):[warm(d+x,-24,140,120000,14,'#ffa84a',(d+x,50,110)) for x in(-420,-180,60,300)]
    else:
        def f():
            r=random.Random(6)
            for i in range(26):x=-480+i*37+r.uniform(-9,9);h=r.uniform(12,30);crystal(x,0,h,r.uniform(5,8),mat(r.choice(['#4a3f8a','#5a4aa0','#3f367a']),rough=.25,coat=.6),r.uniform(-.2,.2),y=8+r.uniform(-4,4))
            for x in(-380,-210,-20,130,290,440):       # candele
                for q in range(3):h=r.uniform(8,18);cyl(x-7+q*7,3,h/2,2.4,h,mat('#fff2d0',rough=.4,sss=.3),nu=16,bevel=.6);flame(x-7+q*7,h,7,1.8,y=3,seed=q)
        per(f)
        for d in(-PW,0,PW):[warm(d+x,-14,26,16000,6,'#ffb45a',(d+x,8,4)) for x in(-380,-210,-20,130,290,440)]
def S9(lay,ph):
    a,b=mat('#4a7a64',rough=.8,bump=.4,bscale=.2),mat('#35604c',rough=.85,bump=.4,bscale=.2);s=mat('#8ae830',rough=.05,coat=1.,emit=.42,ecol='#6ad020')
    def bricks(x0,x1,z0,z1,y,cs,r,hole=None):
        for j in range(int((z1-z0)//13)+1):
            for i in range(int((x1-x0)//30)+2):
                x=x0+i*30-(15 if j%2 else 0);z=z0+j*13+6
                if hole and hole(x,z):continue
                box(x,y,z,28.6,8,11.8,mat(r.choice(cs),rough=.8,bump=.4,bscale=.3),bevel=1.3,seg=2)
    if lay=='far':
        def f():
            r=random.Random(4);H_=lambda x,z:any(abs(x-c)<62 and (z<96 or (x-c)**2+(z-96)**2<62**2) for c in(-360,-120,120,360));bricks(-480,470,0,250,60,['#2f5a48','#2a5040','#366650'],r,H_)
            for c in(-360,-120,120,360):
                for i in range(15):t=math.pi*i/14;box(c+math.cos(t)*68,52,96+math.sin(t)*68,14,16,17,a,bevel=1.6,rot=(0,math.pi/2-t+math.pi/2,0))
                [box(c+q*68,52,z*16+8,17,16,15,a,bevel=1.6) for q in(-1,1) for z in range(6)]
                if (c//240)%2==ph%2 or 1:
                    for ex,ez in((-26,70),(18,104),(30,48)):[ell(c+ex+q*5,90,ez,2.8,1.6,2.8,mat('#ff3a1a',emit=1.2),nu=10,nv=8) for q in(-1,1)]
            box(0,110,120,960,4,300,mat('#07120e',rough=1.),bevel=0)
        per(f);[cap((-1500,40,z),(1500,40,z),r_,r_,mat(c,rough=.35,metal=.7)) for z,r_,c in((214,9,'#5a8a76'),(234,5,'#8a6a4a'))];[torus(-1440+i*96,40,214,9,2.4,mat('#7aa892',rough=.35,metal=.7),rot=(0,math.pi/2,0)) for i in range(31)]
    elif lay=='mid':
        def f():
            p=mat('#7a96a4',rough=.35,metal=.75);pd=mat('#5a7484',rough=.4,metal=.75)
            for x,z in((-330,150),(210,120)):
                cyl(x-34,40,z,26,90,pd,rot=(0,math.pi/2,0),bevel=2);cyl(x+12,40,z,31,12,p,rot=(0,math.pi/2,0),bevel=2);[ell(x+13,40+math.cos(q)*27,z+math.sin(q)*27,2.4,2.4,2.4,p,nu=10,nv=7) for q in np.linspace(0,6.28,11)];tube([(x+10,40,z+4),(x+34,38,z-4),(x+44,36,z-40),(x+46,36,-6)],[19,18,16,21],s,nu=20);[ell(x+46+q*13,34,3,14,12,8,s) for q in(-1,0,1)]
            for x,h in((-90,250),(400,250)):cap((x,60,-5),(x,60,h),13,13,pd);[torus(x,60,z,13,3.4,p) for z in(40,120,200)];
            k=mat('#c8283a',rough=.3,metal=.5);torus(-90,42,90,15,2.4,k,rot=(math.pi/2,0,0));[cap((-90,42,90),(-90+math.cos(q)*15,42,90+math.sin(q)*15),1.6,1.4,k) for q in(.6,2.7,4.8)]
            for x in(20,330):      # cartello
                w=mat('#7a5a3a',rough=.8);cap((x,26,0),(x,26,56),2.4,2.2,w);box(x,22,62,84,4,36,mat('#6ab4e4',rough=.6),bevel=1.2,rot=(0,.05,0));box(x,20,62,78,2,30,mat('#f0f6ff',rough=.6),bevel=.6,rot=(0,.05,0));text('TANA DER',11,.5,mat('#1f4a7a'),x,18.4,68,bevel=0);text('TOPO',11,.5,mat('#1f4a7a'),x,18.4,55,bevel=0)
            r=random.Random(8);[ell(x+r.uniform(-20,20),20,3,r.uniform(9,16),8,r.uniform(4,8),s) for x in(-420,-200,100,290,450) for _ in range(3)]
        per(f);box(0,50,-4,PW*3,120,8,b,bevel=1)
        for d in(-PW,0,PW):[area((d+x,-10,30),(d+x,40,60),30,60000,'#8aff4a') for x in(-284,256)]
    else:
        def f():
            r=random.Random(9);w=mat('#7a5434',rough=.7,bump=.3,bscale=.3);m=mat('#8a9aa4',rough=.35,metal=.8)
            for x in(-400,-120,170,400):lathe([(9,0),(11.6,9),(12,14),(11.6,19),(9,28),(8,28)],w,x,8,0,nu=28);[torus(x,8,z,q,1.,m,nu=28) for z,q in((6,11.2),(22,11.0))];ell(x,8,28,8.6,8.6,3,s)
            for x in(-250,40,300):         # formaggi
                ext([(-13,0),(13,0),(13,11),(-13,4)],13,mat('#ffc83a',rough=.35,coat=.4),x,8,0,bevel=1.);[ell(x+a,1.4,z,1.9,.8,1.9,mat('#d8941a'),nu=10,nv=8) for a,z in((-6,3),(3,4.4),(9,7.4))]
            for x in(-330,-190,-40,110,240,350,460):[ell(x+r.uniform(-16,16),6,1.6,r.uniform(7,14),6,r.uniform(3,6),s) for _ in range(3)]
        per(f)
def scene(n,lay,ph=0):
    LUX(n)
    if n in('0','4','5','menu'):STADIUM(n,lay,ph)
    else:globals()['S'+n](lay,ph)
def haze(im,c,k,grad=.35):          # prospettiva aerea
    a=np.array(im).astype(np.float32);h=a.shape[0];t=np.linspace(0,1,h)[:,None,None]**2*grad+k;t=np.clip(t,0,.9);a[...,:3]=a[...,:3]*(1-t)+np.array([int(c[i:i+2],16) for i in(1,3,5)])*t;return Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
def wrapx(p):                       # controllo e sfumatura della giunta
    return p
HGT={'far':270,'mid':270,'near':110}
if __name__=='__main__':
    reset();q=sys.argv[1];s=bpy.context.scene
    for a in sys.argv[2:]:
        n,lay=a.split(':');st=n in('0','4','5','menu') and lay in('far','mid') and q!='b';frames=([0,1,2] if lay=='mid' else [0,2]) if st else [0]
        for ph in frames:
            t=time.time();clear()
            for c in list(bpy.data.collections):bpy.data.collections.remove(c)
            scene(n,lay,ph);tb=time.time()-t;H_=HGT[lay];ppu=(1.4 if lay=='far' else 1.6 if lay=='mid' else 2.) if q!='b' else 1.;camera(0,H_/2-6,PW,H_,dist=700,ppu=ppu);p=OUT+f'_b_{os.getpid()}.png';render(p,12 if q!='b' else 10);im=Image.open(p).convert('RGBA');c=cfg(n);k=c[6] if lay=='far' else c[7]*(1 if lay=='mid' else .5);im=haze(im,c[5],k,.35 if lay=='far' else .12 if lay=='mid' else 0);nm=f'bg_{n}_{lay}'+(str(ph) if st else '');im.save(FO+nm+'.png');print(nm,im.size,round(tb,1),round(time.time()-t,1),flush=True)
