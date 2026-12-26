"""Locandina da film, versione essenziale (600x900 ingrandita 4x = 2400x3600, formato 2:3)."""
import math,random
from gen_art import *
from PIL import ImageEnhance
random.seed(27)
PW,PH=600,900
def glow(im,x,y,r,col,k=1.):
    Y,X=np.mgrid[0:2*r,0:2*r];v=np.clip(1-np.hypot(X-r,Y-r)/r,0,1)**1.5*k;v=np.floor(v*16+BAY[Y%4,X%4])/16
    o=np.zeros((2*r,2*r,4),'uint8');o[...,:3]=hx(col)[:3];o[...,3]=(np.clip(v,0,1)*255).astype('uint8');im.alpha_composite(Image.fromarray(o,'RGBA'),(max(0,x-r),max(0,y-r)),(max(0,r-x),max(0,r-y)))
def tint(s,col,k):
    o=Image.new('RGBA',s.size,hx(col));o.putalpha(s.split()[3]);r=Image.blend(s,o,k);r.putalpha(s.split()[3]);return r
def shade(s,col,k0,k1):
    """ombra graduale dall'alto (k0) al basso (k1)"""
    a=np.array(s).astype(float);t=np.linspace(k0,k1,a.shape[0])[:,None,None];a[...,:3]=a[...,:3]*(1-t)+np.array(hx(col)[:3])*t;return Image.fromarray(a.astype('uint8'),'RGBA')
LATE=[]
def txt(im,s,y,size,col,out='#14040e',w=2,x=None,font='title'):
    if font=='body':LATE.append((s,y,size,col));return      # disegnato alla misura finale: piu' leggibile
    f=ImageFont.truetype(B+f'/fonts/{font}.ttf',size);n=int(f.getlength(s));o=new(n+12,size+14);d=ImageDraw.Draw(o);d.fontmode='1';d.text((6,6),s,font=f,fill=hx(col));o=outline(o,out,w) if w else o
    im.alpha_composite(o,((PW-o.width)//2 if x is None else x,y-6))
im=grad(['#0a0416','#1c0a34','#4a1048','#a8243a','#ee6a2c'],h=690,w=PW,bands=26);bg=Image.new('RGBA',(PW,PH),hx('#0a0410'));bg.paste(im,(0,0));im=bg
for _ in range(70):x,y=random.randrange(PW),random.randrange(260);im.putpixel((x,y),hx('#b8a8d8'))
glow(im,300,270,300,'#ff5a2a',.6)
bo=boss(0);bo=bo.resize((bo.width*2,bo.height*2),0);bo=shade(bo,'#2a0620',0,.6);im.alpha_composite(bo,(300-bo.width//2-6,84))
# solo la sagoma del Colosseo
c=new(PW,300);colosseo(ImageDraw.Draw(c),300,300,250,'#2a0a24','#8a2434');c=c.crop((0,0,PW,300));im.alpha_composite(c,(0,372))
fd=new(PW,PH);d=ImageDraw.Draw(fd)
for y in range(560,PH):d.line([(0,y),(PW,y)],fill=(10,4,16,int(255*min(1,(y-560)/95))))
im.alpha_composite(fd)
glow(im,310,470,150,'#ffb03c',.5)
sp=Image.open(SP+'spoon.png').convert('RGBA');sp=sp.resize((sp.width*5,sp.height*5),0).rotate(12,Image.NEAREST,expand=True);im.alpha_composite(sp,(122,482))
h=outline(totti(6,SKINS[0],legs=((1.5,.2),(1.2,-.2)),arms=((2.0,2.5),(-1.6,-2.1)),lean=.3,face='smile',hairb=2),w=3);im.alpha_composite(h,(168,316))
txt(im,"UN SALTO. UN BATTITO. UN CAPITANO.",30,16,'#ffe9b8')
l=Image.open(SP+'logo.png').convert('RGBA');im.alpha_composite(l,((PW-l.width)//2,668))
txt(im,"30 DICEMBRE",806,24,'#ffd94a')
txt(im,"GRATIS SU ITCH.IO",842,8,'#ffffff',w=0)
txt(im,"GIOCO AMATORIALE NON UFFICIALE",872,16,'#8a6a80',w=0,font='body')
im=im.convert('RGB').resize((2400,3600),0);d=ImageDraw.Draw(im)
for q,y,size,col in LATE:
    f=ImageFont.truetype(B+'/fonts/body.ttf',size*4);d.text(((2400-f.getlength(q))/2,y*4),q,font=f,fill=hx(col)[:3])
im.save('/home/claude/out/TottiDash2027-poster.png');im.resize((800,1200)).save('/tmp/po.png')
