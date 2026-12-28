"""the score (audio/score.mp3 by ElevenLabs, cut to picture by music.py) + body foley + the voice on top -> work/mix_full.wav"""
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt,fftconvolve,resample_poly; from scipy.ndimage import gaussian_filter1d,maximum_filter1d
SR=44100; D=106.4; N=int(D*SR); R=np.random.default_rng(4); t=np.arange(N)/SR
THR,LAND,FOLD,GULP,LES,PLIP,HIT,COAT,FALL,PYL,GLOW,VIL,WALL,CAP,LIV,HALF,BACK,PAP,COL,EXIT,GLA,KNEE,CELL,PLUG,CALM,OUT,KID,SKIN,PILL,FIN=6.62,6.95,17.1,20.3,27.4,29.75,30.6,31.9,34.3,43.2,46.4,48.55,52.1,53.4,55.4,62.9,64.7,66.5,70.6,73.65,75.0,79.1,82.5,88.35,91.9,95.4,98.2,100.4,101.3,103.45
def bp(x,a,b): return sosfiltfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfiltfilt(butter(2,a,fs=SR,output='sos'),x)
def put(buf,x,at,g=1.,pan=0.):
    i=int(at*SR); x=x if x.ndim==2 else np.c_[x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)]*1.2
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); buf[i:i+n]+=g*x[:n]
def smooth(x,sec):
    q=max(1,int(sec*SR/40)); n=len(x)//q; y=gaussian_filter1d(x[:n*q].reshape(n,q).mean(1),sec*SR/q,mode='nearest'); return np.interp(np.arange(len(x)),(np.arange(n)+.5)*q,y)
mus,_=sf.read('work/score.wav'); mus=np.pad(mus,((0,max(0,N-len(mus))),(0,0)))[:N]
ir=R.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.6)[:,None]; ir=np.stack([lp(ir[:,i],4200) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); rev=lambda x,w:x+w*np.stack([fftconvolve(x[:,i],ir[:,i])[:N] for i in(0,1)],1)
per=np.zeros((N,2))
PER=.72
def boom(f=48,d=1.6,k=1.): u=np.arange(int(d*SR))/SR; return np.tanh(1.8*np.sin(2*np.pi*(f*u+f*.9*.05*(1-np.exp(-u/.05))))*np.exp(-u*3.2*k))+.25*lp(R.standard_normal(len(u)),900)*np.exp(-u*22)
for at,g in((0,.6),(LAND,.8),(FOLD,.9),(GULP,.7),(LES+.15,1.05),(LES+1.7,.7),(HIT,1.0),(FALL,.8),(PYL,.85),(GLOW,.7),(CAP,.9),(LIV,1.15),(HALF,.6),(BACK,.8),(PAP,.55),(PAP+2.05,.6),(COL,.9),(COL+1.5,.8),(EXIT,1.2),(GLA+.6,.8),(GLA+2.46,.6),(CELL,.9),(PLUG,1.15),(PILL,.6),(FIN,1.25)): put(per,boom(),at,g)
def rush(at,d,g,lo=300,hi=3500): u=np.arange(int(d*SR))/SR; put(per,bp(R.standard_normal(len(u)),lo,hi)*(u/d)**3,at-d,g)
for a in((LAND,1.2,.14),(FOLD,1.0,.12),(LES+.15,1.8,.20),(HIT,.8,.20,200,2500),(PYL,1.2,.12),(GLOW,1.4,.16),(WALL,1.6,.16),(LIV,1.7,.20),(BACK,.7,.14),(COL,1.0,.14),(EXIT,2.4,.30),(GLA,1.0,.16,900,7000),(CELL,1.4,.16),(PLUG,1.3,.16),(FIN,1.9,.20)): rush(*a)
per=rev(per,.22)
# ---------- foley, quiet ----------
fol=np.zeros((N,2))
def heart(at,g):
    for d,k in((0,1.),(.17,.7)): u=np.arange(int(.3*SR))/SR; put(fol,np.sin(2*np.pi*(52*u+1.2*(1-np.exp(-u/.02))))*np.exp(-u*16)*(1-np.exp(-u*300)),at+d,g*k)
at=.5
while at<103: heart(at,np.interp(at,[0,6,7,16,20,27,30.5,31.5,43,48,53,55,64,70,73.5,75,80,88,89,95,100],[.35,.6,.35,.5,.7,.5,.4,.9,.8,.5,.95,.7,.6,.6,.4,.5,.9,.95,.6,.45,.4])); at+=np.interp(at,[0,6,8,17,21,30,31,43,52,56,64,73,75,82,88,90,96],[1.1,.8,1.,.75,.62,.7,1.,.9,.55,.7,.6,.5,.92,.62,.55,.92,1.05])
def squish(d=.2):
    n=int(d*SR); y=np.zeros(n)
    for _ in range(16): i=int(abs(R.normal(0,.35))*n*.7)%n; m=int(R.uniform(.006,.03)*SR); f=R.uniform(350,1900); e=np.hanning(m); g=np.sin(2*np.pi*np.cumsum(np.linspace(f*1.3,f*.6,m))/SR)*e; k=min(m,n-i); y[i:i+k]+=g[:k]*R.uniform(.2,1)
    return lp(y+.5*bp(R.standard_normal(n),250,1300)*np.exp(-np.arange(n)/SR*22),2600)
def breath(at,d,g,inh): n=int(d*SR); u=np.arange(n)/n; x=R.standard_normal(n); e=np.sin(np.pi*u**(.7 if inh else .5))**1.5; put(fol,(bp(x,500,1500)+.6*bp(x,1700,3000)*(1 if inh else .4)+.8*bp(x,150,420))*e,at,g)
def blip(f,d,up_=1.7): u=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*np.cumsum(f*(1+(up_-1)*u/d))/SR)*np.exp(-u*4/d)*(1-np.exp(-u*900))
def gurgle(at,d,n,g,f0=90,f1=420):
    for _ in range(n): put(fol,blip(R.uniform(f0,f1),R.uniform(.04,.16),R.uniform(1.2,2.2)),at+d*R.beta(2,2),g*R.uniform(.3,1),R.uniform(-.7,.7))
def rumble(at,d,g): n=int(d*SR); u=np.arange(n)/n; put(fol,lp(R.standard_normal(n),140)*(1+.6*np.sin(2*np.pi*7*u*d+3*np.sin(u*20)))*np.sin(np.pi*u)*4,at,g)
def tick(f,g,at,pan=0.,q=70): u=np.arange(int(.12*SR))/SR; put(fol,(np.sin(2*np.pi*f*u)+.55*np.sin(2*np.pi*f*2.31*u)+.3*np.sin(2*np.pi*f*3.9*u))*np.exp(-u*q),at,g,pan)
def cloth(at,d,g): n=int(d*SR); u=np.arange(n)/n; put(fol,bp(R.standard_normal(n),900,4200)*np.sin(np.pi*u)**2*(1+.5*np.sin(u*d*60)),at,g)
cloth(.3,.5,.018); cloth(4.9,1.5,.035); cloth(THR-.22,.4,.10); breath(5.0,1.5,.10,1)
u=np.arange(int(.3*SR))/SR; put(fol,bp(R.standard_normal(len(u)),700,3000)*np.exp(-((u-.12)/.06)**2),THR-.02,.12)      # the whoosh of the throw
tick(2300,.11,LAND,0,90); put(fol,squish(.16),LAND+.01,.35); put(fol,blip(240,.12,.6),LAND+.02,.35)                   # it lands on the tongue
for x in(7.6,8.3,9.2,10.4,11.7,12.9): put(fol,squish(.3),x,.08,R.uniform(-.4,.4))
breath(12.2,1.6,.09,1); breath(14.6,1.4,.07,0); put(fol,squish(.5),16.75,.34); put(fol,blip(130,.3,.5),17.0,.40); put(fol,squish(.3),17.55,.26); put(fol,squish(.14),GULP-.02,.45); put(fol,squish(.35),GULP+.05,.38); put(fol,blip(260,.22,.35),GULP+.10,.5); put(fol,blip(170,.3,.4),GULP+.30,.42)
for k in range(4): put(fol,squish(.5),21.3+1.86*k*.8,.16,(-1)**k*.4); rumble(21.1+1.86*k*.8,1.3,.10)
put(fol,squish(.7),LES-.5,.34); put(fol,squish(.4),LES-.1,.3); rumble(LES-.7,1.6,.16); gurgle(27.8,2.6,30,.09); rumble(28.2,1.8,.15)
put(fol,blip(420,.10,2.4),PLIP,.5); put(fol,bp(R.standard_normal(int(.25*SR)),900,4500)*np.exp(-np.arange(int(.25*SR))/SR*26),PLIP,.16); put(fol,blip(700,.07,2.),PLIP+.13,.22,.3)       # plip
n=int(1.5*SR); u=np.arange(n)/SR; x=R.standard_normal(n); put(fol,lp(x,420)*np.exp(-u*7)*3.2,HIT-.01,1.); put(fol,np.sin(2*np.pi*np.cumsum(150*np.exp(-u*5)+42)/SR)*np.exp(-u*5.5),HIT,1.0); put(fol,bp(x[::-1],500,3800)*np.exp(-u*13),HIT-.015,.55); put(fol,blip(95,.42,2.6),HIT+.10,.9)   # PLOOF
gurgle(HIT+.05,1.7,110,.22,110,900); gurgle(HIT+1.2,5.,60,.08,80,380); gurgle(36,7.,60,.06,80,380)
def fizz(a,b,g):                                    # thousands of tiny pops
    for x in np.sort(R.uniform(a,b,int((b-a)*95))): m=int(.004*SR); y=np.hanning(m)*np.sin(2*np.pi*R.uniform(2200,6200)*np.arange(m)/SR); put(fol2,y,x,g*np.sin(np.pi*(x-a)/(b-a))*R.uniform(.2,1),R.uniform(-.7,.7))
fol2=np.zeros((N,2)); fizz(31.4,36.4,.10); fizz(45.7,48.2,.09)
for k in range(26): tick(R.uniform(500,1500),.10*R.uniform(.3,1),FALL-.2+R.beta(1.6,2.4)*1.5,R.uniform(-.5,.5),110)     # it crumbles
rumble(FALL-.2,1.6,.2); put(fol,squish(.6),PYL-.35,.35); put(fol,squish(.5),PYL+.25,.4); gurgle(PYL+.1,1.6,40,.13); rumble(PYL-.4,1.6,.2)
def chime(at,g,fs=(1174.7,1760,2349.3,3520),dd=3.): u=np.arange(int(dd*SR))/SR; put(fol2,sum(np.sin(2*np.pi*f*u+i)*np.exp(-u*(1.2+.5*i)) for i,f in enumerate(fs))*(1-np.exp(-u*9)),at,g)
chime(GLOW,.040); chime(GLOW+.5,.022,(1480,2217.5,2960)); 
for x in np.sort(R.uniform(48.6,55.2,34)): put(fol2,blip(R.choice([1174.7,1396.9,1760,2093,2349.3]),.25,1.01),x,.022*R.uniform(.4,1),R.uniform(-.7,.7))
put(fol,squish(.5),51.75,.26); put(fol,blip(120,.35,1.8),52.05,.4); put(fol,squish(.4),53.2,.22); 
n=int(11.5*SR); u=np.arange(n)/SR; w=lp(R.standard_normal(n),420)*(.55+.45*np.maximum(np.sin(2*np.pi*u/.62),0)**2)*np.interp(u,[0,.6,2,10.6,11.5],[0,1,.6,.5,0]); put(fol,w,53.2,.55)                               # rushing blood
gurgle(LIV,9.,46,.03,300,900); rumble(LIV-.3,2.6,.12)
for x in np.r_[np.sort(R.uniform(58.4,62.3,9)),np.sort(R.uniform(63.6,64.3,20))]: put(fol2,blip(R.uniform(900,1500),.18,.45),x,.05*R.uniform(.5,1),R.uniform(-.6,.6))
put(fol,squish(.5),BACK+1.4,.28); put(fol,blip(140,.3,2.),BACK+1.6,.35); 
for k in range(4): put(fol,squish(.45),67.+.85*k,.13,(-1)**k*.5)
gurgle(66.6,6.4,70,.075,80,420); put(fol,squish(.5),69.9,.30); put(fol,blip(120,.35,.5),70.05,.36); rumble(70.3,1.7,.17); rumble(71.8,1.4,.17); put(fol,squish(.5),72.9,.28); put(fol,squish(.5),73.2,.3)
chime(GLA+.05,.045); chime(76.0,.018,(1568,2349.3,3136))
def zap(at,g): m=int(.22*SR); u=np.arange(m)/SR; put(fol2,bp(R.standard_normal(m),1200,5200)*np.exp(-u*30)*(.5+.5*np.sign(np.sin(2*np.pi*95*u)))+.5*np.sin(2*np.pi*(190*u-160*u*u))*np.exp(-u*18),at,g,R.uniform(-.5,.5))
x=79.9
while x<94: k=float(np.interp(x,[79.9,82.5,88.3,89.5,92,94],[.05,.11,.13,.09,.03,.0])); zap(x,k); x+=1/float(np.interp(x,[80,83,88.4,92.4],[1.6,2.6,2.6,.42]))
for x in np.sort(R.uniform(82.6,88.3,40)): put(fol,blip(R.uniform(200,520),.09,1.9),x,.075*R.uniform(.4,1),R.uniform(-.6,.6))
for p in(PLUG,89.0): put(fol,blip(150,.22,.45),p-.02,.62 if p==PLUG else .4); tick(780,.16 if p==PLUG else .09,p,0,40); chime(p+.02,.030 if p==PLUG else .015,(1174.7,1760,2349.3))
chime(KID,.022,(1174.7,1480,1760,2349.3)); chime(SKIN,.030); u=np.arange(int(.5*SR))/SR; put(fol,bp(R.standard_normal(len(u)),500,2200)*np.exp(-((u-.25)/.12)**2),PILL-.1,.08); tick(2300,.05,FIN,0,40)
dry=fol; fol=rev(fol,.12)+rev(fol2,.35); cave=np.interp(t,[7.2,8,20,20.6,27.3,28.0,HIT,HIT+.1,70.2,70.9,73.2,73.7],[0,.4,.4,0,0,1,1,0,0,1,1,0])[:,None]; fol+=rev(dry*cave,.55)-dry*cave
def wet(x): w=np.interp(t,[HIT-.02,HIT+.05,35.4,36.2,PYL-.3,PYL+.4,WALL-.2,WALL,CAP-.2,CAP],[0,1,1,.62,.55,0,0,.75,.75,0])[:,None]; return x*(1-w)+w*1.25*np.stack([lp(x[:,i],520) for i in(0,1)],1)
hum=np.stack([lp(R.standard_normal(N),110) for _ in(0,1)],1)*np.interp(t,[20.5,21.5,26.9,27.8,HIT,HIT+.4,PYL,PYL+1],[0,.35,.4,.1,.1,.5,.4,0])[:,None]; fol+=hum
# the score keeps its own shape; only a slow fader rides it, so quiet passages carry and the calm lines stay calm
e=np.sqrt(smooth((mus**2).mean(1),1.4)+1e-9); tgt=10**(np.interp(t,[0,5,7,9,16,20,27,31,36,43,46,53,56,63,70,73.6,76,79,82,88,90,97,101,103.5,106],[-20,-18,-16,-19,-18.5,-19,-18.5,-17.5,-20,-19.5,-17.5,-18,-16,-17.5,-15.5,-15,-17.5,-20,-20,-16.5,-19.5,-20,-18,-14.5,-14.5])/20)
quiet=np.interp(t,[27.3,27.8,30.2,30.6,73.8,74.0,75.7,76],[1,0,0,1,1,0,0,1])      # its two silences stay silences
mus=.87*mus*(np.clip(tgt/e,.5,2)**(.8*quiet))[:,None]; per=(wet(.42*per)+.08*per)*PER; m1=(mus+per)*np.interp(t,[0,.03,105.3,106.25,D],[0,1,1,0,0])[:,None]
v,sr=sf.read('work/voice.wav'); v=resample_poly(v,SR,sr) if sr!=SR else v; v=np.pad(v,(0,max(0,N-len(v))))[:N]; a=np.abs(v)>.02; v*=10**(-15.5/20)/np.sqrt((v[maximum_filter1d(a.astype(float),int(.12*SR))>0]**2).mean())
env=smooth(maximum_filter1d((np.abs(v)>.012).astype(float),int(.30*SR)),.075); duck=10**(-np.clip(env,0,1)*8/20)
mid=np.stack([bp(m1[:,i],900,4200) for i in(0,1)],1); m1=(m1-mid*(.45*np.clip(env,0,1))[:,None])*duck[:,None]; f_=.62*fol*np.interp(t,[0,104.6,106],[1,1,0])[:,None]; f_*=(1-.38*np.clip(env,0,1))[:,None]
# the voice only ever gets a volume; every peak is made to fit by turning the bed down under it, never the voice
from scipy.ndimage import minimum_filter1d,uniform_filter1d
bed0=m1+.55*f_; G=min(1.,.86/np.abs(v).max()); v=v*G; bed0=np.tanh(1.12*bed0*G*1.05)/1.05; C=.89; need=np.min(np.clip((C-np.abs(v))[:,None],.02,None)/np.maximum(np.abs(bed0),1e-6),1); g=uniform_filter1d(minimum_filter1d(np.minimum(1,need),int(.03*SR)),int(.03*SR)); bed0=bed0*g[:,None]
mix=bed0+v[:,None]; print('voice gain %.2f dB, peak %.2f, mix peak %.2f, bed turned down most %.1f dB'%(20*np.log10(G),np.abs(v).max(),np.abs(mix).max(),20*np.log10(g.min()))); m1=bed0; f_=0*f_; sf.write('work/mix_full.wav',mix,SR,subtype='PCM_24'); sf.write('work/bed.wav',bed0,SR)
vv=maximum_filter1d((np.abs(v)>.02).astype(float),int(.2*SR))>0; bed=(m1+.55*f_).mean(1); dbf=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); print('voice',round(dbf(v[vv]),1),'bed under voice',round(dbf(bed[vv]),1),'bed alone',round(dbf(bed[~vv]),1)); b=[(round(dbf(v[int(s*SR):int((s+1)*SR)]) -dbf(bed[int(s*SR):int((s+1)*SR)]),0)) for s in range(0,106)]; print('voice minus bed per s',b)
