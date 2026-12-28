from styles3d import *
import time
from scipy import ndimage as ND
FO=ROOT+'out/';os.makedirs(FO,exist_ok=True)
def run(i):
    a=i/12*2*math.pi;s,c=math.sin(a),math.cos(a);return dict(legs=((s*1.08+.08,s*1.08-.45-.95*max(0,-c)),(-s*1.08+.08,-s*1.08-.45-.95*max(0,c))),arms=((-s*1.05,-s*1.05+1.35),(s*1.05,s*1.05+1.35)),dy=-abs(s)*1.7+.2,lean=.6,face='focus',hairb=1.0+abs(c)*1.3)
RUN=[run(i) for i in range(12)]
AIR=[dict(legs=((1.25,-.35),(-.9,-1.7)),arms=((2.5,2.9),(-1.7,-2.4)),lean=.5,face='open',hairb=-1.2,dy=-1),dict(legs=((1.35,-.1),(-.45,-1.9)),arms=((2.1,2.7),(-1.9,-2.6)),lean=.4,face='smile',hairb=.2,dy=-1),
     dict(legs=((.95,.3),(-.6,-1.2)),arms=((2.0,2.6),(-2.0,-2.6)),lean=.25,face='open',hairb=-2.4,dy=-1),dict(legs=((.55,.35),(-.45,-.6)),arms=((1.7,2.2),(-1.7,-2.2)),lean=.2,face='focus',hairb=-3.2,dy=-.6)]
FLY=[dict(legs=((1.45,.15),(1.2,-.15)),arms=((1.25,1.5+.25*math.sin(i*1.571)),(-1.4-.25*math.sin(i*1.571),-1.95)),lean=.35,face='smile',hairb=2.2+1.1*math.cos(i*1.571),dy=2) for i in range(4)]
DEAD=[dict(legs=((1.1,.7),(-1.1,-.7)),arms=((2.4,2.9),(-2.4,-2.9)),face='dead',hairb=-2),dict(legs=((.4,-.6),(-.5,-1.7)),arms=((1.6,2.6),(-2.9,-2.2)),face='dead',hairb=2),dict(legs=((1.62,1.55),(1.35,1.6)),arms=((.55,.9),(-.5,.1)),face='dead',dy=8.3,lean=-.3,hairb=0),
      dict(legs=((.5,-.3),(-.3,-.9)),arms=((2.95,3.1),(-3.2,-3.1)),lean=.1,face='focus',hairb=1.6,dy=0)]
WIN=[dict(legs=((.28,.05),(-.28,-.05)),arms=((2.5+.35*math.sin(i*1.571),2.9),(-2.5-.35*math.sin(i*1.571),-2.9)),dy=[0,-2.2,-3.2,-1.6][i],face='smile',hairb=[.5,-1.5,-.6,1.2][i]) for i in range(4)]+[dict(legs=((.25,.1),(-.25,-.1)),arms=((1.25,2.75),(-2.7,-3.0+i*.12)),dy=[0,-1,-1.4,-.8][i],face='ok',thumb=True,hairb=[0,.7,.2,-.4][i]) for i in range(4)]
FR=RUN+AIR+FLY+DEAD+WIN;assert len(FR)==32
def juggle(i):
    a=i/16*2*math.pi;up=max(0,math.sin(a));return dict(legs=((.18+up*1.05,.05+up*.7),(-.16,-.08)),arms=((.55+up*.45,1.0+up*.5),(-.75-up*.45,-.35-up*.3)),dy=math.sin(a+.8)*.5,face='smile' if i<11 else 'ok',blink=i in(13,),hairb=math.cos(a)*.9)
def outline(im,w,col=(24,8,22)):
    a=np.array(im).astype(np.float32);al=a[...,3]/255;p=int(w)+2;d=ND.distance_transform_edt(np.pad(al<.5,p,constant_values=True))[p:-p,p:-p];o=np.clip(w+.5-d,0,1);o=np.maximum(o,al);A=al+o*(1-al)
    rgb=(a[...,:3]*al[...,None]+np.array(col)*(o*(1-al))[...,None])/np.maximum(A,1e-4)[...,None];from PIL import Image as I_;return I_.fromarray(np.dstack([rgb,A*255]).clip(0,255).astype('uint8'),'RGBA')
def frame(i,k,ppu,spp):
    clear();draw(i,**k);studio();camera(0,26,64,64,ppu=ppu);f=OUT+f'_c_{i}_{os.getpid()}.png';render(f,spp);return Image.open(f).convert('RGBA')
if __name__=='__main__':
    reset()
    for i in sys.argv[2:]:
        t=time.time()
        if 'r' in sys.argv[1]:
            o=Image.new('RGBA',(2048,1024))
            for n,k in enumerate(FR):
                if i=='cubo' and n<12:k=dict(face='focus',blink=False);n0=0
                if i=='cubo' and 0<n<12:im=last
                else:im=outline(frame(i,k,4,36),2.4)
                last=im;o.paste(im,(n%8*256,n//8*256))
            o.save(FO+f'totti_{i}.png');print(i,'run',round(time.time()-t),flush=True);t=time.time()
        if 'b' in sys.argv[1]:
            o=Image.new('RGBA',(2048,2048))
            for n in range(16):o.paste(outline(frame(i,juggle(n),8,32),4.2),(n%4*512,n//4*512))
            o.save(FO+f'big_{i}.png');print(i,'big',round(time.time()-t),flush=True)
