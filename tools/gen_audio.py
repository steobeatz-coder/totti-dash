"""Genera tutte le musiche e gli effetti sonori originali (sintesi pura, nessun campione)."""
import numpy as np, json, os, subprocess, sys, wave
SR=44100; R=np.random.default_rng(10)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
def T(n): return np.arange(int(n))/SR
def mtof(m): return 440*2**((m-69)/12)
def env(n,a,d,s,r):
    n=int(n);e=np.full(n,float(s));A=max(1,int(a*SR));D=max(1,int(d*SR));Rr=max(1,int(r*SR))
    A=min(A,n);e[:A]=np.linspace(0,1,A)
    D=min(D,n-A)
    if D>0:e[A:A+D]=np.linspace(1,s,D)
    Rr=min(Rr,n);e[-Rr:]*=np.linspace(1,0,Rr);return e
def lp(x,fc):
    from scipy.signal import butter,lfilter
    b,a=butter(2,min(.95,fc/(SR/2)));return lfilter(b,a,x)
def hp(x,fc):
    from scipy.signal import butter,lfilter
    b,a=butter(2,fc/(SR/2),'high');return lfilter(b,a,x)
def osc(kind,f,n,duty=.5,det=0.):
    t=T(n);k=max(1,int(min(9000,SR/2.2)/f)); k=min(k,40)
    if kind=='sine':return np.sin(2*np.pi*f*t)
    if kind=='tri':
        return 2/np.pi*np.arcsin(np.sin(2*np.pi*f*t))
    y=np.zeros(int(n))
    for h in range(1,k+1):
        if kind=='saw':y+=np.sin(2*np.pi*f*h*t)/h*(2/np.pi)
        else:
            c=np.sin(np.pi*h*duty)/h
            if abs(c)>1e-3:y+=np.cos(2*np.pi*f*h*t)*c*(4/np.pi)*.7
    return y
cache={}
def note(voice,m,dur):
    n=int(dur*SR);key=(voice,m,n)
    if key in cache:return cache[key]
    f=mtof(m)
    if voice=='chip': y=osc('pulse',f,n,.25)*env(n,.003,.12,.45,.03)
    elif voice=='square': y=osc('pulse',f,n,.5)*env(n,.003,.2,.5,.03)
    elif voice=='super':
        y=sum(osc('saw',f*(1+d),n) for d in(-.008,-.003,.004,.009))/2.4;y=lp(y,6500)*env(n,.005,.2,.7,.05)
    elif voice=='pluck':
        y=lp(osc('saw',f,n)+.5*osc('pulse',f*2,n,.3),4200)*np.exp(-T(n)*9)*env(n,.002,.1,1,.02)
    elif voice=='bass':
        y=lp(osc('saw',f,n)+.6*osc('pulse',f,n,.5),900)*env(n,.004,.15,.7,.03)+.6*osc('sine',f,n)*env(n,.004,.1,.9,.03);y=np.tanh(y*1.5)
    elif voice=='acid':
        a=osc('saw',f,n);w=np.exp(-T(n)*11);y=np.tanh((lp(a,500)*(1-w)+lp(a,3800)*w)*2.4)*env(n,.003,.1,.8,.02)
    elif voice=='tuba':
        y=lp(osc('saw',f,n),700)*env(n,.02,.1,.7,.05)*1.4
    elif voice=='brass':
        vib=1; y=lp(osc('saw',f,n)+osc('saw',f*1.004,n),2600)*env(n,.03,.15,.75,.08)*.8
    elif voice=='pad':
        y=lp(osc('saw',f,n)+osc('saw',f*1.006,n)+osc('saw',f*.995,n),1500)*env(n,.12,.2,.8,.2)*.4
    elif voice=='choir':
        t=T(n);y=(osc('tri',f*1.002,n)+osc('sine',f*2,n)*.4+osc('tri',f*.997,n))*(1+.15*np.sin(2*np.pi*5.2*t))*env(n,.1,.2,.8,.2)*.5
    elif voice=='mando':
        y=lp(osc('saw',f,n)+.7*osc('pulse',f*1.003,n,.2),5200)*np.exp(-T(n)*13)*env(n,.001,.05,1,.01)*1.2
    cache[key]=y.astype(np.float32);return cache[key]
def kick(hard=0):
    n=int(.32*SR);t=T(n);ph=2*np.pi*(48*t+ (150 if not hard else 230)/28*(1-np.exp(-28*t)))
    y=np.sin(ph)*np.exp(-t*(9 if not hard else 6));y+=.35*np.exp(-t*400)*R.standard_normal(n)
    return np.tanh(y*(1.6+hard*3))*env(n,.0005,.1,1,.03)
def snare():
    n=int(.22*SR);t=T(n);return (hp(R.standard_normal(n),1500)*np.exp(-t*20)*.7+np.sin(2*np.pi*190*t)*np.exp(-t*28)*.7)
def clap():
    n=int(.25*SR);t=T(n);e=sum((t>=o)*np.exp(-np.maximum(0,t-o)*(90 if o<.02 else 18)) for o in(0,.009,.018,.027));return lp(hp(R.standard_normal(n),900),7000)*e*.55
def hat(o=0):
    n=int((.18 if o else .05)*SR);return hp(R.standard_normal(n),7500)*np.exp(-T(n)*(18 if o else 85))*.5
def crash():
    n=int(1.6*SR);return hp(R.standard_normal(n),4500)*np.exp(-T(n)*2.6)*.5
def tom(f):
    n=int(.35*SR);t=T(n);return np.sin(2*np.pi*(f*t+f*.04*(1-np.exp(-22*t))))*np.exp(-t*9)
def crowd(dur):
    n=int(dur*SR);x=R.standard_normal(n);y=lp(hp(x,350),1300);return y/np.max(abs(y))
D=dict(k=kick(),K=kick(1),s=snare(),c=clap(),h=hat(),o=hat(1),x=crash(),t=tom(95),u=tom(130),v=tom(70))
SC=dict(major=[0,2,4,5,7,9,11],minor=[0,2,3,5,7,8,10],phryg=[0,1,4,5,7,8,10],dorian=[0,2,3,5,7,9,10],harm=[0,2,3,5,7,8,11],mixo=[0,2,4,5,7,9,10])
def deg(root,sc,d):
    s=SC[sc];return root+12*(d//7)+s[d%7]
# melodia: 32 sedicesimi (2 battute): numero = grado, '-' = tieni, '.' = pausa
S={
'l1':dict(root=60,sc='major',ch=[0,4,5,3],lead='chip',bass='bass',arp='pluck',bv='oct',
  A="4 - 4 5 7 - 5 - 4 - 2 - 4 - . .  7 - 7 8 9 - 7 - 5 - 4 - 5 - . .",B="9 - . 9 8 - 7 - 8 - . 8 7 - 5 -  7 - . 7 5 - 4 - 2 - 4 - 5 - 6 -",claps=1),
'l2':dict(root=57,sc='minor',ch=[0,5,2,6],lead='super',bass='bass',arp='chip',bv='off',
  A="7 - - 4 - - 7 - 8 - - 7 - - 6 -  4 - - 2 - - 4 - 6 - - 4 - - 3 -",B="9 - 8 - 7 - 4 - 9 - 8 - 7 - 8 -  6 - 7 - 8 - 6 - 7 - - - 4 - - -",claps=0),
'l3':dict(root=62,sc='phryg',ch=[0,1,0,6],lead='brass',bass='tuba',arp='mando',bv='gallop',
  A="0 - - - 4 - - 5 4 - 2 - 1 - 0 -  1 - - - 2 - - 4 2 - 1 - 0 - - -",B="7 - - 8 7 - 5 - 4 - - 5 4 - 2 -  1 - 2 - 4 - 5 - 4 - 2 - 1 - 0 -",claps=0,tr=1),
'l4':dict(root=55,sc='mixo',ch=[0,0,3,6],lead='square',bass='acid',arp='mando',bv='funk',
  A="7 . 7 6 . 4 . 7 . 9 . 8 7 . 4 .  7 . 7 6 . 4 . 2 . 4 . 3 2 . 0 .",B="4 5 4 2 4 . 7 . 6 7 6 4 6 . 8 .  9 . 8 . 7 . 6 . 7 6 4 2 0 . . .",claps=1),
'l5':dict(root=64,sc='minor',ch=[0,5,3,4],lead='super',bass='bass',arp='pluck',bv='off',
  A="4 - - - 7 - 6 - 7 - 9 - 8 - 7 -  5 - - - 7 - 5 - 4 - 2 - 3 - 4 -",B="11 - - 9 - - 7 - 9 - - 8 - - 7 -  10 - - 8 - - 7 - 6 - 7 - 8 - 6 -",claps=0),
'l6':dict(root=62,sc='minor',ch=[0,6,5,4],lead='brass',bass='bass',arp='choir',bv='gallop',
  A="0 - - 4 - - 7 - - - 6 - 7 - 8 -  7 - - 6 - - 4 - - - 3 - 4 - - -",B="9 - - 8 - - 7 - 8 - - 7 - - 4 -  7 - - 6 - - 5 - 4 - 5 - 6 - 8 -",claps=1,sc2='harm'),
'l7':dict(root=52,sc='phryg',ch=[0,0,1,6],lead='square',bass='acid',arp='chip',bv='16',hard=1,
  A="7 7 . 7 8 . 7 . 9 . 8 . 7 . 5 .  7 7 . 7 8 . 7 . 5 . 4 . 2 . 1 .",B="14 . 12 . 11 . 9 . 11 . 9 . 8 . 7 .  12 . 11 . 9 . 8 . 9 8 7 5 4 2 1 0",claps=0),
'l8':dict(root=57,sc='harm',ch=[0,5,3,4],lead='super',bass='acid',arp='pluck',bv='16',hard=1,
  A="4 - 4 5 7 - 5 - 4 - 2 - 4 - . .  7 - 7 8 9 - 7 - 5 - 4 - 3 - 4 -",B="11 - 9 - 7 - 9 - 11 - . 11 12 - 11 -  9 - 7 - 5 - 7 - 8 - 6 - 7 - - -",claps=1),
'l10':dict(root=50,sc='phryg',ch=[0,1,0,3],lead='square',bass='acid',arp='mando',bv='funk',tr=1,
  A="7 . 7 8 7 . 4 . 5 . 4 . 2 . 1 .  0 . 0 1 2 . 4 . 5 4 2 1 0 . . .",B="9 . 8 . 7 . 8 9 11 . 9 . 8 . 7 .  8 . 7 . 5 . 7 8 9 8 7 5 4 2 1 0",claps=1),
'l9':dict(root=57,sc='harm',ch=[0,3,4,0],lead='mando',bass='bass',arp='pluck',bv='16',hard=1,
  A="4 . 7 . 6 7 6 4 5 . 4 . 3 4 3 1  2 . 4 . 3 4 3 1 2 . 1 . 0 - . .",B="7 7 . 9 8 . 7 . 8 8 . 10 9 . 8 .  9 9 . 11 10 . 9 . 7 8 7 6 4 3 2 1",claps=0),
'menu':dict(root=60,sc='major',ch=[0,5,3,4],lead='chip',bass='tuba',arp='mando',bv='off',bpm=108,struct=[[8,2],[8,3]],
  A="4 - - 2 4 - 5 - 7 - - - 5 - 4 -  2 - - 1 2 - 4 - 5 - - - 4 - 2 -",B="7 - 9 - 8 - 7 - 5 - 7 - 4 - - -  5 - 4 - 2 - 4 - 1 - 2 - 0 - - -",claps=1),
'survival':dict(root=59,sc='dorian',ch=[0,3,6,4],lead='square',bass='bass',arp='pluck',bv='off',bpm=140,struct=[[8,2],[8,3],[8,3],[8,3]],
  A="7 - . 7 6 - 4 - . 2 4 - 6 - 7 -  8 - . 8 7 - 6 - . 4 6 - 4 - 2 -",B="9 - 7 - 11 - 9 - 7 - 6 - 7 - . .  8 - 6 - 10 - 8 - 7 - 6 - 4 - . .",claps=1),
}
def song(name,bpm,struct):
    p=S[name];st=60/bpm/4;bars=sum(b for b,_ in struct);N=int((bars*16*st)*SR);tail=int(1.5*SR)
    if name in('menu','survival'):tail=0
    L=np.zeros(N+SR*3,np.float32);Rr=np.zeros_like(L);mus=np.zeros_like(L);musR=np.zeros_like(L)
    def add(buf,pos,y,g):
        i=int(round(pos*SR));e=min(len(buf),i+len(y));buf[i:e]+=(y[:e-i]*g).astype(np.float32)
    def dr(k,pos,g,pan=0):
        add(L,pos,D[k],g*(1-pan));add(Rr,pos,D[k],g*(1+pan))
    def mu(y,pos,g,pan=0):
        add(mus,pos,y,g*(1-pan));add(musR,pos,y,g*(1+pan))
    A=p['A'].split();B=p['B'].split();assert len(A)==32 and len(B)==32,(name,len(A),len(B))
    kk='K' if p.get('hard') else 'k';bar=0;swing=.12*st if name=='l4' else 0
    for si,(nb,e) in enumerate(struct):
        for b in range(nb):
            t0=bar*16*st;c=p['ch'][bar%4];root=p['root'];sc=p['sc'];last=b==nb-1
            ch=[deg(root,sc,c+d) for d in(0,2,4)]
            if b==0 and e>=2:dr('x',t0,.5,.1)
            # --- batteria
            for s in range(16):
                t=t0+s*st+(swing if s%2 else 0)
                if e==0:
                    if s==0 and b==0:dr(kk,t,.9);dr('x',t,.5)
                    continue
                if s%4==0:dr(kk,t,.95 if e>1 else .8)
                if e>=2:
                    if s in(4,12):dr('c',t,.62);dr('s',t,.42)
                    if s%4==2:dr('o',t,.36,.2)
                    if s%2==0:dr('h',t,.3,-.2)
                    if e>=3 and s%2==1:dr('h',t,.17,-.3)
                elif s%8==4:dr('c',t,.45)
                elif s%2==0:dr('h',t,.2)
                if e==4 and s in(10,14):dr('v',t,.6)
                if p.get('tr') and s in(0,3,6,8,11,14):dr('t' if s%8 else 'v',t,.5 if e>1 else .4)
                if last and si<len(struct)-1 and s>=8:
                    dr('s',t,.15+.05*(s-8));
                    if s%2==0:dr('tuv'[(s//2)%3],t,.35)
            # battimani da curva: ta ta ta-ta-ta
            if p.get('claps') and e in(1,2) :
                for s in(0,4,8,10,12):dr('c',t0+s*st,.4,.25)
            if e==0:
                for m in ch:mu(note('pad',m,16*st*(1 if b<nb-1 else .9)),t0,.18)
                if b==0:
                    for i,m in enumerate(ch+[ch[0]+12]):mu(note(p['lead'],m+12,st*3),t0+i*st*2,.16)
                continue
            # --- basso
            br=deg(root,sc,c)-24
            while br<33:br+=12
            pat={'oct':[(0,0,2),(2,12,2),(4,0,2),(6,12,2),(8,0,2),(10,12,2),(12,0,2),(14,12,2)],
                 'off':[(2,0,2),(3,0,1),(6,0,2),(7,0,1),(10,0,2),(11,0,1),(14,12,2)],
                 'gallop':[(i,0,1) if i%4 else (i,0,2) for i in(0,2,3,4,6,7,8,10,11,12,14,15)],
                 'funk':[(0,0,2),(3,0,1),(4,12,1),(6,0,1),(7,-2,1),(8,0,2),(11,0,1),(12,12,1),(14,10,1),(15,7,1)],
                 '16':[(i,12 if i in(3,7,11,14) else 0,1) for i in range(16) if i%4]}[p['bv']]
            for s,o,l in pat:mu(note(p['bass'],br+o,l*st*.95),t0+s*st+(swing if s%2 else 0),.34 if e>1 else .25)
            # --- accordi / arpeggi
            for m in ch:mu(note('pad',m,16*st),t0,.12 if e<3 else .15)
            if e>=2 or name in('l3','l5'):
                seq=[0,1,2,1,3,2,1,2]
                for s in range(0,16,1 if e>=3 and p['arp'] not in('choir',) else 2):
                    q=ch+[ch[0]+12];k=seq[s%8]
                    if p['arp']=='choir':
                        if s%8==0:
                            for m in ch:mu(note('choir',m+12,8*st*.98),t0+s*st,.13)
                        continue
                    mu(note(p['arp'],q[k]+(12 if name!='l3' else 0),st*1.6),t0+s*st,.11,.45 if s%2 else -.45)
            # --- melodia
            if e>=2 or (e==1 and si>0) or name in('menu',):
                M=(B if (e>=3 and (b//4)%2==1) or e==4 and (b//2)%2 else A);h=M[16*(bar%2):16*(bar%2)+16];s=0
                while s<16:
                    if h[s] not in '-.':
                        l=1
                        while s+l<16 and h[s+l]=='-':l+=1
                        m=deg(root,sc,int(h[s]))+(12 if root<58 else 0)
                        g=.2 if e>1 else .14
                        if p['lead'] in('square','chip'):g*=.85
                        y=note(p['lead'],m,l*st*.96);tt=t0+s*st+(swing if s%2 else 0)
                        mu(y,tt,g);mu(y,tt+3*st,g*.28,.5);mu(y,tt+6*st,g*.13,-.5)
                        if e>=3:mu(note('chip',m+12,l*st*.96),tt,g*.3,.2)
                        s+=l
                    else:s+=1
            bar+=1
        # boato della curva
        if si+1<len(struct) and struct[si+1][1]>=3:
            y=crowd(8*st);y*=np.linspace(0,1,len(y))**2;add(L,(bar*16-8)*st,y,.16);add(Rr,(bar*16-8)*st,y[::-1]*0+y,.16)
    # sidechain
    n=len(L);beat=4*st;t=np.arange(n)/SR;ph=(t%beat)/beat;duck=1-.55*np.exp(-ph*7)
    L+=mus*duck;Rr+=musR*duck
    M=np.stack([L,Rr],1)
    if tail==0: M[:SR*3]+=M[N:N+SR*3];M=M[:N]      # loop senza stacco
    else: M=M[:N+tail];M[-tail:]*=np.linspace(1,0,tail)[:,None]
    M=np.tanh(M*1.15);M/=np.max(abs(M))*1.06;M*=min(1,.36/np.sqrt((M**2).mean()));return M
def save(M,path,q='4'):
    x=(np.clip(M,-1,1)*32767).astype('<i2');ch=1 if x.ndim==1 else 2
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac',str(ch),'-i','-','-c:a','libvorbis','-q:a',q,path],input=x.tobytes(),check=True)
def wav(y,path):
    y=y/np.max(abs(y))*.85;w=wave.open(path,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes());w.close()
def sweep(f0,f1,d,kind='pulse'):
    n=int(d*SR);f=np.geomspace(f0,f1,n);ph=np.cumsum(f)/SR
    return (np.sign(np.sin(2*np.pi*ph)) if kind=='pulse' else np.sin(2*np.pi*ph))
def sfx():
    o=os.path.join(OUT,'sfx');E=lambda y,k:y*np.exp(-T(len(y))*k)*env(len(y),.002,.01,1,.02)
    wav(E(sweep(260,620,.13),14)*.6+E(sweep(520,1240,.13,'s'),16)*.4,o+'/jump.wav')
    wav(E(sweep(300,1500,.3,'s'),7)+.3*E(sweep(303,1510,.3),9),o+'/pad.wav')
    wav(E(sweep(900,1400,.18,'s'),12)+.6*E(sweep(1350,2100,.18,'s'),14),o+'/orb.wav')
    n=int(.5*SR);t=T(n);wav(np.sin(2*np.pi*np.cumsum(300+250*np.sin(2*np.pi*9*t)+500*t)/SR)*env(n,.01,.1,.7,.2),o+'/portal.wav')
    # morte: fischio dell'arbitro + 'boing' + tonfo
    n=int(.9*SR);t=T(n);wh=np.sin(2*np.pi*(2300+60*np.sign(np.sin(2*np.pi*38*t)))*t)*(t<.16)*.35
    bo=np.sin(2*np.pi*np.cumsum(230*np.exp(-t*2.2)+60*np.sin(2*np.pi*13*t)*np.exp(-t*3))/SR)*np.exp(-t*4)*.9
    pop=lp(R.standard_normal(n),2500)*np.exp(-t*30);wav(wh+bo+pop,o+'/death.wav')
    n=int(.7*SR);t=T(n);wav(np.concatenate([E(osc('saw',f,int(d*SR)),4) for f,d in((311,.18),(294,.18),(277,.18),(262,.5))]),o+'/fail.wav')
    y=np.zeros(int(3*SR))
    for i,(m,d) in enumerate([(67,.14),(67,.14),(67,.14),(72,.42),(67,.2),(72,.2),(76,1.1)]):
        pos=[0,.15,.3,.45,.9,1.1,1.3][i]
        for h in(0,4,7) if i in(3,6) else (0,):
            v=note('brass',m+h,d);a=int(pos*SR);y[a:a+len(v)]+=v*.4
    c=crowd(3)*env(3*SR,.6,.4,.8,1.2);wav(y+c*.5,o+'/win.wav')
    wav(E(sweep(700,760,.06),30),o+'/click.wav')
    wav(np.concatenate([E(osc('pulse',f,int(.09*SR)),8) for f in(784,988,1175,1568)]),o+'/unlock.wav')
    wav(np.concatenate([E(osc('sine',f,int(.08*SR)),10) for f in(880,1320)]),o+'/check.wav')
    n=int(.5*SR);t=T(n);wav(np.tanh(3*np.sin(2*np.pi*np.cumsum(60+240*np.exp(-t*20))/SR))*np.exp(-t*7)+.5*lp(R.standard_normal(n),3000)*np.exp(-t*25),o+'/kick.wav')
    n=int(1.8*SR);t=T(n);wav(lp(R.standard_normal(n),900)*np.exp(-t*2.2)*2+np.sin(2*np.pi*np.cumsum(40+120*np.exp(-t*5))/SR)*np.exp(-t*2),o+'/boom.wav')
    n=int(.7*SR);t=T(n);wav(np.sin(2*np.pi*(2300+70*np.sign(np.sin(2*np.pi*40*t)))*t)*env(n,.01,.02,1,.05),o+'/whistle.wav')
if __name__=='__main__':
    lv={l['id']:l for l in json.load(open(os.path.join(OUT,'..','data','levels.json')))['levels']}
    which=sys.argv[1:] or list(S)+['sfx']
    for k in which:
        if k=='sfx':sfx();continue
        if k=='l10':continue     # la fa gen_boss.py
        p=S[k];M=song(k,p.get('bpm') or lv[k]['bpm'],p.get('struct') or lv[k]['struct'])
        save(M,f'{OUT}/music/{k}.ogg');print(k,round(len(M)/SR,1),'s')
