"""Flies a camera through the path-traced plates (depth re-projection), stands the drawings in them, then the lens:
gold glare, blue anamorphic streaks, rays, mist, dust, soft edges, grain, captions.  comp.py <first> <step> | comp.py =f,f,..  -> out/fr/%05d.jpg"""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import sys,json,math,cv2,exr,numpy as np; from functools import lru_cache; from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FPS=1080,1920,24; DUR=54.0; NF=int(DUR*FPS); A3=lambda *v:np.array(v,np.float64)
sm=lambda x:(lambda v:v*v*(3-2*v))(max(0.,min(1.,x))); cl=lambda x,a=0.,b=1.:max(a,min(b,x)); mix=lambda a,b,k:a+(b-a)*k; ramp=lambda t,a,b:sm((t-a)/(b-a))
def bl(x,s): return cv2.GaussianBlur(x,(0,0),s) if s>.25 else x
def small_blur(x,s):  # large blurs on a reduced copy
    k=max(1,int(s/5)); 
    if k<2: return bl(x,s)
    y=cv2.resize(x,(x.shape[1]//k,x.shape[0]//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(y,(0,0),s/k),(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
# ---------- plates
class Plate:
    def __init__(s,n):
        P=f'out/plates/{n}'; j=json.load(open(P+'.json')); rd=lambda p:cv2.imread(p,-1)
        a=rd(P+'_set.png').astype(np.float32)/65535; s.h,s.w=a.shape[:2]; k=s.h/j['H']; s.f=j['f']*k; s.f1=j['f1']; s.R=np.array(j['R']); s.C=np.array(j['C']); s.one=j['one']
        al=a[...,3:] if a.shape[2]==4 and not s.one else np.ones_like(a[...,:1]); s.set=np.dstack([a[...,2::-1]*al,al]).astype(np.float32)
        def dz(p,near):   # the nearer surface wins at every edge, so silhouettes move as one piece; empty sky takes the nearest object's depth (layers) or infinity
            z=exr.read(p); z=np.where(z<=.02,1e6,z).astype(np.float32); z=cv2.erode(z,np.ones((3,3))); z=cv2.resize(z,(s.w//3,s.h//3),interpolation=cv2.INTER_NEAREST); z=cv2.erode(z,np.ones((3,3))); e=z>9e5
            if near and e.any() and not e.all():
                _,L=cv2.distanceTransformWithLabels(e.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); T=np.zeros(L.max()+1,np.float32); T[L[~e]]=z[~e]; f=T[L]; z=np.where(e,cv2.GaussianBlur(f,(0,0),6),z)
            else:
                z[e]=3000
                if s.one: k=max(3,int(s.w/3/90)|1); z=1/cv2.GaussianBlur(1/cv2.erode(z,np.ones((k,k))),(0,0),k*.55)   # soft-focus edges stretch instead of tearing
            return z.astype(np.float32)
        s.z=dz(P+'_z.exr',not s.one); s.bg=None
        if not s.one: s.bg=rd(P+'_bg.png').astype(np.float32)[...,2::-1]/65535; s.bg=s.bg.copy(); s.bgz=dz(P+'_bgz.exr',False)
        # where is the ground? (for drawn shadows)
        v,u=np.mgrid[0:s.h//3,0:s.w//3].astype(np.float32); X=s.world(u*3,v*3,s.z); s.floor=((np.abs(X[...,2]+(.01 if n=='wide' else .06))<(.05 if n=='wide' else .22))&(s.z<14)&((np.abs(X[...,0])<.86) if n=='wide' else True)).astype(np.float32); s.X=X
    def world(s,u,v,z): d=np.stack([(u-s.w/2)/s.f,(s.h/2-v)/s.f,-np.ones_like(u)],-1)*z[...,None]; return d@s.R.T+s.C
@lru_cache(4)
def plate(n): return Plate(n)
def rot(yaw,pitch,roll):
    cy,sy,cx,sx,cz,sz=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
class Cam:
    def __init__(s,P,mv=(0,0,0),look=None,lk=1,zoom=1,ypr=(0,0,0),loc=None):
        s.C=(A3(*loc) if loc else P.C+P.R@A3(mv[0],mv[1],-mv[2])); R=P.R
        if look is not None:
            d=R.T@(A3(*look)-s.C); yaw=-math.atan2(d[0],-d[2])*lk; pit=math.atan2(d[1],math.hypot(d[0],d[2]))*lk; R=R@rot(yaw,pit,0)
        s.R=R@rot(*ypr); s.f=P.f1*zoom; s.M=np.array([[s.f,0,-W/2],[0,-s.f,-H/2],[0,0,-1]])@np.hstack([s.R.T,(-s.R.T@s.C)[:,None]])
    def pt(s,X): p=s.M@np.append(A3(*X),1); return p[0]/p[2],p[1]/p[2],p[2]
def warp(P,cam,layer='set',extra=None):
    img,z=(P.set,P.z) if layer=='set' else (P.bg,P.bgz); g=3; v,u=np.mgrid[0:H//g,0:W//g].astype(np.float32); u=u*g+g/2-.5; v=v*g+g/2-.5
    d=(np.stack([(u-W/2)/cam.f,(H/2-v)/cam.f,-np.ones_like(u)],-1)@cam.R.T).astype(np.float32); C0=(cam.C-P.C).astype(np.float32); Ri=P.R.astype(np.float32)
    a=d@Ri; b=C0@Ri; q=a/-a[...,2:]; mu=P.w/2+q[...,0]*P.f; mv=P.h/2-q[...,1]*P.f; D=cv2.remap(z,(mu/3).astype(np.float32),(mv/3).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
    for _ in range(5):
        p=a*D[...,None]+b; zc=np.maximum(-p[...,2],.05); mu=(P.w/2+p[...,0]/zc*P.f).astype(np.float32); mv=(P.h/2-p[...,1]/zc*P.f).astype(np.float32); z0=cv2.remap(z,mu/3,mv/3,1,borderMode=cv2.BORDER_REPLICATE); D=D*np.clip(z0/zc,.5,2)
    up=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR); MU,MV=up(mu),up(mv); o=cv2.remap(img,MU,MV,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); o=np.clip(o,0,1)
    return (o,cv2.remap(P.floor,MU/3,MV/3,1),up(D)) if layer=='set' else o
def dusk(b,m): k=np.clip((b.max(2,keepdims=True)-.62)/.25,0,1); return b*(np.float32(m)*(1-k)+k)   # darker sky, but the moon keeps its light
# ---------- drawings
@lru_cache(40)
def art(n,flip=False):
    a=cv2.imread(f'out/art/{n}.png',-1); a=a[...,[2,1,0,3]] if a.shape[2]==4 else np.dstack([a[...,::-1],np.full(a.shape[:2],255,np.uint8)]); a=a.astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a[:,::-1].copy() if flip else a
@lru_cache(80)
def artk(n,flip,k): a=art(n,flip); return a if k>=1 else cv2.resize(a,(max(2,int(a.shape[1]*k)),max(2,int(a.shape[0]*k))),interpolation=cv2.INTER_AREA)
def put(a,Hm,blur=0): o=cv2.warpPerspective(a,Hm,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return bl(o,blur)
def snap(k): 
    for q in (.12,.18,.25,.35,.5,.7): 
        if k<=q: return q
    return 1
def card3(n,cam,o,ex,ey,flip=False,blur=0):
    """drawing on a 3D parallelogram: o = lower-left, ex/ey = full width/height vectors"""
    o,ex,ey=A3(*o),A3(*ex),A3(*ey); a0=art(n,flip); p=[cam.pt(q)[:2] for q in (o,o+ey)]; k=snap(math.dist(*p)/a0.shape[0]); a=artk(n,flip,k); h,w=a.shape[:2]
    G=np.column_stack([np.append(ex/w,0),np.append(-ey/h,0),np.append(o+ey,1)]); return put(a,cam.M@G,blur)
def stand(n,cam,x,y,z,h,flip=False,rotz=0,tilt=0,blur=0):
    a=art(n,flip); w=h*a.shape[1]/a.shape[0]; ex=A3(math.cos(rotz),0,math.sin(rotz))*w; ey=A3(-math.sin(rotz),math.sin(tilt),math.cos(rotz)*math.cos(tilt))*h; return card3(n,cam,A3(x,y,z)-ex/2,ex,ey,flip,blur)
def shadow(n,cam,x,y,z,h,L,flip=False,rotz=0,tilt=0,gz=0,blur=7):
    a=artk(n,flip,.25); hh,ww=a.shape[:2]; w=h*ww/hh; ex=A3(math.cos(rotz),0,math.sin(rotz))*w; ey=A3(-math.sin(rotz),math.sin(tilt),math.cos(rotz)*math.cos(tilt))*h; o=A3(x,y,z)-ex/2
    G=np.column_stack([np.append(ex/ww,0),np.append(-ey/hh,0),np.append(o+ey,1)]); L=A3(*L)
    S=np.zeros((4,4)); lz=L[2]-gz   # X' = L+(X-L)*lz/(lz-(X.z-gz))
    for i in range(3): S[i,i]+=lz; S[i,2]-=L[i]-(0 if i<2 else 0); S[i,3]+=L[i]*gz if i<2 else 0
    S[2]=[0,0,-gz,0]; S[2,2]=0; S[2]=np.array([0,0,-1,L[2]])*gz; S[3]=[0,0,-1,L[2]]
    return put(a[...,3],cam.M@S@G,blur)
def flat(n,cx,cy,w,ang=0,flip=False,blur=0,sq=1):
    a0=art(n,flip); k=snap(w/a0.shape[1]); a=artk(n,flip,k); h_,w_=a.shape[:2]; s=w/w_; c,q=math.cos(ang),math.sin(ang); M=np.array([[c*s,-q*s*sq,cx-(c*w_-q*sq*h_)*s/2],[q*s,c*s*sq,cy-(q*w_+c*sq*h_)*s/2],[0,0,1.]]); return put(a,M,blur)
def over(x,a,mul=(1,1,1)): return x*(1-a[...,3:])+a[...,:3]*np.float32(mul)
# ---------- light
YY,XX=np.mgrid[0:H//4,0:W//4].astype(np.float32); YY=YY*4+2; XX=XX*4+2
GOLD=np.float32([1.0,.66,.30]); BLUE=np.float32([.34,.58,1.0]); up4=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
def lens(x,t,sun=None,vis=1.,glare=1.,warm=1.,streak=1.,rays=1.,leak=.5,mist=.16,dust=.0,seed=0,vig=.30,edge=1.):
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); lum=s.max(2,keepdims=True); br=s*np.clip((lum-.70)/.28,0,1)
    tint=mix(np.float32([.80,.90,1.05]),np.float32([1.15,.84,.55]),warm)
    G=(bl(br,3)*.30+bl(br,10)*.42+small_blur(br,34)*.62)*tint*glare
    st=cv2.blur(cv2.blur(cv2.blur(br,(91,1)),(91,1)),(61,3)); st=cv2.blur(cv2.blur(st,(1,33)),(1,33)); G+=st*(BLUE*.95+GOLD*.30)*1.25*streak*glare
    if sun is not None and vis>.01:
        sx,sy=sun; fl=1+.05*math.sin(t*9)+.04*math.sin(t*23.); r=np.hypot(XX-sx,YY-sy); v=vis*fl*glare
        hal=(np.exp(-r/85)*.55+np.exp(-r/300)*.34+np.exp(-(r/760)**2)*.16)[...,None]*mix(np.float32([.72,.86,1.05]),np.float32([1.05,.66,.32]),warm)
        an=np.arctan2(YY-sy,XX-sx); spk=(np.exp(-np.abs(YY-sy)/5)*np.exp(-np.abs(XX-sx)/420)*.62)[...,None]*BLUE*1.15+(np.exp(-np.abs(YY-sy)/2.4)*np.exp(-np.abs(XX-sx)/230)*.55)[...,None]
        ry=(np.clip(np.sin(an*7+1.3+t*.05)*.5+np.sin(an*13-t*.08)*.3+np.sin(an*29+2)*.2,0,1)**1.6*np.exp(-r/520))[...,None]*mix(np.float32([.6,.78,1.0]),GOLD,warm)*.26*rays
        gh=0
        for k,rad,c,a in ((-.55,120,GOLD,.05),(-.9,52,BLUE,.10),(-1.25,210,BLUE,.035),(.45,36,GOLD,.10),(-1.7,86,np.float32([1,.42,.34]),.05)):
            gx,gy=W/2+(sx-W/2)*k,H/2+(sy-H/2)*k; q=np.hypot(XX-gx,YY-gy); gh=gh+(np.clip((rad-q)/10,0,1)*(.45+.55*(q/rad)**3))[...,None]*c*a
        G+=(hal+spk*streak+ry+gh)*v
        z=br.copy(); cx,cy=sx/4,sy/4      # true rays: smear the highlights away from the sun
        for k in (1.03,1.06,1.12,1.24): z=.5*z+.5*cv2.warpAffine(z,np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]]),(W//4,H//4))
        G+=bl(z,3)*tint*.40*rays*glare
    if leak: 
        a,b=.5+.5*math.sin(t*.7+seed),.5+.5*math.sin(t*.53+seed*2+1)
        G+=(np.exp(-((XX-(W+60))/330)**2-((YY-(300+700*a))/620)**2)*.30*leak)[...,None]*GOLD*1.1+(np.exp(-((XX+80)/300)**2-((YY-(1500-600*b))/560)**2)*.20*leak)[...,None]*BLUE
    if dust:
        rg=np.random.default_rng(77+seed); D=np.zeros((H//4,W//4),np.float32)
        for i in range(46):
            px,py,rr,sp,ph=rg.uniform(0,W),rg.uniform(0,H),rg.choice([3,4,6,10,18],p=[.34,.3,.2,.11,.05]),rg.uniform(8,34),rg.uniform(0,6); X=(px+sp*t*1.3+20*math.sin(t*.8+ph))%W; Y=(py-sp*t+16*math.cos(t*.6+ph))%H
            cv2.circle(D,(int(X/4*16),int(Y/4*16)),int(rr/4*16),float((.5+.5*math.sin(t*1.7+ph))*(.42 if rr<8 else .12)),-1,cv2.LINE_AA,4)
        G+=bl(D,.8)[...,None]*np.float32([1,.78,.5])*dust
    m=small_blur(x,16); x=x*(1-mist)+m*mist*1.10; G=up4(np.float32(G)); x=1-(1-np.clip(x,0,1))*np.exp(-np.maximum(G,0)*1.05)
    yy=np.abs(np.linspace(-1,1,H,dtype=np.float32))[:,None,None]
    if edge: e=np.clip((yy-.62)/.38,0,1)*.75*edge; x=x*(1-e)+bl(x,5)*e
    l=x.mean(2,keepdims=True); x=x+(1-l)**2*np.float32([-.020,.000,.034])+l*(1-l)*np.float32([.030,.006,-.026]); x=x*1.03-.012   # blue shadows, gold highlights
    xx=np.linspace(-1,1,W,dtype=np.float32)[None,:,None]; x=x*(1-vig*np.clip(xx**2*.42+yy**2*.62,0,1.2)); return x
@lru_cache(1)
def maria():
    rg=np.random.default_rng(12); n=sum(cv2.resize(rg.standard_normal((k,k)).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC)*w for k,w in ((5,1),(11,.55),(26,.25))); return np.clip(n*.55+.25,0,1)
def moonface(x,p,rad):   # faint grey seas, only on the bright disc
    M=np.float32([[rad/256,0,p[0]-rad],[0,rad/256,p[1]-rad]]); m=cv2.warpAffine(maria(),M,(W,H)); d=np.clip((rad*1.0-up4(np.hypot(XX-p[0],YY-p[1])))/14,0,1); k=(m*d)[...,None]*np.clip((x.min(2,keepdims=True)-.80)/.12,0,1); e=d[...,None]*np.clip((x.min(2,keepdims=True)-.80)/.12,0,1); return x*(1-k*np.float32([.13,.10,.06])-e*np.float32([.05,.03,.0]))
def seen(alpha,p):  # how much of the light source is uncovered
    x,y=p[:2]; r=26; x0,y0=int(x-r),int(y-r)
    if x<-300 or x>W+300 or y<-200 or y>H+200: return 0
    c=alpha[max(0,y0):max(1,y0+2*r),max(0,x0):max(1,x0+2*r)]; return float(1-c.mean()) if c.size else .55
def grade(x,mul,sat=1,gam=1): 
    x=np.clip(x,0,1)*np.float32(mul); l=x.mean(2,keepdims=True); x=l+(x-l)*sat; return np.clip(x,0,1)**gam if gam!=1 else x
MOON=(9.2,75,9.4); MR=4.2
# ---------- shots: each takes t (film seconds) and u (seconds since the cut)
def doorway(t,k,man=None,shut=None,notes=(),glare=1.,seed=0,ex=1.,shake=0):
    P=plate('wide'); j=lambda a:math.sin(t*a); cam=Cam(P,loc=(-.28+.24*k+.003*j(31)+shake*j(83)*.02,-3.35+1.45*k,1.28-.02*k+.003*j(37)+shake*j(71)*.02),look=(.05,2.0,.86+.10*k)); b=dusk(warp(P,cam,'bg'),(.50,.52,.68)); s,fl,_=warp(P,cam); al=s[...,3:]; S=s[...,:3]; front=None
    if shut is not None and shut<1:
        y=mix(cam.pt((0,2.05,2.3))[1],cam.pt((0,2.05,-.05))[1],shut); yy=np.arange(H,dtype=np.float32)[:,None,None]; m=np.clip((yy-y)/5,0,1); b=b*(1-m)+np.float32([.045,.06,.10])*m+np.exp(-np.abs(yy-y)/16)*np.float32([1,.8,.5])*.9; S=S*(.42+.58*shut)
    if man:
        n,x,y,z,rz,tl=man; a=stand(n,cam,x,y,z,1.86,rotz=rz,tilt=tl); sh=shadow(n,cam,x,y,z,1.86,(.95,6.6,2.95),rotz=rz,tilt=tl,gz=-.01)*fl*(1 if y<2.6 else max(0,1-(y-2.6)*2))*(1 if z>-1.6 else 0)
        S=S*(1-.80*sh[...,None]*np.float32([1,.94,.86])); 
        cards=[]
        for X,Y,Z,an,o in sorted(notes,key=lambda n:-n[1]):
            e1=A3(math.cos(an),0,math.sin(an))*.19; e2=A3(-math.sin(an)*.4,.2,math.cos(an)*abs(math.sin(an*.7+1)))*.085; cd=card3('bill',cam,A3(X,Y,Z),e1,e2,blur=max(.5,4.5-2.2*(Y-cam.C[1])))*o
            if Y>2: b=over(b,cd,(.80,.90,.92))
            else: cards.append(cd)
        if y>1.99: b=over(b,a,(.98,.98,1.02))
        else: front=a
    x=b*(1-al)+S; A=al[...,0].copy()
    if man:
        for cd in cards: x=over(x,cd,(.78,.76,.74))
    if front is not None: x=over(x,front,(.9,.92,1.0)); A=np.maximum(A,front[...,3])
    if man and y>1.99: A=np.maximum(A,a[...,3])
    p=cam.pt(MOON); v=seen(A,p)*(1 if shut is None else float(shut>.45)); return moonface(lens(grade(x,(1.0*ex,.985*ex,1.03*ex),1.08),t,p[:2],v*.78,glare*1.05,.55,1.1,1.1,.7,.16,.5,seed,.26),p,cam.f*MR/p[2])
def stream(t,t1):
    L=[]; rg=np.random.default_rng(31)     # loose twenties, sucked down the cabin and out of the door
    for i in range(34):
        s=t1+i*.075+rg.uniform(0,.05); q=t-s; a,ph,sp=rg.uniform(0,2*math.pi),rg.uniform(0,6),rg.uniform(1.9,3.4); r0=rg.uniform(.34,.62)
        if 0<q<2.4: y=-2.9+sp*q+1.0*q*q; X=r0*math.cos(a)*(1+.10*math.sin(q*5+ph)); L.append((X,y,1.12+.72*r0*math.sin(a)+.05*math.sin(q*6+ph)-(.10*max(0,y-2)**2),ph+q*8,min(1,q*8)))
    return L
def jump(t,t0,k,seed=0,glare=1.):  # t0 = the moment he leans
    j=t-t0; lean=sm(j/.40); fall=max(0,j-.30); i=int(t*12)%10; man=None if fall>1.0 else (f'back_{i}',.012*math.sin(t*1.7),2.06+.10*lean+1.5*fall,-.035-2.4*fall*fall,.02*math.sin(t*1.9),.20*lean+.5*fall)
    return doorway(t,k,man,notes=stream(t,.35) if t0<5 else (),glare=glare,seed=seed,shake=.5*math.exp(-max(0,j-.3)*3) if j>.3 else 0)
def bills(x,t,seed,n,rmin,rmax,spd):
    rg=np.random.default_rng(seed); L=[]
    for i in range(n): L.append((rg.uniform(rmin,rmax),rg.uniform(-.1,1.1),rg.uniform(0,1),rg.uniform(-3,3),rg.uniform(2,6),rg.uniform(0,6)))
    for w,px,py,a,q,ph in sorted(L): 
        X=px*W+60*math.sin(t*2+ph); Y=((py-t*spd*(.5+w/rmax))%1.3-.15)*H; o=flat('bill',X,Y,w,a+t*q*.5,sq=.25+.75*abs(math.sin(t*q+ph)),blur=.6+max(0,(w-170)/28)); x=over(x,o,(.62,.72,.86) if w<170 else (.42,.50,.64))
    return x
def nightfall(x,D):
    x=fog(x,D,60,300,(.44,.46,.60),.55); g=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; x=x*(np.float32([.62,.68,.82])*(1-g)+np.float32([.80,.82,.92])*g)
    m=np.clip((g-.70)/.24,0,1)**1.3*.92; return x*(1-m)+(small_blur(x,60)*.35+np.float32([.10,.15,.28]))*m   # mist closes the bottom of the frame
def fall1(t,u):
    P=plate('fall'); cam=Cam(P,mv=(-3+2*u,6-9*u,4*u),ypr=(.02*math.sin(u*3),-.05-.03*u,.10-.10*u)); x,_,D=warp(P,cam); x=x[...,:3]; x=nightfall(x,D); x=bills(x,t,4,16,60,150,.55)
    q=sm(u/1.2); a=flat(f'fall_{int(t*12)%6}',mix(470,560,q)+8*math.sin(t*21),mix(640,1010,q)+7*math.cos(t*17),mix(1240,900,q),-.30+.55*q,blur=.8); al=a[...,3]; x=over(x,a,(.80,.84,.98)); x=bills(x,t,9,4,220,420,.9); p=cam.pt((40,420,52)); return moonface(lens(x,t,p[:2],seen(al,p)*.95,1.1,.45,1.2,1.2,.7,.18,.3,1,.28),p,cam.f*36/p[2])
def fall2(t,u):
    P=plate('fall'); q=u/1.95; cam=Cam(P,mv=(2+2*u,2-6*u,8*u),ypr=(-.01*u,-.075-.012*u,-.05+.02*u)); x,_,D=warp(P,cam); x=nightfall(x[...,:3],D); s=mix(420,9,1-(1-cl(q*1.08))**2.6); a=flat(f'fall_{int(t*12)%6}',mix(560,455,sm(q)),mix(620,1290,cl(q*1.05)**.8),max(s,6),-.3+2.0*q,blur=.8)*(1-ramp(q,.80,.96)); x=over(x,a,(.75,.8,.95)); x=bills(x,t,14,9,30,70,.35); p=cam.pt((40,420,52)); return moonface(lens(x,t,p[:2],.95*seen(a[...,3],p),1.1,.5,1.2,1.2,.8,.18,.3,2,.30),p,cam.f*36/p[2])
def fog(x,D,z0,z1,c,mx): k=np.clip((D-z0)/(z1-z0),0,1)**.8*mx*(1-np.clip((D-z1*1.06)/(z1*.08),0,1)); k=up4(small_blur(cv2.resize(k.astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA),6))[...,None]; return x*(1-k)+np.float32(c)*k
def skyjet(t,u,flip=False,night=False):
    P=plate('sunsetjet'); d=1 if not flip else -1; cb=Cam(P,mv=(-5+3.4*u,1.2*math.sin(u*.5),1+2.2*u)); cs=Cam(P,mv=(-1.2+.9*u,.35*math.sin(u*1.1),1+3.0*u),ypr=(0,0,.010*math.sin(u*1.3))); b=warp(P,cb,'bg'); s,_,_=warp(P,cs); al=s[...,3:]; x=b*(1-al)+s[...,:3]; p=cb.pt((34,420,16)); v=seen(al[...,0],p)
    if flip: x=x[:,::-1].copy(); p=(W-p[0],p[1])
    if night: x=grade(x,(.80,.74,.98),1.05)
    return lens(x,t,p[:2],v*1.0,(.92 if not night else 1.0),.95 if not night else .7,1.25,1.3,.8,.16,.25,3,.24)
def seat(t,u,k,zoom=1,look=None,lk=0,glint=None,night=0,dark=1.,seed=4):
    P=plate('port'); cam=Cam(P,loc=(.16+.05*k,-3.05+.42*k,1.30),look=look or (.16+.05*k,.4,1.22+.03*k),zoom=zoom); b=warp(P,cam,'bg'); s,_,_=warp(P,cam); al=s[...,3:]; x=b*(1-al)+s[...,:3]; i=0 if glint is None else int(cl((t-glint)*12+1,0,8)) if 0<=(t-glint)*12<8 else 0
    if night: x=grade(x,(mix(1,.42,night),mix(1,.55,night),mix(1,1.0,night)),1.0)
    a=stand(('port_' if night>.5 else 'ports_')+str(i),cam,-.10,.22,-.02+.004*math.sin(t*2.2),1.80); x=over(x,a,np.float32([1,.97,.96])*dark if night<=.5 else np.float32([.80,.86,1.06])*dark); A=np.maximum(al[...,0],a[...,3]); p=cam.pt((2.75,19,2.1)); return lens(x,t,p[:2],seen(A,p)*(1 if not night else .8),1.0,1-.65*night,1.1,1.2,.9,.17,.9,seed,.28)
def amber(x): k=np.clip((x[...,:1]-x[...,2:3]-.42)/.22,0,1); return x*(1-k*np.float32([.18,.30,.45]))   # orange juice into bourbon
def bourbon(t,u):
    P=plate('tray'); cam=Cam(P,mv=(-.015+.012*u,.0,.03+.07*u),look=(.79,.40,.95),lk=.8,zoom=1.18); x,_,_=warp(P,cam); p=cam.pt((1.0,19,2.5)); return lens(amber(x[...,:3]),t,p[:2],.95,1.15,1,1.2,1.4,1,.2,1,5,.28)
def pass_note(t,u):
    P=plate('tray'); cam=Cam(P,mv=(-.005-.008*u,.0,.01+.05*u),look=(.70,.34,.92),lk=.6); x,_,_=warp(P,cam); x=bl(amber(x[...,:3]),2.2); q=1-(1-cl(u/.75))**3; X=mix(.10,.54,q); T=A3(0,math.cos(.75),math.sin(.75)); o=A3(X,.02,.845); sh=card3('note_0',cam,o+A3(.015,.0,-.02),(.17,.02,0),T*.118,blur=9); x=x*(1-.5*sh[...,3:]); x=over(x,card3('note_0',cam,o,(.17,.02,.004),T*.118),(.80,.72,.63)); x=over(x,card3('hand',cam,A3(X-.26,.0,.79),(.39,.02,0),T*.25)); p=cam.pt((1.0,19,2.5)); return lens(x,t,p[:2],.95,1.1,1,1.1,1.3,1,.18,.9,6,.28)
def duo(t,mv,zoom=1,look=None): P=plate('duo'); cam=Cam(P,mv=mv,zoom=zoom,look=look); b=warp(P,cam,'bg'); s,_,_=warp(P,cam); return P,cam,b*(1-s[...,3:])+s[...,:3],s[...,3]
SUN2=(1.02,19,1.75)
def smile(t,u):
    P,cam,x,al=duo(t,(-.03+.03*u,0,.05+.10*u)); a=stand('att_1' if u>.35 else 'att_0',cam,.74,.22,-.10+.004*math.sin(t*2),1.80,True,rotz=.02*sm(u/.8)); x=over(bl(x,1.5),a); q=sm(u/.5); x=over(x,flat('note_0',mix(150,290,q),1375,390,-.30,blur=3),(.78,.70,.62)); x=over(x,flat('hand',mix(-130,20,q),1570,820,-.38,blur=3)); x=np.float32(x); p=cam.pt(SUN2); return lens(x,t,p[:2],seen(np.maximum(al,a[...,3]),p),1.1,1,1.1,1.2,1,.18,.8,7,.26)
def purse(t,u):
    P,cam,x,al=duo(t,(.05*u,-.25,.3),1.1); x=grade(bl(x,9),(.72,.66,.72)); q=cl(u/.62)**1.9; x=over(x,flat('note_0',560+30*math.sin(u*5),mix(330,1330,q),470,-.5+.9*q,blur=.6+5*q*(1-q)*2),(.80,.72,.64)); dip=10*math.sin(cl((u-.6)/.3)*math.pi); x=over(x,flat('purse',540,1500+dip,1180,.0)); return lens(x,t,(900,260),.75,1.0,1,1,1.2,1,.18,.9,8,.30)
def whisper(t,u):
    q=sm(u/1.0); P,cam,x,al=duo(t,(.0,.02,.05+.09*u)); x=grade(bl(x,1.8),(.80,.76,.86)); g=t-17.9; i=int(g*12)+1 if 0<=g*12<8 else 0; h=1.42; a=stand('att_0',cam,1.17,.30,.27,h,True,rotz=.02); b=stand(f'ports_{i}',cam,mix(-.04,.09,q),.18,.24+.003*math.sin(t*2.4),h,rotz=mix(.0,-.085,q)); x=over(x,a,(.86,.82,.88)); x=over(x,b,(.92,.88,.92)); p=cam.pt(SUN2); return lens(x,t,p[:2],seen(np.maximum(np.maximum(al,a[...,3]),b[...,3]),p),1.1,.95,1.2,1.3,.7,.18,.7,9,.36)
def bomb_note(t,u):
    P=plate('tray'); cam=Cam(P,mv=(0,0,.2+.05*u),look=(.72,.4,.9),lk=.8); x,_,_=warp(P,cam); x=grade(bl(x[...,:3],12),(.62,.55,.60)); k=1+.05*u+.10*math.exp(-u*9); a=flat('note_1',540,900,1000*k,-.045); s=flat('note_1',560,945,1010*k,-.045,blur=26); x=over(x*(1-.55*s[...,3:]),a,(.86,.80,.72)); sh=np.clip(1-np.abs((XX+YY*.35)-(200+900*u))/360,0,1)[...,None]; x=x*(.86+.24*up4(np.float32(np.dstack([sh]*3)))*np.float32([1.05,.95,.8])); return lens(x,t,(960,180),.8,1,1,1.1,1.2,1,.15,.8,10,.36)
CASE=[(19.48,(.0,.05,.12),1.0,0),(20.90,(-.09,-.03,.055),1.95,1),(21.95,(.09,.0,.10),2.1,2),(22.71,(.155,-.0,.055),2.0,3)]
def case(t,u,i):
    _,lk,z,_=CASE[i]; P=plate('case'); op=ramp(t,19.55,20.35) if i==0 else 1; sg=(1,-1,1,-1)[i]; cam=Cam(P,mv=(sg*(.03-.03*u),.0,.02+.035*u),look=lk,zoom=z*(1+.05*u)); x,_,D=warp(P,cam); x=x[...,:3]*mix(.05,1,op); x=grade(x,(1.12,1.02,1.04),1.06); g=up4(np.float32(np.exp(-((XX-540)/520)**2-((YY-1060)/360)**2)))[...,None]*(1-abs(2*op-1))*.55 if i==0 else 0
    x=x+g*GOLD; return lens(x,t,(1010 if sg>0 else 60,420),.55*op,1.1,.95,1.1,1,.8,.17,.7,11+i,.36)
def money(t,u,i):
    P=plate('money'); lk,z,mv=[((.0,.12,.12),1.0,(-.07+.05*u,.0,.04+.05*u)),((.05,.9,.27),1.42,(-.05+.07*u,.04,.05)),((-.08,.08,.13),1.55,(.03-.05*u,.02,.05+.05*u))][i]; cam=Cam(P,mv=mv,look=lk,zoom=z); x,_,_=warp(P,cam); return lens(grade(x[...,:3],(1.10,1.03,1.0),1.05),t,(930,520) if i!=1 else (140,420),.62,1.15,.9,1.1,1.1,.9,.18,.9,15+i,.32)
def jets(t,u):
    P=plate('nightjet'); q=sm((t-30.35)/1.0); z=mix(1.95-.05*u,1.0,q); lk=mix(A3(2.0,62,7.5),A3(0,40,1.2),q); cam=Cam(P,mv=(-1.2+.7*u,.3*math.sin(u*1.2),mix(0,1.5,q)+.8*u),look=tuple(lk),zoom=z,ypr=(0,0,.02*math.sin(u*.9))); cb=Cam(P,mv=(-3+1.5*u,0,2*u),look=tuple(lk),zoom=z,ypr=(0,0,.02*math.sin(u*.9))); b=warp(P,cb,'bg'); b=dusk(b,(.58,.62,.74)); s,_,_=warp(P,cam); al=s[...,3:]; x=b*(1-al)+s[...,:3]
    for X,on in (((-9.6+.1,4.5,-1.4),1),((5.75,-3.6,-5.9),1)): # afterburner flicker
        a,c,_=cam.pt(X); r=np.hypot(XX-a,YY-c); x=x+up4(np.float32(np.exp(-r/(26*z))*(.42+.14*math.sin(t*61)+.1*math.sin(t*97))))[...,None]*GOLD*q
    if (t*1.6)%1<.14: a,c,_=cam.pt((.1,42.2,14.1)); x=x+up4(np.float32(np.exp(-np.hypot(XX-a,YY-c)/14)))[...,None]*np.float32([1,.25,.18])
    p=cb.pt((62,420,78)); return moonface(lens(grade(x,(1.02,1.0,1.05),1.05),t,p[:2],seen(al[...,0],p)*.8,.9,.45,1.3,1.1,.6,.17,.2,18,.28),p,cb.f*27/p[2])
def belt(t,u):
    P,cam,x,al=duo(t,(.04*u,-.15,.2),1.0); x=grade(bl(x,11),(.36,.46,.78)); q=sm(u/.95); i=min(5,int(q*5.99)); s=1.06+.05*u; a=flat(f'waist_{i}',540,1010+4*math.sin(t*3),W*s*1.02,.0,blur=.4); x=over(x,a,(.94,.95,1.0)); g=np.clip(1-np.abs((XX-YY*.3)-(-200+1000*u))/260,0,1); x=x*(1+.22*up4(np.float32(g))[...,None]*np.float32([1.1,.9,.6])); return lens(x,t,(1000,360),.72,1.05,.8,1.1,1.1,.9,.17,.8,19,.36)
def stairs(t,u): o=ramp(t,33.88,34.62); w=t*2*math.pi*1.7; y=mix(.75,1.72,sm(u/1.5)); return doorway(t,.10+.12*u,(f'back_{int(t*12)%10}',.02*math.sin(w/2),y,-.005+.018*abs(math.sin(w/2)),.012*math.sin(w/2),0),shut=o,seed=20,glare=1.1)
def forest(t,u):
    P=plate('forest'); cam=Cam(P,mv=(-3+1.6*u,2.5*u,3.0*u),ypr=(.015*u,0,0)); x,_,D=warp(P,cam); x=fog(x[...,:3],D,40,330,(.40,.46,.60),.86); x=grade(x,(.86,.92,1.0),.92)
    for k,(sx,sy,w,ph) in enumerate(((210,330,1.0,0),(830,210,.8,2.2))):
        tx=540+430*math.sin(u*w*1.2+ph)*(1 if k else -1); ty=1180+110*math.sin(u*.9+ph); sx+=30*u*(1 if k else -1); dx,dy=tx-sx,ty-sy; L=math.hypot(dx,dy); a=((XX-sx)*dx+(YY-sy)*dy)/L; d=np.abs((XX-sx)*dy-(YY-sy)*dx)/L; ww=10+a*.125; b=np.exp(-(d/ww)**2*1.6)*np.clip(a/60,0,1)*np.clip((L*1.02-a)/90,0,1)*(.50-.22*np.clip(a/L,0,1)); sp=np.exp(-(((XX-tx)/190)**2+((YY-ty)/78)**2)*1.2)
        x=x*(1+up4(np.float32(sp))[...,None]*1.7*np.float32([1.05,1,.86]))+up4(np.float32(b))[...,None]*np.float32([.92,.95,1.0])*.8+up4(np.float32(np.exp(-np.hypot(XX-sx,YY-sy)/13)))[...,None]*1.3
    p=cam.pt((62,480,150)); return lens(x,t,p[:2],.8,1.0,.45,1.3,1.0,.6,.2,.2,21,.36)
def river(t,u,i):
    P=plate('river'); SUN=(26,300,17)
    if i==0: cam=Cam(P,mv=(-.10+.05*u,.0,.12+.10*u),look=(-.27,.62,.05),zoom=1.75); x,_,_=warp(P,cam); return lens(grade(x[...,:3],(1.08,1.0,1.0),1.02),t,(820,60),.95,1.15,1,1.2,1.5,1,.2,.9,22,.30)
    cam=Cam(P,mv=(-.10+.05*u,.03*u,-.02+.07*u)); x,fl,D=warp(P,cam); x=x[...,:3]; n=f'boy_{[0,1,2,3,4,5,4,3,2,1][int(t*8)%10]}'; m=(.27,1.02,-.075,.78); sh=shadow(n,cam,*m,(26*3,300*3,17*5.2),True,gz=-.05,blur=5)*np.clip(fl+(D<4.5),0,1); x=x*(1-.55*sh[...,None]*np.float32([.9,.95,.8])); a=stand(n,cam,*m,True,rotz=.012*math.sin(t*3)); x=over(x,a,(.78,.68,.70)); p=cam.pt(SUN); return lens(x,t,p[:2],max(.35,seen(a[...,3],p)),1.2,1,1.3,1.5,.9,.2,.6,23,.24)
K0=.14
CUTS=[(0,lambda t,u:jump(t,2.32,K0+.80*sm(u/3.6)*.9+.03*u,0,1.12)),(3.30,fall1),(4.50,fall2),(6.42,lambda t,u:skyjet(t,u)),(8.05,lambda t,u:seat(t,u,.1+.33*u,1.0+.02*u,glint=9.05)),(10.80,bourbon),(11.62,pass_note),(13.32,smile),(14.72,purse),(15.98,whisper),(18.46,bomb_note)]+[(c[0],lambda t,u,i=i:case(t,u,i)) for i,c in enumerate(CASE)]+[(23.24,lambda t,u:money(t,u,0)),(25.20,lambda t,u:money(t,u,1)),(26.50,lambda t,u:money(t,u,2)),(27.34,lambda t,u:seat(t,u,.5+.3*u,1.12,night=1,glint=27.75,seed=24)),(28.04,jets),(32.05,belt),(33.80,stairs),(35.20,lambda t,u:jump(t,35.60,.62+.16*u,25,1.2)),(37.03,forest),(39.60,lambda t,u:seat(t,u,.6+.25*u,1.22+.04*u,night=1,dark=.10,seed=26)),(40.92,lambda t,u:river(t,u,0)),(41.92,lambda t,u:river(t,u,1)),(46.02,lambda t,u:skyjet(t,u*.8,True,True)),(50.02,lambda t,u:seat(t,u,.6+.12*u,1.30+.16*u,look=(.13,.3,1.36),night=1,glint=51.15,seed=27)),(52.30,lambda t,u:doorway(t,K0-.045+.045*sm(u/1.7),(f'back_{int(t*12)%10}',.012*math.sin(t*1.7),2.06,-.035,.02*math.sin(t*1.9),0),seed=0,glare=1.12))]
HITS=[0,3.30,6.42,20.0,28.04,36.04,37.03,46.02,52.30]
# ---------- captions
CAP=[l.rsplit('|',1) for l in "He stole|2\n#$200,000|4\nJumped out of a plane,|5\ninto the night.|3\nAnd he was|3\n#never found.|2\n#November, 1971|2\nA quiet man|3\nin a dark suit|4\nboards a flight|3\nto Seattle.|2\nHe orders a bourbon.|4\nThen he hands|3\nthe flight attendant|3\na note.|2\nShe thinks it's|3\nhis phone number.|3\nShe drops it|3\nin her purse.|3\nSo he leans in.|4\n“Miss, you'd better|3\nlook at that note.|4\n#I have a bomb.”|4\nHe opens|2\nhis briefcase.|2\nRed cylinders.|2\nWires.|1\nA battery.|2\nHe wants|2\n#$200,000|4\nand four parachutes.|3\nAnd he gets|3\n#all of it.|3\nHe lets|2\nthe passengers go.|3\nThen he orders the plane|5\nback into the sky.|4\nTwo fighter jets|3\nare following them.|3\nHe ties the money|4\naround his waist.|3\nLowers the back stairs.|4\nAnd steps|2\ninto the dark.|3\nThe FBI hunts him|4\nfor 45 years.|3\n#No body.|2\n#No name.|2\nOnly this.|2\nA little boy,|3\ndigging in the sand,|4\nfinds|1\n#$6,000|3\nof the ransom.|3\nIt's still the only|4\nunsolved hijacking|2\nin commercial|2\naviation history.|2\nAnd only one man|4\nknows how it ends.|4".split('\n')]
WD=json.load(open('audio/words.json')); C=[]; i=0
for s,n in CAP: C.append([s,WD[i]['a'],WD[i+int(n)-1]['b']]); i+=int(n)
assert i==len(WD),(i,len(WD))
for a,b in zip(C,C[1:]): a[2]=b[1]-.03 if b[1]-a[2]<.45 else a[2]+.30
C[-1][2]=52.25
F1='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
@lru_cache(200)
def capimg(s,big):
    if big: f=ImageFont.truetype('Cinzel.ttf',118); f.set_variation_by_axes([800])
    else: f=ImageFont.truetype(F1,74)
    s=s.upper() if big else s; w=f.getlength(s); 
    if w>930: f=f.font_variant(size=int(f.size*930/w)); (big and f.set_variation_by_axes([800])); w=f.getlength(s)
    im=Image.new('L',(W,260),0); ImageDraw.Draw(im).text((W/2,130),s,font=f,fill=255,anchor='mm'); return np.asarray(im,np.float32)/255
def captions(x,t):
    for s,a,b in C:
        if a-.03<=t<b:
            big=s[0]=='#'; m=capimg(s.lstrip('#'),big); q=1-(1-cl((t-a+.05)/.16))**3; k=mix(1.12 if big else .95,1+.02*(t-a),q); M=np.float32([[k,0,W/2*(1-k)],[0,k,130*(1-k)]]); m=cv2.warpAffine(m,M,(W,260))*q; y=1290; r=x[y:y+260]
            sh=np.clip(bl(m,16)*1.3+bl(m,4)*.6,0,1)[...,None]*.62; r=r*(1-sh)+np.float32([.01,.015,.04])*sh; g=np.linspace(0,1,260,dtype=np.float32)[:,None,None]; g=np.clip((g-.28)/.44,0,1); col=np.float32([1,.93,.74])*(1-g)+np.float32([.96,.66,.28])*g if big else np.float32([1,.985,.95]); r=r*(1-m[...,None])+col*m[...,None]
            if big: r=1-(1-np.clip(r,0,1))*(1-np.clip(bl(m,22)[...,None]*GOLD*.42,0,1))
            x[y:y+260]=r
    return x
def frame(n):
    t=n/FPS; k=max(i for i,c in enumerate(CUTS) if c[0]<=t+1e-6); x=CUTS[k][1](t,t-CUTS[k][0])
    for h in HITS:   # a flash of light on the big beats
        d=t-h
        if 0<=d<.3 and h>0: x=1-(1-np.clip(x,0,1))*(1-np.float32([1,.86,.62])*.40*math.exp(-d*13))
    if 36.62<t<37.03: x=x*mix(1,.15,ramp(t,36.62,37.03))
    x=captions(np.float32(np.clip(x,0,1)),t); g=np.random.default_rng(n).standard_normal((H//2,W//2,1)).astype(np.float32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; x=x+g*.017*(1.15-x.mean(2,keepdims=True)); return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs('out/fr',exist_ok=True); a=sys.argv[1]; L=[int(float(v)*FPS) for v in a[1:].split(',')] if a[0]=='=' else range(int(a),NF,int(sys.argv[2]))
    if a[0]!='=': b=sorted(range(NF)); n=int(sys.argv[2]); L=b[int(a)*NF//n:(int(a)+1)*NF//n]
    for f in L: cv2.imwrite(f'out/fr/{f:05d}.jpg',frame(f)[...,::-1],[1,97])
