"""Interfaccia lucida (pulsanti, pannelli, barre), sfumature e texture di servizio. 4 px = 1 unita'"""
import os
ROOT=os.path.dirname(os.path.abspath(__file__))+'/';PROJ=os.path.abspath(ROOT+'../..')+'/'
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import numpy as np
F=ROOT+'out/';S=4
def rr(n,box,r):
    m=Image.new('L',(n[0]*S,n[1]*S),0);ImageDraw.Draw(m).rounded_rectangle([v*S for v in box],r*S,255);return m.resize(n,Image.LANCZOS)
def fill(n,stops):
    h=n[1];y=np.linspace(0,1,h);c=np.stack([np.interp(y,[s[0] for s in stops],[int(s[1][i:i+2],16) for s in stops]) for i in(0,2,4)],1);return Image.fromarray(np.broadcast_to(c[:,None],(h,n[0],3)).astype('uint8'),'RGB')
def lay(im,mask,f,a=1.):
    l=f.convert('RGBA') if not isinstance(f,str) else Image.new('RGBA',im.size,tuple(int(f[i:i+2],16) for i in(0,2,4))+(255,));l.putalpha(mask.point(lambda v:int(v*a)));im.alpha_composite(l)
def btn(name,face,lip,edge,hi,press=False):
    n=(160,160);im=Image.new('RGBA',n);sh=rr(n,(6,12,154,158),44).filter(ImageFilter.GaussianBlur(4));lay(im,sh,'10020c',.5)
    lay(im,rr(n,(4,4,156,154),46),edge);lay(im,rr(n,(9,9,151,149),41),lip)
    d=9 if press else 0;f=(9,9+d,151,131+d);fm=rr(n,f,41);g=fill((160,122),face).resize((160,122));fx=Image.new('RGB',n);fx.paste(g,(0,9+d));lay(im,fm,fx)
    rim=ImageChops.subtract(fm,rr(n,(f[0]+3,f[1]+3.5,f[2]-3,f[3]+2),39));lay(im,rim,hi,.75)
    gl=rr(n,(18,14+d,142,56+d),30);gm=Image.fromarray((np.array(gl).astype(float)*np.clip(1-(np.arange(160)[:,None]-14-d)/46.,0,1)).astype('uint8'));lay(im,gm,'ffffff',.34 if not press else .15)
    bt=ImageChops.subtract(fm,rr(n,(f[0]-2,f[1]-6,f[2]+2,f[3]-4),42));lay(im,bt,'200008',.22);im.save(F+f'ui_{name}.png')
btn('btn',[(0,'ff5a5e'),(.5,'e8203c'),(1,'c40c2c')],'7a0420','2a0412','ffb0a8');btn('btn_y',[(0,'ffe65a'),(.5,'ffc01e'),(1,'ff9c0a')],'b45a04','3a1402','fffbd0');btn('btn_g',[(0,'8cf26a'),(.5,'3ecb4a'),(1,'1fa03a')],'0c5a26','04240f','e0ffd0');btn('btn_b',[(0,'8a7cff'),(.5,'5a48e0'),(1,'4030b8')],'241878','0e0838','d8d0ff');btn('btn_d',[(0,'5a4a80'),(.5,'42345f'),(1,'342750')],'1c1430','0c0716','b8a8e0')
btn('btn_p',[(0,'c40c2c'),(.5,'d8203c'),(1,'e83048')],'7a0420','2a0412','ff9088',True);btn('off',[(0,'6e6880'),(.5,'5a5468'),(1,'4a4558')],'2c2838','14101c','a8a0b8')
def panel(name,face,edge,rim,a,r=56,inner='ffffff'):
    n=(224,224);im=Image.new('RGBA',n);lay(im,rr(n,(8,14,216,220),r).filter(ImageFilter.GaussianBlur(6)),'08000a',.6);o=rr(n,(6,6,218,216),r);lay(im,o,edge);g=rr(n,(10,10,214,212),r-4);lay(im,g,fill(n,rim));i=rr(n,(17,17,207,205),r-10)
    base=im.copy();hole=ImageChops.subtract(base.split()[3],i);base.putalpha(hole);f=fill(n,face).convert('RGBA');f.putalpha(i.point(lambda v:int(v*a)));out=Image.new('RGBA',n);out.alpha_composite(f);b2=im.copy();b2.putalpha(ImageChops.multiply(im.split()[3],ImageChops.invert(i)));out.alpha_composite(b2)
    ln=ImageChops.subtract(i,rr(n,(20,20.5,204,209),r-13));lay(out,ln,inner,.16);sh=ImageChops.subtract(i,rr(n,(10,24,214,230),r-10).filter(ImageFilter.GaussianBlur(5)));lay(out,sh,'000000',.35);out.save(F+f'ui_{name}.png')
G=[(0,'ffe98a'),(.45,'f7b41c'),(1,'b86a08')];panel('panel',[(0,'3a1650'),(1,'1c0a30')],'1a0514',G,.94);panel('panel_t',[(0,'2a1040'),(1,'140622')],'1a0514',[(0,'8a6cc0'),(1,'4a3478')],.80);panel('card',[(0,'4a2268'),(1,'26103e')],'14040f',[(0,'9a78d0'),(1,'5a3c90')],.97);panel('card_y',[(0,'6a1c48'),(1,'34102e')],'1a0514',G,.98)
def bar(name,face,edge,hi,h=72,a=1.):
    n=(h*2,h);im=Image.new('RGBA',n);lay(im,rr(n,(2,2,n[0]-2,h-2),h/2-2),edge,a);m=rr(n,(9,9,n[0]-9,h-9),h/2-9);lay(im,m,fill(n,face),a)
    if hi:lay(im,rr(n,(h*.32,13,n[0]-h*.32,h*.42),h*.12),'ffffff',hi)
    im.save(F+f'ui_{name}.png')
bar('bar',[(0,'14060f'),(1,'2c1430')],'0a0208',0,a=.82);bar('fill',[(0,'fff08a'),(.5,'ffc21e'),(1,'f08a08')],'ffb01a',.45);bar('fill_g',[(0,'c8ff9a'),(.5,'54d85a'),(1,'1f9a3e')],'4ad05a',.45);bar('fill_r',[(0,'ff9a8a'),(.5,'f0303c'),(1,'a80c28')],'e8283a',.4);bar('fill_b',[(0,'d8f0ff'),(.5,'6cc0f4'),(1,'2a78c8')],'5ab4f0',.45)
# cerchi, anelli, fasci, sfumature
N=256;y,x=np.mgrid[0:N,0:N]/(N/2)-1+1/N;r=np.hypot(x,y)
def sv(n,al,c=(255,255,255)):Image.fromarray(np.dstack([np.full(al.shape,v) for v in c]+[al*255]).clip(0,255).astype('uint8'),'RGBA').save(F+n+'.png')
sv('ring',np.exp(-((r-.78)/.055)**2)*.95+np.exp(-((r-.70)/.16)**2)*.35)
sv('ringh',np.clip(1-np.abs(r-.86)/.05,0,1)**.6)
sv('shadow',np.clip(1-r,0,1)**1.35)
a=np.arctan2(y,x);sv('rays',np.clip(np.cos(a*9)*.5+.5,0,1)**2.2*np.clip(1-r,0,1)**1.1*np.clip(r*5,0,1))
sv('flare',np.clip(np.exp(-np.abs(y)*26)*np.clip(1-np.abs(x),0,1)**2+np.exp(-np.abs(x)*26)*np.clip(1-np.abs(y),0,1)**2+np.exp(-r*9),0,1))
u=np.linspace(0,1,256)[:,None]*np.ones((1,16));sv('grad',u)
yy=np.linspace(0,1,256)[:,None];xx=np.linspace(-1,1,128)[None];w=.10+.9*yy;sv('beam',np.exp(-(xx/w*1.6)**2)*(1-yy)**1.15*np.clip(yy*18,0,1))
sv('streak',np.clip(1-np.abs(np.linspace(-1,1,16))[:,None],0,1)**1.4*(np.linspace(0,1,256)[None]**1.6)*np.clip((1-np.linspace(0,1,256)[None])*14,0,1))
sv('vig',np.clip((r-.62)/.8,0,1)**1.5)
o=Image.new('RGBA',(1200,420),(70,110,150,255));q=0
for k in 'btn btn_y btn_g btn_b btn_d btn_p off panel panel_t card card_y bar fill fill_g fill_r fill_b ring ringh rays flare beam streak shadow'.split():
    i=Image.open(F+(f'ui_{k}.png' if __import__('os').path.exists(F+f'ui_{k}.png') else k+'.png')).convert('RGBA');i.thumbnail((130,130));o.alpha_composite(i,(q%9*132+6,q//9*138+4));q+=1
o.save('/tmp/a.png')
