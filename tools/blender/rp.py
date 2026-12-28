"""rp.py <nome> [nome...]: renderizza i pezzi in out/"""
from props3d import *
FO=ROOT+'out/'
def go(n,w,h,cx,cz,ppu,f,spp=48,ol=2.4,light='s',sc=None,crop=None,front=0.,k=1.):
    t=time.time();clear();TILE[0]=light!='s';f()
    if light=='s':studio(cx,cz,k=k,sc=sc or max(w,h)/64,front=front)
    else:daylight(k)
    camera(cx,cz,w,h,ppu=ppu);p=OUT+f'_p_{os.getpid()}.png';render(p,spp);im=Image.open(p).convert('RGBA')
    if ol:im=outline(im,ol)
    im.save(FO+n+'.png');print(n,im.size,round(time.time()-t,1),flush=True);return im
def spk(t):go(f'spike{t}',40,40,0,16,4,lambda:spike(t),ol=2.6)
def sw(t):go(f'saw{t}',56,56,0,0,4,lambda:saw(t),ol=2.6,front=.8)
def blk(t):go(f'block{t}',48,48,0,24,4,lambda:block(t),ol=0,light='d',spp=40)
def grd(t):go(f'ground{t}',256,128,0,-56,4,lambda:ground(t),ol=0,light='d',spp=40)
if __name__=='__main__':
    reset()
    for a in sys.argv[1:]:
        k,v=a.split(':')
        for t in(range(10) if v=='*' else [int(q) for q in v.split(',')]):globals()[k](t)
