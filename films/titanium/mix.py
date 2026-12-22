"""Score + foley for TITANIUM, all synthesised. Every time comes from src/timeline.js."""
import json,os,subprocess,sys
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt
HERE=os.path.dirname(os.path.abspath(__file__));LIB=os.environ['LIB'];sys.path.insert(0,os.path.join(LIB,'core/audio'))
import sfx
SR=sfx.SR;assert SR in(44100,48000)
X=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {readFileSync as r} from 'fs';const m=await import('data:text/javascript,'+encodeURIComponent(r(process.argv[1],'utf8')));console.log(JSON.stringify({H:m.HIT,C:m.CUT,D:m.DUR}))",os.path.join(HERE,'src/timeline.js')]))
H,C,DUR=X['H'],X['C'],X['D'];N=int(SR*DUR)
rng=np.random.default_rng(7)
mus=np.zeros((N+SR*4,2));fol=np.zeros_like(mus);amb=np.zeros_like(mus)
def put(b,x,at,g=1,pan=0):
    i=int(round(at*SR));
    if i<0 or i>=len(b):return
    x=x[:len(b)-i];b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2);b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def flt(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
def pulse(m,d,duty=.25,vib=0,a=.004,dec=None,sus=1,det=0):
    t=T(d);w=f(m)*(1+vib*np.sin(2*np.pi*5.5*t)*np.clip(t*4-.6,0,1)+det);ph=np.cumsum(np.broadcast_to(w,t.shape))/SR
    k=np.arange(1,int(min(24,9500/f(m)))+1);y=np.zeros_like(t)          # band-limited
    for n in k:y+=np.sin(np.pi*n*duty)/n*np.cos(2*np.pi*n*ph)
    e=np.minimum(1,t/a)*np.minimum(1,(d-t)/.012)
    if dec:e*=sus+(1-sus)*np.exp(-t/dec)
    return y*e*.8
def tri(m,d,dec=.4):
    t=T(d);p=(f(m)*t)%1;y=np.round((np.abs(p-.5)*4-1)*7.5)/7.5
    return flt(y,None,2600)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.01)*np.exp(-t/dec*.5)
def kick(v=1):
    t=T(.28);return v*np.sin(2*np.pi*(48*t+ (150/28)*(1-np.exp(-28*t))))*np.exp(-t*13)+v*.25*rng.standard_normal(len(t))*np.exp(-t*300)
def snare(v=1):
    t=T(.2);return v*(.55*flt(rng.standard_normal(len(t)),1200,9000)*np.exp(-t*22)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*30))
def hat(v=1,d=.05):
    t=T(d*4);return v*.35*flt(rng.standard_normal(len(t)),7000)*np.exp(-t/d)
def bell(m,d=1.2,v=1):
    t=T(d);return v*sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-t*q) for r,a,q in((1,1,3.5),(2.01,.4,6),(3.9,.22,11)))*.5
def ring(freqs,d,dec,v=1):
    t=T(d);return v*sum(np.sin(2*np.pi*F*t+i)*np.exp(-t*dec*(1+i*.35))/(1+i*.45) for i,F in enumerate(freqs))*.35
def nz(d):return rng.standard_normal(int(d*SR))
def sweep(d,a,b,v=1,q=.25):
    n=int(d*SR);x=nz(d);out=np.zeros(n);B=512
    for i in range(0,n,B):
        c=a*(b/a)**(i/n);s=max(0,i-2048);seg=sosfilt(butter(2,[c*(1-q),min(c*(1+q),SR*.45)],'band',fs=SR,output='sos'),x[s:i+B]);out[i:i+B]=seg[i-s:i-s+min(B,n-i)]
    return out*v
B=.5
# ---- music -------------------------------------------------------------
def lead(notes,t0,g=.16,duty=.25,step=B/2,echo=True,pan=.1):
    t=t0
    for m,l in notes:
        if m:
            x=pulse(m,l*step*.94,duty,.004,dec=.25,sus=.6);put(mus,x,t,g,pan)
            if echo:put(mus,flt(x,None,2600),t+.375*B*2*.5,g*.32,-.5);put(mus,flt(x,None,1700),t+.375*B*2,g*.16,.5)
        t+=l*step
def bassline(root,t0,beats,g=.30,pat=(0,0,12,0,0,12,7,12)):
    for i in range(int(beats*4)):put(mus,tri(root+pat[i%len(pat)],B/4*.92,.25),t0+i*B/4,g*(1.1 if i%4==0 else .8))
def drums(t0,beats,k=1,s=1,h=1):
    for b in range(int(beats)):
        if k:put(mus,kick(k),t0+b*B,.55)
        if s and b%2:put(mus,snare(s),t0+b*B,.42)
        for j in range(4):
            if h:put(mus,hat(h*(1 if j==2 else .5),.045 if j!=2 else .09),t0+(b+j/4)*B,.34,.25)
def pad(ms,t0,d,g=.05,cut=1800):
    for i,m in enumerate(ms):
        x=pulse(m,d,.5,.002,a=.25,det=(i%2-.5)*.004)+pulse(m,d,.5,.002,a=.25,det=-.003);put(mus,flt(x,150,cut),t0,g,(-.6,.6,-.2,.3)[i%4])
def arp(ms,t0,beats,g=.08,step=B/4,duty=.125):
    for i in range(int(beats*B/step)):
        x=pulse(ms[i%len(ms)],step*1.5,duty,dec=.08,sus=.12);put(mus,x,t0+i*step,g,.6*np.sin(i*1.1));put(mus,flt(x,None,3000),t0+i*step+.375,g*.4,-.6*np.sin(i*1.1))
# motif: D F A G | minor. Later the same shape in F major.
MOT=[(74,2),(77,1),(81,3),(79,1),(77,1)];MOT2=[(76,2),(77,1),(74,3),(0,1),(73,1)]
bassline(38,0,4);bassline(34,2,2);bassline(36,3,2);drums(0,7.5);lead(MOT,0);lead([(74,2),(77,1),(82,3),(81,1),(79,1)],2);pad([62,65,69],0,2);pad([58,65,70],2,1);pad([60,64,70],3,.95,.06,2600)
for i in range(8):put(mus,snare(.3+.09*i),3.5+i*B/8,.35)
# x-ray: drone, motif slowed down
t=T(3.6);put(mus,flt(np.sin(2*np.pi*73.4*t)+.6*np.sin(2*np.pi*110.3*t)+.4*np.sin(2*np.pi*146.8*t*1.004),50,900)*np.minimum(1,t/.8)*np.minimum(1,(3.6-t)/1.),7,.10)
lead([(74,3),(77,2),(81,3)],7.25,.10,.5,B/2)
for m in(62,68,74,77):put(mus,pulse(m,.5,.25,.012,dec=.2,sus=.5),9.02,.10)
lead([(86,1),(85,1),(86,1),(85,1),(82,1),(80,1)],9.0,.07,.125,.12)
# theatre: monitor + tight bass
bassline(38,10.5,3,.2);pad([62,65,69],10.5,2,.035)
drums(12.5,6.5,.8,.7,.8);bassline(38,12.5,4,.28);bassline(34,14.5,3,.28);bassline(38,16,3.5,.28);lead(MOT,12.5,.10,.125);lead(MOT2,16,.10,.125);pad([58,62,65],14.5,1.5,.05)
bassline(38,18,8,.20,(0,None,0,None) if 0 else (0,0,0,12))
for b in range(8):
    for j in range(2):put(mus,hat(.6),18+b*B+j*B/2,.3,.3)
    if b%2==0:put(mus,kick(.6),18+b*B,.5)
pad([57,62,65],20,2.0,.04,1200)
# the screw run IS the melody
for m,h in zip((74,77,81,84,86,89,93),H['runs']):put(mus,bell(m,1.,1),h,.20);put(mus,pulse(m,.22,.25,dec=.1,sus=.2),h,.13);put(mus,tri(m-36,.3),h,.34);put(mus,kick(.9),h,.5)
for i in range(16):put(mus,snare(.15+.05*i),24+i/16,.32,.2)
pad([53,60,65,69],25,1.1,.09,3500);put(mus,tri(41,.9,.8),25,.4);put(mus,kick(1),25,.6);lead([(89,1),(93,1),(96,3)],25,.12,.25,B/4)
pad([58,62,65,69],26,2.0,.05,2200)
for i in range(4):put(mus,bell((86,89,93,89)[i],.9,.7),26.5+i*.25+.0,.09,(-.4,.4)[i%2])
# healing: layers arrive one by one, D minor opens to F major
CH=[(28,2,38,(62,65,69,74)),(30,2,34,(62,65,70,74)),(32,2,41,(65,69,72,77)),(34,1.5,36,(64,67,72,76)),(35.5,1.5,34,(65,70,74,77)),(37,1,36,(67,70,72,76))]
for i,(a,d,r,ms) in enumerate(CH):
    b=d/B;arp([m+12 for m in ms]+[ms[2]+12,ms[1]+12],a,b,.055+.008*i);pad(ms,a,d+.05,.035+.006*i,1400+500*i)
    if i>=1:bassline(r,a,b,.14+.03*i,(0,None,0,12) if 0 else (0,12,0,7))
    if i>=2:drums(a,b,.55+.08*i,.4 if i>2 else 0,.6)
lead([(72,3),(77,1),(81,4),(79,3),(76,1),(72,4)],32.5,.09,.25,B/2*.75);lead([(74,2),(77,2),(82,4),(81,1),(79,1),(76,2)],35.5,.10,.25,.2083)
put(mus,sweep(.95,500,7000,.5),37.05,.14)
# finale
FM=[(77,2),(81,1),(84,3),(82,1)]
bassline(41,38,3.5,.32);drums(38,3.5);lead(FM,38,.17);pad([65,69,72],38,1,.06,3000);pad([60,67,72,76],39,.75,.07,3500)
pad([58,65,70,74],39.75,1.45,.07,1500);arp([89,93,96,101],39.9,2.3,.045,B/4)
for m in(41,53,65,69,72,77):put(mus,pulse(m,.75,.25,.003,dec=.5,sus=.5),41.25,.075,(m%5-2)*.2)
put(mus,kick(1),41.25,.7);put(mus,snare(1),41.25,.45);lead([(81,1),(84,1),(89,4)],41.25,.15,.25,B/4);put(mus,bell(89,1.4),41.5,.2)
# ---- ambience ------------------------------------------------------------
def bed(x,a,b,g,fi=.15,fo=.2):
    n=int((b-a)*SR);x=x[:n]*np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n-np.arange(n))/SR/fo);put(amb,x,a,g,-.25);put(amb,np.roll(x,911),a,g,.25)
wind=lambda d:flt(nz(d),250,1500)*(.7+.3*np.sin(2*np.pi*.45*T(d)+1))
bed(wind(4.4),0,4.3,.07);bed(wind(5),37.7,42.55,.06,.4,.3)
bed(flt(np.sign(np.sin(2*np.pi*100*T(4))),80,700)*.5,5,5.98,.05);bed(flt(np.sign(np.sin(2*np.pi*100*T(4))),80,700)*.5,26.2,28,.03)
for i in range(6):
    p=10.6+i*1.0
    if p<16.5:put(amb,np.sin(2*np.pi*988*T(.09))*np.minimum(1,(.09-T(.09))/.02),p,.05,.5)
bed(flt(nz(8),60,420)*(1+.5*np.sin(2*np.pi*1.2*T(8))),28,35.5,.10)
# ---- foley ---------------------------------------------------------------
for i in range(4):put(fol,sweep(.42,2600,900,.8,.5),.15+i*.98,.16,(-.5,.5)[i%2])       # carves
put(fol,sweep(.9,300,3000,.6),3.05,.16);put(fol,pulse(88,.12,.125),3.36,.12);put(fol,pulse(94,.18,.125),3.48,.12)
crunch=flt(nz(.5),300,6000)*np.exp(-T(.5)*9);put(fol,crunch,H['rock'],.5);put(fol,kick(1.3),H['rock'],.9);put(fol,ring([310,522,870],.4,14),H['rock'],.35)
tt=T(.95);put(fol,np.sin(2*np.pi*np.cumsum(1300*np.exp(-tt*1.3))/SR)*np.minimum(1,tt/.05)*np.minimum(1,(.95-tt)/.1),4.05,.07)
for p in(5.0,5.5):put(fol,sfx.norm(sfx.heartbeat()),p,.6)
for i,p in enumerate((5.3,5.48,5.62,5.73,5.82,5.89,5.94)):put(fol,flt(nz(.05),900,5000)*np.exp(-T(.05)*90),p,.22+.05*i,(-.3,.3)[i%2])
s=H['snap']                                                                       # the break: three layers after a true silence
put(fol,flt(nz(.09),1200,12000)*np.exp(-T(.09)*55),s,1.2);put(fol,flt(nz(.35),400,3500)*np.exp(-T(.35)*16),s+.018,.7);put(fol,kick(1.5),s,1.0);put(fol,ring([640,1130,1770],.25,26),s,.5)
for i in range(9):put(fol,ring([900+rng.random()*1500],.07,60),s+.25+rng.random()*.8,.16,rng.random()*1.4-.7)
def scan(a,d,g=.12):
    t=T(d);put(fol,np.sin(2*np.pi*np.cumsum(500+900*t/d)/SR)*np.sin(np.pi*t/d)*(.7+.3*np.sign(np.sin(2*np.pi*30*t))),a,g);put(fol,sweep(d,900,5000,.5),a,g*.8)
scan(H['color'],.85);scan(H['scan'],.75);scan(H['apex'],.4,.16);scan(H['xray'][1]-.35,.35,.12)
tt=T(1.0);w=640+190*np.sin(np.pi*np.minimum(1,tt*1.6))+30*np.sin(2*np.pi*19*tt);v=np.zeros_like(tt);ph=np.cumsum(w)/SR   # chip scream, two formants
for n in range(1,14):v+=np.sin(2*np.pi*n*ph)*(np.exp(-((n*700-1100)/500)**2)+.6*np.exp(-((n*700-2700)/700)**2)+.1)
put(fol,v*np.minimum(1,tt/.03)*np.exp(-tt*1.9),C['scream']+.05,.20)
put(fol,ring([2093,3136,4186],.6,7),11.6,.16)
for p,g in((12.95,.25),(H['clampClose'],.55)):
    put(fol,ring([1420,2310,3870],.35,16),p,g,.3)
    for i in range(3):put(fol,flt(nz(.015),2500),p+.05+i*.06,.35,.3)
put(fol,flt(nz(.85),150,900)*np.abs(np.sin(2*np.pi*9*T(.85)))*.8,13.55,.13)
put(fol,kick(1.0),H['seat'],.6);put(fol,flt(nz(.08),500,4000)*np.exp(-T(.08)*50),H['seat'],.8);put(fol,bell(86,1.2),H['seat']+.03,.22)
put(fol,sweep(.6,3000,700,.6),16.15,.13);put(fol,ring([523,1244,1980,3120,4410],1.4,4.5),H['plate'],.75);put(fol,kick(1.2),H['plate'],.8)
d0,d1=H['drillOn'],H['drillOff']+.15;t=T(d1-d0+.25);tm=t+d0-.25
load=((tm>d0)&(tm<H['wall1'])|(tm>19.02)&(tm<H['wall2'])).astype(float);load=flt(load,None,12)
fr=300*np.minimum(1,t/.22)*np.minimum(1,np.maximum(0,(t[-1]-t)/.2))*(1-.30*load);ph=np.cumsum(fr)/SR
motor=sum(np.sin(2*np.pi*ph*n)/n**.8 for n in(1,2,3,5,7,11));put(fol,flt(motor,200,5200)*(.5+.5*load)*np.minimum(1,t/.05)*np.minimum(1,(t[-1]-t)/.08),d0-.25,.13,.3)
put(fol,flt(nz(len(t)/SR),1200,6000)[:len(t)]*load,d0-.25,.13,.2)
for p in(H['wall1'],H['wall2']):put(fol,kick(.8),p+.02,.5);put(fol,flt(nz(.05),800,5000)*np.exp(-T(.05)*70),p+.02,.5)
p=H['screwOn'];k=0
while p<H['tight']-.12:                                                              # ratchet climbs in pitch and slows as it bites
    u=(p-H['screwOn'])/1.75;put(fol,flt(nz(.02),1500+2200*u,9000)*np.exp(-T(.02)*200),p,.42,.2);put(fol,ring([420+500*u],.05,60),p,.22,.2);p+=.055+.07*u**3;k+=1
put(fol,flt(np.sin(2*np.pi*np.cumsum(180+260*T(.3)/.3)/SR)*np.sign(np.sin(2*np.pi*47*T(.3))),200,3000),21.62,.12)
def lock(p,g=1,m=1):put(fol,ring([1760*m,2640*m,3951*m],.5,11),p,.40*g);put(fol,flt(nz(.012),2000),p,.8*g);put(fol,kick(.7),p,.4*g)
lock(H['tight'],1.1)
for i,p in enumerate(H['runs']):put(fol,sweep(.22,900,3500,.7),p-.22,.10,.3);lock(p,.7,1+.06*i)
put(fol,ring([523,784,1047,1568,2093],1.2,4),H['lock'],.5)
put(fol,bell(93,.5),26.95,.22);put(fol,bell(98,.9),27.05,.22);put(fol,sweep(.65,300,5000,.8),27.35,.2)
def blip(p,m,g=.1,pan=0):
    t=T(.09);put(fol,np.sin(2*np.pi*np.cumsum(f(m)*(1+.8*t/.09))/SR)*np.exp(-t*28),p,g,pan)
for i in range(13):blip(28.1+i*.09,58+i%5*3,.16,rng.random()-.5)
for i in range(16):put(fol,pulse(81+i%4*5,.05,.5,dec=.02,sus=0),28.75+i*.075,.05,rng.random()-.5)
for i in range(12):blip(30.6+i*.11,48+i*2,.16,rng.random()-.5)
MEL=(77,81,84,86,89,86,84,81)
for i in range(24):put(fol,ring([f(MEL[i%8]),f(MEL[i%8])*2.76],.16,22),32.62+i*.109,.17,.7*np.sin(i));put(fol,flt(nz(.02),1200,5000)*np.exp(-T(.02)*150),32.62+i*.109,.28,.7*np.sin(i))
for i in range(5):blip(32.6+i*.5,79+i*2,.12,(-.4,.4)[i%2])
for i in range(15):put(fol,flt(nz(.05),500,2600)*np.exp(-T(.05)*60),35.65+i*.125,.38,(-.6,.6)[i%2]);blip(35.65+i*.125,52+(i%3)*2,.08,(-.6,.6)[i%2])
for i in range(6):put(fol,bell(89+i*3,.6),37.5+i*.05,.08,i*.2-.5)
put(fol,sweep(.9,1800,1100,.8,.5),38.05,.15);put(fol,sweep(.45,500,3500,.9),H['launch']-.12,.24);put(fol,kick(.8),H['launch'],.4)
put(fol,bell(93,1.2),40.35,.2);put(fol,ring([2093,3136],.9,5),40.35,.18)
put(fol,kick(1.2),H['land'],.7);put(fol,flt(nz(.45),500,6000)*np.exp(-T(.45)*9),H['land'],.4)
# ---- mix: duck music under big foley, hard silences -------------------------
g=np.ones(len(mus))
def duck(a,b,v,at=.02,re=.25):
    t=np.arange(len(g))/SR;e=np.clip(np.minimum((t-a+at)/at,(b+re-t)/re),0,1);np.minimum(g,1-(1-v)*e,out=g)
duck(H['rock'],4.95,0,.005,.01);duck(H['snap'],7.0,.2);duck(H['drillOn'],H['drillOff'],.7);duck(H['plate'],H['plate']+.2,.5);duck(H['xray'][0],41.1,.75)
mix=mus*g[:,None]*.95+fol*.85+amb
def silence(a,b):
    t=np.arange(len(mix))/SR;e=np.clip(np.minimum((t-a)/.02,(b-t)/.002),0,1);mix[:]*=(1-e)[:,None]
silence(H['hush'],H['snap']);silence(22.3,22.5-.22)
mix=mix[:N];n=int(.12*SR);mix[-n:]*=np.linspace(1,0,n)[:,None]
mix=flt(mix.T,28).T;mix=np.tanh(mix*1.25/np.percentile(np.abs(mix),99.7)*.62);mix*=.9/np.abs(mix).max()
os.makedirs(os.path.join(HERE,'out'),exist_ok=True);sf.write(os.path.join(HERE,'out/mix.wav'),mix,SR)
for a in range(0,42,2):s=mix[a*SR:(a+2)*SR];print(a,round(20*np.log10(np.sqrt((s**2).mean())+1e-9),1),end=' | ')
S=np.abs(np.fft.rfft(mix.mean(1)))**2;F=np.fft.rfftfreq(N,1/SR);print();print({k:round(10*np.log10(S[(F>=a)&(F<b)].sum()/S.sum()),1) for k,a,b in(('low',20,120),('lowmid',120,500),('mid',500,2500),('high',2500,16000))})
