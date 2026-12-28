"""Logo del gioco e icone dell'app, in 3D"""
from items3d import *
T=ROOT+'ttf/title.ttf'
def grad(stops,z0,z1,rough=.35,coat=.25,emit=.12):
    """sfumatura verticale nello spazio della scritta (Y locale del testo)"""
    m=bpy.data.materials.new('g');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];I=b.inputs;I['Roughness'].default_value=rough;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.1
    tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=z0;mr.inputs[2].default_value=z1;cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Object'],sp.inputs[0]);nt.links.new(sp.outputs['Y'],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0])
    e=cr.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for q,(p,c) in enumerate(stops):e[q].position=p;e[q].color=(*srgb(c),1)
    nt.links.new(cr.outputs[0],I['Base Color']);nt.links.new(cr.outputs[0],I['Emission Color']);I['Emission Strength'].default_value=emit;return m
def word(s,size,x,z,layers,sp=1.,rot=(math.pi/2,0,0),dep=16,al='CENTER'):
    """scritta a strati: (offset, colore, y avanti, profondita', smusso)"""
    o=[]
    for off,m,y,d,b in layers:o.append(text(s,size,d,m,x,y,z,rot=rot,bevel=b,font=T,off=off,space=sp,align=al))
    return o
def letters(W,size,zf,layers,rotf=None,gap=1.):
    """lettere una per una, cosi' ognuna ha la sua altezza e inclinazione; W=[(carattere,x)]"""
    for i,(c,x) in enumerate(W):
        z,r,sc=zf(i,x)
        with push(TR(x,0,z,0,r,0,s=sc)):
            if c=='@':
                yield i,x,z,sc
            else:word(c,size,0,0,layers)
def logo(noyear=False):
    red=grad([(0,'#7a0418'),(.42,'#c00c28'),(.5,'#e01a34'),(1,'#f8384a')],-34,34);gold=mat('#ffc22c',rough=.2,metal=.5,coat=.8);dkr=mat('#4a0614',rough=.35,coat=.4);cream=mat('#fff6e0',rough=.2,coat=1.);nav=mat('#1c1034',rough=.35,coat=.5);org=grad([(0,'#e04600'),(.42,'#ff7a00'),(.5,'#ff9c00'),(1,'#ffd000')],-28,28,emit=.2)
    # piastra dietro
    LT=[(4.6,nav,9,26,2.4),(2.3,gold,1,16,2.2),(-.2,red,-8,8,2.0)]
    X=[-118,-60,-1,56,103];S='T@TTI'
    zf=lambda i,x:(66+[-3,2,5,2,-3][i],[-.09,0,.0,.05,.09][i],[1.06,1.,1.08,1.,1.06][i])
    for i,x,z,sc in letters(list(zip(S,X)),92,zf,LT):
        ell(0,8,0,37.5,20,37.5,nav,nu=80,nv=50);torus(0,-2,0,30.5,4.2,gold,rot=(math.pi/2,0,0),nu=90);football(0,-6,0,29,c1='#fdf9f0',c2='#c8142c',cs='#b08a7a',rough=.2,coat=1.,rot=(.25,.1,.2))
    LD=[(4.0,nav,9,26,2.2),(2.0,cream,1,16,2.0),(-.3,org,-8,8,1.8)]
    with push(Matrix.Translation((0,-14,-8))@Matrix.Shear('XY',4,(0,0)) if False else TR(0,-14,-8)):
        sh=Matrix.Identity(4);sh[0][2]=.20                                                  # DASH inclinato, corre
        with push(sh):
            for i,(c,x) in enumerate(zip('DASH',(-72,-22,27,78))):word(c,74,x,0,LD)
            for q,(z,l) in enumerate(((19,40),(6,56),(-7,46),(-20,30))):box(-122-l/2+14,2,z,l,6,5.2,cream if q%2 else org,bevel=2.4)
        if not noyear:
            with push(TR(128,-20,-34,0,-.10,0)):
                ext([(-33,-14),(33,-14),(36,0),(33,14),(-33,14),(-36,0)],10,nav,y=3,bevel=2.);ext([(-31,-12),(31,-12),(33.6,0),(31,12),(-31,12),(-33.6,0)],8,gold,y=-1,bevel=1.6);ext([(-28.5,-9.6),(28.5,-9.6),(30.6,0),(28.5,9.6),(-28.5,9.6),(-30.6,0)],3,mat('#a00c22',rough=.25,coat=.9),y=-5.6,bevel=.8);word('2027',21,0,.4,[(0,cream,-7.6,3,.7)],sp=1.08)
def lights(k=1.):
    world('#8a94c8',.5*k);t=(0,0,30)
    area((-150,-260,330),t,130,1700000*k,'#fff4e4');area((240,-240,60),t,160,900000*k,'#b8c8ff');area((-200,180,200),t,120,2300000*k,'#ff9a5a');area((220,200,140),t,120,1800000*k,'#7ab0ff');area((0,-260,-120),t,140,500000*k,'#ff7a9a')
def icon(pp,spp):
    clear();draw('capitano',legs=((.35,.1),(-.2,-.1)),arms=((.4,1.0),(-.9,-.4)),face='smile',thumb=False,hairb=2.2,lean=.12);football(12.5,-15,21.5,8.6,rot=(.4,.2,.5),nu=460,nv=300);studio(4,36,k=1.05,rim='#ffd24a',rim2='#ff8a6a')
    camera(.2,34.6,38,38,ppu=pp);p=OUT+'_icon.png';render(p,spp);return Image.open(p).convert('RGBA')
if __name__=='__main__':
    reset();q=sys.argv[1]
    if 'i' in q:
        im=icon(1024/38,90 if 't' not in q else 12);im.save(FO+'icon_raw.png');print(im.size)
    if 'l' in q:
        clear();logo();lights();camera(-2,26,356,206,dist=700,ppu=4. if 't' not in q else 2.4);p=OUT+'_logo.png';render(p,72 if 't' not in q else 14);im=outline(Image.open(p).convert('RGBA'),5.6 if 't' not in q else 3.4,(20,8,30));im.save(FO+'logo.png');print(im.size)
