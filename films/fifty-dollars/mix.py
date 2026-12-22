"""voice (if it is there) + score + effects -> out/mix.wav (library venv). Effects are made from noise and tuned thuds, no pings."""
import sys,json,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..')); os.chdir(HERE)
import numpy as np,soundfile as sf
from core.audio import sfx as X
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000; Q=json.load(open('audio/cues.json')); DUR=Q['DUR']; N=int(SR*DUR); q=lambda k:Q[k]; db=lambda d:10**(d/20); T=np.arange(N)/SR; rg=np.random.default_rng(3)
f_=lambda x,a,b,k='bp':sosfilt(butter(2,[a,b] if k=='bp' else a,k,fs=SR,output='sos'),x,axis=0); lv=lambda x,d:x*db(d)/np.sqrt((x**2).mean()+1e-12)
F=np.zeros((N,2))
def put(x,t,g=0,pan=0):
    x=np.asarray(x,float); x=x if x.ndim==2 else x[:,None]*[1-max(0,pan),1+min(0,pan)]; i=max(0,int(t*SR)); m=min(len(x),N-i); F[i:i+m]+=x[:m]*db(g)
def bed(a,b,lo,hi,g,wob=.25,fi=.15,fo=.2):   # moving air / room tone
    n=int((b-a)*SR); x=f_(rg.standard_normal((n,2)),lo,hi); t=np.arange(n)/SR; w=1+wob*np.sin(2*np.pi*t*.31+a)*np.sin(2*np.pi*t*.13+1); put(lv(x,-20)*(w*np.clip(t/fi,0,1)*np.clip((b-a-t)/fo,0,1))[:,None],a,g)
def rush(t0,t1,f0,f1,g,peak=.8):
    n=int((t1-t0)*SR); x=rg.standard_normal((n,2)); a=np.arange(n)/n; o=lv(f_(x,f0*.6,f0*1.8),-20)*(1-a)[:,None]+lv(f_(x,f1*.6,f1*1.8),-20)*a[:,None]; put(o*np.where(a<peak,(a/peak)**2.4,((1-a)/(1-peak))**1.6)[:,None],t0,g)
def paper(t,g=0,d=.16,pan=0):   # a note moving: a few soft crackles
    n=int(d*SR); a=np.arange(n)/SR; x=f_(rg.standard_normal(n),1100,5200); e=sum(np.exp(-((a-c)/w)**2)*v for c,w,v in [(rg.uniform(.01,d*.8),rg.uniform(.004,.016),rg.uniform(.4,1)) for _ in range(6)]); put(lv(x*e,-24),t,g,pan)
def thud(t,f,g,d=.22,grit=.5): a=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*np.cumsum(f*(1+.8*np.exp(-a*60)))/SR)*np.exp(-a*22)+grit*f_(rg.standard_normal(len(a)),500,2600)*np.exp(-a*55); put(x*.5,t,g)
def scrape(t,d,g): n=int(d*SR); a=np.arange(n)/n; put(lv(f_(rg.standard_normal(n),900,4200)*np.sin(np.pi*a)**1.5*(1+.6*np.sign(np.sin(a*170))*rg.uniform(.4,1,n)),-24),t,g)
g=q('gift'); [paper(.15+i*.13,-3,pan=-.2) for i in range(5)]; paper(1.7,2,.35); rush(g-.55,g+.03,300,1500,-7); [paper(g+.1+i*.19,-5+rg.uniform(-3,2),.14,rg.uniform(-.7,.7)) for i in range(13)]; bed(g,q('mv_'),180,900,-19)
rush(q('mv_')-.4,q('mv_'),500,2200,-14); n=int((q('re_')-q('mv_'))*SR); a=np.arange(n)/SR; put(lv(f_(rg.standard_normal(n),700,2600)*(.25+np.clip(np.sin(2*np.pi*24*a),0,1)**6),-30),q('mv_'),0)   # projector
for k,(lo,hi,v) in zip(('re_','ar_','fa_'),((250,1100,-17),(150,700,-18),(300,1500,-16))): rush(q(k)-.22,q(k)+.02,600,2400,-15); bed(q(k),q({'re_':'ar_','ar_':'fa_','fa_':'go_'}[k]),lo,hi,v,.6,.05,.1)
go,hm=q('go_'),q('hm'); d=hm-go; [paper(go+(i+.6)/9.6*d*.86,1,.2,.1*i-.2) for i in range(9)]; [rush(go+(i+.6)/9.6*d*.86,go+(i+.6)/9.6*d*.86+.32,500,1500,-20,.4) for i in range(9)]; bed(go,hm,160,800,-18)
bed(hm,q('so'),70,320,-24,.1,.5,.5); hd=q('hd'); dp=q('bf')-hd; paper(hd+dp*.5,3,.35)
rush(q('so')-.7,q('so')+.03,220,1300,-7,.92); bed(q('so'),q('tn'),160,700,-15,.6)
br,un=q('br_'),q('un'); p=(un-br)/2
for i in range(2): scrape(br+i*p+p*.18,p*.22,-7); thud(br+i*p+p*.46,120,1); thud(br+i*p+p*.46+.045,240,-9,.1)
def steps(t0,t1,rate,ph0,g): 
    k=0
    while True:
        t=t0+(k/2+ph0)/rate; k+=1
        if t>t1-.05: break
        thud(t,85,g,.16,.8); put(lv(f_(rg.standard_normal(int(.09*SR)),1500,5000)*np.hanning(int(.09*SR)),-30),t+.015,0)
steps(un,q('hb'),.82,.12,-8); steps(q('ev'),q('tn'),1.15,.12,-13); [thud(q('hb')+.05+i*.86,46,3-i*.5,.4,.02) or thud(q('hb')+.25+i*.86,42,-1,.4,.02) for i in range(4) if .05+i*.86<q('ev')-q('hb')]   # heartbeat
rush(q('tn')-.6,q('tn'),240,1500,-6,.96); bed(q('tn'),q('eb'),70,320,-23,.1,.4,.5); pu=q('pu'); paper(pu+(q('fs')-pu)*.5,4,.4); paper(q('lk_')+.05,-1,.25); X_=lv(f_(rg.standard_normal(int(.55*SR)),250,1500)*np.hanning(int(.55*SR)),-24); put(X_,q('hu')+.1,-1)   # cloth
rush(q('eb')-.6,q('eb')+.03,220,1400,-8,.94); bed(q('eb'),q('ln'),160,700,-15,.6); steps(q('eb'),q('ln'),.80,.12,-9); bed(q('ln'),q('tt'),220,1100,-13,.9,.3,.4); paper(q('ln')+.5,-3,.3); paper(q('ln')+1.4,-5,.3); thud(q('tt')+.05,90,-9,.2,.4); paper(q('tt')+.02,0,.2)
bed(q('tt'),q('rm'),70,320,-23,.1); rush(q('rm')-.7,q('rm')+.03,220,1500,-7,.94); bed(q('rm'),DUR,140,600,-15,.5,.3,.6)
M,_=sf.read('out/score.wav'); M=np.vstack([M,np.zeros((max(0,N-len(M)),2))])[:N].astype(float); hasv=os.path.exists('audio/voice.wav'); act=np.zeros((N,1)); V=np.zeros(N)
c=np.sqrt(sosfiltfilt(butter(1,.9,'lp',fs=SR,output='sos'),(M**2).mean(1)).clip(1e-10)); M*=((c/np.percentile(c,75))**-.38).clip(.6,2.2)[:,None]   # quiet parts stay audible on a phone
if hasv:
    v,sr=sf.read('audio/voice.wav'); assert sr==SR; V[:min(N,len(v))]=v[:N]; e=np.sqrt(sosfiltfilt(butter(1,1.1,'lp',fs=SR,output='sos'),V**2).clip(1e-9)); V=V*np.clip((e/np.percentile(e,70))**-.55,.6,2.); V=lv(V,-19.5); V=f_(np.tanh(V*1.35)/1.35,75,0,'hp')
    env=np.sqrt(sosfiltfilt(butter(1,6,'lp',fs=SR,output='sos'),V**2).clip(0)); act=sosfiltfilt(butter(1,2.2,'lp',fs=SR,output='sos'),np.clip(env/db(-27),0,1)).clip(0,1)[:,None]
M=f_(M,34,0,'hp'); M-=.35*f_(M,75,0,'lp'); M+=.55*f_(M,2600,0,'hp')   # less rumble, more air
M=lv(M,-23 if hasv else -18); M-=sosfiltfilt(butter(1,[900,4200],'bp',fs=SR,output='sos'),M,axis=0)*.45*act; M*=db(-4.5*act); F*=db(-3*act)*db(-2)
Y=V[:,None]+M+F; Y[-int(.03*SR):]*=np.linspace(1,0,int(.03*SR))[:,None]; pk=np.abs(Y).max(); Y=np.tanh(Y*1.05)/1.05 if pk>.9 else Y; sf.write('out/mix.wav',Y,SR,subtype='PCM_24')
R=lambda x,a,b:round(float(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9))); print('voice' if hasv else 'NO VOICE','peak',round(pk,2)); print('t voice music fx',[(i,R(V,i,i+4),R(M,i,i+4),R(F,i,i+4)) for i in range(0,int(DUR)-3,4)])
P=np.abs(np.fft.rfft(M.mean(1)))**2; fr=np.fft.rfftfreq(N,1/SR); print('music bands dB',{f'{a}-{b}':round(float(10*np.log10(P[(fr>=a)&(fr<b)].sum()/P.sum())),1) for a,b in((20,60),(60,120),(120,300),(300,900),(900,4000),(4000,16000))})
dd=np.abs(np.diff(M,axis=0)).max(1); print('largest sample jump',round(float(dd.max()),3))
