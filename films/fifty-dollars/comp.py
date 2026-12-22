"""Fifty Dollars. Every cut hangs on a spoken word (audio/words.json), so the picture follows the voice.
comp.py <part> <parts> | comp.py =t,t,..  -> out/fr/%05d.jpg"""
from lib import *; import re,functools
WD=json.load(open('audio/words.json')); KEY=[re.sub(r"[^a-z']",'',w['t'].lower()) for w in WD]
def at(ph,after=0.):   # when a phrase starts
    p=ph.lower().split()
    for i in range(len(KEY)):
        if WD[i]['a']>=after and KEY[i:i+len(p)]==p: return WD[i]['a']
    raise SystemExit('no such words: '+ph)
END=WD[-1]['b']; DUR=round(END+1.5,2); NF=int(DUR*FPS)
ease=lambda u,d:sm(u/d); out3=lambda k:1-(1-cl(k))**3; osc=lambda t,f,p=0:math.sin(t*f*2*math.pi+p)
# ---------- people: body and head are separate drawings, moved every frame
def eyes(t,seed):   # a blink every few seconds
    p=2.9+.7*math.sin(seed*7.1); q=(t+seed*1.37)%p; return 1 if .03<=q<.10 else .5 if q<.14 else 0
def bust(cam,who,mood,t,x,y,z,h,flip=False,nod=0,seed=0,blur=0,eye=None,tilt=0,sx=1.):
    e=eyes(t,seed) if eye is None else eye; e=int(round(e*2)); hd,bd=f'{who}_{mood}_{e}',who+'_body'; a0=art(bd,flip); hh,ww=a0.shape[:2]; w=h*ww/hh
    br=1+.005*osc(t,.27,seed); ex=A3(math.cos(tilt),0,math.sin(tilt))*w; ey=A3(-math.sin(tilt),0,math.cos(tilt))*h*br; o=A3(x,y,z)-ex/2
    k=snap(math.dist(cam.pt(o)[:2],cam.pt(o+ey)[:2])/hh); A,B=artk(hd,flip,k),artk(bd,flip,k); H_,W_=A.shape[:2]
    G=cam.M@np.column_stack([np.append(ex/W_,0),np.append(-ey/H_,0),np.append(o+ey,1)])
    an=nod+.012*osc(t,.19,seed*2)+.006*osc(t,.41,seed); an=-an if flip else an; px,py=(920/ww if not flip else 1-920/ww)*W_,1230/hh*H_; c,s=math.cos(an),math.sin(an); R=np.array([[c,-s,px-c*px+s*py],[s,c,py-s*px-c*py],[0,0,1.]])
    f,b=put(A,G@R,blur),put(B,G,blur); return f*(1-b[...,3:])+b
def behind(a,D,d,soft=.05): return a*np.clip((D-d)/soft+.5,0,1)[...,None]   # the set hides what stands behind it
@lru_cache(4)
def cleanbg(n):   # the sky without its sun
    P=plate(n); b=P.bg.copy(); m=(b.min(2)>.93).astype(np.uint8); m=cv2.dilate(m,np.ones((25,25),np.uint8)); k=cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); mk=(cv2.resize(m,(k.shape[1],k.shape[0]))>0).astype(np.uint8); f=cv2.inpaint((np.clip(k,0,1)*255).astype(np.uint8),mk,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    f=small_blur(cv2.resize(f,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC),20); q=bl(m.astype(np.float32),8)[...,None]; return b*(1-q)+f*q
def view(n,mv=(0,0,0),look=None,lk=1,zoom=1,ypr=(0,0,0),loc=None,sky=None,nosun=False,blur=0):
    P=plate(n); cam=Cam(P,mv=mv,look=look,lk=lk,zoom=zoom,ypr=ypr,loc=loc); s,fl,D=warp(P,cam); al=s[...,3:]
    if P.one: x=s[...,:3]
    else:
        if nosun: q=P.bg; P.bg=cleanbg(n); b=warp(P,cam,'bg'); P.bg=q
        else: b=warp(P,cam,'bg')
        if n=='homen': b=b*np.float32([.42,.50,.74])
        if sky: b=sky(b,cam)
        x=b*(1-al)+s[...,:3]
    if blur: x=bl(x,blur) if blur<6 else small_blur(x,blur)
    return cam,x,al[...,0].copy(),D
def crisp(x,a,k,mul): m=np.float32(mul); return x*(1-a[...,3:]*k)+a[...,:3]*m*k      # after the lens: people stay dark and sharp against the light
def deep(b,lo,hi):   # a richer sky: colour by height, the light parts kept warm
    g=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; g=np.clip((g-.10)/.55,0,1); return np.clip(b,0,1)**1.25*(np.float32(hi)*(1-g)+np.float32(lo)*g)
def under(x_or_a,cam,z,y): c=cam.pt((0,y,z))[1]; return x_or_a*np.clip((c-np.arange(H,dtype=np.float32))/3,0,1)[:,None,None]   # nothing of a bust below the table edge
def sun(x,p,rad,c=(1,.97,.86),soft=3): d=np.clip((rad-up4(np.hypot(XX-p[0],YY-p[1])))/soft,0,1)[...,None]; return x*(1-d)+np.float32(c)*d
def blob(p,rx,ry=None): return up4(np.float32(np.exp(-((XX-p[0])/rx)**2-((YY-p[1])/(ry or rx))**2)))[...,None]
def note3(x,cam,X,Y,Z,a,ph,s=.19,mul=(.86,.86,.80),blur=None):   # one note tumbling in the air
    e1=A3(math.cos(a),.25*math.sin(ph),math.sin(a))*s; e2=A3(-math.sin(a)*math.cos(ph),math.sin(ph),math.cos(a)*math.cos(ph)); e2=e2*s*.42; d=Y-cam.C[1]
    if d<.35: return x
    return over(x,card3('bill',cam,A3(X,Y,Z)-e1/2-e2/2,e1,e2,blur=max(.5,3.6-1.3*d) if blur is None else blur),mul)
# ---------- hands and money
PIN=(985,392); PAL=(800,452); AW,AH=1400,900
def hand(n,p,w,ang=0,flip=False,anchor=PIN,blur=.5):   # put the anchor point of a hand drawing at p
    k=w/AW; ax,ay=(anchor[0]-AW/2)*k*(-1 if flip else 1),(anchor[1]-AH/2)*k; c,s=math.cos(ang),math.sin(ang); return flat(n,p[0]-(c*ax-s*ay),p[1]-(s*ax+c*ay),w,ang,flip,blur)
def fan(x,p,n,w,spread,base,mul=(1,.98,.92),fly=(),rev=1):   # notes held at one end, fanned upward
    for i in range(n):
        if i in fly: continue
        a=base+(i/(max(1,n-1))-.5)*spread if n>1 else base; d=.40*w; cx,cy=p[0]+rev*math.cos(a)*d,p[1]+rev*math.sin(a)*d; b=flat('bill',cx,cy,w,a,blur=.5); sh=flat('bill',cx-7,cy+9,w,a,blur=8)[...,3:]; x=over(x*(1-.42*sh),b,np.float32(mul)*(.86+.14*(i+1)/n))
    return x
def lit(x,m,c,k): return x*(1+m*k*np.float32(c))
# ---------- the shots: t film seconds, u seconds since the cut, d length of the shot
HS=(.8,60,9.5); MOONH=(9,60,24)
def gift(t,u,d):
    cam,x,al,D=view('homes',mv=(.0,.10,1.35+.10*u),look=(.22,2.6,1.78),blur=3.2); x=grade(x,(1.06,.98,.98),1.10); p=cam.pt(HS); x=sun(x,p,118,soft=5)
    q=sm((u-.15)/1.25); give=sm((u-1.25)/.85); s1=(mix(395,520,q)-give*250,mix(880,930,q)+6*osc(t,.45)+30*give); s2=(mix(905,690,q)+20*give,mix(1130,1040,q)+5*osc(t,.4,1)-10*give)
    m=(mix(s1[0],s2[0]-150,give),mix(s1[1],s2[1]-18,give)); pal=hand('palm_son',s2,1250,.02,True,PAL); x=over(x,pal,(.96,.92,.94)) if give<.02 else x
    x=fan(x,m,10,560,mix(1.35,.85,give),mix(-1.35,-1.05,give)+.02*osc(t,.5)); 
    if give>=.02: x=over(x,pal,(.96,.92,.94))
    dad=hand('give_dad',(s1[0],s1[1]),1320,-.02-.10*give); x=over(x,dad,(.98,.93,.92)); y=lens(x,t,p[:2],.85,1.0,1,1.2,1.5,1.0,.16,.9,0,.30)
    k=np.maximum(np.maximum(pal[...,3:],dad[...,3:]),fan(np.zeros_like(x),m,10,560,mix(1.35,.85,give),mix(-1.35,-1.05,give)+.02*osc(t,.5)).max(2,keepdims=True)>.02)*.50; return y*(1-k)+x*np.float32([1.0,.93,.88])*k
def street(t,u,d,last=False):
    cam,x,al,D=view('street',mv=(.12-.05*u,.0,.5+.55*u if not last else .2+.3*u)); x=grade(x,(1,1,1.05),1.08); fg=[]
    rg=np.random.default_rng(5)
    if not last:
        for i in range(26):
            q=u*.95+rg.uniform(-.9,.55)+.15; a,ph,vx,vz,y0=rg.uniform(0,6),rg.uniform(0,6),rg.uniform(-.75,.75),rg.uniform(.28,.95),rg.uniform(3.3,4.2); r1,r2=rg.uniform(2,4.4),rg.uniform(1.5,3.5)
            if q<0: continue
            X=.28+vx*q*1.5+.12*math.sin(q*3+ph); Z=1.25+vz*q+.10*math.sin(q*4+a); Y=y0-1.75*q; fg.append((X,Y,Z,a+r1*q,ph+r2*q))
    h=2.05; y=3.4; 
    for n in sorted(fg,key=lambda n:-n[1]):
        if n[1]>y: x=note3(x,cam,*n,s=.24)
    if not last:
        a=stand('bk_son_dn',cam,0,y,-.02,h,rotz=.006*osc(t,.3)); fr=np.clip((up4(YY)-cam.pt((0,y,0))[1]+6)/8,0,1)[...,None]
        rf=card3('bk_son_dn',cam,(-h*640/1510/2,y,.02),(h*640/1510,0,0),(0,0,-h*.9),blur=9); x=x*(1-rf[...,3:]*.55); x=over(x,a,(.94,.94,1.04)); al=np.maximum(al,a[...,3])
    for n in sorted(fg,key=lambda n:-n[1]):
        if n[1]<=y: x=note3(x,cam,*n,s=.24)
    if last: X=-.5+.55*u; x=note3(x,cam,X,1.6-.2*u,1.25+.18*math.sin(u*2.4)-.10*u,.5+1.5*u,.6+1.9*u,s=.50,blur=.7)
    p=cam.pt((3.2,90,25)); return moonface(lens(x,t,p[:2],seen(al,p)*.9,1.05,.55,1.2,1.0,.8,.17,.5,1,.32),p,cam.f*4.6/p[2])
ST=dict(son=('short',),)
def cinema(t,u,d):
    cam,x,al,D=view('cinema',mv=(-.10+.10*u,.05,.15+.38*u)); fk=.90+.10*osc(t,3.1)*osc(t,1.3,1)
    q=[cam.pt(v)[:2] for v in ((-2.7,12.2,4.9),(2.7,12.2,4.9),(2.7,12.2,1.0),(-2.7,12.2,1.0))]; Q=np.zeros((390,540,3),np.float32)+np.float32([.90,.82,.67]); yy,xx=np.mgrid[0:390,0:540].astype(np.float32); an=(np.arctan2(xx-270,195-yy)%(2*math.pi)); Q*=np.where(an<(u*1.9%1)*2*math.pi,.90,1)[...,None]
    cv2.circle(Q,(270,195),150,(.25,.2,.2),5,cv2.LINE_AA); cv2.circle(Q,(270,195),128,(.25,.2,.2),3,cv2.LINE_AA); cv2.line(Q,(0,195),(540,195),(.3,.25,.25),2); cv2.line(Q,(270,0),(270,390),(.3,.25,.25),2); im=Image.fromarray((Q*255).astype(np.uint8)); f=ImageFont.truetype(F1,190); ImageDraw.Draw(im).text((270,195),str(3-min(2,int(u*1.9))),font=f,fill=(40,30,34),anchor='mm'); Q=np.asarray(im,np.float32)/255
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[540,0],[540,390],[0,390]]),np.float32(q)); s=cv2.warpPerspective(Q,M,(W,H)); m=cv2.warpPerspective(np.ones((390,540),np.float32),M,(W,H))[...,None]*(1-al[...,None]); x=x*(1-m)+s*m*fk*1.03
    for i,(n,X,dz) in enumerate((('f3',-.84,.02),('son',-.29,.0),('f2',.29,-.05),('f1',.84,.03))):
        a=stand(f'bk_{n}_dn',cam,X,1.35,-.10+dz+.010*osc(t,.8,i*2),1.95,rotz=.016*osc(t,.55,i*1.7)); x=over(x,behind(a,D,3.25),np.float32([.74,.72,.90])*fk)
    b=np.float32(np.exp(-((XX-(540+(YY-980)*.02))/(60+np.abs(YY-820)*.34))**2)*np.clip((YY-760)/900,0,1)*.0); c=((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2)
    src=(560,-160); dx,dy=c[0]-src[0],c[1]-src[1]; L=math.hypot(dx,dy); a=((XX-src[0])*dx+(YY-src[1])*dy)/L; r=np.abs((XX-src[0])*dy-(YY-src[1])*dx)/L; w=16+a*.30; bm=np.exp(-(r/w)**4)*np.clip((L-a)/160,0,1)*(.20+.04*np.sin(XX*.02+t*2)); x=x+up4(np.float32(bm))[...,None]*np.float32([.70,.80,1.0])*fk
    return lens(x,t,c,.55,.92,.45,.8,.9,.7,.17,.7,2,.30)
def diner(t,u,d):
    cam,x,al,D=view('diner',mv=(.10-.10*u,0,.02+.24*u)); 
    for n,X,Y,fl,s in (('f1',-.35,1.72,False,3),('f3',.37,1.72,True,4)): x=over(x,behind(bust(cam,n,'grin',t,X,Y,.50,1.06,fl,.03*osc(t,.9,s),s),D,cam_d(cam,Y)),(.80,.74,.84))
    for n,X,fl,s in (('son',-.62,False,1),('f2',.62,True,2)): x=over(x,behind(under(bust(cam,n,'grin',t,X,1.02,.30,1.42,fl,.04*osc(t,.8,s*2),s),cam,.735,.52),D,cam_d(cam,1.02)),(.98,.92,.92))
    p=cam.pt((0,1.1,2.07)); f=cam.pt((0,.86,.87)); x=x+blob(f,70)*GOLD*(.22+.05*osc(t,5)*osc(t,3.3)); return lens(x,t,p[:2],.62,1.05,1,.9,.9,.8,.17,.7,3,.30)
def cam_d(cam,y): return y-cam.C[1]
def arcade(t,u,d):
    cam,x,al,D=view('arcade',mv=(-.16+.12*u,0,.1+.5*u),blur=1.4); g=.5+.5*osc(t,1.7); c=np.float32([1.0,.62,.86])*g+np.float32([.62,.86,1.10])*(1-g)
    x=over(x,bust(cam,'f1','grin',t,-.52,1.5,-.42,1.95,False,.05*osc(t,1.1,1),5,blur=1.4),c*.74); x=over(x,bust(cam,'son','grin',t,.02,.70,-.42,1.88,False,.05*osc(t,1.0),1),c)
    sc=blob((1130,760),420,560); x=1-(1-np.clip(x,0,1))*(1-np.clip(sc*c*.55,0,1)); return lens(x,t,(1040,700),.75,1.08,.35,1.2,.8,.4,.18,.8,4,.32)
def wheel(x,cam,t):
    c=(.55,24,7.4); R=5.6; O=cam.pt(c); rr_=cam.f*R/O[2]; L=np.zeros((H//2,W//2,3),np.float32); K=np.zeros((H//2,W//2),np.float32); S=lambda p:(int(p[0]*8),int(p[1]*8)); P2=lambda a,k=1:((O[0]+math.cos(a)*rr_*k)*1.,(O[1]+math.sin(a)*rr_*k)*1.)
    for sgn in(-1,1): cv2.line(K,S(O),S((O[0]+sgn*rr_*.52,cam.pt((0,24,0))[1])),.95,max(2,int(rr_*.018)),cv2.LINE_AA,4)
    for k in(1,.90): cv2.circle(K,S(O),int(rr_*k*8),.9,3,cv2.LINE_AA,4)
    A=[t*.16+i*math.pi/8 for i in range(16)]
    for a in A: cv2.line(K,S(O),S(P2(a)),.8,2,cv2.LINE_AA,4)
    for i,a in enumerate(A):
        g=P2(a,1.0); w=rr_*.075; col=[(.95,.40,.30),(.98,.78,.42),(.35,.62,.95)][i%3]; cv2.line(K,S(g),S((g[0],g[1]+w*.8)),.9,2,cv2.LINE_AA,4); pts=np.array([[S((g[0]+dx*w,g[1]+dy*w)) for dx,dy in ((-1,.95),(1,.95),(.78,1.95),(-.78,1.95))]],np.int32); cv2.fillPoly(K,pts,1,cv2.LINE_AA,4); cv2.fillPoly(L,pts,tuple(v*.62 for v in col),cv2.LINE_AA,4); cv2.ellipse(L,(int(g[0]/2),int((g[1]+w*.95)/2)),(int(w/2*1.1),int(w*.28)),0,180,360,col,-1,cv2.LINE_AA)
        for k in range(1,6): tw=.7+.3*math.sin(t*6+i+k); cv2.circle(L,S(P2(a,k/6)),int(rr_*.010*8),tuple(float(v)*tw for v in [1,.80,.48]),-1,cv2.LINE_AA,4)
    for i in range(80): a=t*.16+i*2*math.pi/80; tw=.75+.25*math.sin(t*7+i*.8); cv2.circle(L,S(P2(a,1.0)),int(rr_*.013*8),tuple(float(v)*tw for v in ([1,.86,.58] if i%2 else [1,.62,.42])),-1,cv2.LINE_AA,4)
    up=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR); K,L=up(K)[...,None],up(L); m=np.clip(L.max(2,keepdims=True)*1.6,0,1); return x*(1-K)+np.float32([.09,.09,.20])*K*(1-m)+0*L if False else (x*(1-K)+np.float32([.09,.09,.20])*K)*(1-m)+L*m*1.05
def fair(t,u,d):
    cam=None; W_={}
    def sky(b,c): return wheel(b,c,t)
    cam,x,al,D=view('fair',mv=(-.10+.10*u,-.05,.2+.5*u),sky=sky)
    for i,(n,X,up_) in enumerate((('f3',-.98,0),('son',-.33,1),('f2',.34,1),('f1',1.0,0))):
        a=stand(f"bk_{n}_{'up' if up_ else 'dn'}",cam,X,1.9,-.32+.030*abs(osc(t,1.2,i))*up_,2.05,rotz=.035*osc(t,.9,i*1.9)*(1 if up_ else .4)); x=over(x,a,(.80,.74,.88))
    p=cam.pt((.55,24,7.4)); return lens(x,t,p[:2],.42,1.10,.9,1.1,.8,.9,.17,.9,5,.30)
def gone(t,u,d):   # nine of the ten notes leave the hand, one by one
    cam,x,al,D=view('street',mv=(.3-.1*u,0,1.0+.3*u),blur=9); x=grade(x,(.86,.86,1.0),1.05); p=(470+10*u,1010+5*osc(t,.4)); k=cl(u/(d*.86)); gone_=[i for i in range(9) if k>(i+.6)/9.6]
    f=[]
    for i in gone_:
        q=u-(i+.6)/9.6*d*.86; a0=-1.25+(i/9-.5)*1.2; e=out3(q/1.1); X=p[0]+math.cos(a0)*230+(260+70*i)*q+80*math.sin(q*3+i); Y=p[1]+math.sin(a0)*230-(620+40*(i%3))*q+70*math.sin(q*4+i); f.append((X,Y,a0+(1.5+.4*(i%4))*q,.30+.70*abs(math.cos(q*3.0+i*.3)) if q>.12 else 1,i,q))
    x=fan(x,p,10,560,1.2,-1.25+.02*osc(t,.5),fly=gone_); x=over(x,hand('give_son',p,1320,-.02),(.92,.90,1.0))
    for X,Y,a,sq,i,q in f: x=over(x,flat('bill',X,Y,560*(1+.22*q),a,sq=sq,blur=.6+1.6*q),(.92,.92,.88))
    return lens(x,t,(900,330),.60,1.05,.75,1.1,1.0,.9,.17,.6,6,.34)
LAMP=(0,.95,2.0)
def home(t,mv=(0,0,0),look=None,lk=1,zoom=1,dad='calm',son='calm',who='son',dn=0,sn=0,apart=1.,blur=0,front=None,eat=0):
    cam,x,al,D=view('homen',mv=mv,look=look,lk=lk,zoom=zoom,blur=blur)
    a=bust(cam,who,son,t,-.64*apart,1.02,.30,1.42,False,sn,1); b=bust(cam,'dad',dad,t,.64*apart,1.02,.30,1.42,True,dn,2); d_=cam_d(cam,1.02); a=under(a,cam,.735,.54); b=under(b,cam,.735,.54)
    x=over(x,behind(a,D,d_),(.97,.90,.90)); x=over(x,behind(b,D,d_),(.97,.90,.90)); A=np.maximum(al,np.maximum(a[...,3],b[...,3])); return cam,x,A,D
def lamp(x,t,cam,seed=0,g=1.,vig=.34): p=cam.pt(LAMP); x=x+blob(p,260,300)*GOLD*.10; return lens(x,t,p[:2],.60*g,1.0,1,.95,.9,.8,.17,.5,seed,vig)
def two(t,u,d,**k): 
    s=k.pop('side',1); cam,x,A,D=home(t,mv=(s*(-.06+.03*u),0,.03+.07*u),**k); return lamp(x,t,cam,7)
def hold(x,x0,a,k,mul=(1.0,.93,.88)): m=a[...,3:]*k; return x*(1-m)+x0*np.float32(mul)*m
def pay(t,u,d,dirty=False):   # one note, from the son's hand into the father's
    cam,x,al,D=view('homen',mv=(0,-.05,.9+.08*u),look=(0,2.0,1.42),blur=9); x=grade(x,(1.05,.98,.96),1.05); q=sm(u/(d*.42)); g=sm((u-d*.46)/(d*.30)); s1=(mix(330,470,q)-240*g,mix(860,960,q)+4*osc(t,.4)-20*g); s2=(mix(930,700,q),1085+5*osc(t,.35,1)); a=mix(-.42,-.12,g)
    m=(mix(s1[0],s2[0]-250,g),mix(s1[1],s2[1]-26,g)); pl=hand('palm_dad',s2,1250,.02,True,PAL); cr=dict(mul=(.96,.88,.76) if dirty else (1,.97,.90))
    x=over(x,pl,(.98,.90,.88)); x=fan(x,m,1,560,0,a,**cr); w=hand('give_work' if dirty else 'give_son',s1,1320,-.02-.08*g); x=over(x,w,(.98,.90,.88)); 
    return lens(x,t,(560,330),.72,1.08,1,1.0,1.1,.9,.17,.7,8,.36)
def close(t,u,d,who,mood,nod=0,flip=None,push=.10,bgn='homen',mul=(1.0,.92,.90),seed=2,extra=None,h=1.42,x0=None,start=0.):
    flip=who=='dad' if flip is None else flip; s=1 if flip else -1; k=start+push*sm(u/max(d,1.2)); _,x,al,D=view(bgn,mv=(s*(.10+.05*k),0,.02),look=(s*.16,2.4,1.50),zoom=1.55+.55*k,blur=6); cam=Cam(plate(bgn),loc=(s*.16,-1.15+k,1.36),look=(s*.10,2.4,1.38)); X=s*.20 if x0 is None else x0
    nd=nod(u) if callable(nod) else nod; a=bust(cam,who,mood,t,X,1.0,.42,1.20,flip,nd,seed); 
    if extra: x=extra(x,cam)
    x=over(x,a,mul); return lens(x,t,(540-s*300,215),.62,1.05,1,.9,1.0,1.0,.17,.7,9,.36)
SUNS=(0,300,42)
def site(t,u,d,p0=0,mode='dawn'):
    cam,x,al,D=view('site',mv=(-.2+.1*u,.1+.05*u,.2+.55*u),sky=lambda b,c:sun(deep(b,(1.0,.80,.70),(.62,.70,.98)),c.pt(SUNS),c.f*17/c.pt(SUNS)[2],(1,.95,.80),4),nosun=True); x=grade(x,(.96,.92,1.0),1.10); p=cam.pt(SUNS)
    sh=shadow('bk_work_dn',cam,0,3.0,-.05,1.86,(0,60,11.5),gz=0,blur=6); fl=np.clip((up4(YY)-p[1]-150)/40,0,1); x=x*(1-.45*(sh*fl)[...,None]*np.float32([.8,.9,1])); a=stand('bk_work_dn',cam,.0,3.0,-.05,1.86,rotz=.008*osc(t,.3)); x=over(x,a,(.70,.62,.72)); return crisp(lens(x,t,p[:2],seen(np.maximum(al,a[...,3]),p)*.5+.45,.95,1,1.2,1.4,.9,.17,.7,10,.30),a,.55,(.74,.64,.72))
WS=lambda b,c:sun(deep(b,(.98,.74,.62),(.60,.66,.92)),c.pt((26,300,52)),c.f*19/c.pt((26,300,52))[2])
def brickhand(n,p,w,ang=0,blur=.6):   # placed by the middle of the brick's lower edge
    k=w/1400; c,s=math.cos(ang),math.sin(ang); ax,ay=625*k,1670*k; return flat(n,p[0]-(c*ax-s*ay),p[1]-(s*ax+c*ay),2650*k,ang,blur=blur)
def lay(t,u,d,left=False):   # a brick is set, then another
    cam,x,al,D=view('wall',mv=(.13-.02*u,0,.01+.03*u),sky=WS); x=grade(x,(1.02,.95,.92),1.08); L=[]
    fw=.225; base=lambda i:cam.pt((.005+.1175+i*.235-.1175+.0,-.053,-.081)); per=d/2; i=min(1,int(u/per)); v=u-i*per
    for j in range(i): L.append(j)
    f=cam.f/cam.pt((0,-.053,-.04))[2]; w=fw*f*1400/905*1.0
    pos=lambda j:cam.pt((.02+j*.235,-.053,-.0805))[:2]
    def put_(n,p,ang=0): return brickhand(n,p,w,ang)
    mul=(.93,.80,.80)
    for j in L: x=over(x,put_('brick',pos(j)),mul)
    dn=sm(v/(per*.46)); up_=sm((v-per*.60)/(per*.40)); tx,ty=pos(i); 
    if up_<=0: P_=(tx+(1-dn)*150,ty-(1-dn)*560+4*math.exp(-abs(v-per*.46)*30)); x=over(x,put_('grip',P_,(1-dn)*-.10),mul)
    else: x=over(x,put_('brick',(tx,ty)),mul); x=over(x,put_('gripx',(tx+up_*230,ty-up_*760),-.12*up_),mul)
    if v>per*.44: q=(v-per*.44)/.5; x=x+blob((tx,ty-10),240,40)*np.float32([1,.86,.66])*.30*max(0,1-q)
    p=cam.pt((26,300,52)); return lens(x,t,p[:2],.85,.92,1,1.2,1.4,.8,.16,.9,11,.30)
def haul(t,u,d,t0=None,xs=(-.95,.95),dadmix=0.,mode='heat',rate=.82,zoomin=1.):   # across the sun with a stack of bricks
    def sky(b,c): p=c.pt((0,300,49)); r=c.f*30/p[2]; b=deep(b,(1.0,.72,.48),(.80,.74,.82)) if mode=='heat' else deep(b,(.98,.62,.46),(.50,.50,.82)); b=1-(1-np.clip(b,0,1))*(1-blob(p,r*2.0)*np.float32([1,.62,.25])*.40); return sun(b,p,r,(1,.96,.82),6)
    cam,x,al,D=view('site',loc=(.0+.05*u,-1.6+.25*u,1.05),look=(0,10,2.35),zoom=1.22*zoomin,sky=sky,nosun=True); q=cl(u/d); X=mix(xs[0],xs[1],q); Y=2.6; ph=u*rate; i=(ph*36)%36; i0=int(i); h=1.80
    if mode=='heat': yy=np.arange(H,dtype=np.float32)[:,None].repeat(W,1); xx=np.arange(W,dtype=np.float32)[None].repeat(H,0); w=np.clip((yy-560)/500,0,1); x=cv2.remap(np.float32(x),xx+2.6*w*np.sin(yy*.045-t*7),yy+1.2*w*np.sin(xx*.03+t*5),1,borderMode=cv2.BORDER_REPLICATE)
    p=cam.pt((0,300,49)); a=0
    for pre,k in (('wf_',1-dadmix),('wd_',dadmix)):
        if k>.001: a=a+stand(f'{pre}{i0:02d}',cam,X,Y,-.05,h)*k
    sh=shadow(f"{'wd_' if dadmix>.5 else 'wf_'}{i0:02d}",cam,X,Y,-.05,h,(0,60,17),gz=0,blur=6); fl=np.clip((D<9)&(up4(YY)>cam.pt((0,Y,.05))[1]-30),0,1).astype(np.float32); x=x*(1-.45*(sh*bl(fl,4))[...,None]*np.float32([.8,.9,1])); x=over(x,a,(.60,.50,.56)); return crisp(lens(x,t,p[:2],.30+.35*seen(np.maximum(al,a[...,3]),p),.82,1,1.3,1.4,.9,.15,.8,12,.30),a,.82,(.66,.54,.58))
def knuckles(t,u,d):
    cam,x,al,D=view('wall',mv=(.0,.02,.10),blur=8,sky=WS); x=grade(x,(.98,.90,.92),1.05); p=cam.pt((26,300,52)); x=sun(x,p,cam.f*19/p[2],soft=14); tr=2.2*osc(t,8.3)+1.4*osc(t,11.7); w_=1560+50*u; oy=(1795-925)*w_/1400; a=brickhand('grip',(520+10*u+tr,1290+tr*.6),w_,.02,.5); s=brickhand('grip',(510,1320),w_,.02,26); x=over(x*(1-.40*s[...,3:]),a,(.98,.86,.84)); return crisp(lens(x,t,p[:2],.8,.95,1,1.2,1.3,.9,.16,.9,13,.34),a,.45,(1.0,.88,.84))
def weary(t,u,d):   # he bows under it
    def sky(b,c): return sun(1-(1-deep(b,(1.0,.72,.50),(.78,.72,.80)))*(1-blob(c.pt((-6,300,75)),380)*np.float32([1,.62,.25])*.40),c.pt((-6,300,75)),c.f*22/c.pt((-6,300,75))[2],(1,.96,.82),8)
    cam,x,al,D=view('site',loc=(.15,-1.6+.10*u,1.40),look=(.05,10,2.1),blur=4,sky=sky,nosun=True); x=grade(x,(1.06,.97,.92),1.05); q=sm(u/(d*.9)); br=osc(t,.62); a=bust(cam,'work','sad',t,-.06,.55,.42-.05*q+.008*br,1.20,False,.05+.20*q+.012*br,1,eye=1 if u>d*.42 else .5 if u>d*.3 else 0,tilt=-.05-.07*q); x=over(x,a,(.99,.87,.84))
    P_=cam.pt((0,.55,1.4)); sc=cam.f/P_[2]
    for i in range(3):   # sweat, falling from the brow
        v=(u*1.25+i*.37)%1.1; X,Y=660+20*q+i*14,760+60*q+900*v*v; 
        if v>.12: e=np.exp(-((XX-X)/7)**2-((YY-Y)/13)**2); x=x+up4(np.float32(e))[...,None]*np.float32([1,.95,.85])*.75
    p=cam.pt((-6,300,75)); return crisp(lens(x,t,p[:2],.7,.85,1,1.2,1.4,.9,.15,.9,14,.34),a,.55,(1.0,.88,.84))
def longday(t,u,d):  # the sun crawls over and down, he is still walking
    k=cl(u/d); an=mix(.86,.14,k)*math.pi; SX=lambda c:(c.pt((0,300,20))[0]-math.cos(an)*-1*0+math.cos(an)*430,c.pt((0,300,20))[1]-math.sin(an)*760)
    heat=math.sin(k*math.pi); mul=np.float32([1.02,.80,.80])*(1-heat)+np.float32([1.02,1.02,1.0])*heat
    def sky(b,c): p=SX(c); return sun(1-(1-deep(b*mul,(1.0,.74+.14*heat,.52+.30*heat),(.56+.2*heat,.62+.14*heat,.92)))*(1-blob(p,400)*np.float32([1,.64,.28])*.42),p,mix(96,80,heat),(1,.97,.86),6)
    cam,x0,al,D=view('site',mv=(.15-.1*u,.15,.35+.12*u),sky=sky,nosun=True); al3=al[...,None]; x=x0*(1-al3)+x0*al3*(mul*(.74+.34*heat)); p=SX(cam)
    sh_=up4(np.float32(np.clip(.5+.5*np.cos((XX-540)/540*math.pi*.5+(an-math.pi/2)*1.2),0,1)))[...,None]; x=x*(1-al3)+x*al3*(.70+.42*sh_)
    ph=u*1.15; n=int((ph*36)%36); L=(u*.42+.15)%2; X=mix(-1.35,1.35,L) if L<=1 else mix(1.35,-1.35,L-1); fl=L>1; a=stand(f'wf_{n:02d}',cam,X,3.6,-.05,1.78,fl); sh=shadow(f'wf_{n:02d}',cam,X,3.6,-.05,1.78,(-(math.cos(an))*-40,30,6+34*math.sin(an)),fl,gz=0,blur=6); g=np.clip((up4(YY)-cam.pt((0,3.6,.05))[1]+30)/30,0,1); x=x*(1-.45*(sh*g)[...,None]*np.float32([.8,.9,1])); x=over(x,a,np.float32([.70,.60,.64])*(.85+.3*heat)); return crisp(lens(x,t,p,.75,.85,1-.25*heat,1.2,1.3,.8,.15,.7,15,.30),a,.6,(.72,.62,.66))
def tablet(t,u,d,note=False,mv0=(0,0)):
    cam,x,al,D=view('table',mv=(-.05+.03*u,.0,.0+.03*u)); x=grade(x,(1.05,.98,.94),1.04)
    if note:
        a=.10; w=.30; e1=A3(math.cos(a),math.sin(a),0)*w; e2=A3(-math.sin(a),math.cos(a),.0)*w*.423; o=A3(.0,.105,.004)-e1/2-e2/2; s=card3('bill',cam,o+A3(-.004,-.010,0),e1,e2,blur=9); x=x*(1-.60*s[...,3:]); x=over(x,card3('bill',cam,o,e1,e2,blur=.4),(1.0,.93,.80)); q=cam.pt((0,.105,0)); x=x*(1+blob(q,420,260)*.18*np.float32([1,.85,.6]))
    for i,(X,Y) in enumerate(((-.20,.40),(.24,.46))):   # steam
        q=cam.pt((X,Y,.10)); yy=(q[1]-YY)/330; ww=30+70*np.clip(yy,0,1); cx=q[0]+24*np.sin(yy*5-t*1.5+i*2)*np.clip(yy,0,1)+10*np.sin(yy*11-t*2.3+i); st=np.exp(-((XX-cx)/ww)**2)*np.clip(yy/.15,0,1)*np.clip(1-yy,0,1)**1.4*.26; x=x+up4(np.float32(st))[...,None]*np.float32([1,.90,.78])
    return lens(x*.90,t,(560,150),.50,.62,1,.9,1.0,.9,.15,.6,16,.36)
def grasp(t,u,d):   # he holds the note to his chest
    cam,x,al,D=view('homen',mv=(-.1,-.05,.9+.05*u),look=(-.1,2,1.4),blur=9); p=(520+3*osc(t,.5),900+4*osc(t,.4)); q=sm(u/.5); x=fan(x,(p[0],p[1]),1,600,0,-.62+.10*q,mul=(.98,.90,.78)); x=over(x,hand('give_work',p,1380,-.06*q),(.98,.90,.88)); return lens(x,t,(850,300),.72,1.08,1,1.0,1.1,.9,.17,.7,17,.36)
def hug(t,u,d):
    cam,x,al,D=view('homen',mv=(.10,-.05,.7+.06*u),look=(.05,2.0,1.46),blur=6.5); x=grade(x,(1.02,.95,.95),1.05); q=out3(u/1.1); k=1.0+.012*u; a=flat('hug',560+4*osc(t,.16),1135+(1-q)*70+3*osc(t,.24),1240*k*(.97+.03*q),.006*osc(t,.13),blur=.5); a=a*min(1,u/.18) if u<.18 else a; s=flat('hug',545,1100,1240*k,0,blur=30); x=over(x*(1-.35*s[...,3:]),a,(1.0,.92,.90)); p=cam.pt(LAMP); return crisp(lens(x,t,(700,170),.62,.95,1,1.0,1.2,1.1,.16,.9,18,.34),a,.60,(1.0,.92,.90))
def oldhand(t,u,d):
    cam,x,al,D=view('homen',mv=(.1,-.05,.9+.05*u),look=(0,2,1.42),blur=9); p=(650,960+5*osc(t,.35)); x=fan(x,p,1,600,0,.26+.03*sm(u/1.2)+.010*osc(t,.3),mul=(.96,.88,.76),rev=-1); x=over(x,hand('give_dad',p,1360,.03,True),(.98,.90,.88)); return lens(x,t,(420,320),.72,1.08,1,1.0,1.1,.9,.17,.7,19,.36)
def hero(t,u,d):     # the one who earned it
    def sky(b,c): p=c.pt((0,300,44)); r=c.f*33/p[2]; return sun(1-(1-deep(b,(1.0,.66,.46),(.46,.50,.84)))*(1-blob(p,r*2.0)*np.float32([1,.60,.24])*.42),p,r,(1,.96,.82),6)
    cam,x,al,D=view('site',mv=(0,-.10+.02*u,1.0+.16*u),look=(0,10,2.6),sky=sky,nosun=True); a=stand('bk_dad_dn',cam,0,2.4,-.05,1.90,rotz=.005*osc(t,.22)); sh=shadow('bk_dad_dn',cam,0,2.4,-.05,1.90,(0,60,13),gz=0,blur=6); g=np.clip((up4(YY)-cam.pt((0,2.4,.05))[1]+30)/30,0,1); x=x*(1-.5*(sh*g)[...,None]*np.float32([.8,.9,1])); x=over(x,a,(.74,.62,.66)); p=cam.pt((0,300,44)); return crisp(lens(x,t,p[:2],.55,.90,1,1.3,1.5,1.0,.16,.9,20,.30),a,.80,(.78,.66,.70))
# ---------- the cut
T=lambda ph,after=0.,lead=.06:max(0,at(ph,after)-lead)
t1=T('By midnight'); mv_=T('First the movies'); re_=T('Then a restaurant'); ar_=T('Then the arcade'); fa_=T('Then the fair'); go_=T('Four hundred'); hm=T('He came home')-.45; hd=T('and handed'); bf=T('But his father'); dw=T("Don't worry"); ju=T('Just do one'); tm=T('Tomorrow'); an=T('And bring me'); ez=T('Easy'); so=T('So the next'); br_=T('Brick after'); un=T('Under the burning'); hb=T('His hands'); bb=T('His back'); ev=T('And every hour'); tn=T('That night'); pu=T('and put'); fs=T('His father smiled'); no_=T('No dad'); lk_=T("Let's keep"); we=T('We can eat'); hu=T('And his father pulled'); id_=T("I don't print"); eb=T('Every bill'); cm=T('came from',eb); ln=T('Last night'); tt=T('Tonight'); sb=T('So before'); rm=T('remember who'); gd=T('Good now')
CUTS=[(0,gift),(t1,street),(mv_,cinema),(re_,diner),(ar_,arcade),(fa_,fair),(go_,gone),
 (hm,lambda t,u,d:two(t,u,d,son='calm')),(hd,pay),(bf,lambda t,u,d:close(t,u,d,'dad','calm')),(dw,lambda t,u,d:two(t,u,d,son='sad',dad='smile',side=-1,sn=.05,dn=.03*sm(u/.6))),(ju,lambda t,u,d:close(t,u,d,'dad','smile',start=.10)),(tm,lambda t,u,d:close(t,u,d,'son','calm',seed=1,nod=lambda u:-.03*sm(u/.8))),(an,lambda t,u,d:close(t,u,d,'dad','calm',start=.24,nod=lambda u:.05*sm(u/.9))),(ez,lambda t,u,d:close(t,u,d,'son','smile',seed=4,start=.12,nod=lambda u:-.07*sm(u/.5))),
 (so,site),(br_,lay),(un,haul),(hb,knuckles),(bb,weary),(ev,longday),
 (tn,lambda t,u,d:two(t,u,d,who='work',son='sad',sn=.10)),(pu,lambda t,u,d:pay(t,u,d,True)),(fs,lambda t,u,d:close(t,u,d,'dad','smile',nod=lambda u:.04*sm(u/.8))),(gd+.05,lambda t,u,d:two(t,u,d,who='work',son='calm',dad='smile',side=-1,dn=.03*osc(t,.5))),
 (no_,lambda t,u,d:close(t,u,d,'work','sad',seed=3,start=.10,push=.22,nod=lambda u:-.05*sm(u/.25)+.035*osc(u,1.5)*max(0,1-u/1.2))),(lk_,grasp),(we,tablet),(hu,hug),(id_,oldhand),(eb,lambda t,u,d:haul(t,u,d,xs=(-.80,.72),dadmix=ramp(t,cm-.75,cm+.25),mode='dusk',rate=.80)),
 (ln,lambda t,u,d:street(t,u,d,True)),(tt,lambda t,u,d:tablet(t,u,d,True)),(sb,lambda t,u,d:two(t,u,d,who='work',son='smile',dad='smile',sn=.08+.03*osc(t,.3),dn=.06)),(rm,hero)]
SOFT={hu:.45,ln:.35,tt:.40,rm:.55,eb:.40,tn:.35}      # these melt into each other; the rest cut
HITS=[mv_,re_,ar_,fa_,so,un,no_,rm]
# ---------- falling counter during the night out
CNT=[(mv_,500,440),(re_,440,310),(ar_,310,220),(fa_,220,50)]
def counter(x,t):
    if not mv_<=t<go_+.05: return x
    v=500
    for a,p,q in CNT:
        if t>=a: v=mix(p,q,out3((t-a-.10)/.75))
    f=ImageFont.truetype('Cinzel.ttf',104); f.set_variation_by_axes([800]); im=Image.new('L',(W,170),0); s='$'+str(int(round(v))); dr=ImageDraw.Draw(im); cw=max(f.getlength(c) for c in '0123456789'); w=f.getlength('$')+cw*(len(s)-1); X=(W-w)/2; dr.text((X,120),'$',font=f,fill=255,anchor='ls'); X+=f.getlength('$')
    for c in s[1:]: dr.text((X+cw/2,120),c,font=f,fill=255,anchor='ms'); X+=cw
    q=cl((t-mv_)/.2)*cl((go_+.05-t)/.1); return gild(x,np.asarray(im,np.float32)/255*q,285,True)
def gild(x,m,y,big):
    h=m.shape[0]; r=x[y:y+h]; sh=np.clip(bl(m,16)*1.3+bl(m,4)*.6,0,1)[...,None]*.62; r=r*(1-sh)+np.float32([.01,.015,.04])*sh; g=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; g=np.clip((g-.28)/.44,0,1); col=np.float32([1,.93,.74])*(1-g)+np.float32([.96,.66,.28])*g if big else np.float32([1,.985,.95]); r=r*(1-m[...,None])+col*m[...,None]
    if big: r=1-(1-np.clip(r,0,1))*(1-np.clip(bl(m,22)[...,None]*GOLD*.42,0,1))
    x[y:y+h]=r; return x
# ---------- captions
CAP=[l.rsplit('|',1) for l in """A father gave his son|5
#five hundred dollars.|3
By midnight,|2
he had|2
#fifty left.|2
First, the movies.|3
Then a restaurant.|3
Then the arcade.|3
Then the fair,|3
with all of his friends.|5
#Four hundred|2
#and fifty dollars,|3
gone in one night.|4
He came home,|3
and handed his father|4
what was left.|3
But his father|3
wasn't angry.|2
“Don't worry|2
about it, son.|3
Just do one thing|4
for me.|2
Tomorrow, go and work|4
for one day.|3
And bring me|3
#fifty dollars.”|2
Easy, the son thought.|4
So the next morning,|4
he found work.|3
#Brick after brick.|3
Under the burning sun.|4
His hands|2
were bleeding.|2
His back|2
was breaking.|2
And every hour felt|4
like a whole day.|4
That night,|2
he came home,|3
and put fifty dollars|4
in his father's hand.|4
His father smiled.|3
“Good.|1
Now let's go|3
to a restaurant,|3
and spend it.”|3
#“No!|1
Dad, please.|2
Let's keep it.|3
We can eat what|4
we have at home.”|4
And his father|3
pulled him close.|3
“Now you understand,|3
son.|1
#I don't print|3
#this money.|2
Every bill|2
I ever gave you|4
came from a day|4
just like that one.”|4
Last night,|2
fifty dollars|2
was nothing.|2
Tonight,|1
#it was everything.|3
So before you spend it,|5
remember|1
#who earned it.|3""".split('\n')]
C=[]; i=0   # line, first word, off, [(on, end) per word]
for s,n in CAP: n=int(n); assert len(s.split())==n,s; C.append([s,WD[i]['a'],WD[i+n-1]['b'],[(w['a'],w['b']) for w in WD[i:i+n]]]); i+=n
assert i==len(WD),(i,len(WD))
for a,b in zip(C,C[1:]): a[2]=b[1] if b[1]-a[2]<.60 else a[2]+.45
C[-1][2]=DUR-.35
F1='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
@functools.lru_cache(8)
def capwords(s,big):   # every word sits where it will end up, so nothing moves as the line fills
    if big: f=ImageFont.truetype('Cinzel.ttf',112); f.set_variation_by_axes([800])
    else: f=ImageFont.truetype(F1,78)
    w=f.getlength(s)
    if w>930: f=f.font_variant(size=int(f.size*930/w)); (big and f.set_variation_by_axes([800])); w=f.getlength(s)
    o=[]; p=''; X=(W-w)/2
    for v in s.split():
        im=Image.new('L',(W,260),0); a=X+f.getlength(p); ImageDraw.Draw(im).text((a,130),v,font=f,fill=255,anchor='lm'); o.append((np.asarray(im,np.float32)/255,a+f.getlength(v)/2)); p+=v+' '
    return o
YEL=np.float32([1,.80,.12]); WHT=np.float32([1,.99,.96])
def captions(x,t):
    """a word is drawn only from the moment it is spoken: yellow while he says it, then white"""
    for s,a,b,T_ in C:
        if not a<=t<b: continue
        big=s[0]=='#'; y=1470 if s[:6]=='#Brick' else 1290; m=np.zeros((260,W),np.float32); gl=m.copy(); col=np.zeros((260,W,3),np.float32); L=capwords(s.lstrip('#'),big); fo=cl((b-t)/.12) if b-T_[-1][1]>.44 else 1
        for j,((g,cx),(on,en)) in enumerate(zip(L,T_)):
            if t<on: break
            off=T_[j+1][0] if j+1<len(T_) else en; q=out3((t-on+1/FPS)/.12); d=sm((t-off+(.09 if j+1<len(T_) else 0))/.10); k=mix(1.10,1,q)
            if k>1.001: g=cv2.warpAffine(g,np.float32([[k,0,cx*(1-k)],[0,k,130*(1-k)]]),(W,260))
            g=g*q*fo; c=YEL*(1-d)+WHT*d; m=np.maximum(m,g); col=np.maximum(col,(g>0)[...,None]*c); gl=np.maximum(gl,g*(1-d))
        r=x[y:y+260]; sh=np.clip(bl(m,16)*1.3+bl(m,4)*.7,0,1)[...,None]*.66; r=r*(1-sh)+np.float32([.01,.015,.04])*sh; r=r*(1-m[...,None])+col*m[...,None]
        r=1-(1-np.clip(r,0,1))*(1-np.clip(bl(gl,18)[...,None]*GOLD*(.42 if big else .30),0,1)); x[y:y+260]=r
    return x
def shot(k,t): a=CUTS[k][0]; b=CUTS[k+1][0] if k+1<len(CUTS) else DUR; return np.clip(CUTS[k][1](t,t-a,b-a),0,1)
NOCAP=os.environ.get('NOCAP')   # frames without captions; cap.py adds them afterwards
def frame(n):
    t=n/FPS; k=max(i for i,c in enumerate(CUTS) if c[0]<=t+1e-6); x=shot(k,t); a=CUTS[k][0]
    if a in SOFT and t-a<SOFT[a]: q=sm((t-a)/SOFT[a]); x=shot(k-1,t)*(1-q)+x*q
    for h in HITS:
        d=t-h
        if 0<=d<.3: x=1-(1-x)*(1-np.float32([1,.86,.62])*.30*math.exp(-d*13))
    x=counter(np.float32(np.clip(x,0,1)),t); x=x if NOCAP else captions(np.float32(np.clip(x,0,1)),t)
    if t>DUR-.35: x=x*mix(1,.0,ramp(t,DUR-.35,DUR-.02))
    g=np.random.default_rng(n).standard_normal((H//2,W//2,1)).astype(np.float32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; x=x+g*.015*(1.15-x.mean(2,keepdims=True)); return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    od=os.environ.get('OUT','out/fr'); os.makedirs(od,exist_ok=True); a=sys.argv[1]
    if a=='cuts': json.dump(dict(DUR=DUR,hook=0,gift=t1,**{k:round(float(globals()[k]),3) for k in 'mv_ re_ ar_ fa_ go_ hm hd bf dw ju tm an ez so br_ un hb bb ev tn pu fs no_ lk_ we hu id_ eb cm ln tt sb rm gd'.split()}),open('audio/cues.json','w'))
    if a=='cuts': print(DUR,NF,' '.join(f'{c[0]:.2f}' for c in CUTS)); sys.exit()
    if a[0]=='=': L=[int(float(v)*FPS) for v in a[1:].split(',')]
    else: n=int(sys.argv[2]); L=range(int(a)*NF//n,(int(a)+1)*NF//n)
    for f in L: cv2.imwrite(f'{od}/{f:05d}.jpg',frame(f)[...,::-1],[1,97])
