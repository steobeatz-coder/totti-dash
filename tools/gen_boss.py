"""Musica della boss fight 'Er Topo Laziale': orchestra + metal, 150 bpm, 46 battute. Sintesi pura."""
from gen_audio import *
from scipy.signal import fftconvolve,butter,sosfilt
R=np.random.default_rng(4);B=60/150;BAR=4*B;NB=46;N=int(NB*BAR*SR);TOT=N+int(1.5*SR)
def bus():return np.zeros((TOT+SR*4,2),np.float32)
gt,orc,cho,dr,low=bus(),bus(),bus(),bus(),bus()
def add(b,y,t,g=1.,p=0.):
    if y.ndim==1:y=np.stack([y*(1-p),y*(1+p)],1)
    i=int(round(t*SR));n=min(len(y),len(b)-i)
    if n>0:b[i:i+n]+=(y[:n]*g).astype(np.float32)
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,min(hi,20000)],'band',fs=SR,output='sos'),x)
C={}
def memo(f):
    def w(*a):
        k=(f.__name__,)+a
        if k not in C:C[k]=f(*a)
        return C[k]
    return w
def saws(f,n,det,vib=0,vr=5.3,ph=0):
    t=T(n);y=np.zeros(n)
    for i,d in enumerate(det):
        fr=f*(1+d)*(1+vib*np.sin(2*np.pi*(vr+.3*i)*t+i*1.7+ph)*np.clip(t*4,0,1));q=(np.cumsum(fr)/SR+i*.37)%1;dt=f/SR
        s=2*q-1;m=q<dt;s[m]-=(2*q[m]/dt-(q[m]/dt)**2-1);m=q>1-dt;z=(q[m]-1)/dt;s[m]-=(z*z+2*z+1);y+=s
    return y/len(det)**.5
@memo
def guitar(m,d,mute):                     # accordo di quinta distorto, doppiato a destra e sinistra
    n=int(d*SR);o=[]
    for s in(-1,1):
        f=mtof(m);x=saws(f,n,(.0015*s,-.001))+.8*saws(f*1.4983,n,(.001*s,))+.6*saws(f*2,n,(-.0012*s,))
        x=hp(x,110)*np.exp(-T(n)*(13 if mute else .8));x=np.tanh(x*7);x=bp(x,95,4300);x+=.5*bp(x,1500,3000);o.append(x*env(n,.002,.02,1,.02)*(.55))
    return np.stack(o,1)
@memo
def brass(m,d):
    n=int(d*SR);t=T(n);o=[]
    for s in(0,1):
        x=saws(mtof(m),n,(-.004,.0,.0035,.006*(s-.5)),.0025,5.1,s*2);br=np.clip(t/.05,0,1)*(.55+.45*np.exp(-t*3));x=lp(x,1000)*(1-br*.7)+lp(x,5200)*br*.8;o.append(np.tanh(x*1.2)*env(n,.025,.1,.85,.07)*.6)
    return np.stack(o,1)
@memo
def strings(m,d,sp):
    n=int(d*SR);o=[]
    for s in(0,1):
        x=lp(saws(mtof(m),n,(-.009,-.004,.001,.005,.01) if s else (-.01,-.003,.002,.006,.008),.003,5.6,s*3),6200);x=hp(x,160);o.append(x*(env(n,.006,.09,.35,.04) if sp else env(n,.09,.1,.9,.15))*.5)
    return np.stack(o,1)
@memo
def choir(m,d,vow,att):
    n=int(d*SR);F={'a':((730,1.),(1150,.6),(2700,.25)),'o':((450,1.),(800,.5),(2500,.12))}[vow];o=[]
    for s in(0,1):
        x=saws(mtof(m),n,(-.007,-.002,.003,.008),.006,4.8+s*.5,s*2.2)+.05*R.standard_normal(n);y=.18*lp(x,500)
        for f,g in F:y=y+g*bp(x,f*.86,f*1.16,1)
        o.append(y*env(n,att,.1,.9,.16)*1.1)
    return np.stack(o,1)
@memo
def sub(m,d):
    n=int(d*SR);f=mtof(m);return np.tanh((np.sin(2*np.pi*f*T(n))+.5*lp(osc('saw',f,n),700))*1.3)*env(n,.004,.1,.85,.03)*.6
def taiko(f,d=.8):
    n=int(d*SR);t=T(n);return np.tanh(2*np.sin(2*np.pi*np.cumsum(f+80*np.exp(-t*32))/SR)*np.exp(-t*5.5))+.35*lp(R.standard_normal(n),2600)*np.exp(-t*32)
def boomy(d=3.):
    n=int(d*SR);t=T(n);return np.tanh(2.4*np.sin(2*np.pi*np.cumsum(36+130*np.exp(-t*15))/SR)*np.exp(-t*1.7))+.35*lp(R.standard_normal(n),1500)*np.exp(-t*6)
n=int(.24*SR);t_=T(n);KM=np.tanh(3*np.sin(2*np.pi*np.cumsum(52+190*np.exp(-t_*42))/SR)*np.exp(-t_*13))+.25*hp(R.standard_normal(n),3000)*np.exp(-t_*220)
n=int(.4*SR);t_=T(n);SN=bp(R.standard_normal(n),900,9000)*np.exp(-t_*14)*.8+np.sin(2*np.pi*(185*t_+2*(1-np.exp(-t_*50))))*np.exp(-t_*19)*.9+.3*lp(R.standard_normal(n),2500)*np.exp(-t_*8)
n=int(3*SR);CY=hp(R.standard_normal(n),3800)*np.exp(-T(n)*1.7)*.4
def rcy(d):n=int(d*SR);u=T(n)/d;return hp(R.standard_normal(n),3000)*u**3*.5
def riser(d,a,b):n=int(d*SR);u=T(n)/d;return np.sin(2*np.pi*np.cumsum(a*(b/a)**u)/SR)*u**1.6*.3+hp(R.standard_normal(n),700)*u**3*.35
TA=[taiko(f) for f in(52,64,82,104)];HT=D['h'];BO=boomy()
A=[(74,1.5),(77,.5),(76,1),(74,.5),(72,.5),(74,1),(70,1),(69,1),(72,1),(74,1.5),(77,.5),(81,1),(79,.5),(77,.5),(79,1),(77,.5),(76,.5),(74,2),(74,1),(77,1),(81,1),(82,1),(81,1.5),(79,.5),(77,1),(76,1),(79,1),(82,.5),(81,.5),(79,1),(77,1),(76,1),(77,.5),(79,.5),(81,2)]
Bt=[(77,2),(74,1),(77,1),(76,1.5),(79,.5),(84,2),(81,3),(79,.5),(77,.5),(81,1),(77,1),(74,2),(82,2),(81,1),(79,1),(79,1.5),(81,.5),(84,1),(79,1),(81,2),(85,2),(81,1),(79,.5),(77,.5),(76,1),(73,1)]
CH=dict(i=(50,53,57),VI=(46,50,53),III=(53,57,60),VII=(48,52,55),iv=(55,58,62),V=(45,49,52),I=(50,54,57),IV=(55,59,62))
PA=['i','VI','III','VII','i','III','iv','V'];PB=['VI','VII','i','i','VI','VII','V','V']
def tune(th,bar,tr=0,vs=(('b',0,1.),),stop=99):
    t=0
    for m,l in th:
        if t>=stop*4-1e-6:break
        for v,o,g in vs:
            y={'b':lambda:brass(m+o+tr,l*B*.97),'c':lambda:choir(m+o+tr,l*B*1.02,'a',.05),'s':lambda:strings(m+o+tr,l*B*1.02,0),'g':lambda:guitar(m+o+tr,l*B*.98,0)}[v]()
            add({'c':cho,'g':gt}.get(v,orc),y,(bar*4+t)*B,g)
        t+=l
def ost(c,bar,g,tr=0,hi=12,pat=(0,1,2,1,3,1,2,1,0,1,2,1,3,2,1,2)):      # archi in sedicesimi
    q=[*CH[c],CH[c][0]+12]
    for s in range(16):add(orc,strings(q[pat[s]]+hi+tr,B/4*.95,1),(bar*4+s/4)*B,g*(1.35 if s%4==0 else .9))
def chords(c,bar,g,tr=0,v='a',l=4.):
    for j,m in enumerate(CH[c]):
        add(cho,choir(m+12+tr,l*B,v,.09),bar*BAR,g,(-.3,.3,0)[j]);add(orc,brass(m+tr,l*B*.98),bar*BAR,g*.55,(.25,-.25,0)[j])
def root(c):
    r=CH[c][0]-12
    return r if r<43 else r-12
GAL=[0,2,3,4,6,7,8,10,11,12,14,15]
def metal(c,bar,g,tr=0,mode='gal'):
    r=root(c)+tr
    if mode=='gal':
        for s in GAL:add(gt,guitar(r,B/4*(1.9 if s%4==0 else .95),1),(bar*4+s/4)*B,g*(1.1 if s%4==0 else .85));add(low,sub(r-12 if r>=40 else r,B/4*.9),(bar*4+s/4)*B,.5)
    elif mode=='open':
        for s,l in((0,1.5),(1.5,1.5),(3,1)):add(gt,guitar(r,l*B*.98,0),(bar*4+s)*B,g*.9);add(low,sub(r-12 if r>=40 else r,l*B*.95),(bar*4+s)*B,.55)
RIFF=[0,0,None,0,0,None,1,None,0,0,None,0,6,None,5,None]
def riff(bar,g,tr=0):
    for s,x in enumerate(RIFF):
        if x is not None:
            L=B/4*(.95 if x==0 else 1.9);add(gt,guitar(38+x+tr,L,1 if x==0 else 0),(bar*4+s/4)*B,g);add(low,sub(26+x+tr+12*(tr<0),L),(bar*4+s/4)*B,.55);add(orc,brass(50+x+tr,L),(bar*4+s/4)*B,.16 if x else .08)
def drums(bar,mode,fill=0):
    p=bar*BAR
    if mode=='war':
        for s,k in((0,0),(3,2),(4,1),(6,0),(8,0),(10,2),(11,2),(12,1),(14,3),(15,3)):add(dr,TA[k],p+s*B/4,.55,(0,-.25,.25,.4)[k])
    if mode in('rock','dbl'):
        ks=(0,4,8,12,3,7,11,15) if mode=='rock' else range(16)
        for s in ks:add(dr,KM,p+s*B/4,.8 if s%4==0 else .5)
        for s in(4,12):add(dr,SN,p+s*B/4,.62)
        for s in(0,3,6,8,11,14):add(dr,TA[(0,2,3)[s%3]],p+s*B/4,.32,.3 if s%2 else -.3)
        for s in range(0,16,2):add(dr,HT,p+s*B/4,.3,.25)
    if mode=='half':
        for s in(0,3,4,6,9,11,14):add(dr,KM,p+s*B/4,.8)
        add(dr,SN,p+8*B/4,.85);add(dr,TA[0],p+8*B/4,.6)
        for s in range(0,16,4):add(dr,D['o'],p+s*B/4,.4,.25)
    if fill:
        for s in range(16-fill,16):add(dr,SN,p+s*B/4,.22+.4*(s-16+fill)/fill,-.15);add(dr,TA[(s//2)%4],p+s*B/4,.4,.3)
def hit(b,g=1.,cy=.55):add(dr,BO,b*BAR,.8*g);add(dr,CY,b*BAR,cy*g)
def swell(b,d=1.2):add(dr,rcy(d),b*BAR-d,.7)
# 0-1 buio: er topo si sveglia
hit(0)
for m in(26,38):add(orc,brass(m,BAR*1.9),0,.32)
for j,m in enumerate((50,57,62)):add(cho,choir(m,BAR*1.95,'o',.3),0,.34,(-.3,.3,0)[j])
for b,m in((1,50),(1.25,51),(1.5,50),(1.75,56)):add(orc,brass(m,B*.95),b*BAR,.3);add(orc,brass(m-12,B*.95),b*BAR,.35);add(dr,TA[0],b*BAR,.8)
drums(1,'',8);add(dr,riser(BAR,60,900),BAR,.6)
# 2-9 tema A
for k in range(8):
    b=2+k;c=PA[k];metal(c,b,.24);ost(c,b,.17);chords(c,b,.13);drums(b,'rock',4 if k==3 else 8 if k==7 else 0)
hit(2);hit(6,.6);tune(A,2,0,(('b',0,.36),('b',-12,.26),('s',0,.2)))
# 10-17 tema B col coro
for k in range(8):
    b=10+k;c=PB[k];metal(c,b,.24,0,'gal' if k%4<2 else 'open');ost(c,b,.16);chords(c,b,.17);drums(b,'rock' if k<4 else 'dbl',4 if k==3 else 8 if k==7 else 0)
swell(10);hit(10);hit(14,.6);tune(Bt,10,0,(('c',0,.42),('b',-12,.34),('s',12,.13)))
# 18-20 corda: respiro
for k,c in enumerate(('i','VI','iv')):ost(c,18+k,.24);chords(c,18+k,.22,0,'o');drums(18+k,'war',8 if k==2 else 0);add(low,sub(root(c)-12 if root(c)>=40 else root(c),BAR*.95),(18+k)*BAR,.4)
swell(18);hit(18,.7);tune([(69,2),(74,1),(76,1),(77,2),(74,2),(79,2),(82,1),(81,1)],18,0,(('s',12,.26),('c',0,.26)))
# 21 volo
ost('V',21,.24,0,12,(0,1,2,3,0,1,2,3,1,2,3,2,1,2,3,3));chords('V',21,.26);drums(21,'war',16);add(dr,riser(BAR,80,1200),21*BAR,.6);tune([(81,1),(82,.5),(81,.5),(79,1),(85,1)],21,0,(('b',0,.32),('s',12,.2)))
# 22-26 tema A piu' grande
for k,c in enumerate(('i','VI','III','VII','V')):b=22+k;metal(c,b,.25);ost(c,b,.17);chords(c,b,.18);drums(b,'dbl',8 if k==4 else 0)
hit(22);tune(A,22,0,(('b',0,.34),('c',0,.3),('g',-12,.13),('s',12,.14)),4);tune([(76,1),(77,.5),(79,.5),(81,1),(85,1)],26,0,(('b',0,.36),('c',0,.32)))
# 27 silenzio: solo il cuore e la voce bassa del topo
hit(27,1.1,.3)
for q in(1,1.35,2,2.35,3,3.35):add(dr,TA[0],27*BAR+q*B,.7 if q%1==0 else .45)
for m in(38,39,44):add(cho,choir(m+12,BAR,'o',.2),27*BAR,.22)
swell(28,1.4)
# 28-33 tempo dimezzato, riff del topo e coro a colpi
for k in range(6):
    b=28+k;riff(b,.27);drums(b,'half',8 if k in(3,5) else 0)
    up=(0,0,1,1,3,4)[k]
    for s,l in((0,1),(1.5,.5),(2,1.),(3.5,.5)):
        for j,m in enumerate((62+up,65+up,69+up)):add(cho,choir(m,l*B*.9,'a',.02),(b*4+s)*B,.33 if s in(0,2) else .22,(-.3,.3,0)[j])
    if k>1:ost('i',b,.14,up,24)
hit(28,1.2);hit(32,.7);add(dr,riser(BAR*2,60,1500),32*BAR,.7)
# 34-41 gran finale, un tono sopra
for k in range(8):
    b=34+k;c=PA[k];metal(c,b,.25,2);ost(c,b,.18,2,12);ost(c,b,.09,2,24,(3,2,1,2)*4);chords(c,b,.2,2);drums(b,'dbl',4 if k==3 else 16 if k==7 else 0)
hit(34,1.2,.8);hit(38,.8);tune(A,34,2,(('b',0,.38),('b',-12,.26),('c',0,.34),('c',12,.12),('s',12,.15)))
# 42-45 er topo e' finito: Mi maggiore, trionfo
for b,c in((42,'I'),(42.5,'IV'),(43,'I')):
    l=2. if b<43 else 8.;hit(b,1.2 if b!=42.5 else .7,.8)
    for j,m in enumerate(CH[c]):
        m+=2;p=(-.3,.3,0)[j];add(cho,choir(m+12,l*B,'a',.04),b*BAR,.34,p);add(orc,brass(m,l*B),b*BAR,.28,p);add(orc,strings(m+24,l*B,0),b*BAR,.14,-p)
    add(gt,guitar(root(c)+2,l*B,0),b*BAR,.24);add(low,sub(root(c)+2-(12 if root(c)>=38 else 0),l*B),b*BAR,.5)
tune([(76,1),(78,1),(83,1),(80,1),(83,1.5),(80,.5),(83,.5),(85,.5),(88,1),(88,5)],42,0,(('b',0,.36),('b',-12,.26),('s',12,.14),('c',0,.2)))
for s in(0,1,2,3,3.5):add(dr,TA[0],43*BAR+s*B,.6);add(dr,SN,43*BAR+s*B,.35)
drums(44,'',0);[add(dr,SN,44*BAR+B*s/8,.12+.02*s) for s in range(16)];hit(44.5,1.1,.9)
# missaggio
n=int(2.2*SR);ir=R.standard_normal((n,2))*np.exp(-T(n)*2.9)[:,None];ir[:int(.012*SR)]=0;ir=np.stack([hp(lp(ir[:,j],5500),220) for j in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
def wet(x,k):return x+k*np.stack([fftconvolve(x[:,j],ir[:,j])[:len(x)] for j in(0,1)],1)
# la cassa si fa spazio
t=np.arange(len(dr))/SR;duck=(1-.28*np.exp(-(t%B)/B*7))[:,None]
mel=(wet(orc,.42)*1.25+wet(cho,.6)*1.1+wet(gt,.08)*1.25)*duck;perc=wet(dr,.2)*.42;M=mel+low*.42*duck+perc
def mid(x):return float(np.sqrt((bp(x[:N].mean(1),300,4000)**2).mean()))
M=M[:TOT];M=np.stack([hp(M[:,j],28) for j in(0,1)],1);M[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]**1.5
if __name__=='__main__':
    for nm,x in(('chitarre',gt),('orchestra',orc),('coro',cho),('batteria',dr),('basso',low)):print(nm,round(float(np.sqrt((x**2).mean())),3))
    # compressore lento + limitatore
    e=np.sqrt(np.convolve((M**2).mean(1),np.ones(8820)/8820,'same')+1e-6);g=np.minimum(1,(.2/e)**.35);M=M*g[:,None]
    print('medi: melodia/percussioni',round(mid(mel)/mid(perc),2))
    # il volume segue la storia del livello
    A_=[(0,.62),(1.9,.8),(2,.86),(9.9,.88),(10,.97),(17.9,.97),(18,.62),(20.9,.75),(21,.72),(21.9,.95),(22,1.),(26.9,1.),(27,.5),(27.9,.6),(28,.95),(33.5,.95),(33.95,.8),(34,1.08),(46,1.08)]
    M*=np.interp(np.arange(len(M))/SR/BAR,[a for a,_ in A_],[g for _,g in A_])[:,None]
    M*=.27/np.sqrt((M**2).mean());M=np.tanh(M*1.25)/1.12;M/=max(1,np.abs(M).max()/.94)
    save(M,f'{OUT}/music/l10.ogg','5');print('durata',round(len(M)/SR,2),'rms per battuta',[round(float(np.sqrt((M[int(b*BAR*SR):int((b+1)*BAR*SR)]**2).mean())),2) for b in range(NB)])
