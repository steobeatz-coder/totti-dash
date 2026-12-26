"""Copertina per itch.io (630x500)."""
import math,random
from gen_art import *
random.seed(10)
W2,H2=315,250
im=Image.new('RGBA',(W2,H2),hx('#2a0a3a'));d=ImageDraw.Draw(im);c=(168,150)
for i in range(16):
    a=i/16*2*math.pi+.1;d.polygon([c]+[(c[0]+400*math.cos(a+q),c[1]+400*math.sin(a+q)) for q in(0,.196)],fill=hx('#451455'))
g=Image.open(SP+'glow.png').resize((300,300),0);o=Image.new('RGBA',g.size,hx('#f7b41c'));o.putalpha(g.split()[3].point(lambda v:int(v*.75)));im.alpha_composite(o,(c[0]-150,c[1]-160))
# curva in basso e prato
s=stand(['#c81e33','#f7b41c','#a3172b','#ffd257','#f4efe6'],0,'#5a1428',flags=True,roof=None).crop((40,24,40+W2,150));im.alpha_composite(s.crop((0,58,W2,126)),(0,150))
gr=Image.open(SP+'ground0.png').convert('RGBA')
for x in range(0,W2,64):im.paste(gr.crop((0,0,64,34)),(x,216))
im=im.resize((630,500),0)
# scia, protagonista, pallone
d=ImageDraw.Draw(im,'RGBA')
for k,col in enumerate(['#f7b41c','#c81e33']):
    pts=[(x,408-150*math.sin(min(1,x/300)*math.pi/2)+k*30) for x in range(-10,300,10)]
    for p,q in zip(pts,pts[1:]):d.polygon([p,q,(q[0],q[1]+30),(p[0],p[1]+30)],fill=hx(col,int(60+170*max(0,p[0])/300)))
h=fr(3,SKINS[0],legs=((1.2,-.3),(-.9,-1.7)),arms=((2.0,2.4),(-2.0,-2.6)),face='smile').resize((288,288),0);im.alpha_composite(h,(165,152))
b=outline(pad(ball(28),2),w=2);b=b.resize((b.width*2,b.height*2),0);im.alpha_composite(b,(455,235))
cn=Image.open(SP+'spike0.png');cn=cn.resize((cn.width*3,cn.height*3),0);im.alpha_composite(cn,(40,334))
l=Image.open(SP+'logo.png').convert('RGBA');im.alpha_composite(l,((630-l.width)//2,18))
im.convert('RGB').save('/home/claude/out/TottiDash2027-copertina-itch.png');im.convert('RGB').resize((315,250),Image.LANCZOS).save('/tmp/mini.png');print(l.size)
