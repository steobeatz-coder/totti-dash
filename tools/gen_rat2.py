"""Er topo gigante: mezzo busto frontale, pugno e pelo del braccio."""
from gen_art import *
random.seed(13)
F,FD,FL,FX='#4a4252','#2c2634','#6a6076','#1a1520';PK,PKD='#b86a78','#7a3a4a';SK,WH='#6ab4e4','#dfe8f4';K='#0c070f'
def fur(p,cx,cy,rx,ry,c,n=60,l=10,a0=0,a1=6.283):
    for i in range(n):
        a=a0+(a1-a0)*i/n+random.uniform(-.04,.04);x,y=cx+math.cos(a)*rx,cy+math.sin(a)*ry;k=l*random.uniform(.6,1.2);p.po([(x-math.sin(a)*5,y+math.cos(a)*5),(x+math.sin(a)*5,y-math.cos(a)*5),(x+math.cos(a)*k,y+math.sin(a)*k)],c)
def bust(m):
    random.seed(13);p=Pen(1,360,300);d=p.d
    # spalle e petto
    fur(p,180,262,166,104,FX,90,16,math.pi,6.283);p.el(180,268,168,106,FD);p.el(180,276,150,92,F);fur(p,180,262,150,86,FD,40,10,math.pi*1.05,math.pi*1.95)
    p.el(180,300,82,70,'#7a7080');p.el(180,306,70,58,'#8f8494')
    for y in(268,282,296):p.li((140,y),(166,y+7),2.5,'#6a6072');p.li((220,y),(194,y+7),2.5,'#6a6072')
    # orecchie strappate
    for s in(-1,1):
        x=180+s*92;fur(p,x,62,44,46,FX,34,9);p.el(x,62,44,46,FD);p.el(x,64,37,39,F);p.el(x-s*3,68,27,30,PKD);p.el(x-s*5,72,18,22,PK)
    p.po([(60,20),(84,46),(70,62),(44,40)],(0,0,0,0));p.po([(300,48),(272,60),(282,82),(312,74)],(0,0,0,0))
    # testa
    fur(p,180,112,102,82,FX,80,14);p.el(180,112,102,82,FD);p.el(180,106,94,74,F);p.el(180,70,58,34,FL);p.el(180,78,60,32,F)
    p.el(180,152,66,46,FD);p.el(180,146,62,40,F)
    # cicatrici
    p.li((104,72),(128,128),3,PK);p.li((112,92),(124,86),2,PK);p.li((116,108),(130,102),2,PK)
    # bocca
    if m==0:
        d.ellipse([126,146,234,196],fill=hx(K));p.po([(126,146),(234,146),(234,168),(180,160),(126,168)],F)
        T=[(134,166,13),(150,162,16),(196,161,16),(212,165,13)]
        p.po([(164,160),(179,160),(177,192),(168,190)],'#e8dca0');p.po([(181,160),(196,160),(192,190),(183,192)],'#d8c88a')
        for x,y,h in T:p.po([(x,y),(x+12,y),(x+6,y+h)],'#e8dca0')
        for x in(140,154,196,210):p.po([(x,190),(x+10,190),(x+5,178)],'#c8b878')
    else:
        big_=m==2;y1=236 if big_ else 214
        d.ellipse([112,138,248,y1],fill=hx(K));d.ellipse([140,y1-44,220,y1-6],fill=hx('#8a2034'));d.ellipse([150,y1-40,210,y1-22],fill=hx('#b03a4e'))
        p.po([(110,138),(250,138),(246,160),(180,152),(114,160)],F)
        p.po([(160,152),(179,152),(176,198),(166,194)],'#f0e4a8');p.po([(181,152),(200,152),(194,194),(184,198)],'#dccb8c')
        for x,h in((118,22),(132,26),(146,24),(202,24),(216,26),(230,22)):p.po([(x,156),(x+13,155),(x+6,156+h)],'#f0e4a8')
        for x,h in((128,16),(143,22),(158,18),(190,18),(205,22),(220,16)):b=y1-6-abs(x+6-180)*.32;p.po([(x,b),(x+12,b),(x+6,b-h)],'#dccb8c')
        for x in(150,214):p.li((x,176),(x+2,206),2,'#a8f05a');p.el(x+2,208,3,4,'#a8f05a')
    # naso e baffi
    p.el(180,136,19,13,PKD);p.el(177,132,14,8,PK);p.el(173,129,4,2.4,'#e8b0b8');p.el(172,139,4,3,K);p.el(188,139,4,3,K)
    for s in(-1,1):
        for y,dy in((140,-16),(148,0),(156,16)):p.li((180+s*44,y),(180+s*132,y+dy),1.6,'#b8b0c4')
    # occhi incavati e luminosi
    for s in(-1,1):
        x=180+s*42;p.el(x,96,27,22,K)
        if m==1:p.li((x-15,84),(x+15,108),5,'#ff5a4a');p.li((x+15,84),(x-15,108),5,'#ff5a4a')
        else:
            p.el(x,98,20,15,'#8a1010');p.el(x,98,17,12,'#ff3a1a');p.el(x,98,12,9,'#ffb02a');p.el(x,98,3,9,K);p.el(x-6,93,3,2,'#fff6d0')
        p.po([(180+s*10,92),(180+s*74,60),(180+s*78,74),(180+s*14,104)],FX);p.po([(180+s*12,90),(180+s*72,62),(180+s*74,67),(180+s*13,97)],FL)
    # sciarpa sudicia
    y0=212 if m!=2 else 232
    for i in range(15):
        a=i/14;x=62+a*236;y=y0+math.sin(a*math.pi)*30;c=SK if i%2 else WH;p.po([(x-9,y-13),(x+9,y-13+3*math.cos(a*3.1)),(x+9,y+15),(x-9,y+15)],c);p.re(x-9,y+10,18,5,dk(c,.35))
    p.po([(232,y0+14),(262,y0+8),(272,300),(238,300)],SK);p.po([(235,y0+34),(265,y0+30),(267,y0+46),(236,y0+50)],WH);p.li((240,y0+20),(246,300),2,dk(SK,.35))
    for x,y in((90,y0+12),(150,y0+34),(216,y0+30)):p.el(x,y,5,3,'#5ab02a')
    o=outline(p.im,K,2)
    # luce verde della melma dal basso
    a=np.array(o).astype(float);h=a.shape[0];t=np.clip((np.arange(h)-170)/130,0,1)[:,None,None]*.34;a[...,:3]=a[...,:3]*(1-t)+np.array(hx('#5ab02a')[:3])*t;return Image.fromarray(a.astype('uint8'),'RGBA')
for i in range(3):bust(i).save(SP+f'bigrat{i}.png')
p=Pen(1,68,60);fur(p,34,28,25,22,FX,34,7);p.el(34,28,27,23,FD);p.el(34,25,24,19,F);p.el(32,17,15,8,FL)
for i in range(4):x=13+i*14;p.el(x,41,8.5,10,PKD);p.el(x-1,39,7,8,PK);p.el(x-2,36,3,2.4,'#d89aa4');p.po([(x-4,49),(x+4,49),(x,58)],'#e8dca0')
p.el(58,29,7,9,PKD);p.el(57,28,5.5,7,PK);outline(p.im,'#f0e8ff').save(SP+'fist.png')
p=Pen(1,40,40);fur(p,20,20,15,15,FX,26,6);p.el(20,20,16,16,FD);p.el(19,18,13,13,F);p.el(17,14,7,5,FL);p.im.save(SP+'ratarm.png')
