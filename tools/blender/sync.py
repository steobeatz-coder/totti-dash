"""Copia i render finiti dentro il progetto Godot, con miniature dei livelli e ritratti delle skin"""
import os
ROOT=os.path.dirname(os.path.abspath(__file__))+'/';PROJ=os.path.abspath(ROOT+'../..')+'/'
import os,glob,shutil,sys
from PIL import Image,ImageFilter,ImageDraw
import numpy as np
F=ROOT+'out/';A=PROJ+'assets/';SP=A+'sprites/';BG=A+'bg/'
SK='capitano cubo pixel gladiatore robot fantasma vulcano imperatore oro spaziale ragno suppli skater'.split()
def cp(a,b):
    if os.path.exists(b) and os.path.getmtime(a)<=os.path.getmtime(b) and os.path.getsize(a)==os.path.getsize(b):return 0
    shutil.copy2(a,b);return 1
if 'clean' in sys.argv:
    q=__import__('tempfile').mkdtemp(prefix='vecchi_')
    for d in(SP,BG):
        for f in glob.glob(d+'*'):shutil.move(f,os.path.join(q,os.path.basename(d[:-1])+'_'+os.path.basename(f)))
    print('vecchi in',q)
names=['ball','goldball','fireball','ball_big','orb','gorb','rollball','pad','spoon','goal','ropeend','boss0','boss1','boss2','bigrat0','bigrat1','bigrat2','fist','ratarm','segreto','parts','glow','icons','logo','ring','ringh','shadow','rays','flare','grad','beam','streak','vig']+[k+str(i) for k in('spike','saw','block','ground') for i in range(10)]+['portal_'+k for k in 'grav norm fly run fast slow dj djoff dt dtoff ball spider'.split()]+[f'{p}_{s}' for p in('totti','big') for s in SK]+[os.path.basename(f)[:-4] for f in glob.glob(F+'ui_*.png')+glob.glob(F+'mk_*.png')]
n=0;miss=[]
for k in names:
    if os.path.exists(F+k+'.png'):n+=cp(F+k+'.png',SP+k+'.png')
    else:miss.append(k)
FR={'0','4','5','menu'}
for t in [str(i) for i in range(10)]+['menu']:
    for l in ['sky','clouds','near']+(['far0','far2','mid0','mid1','mid2'] if t in FR else ['far','mid']):
        f=F+f'bg_{t}_{l}.png'
        if not os.path.exists(f):
            if l!='clouds':
                miss.append(f'bg_{t}_{l}');g=F+f'bg_{t}_{l[:-1]}.png'                # finche' non c'e' il definitivo usa la bozza
                if os.path.exists(g):n+=cp(g,BG+f'{t}_{l}.png')
            continue
        if l in('far','mid','near') and Image.open(f).width<1200:miss.append(f'bozza {t}_{l}')
        n+=cp(f,BG+f'{t}_{l}.png')
if os.path.exists(F+'planet.png'):n+=cp(F+'planet.png',BG+'planet.png')
for k in('icon','icon_512','icon_1024','icon_bg','icon_fg'):
    if os.path.exists(F+k+'.png'):n+=cp(F+k+'.png',A+k+'.png')
# ritratti
o=Image.new('RGBA',(1024,1024))
for i,s in enumerate(SK):
    if os.path.exists(F+f'big_{s}.png'):o.paste(Image.open(F+f'big_{s}.png').convert('RGBA').crop((0,0,512,512)).resize((256,256),Image.LANCZOS),(i%4*256,i//4*256))
o.save(SP+'cards.png')
# miniature 640x288 (scala 2.2 px per unita')
K=2.2
def layer(im,f,y0,h,x0,blur=0,br=1.):
    if not os.path.exists(f):return
    l=Image.open(f).convert('RGBA');w=int(960*K);l=l.resize((w,int(h*K)),Image.LANCZOS)
    if blur:l=l.filter(ImageFilter.GaussianBlur(blur))
    if br!=1:a=l.split()[3];l=l.convert('RGB').point(lambda v:int(v*br)).convert('RGBA');l.putalpha(a)
    x=-int(x0*K)%w-w
    while x<im.width:im.paste(l,(x,int(y0*K)),l);x+=w
for t in range(10):
    im=Image.open(F+f'bg_{t}_sky.png').convert('RGB').resize((640,360),Image.LANCZOS).crop((0,40,640,328));g=112.
    if os.path.exists(F+f'bg_{t}_clouds.png'):layer(im,F+f'bg_{t}_clouds.png',-28,140,120)
    e='0' if str(t) in FR else ''
    if t==7:p=Image.open(F+'planet.png').convert('RGBA');p=p.resize((250,int(250*p.height/p.width)));im.paste(p,(360,6),p)
    for l,x,b,q in(('far'+e,60,.6,.95),('mid'+e,150,.4,.92)):
        f=BG+f'{t}_{l}.png';layer(im,f,g+6-270+28,270,x,b,q)
    layer(im,BG+f'{t}_near.png',g+6-110+34,110,40,.4,.75)
    gr=Image.open(F+f'ground{t}.png').convert('RGBA');gr=gr.resize((int(256*K),int(128*K)),Image.LANCZOS)
    for x in(0,int(256*K)):im.paste(gr,(x,int((g-8)*K)),gr)
    def s(n,x,y,w,h):q_=Image.open(F+n+'.png').convert('RGBA').resize((int(w*K),int(h*K)),Image.LANCZOS);im.paste(q_,(int(x*K),int(y*K)),q_)
    s(f'spike{t}',196,g-36,40,40);s(f'spike{t}',226,g-36,40,40);s(f'saw{t}',18,g-74,56,56)
    d=ImageDraw.Draw(im,'RGBA')
    for y in range(90):d.line((0,287-y,640,287-y),fill=(12,2,20,int(150*(1-y/90)**1.4)))
    im.save(SP+f'thumb{t}.png')
print('copiati',n,'mancano',miss)
