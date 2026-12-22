import sys,math,json,numpy as np,cv2,subprocess
from PIL import Image,ImageDraw,ImageFont
from relief import *; from cast import *; from timeline import *
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); lerp=lambda a,b,t:a+(b-a)*t
seg=lambda t,a,b:cl((t-a)/(b-a)); ss=lambda x:x*x*(3-2*x); eo=lambda x:1-(1-x)**3; ei=lambda x:x**3
sg=lambda t,a,b:ss(seg(t,a,b)); mix=lambda A,B,k:tuple(lerp(a,b,k) for a,b in zip(A,B))
WARM=(1.0,.80,.58); DAWN=(1.0,.70,.42); COLD=(.62,.76,1.0); FIRE=(1.0,.50,.20)
def shake(t,amp): return amp*math.sin(t*61)+amp*.6*math.sin(t*97+1),amp*math.cos(t*71)+amp*.5*math.sin(t*113)

MEN=[(140,1015,2.75,0,.02),(395,985,2.8,0,-.04),(655,1010,2.7,1,.03),(905,985,2.8,1,-.03),
     (20,1235,3.6,0,.0),(330,1215,3.7,0,-.06),(735,1245,3.6,1,.04),(1040,1215,3.6,1,-.02)]
def ravine(R,t,duck=0.,up=0.,sun=0.,bursts=()):
    R.slab(par=.5)
    if sun>0: rays(R,540,700,60,1150,34,sun,z=2,h=20,par=.5)
    for bt,bx,by,bs in bursts:
        a=t-bt
        if a>0: rays(R,bx,by,16,380*bs,22,eo(cl(a/.35)),z=4,h=26*math.exp(-a*.5),seed=int(bt*10),jit=.05,par=.5)
    ridge(R,[420,470,640,800,830,790,640,440,380],26,40,70,seed=2,amp=26,par=.7)
    for x,y,h,w,s in ((40,900,640,78,3),(290,960,470,54,8),(790,960,560,60,5),(1010,900,700,82,11)): tree(R,x,y,h,w,s,z=4,par=.7)
    for i,(x,y,s,r) in enumerate(((60,1010,2.0,-.05),(300,960,2.0,.03),(560,980,2.0,-.02),(820,970,2.0,.05),(1010,1010,2.0,-.03))): rifle(R,x,y-40+duck*70,s,r,z=72,par=.92)
    for i,(x,y,s,f,l) in enumerate(MEN):
        front=i>=4; br=math.sin(t*1.7+i*1.3)*1.6; d=duck*(60+18*math.sin(i*2.1))
        lk=l+duck*(.20+.06*math.sin(i*3))-up*(.34+.05*math.sin(i*2.3))*ss(cl(up*1.6-.08*i))
        soldier(R,x,y+br+d,s,bool(f),0,z=60 if front else 34,look=lk,par=1.0 if front else .92,relief=.85)
    ridge(R,[1420,1395,1440,1410,1450,1405,1440,1400,1430],150,46,60,seed=9,amp=30,x0=-700,x1=1800)

def bird_flight(t): return .25+.95*math.sin(t*2*math.pi*2.6)

def shot(t,R0=None,S=1.5):
    k=int(np.searchsorted(CUT,t,'right')-1); k=min(k,5); u=t-CUT[k]; post=dict(expo=1.0,vig=.5); fxs=[]
    if k==0:   # one face, then the whole trapped company
        z=lerp(2.75,1.0,ss(cl((u-1.1)/4.0))); q=(z-1)/1.75
        R=Relief(S,(lerp(540,425,q),lerp(960,1090,q),z,lerp(0,.02,q))); ravine(R,t)
        a=sg(u,-1.2,2.2); lamp=(lerp(1700,1180,a),lerp(300,150,a)+u*8,lerp(230,430,a))
        L=dict(lamp=lamp,key=WARM,power=lerp(1.5,1.6,a),fill=(.055,.075,.12))
    elif k==1: # friendly fire: every burst is a light source
        b=[x for x in BURST if x[0]<=t]; e=0; lamp2=(540,300,300); 
        sh=(0,0)
        for bt,bx,by,bs in b:
            v=math.exp(-(t-bt)*3.0)*bs
            if v>=e*.6: e=v; lamp2=(bx,by,330)
            q=shake(t,15*bs*math.exp(-(t-bt)*5)); sh=(sh[0]+q[0],sh[1]+q[1])
        z=lerp(1.0,1.16,ss(u/3.9)); R=Relief(S,(540+sh[0],lerp(960,900,u/3.9)+sh[1],z,sh[0]*.0006))
        duck=max([0]+[sg(t,x[0]+.04,x[0]+.22)*(1-.55*sg(t,x[0]+.5,x[0]+1.1)) for x in BURST]); ravine(R,t,duck=duck,bursts=b)
        for i,(bt,bx,by,bs) in enumerate(b):   # the stone itself cracks
            g=np.random.default_rng(i+5); n=16; st=np.cumsum(np.stack([g.normal((-1)**i*13,26,n),np.full(n,52)+g.normal(0,14,n)],1),0)+[bx,by+30]
            m=max(2,int(n*eo(cl((t-bt)/.45)))); R.groove(st[:m],6,26,par=.6)
        L=dict(lamp=(1180,150,430),key=mix(WARM,COLD,sg(u,0,1.2)),power=lerp(1.6,.55,sg(u,0,.7)),fill=(.05,.07,.12),lamp2=lamp2,key2=tuple(np.array(FIRE)*2.7*e))
    elif k==2: # the only gold thing in the world
        rel=sg(u,3.45,3.8); fly=ei(cl((u-3.62)/.48)); z=lerp(1.22,1.0,ss(cl(u/4.1)))
        R=Relief(S,(lerp(640,560,ss(cl(u/4.1))),lerp(1080,960,ss(cl(u/4.1))),z,0)); R.slab()
        soldier(R,300,1120+math.sin(t*1.8)*3,7.4,z=14,look=lerp(.20,.10,sg(u,0,1.4))-.42*fly,relief=.8)
        by=1150-1300*fly; P=Pigeon(775+60*fly,by+math.sin(t*3)*2,410,yaw=-.12,pitch=.22+.9*fly,tilt=.15,z=150)
        P.folded(R) if rel<.3 else None
        hd=.10*math.sin(t*2.1)+(.28 if (t%1.3)>.9 else 0)*(1-rel)
        if rel<.3: P.body(R,head=hd)
        else: P.draw(R,lerp(-.2,1.1,rel)-2.0*fly,spread=lerp(.45,1,rel),head=0)
        hand(R,765,1235,1.28,205,open=rel)
        g=sg(u,2.0,3.0); lamp=(lerp(1350,1330,g),lerp(320,420,g),lerp(300,400,g))
        L=dict(lamp=lamp,key=mix(COLD,WARM,sg(u,.2,2.6)),power=lerp(.55,1.55,sg(u,0,2.7)),fill=(.05,.068,.11))
    elif k==3: # the flight: gunfire is carved into the sky, then the fall
        fall=max(0,t-HIT); live=min(t,HIT); X=(live-CUT[3])*900+fall*260; sh=(0,0)
        cy=lerp(1000,860,sg(t,13.4,15.5))+ei(cl(fall/1.9))*560
        q=shake(t,16*math.exp(-fall*5)) if fall>0 else shake(t,1.2*sg(t,14,16.5)); R=Relief(S,(540+X+q[0],cy+q[1],1.0,.03*math.sin(t*1.1)))
        R.slab(par=.35)
        x0=int((X-900)//420)
        ys=lambda i:1420+70*math.sin(i*1.9)+40*math.sin(i*.7+2)
        for i in range(-3,9):
            j=i+int(X*.55//360); tree(R,j*360+90*math.sin(j*5.1),1500+30*math.sin(j),440+130*math.sin(j*2.7),66,abs(j)+20,z=6,par=.55)
        n0=int(X//200)*200; xs=[n0-1000+i*200 for i in range(14)]
        ridge(R,[ys(v/200) for v in xs],26,40,60,x0=xs[0],x1=xs[-1],seed=4,amp=0)
        bx=540+X*1.0+30*math.sin(t*2.3)-fall*30; by=lerp(1290,770,eo(cl((live-13.4)/1.2)))+45*math.sin(live*2.4)+ei(cl(fall/1.75))*900
        best=(0,0,-1); fl=0
        for i,s0 in enumerate([x for x in SHOTS if x<HIT-.12]+[HIT-.10]):
            a=t-s0
            if a<0 or a>2.4: continue
            g=np.random.default_rng(i*7+3); last=s0==HIT-.10
            sx=540+(s0-CUT[3])*900+g.uniform(-330,520); sy=1440
            ang=-math.pi/2+g.uniform(-.42,.42)
            if last:
                tx=540+(HIT-CUT[3])*900+30*math.sin(HIT*2.3); ty=770+45*math.sin(HIT*2.4); d=np.array([tx-sx,ty-sy]); d/=np.linalg.norm(d); full=float(np.hypot(tx-sx,ty-sy))
            else: d=np.array([math.cos(ang),math.sin(ang)]); full=2100
            o=np.array([sx,sy]); h1=min(full,a*9000)
            A,B=o+d*70,o+d*max(80,h1); pp=np.linspace(0,1,14)[:,None]; line=A+(B-A)*pp
            R.groove(line,5,15,lip=7)
            rifle(R,sx-d[0]*40,sy-d[1]*40,2.1,math.atan2(d[1],d[0])+math.pi/2,z=70)
            v=math.exp(-a*13)
            if v>fl: fl=v; Q,_=R.scr([o+d*330*0+d*270]); best=(Q[0,0]/S,Q[0,1]/S,240)
        if fall<=0: P=Pigeon(bx,by,430,yaw=-.35,pitch=.16+.1*math.sin(live*2.4+1),z=120); P.draw(R,bird_flight(t))
        else:
            r=fall; P=Pigeon(bx,by,430,yaw=-.35+.8*r,pitch=.16-1.25*ss(cl(r/.8)),roll=.5*r,z=120); P.draw(R,lerp(bird_flight(HIT),1.25,eo(cl(r/.5))),spread=lerp(1,.8,cl(r)),flap2=lerp(bird_flight(HIT),.5,eo(cl(r/.4))))
        dark=sg(fall,.25,1.75); flash=math.exp(-fall*9) if fall>0 else 0
        L=dict(lamp=(lerp(980,860,dark),lerp(120,260,dark),lerp(430,330,dark)),key=mix(WARM,COLD,.55+.45*dark),power=lerp(1.08,.0,dark)+2.2*flash,fill=mix((.06,.085,.14),(.004,.006,.010),dark),lamp2=best,key2=tuple(np.array(FIRE)*1.45*fl))
    elif k==4: # dark. a breath. the wing opens.
        w=sg(t,WAKE-.6,OPEN); op=sg(t,OPEN-.3,OPEN+.35); go=ei(cl((t-LIFT)/1.2))
        R=Relief(S,(540,960-120*go,lerp(1.25,1.0,sg(t,WAKE,LIFT+.6)),0)); R.slab(par=.8)
        ridge(R,[1200,1180,1215,1190,1225,1200,1190,1210],10,40,60,seed=12,amp=22)
        br=math.sin(t*3.1)*3*(1-op); lift=ss(w)
        P=Pigeon(560+150*go,1110-70*lift+br-1500*go,570,yaw=-.3,pitch=lerp(-.20,.34,lift)+.4*go,z=165)
        if op<=.02: P.body(R,head=lerp(-.55,.05,ss(cl(w*1.25)))); P.folded(R)
        else:
            fl=lerp(-.1,1.05,op) if t<LIFT else 1.05-1.95*ss(cl((t-LIFT)/.42))+ (1.9*ss(cl((t-LIFT-.42)/.4)))
            P.draw(R,fl,spread=lerp(.35,1,op),head=0)
        d=sg(t,19.6,21.0)*.16+.84*sg(t,WAKE,LIFT)
        L=dict(lamp=(lerp(1240,1150,w),lerp(880,260,w),lerp(120,440,w)),key=mix(COLD,DAWN,sg(t,WAKE-.2,OPEN)),power=1.6*d,fill=mix((.006,.009,.015),(.06,.07,.10),d))
    else:      # dawn: the shadow of a wing crosses the men, and they look up
        a=sg(u,0,2.2); R=Relief(S,(540,lerp(1010,900,ss(cl(u/5))),lerp(1.12,1.0,ss(cl(u/5))),0)); ravine(R,t,up=sg(u,.5,2.6),sun=eo(cl((u-.7)/2.8)))
        k2=ss(cl(u/2.8)); by=lerp(1500,610,k2); bx=540+260*math.sin((1-k2)*2.4)*(1-k2)
        beat=lerp(bird_flight(t),.98+.09*math.sin(t*1.6),sg(u,2.0,3.2))
        P=Pigeon(bx,by,lerp(640,500,k2),yaw=-.35,pitch=lerp(.5,.2,k2),z=345); P.draw(R,beat)
        L=dict(lamp=(lerp(1150,760,a),lerp(700,60,a),lerp(200,560,a)),key=DAWN,power=lerp(.9,1.55,a),fill=mix((.05,.07,.12),(.10,.105,.13),a)); post['expo']=1-.0*u
    img=R.light(**L)
    im=grade(img,S,**post).astype(np.float32)
    im=dust(im,t,L['power']); im=caption(im,t)
    out=1-sg(t,DUR-.7,DUR-.05); return np.clip(im*out,0,255).astype(np.uint8)

_g=np.random.default_rng(11); MOTE=np.stack([_g.uniform(0,W,70),_g.uniform(0,H,70),_g.uniform(.4,1.6,70),_g.uniform(0,6.28,70)],1)
def dust(im,t,p):
    a=np.zeros((H//2,W//2),np.float32)
    for x,y,s,ph in MOTE:
        X=(x+t*22*s+18*math.sin(t*.7+ph))%W; Y=(y-t*13*s+14*math.cos(t*.5+ph))%H
        cv2.circle(a,(int(X*8),int(Y*8)),int(16*(.6+s*.6)),float(.5+.5*math.sin(t*1.3+ph)),-1,cv2.LINE_AA,4)
    a=cv2.resize(cv2.GaussianBlur(a,(0,0),1.1),(W,H)); return im+a[...,None]*np.array([255,225,185],np.float32)*.17*min(1,p)
_f={}
def font(sz,w):
    if (sz,w) not in _f: f=ImageFont.truetype('fonts/Cinzel.ttf',sz); f.set_variation_by_axes([w]); _f[(sz,w)]=f
    return _f[(sz,w)]
VD=json.load(open('audio/dur.json'))
CUES=[]
for i,t0,tx,off in VO:
    for j,s in enumerate(tx):
        e=t0+off[j+1] if j+1<len(tx) else t0+VD[i]+.65
        CUES.append((t0+off[j],e,s))
GOLDW=('ONE PIGEON',)
_c={}
def cap_img(s):
    """capitals cut like a Roman inscription; long lines break in two instead of shrinking"""
    if s in _c: return _c[s]
    sz=70; tr=5; f=font(sz,750); wd=lambda q:sum(f.getlength(c)+tr for c in q)-tr
    if wd(s)<=880: ls=[s]
    else:
        ws=s.split(); k=min(range(1,len(ws)),key=lambda k:max(wd(' '.join(ws[:k])),wd(' '.join(ws[k:])))); ls=[' '.join(ws[:k]),' '.join(ws[k:])]
    L=Image.new('L',(W,360)); d=ImageDraw.Draw(L)
    for i,q in enumerate(ls):
        x=(W-wd(q))/2; y=180+(i-(len(ls)-1)/2)*88
        for c in q: d.text((x,y),c,font=f,fill=255,anchor='lm'); x+=f.getlength(c)+tr
    a=np.asarray(L,np.float32)/255; _c[s]=(a,cv2.GaussianBlur(a,(0,0),4),cv2.GaussianBlur(a,(0,0),34)); return _c[s]
def caption(im,t):
    for a,b,s in CUES:
        if a<=t<b:
            o=ss(seg(t,a,a+.16))*(1-ss(seg(t,b-.12,b))); A,B,C=cap_img(s); y=1330
            z=im[y:y+360]; z*=(1-o*np.clip(B*.9+C*1.5,0,.88))[...,None]
            col=np.array([244,196,98] if s in GOLDW else [248,241,228],np.float32); z+=(col-z)*(A*o)[...,None]
    return im
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for a in sys.argv[3:]: cv2.imwrite(f'out/f_{float(a):05.2f}.jpg',shot(float(a),S=float(sys.argv[2]))[...,::-1],[1,93])
    else:  # part i n S
        i,n,S=int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); N_=int(round(DUR*FPS)); F0=int(sys.argv[5]) if len(sys.argv)>5 else 0; a,b=F0+(N_-F0)*i//n,F0+(N_-F0)*(i+1)//n
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',f'out/p{i:02d}.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(shot(f/FPS,S=S).tobytes())
        p.stdin.close(); sys.exit(p.wait())
