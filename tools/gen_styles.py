"""Stili segreti di Totti: cubo, 8-bit, robot, fantasma, lava, suppli'. Si trovano nei livelli."""
import gen_art as A
from gen_art import *
from PIL import Image,ImageDraw
def _re(s,x,y,w,h,c):a,b=s.q(x),s.q(y);s.d.rectangle([a,b,max(a,s.q(x+w)-1),max(b,s.q(y+h)-1)],fill=hx(c))
Pen.re=_re
OLD=A.totti;BASE=SKINS[0];K='#1a0c14'
def eyes(p,x,y,face,blink,s=1.,gap=4.8,iris='#2f6b8f',wh='#ffffff',brow='#3b2010'):
    for q in(x,x+gap*s):
        if face=='dead':p.li((q-1.4*s,y),(q+1.4*s,y+3*s),.9*s,K);p.li((q+1.4*s,y),(q-1.4*s,y+3*s),.9*s,K)
        elif blink:p.re(q-1.3*s,y+1.6*s,3*s,.9*s,brow)
        else:p.re(q-1.3*s,y,3.1*s,3.4*s,wh);p.re(q+.2*s,y+.4*s,1.6*s,2.7*s,iris)
        if brow and face!='dead':b=.9*s if face=='focus' else -.3*s;o=1 if q==x else -1;p.li((q-1.5*s,y-1.6*s+(0 if o>0 else b)),(q+1.7*s,y-1.6*s+(b if o>0 else 0)),1.1*s,brow)
def mouth(p,x,y,face,s=1.,c='#5a1020'):
    if face=='dead':p.el(x,y+.6*s,2.3*s,2.2*s,c);p.el(x+.4*s,y+1.8*s,1.3*s,1.1*s,'#ff7a8a')
    elif face=='smile':p.po([(x-3.2*s,y-1*s),(x+3.2*s,y-1*s),(x+2*s,y+2*s),(x-2*s,y+2*s)],c);p.re(x-2.6*s,y-1*s,5.2*s,1.1*s,'#ffffff')
    elif face=='open':p.el(x,y,2*s,2*s,c)
    else:p.re(x-2.3*s,y-.3*s,4.6*s,1.1*s,'#8a3b2c')
def hairdo(p,cx,cy,hb,hair='#6b3f1d',w=10,band=True):
    hl,hd=lt(hair,.22),dk(hair,.35);p.po([(cx-w,cy+1),(cx-w-2-hb,cy+9+hb),(cx-w+3,cy+10),(cx-w+6,cy+4)],hd)
    p.po([(cx-w+.5,cy+2),(cx-w+1.5,cy-5),(cx-3,cy-9.5),(cx+4,cy-9.5),(cx+w-.6,cy-5),(cx+w-.4,cy-1.2),(cx+4,cy-2.6),(cx-1,cy-1.8),(cx-w+5,cy+4)],hair);p.li((cx-5,cy-6),(cx+3,cy-8),1.3,hl)
    if band:p.li((cx-w+1,cy-1.6),(cx+w-1,cy-2),1.6,'#1c1c26')
def limbs(p,h,t,legs,arms,c,front,w=3,foot='#1c1c26',only=None):
    d=0 if front else .3;i=0 if front else 1;s=1 if front else -1
    if only!='a':
        o=(h[0]+s*3,h[1]);k,f=limb(o,legs[i][0],3.2,legs[i][1],3.4);p.li(o,k,w,dk(c,d));p.li(k,f,w,dk(c,d));p.li((f[0]-.4,f[1]+.4),(f[0]+2.6,f[1]+.6),2.8,foot)
    if only!='l':
        o=(t[0]+s*t[2],t[1]);k,f=limb(o,arms[i][0],4.2,arms[i][1],4.4);p.li(o,k,w,dk(c,d));p.li(k,f,w*.9,dk(c,d));p.el(f[0],f[1],2.2,2.2,dk(c,d-.1 if d else -0.0) if d else lt(c,.12))
def cubo(S,legs,arms,dy,face,blink,hb):
    p=Pen(S);x,y=8,15
    p.re(x,y,32,32,'#f7b41c');p.re(x+1.6,y+1.6,28.8,28.8,'#9b1426');p.re(x+3,y+3,26,26,A.SKIN)
    p.re(x+3,y+3,26,9,'#6b3f1d');p.re(x+3,y+3,5,26,'#6b3f1d');p.po([(x+8,y+12),(x+13,y+12),(x+8,y+18)],'#6b3f1d');p.re(x+3,y+20,3,9,'#46270f');p.li((x+9,y+5),(x+20,y+5),1.4,'#8e6040')
    p.re(x+3,y+10.6,26,2.4,'#1c1c26');p.re(x+8,y+24.5,21,4.5,'#a87450');p.re(x+22,y+17,3,4,'#c4814f')
    eyes(p,x+14,y+15,face,blink,1.5,5.6);mouth(p,x+20,y+24.4,face,1.5);p.re(x+1.6,y+1.6,28.8,1,'#d23a4c');return p.im
def lava(S,sk,k):
    s=dict(BASE,id='lava',shirt='#3a3038',trim='#ff7a1a',shorts='#2a2228',socks='#3a3038',skin='#544650',hair='#c8381a',acc='x');im=OLD(S,s,**k)
    p=Pen(S);dy=k.get('dy',0);l=k.get('lean',0);cx,cy=23.5+l*4,12.4+dy;hb=k.get('hairb',0);tx,ty=23+l*3,25.5+dy
    for c,g in(('#d8301a',1.),('#ff7a1a',.72),('#ffd24a',.4)):       # chioma di fuoco, all'indietro
        for i in range(6):
            a=i/5;bx=cx-10.5+a*18;h=(6.5+3*math.sin(i*2.3+hb*1.7))*g;p.po([(bx-2.8*g,cy-5-a*0+(3 if i==0 else 0)),(bx+2.8*g,cy-6),(bx-4*g-hb,max(.3,cy-6.5-h))],c)
        p.po([(cx-8,cy-2),(cx-16*g-3*(1-g)-hb,cy+3*g),(cx-9,cy+3)],c);p.po([(cx-8,cy+2),(cx-15*g-3*(1-g)-hb,cy+9*g),(cx-7,cy+7)],c)
    im.alpha_composite(p.im);p.im=im;p.d=ImageDraw.Draw(im)
    for a,b in(((cx+7,cy+1),(cx+9,cy+5)),((cx+9,cy+5),(cx+6,cy+8)),((tx-5,ty-3),(tx-3,ty+1)),((tx-3,ty+1),(tx-5,ty+5)),((tx+3,ty+3),(tx+1,ty+7)),((tx+1,ty+7),(tx+3,ty+9)),((cx-3,cy+1),(cx-1,cy+5))):p.li(a,b,1.3 if S>1 else 1,'#ff7a1a');
    if k.get('face')!='dead':
        for q in(cx+2.2,cx+7):p.re(q-1.2,cy+(1 if k.get('blink') else -.6),3,1 if k.get('blink') else 3.2,'#ffd24a');p.re(q+.2,cy+.2,1.4,1.8,'#fff8d8')
    return im
def robot(S,legs,arms,dy,lean,face,blink,hb):
    p=Pen(S);cx,cy=24+lean*3,12.5+dy;tx,ty=23.5+lean*2,24+dy;m='#aab4c8';mh,md='#e2e8f4','#6a748c'
    limbs(p,(23.5,36+dy),(tx,ty,6),legs,arms,m,False,foot='#9b1426');limbs(p,(23.5,36+dy),(tx,ty,6),legs,arms,m,True,foot='#c81e33',only='l')
    p.re(tx-7,ty-2,14,13,'#9b1426');p.re(tx-7,ty-2,4,13,'#701020');p.re(tx-7,ty+8,14,2,'#f7b41c');p.re(tx-3,ty+1,1.4,5,'#f7b41c');p.re(tx-.2,ty+1,4.4,5,'#f7b41c');p.re(tx+1.4,ty+2.4,1.2,2.2,'#9b1426')
    for q in(-5.6,5):p.el(tx+q,ty-.4,.8,.8,mh)
    p.re(cx-2,cy+7.5,4,3.5,md);p.re(cx-10,cy-6,20,14.5,m);p.re(cx-10,cy-6,20,1.8,mh);p.re(cx-10,cy-6,3,14.5,md);p.re(cx-12,cy-1,2.4,5.5,md)
    p.re(cx-10,cy-3.6,20,1.8,'#1c1c26');p.po([(cx-9,cy-6),(cx-6,cy-10),(cx+4,cy-10.5),(cx+8,cy-6)],'#6b3f1d');p.li((cx-3,cy-9),(cx+3,cy-9.4),1,'#8e6040');p.li((cx-11,cy-1),(cx-12-hb*.5,cy-9),1,md);p.el(cx-12-hb*.5,cy-10,1.7,1.7,'#ff3a4a' if hb<=1 else '#ffd24a')
    p.re(cx-5,cy-.8,14,8,'#0c1a26');c='#ff4a4a' if face=='dead' else '#4af0ff'
    for q in(cx-2.6,cx+3.8):
        if face=='dead':p.li((q,cy+.4),(q+2.4,cy+2.8),.9,c);p.li((q+2.4,cy+.4),(q,cy+2.8),.9,c)
        else:p.re(q,cy+(1.6 if blink else .3),2.6,1 if blink else 2.8,c)
    if face in('smile','ok','focus'):p.re(cx-1.6,cy+5,7,1,c);face=='smile' and(p.re(cx-2.6,cy+4,1.2,1.2,c),p.re(cx+5.2,cy+4,1.2,1.2,c))
    else:p.re(cx,cy+4.3,4,1.9,c)
    limbs(p,(23.5,36+dy),(tx,ty,6),legs,arms,m,True,only='a');return p.im
def ghost(S,legs,arms,dy,lean,face,blink,hb):
    p=Pen(S);cx,cy=24+lean*2,14+dy;w='#eaf2ff';wd='#b4c6ea';ph=legs[0][0]*2.2+hb
    for o,c in((0,w),):
        P=[(cx-11,cy+2)]+[(cx-11*math.cos(a),cy-11*math.sin(a)+1) for a in np.linspace(.1,math.pi-.1,14)]+[(cx+11,cy+20)]
        for i in range(9):x=cx+11-i*24/8;P.append((x-2*lean,cy+27+(3.2 if i%2 else -1.6)+1.4*math.sin(ph+i)))
        p.po(P,c)
    p.po([(cx-11,cy+3),(cx-7,cy+3),(cx-6,cy+22),(cx-12,cy+26)],wd)
    for s,a in((1,arms[0]),(-1,arms[1])):e=(cx+s*10+math.sin(a[1])*5,cy+13+math.cos(a[1])*4);p.li((cx+s*7,cy+12),e,4.6,w if s>0 else wd)
    hairdo(p,cx,cy-2,hb,w=10.5)
    for q in(cx+1,cx+7):
        if face=='dead':p.li((q-1.6,cy+1),(q+1.6,cy+4.6),1,K);p.li((q+1.6,cy+1),(q-1.6,cy+4.6),1,K)
        elif blink:p.re(q-1.6,cy+3,3.4,1,K)
        else:p.el(q,cy+3,2,2.9,K);p.el(q+.5,cy+2,.8,.9,'#ffffff')
    p.el(cx+4.2,cy+8.6,2.2,2.6 if face in('open','dead','smile') else 1,K);p.el(cx-2,cy+6.6,1.8,1.1,'#ffb4c8');p.el(cx+9,cy+6.6,1.3,1.1,'#ffb4c8')
    p.re(cx-3.5,cy+13.5,1.4,5.4,'#9b1426');p.re(cx-.8,cy+13.5,4.4,5.4,'#9b1426');p.re(cx+.7,cy+15,1.3,2.4,w);return p.im
def suppli(S,legs,arms,dy,lean,face,blink,hb):
    p=Pen(S);cx,cy=24+lean*2,24+dy;c='#c8702a';limbs(p,(24,37+dy),(cx,cy+5,10),legs,arms,A.SKIN,False);limbs(p,(24,37+dy),(cx,cy+5,10),legs,arms,A.SKIN,True,only='l')
    p.el(cx,cy,12.4,16.6,dk(c,.28));p.el(cx+.8,cy-.6,11.4,15.6,c);p.el(cx+2.6,cy-3,8,11,lt(c,.14));r=random.Random(5)
    for i in range(46):
        a,q=r.uniform(0,6.28),r.uniform(.2,.95)**.6;p.el(cx+math.cos(a)*11*q,cy+math.sin(a)*15*q,.8,.7,r.choice(['#e89a48','#9a4e18','#f0b464']))
    hairdo(p,cx,cy-7,hb,w=10.6);eyes(p,cx+1.6,cy-6,face,blink,1.25,5);mouth(p,cx+5,cy+3,face,1.2)
    p.po([(cx-4,cy+9),(cx+7,cy+8),(cx+5,cy+14),(cx-2,cy+14.6)],'#d8381a')                         # morso: riso rosso e mozzarella che fila
    p.li((cx+1,cy+11),(cx+3+hb*.4,cy+18),1.7,'#fff6e0');p.el(cx+1,cy+11,3,1.8,'#fff6e0');limbs(p,(24,37+dy),(cx,cy+5,10),legs,arms,A.SKIN,True,only='a');return p.im
G=np.array([hx(c)[:3] for c in('#12301c','#2f6a30','#7fae2a','#d4ec7a')],float)
def bit8(S,sk,k):                                                  # quattro toni di verde, pixel enormi
    im=OLD(1,BASE,**k);s=im.resize((24,24),Image.BOX);a=np.array(s).astype(float);al=a[...,3]>110;l=(a[...,:3]*[.3,.59,.11]).sum(-1);q=np.digitize(l,[62,112,165]);o=np.zeros((24,24,4),'uint8');o[...,:3]=G[q];o[...,3]=al*255
    return Image.fromarray(o,'RGBA').resize((48*S,48*S),0)
def totti(S,sk,legs=((0,0),(0,0)),arms=((0,0),(0,0)),dy=0,lean=0,face='ok',thumb=False,blink=False,hairb=0):
    k=dict(legs=legs,arms=arms,dy=dy,lean=lean,face=face,thumb=thumb,blink=blink,hairb=hairb);i=sk['id']
    if i=='cubo':return cubo(S,legs,arms,dy,face,blink,hairb)
    if i=='pixel':return bit8(S,sk,k)
    if i=='vulcano':return lava(S,sk,k)
    if i in('robot','fantasma','suppli'):return dict(robot=robot,fantasma=ghost,suppli=suppli)[i](S,legs,arms,dy,lean,face,blink,hairb)
    return OLD(S,sk,**k)
A.totti=totti
if __name__=='__main__':
    for i in('cubo','pixel','robot','fantasma','vulcano','suppli'):
        sk=dict(BASE,id=i);f,b=sheet(A.frames(sk)),sheet(A.big(sk))
        if i=='fantasma':
            for im in(f,b):im.putalpha(im.split()[3].point(lambda v:int(v*.86)))
        f.save(SP+f'totti_{i}.png');b.save(SP+f'big_{i}.png')
    # gettone segreto
    p=Pen(1,28,28);p.el(14,14,12,12,'#a86a10');p.el(14,14,10.6,10.6,'#ffd93c');p.el(14,14,8.4,8.4,'#e0a01c');p.el(12.6,12.6,7.4,7.4,'#ffe680')
    for r_ in((11,7,6,2),(16,8,2.4,5),(13,12,4,2),(13,13,2.4,4),(13,18.4,2.4,2.6)):p.re(*r_,'#9b1426')
    outline(p.im).save(SP+'segreto.png')
    ids=('cubo','pixel','robot','fantasma','vulcano','suppli');o=Image.new('RGB',(1500,1130),(70,74,100))
    for j,i in enumerate(ids):
        b=Image.open(SP+f'big_{i}.png');f=Image.open(SP+f'totti_{i}.png')
        for q,z in((0,0),(2,144)):
            a=b.crop((q*144,0,q*144+144,144)).resize((240,240),0);o.paste(a,(j*248,10+(z>0)*250),a)
        a=f.resize((1440,80),0) if 0 else f;o.paste(a.resize((f.width*3//2,72),0),(0,520+j*98),a.resize((f.width*3//2,72),0))
    o.save('/tmp/a.png')
