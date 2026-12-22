"""Score and foley from the same timeline as the picture. Run from the library root."""
import sys,json,os,numpy as np,soundfile as sf,soxr
LIB=os.environ.get('LIB','.'); sys.path.insert(0,LIB); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from core.audio import sampler as I; from core.audio.sfx import *; from timeline import *
I.seed(3); N_=int((DUR+.5)*SR); r=np.random.default_rng(5)
buf=lambda:np.zeros((N_,2),np.float32)
env=lambda d,a,rl:np.minimum(1,np.minimum(t_(d)/a,(d-t_(d))/rl)).clip(0)
# ---- music: low strings, one horn (the men), one flute (the bird). D minor -> D major at dawn
m=[]
n=lambda t,i,p,d,v,pan=0,**k:m.append(dict(t=t,inst=i,pitch=p,dur=d,vel=v,pan=pan,**k))
for t,p,d,v in ((0,'D2',5.6,.42),(5.6,'Bb1',3.9,.5),(9.5,'D2',4.0,.34),(13.5,'G2',1.9,.5),(15.4,'A2',2.0,.62)): n(t,'contrabass',p,d,v,.1,attack=.5,release=.8)
for t,p,d,v in ((.2,'D3',2.6,.4),(.2,'A3',5.2,.34),(2.8,'F3',2.7,.42),(5.6,'F3',3.7,.42),(5.6,'Bb3',3.7,.36),(9.6,'D3',3.8,.3),(9.6,'F3',3.8,.26)): n(t,'cellos',p,d,v,.25,attack=.35,release=.9)
for t,p,d,v in ((1.6,'D4',1.1,.42),(2.7,'E4',.55,.40),(3.25,'F4',1.9,.46)): n(t,'horn' if 'horn' in I.REG else 'french_horn',p,d,v,-.25,release=.7)
for t,p,d,v in ((12.1,'A5',.9,.42),(12.95,'D6',1.0,.46)): n(t,'flute',p,d,v,.2,release=.5)
st=60/132/2; seq=['D4','A3','D4','F4','D4','A3','E4','F4','G4','D4','G4','Bb4','A4','E4','A4','C#5']; k=0; t=13.45
while t<HIT-.05:
    v=.38+.32*(t-13.45)/3.9; n(t,'violins_spic',seq[k%16],st*.8,v,-.3); n(t,'cellos',['G2','G2','A2','A2'][min(3,int((t-13.45)/1))],st*.8,v*.9,.3) if k%2==0 else None; k+=1; t+=st
for t,p,d,v in ((13.9,'D6',1.2,.4),(15.1,'F6',.8,.44),(15.9,'E6',1.35,.5)): n(t,'flute',p,d,v,.2,release=.15)
n(21.05,'cellos','A2',2.8,.32,.2,attack=.9,release=1.2); n(OPEN-.1,'flute','A5',.55,.42,.15); n(OPEN+.42,'flute','D6',1.3,.5,.15,release=.7)
for t0,ch,v in ((22.75,['D3','A3','D4','F#4'],.46),(25.0,['G2','B3','D4','G4'],.52),(26.8,['D2','A3','F#4','D5'],.60)):
    d=2.6 if t0<26 else 2.3
    for i,p in enumerate(ch): n(t0,'cellos' if i<2 else 'violins',p,d,v,-.4+.25*i,attack=.3,release=1.3)
for t,p,d,v in ((24.1,'D4',.8,.5),(24.9,'G4',1.0,.55),(25.9,'A4',.85,.6),(26.8,'D5',2.0,.66)): n(t,'horn' if 'horn' in I.REG else 'french_horn',p,d,v,-.25,release=1.4)
mus=I.render(m,dur=DUR+.5)[:N_]; mus=I.room(mus,size=.62,mix=.30)
mus=np.pad(mus,((0,N_-len(mus)),(0,0))); mus[int((HIT)*SR):int(21.0*SR)]*=np.exp(-np.arange(int(21*SR)-int(HIT*SR))/SR/.18)[:,None]
# ---- foley
fx=buf(); lpn=lambda d,f:lp(noise(d),f); 
def boom(s=1.):
    d=2.4; x=np.sin(2*np.pi*(34*t_(d)+26*(1-np.exp(-t_(d)*7))))*env_exp(d,.5)*1.1+lpn(d,420)*env_exp(d,.22)*1.6+bp(noise(d),500,2600)*env_exp(d,.05)*.5
    return norm(x,.95)*s
def debris(d=1.4,nn=40):
    x=np.zeros(int(d*SR))
    for _ in range(nn):
        a=r.exponential(.3); c=bp(noise(.03),r.uniform(900,2500),r.uniform(3200,7000))*env_exp(.03,.006)*r.uniform(.1,.6)*np.exp(-a*1.6); j=int(a*SR)
        if j+len(c)<len(x): x[j:j+len(c)]+=c
    return x
def crackle(d): return norm(hp(noise(d),1800)*(r.random(int(round(d*SR)))>.996)*env_exp(d,.2),.5)
def grind(d): 
    x=bp(lpn(d,3000),180,1400)*(1+.6*np.sin(2*np.pi*31*t_(d)))*env(d,d*.3,d*.5); return norm(x,.5)
def crackshot():
    d=.5; x=hp(noise(d),700)*env_exp(d,.012)*1.4+bp(noise(d),200,900)*env_exp(d,.05)*.8; return norm(x,.8)
def chisel():
    d=.32; x=bp(noise(d),2400,8000)*env_exp(d,.07)*.4+np.sin(2*np.pi*3150*t_(d))*env_exp(d,.03)*.12; return x
def flap(v=1.):
    d=.17; return norm(bp(noise(d),130,1100)*np.sin(np.pi*t_(d)/d)**2,.5)*v
wind=lp(brown(DUR+.5),500)[:N_]; wind=norm(wind,.10)*(1+.4*np.sin(np.arange(N_)/SR*.9)); g=np.interp(np.arange(N_)/SR,[0,17.2,17.6,19.3,21,23,29,30],[1,1,.35,.22,.35,.9,1,.0]); fx+=(wind*g)[:,None]
add(fx,grind(4.2),.9,.10); add(fx,thump(.8),.0,.5)
for i,(t,x,y,s) in enumerate(BURST):
    add(fx,whoosh(.42),t-.40,.30,(x-540)/700); add(fx,boom(s),t,.62*s,(x-540)/900); add(fx,crackle(.5),t+.03,.5,(x-540)/700); add(fx,debris(),t+.12,.55,(x-540)/900)
for t in (10.3,11.6,12.2): add(fx,flap(.4),t,.18,.3)
for q in (12.15,): # a coo
    d=.55; f=430+40*np.sin(2*np.pi*22*t_(d))*0; tr=(1+.45*np.sin(2*np.pi*24*t_(d))); add(fx,np.sin(2*np.pi*(410*t_(d)+18*np.sin(np.pi*t_(d)/d)))*tr*env(d,.08,.2)*.12,10.05,.5,.3)
t=13.0
while t<HIT: add(fx,flap(.9),t,.30,.05); t+=1/2.6
for i,s in enumerate([x for x in SHOTS if x<HIT-.12]+[HIT-.10]):
    p=r.uniform(-.7,.7); add(fx,crackshot(),s,.34 if s<HIT-.2 else .75,p); add(fx,chisel(),s+.03,.32,-p)
add(fx,boom(.7),HIT,.42); add(fx,whoosh(1.1),HIT+.35,.16); add(fx,thump(1.,55),19.15,.75); add(fx,flap(.5),19.2,.35)
for t in (20.15,20.85): add(fx,heartbeat(.7),t,.30)
add(fx,flap(.6),21.35,.35); add(fx,whoosh(.7),OPEN-.3,.42); add(fx,flap(1.),OPEN-.05,.7)
for t in (LIFT+.08,LIFT+.5,LIFT+.85,24.2,24.6,25.0,25.45,25.9): add(fx,flap(1.),t,.62 if t<24 else .42)
add(fx,grind(2.4),24.6,.09)
fxr=I.room(fx,size=.5,mix=.16)[:N_]
# ---- voice
vo=buf()
for i,t,*_ in VO:
    x,sr=sf.read(f'{HERE}/audio/{i}.wav',dtype='float32'); x=soxr.resample(x,sr,SR); x=compress(hp(x,75)); x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.13; add(vo,x,t,1.0)
vr=I.room(vo,size=.35,mix=.10)[:N_]
e=np.abs(vo).max(1); k=int(.12*SR); e=np.convolve(e,np.ones(k)/k,'same'); duck=1-.5*np.clip(e/.05,0,1)
rms=lambda x:np.sqrt((x**2).mean()); mus*=.062/rms(mus)
gc=np.interp(np.arange(N_)/SR,[0,5.3,5.6,9.3,13.2,13.6,17.3,20.9,21.1,23.8,24.6,30],[8,8,0,9,11,-1,1,1,7,3,-1,-1]); mus=mus*(10**(gc/20))[:,None]
out=vr+mus*duck[:,None]+fxr*(1-.25*np.clip(e/.05,0,1))[:,None]*.9
fo=np.ones(N_); j=int((DUR-.9)*SR); fo[j:]=np.linspace(1,0,N_-j)**1.5; out*=fo[:,None]
out=np.stack([limit(out[:,c]/max(1,0)*.95 if False else out[:,c]*.95) for c in (0,1)],1)
sf.write(f'{HERE}/out/mix.wav',out,SR); open(f'{HERE}/out/music_credits.txt','w').write(str(I.credits(sorted({e['inst'] for e in m}))))
for a,b in ((0,5),(5.5,9),(9.5,13),(13.5,17.3),(19.5,20.8),(24,29)): print(a,b,'vo',round(20*np.log10(rms(vr[int(a*SR):int(b*SR)])+1e-6),1),'mus',round(20*np.log10(rms((mus*duck[:,None])[int(a*SR):int(b*SR)])+1e-6),1),'fx',round(20*np.log10(rms(fxr[int(a*SR):int(b*SR)])+1e-6),1))
