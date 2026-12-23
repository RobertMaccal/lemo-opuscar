"""Score + foley for SLAM, all synthesised. Every time comes from src/timeline.js."""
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
B=5/12
# ---- music -------------------------------------------------------------
def lead(notes,t0,g=.16,duty=.25,step=B/2,echo=True,pan=.1):
    t=t0
    for m,l in notes:
        if m:
            x=pulse(m,l*step*.94,duty,.004,dec=.25,sus=.6);put(mus,x,t,g,pan)
            if echo:put(mus,flt(x,None,2600),t+.75*B,g*.30,-.5);put(mus,flt(x,None,1700),t+1.5*B,g*.13,.5)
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

b=lambda n:(n+2*(n>=21.5)+2*(n>=24.5)+2*(n>=44.5)+(n>=50.5)+(n>=69.5))*B   # same warp as timeline.js
# the motif is what four fingers play when they land on the pillar: A C E D#
FNG=(69,72,76,75)
for m,h in zip(FNG,H['fing']):put(mus,pulse(m,.30,.25,dec=.12,sus=.35),h,.20);put(mus,pulse(m+12,.2,.125,dec=.06,sus=.1),h,.07,.3);put(mus,tri(m-24,.2),h,.24)
drums(0,8);bassline(45,0,4,.28);bassline(41,b(4),2,.26);bassline(43,b(6),2,.26)
lead([(76,1),(75,1),(76,2),(72,2),(69,2)],b(2),.11,.25,B/4)
# getting comfy: a silly, bouncy tune
lead([(81,1),(0,1),(84,1),(81,1),(77,1),(0,1),(81,1),(77,1),(79,1),(0,1),(83,1),(79,1),(86,1),(83,1),(79,1),(83,1)],b(4),.12,.5,B/4)
for i in range(4):put(mus,bell((93,96,95,98)[i],.4,.6),b(4+i)+B/2,.07,.4)
# wait: slide down, then a cold stab
t=T(B);put(mus,pulse(84,B,.5)*0+np.sin(2*np.pi*np.cumsum(f(84)*2**(-t/B*1.2))/SR)*.4*np.minimum(1,(B-t)/.02),b(8),.22)
for m in(56,62,65,71,75):put(mus,pulse(m,.45,.25,.01,dec=.25,sus=.4),H['see'],.10)
put(mus,kick(1.1),H['see'],.6)
n=T(H['hush']-b(10));put(mus,flt(np.sin(2*np.pi*np.cumsum(110*2**(n/n[-1]*1.6))/SR)+.5*np.sign(np.sin(2*np.pi*np.cumsum(55*2**(n/n[-1]*1.6))/SR)),60,2500)*(n/n[-1])**1.2,b(10),.16)
for i in range(7):put(mus,snare(.25+.1*i),b(10)+i*.075,.30)
# scream: everything at once
bassline(45,b(15),3,.34,(0,12,0,12,0,12,0,12));drums(b(15),3,1.1,1,1);arp([81,84,87,90,93,90,87,84],b(15),3,.09,B/8,.25);pad([57,63,66,72],b(15),3*B,.07,3500)
# replay: drone and the motif at quarter speed
t=T(6*B+.1);put(mus,flt(np.sin(2*np.pi*55*t)+.7*np.sin(2*np.pi*110.4*t)+.4*np.sin(2*np.pi*164.8*t*1.003),40,900)*np.minimum(1,t/.4)*np.minimum(1,(t[-1]-t)/.4),b(18),.12)
lead([(69,1),(72,1)],b(18),.09,.5,B*.75)
for m in(57,63,69,72):put(mus,pulse(m,.8,.25,.004,dec=.4,sus=.3),H['snap'],.08)
# after the snap: the motif crawls back in and winds up
q=C['throb'];lead([(57,1),(60,1),(64,1),(63,1),(69,1),(72,1),(76,1),(75,1)],q-2*B-.0,.15,.25,B/4)
bassline(33,q-2*B,2,.30,(0,0,12,0,0,12,1,13));put(mus,kick(1.),q-2*B,.6);put(mus,kick(.9),q-B,.5)
for i in range(8):put(mus,snare(.2+.08*i),q-B+i*B/8,.26,.2)
put(fol,sweep(2*B,300,4200,1.),q-2*B,.2)
# own heartbeat: a fat, comic half-time
for i in range(5):
    p=b(22)+i*B;put(mus,tri(33+(0,0,7,5,7)[i],.34,.5),p,.42);put(mus,kick(1.25),p,.75);put(mus,snare(.8),p+B/2,.30)
lead([(81,1),(80,1),(81,1),(80,1),(77,1),(76,1),(75,2),(0,1),(75,1),(76,4),(74,1),(73,1),(74,1),(73,1),(70,2)],b(22),.10,.125,B/4)
# theatre: tight groove, then six screws climb the scale
drums(b(25),9,.85,.8,.9);bassline(45,b(25),3,.26);bassline(41,b(28),2,.26);bassline(43,b(30),3.5,.28,(0,0,12,0,0,12,0,12))
lead([(69,1),(0,1),(72,1),(0,1),(76,1),(75,1),(72,1),(0,1),(69,1),(72,1),(76,2)],b(25),.10,.125,B/4);pad([60,64,69],b(25),b(3),.035);pad([60,65,69],b(28),b(2),.05)
for m,h in zip((79,83,84,88,91,95),H['runs']):put(mus,bell(m,1.,1),h,.21);put(mus,pulse(m,.2,.25,dec=.1,sus=.2),h,.14);put(mus,tri(m-36,.25),h,.32);put(mus,kick(.9),h,.45)
for i in range(8):put(mus,snare(.2+.09*i),b(32.5)+i*B/8,.30,.2)
pad([60,64,67,72],H['lock'],1.0,.09,3800);put(mus,tri(36,.7,.8),H['lock'],.42);put(mus,kick(1.1),H['lock'],.7);lead([(91,1),(96,3)],H['lock'],.12,.25,B/4)
pad([57,60,65,69],b(34),b(1.5),.055,2200);pad([59,62,67,74],b(35.5),b(1.5),.06,2800);bassline(41,b(34),1.5,.2);bassline(43,b(35.5),1.5,.22)
for i in range(4):put(mus,bell((84,88,91,95)[i],.8,.7),H['ok']+i*B/4,.10,(-.4,.4)[i%2])
# the level: a tune of its own; one more layer per week
LV=[(37,2,45,(69,72,76)),(39,2,41,(69,72,77)),(41,2,43,(67,71,74)),(43,3.5,40,(68,71,76)),(44.5,1.5,45,(69,72,76)),(46,2,48,(67,72,76)),(48,1.25,41,(69,72,77)),(49.25,2.75,43,(67,71,79))]
for i,(a,d,r,ms) in enumerate(LV):
    bassline(r,b(a),d,.27,(0,12,0,12,7,12,0,12));arp([m+12 for m in ms]+[ms[1]+12],b(a),d,.05+.006*i,B/4);pad(ms,b(a),d*B+.04,.03+.005*i,1500+350*i)
drums(b(37),5,.9,.7,.8);drums(b(42),6,.7,.5,.6);drums(b(46),6,1,1,1)
lead([(81,2),(88,1),(86,1),(84,2),(83,1),(84,1),(81,3),(77,1),(81,2),(84,2),(83,2),(79,1),(83,1),(86,2)],b(37),.105,.25,B/4)
lead([(84,2),(83,2),(81,1),(83,1),(80,2),(76,2),(80,2),(81,3),(80,1),(76,2),(80,2),(83,2),(86,1)],b(42),.09,.5,B/4)
for m,h in zip((72,74,76,77,79,81,83,84),H['bone']):put(mus,pulse(m,.3,.25,dec=.15,sus=.4),h,.16);put(mus,bell(m+12,.9,1),h,.16);put(mus,kick(.8),h,.4)
for k,m in enumerate((84,88,91,96)):put(mus,pulse(m,.12 if k<3 else .34,.5,dec=.2,sus=.6),H['clear']+k*B/6,.13)
for m in(48,60,64,67,72):put(mus,pulse(m,.36,.25,.003,dec=.3,sus=.4),H['clear'],.07)
# rehab march
drums(b(51),5,.9,.9,.9);bassline(48,b(51),2,.27);bassline(41,b(53),1,.27);bassline(43,b(54),2,.27)
for m,h in zip((72,76,79,83),H['fists']):put(mus,pulse(m,.32,.25,dec=.15,sus=.4),h,.17);put(mus,bell(m+12,.7),h,.13)
lead([(0,2),(76,1),(74,1)],b(51),.09,.5,B/4)
# same door: the opening again
for i,m in enumerate(FNG):put(mus,pulse(m,.22,.25,dec=.12,sus=.35),H['land']+i*.1,.17);put(mus,tri(m-24,.15),H['land']+i*.1,.22)
drums(b(56),4,1,.9,1);bassline(45,b(56),2.5,.28);bassline(44,b(58.5),1.5,.30)
for i in range(6):put(mus,snare(.3+.1*i),b(58.5)+i*B/4,.3)
for m in(60,64,67,72,76):put(mus,pulse(m,.5,.25,.003,dec=.3,sus=.4),H['slam2']+.03,.085)
lead([(84,1),(88,1),(91,3)],H['slam2']+.05,.14,.25,B/4)
# finale: the motif in C major
FM=[(72,2),(76,2),(79,2),(77,2),(76,1),(77,1),(79,2),(84,4)]
drums(b(62),9,1,1,1);bassline(48,b(62),2,.31);bassline(41,b(64),2,.31);bassline(45,b(66),2,.31);bassline(43,b(68),3,.31);lead([(m+12 if m else 0,l) for m,l in FM],b(62),.16,.25,B/4);lead([(81,2),(84,2),(88,2),(86,2),(83,2),(86,2),(91,3),(88,1),(86,2),(83,2)],b(66),.16,.25,B/4)
for a,ms in((62,(60,64,67)),(64,(60,65,69)),(66,(60,64,69)),(68,(59,62,67))):pad(ms,b(a),b(2),.06,3200);arp([m+24 for m in ms],b(a),2,.045,B/4)
for m in(36,48,60,64,67,72,79):put(mus,pulse(m,.62,.25,.003,dec=.3,sus=.35),H['end'],.08,(m%5-2)*.2)
put(mus,kick(1.1),H['end'],.75);put(mus,snare(1),H['end'],.45);put(mus,bell(96,1.2),H['end'],.2)
# ---- ambience --------------------------------------------------------------
def bed(x,a,z,g,fi=.1,fo=.15):
    n=int((z-a)*SR);x=x[:n]*np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n-np.arange(n))/SR/fo);put(amb,x,a,g,-.25);put(amb,np.roll(x,911),a,g,.25)
bed(flt(nz(5),80,700)*(.8+.2*np.sin(2*np.pi*.4*T(5))),0,4.7,.06);bed(flt(nz(4),80,700),b(56),b(60.5),.05)
bed(flt(np.sign(np.sin(2*np.pi*100*T(4))),80,700)*.5,7.6,H['snap']-.18,.04);bed(flt(np.sign(np.sin(2*np.pi*100*T(4))),80,700)*.5,b(34.5),b(37),.03)
for i in range(6):
    p=b(25)+.1+i*2*B
    if p<b(34):put(amb,np.sin(2*np.pi*988*T(.08))*np.minimum(1,(.08-T(.08))/.02),p,.05,.5)
bed(flt(nz(8),60,420)*(1+.5*np.sin(2*np.pi*1.2*T(8))),b(37),b(51),.07)
# ---- foley -----------------------------------------------------------------
def tap(p,m=1,g=.5):put(fol,flt(nz(.03),500,4500)*np.exp(-T(.03)*150),p,g);put(fol,ring([310*m,560*m],.12,40),p,g*.6)
for i,h in enumerate(H['fing']):tap(h,1+.12*i)
def beep(p,m,g=.13,d=.09):put(fol,pulse(m,d,.5,dec=.05,sus=.5),p,g,.5)
for i in range(5):beep(max(.02,i*1.0),(81,81,84,86,93)[i],.10+.02*i)
def squeak(p,a,z,d=.13,g=.10):
    t=T(d);put(fol,flt(np.sin(2*np.pi*np.cumsum(np.linspace(a,z,len(t)))/SR)*(1+.6*np.sign(np.sin(2*np.pi*95*t))),300,5000)*np.sin(np.pi*t/d),p,g,-.2)
for i in range(4):squeak(b(4)+.05+i*.21,420+80*(i%2),620-60*(i%2),.16,.09)
for i,(m) in enumerate((88,91,88,93,91)):put(fol,pulse(m,.03,.5),b(4)+.1+i*.13,.025,-.7)
put(fol,sweep(.35,300,1400,.8),H['push']-.2,.22,-.4);tap(H['push'],.6,.7)
t=T(1.0);cr=flt(np.sign(np.sin(2*np.pi*np.cumsum(70+50*t)/SR))*(.5+.5*np.sin(2*np.pi*31*t)),200,1800);put(fol,cr*np.minimum(1,t/.05)*np.minimum(1,(1-t)/.2),H['push']+.05,.05,-.3)
put(fol,pulse(96,.1,.125),H['see'],.10)
for p in(b(10)+.05,b(10)+.33):put(fol,sfx.norm(sfx.heartbeat()),p,.55)
put(fol,sweep(H['hush']-b(10),250,2600,1.),b(10),.22)
def doorslam(s,g=1):
    put(fol,kick(1.7),s,1.15*g);t=T(.45);put(fol,np.sin(2*np.pi*(52*t+1.4*(1-np.exp(-30*t))))*np.exp(-t*8),s,.9*g)
    put(fol,flt(nz(.12),200,3500)*np.exp(-T(.12)*38),s,1.0*g);put(fol,ring([182,331,574,903,1490],.7,9),s+.004,.55*g);put(fol,ring([2100,3170],.12,45),s+.045,.35*g,.2)
    for i in range(5):put(fol,flt(nz(.03),900,5000)*np.exp(-T(.03)*120),s+.07+i*.035,.22*g*(1-i*.15),-.3)
s=H['slam'];doorslam(s)
put(fol,flt(nz(.10),1100,11000)*np.exp(-T(.10)*45),s+.012,.95);put(fol,flt(nz(.25),350,2600)*np.exp(-T(.25)*18)*(.6+.4*np.sign(np.sin(2*np.pi*43*T(.25)))),s+.05,.6)   # crunch
t=T(1.15);put(fol,np.sin(2*np.pi*3150*t)*np.minimum(1,t/.1)*np.exp(-t*1.4),s+.12,.045)                                                       # ears ringing
for i in range(3):put(fol,kick(1.0),s+.42+i*.27,.55)
tt=T(1.28);w=560+330*np.minimum(1,tt*2.4)+45*np.sin(2*np.pi*17*tt)+120*np.maximum(0,tt-.75);v=np.zeros_like(tt);ph=np.cumsum(w)/SR      # chip scream
for n in range(1,14):v+=np.sin(2*np.pi*n*ph)*(np.exp(-((n*760-1000)/480)**2)+.6*np.exp(-((n*760-2800)/700)**2)+.1)
put(fol,v*np.minimum(1,tt/.03)*np.minimum(1,(1.28-tt)/.1)*(1-.25*tt),C['scream']-.03,.21)
def scan(a,d,g=.12):
    t=T(d);put(fol,np.sin(2*np.pi*np.cumsum(500+900*t/d)/SR)*np.sin(np.pi*t/d)*(.7+.3*np.sign(np.sin(2*np.pi*30*t))),a,g);put(fol,sweep(d,900,5000,.5),a,g*.8)
put(fol,sweep(.14,5000,400,.8),C['replay'],.3);scan(H['scan'][0],.55,.15);scan(H['scan2'][0],B,.13);scan(H['beam'],.5,.15);scan(H['beamEnd']-.45,.45,.12)
s=H['snap'];put(fol,flt(nz(.09),1200,12000)*np.exp(-T(.09)*55),s,1.2);put(fol,flt(nz(.35),400,3500)*np.exp(-T(.35)*16),s+.018,.7);put(fol,kick(1.5),s,1.0);put(fol,ring([640,1130,1770],.25,26),s,.5)
for i in range(8):put(fol,ring([900+rng.random()*1500],.07,60),s+.15+rng.random()*.5,.14,rng.random()*1.4-.7)
for i in range(5):   # balloon throb
    t=T(.3);put(fol,np.sin(2*np.pi*np.cumsum(150+130*np.exp(-t*14))/SR)*np.exp(-t*9),b(22)+i*B,.5);squeak(b(22)+i*B+.02,500,900,.12,.09)
for p in(b(25)+.40,b(25)+.34):put(fol,ring([1420,2310,3870],.3,16),p,.35,.3)
for i in range(4):put(fol,flt(nz(.015),2500),b(25)+.42+i*.045,.32,.3)
put(fol,kick(1.1),H['seat'],.6);put(fol,flt(nz(.08),500,4000)*np.exp(-T(.08)*50),H['seat'],.85);put(fol,bell(88,1.),H['seat']+.03,.2)
put(fol,sweep(B,3000,700,.6),H['plate']-B,.14);put(fol,ring([659,1318,2210,3340,4700],1.1,5),H['plate'],.7);put(fol,kick(1.1),H['plate'],.75)
def lock(p,g=1,m=1):put(fol,ring([1760*m,2640*m,3951*m],.4,12),p,.40*g);put(fol,flt(nz(.012),2000),p,.8*g);put(fol,kick(.7),p,.4*g)
for i,p in enumerate(H['runs']):
    t=T(.17);dr=np.sign(np.sin(2*np.pi*np.cumsum(170+(260+40*i)*t/.17)/SR));put(fol,flt(dr,250,4200)*np.minimum(1,t/.02),p-.17,.085,.3);lock(p,.8,1+.07*i)
put(fol,ring([523,784,1047,1568,2093],1.,4),H['lock'],.5);put(fol,bell(96,.6),H['ok'],.2);put(fol,bell(103,.9),H['ok']+.09,.2);put(fol,sweep(.3,300,5000,.8),b(37)-.28,.2)
LAND=[H['drop0']+.26+(H['dropN']-H['drop0']-.26)*(i/11)**.86 for i in range(12)]
PEN=(57,60,62,64,67,69,72,74,76,79,81,84)
for i,p in enumerate(LAND):put(fol,kick(.75),p,.42);put(fol,flt(nz(.05),250,2200)*np.exp(-T(.05)*70),p,.5);put(fol,pulse(PEN[i]+12,.09,.5,dec=.04,sus=.2),p,.11,.5*np.sin(i*2));put(fol,pulse(PEN[i]+24,.03,.5),p-.08,.03)
def blip(p,m,g=.1,pan=0):
    t=T(.09);put(fol,np.sin(2*np.pi*np.cumsum(f(m)*(1+.8*t/.09))/SR)*np.exp(-t*28),p,g,pan)
for y in range(8):blip(H['soft']+y*B/2,64+y*2,.24,y*.2-.7)
for i in range(8):blip(b(44)+i*B/2,52+i%3*3,.10,.5*(-1)**i)
for y,p in enumerate(H['bone']):put(fol,sweep(.22,900+200*y,6000,.7),p,.17);put(fol,flt(nz(.03),1500,8000)*np.exp(-T(.03)*110),p,.5);lock(p,.35,1.1+.05*y)
for i in range(8):put(fol,bell(96+(0,4,7,12)[i%4]+(12 if i>3 else 0)*0,.5),H['clear']+.3+i*.045,.07,i*.25-.9)
for i,p in enumerate(H['fists']):squeak(p-.14,380+90*i,700+110*i,.15,.12);tap(p,.8,.35)
for i in range(4):tap(H['land']+i*.1,1+.12*i,.42)
D3=(H['slam2']-H['land'])/3
for i in range(3):beep(H['land']+i*D3,(84,86,93)[i],.14)
put(fol,sweep(H['slam2']-.1-H['swing'],250,2600,1.),H['swing'],.2);put(fol,sweep(.16,3500,900,1.1,.5),H['yank']-.02,.42,.3);squeak(H['yank'],700,1500,.1,.1)
doorslam(H['slam2'],.8);put(fol,bell(91,.8),H['slam2']+.12,.15)
put(fol,ring([2093,3136],.7,5),H['beam']+.62,.16);put(fol,ring([2093,3136,4186],.6,6),H['end'],.2)
for i in range(5):put(fol,sweep(.16,900,1900,.6),H['beamEnd']+.25+i*B,.08,(-.4,.4)[i%2])
# ---- mix -------------------------------------------------------------------
g=np.ones(len(mus))
def duck(a,z,v,at=.02,re=.2):
    t=np.arange(len(g))/SR;e=np.clip(np.minimum((t-a+at)/at,(z+re-t)/re),0,1);np.minimum(g,1-(1-v)*e,out=g)
duck(H['slam'],C['scream']-.05,.0,.005,.03);duck(C['scream'],C['replay']-.1,.6);duck(H['snap'],H['snap']+.2,.35);duck(H['plate'],H['plate']+.15,.5);duck(H['slam2'],H['slam2']+.02,.3)
mix=mus*g[:,None]*.95+fol*.85+amb
def silence(a,z):
    t=np.arange(len(mix))/SR;e=np.clip(np.minimum((t-a)/.02,(z-t)/.002),0,1);mix[:]*=(1-e)[:,None]
silence(H['hush'],H['slam']);silence(H['snap']-.17,H['snap']);silence(H['slam2']-.05,H['slam2'])
mix=mix[:N];n=int(.10*SR);mix[-n:]*=np.linspace(1,0,n)[:,None]
mix=flt(mix.T,28).T;mix=np.tanh(mix*1.25/np.percentile(np.abs(mix),99.7)*.62);mix*=.9/np.abs(mix).max()
os.makedirs(os.path.join(HERE,'out'),exist_ok=True);sf.write(os.path.join(HERE,'out/mix.wav'),mix,SR)
for a in range(0,33):s=mix[a*SR:(a+1)*SR];print(a,round(20*np.log10(np.sqrt((s**2).mean())+1e-9),1),end=' | ')
for nme,q in(('mus',mus*g[:,None]*.95),('fol',fol*.85)):print('\n'+nme,[round(20*np.log10(np.sqrt((q[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9)) for a in range(33)])
S=np.abs(np.fft.rfft(mix.mean(1)))**2;F=np.fft.rfftfreq(N,1/SR);print({k:float(round(10*np.log10(S[(F>=a)&(F<z)].sum()/S.sum()),1)) for k,a,z in(('low',20,120),('lowmid',120,500),('mid',500,2500),('high',2500,16000))})
