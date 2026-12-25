"""Genera tutta la pixel art originale del gioco."""
import os,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets');SP=B+'/sprites/';BG=B+'/bg/'
def hx(c,a=255):
    if isinstance(c,tuple):return c if len(c)==4 else c+(a,)
    c=c.lstrip('#');c=''.join(q*2 for q in c) if len(c)==3 else c;return tuple(int(c[i:i+2],16) for i in(0,2,4))+(a,)
def mix(a,b,t):a,b=hx(a),hx(b);return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))+(255,)
def dk(c,t=.3):return mix(c,'#12061a',t)
def lt(c,t=.3):return mix(c,'#ffffff',t)
def new(w,h):return Image.new('RGBA',(w,h),(0,0,0,0))
def outline(im,col='#1a0c14',w=1):
    a=np.array(im.split()[3])>90
    for _ in range(w):
        q=np.pad(a,1);a=q[1:-1,1:-1]|q[:-2,1:-1]|q[2:,1:-1]|q[1:-1,:-2]|q[1:-1,2:]
    r=new(*im.size);r.paste(Image.new('RGBA',im.size,hx(col)),(0,0),Image.fromarray((a*255).astype('uint8')));r.alpha_composite(im);return r
# ------------------------------------------------------------------ TOTTI
SKIN='#e8ab7c';SKIND='#c4814f'
SKINS=[
 dict(id='capitano',shirt='#9b1426',trim='#f7b41c',shorts='#f4efe6',socks='#9b1426'),
 dict(id='trasferta',shirt='#f4efe6',trim='#9b1426',shorts='#9b1426',socks='#f4efe6'),
 dict(id='notturna',shirt='#24222e',trim='#f7b41c',shorts='#24222e',socks='#24222e'),
 dict(id='retro',shirt='#f07c1c',trim='#7c1020',shorts='#7c1020',socks='#f07c1c'),
 dict(id='azzurro',shirt='#1f63cf',trim='#f4efe6',shorts='#f4efe6',socks='#1f63cf'),
 dict(id='gladiatore',shirt='#8a5a2c',trim='#d9a441',shorts='#7c1020',socks='#8a5a2c',acc='helmet'),
 dict(id='imperatore',shirt='#f6f0e2',trim='#8b1fa0',shorts='#e3d8c0',socks='#d9a441',acc='wreath'),
 dict(id='portiere',shirt='#25b35b',trim='#101820',shorts='#101820',socks='#25b35b',acc='cap'),
 dict(id='oro',shirt='#f7c62e',trim='#fff3b0',shorts='#d9971c',socks='#f7c62e',acc='crown',skin='#ffd98a',hair='#b9770e'),
 dict(id='spaziale',shirt='#3a1470',trim='#27e8ff',shorts='#160a30',socks='#ff3ea5',acc='visor',hair='#ff3ea5'),
]
class Pen:
    def __init__(s,S,W=48,H=48):s.S=S;s.im=new(W*S,H*S);s.d=ImageDraw.Draw(s.im)
    def q(s,v):return int(round(v*s.S))
    def el(s,cx,cy,rx,ry,c):s.d.ellipse([s.q(cx-rx),s.q(cy-ry),s.q(cx+rx)-(s.S>1),s.q(cy+ry)-(s.S>1)],fill=hx(c))
    def re(s,x,y,w,h,c):s.d.rectangle([s.q(x),s.q(y),s.q(x+w)-1,s.q(y+h)-1],fill=hx(c))
    def po(s,p,c):s.d.polygon([(s.q(x),s.q(y)) for x,y in p],fill=hx(c))
    def li(s,a,b,w,c):
        n=int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))*s.S)+1
        r=w/2
        for i in range(n+1):
            t=i/n;s.el(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,r,r,c)
def limb(o,a1,l1,a2,l2):
    k=(o[0]+math.sin(a1)*l1,o[1]+math.cos(a1)*l1);return k,(k[0]+math.sin(a2)*l2,k[1]+math.cos(a2)*l2)
def totti(S,sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',thumb=False,blink=False,hairb=0):
    p=Pen(S);sh,tr=sk['shirt'],sk['trim'];sn=sk.get('skin',SKIN);snd=dk(sn,.22);hair=sk.get('hair','#6b3f1d');hl=lt(hair,.22);hd=dk(hair,.35)
    hx0,hy0=23,35.5+dy; tx,ty=23+lean*3,25.5+dy; cx,cy=23.5+lean*4,12.4+dy
    def leg(a,back):
        k,f=limb((hx0+(-2 if back else 2),hy0),a[0],4.4,a[1],4.6);D=.3 if back else 0
        p.li((hx0+(-2 if back else 2),hy0),k,4.6,dk(sn,D) if D else sn)
        m=((hx0+(-2 if back else 2)+k[0])/2,(hy0+k[1])/2);p.li((hx0+(-2 if back else 2),hy0),m,5.6,dk(sk['shorts'],D+.08))
        p.li(((k[0]*.6+f[0]*.4),(k[1]*.6+f[1]*.4)),f,4,dk(sk['socks'],D));p.li((f[0]-.5,f[1]+.6),(f[0]+2.6,f[1]+.8),2.8,'#1c1c26' if sk['id']!='oro' else '#fff3b0')
    def arm(a,back):
        o=(tx+(-4 if back else 4.6),ty-(2.6 if back else 1.6));k,h=limb(o,a[0],4.4,a[1],4.6);D=.3 if back else 0
        p.li(k,h,3,dk(sn,D) if D else sn);p.el(h[0],h[1],2,2,dk(sn,D) if D else sn);p.li(o,k,3.8,dk(sh,D+.12));p.el(k[0],k[1],2.1,2.1,dk(tr,D))
        if not back and sk['id'] in('capitano','trasferta','notturna','retro','azzurro'):
            m=((o[0]+k[0])/2,(o[1]+k[1])/2);p.el(m[0],m[1],1.6,1.3,'#ffffff' if sk['id']!='trasferta' else '#f7b41c')   # fascia da capitano
        return h
    arm(arms[1],True);leg(legs[1],True)
    if sk['id']=='imperatore':p.po([(tx-5,ty-5),(tx-9-lean*3,ty+14),(tx,ty+12)],'#8b1fa0')
    leg(legs[0],False)
    # busto
    p.po([(tx-6,ty-5.5),(tx+6,ty-5.5),(hx0+5.4,hy0),(hx0-5.4,hy0)],sh);p.po([(tx-6,ty-5.5),(tx-3,ty-5.5),(hx0-2.6,hy0),(hx0-5.4,hy0)],dk(sh,.25))
    p.re(hx0-5.4,hy0-1.4,10.8,1.8,tr);p.po([(tx-3,ty-6.5),(tx+4,ty-6.5),(tx+1,ty-3.6)],tr);p.re(hx0-5.4,hy0+.2,10.8,1.6,sk['shorts'])
    # 10
    nx,ny=round(tx-3.6),round(ty-1.2);c=tr if sk['id']!='spaziale' else '#27e8ff'
    p.re(nx,ny,1,5,c);p.re(nx+2,ny,3,5,c);p.re(nx+3,ny+1,1,3,sh)
    # testa
    p.el(cx-3.5,cy+1.5+hairb*.4,9.2,9.4,hd);p.el(cx-1.5,cy-1.8,10,9,hair);p.po([(cx-11,cy+1),(cx-13-hairb,cy+8+hairb),(cx-8,cy+10),(cx-3,cy+7)],hair);p.po([(cx-10,cy+6),(cx-12-hairb,cy+11+hairb*.5),(cx-5,cy+8)],hd)
    p.el(cx+2,cy+2,7.6,8,sn);p.re(cx-1,cy+3,2,5,snd)
    p.el(cx-3.6,cy+3,2,2.4,sn);p.el(cx-3.6,cy+3,1,1.2,snd)
    # barbetta
    p.po([(cx-1.5,cy+6),(cx+8.6,cy+6),(cx+6,cy+10),(cx+1,cy+10)],mix(sn,hair,.33))
    # ciuffo
    p.po([(cx-9,cy-3),(cx-6,cy-10),(cx+3,cy-11.5),(cx+9,cy-7.5),(cx+9.6,cy-3.4),(cx+5,cy-5),(cx+1,cy-3.4),(cx-2,cy-4),(cx-4,cy+2),(cx-7,cy+2)],hair)
    p.li((cx-5,cy-8),(cx+2,cy-10),1.4,hl);p.li((cx+3,cy-8.6),(cx+7,cy-6.4),1.2,hl);p.li((cx-9,cy-1),(cx-8,cy+5),1.2,hl)
    if not sk.get('acc'):p.li((cx-8.6,cy-3.6),(cx+8.8,cy-4),1.5,'#1c1c26')                    # cerchietto
    ex,ey=cx+2.2,cy-.6
    if face=='dead':
        for q in(ex,ex+5):
            p.li((q-1.3,ey),(q+1.3,ey+2.8),.8,'#1a0c14');p.li((q+1.3,ey),(q-1.3,ey+2.8),.8,'#1a0c14')
        p.el(cx+4.8,cy+6.6,2.4,2.6,'#5a1020');p.el(cx+5.4,cy+8,1.4,1.2,'#ff7a8a')
    else:
        for q in(ex,ex+4.8):
            if blink:p.re(q-1.2,ey+1.6,2.8,.9,'#3b2010')
            else:
                p.re(q-1.2,ey,3,3.2,'#ffffff');p.re(q+.2,ey+.3,1.6,2.7,'#2f6b8f' if S>1 else '#1a0c14')
                if S>1:p.re(q+.6,ey+.8,1,1.6,'#0d1a24');p.re(q+.4,ey+.5,.6,.7,'#ffffff')
        bd=.9 if face=='focus' else -.3
        p.li((ex-1.4,ey-1.6),(ex+1.8,ey-1.6+bd),1.1,hd);p.li((ex+3.6,ey-1.6+bd),(ex+6.4,ey-1.6),1.1,hd)
        p.re(cx+5.2,cy+2.2,2,2.4,snd)
        if face=='smile':p.po([(cx+2,cy+5.8),(cx+8.2,cy+5.8),(cx+6.6,cy+8.6),(cx+3.4,cy+8.6)],'#5a1020');p.re(cx+2.6,cy+5.8,5,1.1,'#ffffff')
        elif face=='open':p.el(cx+5,cy+7,2,1.9,'#5a1020')
        else:p.re(cx+3,cy+6.4,4.4,1,'#8a3b2c')
    a=sk.get('acc')
    if a=='helmet':
        p.po([(cx-10,cy+1),(cx-9,cy-7),(cx-2,cy-11.5),(cx+6,cy-10.5),(cx+10,cy-4),(cx+10,cy-2.5),(cx-4,cy-2.5),(cx-5,cy+7),(cx-9,cy+6)],'#d9a441');p.li((cx-7,cy-7),(cx+4,cy-9.5),1.4,'#fff0b8')
        for i in range(12):t=i/11;p.li((cx-11+t*17,cy-7-math.sin(t*3)*5.2),(cx-12+t*17,cy-10.5-math.sin(t*3)*5.6),2,'#c81e33' if i%2 else '#8f1022')
    elif a=='wreath':
        for i in range(8):t=i/7;p.el(cx-9+t*17,cy-5-math.sin(t*3.1)*1.5+(i%2)*1.6,2.1,1.4,'#f2c230' if i%2 else '#c98f14')
    elif a=='cap':p.po([(cx-9,cy-4),(cx-7,cy-11),(cx+4,cy-12),(cx+9,cy-5)],'#25b35b');p.re(cx+3,cy-5.5,10,1.8,'#101820')
    elif a=='crown':p.po([(cx-7,cy-6),(cx-8,cy-13),(cx-4,cy-9.5),(cx,cy-14.5),(cx+4,cy-9.5),(cx+8,cy-13),(cx+7,cy-6)],'#fff3b0');p.re(cx-7,cy-7.5,14,2,'#e01e37')
    elif a=='visor':p.re(cx-1,cy-2,11,4.6,'#27e8ff');p.re(cx,cy-1.2,8,1.2,'#d8fdff');p.li((cx-9,cy-1),(cx-1,cy),1.6,'#8892b0')
    h=arm(arms[0],False)
    if thumb:p.el(cx+6.5,cy+7.6,2.6,2.2,sn);p.re(cx+5,cy+6.2,1.6,1.6,snd)
    return p.im
def fr(S,sk,**k):return outline(totti(S,sk,**k),w=1 if S==1 else 2)
def frames(sk):
    r=[]
    for i in range(6):
        a=i/6*2*math.pi;s,c=math.sin(a),math.cos(a)
        r.append(fr(1,sk,legs=((s*1.05,s*1.05-.55-.75*max(0,-c)),(-s*1.05,-s*1.05-.55-.75*max(0,c))),arms=((-s*1.1,-s*1.1+1.4),(s*1.1,s*1.1+1.4)),dy=-abs(s)*1.6,lean=.6,face='focus',hairb=abs(c)*2))
    r.append(fr(1,sk,legs=((1.2,-.3),(-.9,-1.7)),arms=((2.5,2.9),(-2.0,-2.6)),lean=.5,face='open',hairb=-1,dy=-1))
    r.append(fr(1,sk,legs=((.7,.3),(-.5,-.9)),arms=((1.8,2.4),(-1.8,-2.4)),lean=.2,face='ok',hairb=-3,dy=-1))
    for i in(0,1):r.append(fr(1,sk,legs=((1.5,.2),(1.3,-.1)),arms=((1.3,1.5+i*.3),(-1.4-i*.3,-1.9)),lean=.3,face='smile',hairb=1+i*2,dy=2))
    d=fr(1,sk,legs=((.9,.6),(-.9,-.6)),arms=((2.4,2.9),(-2.4,-2.9)),face='dead',hairb=-2)
    r+= [d]+[d.rotate(-90*i) for i in(1,2)]
    e=fr(1,sk,legs=((2.4,2.8),(-2.2,-2.6)),arms=((1.6,1.6),(-1.6,-1.6)),face='dead',dy=6).rotate(180);r.append(e)
    for i in range(4):
        u=[0,-2,-3,-2][i];r.append(fr(1,sk,legs=((.25,.1+(.0 if i%2 else -.5)),(-.25,-.1)),arms=((1.5,2.6),(-2.6,-2.9+i*.12)),dy=u,face='smile',thumb=True,hairb=i%2))
    return r
def big(sk):
    r=[]
    for i in range(8):
        a=i/8*2*math.pi;up=max(0,math.sin(a))
        r.append(fr(3,sk,legs=((.35+up*.95,.1+up*.75),(-.2,-.1)),arms=((.7+up*.3,1.5),(-.9-up*.4,-.5)),dy=math.sin(a+.8)*.5,face='smile' if i<5 else 'ok',blink=i==6,hairb=math.cos(a)))
    return r
def sheet(fs):
    w,h=fs[0].size;o=new(w*len(fs),h)
    for i,f in enumerate(fs):o.paste(f,(i*w,0))
    return o
# ------------------------------------------------------------------ PALLONE e oggetti
def ball(r,face=None,c1='#f6f2ea',c2='#23202c',rot=0,gold=False):
    n=2*r;Y,X=np.mgrid[0:n,0:n];x=(X+.5-r)/r;y=(Y+.5-r)/r;rr=x*x+y*y;z=np.sqrt(np.maximum(0,1-rr))
    ph=(1+5**.5)/2;V=[]
    for a in(-1,1):
        for b in(-ph,ph):V+=[(0,a,b),(a,b,0),(b,0,a)]
    V=np.array(V)/math.hypot(1,ph);c,s=math.cos(.35+rot),math.sin(.35+rot);V=V@np.array([[c,-s,0],[s,c,0],[0,0,1]])
    P=np.stack([x,y,z],-1);dt=np.sort(P@V.T,-1);pent=dt[...,-1]>.925;seam=(dt[...,-1]-dt[...,-2]<.035)&~pent
    a=np.array(hx(c1)[:3],float);b=np.array(hx(c2)[:3],float);im=np.where(pent[...,None],b,a);im=np.where(seam[...,None],a*.62,im)
    li=(-x*.5-y*.6+z*.75);bay=np.array([[0,2],[3,1]])[Y%2,X%2]/4*.18
    lv=np.where(li+bay>.95,1.08,np.where(li+bay>.35,1,np.where(li+bay>-.05,.8,.6)));im=np.clip(im*lv[...,None],0,255)
    al=np.where(rr<=1,255,0);return Image.fromarray(np.dstack([im,al]).astype('uint8'),'RGBA')
def pad(im,m):
    o=new(im.width+2*m,im.height+2*m);o.paste(im,(m,m));return o
def spike(t):
    p=Pen(1,32,32);d=p.d
    if t==0:   # cono da allenamento
        p.po([(16,1),(18,1),(26,27),(7,27)],'#ff6a1a');p.po([(16,1),(12,14),(7,27),(12,27)],'#ff9a4a');p.po([(13,9),(20.6,9),(22.6,16),(11,16)],'#fff');p.po([(9.5,20),(24,20),(25,24),(8.4,24)],'#fff');p.re(2,27,28,5,'#d94a08');p.re(2,27,28,1,'#ffb070')
    elif t==1: # fumogeno
        p.po([(16,0),(24,14),(20,20),(12,20),(8,13)],'#ff3b1f');p.po([(16,5),(21,14),(18,20),(13,20),(11,14)],'#ffb01f');p.po([(16,10),(18,15),(17,20),(15,20),(14,15)],'#fff6c0');p.re(12,19,9,13,'#c01a2c');p.re(12,19,3,13,'#ff5a5a');p.re(12,23,9,3,'#f7b41c');p.re(6,29,21,3,'#4a4458')
    elif t==2: # lance
        for x,h in((7,9),(16,0),(25,9)):
            p.re(x-1,h+9,3,32-h-9,'#7a4a22');p.po([(x+.5,h),(x+4,h+8),(x+1,h+12),(x-3,h+8)],'#dfe6ee');p.po([(x,h),(x,h+11),(x-3,h+8)],'#94a3b8')
        p.re(2,28,28,4,'#8f1022');p.re(2,28,28,1,'#f7b41c')
    elif t==3: # cartello lavori in corso
        p.po([(16,1),(17,1),(31,28),(2,28)],'#e01e2e');p.po([(16,8),(17,8),(25,25),(8,25)],'#ffe9a8');p.re(15,13,3,6,'#1c1c26');p.re(15,21,3,2,'#1c1c26');p.re(5,28,4,4,'#5a5a6a');p.re(24,28,4,4,'#5a5a6a')
    elif t==4: # bandierina d'angolo
        p.re(14,4,4,28,'#f4efe6');p.re(17,4,1,28,'#b7b0c4');p.po([(14,1),(1,8),(14,15)],'#f7b41c');p.po([(18,3),(31,10),(18,17)],'#c81e33');p.re(15,0,2,4,'#fff');p.po([(16,19),(27,32),(5,32)],'#d9c06a');p.po([(16,19),(16,32),(5,32)],'#fff0b0')
    elif t==5: # cristallo stella
        p.po([(16,0),(25,21),(21,32),(10,32),(7,21)],'#4aa3ff');p.po([(16,0),(16,32),(10,32),(7,21)],'#bfe4ff');p.po([(6,14),(11,26),(9,32),(2,32),(1,25)],'#2a6fd8');p.po([(26,14),(31,25),(30,32),(22,32),(21,26)],'#1d55b0');p.li((14,8),(12,22),1,'#fff')
    elif t==6: # obelisco
        p.po([(16,0),(22,8),(25,32),(8,32),(11,8)],'#f0c65a');p.po([(16,0),(16,32),(8,32),(11,8)],'#ffeaa6');p.po([(16,0),(22,8),(11,8)],'#ff5a3a')
        for y in(13,18,23):p.re(14,y,5,2,'#8f1022')
        p.re(4,28,25,4,'#8f1022');p.re(4,28,25,1,'#ff9a4a')
    else:      # neon
        p.po([(16,1),(17,1),(30,31),(3,31)],'#ff2d8e');p.po([(16,7),(17,7),(26,29),(7,29)],'#2a0a40');p.po([(16,13),(17,13),(22,27),(11,27)],'#27e8ff');p.po([(16,18),(17,18),(19,25),(14,25)],'#fff')
    q=new(36,34);q.paste(p.im,(2,2));q=outline(q,'#ffffff' if t in(1,3,6) else '#1a0c14');return q
def saw(t):
    p=Pen(1,48,48);c=[('#dfe6ee','#94a3b8'),('#ffd257','#c97a0a'),('#d9a441','#8a5a2c'),('#ff8a4a','#b8431a'),('#fff','#c81e33'),('#bfe4ff','#2a6fd8'),('#ffd257','#b81220'),('#ff2d8e','#5a12a0')][t]
    for i in range(10):
        a=i/10*2*math.pi;p.po([(24+math.cos(a-.24)*15,24+math.sin(a-.24)*15),(24+math.cos(a+.16)*23,24+math.sin(a+.16)*23),(24+math.cos(a+.36)*15,24+math.sin(a+.36)*15)],c[0] if i%2 else c[1])
    p.el(24,24,17,17,c[1]);p.el(24,24,15,15,c[0]);b=ball(11);p.im.alpha_composite(b,(13,13));return outline(p.im)
BLK=[('#ffffff','#e8f0e8','net','#c9d6cf'),('#3a2a5e','#f7b41c','brick','#2a1c48'),('#efe0c0','#b79a68','column','#d8c498'),('#d9793e','#8f3f22','stucco','#c4622c'),('#8f1022','#f7b41c','panel','#6a0a18'),('#1d4aa8','#e8f0ff','panel','#163a86'),('#4a1230','#ffc93c','meander','#360a24'),('#1a0a36','#27e8ff','grid','#241048')]
def block(t):
    a,b,k,c=BLK[t];im=new(48,48);d=ImageDraw.Draw(im);d.rectangle([0,0,47,47],fill=hx(c))
    if k=='net':
        im=new(48,48);d=ImageDraw.Draw(im);d.rectangle([0,0,47,47],fill=(20,60,40,150))
        for i in range(-48,96,6):d.line([(i,0),(i+48,48)],fill=(235,245,240,190));d.line([(i+48,0),(i,48)],fill=(235,245,240,190))
        d.rectangle([0,0,47,6],fill=hx('#fff'));d.rectangle([0,5,47,6],fill=hx('#b9c6d6'));d.rectangle([0,0,5,47],fill=hx('#fff'));d.rectangle([4,7,5,47],fill=hx('#b9c6d6'));d.rectangle([42,0,47,47],fill=hx('#fff'));d.rectangle([46,0,47,47],fill=hx('#b9c6d6'));d.rectangle([0,0,47,0],fill=hx('#22303a'));d.rectangle([0,0,0,47],fill=hx('#22303a'));d.rectangle([47,0,47,47],fill=hx('#22303a'));return im
    if k in('brick','stucco'):
        for y in range(0,48,8):
            for x in range(-8 if (y//8)%2 else 0,48,16):d.rectangle([x,y,x+14,y+6],fill=mix(a,c,random.random()*.7));d.line([(x,y),(x+14,y)],fill=lt(a,.18))
    if k=='column':
        for x in range(0,48,8):d.rectangle([x,0,x+2,47],fill=hx('#fff6dc'));d.rectangle([x+3,0,x+5,47],fill=hx(a));d.rectangle([x+6,0,x+7,47],fill=hx(b))
    if k=='panel':
        d.rectangle([12,12,35,35],fill=hx(a))
        for i in range(0,24,8):d.line([(12+i,35),(35,12+i)],fill=lt(a,.15))
    if k=='meander':
        for x in range(0,48,12):
            for y in range(0,48,12):d.rectangle([x+1,y+1,x+10,y+10],outline=mix(a,b,.35));d.rectangle([x+4,y+4,x+7,y+7],fill=mix(a,b,.25))
    if k=='grid':
        for i in range(0,48,12):d.line([(i,0),(i,47)],fill=hx('#5a2aa8'));d.line([(0,i),(47,i)],fill=hx('#5a2aa8'))
    e=hx(b)
    d.rectangle([0,0,47,47],outline=hx('#14081a'));d.rectangle([1,1,46,46],outline=e);d.rectangle([1,1,46,5],fill=e);d.rectangle([1,2,46,2],fill=lt(b,.55));d.rectangle([1,6,46,7],fill=dk(b,.45));d.rectangle([1,44,46,46],fill=dk(b,.35));return im
GR=[('#3fae49','#2f8f3c','#7be07a','grass'),('#352552','#221638','#f7b41c','stone'),('#cdb07a','#9c7d4a','#fff0c8','stone'),('#6a6474','#4a4556','#d8d0e0','cobble'),('#2f9447','#1f7236','#ffffff','grass'),('#2a7fd0','#1a4f9c','#e8f6ff','grass'),('#5a1a2e','#34101e','#ffc93c','stone'),('#140828','#0c0418','#ff2d8e','grid')]
def ground(t):
    a,b,e,k=GR[t];im=new(64,128);d=ImageDraw.Draw(im);d.rectangle([0,0,63,127],fill=hx(b))
    if k=='grass':
        d.rectangle([0,0,31,127],fill=hx(a))
        for y in range(8,128):
            for x in range(64):
                if random.random()<.05+y/900:im.putpixel((x,y),dk(b if x>31 else a,.15+random.random()*.12))
        for x in range(0,64,2):d.line([(x,3),(x,4+random.randrange(5))],fill=lt(e,.1))
        for y in range(20,128):d.line([(0,y),(63,y)],fill=(10,5,20,int((y-20)*1.1))) if y%2 else None
    else:
        for y in range(6,128,16):
            for x in range(-16 if (y//16)%2 else 0,64,32):
                c=mix(a,b,min(1,y/110+random.random()*.25))
                if k=='cobble':
                    for q in(0,16):d.rounded_rectangle([x+q+1,y+1,x+q+14,y+14],4,fill=c);d.line([(x+q+4,y+2),(x+q+11,y+2)],fill=lt(c,.2))
                elif k=='grid':d.rectangle([x,y,x+31,y+15],outline=mix('#ff2d8e',b,min(1,y/90)))
                else:d.rectangle([x+1,y+1,x+30,y+14],fill=c);d.line([(x+1,y+1),(x+30,y+1)],fill=lt(c,.18));d.line([(x+1,y+14),(x+30,y+14)],fill=dk(c,.3))
    a2=Image.new('RGBA',im.size,(0,0,0,0));im.alpha_composite(a2);d=ImageDraw.Draw(im);d.rectangle([0,0,63,3],fill=hx(e));d.rectangle([0,3,63,3],fill=dk(e,.35));d.rectangle([0,0,63,0],fill=lt(e,.5));return im.convert('RGB').convert('RGBA')
PC=dict(grav='#ffd93c',norm='#3c9bff',fly='#ff9f1c',run='#4fe07a',fast='#ff5a2a',slow='#8fd3ff',dj='#58f08a',djoff='#9aa0b8',dt='#ff4fc3',dtoff='#9aa0b8')
def portal(k):
    c=PC[k];p=Pen(1,48,112);p.el(24,56,20,53,dk(c,.45));p.el(24,56,17,49,c);p.el(24,56,14,45,lt(c,.6));p.el(24,56,11,41,c);
    for y in range(112):
        for x in range(48):
            r=((x-24)/10)**2+((y-56)/39)**2
            if r<1:p.im.putpixel((x,y),hx(dk(c,.65),150 if (x+y)%2 else 90))
    d=p.d;w=hx('#ffffff')
    def tri(cx,cy,s,dx,dy):
        if dy:d.polygon([(cx-s,cy-dy*s*.6),(cx+s,cy-dy*s*.6),(cx,cy+dy*s*.8)],fill=w)
        else:d.polygon([(cx-s*.6,cy-s),(cx-s*.6,cy+s),(cx+s*.8,cy)],fill=w)
    if k=='grav':
        for y in(66,52,38):tri(24,y,6,0,-1)
    elif k=='norm':
        for y in(46,60,74):tri(24,y,6,0,1)
    elif k=='fast':
        for x in(20,27):tri(x,56,8,1,0)
    elif k=='slow':
        tri(24,56,8,1,0);p.im=p.im.transpose(Image.FLIP_LEFT_RIGHT)
    elif k=='fly':p.el(24,44,5,7,'#fff');p.re(23,50,3,22,'#fff')
    elif k=='run':p.im.alpha_composite(ball(8),(16,48))
    elif k in('dj','dt'):
        f=ImageFont.truetype(B+'/fonts/title.ttf',8);d.fontmode='1';d.text((16,52),'x2',font=f,fill=w)
        if k=='dj':tri(24,42,6,0,-1)
        else:d.rectangle([22,38,23,47],fill=w);d.rectangle([27,38,28,47],fill=w)
    else:d.rectangle([17,54,31,57],fill=w)
    return outline(p.im)
def boss(m):
    r=72;b=ball(r,c1='#fff4e0' if m!=1 else '#ffb0a0');im=pad(b,8);p=Pen(1,160,160);p.im=im;p.d=ImageDraw.Draw(im);k='#1a0c14'
    for x,s in((52,1),(98,-1)):
        p.el(x,66,15,17,k);p.el(x,66,13,15,'#fff')
        if m==1:p.li((x-8,60),(x+8,72),4,k);p.li((x+8,60),(x-8,72),4,k)
        else:p.el(x-5,69,6,8,'#c81e33');p.el(x-6,69,3,4,k)
        p.li((x-17*s-0,40),(x+15*s,54),7,k)
    p.po([(74,78),(66,92),(82,92)],'#ff8a7a')
    if m==2:p.el(74,115,26,20,k);p.el(74,122,17,10,'#ff5a7a');p.re(54,99,40,6,'#fff')
    elif m==1:p.el(74,114,14,12,k)
    else:
        p.po([(44,102),(106,98),(98,118),(54,120)],k)
        for x in range(48,100,9):p.re(x,103,7,6,'#fff')
    # baffi e coroncina da "presidente"
    p.po([(74,94),(48,90),(40,98),(58,101)],'#4a2410');p.po([(74,94),(102,88),(110,96),(90,101)],'#4a2410')
    p.po([(54,22),(48,-2),(64,10),(78,-6),(92,10),(108,-2),(100,22)],'#f7c62e');p.re(54,18,47,6,'#d9971c');p.el(78,20,4,4,'#e01e37');return outline(im,w=2)
def common():
    outline(pad(ball(15),1)).save(SP+'ball.png');outline(pad(ball(15,c1='#ffd94a',c2='#b8620a'),1)).save(SP+'goldball.png')
    for i in range(3):boss(i).save(SP+f'boss{i}.png')
    for k in PC:portal(k).save(SP+f'portal_{k}.png')
    for n,c in(('orb','#ffd93c'),('gorb','#3cb4ff')):
        p=Pen(1,40,40);p.el(20,20,18,18,dk(c,.4));p.el(20,20,16,16,'#fff');p.el(20,20,14,14,c);p.im.alpha_composite(ball(9,c1=lt(c,.75),c2=dk(c,.5)),(11,11));outline(p.im).save(SP+n+'.png')
    p=Pen(1,36,16);p.po([(5,8),(31,8),(35,15),(1,15)],'#c97a0a');p.re(3,3,30,5,'#ffd93c');p.re(3,3,30,2,'#fff6c0');p.re(8,8,4,6,'#ffe98a');p.re(24,8,4,6,'#ffe98a');outline(p.im).save(SP+'pad.png')
    p=Pen(1,72,28);p.li((4,14),(48,14),5,'#d9971c');p.li((4,13),(48,13),2.4,'#fff0a0');p.el(56,15,14,10,'#d9971c');p.el(56,14,12.5,8.5,'#f7c62e');p.el(57,16,9,5.6,'#a86a08');p.el(54,11,5,2.4,'#fff6c0');p.el(4,14,4,3.6,'#f7c62e');outline(p.im).save(SP+'spoon.png')
    # porta finale
    im=new(128,128);d=ImageDraw.Draw(im)
    for i in range(-128,256,8):d.line([(i,8),(i+120,128)],fill=(240,245,255,150));d.line([(i+120,8),(i,128)],fill=(240,245,255,150))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon([(8,8),(110,8),(126,128),(8,128)],fill=255);im.putalpha(ImageChops.multiply(im.split()[3],m));d=ImageDraw.Draw(im)
    d.rectangle([2,2,9,127],fill=hx('#fff'));d.rectangle([2,2,112,9],fill=hx('#fff'));d.rectangle([8,8,9,127],fill=hx('#b9c6d6'));d.line([(112,6),(126,127)],fill=hx('#dfe6ee'),width=3);outline(im).save(SP+'goal.png')
    # particelle 12x12: 0 quadrato 1 stella 2 pallone 3 cuore 4 pizza 5 alloro 6 scintilla 7 moneta
    sh=new(96,12)
    def put(i,q):sh.alpha_composite(q.im,(i*12,0))
    q=Pen(1,12,12);q.re(3,3,6,6,'#fff');put(0,q)
    q=Pen(1,12,12);q.po([(6,0),(7.5,4),(11,4.5),(8,7),(9,11),(6,9),(2.5,11),(3.5,7),(0,4.5),(4,4)],'#fff');put(1,q)
    q=Pen(1,12,12);q.im.alpha_composite(ball(5),(1,1));put(2,q)
    q=Pen(1,12,12);q.el(3.5,4,2.6,2.6,'#ff4a6a');q.el(8,4,2.6,2.6,'#ff4a6a');q.po([(1,5),(10.5,5),(6,11)],'#ff4a6a');q.re(3,3,1,1,'#fff');put(3,q)
    q=Pen(1,12,12);q.po([(0,2),(11,2),(6,11)],'#ffcf5a');q.re(0,1,12,2,'#c9782a');q.re(3,4,2,2,'#e0301e');q.re(7,4,2,2,'#e0301e');q.re(5,7,2,2,'#3aa03a');put(4,q)
    q=Pen(1,12,12);q.po([(1,10),(3,3),(10,1),(8,8)],'#e8b923');q.li((2,10),(9,2),.8,'#8a6a10');put(5,q)
    q=Pen(1,12,12);q.po([(6,0),(7,5),(11,6),(7,7),(6,11),(5,7),(0,6),(5,5)],'#fff');put(6,q)
    q=Pen(1,12,12);q.el(5.5,5.5,5,5,'#c97a0a');q.el(5.5,5.5,4,4,'#ffd93c');q.re(5,3,1,5,'#c97a0a');put(7,q)
    sh.save(SP+'parts.png')
    # alone luminoso
    n=64;Y,X=np.mgrid[0:n,0:n];r=np.hypot(X-31.5,Y-31.5)/32;v=(np.floor(np.clip(1-r,0,1)**1.6*8)/8*255).astype('uint8');Image.fromarray(np.dstack([np.full((n,n,3),255,'uint8'),v]),'RGBA').save(SP+'glow.png')
    # UI
    for n,(a,b,c) in dict(btn=('#a3172b','#f7b41c','#6a0a18'),btn_h=('#c92a3c','#fff0a0','#8a1020'),btn_p=('#6a0a18','#f7b41c','#4a0610'),btn_y=('#f7b41c','#fff3b0','#b8740a'),panel=('#2a0c1e','#f7b41c','#1c0714'),card=('#43122a','#c98f2a','#2c0a1c'),off=('#3a3444','#6a6478','#26222e')).items():
        im=new(24,24);d=ImageDraw.Draw(im);d.rectangle([2,0,21,23],fill=hx('#14060e'));d.rectangle([0,2,23,21],fill=hx('#14060e'));d.rectangle([2,1,21,22],fill=hx(b));d.rectangle([1,2,22,21],fill=hx(b));d.rectangle([3,3,20,20],fill=hx(a));d.rectangle([3,17,20,20],fill=hx(c))
        if n in('panel','card'):d.rectangle([3,3,20,20],fill=hx(a,238))
        d.rectangle([3,3,20,3],fill=lt(a,.25));im.save(SP+f'ui_{n}.png')
def text_im(s,size,c1,c2,ext,o):
    f=ImageFont.truetype(B+'/fonts/title.ttf',size);w=int(f.getlength(s));im=new(w+12,size+16);m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);d.fontmode='1';d.text((5,4),s,font=f,fill=255)
    for i in range(7,0,-1):im.paste(Image.new('RGBA',im.size,hx(ext if i<6 else o)),(i//2,i),m)
    g=new(*im.size);gd=ImageDraw.Draw(g)
    for y in range(im.height):gd.line([(0,y),(im.width,y)],fill=mix(c1,c2,min(1,max(0,(y-4)/size)) ) if not (y-4)*2//size==0 or (y%2) else lt(c1,.3))
    im.paste(g,(0,0),m);return outline(im,o,2)
def logo():
    a=text_im('TOTTI',56,'#ffe066','#f08a00','#8a3a00','#2a0410');b=text_im('DASH',56,'#ff5a4a','#a80f24','#5a0612','#2a0410');c=text_im('2027',24,'#ffffff','#ffd257','#8a3a00','#2a0410')
    im=new(560,96);im.alpha_composite(a,(0,2));im.alpha_composite(b,(a.width+8,2));im=im.crop((0,0,a.width+b.width+8,96));im.alpha_composite(c,(im.width-c.width-2,58)) if False else None
    o=new(im.width,118);o.alpha_composite(im,(0,0));o.alpha_composite(c,((im.width-c.width)//2,76));o.crop(o.getbbox()).save(SP+'logo.png')
def icon():
    t=fr(3,SKINS[0],legs=((1.2,-.3),(-.9,-1.7)),arms=((2.5,2.9),(-2.0,-2.6)),face='smile')
    bg=Image.new('RGB',(144,144));px=ImageDraw.Draw(bg)
    for i in range(24):
        a=i/24*2*math.pi;px.polygon([(72,80),(72+200*math.cos(a),80+200*math.sin(a)),(72+200*math.cos(a+.131),80+200*math.sin(a+.131))],fill=hx('#f7b41c')[:3])
    bg2=Image.new('RGB',(144,144),hx('#a3172b')[:3]);m=Image.new('L',(144,144),0)
    for i in range(12):
        a=i/12*2*math.pi;ImageDraw.Draw(m).polygon([(72,80),(72+200*math.cos(a),80+200*math.sin(a)),(72+200*math.cos(a+.262),80+200*math.sin(a+.262))],fill=255)
    bg2.paste(Image.new('RGB',(144,144),hx('#f7b41c')[:3]),(0,0),m);bg2=bg2.convert('RGBA')
    f=bg2.copy();f.alpha_composite(t);f.resize((192,192),0).save(B+'/icon.png');f.resize((512,512),0).save(B+'/icon_512.png');bg2.resize((432,432),0).save(B+'/icon_bg.png')
    fg=new(432,432);q=t.resize((288,288),0);fg.alpha_composite(q,(72,72));fg.save(B+'/icon_fg.png')
# ------------------------------------------------------------------ SFONDI
W,H=640,360
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
def grad(cs,h=H,w=W,bands=14):
    cs=[np.array(hx(c)[:3],float) for c in cs];Y,X=np.mgrid[0:h,0:w];t=Y/(h-1);t=np.floor(t*bands+BAY[Y%4,X%4])/bands;t=np.clip(t,0,1)*(len(cs)-1);i=np.minimum(t.astype(int),len(cs)-2);f=(t-i)[...,None];C=np.array(cs);a=C[i]*(1-f)+C[i+1]*f
    return Image.fromarray(np.dstack([a,np.full((h,w),255)]).astype('uint8'),'RGBA')
def stars(im,n,h=200):
    for _ in range(n):x,y=random.randrange(W),random.randrange(h);im.putpixel((x,y),hx(random.choice(['#ffffff','#ffe9a8','#b8c8ff'])))
def cloud(d,x,y,s,c):
    for i in range(5):
        r=s*(.5+.5*math.sin((i+1)/6*math.pi));d.ellipse([x+i*s*.7-r,y-r*.7,x+i*s*.7+r,y+r*.7],fill=hx(c))
def moon(im,x,y,r,c,tex=True):
    d=ImageDraw.Draw(im);d.ellipse([x-r,y-r,x+r,y+r],fill=hx(c))
    if tex:
        for a,b,q in((-.3,-.2,.22),(.3,.3,.16),(.1,-.5,.1),(-.4,.4,.12)):d.ellipse([x+r*(a-q),y+r*(b-q),x+r*(a+q),y+r*(b+q)],fill=dk(c,.12))
def stand(cols,frame,seat,h=170,flags=True,roof='#d8dde8'):
    """tribuna con pubblico: due fotogrammi, il pubblico salta a tempo"""
    rs=random.Random(5);im=new(W,h);d=ImageDraw.Draw(im);d.rectangle([0,24,W,h],fill=hx(seat))
    for tier,(y0,y1) in enumerate(((30,82),(94,h-22))):
        d.rectangle([0,y0-6,W,y0-2],fill=dk(seat,.4))
        for y in range(y0,y1,6):
            d.line([(0,y+5),(W,y+5)],fill=dk(seat,.25))
            for x in range((y//6%2)*3,W,6):
                if rs.random()<.93:
                    c=rs.choice(cols);j=-1 if (rs.random()<.5)==(frame==0) else 0;d.rectangle([x,y+2+j,x+3,y+5],fill=mix(c,seat,.15));d.rectangle([x+1,y+j,x+2,y+1+j],fill=hx(rs.choice(['#e8ab7c','#c98a5c','#8a5a3a'])))
                    if rs.random()<.12:d.line([(x,y+j-1),(x,y+j+2)],fill=hx('#e8ab7c'))
        for x in range(40,W,106):d.rectangle([x,y0-2,x+5,y1],fill=dk(seat,.35))
    if flags:
        for i in range(9):
            x=20+i*70;y=40+rs.randrange(50);c=cols[i%2];s=frame*4;d.line([(x,y),(x,y+26)],fill=hx('#5a4a3a'));d.polygon([(x,y),(x+26,y+3-s),(x+24,y+17-s),(x,y+14)],fill=hx(c));d.polygon([(x,y+5),(x+26,y+8-s),(x+25,y+12-s),(x,y+9)],fill=hx(cols[(i+1)%2]))
    if roof:
        d.polygon([(0,0),(W,0),(W,12),(0,12)],fill=hx(roof));d.rectangle([0,10,W,13],fill=dk(roof,.3))
        for x in range(0,W,40):d.line([(x,13),(x+20,0)],fill=dk(roof,.2));d.line([(x+20,0),(x+40,13)],fill=dk(roof,.2))
    f=ImageFont.truetype(B+'/fonts/title.ttf',8);d.fontmode='1';d.rectangle([0,h-20,W,h],fill=hx('#1a1020'))
    for i,s in enumerate(['DAJE!','ER 10','CAPITANO','FORZA ROMA','TRATTORIA','DAJE!']):
        x=i*W//6+6;d.rectangle([x-4,h-18,x+W//6-10,h-3],fill=hx(cols[i%2]));d.text((x,h-14),s[:11],font=f,fill=hx('#fff' if i%2==0 else '#3a0a14'))
    return im
def lights(d,x,y,on='#fffbe0'):
    d.rectangle([x-2,y,x+2,260],fill=hx('#4a4a5e'));d.rectangle([x-18,y-16,x+18,y+6],fill=hx('#2a2a3a'))
    for i in range(5):
        for j in range(3):d.rectangle([x-16+i*7,y-14+j*7,x-12+i*7,y-10+j*7],fill=hx(on))
def windows(d,x,y,w,h,c,p=.5,sx=9,sy=11,ww=3,wh=5):
    for yy in range(y+6,y+h-6,sy):
        for xx in range(x+5,x+w-5,sx):
            if random.random()<p:d.rectangle([xx,yy,xx+ww,yy+wh],fill=hx(random.choice(c)))
def cupola(d,x,b,s,c,l):
    d.rectangle([x-s*.62,b-s*.7,x+s*.62,b],fill=hx(c));d.rectangle([x-s*.5,b-s*1.0,x+s*.5,b-s*.7],fill=dk(c,.12))
    for i in range(7):d.rectangle([x-s*.46+i*s*.145,b-s*.97,x-s*.41+i*s*.145,b-s*.72],fill=hx(l))
    d.pieslice([x-s*.5,b-s*1.62,x+s*.5,b-s*.4],180,360,fill=hx(c))
    for i in(-.3,-.1,.1,.3):d.arc([x-s*abs(i)*1.6,b-s*1.6,x+s*abs(i)*1.6,b-s*.4],180 if i<0 else 270,270 if i<0 else 360,fill=dk(c,.25))
    d.rectangle([x-s*.09,b-s*1.82,x+s*.09,b-s*1.58],fill=hx(l));d.line([(x,b-s*2.02),(x,b-s*1.8)],fill=hx(l),width=2);d.line([(x-3,b-s*1.95),(x+3,b-s*1.95)],fill=hx(l))
def colosseo(d,x,b,s,c,l):
    for r,(o,top) in enumerate(((0,.36),(.0,.70),(.0,1.0))):
        d.rectangle([x-s*(1-o),b-s*top,x+s*(1-o),b-s*(top-.34)],fill=mix(c,'#ffffff',.04*r));d.line([(x-s,b-s*top),(x+s,b-s*top)],fill=lt(c,.3))
        n=11
        for i in range(n):
            xx=x-s*.92+i*s*1.84/(n-1);w=s*.055;y=b-s*(top-.08);h=s*.2;d.rectangle([xx-w,y,xx+w,y+h],fill=hx(l));d.pieslice([xx-w,y-w,xx+w,y+w],180,360,fill=hx(l))
    d.polygon([(x+s*.35,b-s*1.02),(x+s*1.02,b-s*1.02),(x+s*1.02,b-s*.52),(x+s*.8,b-s*.7),(x+s*.6,b-s*.72),(x+s*.5,b-s*.9)],fill=(0,0,0,0))
def pine(d,x,b,h,c,t='#5a3a26'):
    d.rectangle([x-2,b-h,x+2,b],fill=hx(t));d.line([(x,b-h*.6),(x-10,b-h*.9)],fill=hx(t),width=2)
    for a,bb,r in((-16,0,13),(0,-5,17),(16,0,13)):d.ellipse([x+a-r,b-h+bb-r*.55,x+a+r,b-h+bb+r*.55],fill=hx(c))
    d.ellipse([x-12,b-h-12,x+10,b-h-6],fill=lt(c,.15))
def temple(d,x,b,w,h,c):
    d.rectangle([x,b-8,x+w,b],fill=dk(c,.1));d.rectangle([x+4,b-14,x+w-4,b-8],fill=hx(c));d.rectangle([x+3,b-h-10,x+w-3,b-h],fill=hx(c));d.polygon([(x,b-h-10),(x+w/2,b-h-34),(x+w,b-h-10)],fill=lt(c,.12));d.polygon([(x+14,b-h-13),(x+w/2,b-h-29),(x+w-14,b-h-13)],fill=dk(c,.2));d.rectangle([x+8,b-h,x+w-8,b-14],fill=dk(c,.5))
    n=max(4,w//18)
    for i in range(n):xx=x+8+i*(w-24)/(n-1);d.rectangle([xx,b-h,xx+8,b-14],fill=hx(c));d.rectangle([xx+6,b-h,xx+8,b-14],fill=dk(c,.22));d.rectangle([xx-1,b-h,xx+9,b-h+3],fill=lt(c,.2))
def aqueduct(d,b,h,c):
    for x in range(0,W,40):
        d.rectangle([x,b-h,x+39,b-h+10],fill=hx(c));d.rectangle([x,b-h,x+9,b],fill=hx(c));d.rectangle([x+7,b-h+10,x+9,b],fill=dk(c,.2));d.rectangle([x+10,b-h+10,x+39,b-h+24],fill=hx(c));d.pieslice([x+10,b-h+13,x+39,b-h+42],180,360,fill=(0,0,0,0));d.line([(x,b-h),(x+39,b-h)],fill=lt(c,.3))
def statue(d,x,b,c):
    d.rectangle([x-12,b-26,x+12,b],fill=dk(c,.15));d.rectangle([x-14,b-28,x+14,b-24],fill=hx(c));d.rectangle([x-5,b-62,x+5,b-28],fill=hx(c));d.polygon([(x-7,b-58),(x+7,b-58),(x+9,b-30),(x-9,b-30)],fill=hx(c));d.ellipse([x-5,b-73,x+5,b-61],fill=hx(c));d.line([(x+5,b-56),(x+18,b-74)],fill=hx(c),width=4);d.ellipse([x+14,b-84,x+24,b-74],fill=lt(c,.4));d.line([(x-6,b-56),(x-12,b-40)],fill=hx(c),width=4)
def backgrounds():
    G=250   # linea di base dei livelli
    RY=['#c81e33','#f7b41c','#a3172b','#ffd257','#f4efe6']
    def save(t,sky,far,mid,far2=None):
        sky.convert('RGB').save(BG+f'{t}_sky.png');far.save(BG+f'{t}_far.png');(far2 or far).save(BG+f'{t}_far2.png');mid.save(BG+f'{t}_mid.png')
    L=lambda:new(W,G)
    # menu + 0 stadio
    for t,cs,on in(('menu',['#1a0a2e','#5a1a3e','#c9502e','#f7b45a'],1),('0',['#3a8ee0','#7cc4f4','#d8f0ff','#ffe9b8'],0)):
        sk=grad(cs);d=ImageDraw.Draw(sk)
        if on:stars(sk,120,120);moon(sk,540,60,22,'#fff0c8')
        else:
            for i in range(6):cloud(d,30+i*115,40+(i*37)%60,18+i%3*6,'#ffffff')
        fs=[]
        for f in(0,1):
            im=L();im.alpha_composite(stand(RY,f,'#5a1428' if on else '#7a2030'),(0,G-170));d=ImageDraw.Draw(im)
            for x in(80,400):lights(d,x,30)
            im2=L();dd=ImageDraw.Draw(im2);[lights(dd,x,30) for x in(80,400)];im2.alpha_composite(stand(RY,f,'#5a1428' if on else '#7a2030'),(0,G-170));fs.append(im2)
        m=L();d=ImageDraw.Draw(m)
        for x in(60,380):   # panchina e striscioni a bordo campo
            d.rectangle([x,G-34,x+90,G-30],fill=hx('#c8d4e4'));d.rectangle([x,G-30,x+3,G],fill=hx('#8a96aa'));d.rectangle([x+87,G-30,x+90,G],fill=hx('#8a96aa'));d.rectangle([x+4,G-29,x+86,G-10],fill=(200,230,255,70))
            for i in range(6):q=x+9+i*13;d.rectangle([q,G-16,q+7,G-2],fill=hx('#a3172b' if i%2 else '#f7b41c'));d.rectangle([q+1,G-22,q+6,G-16],fill=hx('#e0a070'))
        save(t,sk,fs[0],m,fs[1])
    # 1 roma di notte
    sk=grad(['#0b0a24','#1c1448','#4a1e62','#a83a5a']);stars(sk,220,190);moon(sk,470,80,34,'#ffeec0');fr2=[]
    for f in(0,1):
        random.seed(3);im=L();d=ImageDraw.Draw(im);x=0
        while x<W:
            w=random.randrange(26,54);h=random.randrange(40,96);d.rectangle([x,G-h,x+w,G],fill=mix('#2a1c50','#3a2260',random.random()));random.seed(x+f*7);windows(d,x,G-h,w,h,['#ffcf5a','#ff9a4a','#ffe9a8'],.42);random.seed(x*3+1);x+=w
        cupola(d,180,G-40,72,'#4a3272','#ffcf5a');cupola(d,560,G-50,34,'#40296a','#ffcf5a');fr2.append(im)
    m=L();d=ImageDraw.Draw(m);colosseo(d,190,G,112,'#7a3a4a','#ffb43c')
    for x in(20,360,420,600):pine(d,x,G,72+x%23,'#1a2a3e','#1a1430')
    for x in(480,540):d.rectangle([x,G-60,x+2,G],fill=hx('#1a1430'));d.ellipse([x-6,G-70,x+8,G-56],fill=hx('#ffe9a8'))
    save('1',sk,fr2[0],m,fr2[1])
    # 2 roma antica
    sk=grad(['#e86a3a','#f7a04a','#ffd07a','#fff0c0']);moon(sk,330,120,44,'#fff6d0',False);d=ImageDraw.Draw(sk);[cloud(d,20+i*130,50+(i*53)%70,16,'#ffc88a') for i in range(5)]
    im=L();d=ImageDraw.Draw(im)
    for i in range(7):d.ellipse([i*110-80,G-80-(i%3)*18,i*110+110,G+60],fill=mix('#c88a5a','#b0744a',i%2))
    temple(d,60,G-58,110,52,'#e0b888');temple(d,420,G-64,140,58,'#e0b888');aq=L();aqueduct(ImageDraw.Draw(aq),G,64,'#d8a46a');im.alpha_composite(aq)
    m=L();d=ImageDraw.Draw(m);temple(d,30,G,190,104,'#f0dcb4');statue(d,270,G,'#e8dcc8');statue(d,590,G,'#e8dcc8');temple(d,400,G,130,78,'#e8cfa0');pine(d,340,G,110,'#5a7a3a');pine(d,560,G,96,'#4a6a34');save('2',sk,im,m)
    # 3 quartieri
    random.seed(8);sk=grad(['#4a9ad8','#8ac8ec','#ffe0b0','#ffb88a']);d=ImageDraw.Draw(sk);[cloud(d,60+i*140,46+(i*41)%50,20,'#fff4e8') for i in range(5)]
    im=L();d=ImageDraw.Draw(im);x=0
    while x<W:
        w=random.randrange(40,74);h=random.randrange(90,170);c=mix(random.choice(['#d89a6a','#c8785a','#e0b078']),'#9ab8d8',.45);d.rectangle([x,G-h,x+w,G],fill=c);d.rectangle([x-2,G-h-4,x+w+2,G-h],fill=dk(c,.2));windows(d,x,G-h,w,h,[dk(c,.35)],.9,12,16,5,8);d.line([(x+w//2,G-h-4),(x+w//2,G-h-20)],fill=dk(c,.4));d.line([(x+w//2-6,G-h-16),(x+w//2+6,G-h-16)],fill=dk(c,.4));x+=w
    cupola(d,330,G-120,42,'#b8a8a8','#d8c8c0')
    m=L();d=ImageDraw.Draw(m);x=0;i=0
    while x<W:
        w=[118,96,130,104,112,80][i%6];h=[150,118,164,132,112,140][i%6];c=['#e8953e','#d9603a','#f0b85a','#c84a3a','#e8a878','#d87a4a'][i%6];w=min(w,W-x);d.rectangle([x,G-h,x+w-12,G],fill=hx(c));d.rectangle([x-2,G-h-6,x+w-10,G-h],fill=hx('#8f3f22'));d.rectangle([x+w-18,G-h,x+w-12,G],fill=dk(c,.18))
        for yy in range(G-h+12,G-46,34):
            for xx in range(x+10,x+w-30,26):
                d.rectangle([xx,yy,xx+10,yy+17],fill=hx('#5a3a4a'));d.rectangle([xx+1,yy+1,xx+9,yy+8],fill=hx('#9ad0e8'));d.rectangle([xx-4,yy,xx-1,yy+17],fill=hx('#2f7a4a'));d.rectangle([xx+11,yy,xx+14,yy+17],fill=hx('#2f7a4a'));d.rectangle([xx-2,yy+18,xx+12,yy+19],fill=lt(c,.35))
        d.rectangle([x+12,G-34,x+34,G],fill=hx('#4a2a1e'));d.rectangle([x+42,G-32,x+w-24,G-8],fill=hx('#ffe9a8'))
        for q in range(x+40,x+w-24,8):d.rectangle([q,G-40,q+7,G-33],fill=hx('#c81e33' if (q-x)//8%2 else '#f7b41c'))
        i+=1;x+=w
    for x,y in((100,G-96),(330,G-104),(520,G-84)):   # panni stesi
        d.line([(x,y),(x+50,y+5),(x+96,y)],fill=hx('#5a4a4a'))
        for j,c in enumerate(['#c81e33','#fff','#f7b41c','#7ab8e8','#c81e33']):d.rectangle([x+8+j*17,y+3,x+18+j*17,y+16],fill=hx(c));d.rectangle([x+6+j*17,y+3,x+20+j*17,y+7],fill=hx(c))
    for x in(250,600):   # motorino
        for q in(0,26):d.ellipse([x+q-6,G-13,x+q+6,G-1],fill=hx('#1c1c26'));d.ellipse([x+q-2,G-9,x+q+2,G-5],fill=hx('#aab'))
        d.polygon([(x-6,G-18),(x+12,G-18),(x+14,G-9),(x+22,G-9),(x+20,G-28),(x+24,G-28),(x+30,G-8),(x+4,G-6)],fill=hx('#7ad0b0'));d.rectangle([x-4,G-22,x+12,G-18],fill=hx('#5a2a1a'));d.line([(x+18,G-30),(x+26,G-30)],fill=hx('#1c1c26'),width=2)
    save('3',sk,im,m)
    # 4 finale, 5 mondiale
    for t,cs,cols,seat,rf in(('4',['#08061a','#1a0c34','#3a1040','#6a1a3a'],RY,'#3a0c22','#4a4a62'),('5',['#04122e','#0a2a5e','#1a5aa8','#4aa0e0'],['#2a7ae0','#f4f8ff','#1a4fa8','#2aa84a','#e03a3a'],'#0c2a5a','#8ab0e0')):
        sk=grad(cs);stars(sk,140,150);d=ImageDraw.Draw(sk)
        for x in(60,220,420,580):
            for k in range(3):q=Image.new('RGBA',sk.size,(0,0,0,0));ImageDraw.Draw(q).polygon([(x,40),(x-70+k*22,H),(x+70-k*22,H)],fill=(255,250,210,16));sk.alpha_composite(q)
        if t=='5':
            for x,y,c in((130,60,'#4fe07a'),(330,46,'#ffffff'),(510,70,'#ff5a4a')):
                for k in range(16):
                    a=k/16*2*math.pi
                    for r in(12,18,24,30):q=(int(x+math.cos(a)*r),int(y+math.sin(a)*r+r*r*.006));d.rectangle([q[0],q[1],q[0]+1,q[1]+1],fill=mix(c,'#0a2a5e',r/50))
        fs=[]
        for f in(0,1):im=L();d=ImageDraw.Draw(im);[lights(d,x,26) for x in(60,220,420,580)];im.alpha_composite(stand(cols,f,seat,roof=rf),(0,G-170));fs.append(im)
        m=L();d=ImageDraw.Draw(m)
        for x in(90,410):
            if t=='5':   # coppa stilizzata originale
                d.rectangle([x-22,G-20,x+22,G],fill=hx('#f4f8ff'));d.rectangle([x-9,G-28,x+9,G-20],fill=hx('#1d8a4a'));d.arc([x-26,G-78,x-6,G-50],90,270,fill=hx('#d9971c'),width=4);d.arc([x+6,G-78,x+26,G-50],270,90,fill=hx('#d9971c'),width=4);d.polygon([(x-18,G-84),(x+18,G-84),(x+12,G-54),(x+4,G-44),(x+4,G-28),(x-4,G-28),(x-4,G-44),(x-12,G-54)],fill=hx('#f7c62e'));d.rectangle([x-20,G-88,x+20,G-83],fill=hx('#fff0a0'));d.polygon([(x-12,G-80),(x-6,G-80),(x-5,G-56),(x-8,G-58)],fill=hx('#fff6c0'))
            else:
                d.rectangle([x-40,G-44,x+40,G-6],fill=hx('#14101e'));d.rectangle([x-37,G-41,x+37,G-9],fill=hx('#3a0a18'));f=ImageFont.truetype(B+'/fonts/title.ttf',8);d.fontmode='1';d.text((x-30,G-36),'FINALE',font=f,fill=hx('#ffd257'));d.text((x-26,G-22),'10 - 9',font=f,fill=hx('#ff5a4a'));d.rectangle([x-30,G-6,x-26,G],fill=hx('#4a4a5e'));d.rectangle([x+26,G-6,x+30,G],fill=hx('#4a4a5e'))
        save(t,sk,fs[0],m,fs[1])
    # 6 caput mundi
    sk=grad(['#1a0410','#5a0a1e','#c8321e','#ffb03c']);moon(sk,320,130,70,'#ffd257',False);d=ImageDraw.Draw(sk)
    for i in range(6):d.rectangle([240,150+i*9,400,150+i*9+i],fill=mix('#c8321e','#e8602a',i/6))
    for i in range(7):cloud(d,i*100-20,40+(i*47)%60,20,'#3a0818')
    im=L();d=ImageDraw.Draw(im);cupola(d,110,G-30,66,'#5a1228','#ffb03c');colosseo(d,440,G-10,130,'#6a1a2a','#ffb03c');aq=L();aqueduct(ImageDraw.Draw(aq),G,46,'#4a0e22');im.alpha_composite(aq)
    m=L();d=ImageDraw.Draw(m)
    for x in(40,200,360,520):
        c='#3a0a1c';d.rectangle([x,G-150,x+26,G],fill=hx(c));d.rectangle([x-6,G-160,x+32,G-150],fill=hx('#c98f2a'));d.rectangle([x-6,G-8,x+32,G],fill=hx('#c98f2a'))
        for q in range(x+3,x+26,6):d.line([(q,G-150),(q,G-8)],fill=hx('#5a1a30'))
        d.polygon([(x+44,G-140),(x+84,G-140),(x+84,G-70),(x+64,G-84),(x+44,G-70)],fill=hx('#a3172b'));d.rectangle([x+44,G-144,x+84,G-140],fill=hx('#f7b41c'));f=ImageFont.truetype(B+'/fonts/title.ttf',16);d.fontmode='1';d.text((x+49,G-122),'10',font=f,fill=hx('#f7c62e'))
    save('6',sk,im,m)
    # 7 finale spaziale
    sk=grad(['#05010f','#160636','#4a0a6a','#ff2d8e']);stars(sk,380,260);b=ball(66,c1='#ffd98a',c2='#a8285a');sk.alpha_composite(b,(400,40));d=ImageDraw.Draw(sk)
    fs=[]
    for f in(0,1):
        im=L();d=ImageDraw.Draw(im)
        for i in range(9):
            h=[60,104,76,130,90,116,70,98,82][i];x=i*W//9;d.rectangle([x+4,G-h,x+60,G],fill=hx('#140830'));d.rectangle([x+4,G-h,x+60,G],outline=hx('#ff2d8e' if (i+f)%2 else '#27e8ff'));random.seed(i*9+f);windows(d,x+4,G-h,56,h,['#27e8ff','#ff2d8e','#ffd93c'],.4)
        fs.append(im)
    m=L();c=L();colosseo(ImageDraw.Draw(c),320,G,120,'#2a0f58','#ff2d8e');m.alpha_composite(c);d=ImageDraw.Draw(m)
    for x in(80,560):d.polygon([(x-22,G),(x-8,G-110),(x,G-124),(x+8,G-110),(x+22,G)],fill=hx('#1a0a40'));d.line([(x-22,G),(x-8,G-110),(x,G-124),(x+8,G-110),(x+22,G)],fill=hx('#27e8ff'),width=2)
    save('7',sk,fs[0],m,fs[1])
if __name__=='__main__':
    random.seed(10)
    for s in SKINS:sheet(frames(s)).save(SP+f"totti_{s['id']}.png");sheet(big(s)).save(SP+f"big_{s['id']}.png")
    for t in range(8):spike(t).save(SP+f'spike{t}.png');saw(t).save(SP+f'saw{t}.png');block(t).save(SP+f'block{t}.png');ground(t).save(SP+f'ground{t}.png')
    common();logo();icon();backgrounds()
