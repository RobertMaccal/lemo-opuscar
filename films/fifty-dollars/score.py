"""Original score, written for the cut and played by recorded orchestra samples -> out/score.wav (library venv).
Every section starts on a picture cue (audio/cues.json); its beats are divided to land on the next one."""
import sys,json,os; HERE=os.path.dirname(os.path.abspath(__file__)); LIB=os.path.join(HERE,'..','..'); sys.path.insert(0,LIB); os.chdir(HERE)
import numpy as np,soundfile as sf
from core.audio import sampler as S; from core.audio.sfx import SR
from scipy.signal import butter,sosfilt
S.seed(4); Q=json.load(open('audio/cues.json')); DUR=Q['DUR']; q=lambda k:Q[k]
WET,DRY,SYN=[],[],np.zeros((int(SR*(DUR+4)),2))
def n(t,i,p,d,v,pan=0,g=1.,wet=True,**k): (WET if wet else DRY).append(dict(t=max(0,t),inst=i,pitch=p,dur=d,vel=v,pan=pan,gain=g,**k))
def beats(a,b,bpm,div=1): m=max(1,round((b-a)*bpm/60/div))*div; return np.linspace(a,b,m+1)
def add(x,t,g=1.):
    i=max(0,int(t*SR)); x=x if x.ndim==2 else x[:,None].repeat(2,1); m=min(len(x),len(SYN)-i); SYN[i:i+m]+=x[:m]*g
hz=lambda p:440*2**((S.midi(p)-69)/12)
def sub(t,p,d,g,at=.05,rel=.5):   # deep sine with soft harmonics, felt more than heard
    a=np.arange(int((d+rel)*SR))/SR; f=hz(p); x=np.sin(2*np.pi*f*a)+.45*np.sin(4*np.pi*f*a+.3)+.22*np.sin(6*np.pi*f*a); add(x*np.clip(a/at,0,1)*np.clip((d+rel-a)/rel,0,1)**1.5,t,g)
def pad(t,ps,d,g,at=1.,rel=1.2,cut=900):   # warm detuned saw bed under the strings
    a=np.arange(int((d+rel)*SR))/SR; o=np.zeros((len(a),2)); r=np.random.default_rng(int(t*100))
    for p in ps:
        for j in range(5): f=hz(p)*2**(r.uniform(-9,9)/1200); ph=(a*f+r.uniform())%1; x=2*ph-1; pn=r.uniform(.2,.8); o+=x[:,None]*[1-pn,pn]
    o=sosfilt(butter(2,cut,'lp',fs=SR,output='sos'),o,axis=0); add(o*(np.clip(a/at,0,1)**1.4*np.clip((d+rel-a)/rel,0,1)**1.4)[:,None],t,g/len(ps)/3)
def boom(t,g=1.,big=False):
    n(t,'gran_cassa','hit',2.5,.95,0,1.1*g); n(t,'toms','low_mallet',1.5,.9,-.2,.7*g); a=np.arange(int(2.4*SR))/SR; x=np.sin(2*np.pi*np.cumsum(40*(1+1.5*np.exp(-a*17)))/SR)*np.exp(-a*(1.7 if big else 2.6)); add(np.tanh(1.6*x),t,.30*g)
def brass(t,ch,d,v,g=1.):   # the wall of low brass
    for p in ch[:2]: n(t,'trombone',p,d,v,-.25,.5*g,attack=.04); n(t,'tuba',p,d,v,.15,.5*g,attack=.04) if S.midi(p)<50 else None
    for p in ch[1:]: n(t,'horn',p,d,v,.3,.55*g,attack=.05)
def strings(t,ps,d,v,g=1.,at=.5):
    I=['contrabass','cellos','violas','violins','violins']
    for i,p in enumerate(ps): m=S.midi(p); ins='contrabass' if m<43 else 'cellos' if m<54 else 'violas' if m<62 else 'violins'; n(t,ins,p,d,v,{'contrabass':.3,'cellos':.25,'violas':.05,'violins':-.3}[ins],.55*g,attack=at,release=.9)
def organ(t,ps,d,g=1.,at=.25,soft=False):
    n(t,'organ_pedal',ps[0],d,.8,0,.55*g,attack=at,release=.8)
    for p in ps[1:]: n(t,'organ_soft' if soft else 'organ',p,d,.8,.0,.24*g,attack=at,release=.8)
def pno(t,p,d,v,g=1.,pan=-.05): n(t,'upright',p,d,v,pan,g,release=.6)
def swell(t0,t1,g=1.): n(max(0,t1-2.6),'sus_cymbal','cresc',2.7,.6,.2,.30*g)
# ---- 1 the gift: one enormous chord, then the theme alone
g=q('gift'); boom(.0,1.0,True); organ(0,['D2','D3','A3','D4','F4'],g-.1,1.0,.03); brass(0,['D2','D3','A3','F4'],g*.75,.8,.8); strings(0,['D2','A2','D4','F4','A4'],g-.1,.7,.8,.08); sub(0,'D1',g-.3,.12)
M=q('mv_'); boom(g,.8); organ(g,['A#1' if False else 'A#2','F3','D4','F4'],M-g-.35,.55,.1,True); strings(g,['A#2','F3','D4','A#4'],M-g-.35,.5,.7,.2); b=beats(g,M,80,4)
for i,p in enumerate(['D5','F5','A5','G5']): 
    if i<len(b)-1: pno(b[i],p,1.6,.55,.8)
swell(g,M)
# ---- 2 the night out: a running pulse, a new chord on every place
CH=[('D2','D3',['D4','F4','A4','D5']),('A#2','A#2',['D4','F4','A#4','D5']),('F2','F3',['C4','F4','A4','C5']),('C2','C3',['E4','G4','C5','E5'])]
E=[q('mv_'),q('re_'),q('ar_'),q('fa_'),q('go_')]
for k in range(4):
    lo,ce,up=CH[k]; b=beats(E[k],E[k+1],264); L=len(b)-1; w=.75+.10*k
    boom(b[0],.55); sub(b[0],lo if S.midi(lo)<40 else 'A#1',(E[k+1]-E[k])*.9,.055*w); strings(E[k],[lo,ce,up[0],up[2]],E[k+1]-E[k],.5,.42*w,.1)
    for i in range(L):
        n(b[i],'cellos_spic',ce if i%4!=3 else S.midi(ce)+(7 if k!=1 else 7),.3,.75 if i%4==0 else .5,.25,.62*w,False); n(b[i],'violins_spic',up[[0,2,1,2,3,2,1,2][i%8]],.3,.7 if i%4==0 else .45,-.3,.42*w,False)
        if i%2==0: n(b[i],'contrabass_pizz',lo,.6,.7,.3,.6*w)
        if i%4==0: n(b[i],'toms','low_mallet',.8,.55,-.15,.36*w)
        if i%4==2: n(b[i],'frame_drum','large',.6,.5,.2,.30*w)
    n(b[0],'horn',up[0],E[k+1]-E[k],.6,.3,.42*w,attack=.1); n(b[0],'horn',up[1],E[k+1]-E[k],.6,.35,.32*w,attack=.1)
swell(0,E[4],1.1)
# ---- 3 gone: the pulse falls down the stairs and dies
H=q('hm'); b=beats(E[4],H,240); boom(E[4],.95,True); L=len(b)-1; dn=['D5','C5','A4','G4','F4','E4','D4','C4','A3','G3','F3','E3','D3','C3','A2','G2','F2','E2','D2']
strings(E[4],['D2','D3','A3','F4'],H-E[4]-.6,.55,.6,.05); organ(E[4],['D2','A3','D4'],H-E[4]-.8,.45,.05,True)
for i in range(L):
    p=dn[min(len(dn)-1,int(i*len(dn)/L))]; m=S.midi(p); n(b[i],'violins_spic' if m>=57 else 'cellos_spic',p,.3,.6*(1-.6*i/L),-.2,.5*(1-.7*i/L),False)
# ---- 4 at the table: almost nothing. a piano, a held breath
def table(a,b_,prog,v,g=1.,mel=True):
    b=beats(a,b_,27); 
    for i in range(len(b)-1):
        lo,ch,me=prog[i%len(prog)]; d=b[i+1]-b[i]; pno(b[i],lo,d*1.3,v*.8,.8*g,-.2); strings(b[i]-.1*(i>0),[lo]+ch[:2],d+.3,.32,.40*g,.9)
        for j,p in enumerate(ch): pno(b[i]+d*(.0+.012*j),p,d*1.2,v*.7,.55*g)
        if mel: [pno(b[i]+d*f,p,1.6,v,.85*g,.08) for f,p in me]
P=[('D2',['A3','D4','F4'],[(.25,'A4'),(.5,'D5'),(.75,'F5')]),('A#1',['F3','A#3','D4'],[(.25,'F4'),(.5,'A#4'),(.75,'D5')]),('F2',['A3','C4','F4'],[(.25,'A4'),(.5,'C5'),(.75,'A4')]),('C2',['G3','C4','E4'],[(.25,'G4'),(.5,'C5'),(.75,'E5')]),('G2',['A#3','D4','G4'],[(.25,'G4'),(.5,'A#4')]),('A2',['E3','A3','C#4'],[(.25,'E4'),(.5,'A4')])]
table(H,q('ez'),P,.42); b=beats(q('ez'),q('so'),150)
for i in range(len(b)-1): n(b[i],'violas_pizz' if i%2 else 'cellos_pizz',['D3','A3','F4','A3','D4','A3'][i%6],.6,.5,.1,.6)
swell(0,q('so'),1.0)
# ---- 5 the work: a clock that will not stop, and everything piling on top of it
a,z=q('so'),q('tn'); C5=[('D2',['D4','A4'],['D3','A3','D4']),('D2',['D4','A#4'],['D3','A#3','D4']),('A#1',['D4','A#4'],['A#2','F3','D4']),('F2',['F4','C5'],['F2','C4','F4']),('G2',['D4','A#4'],['G2','D4','G4']),('A2',['E4','C#5'],['A2','E4','A4'])]
cu=[q('so'),q('br_'),q('un'),q('hb'),q('bb'),q('ev'),z]
for k in range(6):
    lo,os_,br=C5[k]; b=beats(cu[k],cu[k+1],400,4); L=len(b)-1; w=.45+.125*k; d=cu[k+1]-cu[k]
    boom(cu[k],.55+.10*k,k>3); sub(cu[k],lo if S.midi(lo)<41 else 'G1' if lo=='G2' else 'A1',d,.05+.017*k,.08,.1); organ(cu[k],[lo]+br[1:],d,.25+.13*k,.25,k<3); strings(cu[k],[lo,br[1],br[2]]+([S.name(S.midi(os_[1])+0)] if k>1 else []),d+.1,.45+.09*k,.45+.10*k,.25)
    if k>=2: brass(cu[k],br,d*.92,.5+.09*k,.35+.13*(k-2))
    for i in range(L):
        ac=i%4==0; n(b[i],'violins_spic',os_[0] if i%4 in(0,1,3) else os_[1],.2,.75 if ac else .45,-.3,.50*w+.1,False); n(b[i],'claves',None,.1,.35 if ac else .2,.35,.05+.02*k,False)
        if i%2==0: n(b[i],'cellos_spic',br[0],.25,.8 if ac else .5,.25,.8*w,False)
        if ac: n(b[i],'toms','low_mallet',.8,.6+.05*k,-.15,.55*w); 
        if k>3 and i%8==6: n(b[i],'gran_cassa','hit',1.,.7,.1,.5*w)
        if k>3 and i%2==0: n(b[i],'violins_trem',S.midi(os_[1])+(0 if k==4 else 0),.35,.6,-.35,.18)
swell(0,z-.02,1.8); n(z-1.4,'gran_cassa','roll_fast',1.4,.8,0,.6)
# ---- 6 home again: one low note after all that noise, then the piano finds the theme
boom(z,.7,True); sub(z,'D1',2.2,.07,.02,1.2); N_=q('no_'); table(z+.15,N_,[P[0],P[1],P[2],P[5]],.40,.95)
# ---- 7 "No": strings rise under him
K=q('hu'); strings(N_,['D2','A2','D4','F4'],(K-N_)*.5,.5,.7,.15); strings(N_+(K-N_)*.5,['G2','D3','A#3','G4'],(K-N_)*.5+.1,.55,.8,.3); b=beats(N_,K,140)
for i in range(len(b)-1): n(b[i],'cellos_pizz',['D3','A3'][i%2] if i<len(b)//2 else ['G2','D3'][i%2],.6,.45,.2,.5)
# ---- 8 the embrace: cellos sing, piano beneath
I_=q('eb'); b=beats(K,I_,64,4); L=len(b)-1; CP=[('A#1',['F3','D4']),('F2',['C4','A3']),('C2',['G3','E4']),('D2',['A3','F4'])]; ME=['D4','F4','A4','A4','C5','A4','G4','F4','G4','A4','E4','G4','A4','C5','D5']
for k in range(4):
    t0,t1=K+(I_-K)*k/4,K+(I_-K)*(k+1)/4; lo,ch=CP[k]; strings(t0,[lo]+ch,t1-t0+.25,.42+.05*k,.62+.08*k,.45); pno(t0,lo,3,.5,.9,-.2)
    for j,p in enumerate(ch+[S.midi(ch[0])+12]): pno(t0+(t1-t0)*(j+1)/4,p,2,.42,.6,.05)
i=0
while i<L: d=(2 if i%4==0 else 1); d=min(d,L-i); n(b[i],'cellos',ME[i%len(ME)],b[i+d]-b[i]+.1,.62,.12,.95,attack=.09,release=.5); i+=d
swell(0,I_,1.2)
# ---- 9 he sees his father in the sun: everything
ln,tt,sb,rm=q('ln'),q('tt'),q('sb'),q('rm'); mid=q('cm')
def full(t0,t1,lo,ch,top,v,g,drums=True):
    d=t1-t0; boom(t0,.9*g,True); organ(t0,[lo]+ch,d,.85*g,.12); brass(t0,[ch[0],ch[1],ch[2]],d*.95,v,.62*g); strings(t0,[lo]+ch+[top],d+.15,v,.95*g,.12); n(t0,'violins',S.midi(top),d+.1,v,-.25,.6*g,attack=.1); sub(t0,lo if S.midi(lo)<40 else S.midi(lo)-12,d,.10*g,.05,.2)
    if drums:
        b=beats(t0,t1,200)
        for i in range(len(b)-1): n(b[i],'violins_spic',ch[[0,2,1,2][i%4]] if S.midi(ch[0])>=55 else S.midi(ch[[0,2,1,2][i%4]])+12,.25,.6,-.3,.35*g,False); i%4==0 and n(b[i],'toms','low_mallet',.9,.75,-.1,.6*g)
full(I_,mid,'A#1',['A#2','F3','D4'],'F5',.72,.85); full(mid,ln,'F2',['F3','C4','A4'],'A5',.85,1.05)
strings(ln,['G2','D3','A#3'],tt-ln+.1,.35,.6,.3); [pno(ln+(tt-ln)*f,p,2.2,.45,.8) for f,p in((0,'G2'),(.02,'D4'),(.3,'A#4'),(.6,'G4'))]; swell(0,tt,1.0)
full(tt,sb,'A2',['A2','E3','C#4'],'A4',.62,.72,False)
strings(sb,['A#1','F3','D4','A#4'],rm-sb+.1,.55,.95,.25); pno(sb,'A#1',3,.55,.9,-.2); [pno(sb+(rm-sb)*f,p,2,.5,.8) for f,p in((.2,'D4'),(.4,'F4'),(.6,'A#4'),(.8,'D5'))]; swell(0,rm,1.8)
full(rm,DUR+.6,'D2',['D3','A3','F#4'],'D5',.92,1.12,False); n(rm+.02,'horn','F#4',DUR-rm,.85,.3,.6,attack=.06); n(rm+(DUR-rm)*.35,'violins','F#5',(DUR-rm)*.65+.5,.85,-.3,.7,attack=.25); pad(rm,['D3','A3','F#4'],DUR-rm,.10,.3)
pad(so:=q('so'),['D2','A2'],z-so,.085,(z-so)*.8,.05,600); pad(K,['A#2','F3','D4'],I_-K,.05,1.5)
if __name__=='__main__':
    w=S.render(WET,DUR+4,master=False); d=S.render(DRY,DUR+4,master=False); L=len(w); SYN=SYN[:L] if len(SYN)>=L else np.vstack([SYN,np.zeros((L-len(SYN),2))])
    x=S.room(w+d*.55,size=.82,mix=.36,damp=.45)+S.room(d*.6,size=.5,mix=.2)+SYN; x=x[:int(DUR*SR)]; sf.write('out/score.wav',np.float32(x/np.abs(x).max()*.9),SR)
    R=lambda a,b:round(float(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1); K_=['hook','gift','mv_','fa_','go_','hm','ez','so','un','bb','ev','tn','no_','hu','eb','ln','tt','sb','rm']; print(len(WET)+len(DRY),'notes',[(k,R(q(k),q(k2) if k2 else DUR)) for k,k2 in zip(K_,K_[1:]+[None])])
