"""Score (sampled orchestra, D minor, 1 beat = 1 footstep = .62 s) + quiet body foley -> work/mix.wav"""
import sys,os,numpy as np,soundfile as sf
sys.path.insert(0,os.path.abspath('../../core/audio')); import sampler as S
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d
SR=S.SR; D=33.4; N=int(D*SR); R=np.random.default_rng(4); t=np.arange(N)/SR; B=.62; DROP=7.44; GULP=9.9; LES=17.0; REV=18.3; HIT=22.02; PYL=27.6; END=32.3
def bp(x,a,b): return sosfiltfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfiltfilt(butter(2,a,fs=SR,output='sos'),x)
def put(buf,x,at,g=1.,pan=0.):
    i=int(at*SR); x=x if x.ndim==2 else np.c_[x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)]*1.2; n=min(len(x),N-i); buf[i:i+n]+=g*x[:n]
ev=[]                                              # score: (time, instrument, pitch, dur, vel, pan)
def ch(at,d,v,*ns): 
    for i,(a,p) in enumerate(ns): ev.append((at,a,p,d,v,(-1)**i*.35))
ev+=[(0,'contrabass','D2',7.4,.45,0),(0,'cellos','D2',3.7,.35,.2),(3.72,'cellos','D2',3.7,.5,.2),(3.72,'violas','A3',3.7,.35,-.2),(4.96,'violas','Bb3',2.5,.4,-.3),(4.96,'violins_trem','D5',2.5,.3,-.4),(6.2,'violins_trem','Eb5',1.25,.45,-.4),(6.2,'horn','D3',1.25,.4,.3)]
pat=['D3','A3','D3','Bb3','D3','A3','D3','F3']; hi={'D3':'D4','A3':'A4','Bb3':'Bb4','F3':'F4'}
def pulse(a,b,g0,g1,top=99):
    n=int(round((b-a)/(B/2)))
    for k in range(n):
        at=a+k*B/2; g=np.interp(k,[0,max(n-1,1)],[g0,g1]); ev.append((at,'cellos_spic',pat[k%8],.3,g,.25)); 
        if at>=top: ev.append((at,'violins_spic',hi[pat[k%8]],.3,g*.75,-.35))
pulse(1.24,9.6,.18,.70,4.9)
ch(DROP,2.3,.75,('contrabass','D2'),('tuba','D2'),('trombone','D3'),('trombone','A3'),('horn','D4'),('horn','F4'),('cellos','A3'))
ch(GULP,.8,.95,('contrabass','D2'),('tuba','D2'),('trombone','D3'),('trombone','Eb3'),('horn','Ab3'))
# gullet: sinking bass, pulse underneath
for k,(p,q) in enumerate((('D2','A3'),('C2','G3'),('Bb1','F3'),('A1','E3'))): ev+=[(10.6+k*1.6,'contrabass',p,1.75,.6,0),(10.6+k*1.6,'cellos',q,1.75,.40+.06*k,.25),(10.6+k*1.6,'violas',['F4','Eb4','D4','C#4'][k],1.75,.3+.06*k,-.3)]
pulse(11.16,16.74,.30,.62,13.6); ev+=[(15.4,'violins_trem','A5',2.8,.35,-.4),(15.4,'violins_trem','Bb5',2.8,.28,.4),(16.6,'horn','A3',1.6,.45,.2)]
# the stomach opens: the big, slow chords
ch(REV,1.95,.95,('contrabass','D2'),('tuba','D2'),('trombone','D3'),('trombone','A3'),('horn','D4'),('horn','F4'),('cellos','F3'),('violins','D5'),('violins','A5'))
ch(REV+1.86,1.8,1.,('contrabass','Bb1'),('tuba','Bb1'),('trombone','Bb2'),('trombone','F3'),('horn','D4'),('horn','Bb3'),('cellos','D3'),('violins','F5'),('violins','Bb5'))
pulse(REV,HIT-.4,.55,.8,REV)
# under the acid (filtered below), then the way out
for k,(p,q,r_) in enumerate((('D2','A3','F4'),('Bb1','F3','D4'),('G1','D3','Bb3'))): ev+=[(HIT+.9+k*1.75,'contrabass',p,1.9,.6,0),(HIT+.9+k*1.75,'cellos',q,1.9,.5,.2),(HIT+.9+k*1.75,'violas',r_,1.9,.45,-.3),(HIT+.9+k*1.75,'horn',r_,1.9,.28,.3)]
ch(PYL+.4,1.7,.75,('contrabass','Bb1'),('tuba','Bb1'),('trombone','Bb2'),('trombone','F3'),('horn','D4'),('violins_trem','D5')); pulse(PYL+.4,END-.1,.45,.95,PYL+.4)
ch(PYL+2.1,1.4,.85,('contrabass','C2'),('tuba','C2'),('trombone','C3'),('trombone','G3'),('horn','Eb4'),('violins','G5')); ch(PYL+3.45,1.2,.95,('contrabass','A1'),('tuba','A1'),('trombone','A2'),('trombone','E3'),('horn','C#4'),('horn','G4'),('violins','A5'))
ch(END,.5,1.,('contrabass','D2'),('tuba','D2'),('trombone','D3'),('horn','D4'),('horn','A3'))
mus=np.asarray(S.render(ev,D),'f8'); mus=np.pad(mus,((0,max(0,N-len(mus))),(0,0)))[:N]
ir=R.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.6)[:,None]; ir=np.stack([lp(ir[:,i],4200) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x,w: x+w*np.stack([fftconvolve(x[:,i],ir[:,i])[:N] for i in(0,1)],1)
mus=rev(mus,.35); mus/=np.abs(mus).max()
per=np.zeros((N,2))
def boom(f=48,d=1.6,k=1.): u=np.arange(int(d*SR))/SR; return np.tanh(1.8*np.sin(2*np.pi*(f*u+f*.9*.05*(1-np.exp(-u/.05))))*np.exp(-u*3.2*k))+.25*lp(R.standard_normal(len(u)),900)*np.exp(-u*22)
for at,g in((0,.55),(4.96,.45),(DROP,.6),(GULP,1.1),(REV,1.05),(REV+1.86,.75),(HIT,1.0),(PYL+.4,.8),(PYL+2.1,.5),(END,1.25)):
    put(per,boom(),at,g); put(per,S.hit('bass_drum',None,min(g,1.)),at,.6*g)
def rush(at,d,g,lo=300,hi=3500): u=np.arange(int(d*SR))/SR; put(per,bp(R.standard_normal(len(u)),lo,hi)*(u/d)**3,at-d,g)
rush(DROP,1.5,.14); rush(GULP,1.0,.14); rush(REV,1.9,.22); rush(HIT,1.2,.24,200,2500); rush(END,2.2,.24)
per=rev(per,.22)
fol=np.zeros((N,2))
def heart(at,g):
    for d,k in((0,1.),(.17,.7)): u=np.arange(int(.3*SR))/SR; put(fol,np.sin(2*np.pi*(52*u+1.2*(1-np.exp(-u/.02))))*np.exp(-u*16)*(1-np.exp(-u*300)),at+d,g*k)
at=.6
while at<END-.3: heart(at,np.interp(at,[0,7,9.8,11,17,19,HIT,HIT+1,27,END],[.30,.35,.6,.6,.8,.35,.4,.95,.9,.7])); at+=np.interp(at,[0,5,9,16,18,HIT,HIT+1,27,END],[1.24,.93,.75,.6,.9,.62,1.0,.8,.46])
def squish(d=.2):                                  # wet step: band noise in short grains with a falling centre
    n=int(d*SR); y=np.zeros(n)
    for _ in range(16):
        i=int(abs(R.normal(0,.35))*n*.7)%n; m=int(R.uniform(.006,.03)*SR); f=R.uniform(350,1900); e=np.hanning(m); g=np.sin(2*np.pi*np.cumsum(np.linspace(f*1.3,f*.6,m))/SR)*e; k=min(m,n-i); y[i:i+k]+=g[:k]*R.uniform(.2,1)
    return lp(y+.5*bp(R.standard_normal(n),250,1300)*np.exp(-np.arange(n)/SR*22),2600)
for i,at in enumerate(np.arange(1.24,6.6,B)): put(fol,squish(),at,.10,(-1)**i*.35)
def breath(at,d,g,inh):
    n=int(d*SR); u=np.arange(n)/n; x=R.standard_normal(n); e=np.sin(np.pi*u**(.7 if inh else .5))**1.5
    put(fol,(bp(x,500,1500)+.6*bp(x,1700,3000)*(1 if inh else .4)+.8*bp(x,150,420))*e,at,g)
for at,d,g,i in((.15,1.4,.13,1),(2.3,1.7,.08,0),(4.6,1.5,.10,1),(6.4,1.2,.10,0),(8.2,1.4,.14,1)): breath(at,d,g,i)
n=int(1.1*SR); u=np.arange(n)/SR; put(fol,bp(np.sin(2*np.pi*np.cumsum(70+40*u+8*gaussian_filter1d(R.standard_normal(n),900)*60)/SR)**15*(1-u/1.1),120,1500),.25,.06)   # jaw creak
def blip(f,d,up=1.7): u=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*np.cumsum(f*(1+(up-1)*u/d))/SR)*np.exp(-u*4/d)*(1-np.exp(-u*900))   # one bubble: a sine that rises as it pops
def gurgle(at,d,n,g,f0=90,f1=420):
    for _ in range(n): put(fol,blip(R.uniform(f0,f1),R.uniform(.04,.16),R.uniform(1.2,2.2)),at+d*R.beta(2,2),g*R.uniform(.3,1),R.uniform(-.7,.7))
def rumble(at,d,g): n=int(d*SR); u=np.arange(n)/n; put(fol,lp(R.standard_normal(n),140)*(1+.6*np.sin(2*np.pi*7*u*d+3*np.sin(u*20)))*np.sin(np.pi*u)*4,at,g)
put(fol,squish(.14),GULP-.02,.5); put(fol,squish(.35),GULP+.05,.4); put(fol,blip(260,.22,.35),GULP+.10,.55); put(fol,blip(170,.3,.4),GULP+.30,.45)     # the gulp
for k in range(4): put(fol,squish(.5),11.0+1.42*k,.16,(-1)**k*.4); rumble(10.8+1.42*k,1.3,.10)                 # muscle rings
put(fol,squish(.7),16.8,.35); put(fol,squish(.4),17.15,.3); rumble(16.4,1.6,.16)                             # sphincter gives way
gurgle(17.8,4.2,46,.10); rumble(18.6,1.8,.16); rumble(20.3,1.5,.14)
for at in(18.9,19.7,20.15,21.0): put(fol,blip(R.uniform(900,1500),.05,1.5),at,.10,R.uniform(-.6,.6))          # drips
# PLOOF
n=int(1.5*SR); u=np.arange(n)/SR; x=R.standard_normal(n)
put(fol,lp(x,420)*np.exp(-u*7)*3.2,HIT-.01,1.); put(fol,np.sin(2*np.pi*np.cumsum(150*np.exp(-u*5)+42)/SR)*np.exp(-u*5.5),HIT,1.0); put(fol,bp(x[::-1],500,3800)*np.exp(-u*13),HIT-.015,.55); put(fol,blip(95,.42,2.6),HIT+.10,.9)
gurgle(HIT+.05,1.7,120,.24,110,900); gurgle(HIT+1.2,5.,60,.09,80,380)
put(fol,squish(.6),PYL-.35,.35); put(fol,squish(.5),PYL+.25,.4); gurgle(PYL+.1,1.6,40,.14); rumble(PYL-.4,1.6,.2); gurgle(29.4,2.6,22,.06); put(fol,squish(.4),30.2,.12,.4); put(fol,squish(.4),31.2,.12,-.4)
fol_dry=fol; fol=rev(fol,.12); cave=np.interp(t,[17.4,18.3,HIT,HIT+.1],[0,1,1,0])[:,None]; fol+=rev(fol_dry*cave,.55)-fol_dry*cave
def wet(x):                                        # below the surface everything but the bass goes away, and comes back past the pylorus
    w=np.interp(t,[HIT-.02,HIT+.05,PYL-.1,PYL+.9],[0,1,1,0])[:,None]; return x*(1-w)+w*1.25*np.stack([lp(x[:,i],480) for i in(0,1)],1)
hum=np.stack([lp(R.standard_normal(N),110) for _ in(0,1)],1); hum*=(np.interp(t,[HIT,HIT+.4,PYL,PYL+1],[0,1,1,0])*.5+np.interp(t,[10.4,11.2,16.5,17.5],[0,.35,.45,.2])*np.where(t<HIT,1,0))[:,None]
fol+=hum; duck=1-.5*np.clip(np.interp(t,[HIT-.35,HIT-.1,HIT+.3,HIT+1.2],[0,1,1,0]),0,1)
mix=wet(.62*mus*duck[:,None]+.42*per)+.08*per+.62*fol
mix*=np.interp(t,[0,.02,GULP-.12,GULP-.04,GULP-.01,HIT-.16,HIT-.05,HIT-.01,END-.10,END-.03,END-.005,D-.7,D],[0,1,1,.1,1,1,.15,1,1,.05,1,.7,0])[:,None]
mix*=10**(np.interp(t,[0,.8,1.3,4.6,5.2,7,10.6,11,15,17.5,18.3,HIT+1,HIT+1.6,PYL,PYL+.6],[0,0,6,5.5,2,1,1,3,1.5,2,0,1,4.5,4,0])/20)[:,None]
mix=np.tanh(mix*1.25); sf.write('work/mix.wav',mix/np.abs(mix).max()*.9,SR)
print('rms/s',[round(float(20*np.log10(np.sqrt((mix[a*SR:(a+1)*SR]**2).mean())+1e-9)),1) for a in range(33)])
