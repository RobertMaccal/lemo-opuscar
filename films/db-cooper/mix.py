"""voice + score + effects -> out/mix.wav (run with the library venv).  Score: take 1, with take 2's full-orchestra finale from 46 s."""
import subprocess,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000; DUR=54.0; N=int(SR*DUR)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
db=lambda d:10**(d/20); T=np.arange(N)/SR; ip=lambda *p:np.interp(T,[a for a,_ in p],[b for _,b in p])[:,None]
def at(x,t,off=0,L=None,g=0,fi=.01,fo=.05):
    x=x[int(off*SR):]; x=x[:int(L*SR)] if L else x; x=x.copy(); n=len(x); a=np.arange(n)/SR; x*=(np.clip(a/fi,0,1)*np.clip((n/SR-a)/fo,0,1))[:,None]*db(g); o=np.zeros((N,2)); i=int(t*SR); m=min(n,N-i); o[i:i+m]=x[:m]; return o
lv=lambda x,d: x*db(d)/np.sqrt((x**2).mean()+1e-12)
def eq(x,lo=None,hi=None): 
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
rg=np.random.default_rng(3)
def noise(t0,t1,f0,f1,g,peak=.7):   # airy move, no pitch
    n=int((t1-t0)*SR); x=rg.standard_normal((n,2)); a=np.arange(n)/n; k=24; o=np.zeros((n,2)); 
    lo=sosfilt(butter(2,[f0*.6,f0*1.8],'bp',fs=SR,output='sos'),x,axis=0); hi=sosfilt(butter(2,[f1*.6,f1*1.8],'bp',fs=SR,output='sos'),x,axis=0); o=lv(lo,-20)*(1-a)[:,None]+lv(hi,-20)*a[:,None]; e=np.where(a<peak,(a/peak)**2.4,((1-a)/(1-peak))**1.6); return at(o*e[:,None],t0,g=g)
def boom(t,g,f=46,L=1.6):
    a=np.arange(int(L*SR))/SR; ph=2*np.pi*np.cumsum(f*(1+1.3*np.exp(-a*16)))/SR; x=np.sin(ph)*np.exp(-a*2.6); x+=.35*sosfilt(butter(2,240,'lp',fs=SR,output='sos'),rg.standard_normal(len(a)))*np.exp(-a*13)*4; return at(np.tanh(x*1.4)[:,None].repeat(2,1)*.5,t,g=g,fo=.4)
v,sr=sf.read('audio/voice.wav'); assert sr==SR,sr; v=v if v.ndim==1 else v.mean(1); V=np.zeros(N); V[:min(N,len(v))]=v[:N]; g_=np.sqrt(sosfiltfilt(butter(1,1.1,'lp',fs=SR,output='sos'),V**2).clip(1e-9)); V=V*np.clip((g_/np.percentile(g_[:int(52*SR)],70))**-.55,.6,2.0); V=lv(V,-19.5); V=np.tanh(V*1.35)/1.35
V=eq(V,75); 
W=json.load(open('audio/words.json'))
# rms-following duck
env=np.sqrt(sosfiltfilt(butter(1,6,'lp',fs=SR,output='sos'),V**2).clip(0)); act=np.clip(env/db(-27),0,1); act=sosfiltfilt(butter(1,2.2,'lp',fs=SR,output='sos'),act).clip(0,1)[:,None]
m1,m2=rd('music1.mp3'),rd('music2.mp3'); M=at(m1,0,0,46.02,fo=.5)*db(ip((0,-6),(5.5,-5),(6.4,5),(9,10),(11.9,11),(12.1,6),(13,10),(15.8,11),(16.3,8),(19.7,10),(19.95,-1),(20.6,5),(22,8),(27.8,9),(28.02,-3),(29,4),(32,3),(34,1),(36,-2),(38,-3),(40,-1),(41.5,9),(42.5,14),(46,16)))+at(m2,45.98,47.02,8.0,g=-3.5,fi=.02,fo=2.6)
b,a_=None,None; mid=sosfiltfilt(butter(1,[900,4200],'bp',fs=SR,output='sos'),M,axis=0); M=M-mid*.42*act   # room for the voice
M*=db(-5*act)
w,l,j,h,r,ice=rd('wind.mp3'),rd('latch.mp3'),rd('jets.mp3'),rd('heli.mp3'),rd('river.mp3'),rd('ice.mp3'); w=lv(w,-20);h=lv(h,-20);r=lv(eq(r,120),-20);ice=lv(ice,-20)
F=at(w,0,0,6.5,-11,fo=.35)*db(ip((0,-3),(2.6,0),(3.3,5),(6.5,5)))+at(w,6.4,8,1.7,-15,.1,.2)+at(eq(w,None,420),8.0,2,20.0,-19,.3,.3)+at(ice,10.62,.3,1.3,-13,.05,.4)+at(l,19.36,1.85,2.1,-1)+at(j,30.1,.35,3.2,-15,.2,.9)+at(eq(w,None,900),28.0,4,4.1,-14,.05,.2)+at(w,33.80,10,3.25,-14,.1,.06)*db(ip((33.8,-6),(34.6,0),(36,5),(37,6)))+at(h,37.0,6.5,4.0,-12,.15,.5)+at(r,40.85,2,5.2,-14,.3,.3)+at(w,46.0,12,4.1,-18,.1,.3)+at(w,52.2,16,1.8,-12,.25,.02)
F+=noise(2.62,3.36,300,1400,-4)+noise(6.0,6.44,250,900,-12,.9)+noise(11.55,12.0,900,2600,-19)+noise(14.7,15.35,700,1800,-20)+noise(27.5,28.06,200,900,-8,.92)+noise(35.4,36.06,220,1500,-6,.95)+noise(51.9,52.34,260,900,-14,.9)
F+=boom(.0,-7)+boom(3.30,-9)+boom(20.0,-5)+boom(18.46,-12,40)+boom(28.04,-10)+boom(36.04,-4,38,2.2)+boom(46.02,-8)+boom(52.30,-9,42,1.6)
F*=db(-3.2*act)
X=V[:,None].repeat(2,1)+M*db(1.2)+F*db(-2); X[-int(.03*SR):]*=np.linspace(1,0,int(.03*SR))[:,None]; X/=max(1,np.abs(X).max()/.98); sf.write('out/mix.wav',X,SR,subtype='PCM_24')
R=lambda x,a,b:round(float(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1)
print('sec  voice  music+fx'); Q=M*db(1.2)+F*db(-2); print([(i,R(V,i,i+2),R(Q,i,i+2)) for i in range(0,54,2)])
