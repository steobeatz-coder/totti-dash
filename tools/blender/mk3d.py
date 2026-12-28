"""Basi per l'editor delle skin: foglio bianco illuminato (a), due maschere di zona (m1,m2), accessori a parte (acc0-5)"""
from chars import *
import totti3d
SEN=dict(shirt='#a80001',trim='#00a802',shorts='#0003a8',socks='#a8a804',hair='#a805a8',skin='#06a8a8')
ROLE={'shirt':(0,(1,0,0)),'trim':(0,(0,1,0)),'shorts':(0,(0,0,1)),'socks':(1,(1,0,0)),'hair':(1,(0,1,0)),'skin':(1,(0,0,1))}
near=lambda a,b:max(abs(a[i]-b[i]) for i in range(3))<.004
REF={k:tuple(srgb(v)) for k,v in SEN.items()};REF.update({'hair+':tuple(srgb(lt(SEN['hair'],.16))),'hair-':tuple(srgb(dk(SEN['hair'],.3)))})
ACCO=[]
def hat(M_):
    c=mat('#1a2a7a',rough=.7,sheen=.4);w=mat('#f4f0e6',rough=.6)
    ell(-1.2,0,3.4,10.6,10.5,8.6,c,nu=56,nv=40,f=lambda x,y,z:(x,y,max(z,-.12)));torus(-1.2,0,3.0,1,.06,w,sx=10.75,sy=10.65,flat=9.)
    V=[];n=22
    for i in range(n+1):
        t=-1.15+2.3*i/n
        for r_,z in((9.2,3.2),(9.2,2.4),(17.4-3.4*abs(t)**2.2,1.7),(17.4-3.4*abs(t)**2.2,2.5)):V.append((math.cos(t)*r_-1.2,math.sin(t)*min(r_,11.4),z))
    F=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(n) for j in range(4)]+[(0,1,2,3),(n*4+3,n*4+2,n*4+1,n*4)];obj(V,F,c,M=ST[-1].copy());ell(-1.2,0,11.9,1.2,1.2,.8,w)
KIND=['band','helmet','wreath','hat','crown','visor'];CUR=[None]
_acc=totti3d.acc
def acc(sk,M_,hb):
    k=CUR[0]
    if k is None:return
    o0=set(bpy.data.objects)
    if k=='band':torus(-1.0,0,4.7,1,.085,mat('#15151d',rough=.35,coat=.4),rot=(0,-.26,0),sx=9.7,sy=9.75,flat=10.5)
    elif k=='hat':hat(M_)
    else:_acc(dict(sk,acc=k),M_,hb)
    ACCO[:]=[o for o in bpy.data.objects if o not in o0]
totti3d.acc=acc
def base_input(m):
    """la presa del colore di base: quella del primo Mix se ci sono decalcomanie"""
    nt=m.node_tree;mx=[n for n in nt.nodes if n.type=='MIX'];b=nt.nodes['Principled BSDF']
    return (mx[0].inputs[6] if mx else b.inputs['Base Color']),mx,b
def role(m):
    i,mx,b=base_input(m);c=tuple(i.default_value)[:3]
    for k,v in REF.items():
        if near(c,v):return k
    return None
def paint(pas):
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.data.materials or o in ACCO:continue
        m=o.data.materials[0];key=(m.name,pas)
        if key in PM:o.data.materials[0]=PM[key];continue
        r=role(m);n=m.copy();i,mx,b=base_input(n);nt=n.node_tree
        if pas=='a':
            if r:
                g={'hair':.72,'hair+':.95,'hair-':.48}.get(r,.9);i.default_value=(g,g,g,1)
                if r=='trim':b.inputs['Emission Strength'].default_value=0
                if r=='shirt' and mx:
                    for q in mx:[nt.links.remove(l) for l in list(q.inputs[7].links)];q.inputs[7].default_value=(g,g,g,1)
                b.inputs['Subsurface Weight'].default_value=0
        else:
            w,c=ROLE[r.rstrip('+-')] if r else (9,(0,0,0));c=c if w==pas else (0,0,0);i.default_value=(*c,1)
            for q in mx:
                [nt.links.remove(l) for l in list(q.inputs[7].links)];q.inputs[7].default_value=(0,1,0,1) if r=='shirt' and pas==0 else (0,0,0,1)
            e=nt.nodes.new('ShaderNodeEmission');out=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
            if mx:nt.links.new(mx[-1].outputs[2],e.inputs[0])
            else:e.inputs[0].default_value=(*c,1)
            nt.links.new(e.outputs[0],out.inputs[0])
        PM[key]=n;o.data.materials[0]=n
PM={}
SKB=dict(id='mk',acc='none',noband=1,**SEN)
def shot(f,spp,raw=False):
    s=bpy.context.scene;s.view_settings.view_transform='Raw' if raw else 'Khronos PBR Neutral';s.cycles.use_denoising=not raw;render(f,spp);return Image.open(f).convert('RGBA')
def one(k,ppu,spp):
    """un fotogramma: base, due maschere, sei accessori"""
    out=[];p=OUT+'_mk.png';w=2.4*ppu/4
    clear();PM.clear();CUR[0]=None;ACCO.clear();human(SKB,**k);studio();camera(0,26,64,64,ppu=ppu);orig={o:o.data.materials[0] for o in bpy.data.objects if o.type=='MESH' and o.data.materials}
    paint('a');a=shot(p,spp);al=np.array(a)[...,3];out.append(outline(a,w))
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=0
    for q in(0,1):
        for o,m in orig.items():o.data.materials[0]=m
        paint(q);m=np.array(shot(p,8,True)).astype(float);rgb=m[...,:3]*(m[...,3:]/255);out.append(Image.fromarray(np.dstack([rgb,np.full(al.shape,255.)]).clip(0,255).astype('uint8'),'RGBA').convert('RGB'))
    for i,kd in enumerate(KIND):
        clear();CUR[0]=kd;ACCO.clear();human(SKB,**k);studio();camera(0,26,64,64,ppu=ppu)
        for o in bpy.data.objects:
            if o.type=='MESH' and o not in ACCO:o.is_holdout=True
        out.append(outline(shot(p,max(10,spp//2)),w))
    return out
N=['a','m1','m2']+['acc%d'%i for i in range(6)]
def sheet(kind,frames,cols,cell,ppu,spp):
    S=[Image.new('RGB' if n in('m1','m2') else 'RGBA',(cols*cell,(len(frames)+cols-1)//cols*cell)) for n in N];t=time.time()
    for j,k in enumerate(frames):
        for im,s in zip(one(k,ppu,spp),S):s.paste(im,(j%cols*cell,j//cols*cell))
        print(kind,j,round(time.time()-t),flush=True)
    for n,s in zip(N,S):s.save(FO+f'mk_{kind}_{n}.png')
if __name__=='__main__':
    reset();q=sys.argv[1]
    if q=='t':
        r=one(juggle(4),5,12);W=Image.new('RGB',(320*9,320),(70,90,140))
        for i,im in enumerate(r):W.paste(im,(i*320,0),im if im.mode=='RGBA' else None)
        W.resize((1920,213)).save('/tmp/a.png')
    else:
        sheet('big',[juggle(i) for i in range(16)],4,512,8,18);sheet('run',FR,8,256,4,20)
