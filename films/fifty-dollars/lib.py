"""Shared painter's kit. Flies a camera through the path-traced plates (depth re-projection), stands the drawings in them, then the lens:
gold glare, blue anamorphic streaks, rays, mist, dust, soft edges, grain, captions.  comp.py <first> <step> | comp.py =f,f,..  -> out/fr/%05d.jpg"""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import sys,json,math,cv2,exr,numpy as np; from functools import lru_cache; from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FPS=1080,1920,30; A3=lambda *v:np.array(v,np.float64)
sm=lambda x:(lambda v:v*v*(3-2*v))(max(0.,min(1.,x))); cl=lambda x,a=0.,b=1.:max(a,min(b,x)); mix=lambda a,b,k:a+(b-a)*k; ramp=lambda t,a,b:sm((t-a)/(b-a))
def bl(x,s): return cv2.GaussianBlur(x,(0,0),s) if s>.25 else x
def small_blur(x,s):  # large blurs on a reduced copy
    k=max(1,int(s/5)); 
    if k<2: return bl(x,s)
    y=cv2.resize(x,(x.shape[1]//k,x.shape[0]//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(y,(0,0),s/k),(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
# ---------- plates
class Plate:
    def __init__(s,n):
        P=os.environ.get('PLATES','out/plates')+f'/{n}'; j=json.load(open(P+'.json')); rd=lambda p:cv2.imread(p,-1)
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
def fog(x,D,z0,z1,c,mx): k=np.clip((D-z0)/(z1-z0),0,1)**.8*mx*(1-np.clip((D-z1*1.06)/(z1*.08),0,1)); k=up4(small_blur(cv2.resize(k.astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA),6))[...,None]; return x*(1-k)+np.float32(c)*k
