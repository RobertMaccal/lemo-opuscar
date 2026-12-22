"""Relief engine: sculpt shapes as a height field, light them with one moving lamp.
Everything is in 1080x1920 design pixels; S is the working scale."""
import numpy as np, cv2, math
from numba import njit, prange
W, H = 1080, 1920
STONE, GOLD = 0, 1

def smooth(pts, n=8, closed=True):
    """centripetal-ish Catmull-Rom through the control points"""
    P = np.asarray(pts, float); k = len(P)
    ts = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(k if closed else k-1):
        if closed: a,b,c,d = P[(i-1)%k],P[i],P[(i+1)%k],P[(i+2)%k]
        else: a,b,c,d = P[max(i-1,0)],P[i],P[i+1],P[min(i+2,k-1)]
        m1=(c-a)*.5; m2=(d-b)*.5; L=np.linalg.norm(c-b)
        for m in (m1,m2):
            q=np.linalg.norm(m)
            if q>L*1.1: m*=L*1.1/q
        out.append((2*ts**3-3*ts**2+1)*b+(ts**3-2*ts**2+ts)*m1+(-2*ts**3+3*ts**2)*c+(ts**3-ts**2)*m2)
    if not closed: out.append(P[-1:])
    return np.concatenate(out)

def xf(pts, x=0, y=0, s=1, rot=0, flip=False, o=(0,0)):
    P=(np.asarray(pts,float)-o)*s
    if flip: P=P*[-1,1]
    c,sn=math.cos(rot),math.sin(rot)
    return P@np.array([[c,sn],[-sn,c]])+[x,y]

_rng=np.random.default_rng(7)
def _tile(n, beta, seed):
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((n,n)))
    fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.rfftfreq(n)[None]
    k=np.sqrt(fx*fx+fy*fy); k[0,0]=1; g=np.fft.irfft2(f/k**beta,(n,n)); g-=g.mean()
    return (g/g.std()).astype(np.float32)
def _chisel(n, seed):
    """short parallel tool strokes, tileable"""
    r=np.random.default_rng(seed); a=np.zeros((n,n),np.float32)
    for _ in range(5200):
        x,y=r.uniform(0,n,2); L=r.uniform(24,70); th=-0.95+r.normal(0,.13); w=r.uniform(3,8)
        dx,dy=math.cos(th)*L/2,math.sin(th)*L/2; v=r.uniform(.4,1)
        for ox in (-n,0,n):
            for oy in (-n,0,n):
                if -60<x+ox<n+60 and -60<y+oy<n+60:
                    cv2.line(a,(int(x+ox-dx),int(y+oy-dy)),(int(x+ox+dx),int(y+oy+dy)),float(v),int(w),cv2.LINE_AA)
    b=np.pad(a,16,'wrap'); return cv2.GaussianBlur(b,(0,0),1.8)[16:-16,16:-16]
N=1024
T_FINE=_tile(N,.75,1); T_BIG=_tile(N,1.9,2); T_CHIS=_chisel(N,3); T_COL=_tile(N,1.3,4)

class Relief:
    def __init__(s, S=1.0, cam=(540,960,1.0,0.0)):
        """cam = world x,y at frame centre, zoom, roll"""
        s.S=S; s.w=int(W*S); s.h=int(H*S)
        s.H=np.zeros((s.h,s.w),np.float32); s.M=np.zeros((s.h,s.w),np.float32); s.cam=cam
    def scr(s,P,par=1.0):
        cx,cy,z,r=s.cam; P=np.asarray(P,float)-[540+(cx-540)*par,960+(cy-960)*par]; z=1+(z-1)*par
        c,sn=math.cos(r),math.sin(r)
        return (P@np.array([[c,sn],[-sn,c]])*z+[540,960])*s.S, z*s.S
    def tex(s,T,scale=1.0,par=1.0):
        cx,cy,z,r=s.cam; z=1+(z-1)*par; k=1/(z*s.S)/scale; c,sn=math.cos(-r),math.sin(-r)
        ox=(540+(cx-540)*par)/scale; oy=(960+(cy-960)*par)/scale
        A=np.array([[c*k,-sn*k,0],[sn*k,c*k,0]]); hc=np.array([s.w/2,s.h/2])
        A[:,2]=np.array([ox,oy])-A[:,:2]@hc
        return cv2.warpAffine(T,A,(s.w,s.h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
    def slab(s, chisel=2.6, big=10.0, par=1.0):
        z=1+(s.cam[2]-1)*par; s.H+= (s.tex(T_BIG,1.6,par)*big + s.tex(T_CHIS,1.5,par)*chisel)*z
    def part(s, P, z, h, r, mat=STONE, prof='round', sculpt=None, par=1.0, tex=0.0, grooves=(), mode='max', slope=(0,0)):
        """P world polygon; z base height, h rise, r = rounding radius (world px)"""
        Q,k=s.scr(P,par); pad=3
        x0=max(int(Q[:,0].min())-pad,0); x1=min(int(Q[:,0].max())+pad+1,s.w)
        y0=max(int(Q[:,1].min())-pad,0); y1=min(int(Q[:,1].max())+pad+1,s.h)
        if x1-x0<3 or y1-y0<3: return
        # pad the window so the frame edge is not treated as a shape edge
        e=int(min(r*k,220))+2; mw,mh=x1-x0+2*e,y1-y0+2*e
        m=np.zeros((mh,mw),np.uint8)
        cv2.fillPoly(m,[np.round((Q-[x0-e,y0-e])*16).astype(np.int32)],255,cv2.LINE_8,4)
        d=cv2.distanceTransform(m,cv2.DIST_L2,5)
        if r*k>9: d=cv2.GaussianBlur(d,(0,0),min(r*k*.045,3.5))
        d=d[e:-e,e:-e]; m=m[e:-e,e:-e]>0
        u=np.clip(d/(r*k),0,1)
        if prof=='round': p=np.sqrt(1-(1-u)**2)
        elif prof=='bevel': p=np.minimum(u*1.0,1); p=p*p*(3-2*p)
        else: p=u
        hh=z+h*p
        if slope!=(0,0) or sculpt is not None:
            cx,cy,_,rr=s.cam; X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
            X=(X/s.S-540)*s.S/k; Y=(Y/s.S-960)*s.S/k; c,sn=math.cos(-rr),math.sin(-rr)
            X,Y=c*X-sn*Y+540+(cx-540)*par, sn*X+c*Y+960+(cy-960)*par
            if slope!=(0,0):
                o=P.mean(0); hh=hh+(X-o[0])*slope[0]+(Y-o[1])*slope[1]
            if sculpt is not None: hh=hh+sculpt(X,Y)*np.minimum(1,u*2.2)
        for g,gw,gd in grooves:
            G,_=s.scr(g,par); a=np.zeros(m.shape,np.float32)
            cv2.polylines(a,[np.round((G-[x0,y0])*16).astype(np.int32)],False,1.0,max(1,int(round(gw*k))),cv2.LINE_AA,4)
            a=cv2.GaussianBlur(a,(0,0),max(.6,gw*k*.45)); hh=hh-gd*a*np.minimum(1,u*2)
        if tex: hh=hh+s.tex(T_FINE,.6,par)[y0:y1,x0:x1]*tex
        hh=hh*(k/s.S)
        A=s.H[y0:y1,x0:x1]; win=m&((hh>A) if mode=='max' else True)
        A[win]=hh[win]; s.M[y0:y1,x0:x1][win]=mat
    def groove(s,g,w,d,par=1.0,lip=0.0):
        G,k=s.scr(g,par); a=np.zeros((s.h,s.w),np.float32)
        x0,y0=np.maximum(G.min(0)-w*k*4,0).astype(int); x1,y1=np.minimum(G.max(0)+w*k*4+1,[s.w,s.h]).astype(int)
        if x1-x0<3 or y1-y0<3: return
        a=a[y0:y1,x0:x1].copy()
        cv2.polylines(a,[np.round((G-[x0,y0])*16).astype(np.int32)],False,1.0,max(1,int(round(w*k))),cv2.LINE_AA,4)
        b=cv2.GaussianBlur(a,(0,0),max(.6,w*k*.4)); d*=k/s.S; lip*=k/s.S; s.H[y0:y1,x0:x1]-=d*b
        if lip: s.H[y0:y1,x0:x1]+=lip*np.clip(cv2.GaussianBlur(a,(0,0),w*k*1.2)-b,0,1)
    def light(s, lamp, key=(1.0,.86,.68), fill=(.10,.13,.19), power=1.0, albedo=(.72,.675,.61), sky=0.0,
              shadow=1.0, steps=40, reach=430., ao=1.0, lamp2=None, key2=(0,0,0)):
        """lamp = (x,y,z) in frame design px (point light)"""
        S=s.S; Hm=s.H*S
        fine=s.tex(T_FINE,.55); Hs=Hm+fine*.40*S*(s.M<.5)+fine*.10*S*(s.M>.5)
        occ=np.zeros_like(Hm); sm=cv2.resize(Hm,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
        for sg,wt in ((5,.55),(16,.6),(45,.5)):
            b=cv2.resize(cv2.GaussianBlur(sm,(0,0),sg*S/4),(s.w,s.h)); occ+=wt*np.clip((b-Hm)/(sg*S*1.1),0,1)
        occ=np.exp(-1.35*ao*occ)
        col=1+.045*s.tex(T_COL,.9)+.03*fine
        L2=lamp2 or (0,0,-1)
        return _shade(Hs,Hm,s.M,occ.astype(np.float32),col.astype(np.float32),np.array(lamp)*S,np.array(key)*power,np.array(fill),
                      np.array(albedo),np.array(L2,float)*S,np.array(key2,float),shadow,steps,reach*S,S)

@njit(fastmath=True)
def _march(Hm,x,y,z0,L,steps,reach,S,soft):
    h,w=Hm.shape; dx=L[0]-x; dy=L[1]-y; dz=L[2]-z0; D=math.sqrt(dx*dx+dy*dy)+1e-6
    ux=dx/D; uy=dy/D; uz=dz/D; m=min(reach,D); res=1.0
    j=((x*12.9898+y*78.233)%1.0); j=math.sin(x*12.9898+y*78.233)*43758.5453; j-=math.floor(j)
    for i in range(steps):
        t=(i+j*.9+.35)/steps; t=t*t*m+1.2*S
        px=x+ux*t; py=y+uy*t
        if px<0 or py<0 or px>=w-1 or py>=h-1: break
        ix=int(px); iy=int(py); fx=px-ix; fy=py-iy
        hh=(Hm[iy,ix]*(1-fx)+Hm[iy,ix+1]*fx)*(1-fy)+(Hm[iy+1,ix]*(1-fx)+Hm[iy+1,ix+1]*fx)*fy
        c=.5+(z0+uz*t-hh)/(soft*(t+6*S))
        if c<res:
            res=c
            if res<=0: return 0.0
    res=min(1.0,res); return res*res*(3-2*res)

@njit(parallel=True,fastmath=True)
def _shade(Hs,Hm,M,occ,col,L,key,fill,alb,L2,key2,shadow,steps,reach,S):
    h,w=Hm.shape; out=np.zeros((h,w,3),np.float32)
    for y in prange(h):
        for x in range(w):
            xa=max(x-1,0); xb=min(x+1,w-1); ya=max(y-1,0); yb=min(y+1,h-1)
            nx=-(Hs[y,xb]-Hs[y,xa])/(xb-xa); ny=-(Hs[yb,x]-Hs[ya,x])/(yb-ya)
            q=1/math.sqrt(nx*nx+ny*ny+1); nx*=q; ny*=q; nz=q; z=Hm[y,x]; gold=M[y,x]; oc=occ[y,x]
            r0=0.;g0=0.;b0=0.
            for li in range(2):
                LL=L if li==0 else L2; K=key if li==0 else key2
                if K[0]+K[1]+K[2]<1e-4: continue
                dx=LL[0]-x; dy=LL[1]-y; dz=LL[2]-z; d2=dx*dx+dy*dy+dz*dz; d=math.sqrt(d2)
                dx/=d;dy/=d;dz/=d; R=1500*S; at=1.7/(1+.7*d2/(R*R)); 
                nl=nx*dx+ny*dy+nz*dz
                sh=1.0
                if nl>0 and shadow>0: sh=1-shadow*(1-_march(Hm,float(x),float(y),z+1.0*S,LL,steps,reach,S,.10))
                if gold<.5:
                    df=max(nl,0.)*sh
                    # a little light bleeds through the stone: warm terminator
                    ss=max(0.,(nl+.28)/1.28); ss=ss*ss*(.35+.65*sh)*.16
                    r0+=alb[0]*col[y,x]*K[0]*at*(df+ss*1.25); g0+=alb[1]*col[y,x]*K[1]*at*(df+ss*.95); b0+=alb[2]*col[y,x]*K[2]*at*(df+ss*.72)
                else:
                    hx=dx;hy=dy;hz=dz+1; hl=1/math.sqrt(hx*hx+hy*hy+hz*hz); nh=max(0.,(nx*hx+ny*hy+nz*hz)*hl)
                    sp=1.25*nh**26; df=.42*nh**5+max(nl,0.)*.16
                    r0+=K[0]*at*sh*(1.0*sp+.92*df); g0+=K[1]*at*sh*(.74*sp+.50*df); b0+=K[2]*at*sh*(.38*sp+.13*df)
            if gold<.5:
                up=.62+.38*(-ny)
                r0+=alb[0]*col[y,x]*fill[0]*up*oc; g0+=alb[1]*col[y,x]*fill[1]*up*oc; b0+=alb[2]*col[y,x]*fill[2]*up*oc
                k=.45+.55*oc; r0*=k; g0*=k; b0*=k
            else:
                # soft studio-like environment so gold never dies in shadow
                ry=2*nz*ny; rx=2*nz*nx; e=.5-.5*ry; band=math.exp(-((e-.72)/.16)**2)*.55+math.exp(-((rx+.55)/.2)**2)*.25
                amb=(fill[0]+fill[1]+fill[2])*.33+.07; v=(.45*e+band+.08)*amb*2.6
                r0+=.95*v*oc; g0+=.55*v*oc; b0+=.19*v*oc
            out[y,x,0]=r0; out[y,x,1]=g0; out[y,x,2]=b0
    return out

def grade(img, S=1.0, expo=1.0, vig=.42, bloom=.10):
    """filmic curve, glow only from the bright gold, vignette → uint8 RGB at 1080x1920"""
    x=img*expo
    if bloom:
        q=cv2.resize(np.clip(x-1.1,0,2.5),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
        q=cv2.GaussianBlur(q,(0,0),7*S)+.7*cv2.GaussianBlur(q,(0,0),24*S); x=x+bloom*2.4*cv2.resize(q,(x.shape[1],x.shape[0]))
    if x.shape[1]!=W: x=cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA)
    X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); v=1-vig*np.clip((X**2*.55+Y**2*.8),0,1.3)
    x=x*v[...,None].astype(np.float32)
    x=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
    l=x.mean(2,keepdims=True); x=l+(x-l)*1.06
    return (np.clip(x,0,1)**(1/2.2)*255+.5).astype(np.uint8)
