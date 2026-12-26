"""Score (sampled orchestra, D minor, 1 beat = 1 footstep = .62 s) + quiet body foley -> work/mix.wav"""
import sys,os,numpy as np,soundfile as sf
sys.path.insert(0,os.path.abspath('../../core/audio')); import sampler as S
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d
SR=S.SR; D=13.2; N=int(D*SR); R=np.random.default_rng(4); t=np.arange(N)/SR; B=.62; DROP=7.44; SLAM=11.28
def bp(x,a,b): return sosfiltfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfiltfilt(butter(2,a,fs=SR,output='sos'),x)
def put(buf,x,at,g=1.,pan=0.):
    i=int(at*SR); x=x if x.ndim==2 else np.c_[x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)]*1.2; n=min(len(x),N-i); buf[i:i+n]+=g*x[:n]
ev=[]                                              # score: (time, instrument, pitch, dur, vel, pan)
ev+=[(0,'contrabass','D2',7.4,.45,0),(0,'cellos','D2',3.7,.35,.2),(3.72,'cellos','D2',3.7,.5,.2),(3.72,'violas','A3',3.7,.35,-.2),(4.96,'violas','Bb3',2.5,.4,-.3),(4.96,'violins_trem','D5',2.5,.3,-.4),(6.2,'violins_trem','Eb5',1.25,.45,-.4),(6.2,'horn','D3',1.25,.4,.3)]
pat=['D3','A3','D3','Bb3','D3','A3','D3','F3']
for k in range(int((SLAM-1.2-1.24)/(B/2))):
    at=1.24+k*B/2; g=np.interp(at,[1.2,5,7.4,9.6,10],[.18,.45,.75,.8,.2])
    ev.append((at,'cellos_spic',pat[k%8],.3,g,.25)); 
    if at>4.9: ev.append((at,'violins_spic',{'D3':'D4','A3':'A4','Bb3':'Bb4','F3':'F4'}[pat[k%8]],.3,g*.75,-.35))
for at,ch,d in((DROP,(('contrabass','D2'),('tuba','D2'),('trombone','D3'),('trombone','A3'),('horn','D4'),('horn','F4'),('cellos','A3'),('violins','D5')),1.35),
               (DROP+2*B,(('contrabass','Bb1'),('tuba','Bb1'),('trombone','Bb2'),('trombone','F3'),('horn','D4'),('horn','Bb3'),('cellos','F3'),('violins','F5')),1.5)):
    for i,(a,p) in enumerate(ch): ev.append((at,a,p,d,.85,(-1)**i*.35))
ev+=[(9.92,'violins_trem','A5',1.36,.35,-.3),(9.92,'contrabass','D2',1.36,.35,0)]
for a,p in(('contrabass','D2'),('tuba','D2'),('trombone','D3'),('trombone','Eb3'),('horn','D4'),('horn','Ab3')): ev.append((SLAM,a,p,.55,1.,0))
mus=np.asarray(S.render(ev,D),'f8'); mus=np.pad(mus,((0,max(0,N-len(mus))),(0,0)))[:N]
ir=R.standard_normal((int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.6)[:,None]; ir=np.stack([lp(ir[:,i],4200) for i in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x,w: x+w*np.stack([fftconvolve(x[:,i],ir[:,i])[:N] for i in(0,1)],1)
mus=rev(mus,.35); mus/=np.abs(mus).max()
per=np.zeros((N,2))
def boom(f=48,d=1.6,k=1.): u=np.arange(int(d*SR))/SR; return np.tanh(1.8*np.sin(2*np.pi*(f*u+f*.9*.05*(1-np.exp(-u/.05))))*np.exp(-u*3.2*k))+.25*lp(R.standard_normal(len(u)),900)*np.exp(-u*22)
for at,g in((0,.55),(4.96,.45),(DROP,.95),(DROP+2*B,.7),(SLAM,1.25)):
    put(per,boom(),at,g); 
    try: put(per,S.hit('bass_drum',None,g if g<1 else 1.),at,.6*g)
    except Exception as e: print('bass_drum',e)
u=np.arange(int(1.9*SR))/SR; put(per,bp(R.standard_normal(len(u)),300,3500)*(u/1.9)**3,DROP-1.9,.22)          # air rush into the drop
u=np.arange(int(1.2*SR))/SR; put(per,bp(R.standard_normal(len(u)),300,2500)*(u/1.2)**4,SLAM-1.2,.16)
per=rev(per,.22)
fol=np.zeros((N,2))
def heart(at,g):
    for d,k in((0,1.),(.17,.7)): u=np.arange(int(.3*SR))/SR; put(fol,np.sin(2*np.pi*(52*u+1.2*(1-np.exp(-u/.02))))*np.exp(-u*16)*(1-np.exp(-u*300)),at+d,g*k)
at=.6
while at<SLAM-.25: heart(at,np.interp(at,[0,7,9.9,11],[.30,.35,.75,.9])); at+=np.interp(at,[0,5,9,11.2],[1.24,.93,.7,.46])
def squish(d=.2):                                  # wet step: band noise in short grains with a falling centre
    n=int(d*SR); y=np.zeros(n)
    for _ in range(16):
        i=int(abs(R.normal(0,.35))*n*.7)%n; m=int(R.uniform(.006,.03)*SR); f=R.uniform(350,1900); e=np.hanning(m); g=np.sin(2*np.pi*np.cumsum(np.linspace(f*1.3,f*.6,m))/SR)*e; k=min(m,n-i); y[i:i+k]+=g[:k]*R.uniform(.2,1)
    return lp(y+.5*bp(R.standard_normal(n),250,1300)*np.exp(-np.arange(n)/SR*22),2600)
for i,at in enumerate(np.arange(1.24,6.6,B)): put(fol,squish(),at,.10,(-1)**i*.35)
def breath(at,d,g,inh):
    n=int(d*SR); u=np.arange(n)/n; x=R.standard_normal(n); e=np.sin(np.pi*u**(.7 if inh else .5))**1.5
    put(fol,(bp(x,500,1500)+.6*bp(x,1700,3000)*(1 if inh else .4)+.8*bp(x,150,420))*e,at,g)
for at,d,g,i in((.15,1.4,.13,1),(2.3,1.7,.08,0),(4.6,1.5,.10,1),(6.4,1.2,.10,0),(8.5,1.3,.12,1),(9.95,1.15,.17,1)): breath(at,d,g,i)
n=int(1.1*SR); u=np.arange(n)/SR; put(fol,bp(np.sin(2*np.pi*np.cumsum(70+40*u+8*gaussian_filter1d(R.standard_normal(n),900)*60)/SR)**15*(1-u/1.1),120,1500),.25,.06)   # jaw creak
put(fol,squish(.12),SLAM-.01,.5); put(fol,squish(.3),SLAM+.02,.3)
fol=rev(fol,.12)
mix=.62*mus+.50*per+.62*fol
duck=1-.55*np.clip(np.interp(t,[9.8,10.2,11.2,11.27],[0,1,1,0]),0,1); mix=.62*mus*duck[:,None]+.50*per+.62*fol
mix*=np.interp(t,[0,.02,SLAM-.10,SLAM-.03,SLAM-.005,12.4,D],[0,1,1,.05,1,.8,0])[:,None]
mix*=10**(np.interp(t,[0,.8,1.3,4.6,5.2,6.4,7.2],[0,0,6,5.5,2,3,0])/20)[:,None]
mix=np.tanh(mix*1.3); sf.write('work/mix.wav',mix/np.abs(mix).max()*.9,SR); sf.write('work/stem_mus.wav',mus*.6,SR); sf.write('work/stem_fol.wav',fol*.6,SR)
q=[round(float(20*np.log10(np.sqrt((mix[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9)),1) for a in range(13)]; print('rms/s',q)
