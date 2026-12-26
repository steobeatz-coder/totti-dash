"""Aggiornamento 1.2: skin segreta, basi per l'editor di skin, icone del menu."""
import gen_art as A
from gen_art import *
# ---------------------------------------------------------------- basi per l'editor: pixel = base + somma(peso * colore)
PARTS=['shirt','trim','shorts','socks','hair','skin'];ACC=['','helmet','wreath','cap','crown','visor']
_o=A.totti
def capfix(S,sk,**k):return _o(S,sk,**k)
def rend(cols,acc,bigf):
    sk=dict(id='capitano',acc=acc or None,**cols);f=big(sk) if bigf else frames(sk);return np.array(sheet(f)).astype(int)
for ai,ac in enumerate(ACC):
    for bg_ in(0,1):
        K={p:'#000000' for p in PARTS};b=rend(K,ac,bg_);W_=[]
        for p in PARTS:
            q=dict(K);q[p]='#ffffff';W_.append(np.clip(rend(q,ac,bg_)[...,:3]-b[...,:3],0,255).max(-1))
        W_=np.stack(W_,-1);o=np.argsort(-W_,-1);p1=o[...,0];w1=np.take_along_axis(W_,o[...,:1],-1)[...,0];p2=o[...,1];w2=np.take_along_axis(W_,o[...,1:2],-1)[...,0]
        n='big' if bg_ else 'run'
        Image.fromarray(b.astype('uint8'),'RGBA').save(SP+f'mk_{n}{ai}_a.png')
        # indici e pesi: R = parte1*16+parte2, G = peso1, B = peso2
        Image.fromarray(np.dstack([p1*16+p2,w1,w2]).astype('uint8'),'RGB').save(SP+f'mk_{n}{ai}_b.png')
# ---------------------------------------------------------------- skin segreta
def skater(S,sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',thumb=False,blink=False,hairb=0):
    p=Pen(S);H='#3a3a46';HD='#24242e';HL='#565666';P='#2c2c36';PD='#1c1c24';PL='#444452';C='#5a3826';CD='#33201a';CL='#7e5236';sn='#d9a27c'
    hx0,hy0=23,35.5+dy;tx,ty=23+lean*3,25.5+dy;cx,cy=23.5+lean*4,12.4+dy
    def leg(a,back):
        o=(hx0+(-2.4 if back else 2.4),hy0-.4);k,f=limb(o,a[0],4.4,a[1],4.4);c=PD if back else P
        p.li(o,k,6.6,c);p.li(k,f,6.8,c)
        if not back:p.re(k[0]-3,k[1]-1.6,3.2,3.6,PL);p.re(k[0]-3,k[1]-1.6,3.2,.9,HL)
        p.li((f[0]-1.4,f[1]+1.6),(f[0]+3.2,f[1]+1.6),2.8,'#17171d');p.re(f[0]-2.6,f[1]+2.4,7,1.2,'#f4efe6')
    def arm(a,back):
        o=(tx+(-4 if back else 4.6),ty-(2.6 if back else 1.6));k,h=limb(o,a[0],4.4,a[1],4.4);c=HD if back else H
        p.li(o,k,5,c);p.li(k,h,4.6,c)
        p.el(h[0]+(h[0]-k[0])*.25,h[1]+(h[1]-k[1])*.25,1.8,1.8,sn)
        if not back:p.li((o[0]+1,o[1]),(k[0]+1,k[1]),1,HL)
    arm(arms[1],True);leg(legs[1],True);leg(legs[0],False)
    p.re(hx0-5.8,hy0-1,11.6,2.2,'#f4efe6')                                   # maglietta sotto
    p.po([(tx-7,ty-6),(tx+7,ty-6),(hx0+6.6,hy0-.4),(hx0-6.6,hy0-.4)],H);p.po([(tx-7,ty-6),(tx-3.4,ty-6),(hx0-3,hy0-.4),(hx0-6.6,hy0-.4)],HD)
    p.po([(hx0-3.4,hy0-5),(hx0+3.8,hy0-5),(hx0+5,hy0-1),(hx0-4.6,hy0-1)],HD);p.re(tx-.6,ty-4.6,1,4,HL);p.re(tx+2,ty-4.6,1,4,HL)
    p.el(cx-3,cy+9,8.6,4.2,HD);p.el(cx-1,cy+9.4,7,2.8,H)                       # cappuccio giu'
    p.el(cx+.6,cy+1.6,8.8,8.6,sn);p.el(cx-4.6,cy+2.6,2,2.4,sn);p.el(cx-4.6,cy+2.6,1,1.2,dk(sn,.25))
    ex,ey=cx+2.2,cy-.6
    if face=='dead':
        for q in(ex,ex+5):p.li((q-1.3,ey),(q+1.3,ey+2.6),.8,'#1a0c14');p.li((q+1.3,ey),(q-1.3,ey+2.6),.8,'#1a0c14')
    else:
        for q in(ex,ex+4.8):
            if blink:p.re(q-1.2,ey+1.6,2.8,.9,'#3b2010')
            else:
                p.re(q-1.2,ey+.5,3,2.6,'#ffffff');p.re(q+.2,ey+.6,1.6,2.3,'#2a1810')
                if S>1:p.re(q+.4,ey+.8,.6,.7,'#ffffff')
        p.li((ex-1.8,ey-1.3),(ex+2,ey+.1),1.4,CD);p.li((ex+3.2,ey+.1),(ex+6.8,ey-1.3),1.4,CD)
    p.po([(cx-4,cy+3),(cx+2,cy+4),(cx+9.4,cy+3),(cx+8.6,cy+8),(cx+4.6,cy+11.4),(cx-1,cy+9)],'#f0eeea');p.po([(cx-4,cy+3),(cx,cy+3.8),(cx+1.4,cy+10),(cx-1,cy+9)],'#bcb8c0');p.li((cx+2,cy+6),(cx+7,cy+5.4),.8,'#cfcbd2')
    for x,y,r in((-8,0,4),(-9,-4,4.2),(-6,-8,4.6),(-1,-10,4.8),(4,-9.4,4.6),(8,-6.4,4),(9.4,-3,2.6),(-7,3.4,2.8),(1,-5.6,4),(5,-5,3.2),(-3.4,-4,4)):
        p.el(cx+x,cy+y+hairb*.15*(1 if x<0 else -1),r,r,CD)
    for x,y,r in((-8,-1,2.7),(-8.6,-5,2.8),(-5,-9,3),(0,-10.8,3.1),(5,-9.8,2.9),(8.4,-6.6,2.4),(1.6,-6.2,2.5),(-3,-5,2.7),(5.6,-5.4,2)):p.el(cx+x,cy+y,r,r,C)
    for x,y in((-8.6,-6),(-5,-10.4),(.4,-12),(5.4,-10.8),(-2.6,-6),(2,-7)):p.el(cx+x,cy+y,1.1,.9,CL)
    arm(arms[0],False);return p.im
A.totti=skater
def lite(fs,s,w):   # filo chiaro: si vede anche sui livelli scuri
    o=[]
    for i in range(fs.width//s):o.append(outline(fs.crop((i*s,0,i*s+s,s)),'#c8c8dc',w))
    return sheet(o)
SK=dict(id='skater',shirt='#3a3a46',trim='#fff',shorts='#2c2c36',socks='#2c2c36')
lite(sheet(frames(SK)),48,1).save(SP+'totti_skater.png');lite(sheet(big(SK)),144,2).save(SP+'big_skater.png');A.totti=_o
# ---------------------------------------------------------------- icone 48x48
ic=[]
def I():return Pen(1,48,48)
def fit(f,z=44,crop=None):
    i=Image.open(SP+f).convert('RGBA');i=i.crop(crop) if crop else i;i=i.crop(i.getbbox());k=min(z/i.width,z/i.height);i=i.resize((max(1,round(i.width*k)),max(1,round(i.height*k))),0);o=new(48,48);o.alpha_composite(i,((48-i.width)//2,(48-i.height)//2));return o
p=I();p.re(6,10,36,28,'#2a7a3a');p.re(6,10,36,2,'#7be07a');p.re(23,10,2,28,'#fff');p.d.ellipse([16,16,31,31],outline=hx('#fff'),width=2);p.re(6,17,5,14,'#fff');p.re(6,19,3,10,'#2a7a3a');p.re(37,17,5,14,'#fff');p.re(39,19,3,10,'#2a7a3a');ic.append(outline(p.im))
ic.append(fit('spike0.png'));ic.append(fit('saw0.png'));ic.append(fit('ball.png',38));ic.append(fit('totti_capitano.png',46,(0,0,48,48)))
p=I();p.po([(14,8),(34,8),(31,24),(26,28),(26,34),(22,34),(22,28),(17,24)],'#f7c62e');p.d.arc([6,9,18,23],90,270,fill=hx('#d9971c'),width=3);p.d.arc([30,9,42,23],270,90,fill=hx('#d9971c'),width=3);p.re(15,34,18,5,'#8a4a1a');p.po([(17,10),(21,10),(22,24),(19,22)],'#fff3b0');ic.append(outline(p.im))
p=I();p.d.arc([14,6,34,30],180,360,fill=hx('#c8d0dc'),width=5);p.re(14,17,5,6,'#c8d0dc');p.re(30,17,5,6,'#c8d0dc');p.re(9,21,30,20,'#f7b41c');p.re(9,21,30,3,'#fff0a0');p.el(24,29,4,4,'#5a0a18');p.re(23,30,3,7,'#5a0a18');ic.append(outline(p.im))
p=I()
for i in range(8):a=i/8*2*math.pi;p.li((24,24),(24+math.cos(a)*17,24+math.sin(a)*17),7,'#aab4c8')
p.el(24,24,13,13,'#c8d0dc');p.el(24,24,6,6,'#43122a');ic.append(outline(p.im))
p=I();p.el(16,18,9,9,'#ff4a6a');p.el(32,18,9,9,'#ff4a6a');p.po([(7,21),(41,21),(24,42)],'#ff4a6a');p.el(14,15,3,3,'#ffc0cc');ic.append(outline(p.im))
p=I();p.li((10,38),(30,18),7,'#c98f4a');p.po([(28,12),(36,20),(42,10),(38,6)],'#ff5a4a');p.li((29,19),(31,17),9,'#c8d0dc');p.el(12,12,4,4,'#4fe07a');p.el(22,8,3,3,'#3cb4ff');p.el(38,34,4,4,'#f7b41c');ic.append(outline(p.im))
sheet(ic).save(SP+'icons.png')
