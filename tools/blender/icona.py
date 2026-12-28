import os
ROOT=os.path.dirname(os.path.abspath(__file__))+'/';PROJ=os.path.abspath(ROOT+'../..')+'/'
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import numpy as np,math,sys
sys.path.insert(0,ROOT)
from scipy import ndimage as ND
A=PROJ+'assets/';F=ROOT+'out/'
def outl(im,w,col):
    a=np.array(im).astype(float);al=a[...,3]/255;p=int(w)+2;d=ND.distance_transform_edt(np.pad(al<.5,p,constant_values=True))[p:-p,p:-p];o=np.maximum(np.clip(w+.5-d,0,1),al);A_=al+o*(1-al);rgb=(a[...,:3]*al[...,None]+np.array(col)*(o*(1-al))[...,None])/np.maximum(A_,1e-4)[...,None];return Image.fromarray(np.dstack([rgb,A_*255]).clip(0,255).astype('uint8'),'RGBA')
def bg(n):
    y,x=np.mgrid[0:n,0:n]/n-.5;r=np.hypot(x,y+.02);a=np.arctan2(y+.02,x);c0,c1,c2=np.array([255,226,84.]),np.array([255,138,20.]),np.array([196,12,40.]);t=np.clip(r/.72,0,1)[...,None];c=np.where(t<.5,c0+(c1-c0)*(t/.5),c1+(c2-c1)*((t-.5)/.5))
    ray=np.clip(np.sin(a*12+.4)*9,-1,1)*.5+.5;c=c*(1-.13*(ray*np.clip(r*3.2,0,1))[...,None]);return Image.fromarray(np.dstack([c,np.full((n,n),255)]).clip(0,255).astype('uint8'),'RGBA')
raw=Image.open(F+'icon_raw.png').convert('RGBA')
def body(n,w):return outl(raw.resize((n,n),Image.LANCZOS),w,(40,8,24))
N=1024;ic=bg(N);b=body(N,15);sh=Image.new('RGBA',(N,N),(60,0,20,0));sh.putalpha(b.split()[3].point(lambda v:int(v*.42)).filter(ImageFilter.GaussianBlur(22)));ic.alpha_composite(sh,(14,22));ic.alpha_composite(b)
fr=Image.new('L',(N*2,N*2),0);d=ImageDraw.Draw(fr);d.rounded_rectangle((0,0,N*2-1,N*2-1),380,255);full=fr.resize((N,N),Image.LANCZOS);d.rounded_rectangle((52,52,N*2-53,N*2-53),330,0);ring=fr.resize((N,N),Image.LANCZOS)
g=np.linspace(0,1,N)[:,None,None];gc=np.array([255,236,140.])*(1-g)+np.array([214,120,10.])*g;gold=Image.fromarray(np.dstack([np.broadcast_to(gc,(N,N,3)),np.full((N,N),255.)]).astype('uint8'),'RGBA');gold.putalpha(ring);inn=ImageChops.subtract(ring.filter(ImageFilter.GaussianBlur(10)),ring);dk=Image.new('RGBA',(N,N),(70,0,20,255));dk.putalpha(inn.point(lambda v:int(v*.9)));ic.alpha_composite(dk);ic.alpha_composite(gold)
sq=ic.copy();rd=ic.copy();rd.putalpha(ImageChops.multiply(rd.split()[3],full))
rd.save(F+'icon_1024.png');rd.resize((512,512),Image.LANCZOS).save(F+'icon_512.png');rd.resize((256,256),Image.LANCZOS).save(F+'icon.png')
bg(432).save(F+'icon_bg.png');fg=Image.new('RGBA',(432,432));k=318;fg.alpha_composite(body(k,5),((432-k)//2,(432-k)//2+ (432-k)//2-16 if False else (432-k)//2+10));fg.save(F+'icon_fg.png')
o=Image.new('RGBA',(1024+460,1024),(50,60,90,255));o.alpha_composite(rd);t=bg(432);t.alpha_composite(fg);m=Image.new('L',(432,432),0);ImageDraw.Draw(m).ellipse((72,72,360,360),fill=255);t2=t.copy();t2.putalpha(m);o.alpha_composite(t,(1040,20));o.alpha_composite(t2,(1040,480));o.save('/tmp/a.png')
