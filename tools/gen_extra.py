"""Grafica del livello ER RAGNO: sotterranei di Roma, palla, ragno, corde."""
from gen_art import *
random.seed(88)
# palla: Totti appallottolato in un pallone col cerchietto
b=ball(20,c1='#f6f2ea',c2='#9b1426');p=Pen(1,44,44);p.im.alpha_composite(b,(2,2));p.d.rectangle([4,12,39,15],fill=hx('#1c1c26'))
for x in(17,29):p.el(x,21,4.5,5,'#ffffff');p.el(x+1,21,2,3,'#1a0c14')
p.li((13,14),(20,17),2,'#4a2a12');p.li((26,17),(33,14),2,'#4a2a12');p.po([(16,28),(32,28),(28,34),(20,34)],'#5a1020');p.re(18,28,12,2,'#fff');p.re(20,2,1,1,'#fff')
m=Image.new('L',(44,44),0);ImageDraw.Draw(m).ellipse([2,2,41,41],fill=255);q=new(44,44);q.paste(p.im,(0,0),m);outline(q).save(SP+'rollball.png')
for k,c in(('ball','#ff5a5a'),('spider','#b45aff')):
    PC[k]=c;im=portal(k) if False else None
    PC[k]=c
    # portale base (icona propria)
    base=portal('__') if False else None
def port(k,c):
    PC['tmp']=c;i=portal('tmp');d=ImageDraw.Draw(i);d.rectangle([14,50,34,60],fill=hx(dk(c,.65)));w=hx('#ffffff')
    if k=='ball':i.alpha_composite(ball(8,c2='#9b1426'),(16,48))
    else:
        d.ellipse([19,51,29,61],fill=w)
        for s in(-1,1):
            for j in range(4):d.line([(24+s*4,54+j*2),(24+s*9,46+j*6),(24+s*11,50+j*7)],fill=w)
    i.save(SP+f'portal_{k}.png')
port('ball','#ff5a5a');port('spider','#b45aff')
# gancio e ciuffo della corda
i=new(20,20);d=ImageDraw.Draw(i);d.ellipse([3,2,16,17],fill=hx('#d9a441'));d.ellipse([6,5,13,12],fill=hx('#f7d98a'));d.rectangle([8,14,11,19],fill=hx('#a8742a'));outline(i).save(SP+'ropeend.png')
# maglia
sk=dict(id='ragno',shirt='#3a1a5e',trim='#b8f03c',shorts='#1c1030',socks='#3a1a5e',acc='visor');SK2=dict(sk);sheet(frames(SK2)).save(SP+'totti_ragno.png');sheet(big(SK2)).save(SP+'big_ragno.png')
# spine: stalagmite; lama; blocco; terreno
p=Pen(1,32,32);p.po([(16,0),(24,20),(29,32),(3,32),(9,18)],'#7a5aa8');p.po([(16,0),(16,32),(3,32),(9,18)],'#b89ae0');p.po([(5,18),(9,32),(0,32)],'#6a4a98');p.po([(27,20),(32,32),(23,32)],'#5a3a88');p.re(12,22,5,1,'#e8d8ff');q=new(36,34);q.paste(p.im,(2,2));outline(q,'#e8f8d0').save(SP+'spike8.png')
s=Image.open(SP+'saw6.png').convert('RGBA');a=np.array(s);a[...,:3]=a[...,[2,0,2]]//1;Image.fromarray(a).save(SP+'saw8.png')
BLK.append(('#3a3a5a','#b8f03c','brick','#24243e'));block(8).save(SP+'block8.png')
GR.append(('#3a3658','#1e1c34','#b8f03c','cobble'));ground(8).save(SP+'ground8.png')
# fondali
G=250;sky=grad(['#05060f','#0e1230','#1c2450','#2a3a5e']);d=ImageDraw.Draw(sky)
for _ in range(46):x,y=random.randrange(W),random.randrange(300);d.polygon([(x,y),(x+14,y),(x+7,y+random.randrange(12,46))],fill=mix('#0e1230','#24305a',random.random()))
def web(d,x,y,r,sx,sy,c):
    for k in range(5):a=k/4*math.pi/2;d.line([(x,y),(x+sx*math.cos(a)*r,y+sy*math.sin(a)*r)],fill=hx(c))
    for q in(.3,.55,.8,1):
        P=[(x+sx*math.cos(k/4*math.pi/2)*r*q,y+sy*math.sin(k/4*math.pi/2)*r*q) for k in range(5)];d.line(P,fill=hx(c))
out=[]
for f in(0,1):
    random.seed(5);im=new(W,G);aqueduct(ImageDraw.Draw(im),G,190,'#26305a');l=new(W,G);aqueduct(ImageDraw.Draw(l),G,96,'#303a68');im.alpha_composite(l);d=ImageDraw.Draw(im)
    for x in range(20,W,80):c='#ffd25a' if (x//80+f)%2 else '#ff9a3c';d.rectangle([x-1,120,x+1,130],fill=hx('#14162a'));d.ellipse([x-5,108,x+5,122],fill=hx(c));d.ellipse([x-2,111,x+2,118],fill=hx('#fff6c0'))
    out.append(im)
m=new(W,G);d=ImageDraw.Draw(m)
for x in(30,190,350,510):
    c='#1a1c38';d.rectangle([x,0,x+34,G],fill=hx(c));d.rectangle([x-6,G-12,x+40,G],fill=hx('#2a2e54'));d.rectangle([x-6,30,x+40,42],fill=hx('#2a2e54'))
    for q in range(x+4,x+34,7):d.line([(q,42),(q,G-12)],fill=hx('#252950'))
    web(d,x+35,43,46,1,1,'#8a94c8');web(d,x-1,43,30,-1,1,'#6a74a8')
for x in(110,430):d.line([(x,0),(x,86)],fill=hx('#8a94c8'));d.ellipse([x-9,84,x+9,102],fill=hx('#0c0e20'));d.ellipse([x-5,96,x+5,106],fill=hx('#0c0e20'));[d.line([(x,93),(x+s*16,82+k*8),(x+s*20,92+k*8)],fill=hx('#0c0e20'),width=2) for s in(-1,1) for k in range(4)];d.rectangle([x-3,100,x-2,101],fill=hx('#b8f03c'));d.rectangle([x+2,100,x+3,101],fill=hx('#b8f03c'))
sky.convert('RGB').save(BG+'8_sky.png');out[0].save(BG+'8_far.png');out[1].save(BG+'8_far2.png');m.save(BG+'8_mid.png')
