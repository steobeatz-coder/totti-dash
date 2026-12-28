"""Piccola libreria per modellare e renderizzare con Blender/Cycles. Unita' = pixel di gioco (base 640x360). Camera ortografica lungo +Y."""
import os
ROOT=os.path.dirname(os.path.abspath(__file__))+'/';PROJ=os.path.abspath(ROOT+'../..')+'/'
import bpy,math,random,os,sys
from mathutils import Vector,Matrix,Euler
import numpy as np
OUT=ROOT+'r/'
def srgb(c):
    c=c.lstrip('#');v=[int(c[i:i+2],16)/255 for i in(0,2,4)];return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]
def mixc(a,b,t):
    a,b=a.lstrip('#'),b.lstrip('#');return '#'+''.join('%02x'%int(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(0,2,4))
def dk(c,t=.3):return mixc(c,'#12061a',t)
def lt(c,t=.3):return mixc(c,'#ffffff',t)
def reset(engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'cycles' not in bpy.context.preferences.addons:bpy.ops.preferences.addon_enable(module='cycles')
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.use_adaptive_sampling=True;c.adaptive_threshold=.03
    s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=30
    s.view_settings.view_transform='Khronos PBR Neutral';s.render.use_persistent_data=False
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;MATS.clear();return s
def world(col='#8a94b8',k=.6):
    bg=bpy.context.scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(*srgb(col),1);bg.inputs[1].default_value=k
MATS={}
def mat(col,rough=.45,metal=0.,coat=0.,emit=0.,sss=0.,alpha=1.,bump=0.,bscale=1.,sheen=0.,ecol=None,noise=0.,nscale=.3,ncol=None,aniso=0.,decal=None,ior=1.45):
    """decal: lista di (immagine PIL/percorso, oggetto vuoto che proietta lungo +X, larghezza, altezza)"""
    k=(col,rough,metal,coat,emit,sss,alpha,bump,bscale,sheen,ecol,noise,nscale,ncol,ior)
    if decal is None and k in MATS:return MATS[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];I=b.inputs;c=(*srgb(col),1)
    I['Base Color'].default_value=c;I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['IOR'].default_value=ior
    if coat:I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12
    if emit:I['Emission Color'].default_value=(*srgb(ecol or col),1);I['Emission Strength'].default_value=emit
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1.6,.6,.35);I['Subsurface Scale'].default_value=1.
    if alpha<1:I['Alpha'].default_value=alpha
    if sheen:I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.4
    out=I['Base Color'];src=None
    tc=nt.nodes.new('ShaderNodeTexCoord')
    if noise:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=nscale;n.inputs['Detail'].default_value=5;nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
        r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.68;r.color_ramp.elements[0].color=(*srgb(ncol or dk(col,noise)),1);r.color_ramp.elements[1].color=c
        nt.links.new(n.outputs[0],r.inputs[0]);src=r.outputs[0]
    for im,emp,w,h in decal or []:
        g=nt.nodes.new('ShaderNodeTexCoord');g.object=emp;mp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Object'],mp.inputs[0])
        cb=nt.nodes.new('ShaderNodeCombineXYZ')
        for ax,o,sz in(('X','Y',w),('Y','Z',h)):
            a=nt.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';nt.links.new(mp.outputs[o],a.inputs[0]);a.inputs[1].default_value=1/sz;a.inputs[2].default_value=.5;nt.links.new(a.outputs[0],cb.inputs[ax])
        t=nt.nodes.new('ShaderNodeTexImage');t.extension='CLIP';t.image=img(im);nt.links.new(cb.outputs[0],t.inputs[0])
        gt=nt.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=0;nt.links.new(mp.outputs['X'],gt.inputs[0])
        mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';nt.links.new(gt.outputs[0],mu.inputs[0]);nt.links.new(t.outputs[1],mu.inputs[1])
        mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';nt.links.new(mu.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=c
        if src:nt.links.new(src,mx.inputs[6])
        nt.links.new(t.outputs[0],mx.inputs[7]);src=mx.outputs[2]
    if src:nt.links.new(src,out)
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bscale;n.inputs['Detail'].default_value=4;nt.links.new(tc.outputs['Object'],n.inputs['Vector']);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.6;nt.links.new(n.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],I['Normal'])
    if decal is None:MATS[k]=m
    return m
IMGS={}
def img(p):
    if not isinstance(p,str):
        f=OUT+'_dec%d.png'%id(p);p.save(f);p=f
    if p in IMGS:
        try:IMGS[p].name;return IMGS[p]
        except ReferenceError:pass
    IMGS[p]=bpy.data.images.load(p);return IMGS[p]
def empty(M):
    o=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(o);o.matrix_world=M;return o
def obj(verts,faces,m,smooth=True,M=None,sub=0,bevel=0.,seg=3,solid=0.):
    me=bpy.data.meshes.new('o');me.from_pydata([tuple(v) for v in verts],[],faces);me.validate();me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);o.data.materials.append(m)
    if M is not None:o.matrix_world=M
    if solid:q=o.modifiers.new('s','SOLIDIFY');q.thickness=solid;q.offset=0
    if bevel:q=o.modifiers.new('b','BEVEL');q.width=bevel;q.segments=seg;q.limit_method='ANGLE';q.angle_limit=.6;q.harden_normals=False
    if sub:q=o.modifiers.new('u','SUBSURF');q.levels=sub;q.render_levels=sub
    return o
ST=[Matrix.Identity(4)]            # pila di trasformazioni
class push:
    def __init__(s,M):s.M=M
    def __enter__(s):ST.append(ST[-1]@s.M)
    def __exit__(s,*a):ST.pop()
def TR(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1.):
    S=Matrix.Diagonal((*((s,s,s) if not isinstance(s,tuple) else s),1));return Matrix.Translation((x,y,z))@Euler((rx,ry,rz),'XYZ').to_matrix().to_4x4()@S
_sph={}
def _sphere(nu,nv):
    if (nu,nv) not in _sph:
        V=[(0,0,1)]+[(math.sin(math.pi*j/nv)*math.cos(2*math.pi*i/nu),math.sin(math.pi*j/nv)*math.sin(2*math.pi*i/nu),math.cos(math.pi*j/nv)) for j in range(1,nv) for i in range(nu)]+[(0,0,-1)]
        F=[(0,1+i,1+(i+1)%nu) for i in range(nu)]+[(1+(j-1)*nu+i,1+j*nu+i,1+j*nu+(i+1)%nu,1+(j-1)*nu+(i+1)%nu) for j in range(1,nv-1) for i in range(nu)]+[(1+(nv-2)*nu+i,len(V)-1,1+(nv-2)*nu+(i+1)%nu) for i in range(nu)]
        _sph[nu,nv]=(V,F)
    return _sph[nu,nv]
def ell(x,y,z,rx,ry,rz,m,rot=(0,0,0),nu=40,nv=26,f=None):
    V,F=_sphere(nu,nv)
    if f:V=[f(*v) for v in V]
    return obj([(a*rx,b*ry,c*rz) for a,b,c in V],F,m,M=ST[-1]@TR(x,y,z,*rot))
def frames_(P):                        # terne lungo una curva
    n=len(P);T=[(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized() for i in range(n)];up=Vector((0,1,0)) if abs(T[0].y)<.9 else Vector((1,0,0));N=[T[0].cross(up).normalized()]
    for i in range(1,n):
        v=N[-1]-T[i]*N[-1].dot(T[i]);N.append(v.normalized() if v.length>1e-6 else N[-1])
    return T,N,[T[i].cross(N[i]) for i in range(n)]
def spline(P,k=8):
    P=[Vector(p) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        for j in range(k):
            t=j/k;a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return o+[P[-1]]
def tube(P,R,m,nu=18,k=8,flat=1.,caps=True,smooth=True):
    """tubo morbido lungo i punti P con raggi R (interpolati)"""
    n0=len(P);Q=spline(P,k) if n0>2 else [Vector(P[0]).lerp(Vector(P[1]),i/k) for i in range(k+1)];n=len(Q);R=R if isinstance(R,(list,tuple)) else [R]*n0;rr=np.interp(np.linspace(0,n0-1,n),range(n0),R)
    T_,N,Bn=frames_(Q);V=[];rings=[]
    def ring(c,r,i):
        rings.append(len(V))
        for j in range(nu):a=2*math.pi*j/nu;V.append(c+N[i]*math.cos(a)*r+Bn[i]*math.sin(a)*r*flat)
    if caps:
        for q in(.15,.5,.8):a=math.acos(1-q) if False else q*math.pi/2;ring(Q[0]-T_[0]*rr[0]*math.cos(a),rr[0]*math.sin(a),0)
    for i in range(n):ring(Q[i],max(.01,rr[i]),i)
    if caps:
        for q in(.8,.5,.15):a=q*math.pi/2;ring(Q[-1]+T_[-1]*rr[-1]*math.cos(a),max(.004,rr[-1]*math.sin(a)),n-1)
    F=[(rings[a]+j,rings[a]+(j+1)%nu,rings[a+1]+(j+1)%nu,rings[a+1]+j) for a in range(len(rings)-1) for j in range(nu)]
    F+=[tuple(range(nu))[::-1],tuple(range(rings[-1],rings[-1]+nu))];return obj(V,F,m,M=ST[-1].copy(),smooth=smooth)
def cap(a,b,r1,r2,m,nu=20):return tube([a,b],[r1,r2],m,nu=nu,k=4)
def loft(sec,m,nu=36,close=True):       # sec: (x,y,z,rx,ry)
    V=[];P=[Vector((s[0],s[1],s[2])) for s in sec]
    for s in sec:V+=[(s[0]+math.cos(2*math.pi*j/nu)*s[3],s[1]+math.sin(2*math.pi*j/nu)*s[4],s[2]) for j in range(nu)]
    F=[(a*nu+j,a*nu+(j+1)%nu,(a+1)*nu+(j+1)%nu,(a+1)*nu+j) for a in range(len(sec)-1) for j in range(nu)]
    if close:F+=[tuple(range(nu))[::-1],tuple(range((len(sec)-1)*nu,len(sec)*nu))]
    return obj(V,F,m,M=ST[-1].copy(),sub=1)
def torus(x,y,z,R,r,m,rot=(0,0,0),nu=56,nv=16,sx=1.,sy=1.,flat=1.):
    V=[((R+r*math.cos(b))*math.cos(a)*sx,(R+r*math.cos(b))*math.sin(a)*sy,r*flat*math.sin(b)) for a in [2*math.pi*i/nu for i in range(nu)] for b in [2*math.pi*j/nv for j in range(nv)]]
    F=[(i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv) for i in range(nu) for j in range(nv)];return obj(V,F,m,M=ST[-1]@TR(x,y,z,*rot))
def box(x,y,z,sx,sy,sz,m,bevel=.6,rot=(0,0,0),seg=3,smooth=True):
    V=[(a*sx/2,b*sy/2,c*sz/2) for a in(-1,1) for b in(-1,1) for c in(-1,1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];o=obj(V,F,m,M=ST[-1]@TR(x,y,z,*rot),bevel=min(bevel,min(sx,sy,sz)*.49),seg=seg,smooth=False)
    if smooth and bevel:o.data.polygons.foreach_set('use_smooth',[True]*6);q=o.modifiers.new('w','WEIGHTED_NORMAL');q.keep_sharp=False
    return o
def lathe(prof,m,x=0,y=0,z=0,rot=(0,0,0),nu=56,sub=0):     # prof: (raggio,z)
    V=[(r*math.cos(2*math.pi*j/nu),r*math.sin(2*math.pi*j/nu),h) for r,h in prof for j in range(nu)];F=[(a*nu+j,a*nu+(j+1)%nu,(a+1)*nu+(j+1)%nu,(a+1)*nu+j) for a in range(len(prof)-1) for j in range(nu)];return obj(V,F,m,M=ST[-1]@TR(x,y,z,*rot),sub=sub)
def cyl(x,y,z,r,h,m,rot=(0,0,0),bevel=.4,nu=48,r2=None):
    r2=r if r2 is None else r2;b=min(bevel,h*.45,min(r,r2)*.9 if min(r,r2)>0 else .01);return lathe([(0,-h/2),(max(0,r-b),-h/2),(r-b*.3,-h/2+b*.3),(r,-h/2+b),(r2,h/2-b),(r2-b*.3,h/2-b*.3),(max(0,r2-b),h/2),(0,h/2)],m,x,y,z,rot,nu)
def ext(P,depth,m,x=0,y=0,z=0,rot=(0,0,0),bevel=.5,seg=3):   # poligono nel piano XZ, estruso lungo Y
    n=len(P);V=[(a,-depth/2,b) for a,b in P]+[(a,depth/2,b) for a,b in P];F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)];o=obj(V,F,m,M=ST[-1]@TR(x,y,z,*rot),bevel=bevel,seg=seg,smooth=False);q=o.modifiers.new('w','WEIGHTED_NORMAL');o.data.polygons.foreach_set('use_smooth',[True]*(n+2));o.data.update();return o
FONT={}
def text(s,size,depth,m,x=0,y=0,z=0,rot=(math.pi/2,0,0),bevel=.3,font=PROJ+'assets/fonts/title.ttf',res=3,align='CENTER',space=1.,off=0.):
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=size;cu.extrude=depth/2;cu.bevel_depth=bevel;cu.bevel_resolution=res;cu.align_x=align;cu.align_y='CENTER';cu.space_character=space;cu.offset=off;cu.font=bpy.data.fonts.load(font);o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);o.data.materials.append(m);o.matrix_world=ST[-1]@TR(x,y,z,*rot);return o
def area(loc,tgt,size,power,col='#ffffff'):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=power;l.color=srgb(col);o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def sun(dirv,power,col='#ffffff',angle=.1):
    l=bpy.data.lights.new('l','SUN');l.energy=power;l.color=srgb(col);l.angle=angle;o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.rotation_euler=Vector(dirv).to_track_quat('-Z','Y').to_euler();return o
def camera(cx,cz,w,h,dist=400.,tilt=0.,ppu=4.):
    """inquadra w x h unita' centrate in (cx,cz), ppu pixel per unita'"""
    s=bpy.context.scene;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(w,h);c.clip_end=5000;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=(cx,-dist*math.cos(tilt),cz+dist*math.sin(tilt));o.rotation_euler=(math.pi/2-tilt,0,0);s.camera=o;s.render.resolution_x=int(round(w*ppu));s.render.resolution_y=int(round(h*ppu));s.render.resolution_percentage=100;return o
def render(path,spp=48):
    s=bpy.context.scene;s.cycles.samples=spp;s.render.filepath=path
    fd=os.dup(1);nul=os.open(os.devnull,os.O_WRONLY);os.dup2(nul,1)
    try:bpy.ops.render.render(write_still=True)
    finally:os.dup2(fd,1);os.close(fd);os.close(nul)
def clear():
    for c in(bpy.data.objects,bpy.data.meshes,bpy.data.lights,bpy.data.cameras,bpy.data.curves,bpy.data.materials):
        for o in list(c):c.remove(o)
    MATS.clear();ST[:]=[Matrix.Identity(4)]
def studio(cx=0,cz=24,k=1.,rim='#ffb86a',rim2='#7ab8ff',sc=1.,front=0.):       # luci da foto prodotto
    world('#b4bce0',.75*k);t=(cx,0,cz);q=k*sc*sc
    def a(x,y,z,s,p,c):area((cx+x*sc,y*sc,cz+z*sc),t,s*sc,p*q,c)
    a(60-60*front,-120-40*front,75-40*front,80,190000,'#fff4e4');a(-100,-90,10,110,52000,'#c4ccff');a(-55,95,75,45,150000,rim);a(85,80,25,45,80000,rim2);a(0,-60,120,60,40000,'#ffffff')
def daylight(k=1.,key='#fff2dc',amb='#b8c4e8',ka=.9,d=(-.45,.75,-.8)):      # luce piatta per i pezzi che si ripetono
    world(amb,ka);sun(d,3.6*k,key,.25);sun((.6,.5,.35),1.0*k,'#9ab8ff',.3)
