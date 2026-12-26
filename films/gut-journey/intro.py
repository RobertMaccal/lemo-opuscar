"""3 s of lead-in outside the mouth + small wet details, in front of work/mix.wav -> work/mix_full.wav"""
import sys,os,numpy as np,soundfile as sf
sys.path.insert(0,os.path.abspath('../../core/audio')); import sampler as S
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import gaussian_filter1d
SR=S.SR; PRE=3.; m,_=sf.read('work/mix.wav'); n0=int(PRE*SR); D=len(m)/SR+PRE; R=np.random.default_rng(6); L=int(9*SR); t=np.arange(L)/SR; o=np.zeros((L,2))
def bp(x,a,b): return sosfiltfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def put(x,at,g,pan=0.): i=int(at*SR); x=np.c_[x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)]*1.2; k=min(len(x),L-i); o[i:i+k]+=g*x[:k]
mu=np.asarray(S.render([(.05,'contrabass','D2',3.3,.30,0),(.9,'cellos','A2',2.4,.26,.25),(1.3,'violas','D3',2.0,.24,-.25),(1.7,'violins_trem','A5',1.6,.20,-.4),(2.0,'violins_trem','Bb5',1.3,.20,.4)],6.),'f8')[:L]; e=np.interp(np.arange(len(mu))/SR,[0,.5,2.7,3.,3.35],[0,.25,1,1,0])[:,None]; mu=mu/np.abs(mu).max()*e; o[:len(mu)]+=.16*mu
room=np.stack([sosfiltfilt(butter(2,260,fs=SR,output='sos'),R.standard_normal(L)) for _ in(0,1)],1); o+=room*.035*np.interp(t,[0,.3,2.8,4.2],[0,1,1,0])[:,None]
def breath(at,d,g,b):
    n=int(d*SR); u=np.arange(n)/n; x=R.standard_normal(n); w=1+.35*gaussian_filter1d(R.standard_normal(n),700)*37; put((bp(x,300,900)+.55*bp(x,900,2400)*b+.9*bp(x,110,330))*np.sin(np.pi*u**.55)**1.6*w,at,g)
breath(.15,2.3,.075,.35); breath(2.75,1.2,.05,1.)
def tick(at,g,pan,f=1900):                          # a thread of saliva letting go
    n=int(.05*SR); u=np.arange(n)/SR; put(np.sin(2*np.pi*np.cumsum(f*(1+9*u))/SR)*np.exp(-u*110)+.5*bp(R.standard_normal(n),1200,5000)*np.exp(-u*160),at,g,pan)
for a_,g,p in((1.25,.035,-.3),(2.65,.05,.35),(3.95,.045,.4),(4.70,.035,.45)): tick(a_,g,p); tick(a_+.035,g*.5,p,1300)
for a_ in(.75,1.9,2.2,3.4,4.3): 
    for _ in range(5): tick(a_+abs(R.normal(0,.05)),.012*R.uniform(.4,1),R.uniform(-.5,.5),R.uniform(500,1500))
y=np.zeros((n0+len(m),2)); y[n0:]=m; y[:L]+=o; sf.write('work/mix_full.wav',np.clip(y,-.99,.99),SR); print('rms/s',[round(float(20*np.log10(np.sqrt((y[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9)),1) for a in range(10)],len(y)/SR,np.abs(y[:L]).max())
