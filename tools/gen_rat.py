"""Livello ER TOPO LAZIALE: topo gigante, topini, formaggio, tombini e fogne."""
from gen_art import *
random.seed(9)
F,FD,FL='#7d7682','#5a5462','#a39cab';PK,PKD='#f0a0a8','#c8707c';SK,WH='#7cc4f0','#f4f8ff'
def rat(m):
    p=Pen(1,176,168);d=p.d
    # coda
    P0=[(128,150),(150,146),(164,128),(158,106),(166,86)]
    for a,b in zip(P0,P0[1:]):p.li(a,b,8,PKD);p.li((a[0],a[1]-1),(b[0]-1,b[1]-1),4,PK)
    # corpo
    p.el(100,112,44,48,FD);p.el(94,112,42,47,F);p.el(80,120,28,36,'#d8cfd0');p.el(84,124,22,30,'#e8e0e0')
    for x in(66,112):p.el(x,158,20,8,PKD);p.el(x-3,157,18,6,PK);[p.el(x-18+i*8,160,4,4,PK) for i in range(3)]
    # sciarpa biancoceleste
    p.po([(58,78),(128,72),(132,90),(62,98)],SK)
    for i in range(4):x=62+i*18;p.po([(x,78-i*1.6),(x+9,77-i*1.6),(x+11,96-i*1.8),(x+2,97-i*1.8)],WH)
    p.po([(106,86),(124,84),(134,130),(114,134)],SK);p.po([(109,98),(126,96),(128,106),(111,108)],WH);p.po([(113,118),(131,116),(132,124),(114,126)],WH)
    for i in range(4):p.re(115+i*5,132,2,7,WH)
    # orecchie
    for x,y in((58,22),(112,18)):p.el(x,y,19,19,FD);p.el(x,y,17,17,F);p.el(x-1,y+2,11,12,PK)
    # testa e muso
    p.el(82,50,36,31,F);p.el(56,62,28,19,F);p.el(50,66,24,14,FL);p.el(80,36,26,12,FL)
    p.el(29,60,8,7,PKD);p.el(28,58,6,5,PK);p.el(26,56,2,1.5,'#fff')
    for a,b in(((44,66),(8,56)),((44,70),(6,72)),((46,74),(12,88))):p.li(a,b,1,'#e8e4f0')
    k='#1a0c14'
    # occhi
    for x,r in((64,10),(92,11)):
        p.el(x,44,r+2,r+3,k);p.el(x,44,r,r+1,'#fff7c0')
        if m==1:p.li((x-6,38),(x+6,50),3,k);p.li((x+6,38),(x-6,50),3,k)
        else:p.el(x-3,46,4.5,6,'#e01e2e');p.el(x-4,46,2,3.4,k)
    p.po([(50,30),(76,38),(76,44),(50,37)],k);p.po([(108,26),(80,38),(80,44),(108,34)],k)
    # bocca e dentoni
    if m==2:p.el(52,84,20,14,k);p.el(52,89,13,7,'#e0506a');p.po([(42,72),(60,72),(58,84),(44,84)],'#fff3c0');p.re(50.5,72,1,11,'#b8a060')
    elif m==1:p.el(52,82,9,8,k);p.po([(46,74),(58,74),(57,81),(47,81)],'#fff3c0')
    else:p.li((34,76),(74,80),3,k);p.po([(44,76),(61,77),(59,91),(46,90)],'#fff3c0');p.re(52,77,1,12,'#b8a060')
    # braccia: una minaccia, una col formaggio
    ay=96 if m!=2 else 74
    p.li((118,104),(146,ay+4),15,FD);p.el(148,ay,10,10,PK);[p.li((148,ay),(154+i*4-6,ay-14+i*3),4,PK) for i in range(3)]
    p.li((72,106),(40,118),14,F);p.el(38,118,9,9,PK);p.po([(12,112),(40,100),(42,122),(14,126)],'#ffcf3c');p.po([(12,112),(40,100),(40,104),(12,116)],'#fff0a0');p.el(24,117,3,3,'#d99a1c');p.el(34,111,2.4,2.4,'#d99a1c')
    # cicatrice e cerotto
    p.li((98,56),(110,66),1.6,FD);p.li((101,64),(107,57),1.4,FD);return outline(p.im,w=2)
for i in range(3):rat(i).save(SP+f'rat{i}.png')
fs=[]
for f in(0,1):   # topino che corre
    p=Pen(1,44,32);p.li((32,20),(42,12+f*5),2.5,PK);p.el(24,19,13,8,FD);p.el(23,18,12,7,F);p.el(12,18,8,6,F);p.el(17,10,5,5,FD);p.el(17,10,3,3,PK);p.el(5,19,2.4,2,PK);p.el(11,16,2.2,2.4,'#fff7c0');p.el(10,16,1.2,1.6,'#e01e2e');p.re(15,21,14,3,SK);p.re(18,21,3,3,WH);p.re(25,21,3,3,WH)
    for x in((14,30) if f else (18,27)):p.re(x,25,4,4,PKD)
    fs.append(outline(p.im))
sheet_=Image.new('RGBA',(88,32));[sheet_.paste(x,(i*44,0)) for i,x in enumerate(fs)];sheet_.save(SP+'minirat.png')
p=Pen(1,34,34);p.el(17,17,16,16,'#d99a1c');p.el(16,16,14.5,14.5,'#ffcf3c');[p.el(x,y,r,r,'#d99a1c') for x,y,r in((10,11,3),(21,9,2.4),(23,20,3.4),(12,22,2.6),(17,16,1.8))];p.el(9,7,3,1.6,'#fff6c0');outline(p.im).save(SP+'cheese.png')
# spina: bottiglia rotta nella melma; lama: tombino; blocco: tubo; terreno
p=Pen(1,32,32);p.po([(8,32),(10,14),(13,2),(16,12),(18,5),(21,13),(24,8),(25,32)],'#3fae5a');p.po([(8,32),(10,14),(13,2),(14,32)],'#a8f0b0');p.po([(2,32),(6,24),(27,24),(31,32)],'#7ad83a');p.el(6,27,3,2,'#d8ff9a');q=new(36,34);q.paste(p.im,(2,2));outline(q,'#f4ffd8').save(SP+'spike9.png')
p=Pen(1,48,48);[p.po([(24+math.cos(a-.2)*17,24+math.sin(a-.2)*17),(24+math.cos(a)*23.5,24+math.sin(a)*23.5),(24+math.cos(a+.2)*17,24+math.sin(a+.2)*17)],'#c8d0dc') for a in [i/8*6.283 for i in range(8)]];p.el(24,24,18,18,'#5a5f70');p.el(24,24,15,15,'#8a90a4')
for i in range(-12,13,6):p.re(24+i-1,24-int((196-i*i)**.5),2.5,2*int((196-i*i)**.5),'#5a5f70')
p.re(14,19,20,10,'#5a5f70');f=ImageFont.truetype(B+'/fonts/title.ttf',8);p.d.fontmode='1';p.d.text((17,21),'SQ',font=f,fill=hx('#e8ecf4'));outline(p.im).save(SP+'saw9.png')

def put_block():
    global BLK
    while len(BLK)<10:BLK.append(BLK[-1])
    BLK[9]=('#2f5a46','#8ae04a','brick','#1f3e32');block(9).save(SP+'block9.png')
    while len(GR)<10:GR.append(GR[-1])
    GR[9]=('#4a5a4e','#26322c','#8ae04a','stone');ground(9).save(SP+'ground9.png')
put_block()
# fondali: galleria di mattoni, tubi, cascata di melma, topini negli archi
G=250
def bricks(im,x0,y0,x1,y1,a,b,s=1):
    d=ImageDraw.Draw(im)
    for y in range(y0,y1,8):
        for x in range(x0-(8 if (y//8)%2 else 0),x1,16):d.rectangle([max(x0,x),y,min(x1,x+14),min(y1,y+6)],fill=mix(a,b,random.random()))
sky=Image.new('RGBA',(W,H),hx('#0c1412'));bricks(sky,0,0,W,H,'#14211d','#1c2e28');d=ImageDraw.Draw(sky)
for x in range(0,W,160):d.ellipse([x+30,40,x+130,190],fill=hx('#070c0b'));d.arc([x+26,36,x+134,194],0,360,fill=hx('#2a4038'),width=5)
fr2=[]
for f in(0,1):
    random.seed(4);im=new(W,G);d=ImageDraw.Draw(im)
    for x in range(0,W,128):
        bricks(im,x,40,x+34,G,'#2a4038','#22352f');d.rectangle([x-4,34,x+38,44],fill=hx('#3a5448'))
        d.arc([x+30,30,x+132,150],180,360,fill=hx('#3a5448'),width=12)
        for ex in(x+66,x+92):
            if ((x//128)+f)%2:d.ellipse([ex,150,ex+5,155],fill=hx('#ff4a3a'));d.ellipse([ex+9,150,ex+14,155],fill=hx('#ff4a3a'))
    d.rectangle([0,18,W,30],fill=hx('#4a6a5a'));d.rectangle([0,20,W,22],fill=hx('#7a9a86'))
    for x in range(60,W,150):d.rectangle([x,14,x+10,34],fill=hx('#5a7a68'))
    fr2.append(im)
m=new(W,G);d=ImageDraw.Draw(m)
for x in(90,420):   # tubo che versa melma
    d.rectangle([x-30,70,x+34,104],fill=hx('#5a6a72'));d.rectangle([x-30,74,x+34,79],fill=hx('#8a9aa4'));d.rectangle([x+28,64,x+42,110],fill=hx('#6a7a84'));d.rectangle([x+30,66,x+33,108],fill=hx('#9aaab4'))
    d.polygon([(x+38,84),(x+56,92),(x+62,G),(x+34,G)],fill=hx('#5ab02a'));d.polygon([(x+42,90),(x+50,96),(x+52,G),(x+42,G)],fill=hx('#a8f05a'))
for x in(230,560):  # cartello
    d.rectangle([x+20,G-30,x+24,G],fill=hx('#4a3a2a'));d.rectangle([x-14,G-58,x+58,G-28],fill=hx('#7cc4f0'));d.rectangle([x-11,G-55,x+55,G-31],fill=hx('#f4f8ff'));d.fontmode='1';d.text((x-6,G-50),'TANA DER',font=ImageFont.truetype(B+'/fonts/title.ttf',8),fill=hx('#2a5a8a'));d.text((x+6,G-41),'TOPO',font=ImageFont.truetype(B+'/fonts/title.ttf',8),fill=hx('#2a5a8a'))
sky.convert('RGB').save(BG+'9_sky.png');fr2[0].save(BG+'9_far.png');fr2[1].save(BG+'9_far2.png');m.save(BG+'9_mid.png')
# maglia derattizzatore
sk=dict(id='derat',shirt='#3f6b3a',trim='#e8f03c',shorts='#2a3a2a',socks='#3f6b3a',acc='visor',hair='#6b3f1d');sheet(frames(sk)).save(SP+'totti_derat.png');sheet(big(sk)).save(SP+'big_derat.png')
