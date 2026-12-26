"""Anatomy as signed distances (cm; x side, y inward, z up) -> meshes + colour + shape-key displacements (work/*.npz)."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, map_coordinates
R=np.random.default_rng(7)
ip=lambda v,xs,ys: np.interp(v,xs,ys)
def sm(v,xs,ys):                                   # smooth 1-D profile
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs,ys)(np.clip(v,xs[0],xs[-1]))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(x,y,z,c,r):
    p=np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2); return (p-1)*min(r)
def caps(x,y,z,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);d=b-a
    t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/(d@d),0,1)
    return np.sqrt((x-a[0]-t*d[0])**2+(y-a[1]-t*d[1])**2+(z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
_n=gaussian_filter(R.standard_normal((64,64,64)),1.2,mode='wrap'); _n/=_n.std()
def noise(x,y,z,f):
    s=np.broadcast(x,y,z).shape
    q=[np.broadcast_to(v*f+o,s).ravel() for v,o in((x,11.3),(y,5.1),(z,37.7))]
    return map_coordinates(_n,q,order=1,mode='grid-wrap').reshape(s).astype('f4')
# ---------- jaw ----------
H=np.array([9.,3.6]); TH=np.radians(20)
def jaw_rot(y,z,a):                                # positive a = open
    dy,dz=y-H[0],z-H[1]; c,s=np.cos(a),np.sin(a); return H[0]+dy*c-dz*s, H[1]+dy*s+dz*c
# ---------- dental arch ----------
ZU=1.15                                            # occlusal plane
W=[.86,.66,.78,.70,.68,1.02,.98]                   # widths, central incisor -> 2nd molar
Hh=[1.02,.90,1.02,.84,.80,.76,.72]
Dd=[.60,.56,.76,.88,.90,1.08,1.06]
def arch(s,k=1.):                                  # half ellipse by arc length from the midline
    t=np.linspace(0,np.pi/2*1.12,600); X=2.55*k*np.sin(t); Y=1.0+4.6*k*(1-np.cos(t))+(1-k)*1.2
    L=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; return np.interp(s,L,X),np.interp(s,L,Y)
def teeth(upper):
    k=1 if upper else .94; out=[]; s=0
    ws=[w*(1 if upper else (.66 if i==0 else .84 if i==1 else .95)) for i,w in enumerate(W)]
    for i,w in enumerate(ws):
        c=s+w/2; s+=w+.012
        x0,y0=arch(c,k); x1,y1=arch(c+.05,k); xm,ym=arch(max(c-.05,0),k); a=np.arctan2(y1-ym,x1-xm)
        for sd in(1,-1): out.append((i,sd,sd*x0,y0,sd*a,w,Hh[i]*(1 if upper else .92),Dd[i]))
    return out
def tooth_mesh(i,w,h,d,upper,rng):
    n=.024; X,Y,Z=np.meshgrid(np.arange(-w*.62,w*.62,n),np.arange(-d*.7,d*.7,n),np.arange(-.75,h+.25,n),indexing='ij')
    u=np.clip(Z/h,-.8,1.1); up=np.clip(u,0,1)      # z: 0 neck .. h biting edge
    wi=w/2*(.80+.21*np.sin(np.clip(up*1.25,0,1)*np.pi/2)-.10*np.clip(-u,0,1))
    if i<3:
        de=d/2*(1.0-(.74 if i<2 else .52)*up**1.15)
        yo=-.05*np.sin(up*np.pi)+.07*up             # facial bulge
        if i==2: top=h*(1.02-.55*np.abs(X/w)**1.25)
        else: top=h*(1-.05*np.abs(X/w*2)**4+.008*np.cos(X/w*2*np.pi*1.5))
        p=2.7
    else:
        de=d/2*(.90+.14*np.sin(np.clip(up*1.3,0,1)*np.pi)-.12*up); yo=0; p=3.0
        cx=[0] if i<5 else [-w*.24,w*.24]
        cu=sum(np.exp(-(((X-a)/(w*.19 if i>4 else w*.30))**2+((Y-b*d*.25)/(d*.17))**2)) for a in cx for b in(-1,1))
        fis=np.exp(-((Y+.03*np.sin(X*14))/(d*.045))**2)+(np.exp(-((X+.02*np.sin(Y*13))/(w*.04))**2) if i>4 else 0)
        top=h*(.80+.23*np.clip(cu,0,1.1)-.07*fis)
    f=((np.abs(X)/wi)**p+(np.abs(Y-yo)/de)**p)**(1/p)-1
    f=f*np.minimum(wi,de)
    f=smax(f,(Z-top)*.8,.09 if i<3 else .13); f=smax(f,-Z-.6,.1)
    f=gaussian_filter(f+.006*noise(X+rng.uniform(0,9),Y,Z,7),.8)
    v,t,_,_=marching_cubes(f.astype('f4'),0,spacing=(n,)*3); v+=[X[0,0,0],Y[0,0,0],Z[0,0,0]]
    return v,t[:,::-1],np.clip(v[:,2]/h,0,1)
def all_teeth():
    V,T,C,J,off=[],[],[],[],0
    for upper in(True,False):
        rng=np.random.default_rng(3+upper)
        for i,sd,x,y,a,w,h,d in teeth(upper):
            v,t,u=tooth_mesh(i,w,h,d,upper,rng)
            a=a+rng.normal(0,.035); til=rng.normal(0,.025)
            px,py,pz=v.T
            px=px+til*pz; ca,sa=np.cos(a),np.sin(a)
            X=x+px*ca-py*sa; Y=y+px*sa+py*ca+rng.normal(0,.02)
            Z=(ZU+h-pz+rng.normal(0,.02)) if upper else (ZU-.06-h+pz+rng.normal(0,.03))
            tt=t[:,::-1] if upper else t
            if not upper: Y,Z=jaw_rot(Y,Z,TH)
            sh=rng.uniform(0,1)
            V.append(np.c_[X,Y,Z]);T.append(tt+off);C.append(np.c_[u,np.full(len(u),sh),np.full(len(u),i/6)]);J.append(np.full(len(u),0. if upper else 1.)); off+=len(v)
    return map(np.concatenate,(V,T,C,J))
# ---------- soft tissue ----------
def gum(x,y,z,upper):
    k=1 if upper else .94
    if not upper: y,z=jaw_rot(y,z,-TH)
    best=np.full(np.broadcast(x,y,z).shape,9.,'f4'); 
    ss=np.linspace(0,6.6,120); ax,ay=arch(ss,k); X=np.abs(x)
    d2=np.full(np.broadcast(x,y).shape if upper else best.shape,99.,'f4'); sN=np.zeros_like(d2)
    for a,b,s0 in zip(ax,ay,ss):
        q=(X-a)**2+(y-b)**2; q=np.broadcast_to(q,d2.shape); m=q<d2; d2=np.where(m,q,d2); sN=np.where(m,s0,sN)
    ed=np.cumsum([0]+[w+.012 for w in (W if upper else [w*(.66 if i==0 else .84 if i==1 else .95) for i,w in enumerate(W)])])
    pap=sum(np.exp(-((sN-e)/.13)**2) for e in ed)
    r=np.sqrt(d2); hw=ip(sN,[0,2.5,4,6.6],[.44,.52,.66,.70]).astype('f4')
    neck=ip(sN,[0,2,3,6.6],[.96,.95,.80,.70])+ (0 if upper else -.06)
    zz=(z-(ZU+neck-.10-.13*pap)) if upper else ((ZU-neck+.05+.13*pap)-z)   # >0 = root side
    return smax(r-hw-.10*np.clip(zz,0,1.5),-zz,.22)
def tongue_s(x,y,z): 
    return smax((z-(sm(y,[2.6,3.0,3.8,5.2,6.6,7.6,8.1],[-2.7,-2.05,-1.45,-1.0,-1.15,-2.1,-3.8])-.45*(np.abs(x)/2)**2.4-.15*np.exp(-(x/.17)**2)*ip(y,[3.0,4,6.3,7],[0,1,1,.2])))*.72,
                smax(np.abs(x)-sm(y,[2.6,3.1,4,5.2,7,8.2],[.9,1.5,1.85,2.1,1.95,1.6]),smax(2.95-y,y-7.45,.3),.4),.5)
UV=((0,7.35,1.75),(0,7.55,.98),(0,7.62,.22))
def uvula(x,y,z): return smin(caps(x,y,z,UV[0],UV[1],.46,.25),caps(x,y,z,UV[1],UV[2],.25,.31),.15)
TON=(1.72,7.72,-.05)
def tonsil(x,y,z):
    d=ell(np.abs(x)+.06*np.sign(x),y,z,TON,(.62,.52,1.0))
    n=noise(x,y,z,4.2); return d+.045*n+.10*np.clip(noise(x+3,y,z,9)-1.1,0,1)
def arch_curtain(x,y,z,y0,hw,ztop,th):
    yy=y-(y0+.35*(np.abs(x)/2)**2 -.18*np.clip(z,-3,2))
    q=((np.abs(x)/hw)**2.6+(np.clip(z+.9,0,None)/(ztop+.9))**2.2)**(1/2.4)
    return smax(np.abs(yy)-th,(1-q)*hw*.75,.22)
def epig(x,y,z):                                   # curved leaf leaning back over the airway
    t=np.clip((z+6.1)/2.75,-.3,1.4); yc=7.35+.62*t+.16*t*t; hw=np.where(t<1,.50+.62*np.sin(np.clip(t,0,1)*np.pi*.62),.55)
    yy=y-(yc+.32*(np.abs(x))**2*1.0-.12)
    return smax(smax(np.abs(yy)*.9-.12,np.abs(x)-hw,.2),z+3.45+.55*(x/1.0)**2-.12*np.exp(-(x/.25)**2),.2)
ZC=-8.6                                            # vocal cord level
YA,YP=7.35,9.05                                    # front / back ends of the glottis
def glottis(y): return .055+.50*np.clip((y-YA)/(YP-YA),0,1)**.85
def cord(x,y,z):
    g=glottis(y); X=np.abs(x)
    under=np.clip(ZC-z,0,2); w=g+.0+.42*under**1.1+.55*np.clip(z-ZC,0,1)**.55*1.25
    d=(w-X)*.72                                    # solid where X>w
    return smax(d,np.maximum(z-(ZC+.55),(ZC-1.3)-z),.1)
def false_fold(x,y,z):
    X=np.abs(x); g=.34+.52*np.clip((y-YA)/(YP-YA),0,1)
    return smax((g+.0+.9*(z-(ZC+1.0))**2-X)*.7,np.abs(z-(ZC+1.0))-.42,.2)
def ary(x,y,z):                                    # arytenoid mounds + aryepiglottic folds
    X=np.abs(x)
    a=ell(X,y,z,(.42,9.45,-6.35),(.36,.36,.5)); b=ell(X,y,z,(.82,9.2,-6.15),(.30,.32,.42))
    c=caps(X,y,z,(1.02,7.95,-4.9),(.78,9.25,-6.2),.17,.2); return smin(smin(a,b,.15),c,.2)
def air(x,y,z):
    top=sm(y,[-.5,.4,1.4,4,6,7.2,8.2,9.6],[1.75,2.3,2.75,3.05,2.55,2.05,1.9,1.9]); bot=sm(y,[-.5,.4,1.4,4,7,8.2,9.6],[-2.75,-3.1,-3.5,-3.3,-3.0,-2.5,-2.5])
    hw=sm(y,[-.5,.4,1.6,4.5,6.4,7.3,8.4,9.6],[2.35,2.85,3.1,3.3,2.75,2.25,2.05,1.9])
    c=(top+bot)/2; h=(top-bot)/2
    q=((np.abs(x)/hw)**2.5+(np.abs(z-c)/h)**2.5)**(1/2.5)
    oral=smax((q-1)*np.minimum(hw,h)*.8,y-9.6,.8)
    # vertical pharynx
    pw=sm(z,[-6.6,-5.4,-3.5,-1,1.5,4],[1.0,1.45,1.75,1.85,1.75,1.5]); pd=sm(z,[-6.6,-5.4,-3.5,0,2,4],[.65,1.2,1.35,1.25,1.0,.9]); yc=sm(z,[-6.6,-5,-3,0,4],[9.3,8.85,8.75,8.85,9.1])
    ph=(((np.abs(x)/pw)**2.3+(np.abs(y-yc)/pd)**2.3)**(1/2.3)-1)*np.minimum(pw,pd)*.85
    ph=smax(ph,-6.7-z,.4)
    # larynx + trachea
    lw=sm(z,[-16,-10.2,-9.2,ZC,ZC+.45,-7.2,-5.6,-4.6],[.86,.88,.85,.95,1.12,.92,1.0,1.05]); ld=sm(z,[-16,-10.2,-8.6,-7,-5.2],[.86,.88,.95,.95,.92])
    ly=8.22; ring=.07*np.cos((z+10)*2*np.pi/.62)*(z<-9.9)*np.clip((9.0-y)*2,0,1)
    la=(np.sqrt((x/lw)**2+((y-ly)/ld)**2)-1)*.85+ring; la=smax(la,z+4.9,.35)
    ey=sm(z,[-14.5,-8.5,-6.8,-5.6],[10.2,10.2,10.25,10.0]); er=sm(z,[-14.5,-14,-8.5,-6.8,-5.6],[.85,.85,.80,.62,.70])   # gullet, behind the larynx
    ex=np.sqrt(x**2+(y-ey)**2)-er; ex=smax(ex,z+5.5,.5)
    return smin(smin(smin(oral,ph,.5),la,.25),ex,.22)
def face(z): return 1.15*s01(.2,-2.5,z)
def lips(x,y,z):
    y=y-face(z)
    c=-.25; q=np.sqrt((x/2.5)**2+((z-c)/np.where(z>c,2.15,2.6))**2)
    r=(q-1)*2.2; bow=.10*np.exp(-(x/.35)**2)*(z>c)
    return np.sqrt((r-.30)**2+((y+.35)*.95)**2)-(.50-.14*np.clip(np.abs(x)/2.8,0,1)**2)+bow*.5
def parts(x,y,z):
    return dict(tongue=tongue_s(x,y,z),gumU=gum(x,y,z,True),gumL=gum(x,y,z,False),uvula=uvula(x,y,z),
      tonsil=tonsil(x,y,z),arch1=arch_curtain(x,y,z,7.05,1.95,1.80,.17),arch2=arch_curtain(x,y,z,8.25,1.52,1.62,.15),
      epig=epig(x,y,z),cord=cord(x,y,z),ff=false_fold(x,y,z),ary=ary(x,y,z),lips=lips(x,y,z))
K=dict(tongue=.35,gumU=.3,gumL=.3,uvula=.35,tonsil=.12,arch1=.4,arch2=.35,epig=.25,cord=.14,ff=.2,ary=.2,lips=.35)
def solid(x,y,z):
    a=smin(air(x,y,z),y+.15-face(z),.35)   # inside + outside air
    s=-a+.03*noise(x,y,z,1.6)+.012*noise(x,y,z,4)
    # hard-palate ridges and midline
    s=s-.055*np.clip(np.cos((y+.35*np.abs(x))*2*np.pi/.55),0,1)*np.clip(1-np.abs(x)/1.7,0,1)*(z>1.5)*np.clip((4.4-y)/1.2,0,1)*np.clip((y-1.9)*2,0,1)
    # cobbled back wall
    s=s-.05*np.clip(noise(x,y,z,3.4)-.6,0,1.5)*np.clip((y-9.0)*2,0,1)*np.clip((z+5)/1,0,1)
    p=parts(x,y,z)
    for k in('gumU','gumL','tongue','arch1','arch2','uvula','tonsil','epig','ary','ff','cord','lips'):
        d=p[k]
        if k=='tongue': d=d+.012*noise(x,y,z,7)-.02*np.clip(noise(x,y,z,9)-1.3,0,1)
        if k in('arch1','arch2'): d=np.maximum(d,-3.2-z)
        s=smin(s,d,K[k])
    return s
def build(n=.056):
    lo=np.array([-4.3,-1.6,-14.]); hi=np.array([4.3,11.6,4.2]); N=np.ceil((hi-lo)/n).astype(int)
    xs,ys,zs=[(lo[i]+n*np.arange(N[i])).astype('f4') for i in range(3)]
    F=np.empty(N,'f4')
    from concurrent.futures import ThreadPoolExecutor
    def ch(i): F[i:i+12]=solid(xs[i:i+12,None,None],ys[None,:,None],zs[None,None,:])
    with ThreadPoolExecutor(4) as ex: list(ex.map(ch,range(0,N[0],12)))
    G=np.empty([2*k-1 for k in F.shape],'f4'); G[::2,::2,::2]=F
    c=lambda a,b,p,q:(9*(a+b)-(p+q))/16                       # 4-point interpolation, axis by axis
    def up(A,ax,sel):
        A=np.moveaxis(A,ax,0); e=A[::2]; P=np.concatenate([e[:1],e,e[-1:]]); A[1::2]=c(P[1:-2],P[2:-1],P[:-3],P[3:])
    up(G[:,::2,::2],0,0); up(G[:,:,::2],1,0); up(G,2,0)
    e=.012*n; G=np.where(np.abs(G)<e,np.where(G<0,-e,e),G)          # no sliver triangles
    v,t,_,_=marching_cubes(G,0,spacing=(n/2,)*3)
    global NR; NR=np.stack([map_coordinates(g,(v/n).T,order=1,mode='nearest') for g in np.gradient(gaussian_filter(F,.8))],1); NR/=np.maximum(np.linalg.norm(NR,axis=1,keepdims=True),1e-9); v=v+lo
    return v.astype('f4'),t[:,::-1]
def s01(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- displacements shared by every object, one field per shape key ----------
def keys(v,jawmask=None):
    x,y,z=v.T.astype('f8'); o=np.zeros((len(v),3)); K={}
    m=jawmask if jawmask is not None else s01(.2,-1.1,z-.13*(y-0))*s01(8.6,5.4,y)
    a=np.radians(-18.5); Y,Z=jaw_rot(y,z,a); d=o.copy(); d[:,1]=(Y-y)*m; d[:,2]=(Z-z)*m; K['jaw_close']=d
    if jawmask is None:
        u=s01(1.75,.2,z)*s01(.95,.45,np.hypot(x,y-7.55))*(z>-.4)
        d=o.copy(); d[:,0]=.30*u; d[:,2]=.03*u; K['uvula_x']=d
        d=o.copy(); d[:,1]=.38*u; d[:,2]=.06*u; K['uvula_y']=d
        g=np.clip((y-YA)/(YP-YA),0,1)
        c=np.exp(-((z-ZC)/.62)**2)*s01(1.15,.35,np.abs(x))*s01(9.9,9.1,y)
        d=o.copy(); d[:,0]=-np.sign(x)*np.minimum(glottis(y)+.07,np.abs(x)+.05)*c; K['cords_close']=d
        f=np.exp(-((z-ZC-1.)/.5)**2)*s01(1.4,.4,np.abs(x)); d=o.copy(); d[:,0]=-np.sign(x)*.24*(.4+g)*f; K['false_close']=d
        tm=s01(.35,.0,tongue_s(x,y,z))*s01(3,4,y)*s01(8.4,7,y)
        d=o.copy(); d[:,2]=.16*tm*np.sin((y-1.5)*1.5); K['tongue_a']=d
        d=o.copy(); d[:,2]=.16*tm*np.cos((y-1.5)*1.5); K['tongue_b']=d
        th=s01(6.4,8,y)*s01(2.5,1,z)*s01(-7,-5,z)*s01(.8,1.5,np.abs(x)); d=o.copy(); d[:,0]=-np.sign(x)*.2*th; K['squeeze']=d
    return K
def colour(v):
    x,y,z=v.T; p=parts(x,y,z); c=np.tile(np.array([.56,.165,.14]),(len(v),1)); wet=np.ones(len(v)); vein=np.full(len(v),.55); pap=np.zeros(len(v))
    def mix(col,w,ve=None):
        nonlocal c,vein
        c=c*(1-w[:,None])+np.array(col)*w[:,None]
        if ve is not None: vein=vein*(1-w)+ve*w
    near=lambda k,r=.16: s01(r,.0,p[k])
    mix([.60,.215,.175],s01(1.4,2.4,z)*s01(6.6,4.6,y),.5)          # hard palate
    mix([.55,.125,.105],s01(8.3,9.4,y)*s01(-6,-4,z),1.)              # back wall
    mix([.52,.14,.115],s01(-5,-6.6,z),.5); mix([.52,.17,.14],s01(-9.4,-10.4,z),.35)
    mix([.55,.125,.105],np.maximum(near('arch1'),near('arch2')),.95)
    g=np.maximum(near('gumU',.2),near('gumL',.2)); mix([.60,.205,.185],g,.35)
    t=near('tongue',.14)*s01(-4.3,-3.2,z); mix([.52,.165,.15],t,.1); coat=t*s01(2.0,5.5,y)*s01(1.7,.4,np.abs(x))*np.clip(.62+.22*noise(x,y,z,2.2),0,1); mix([.66,.44,.34],coat*.62)
    fun=t*np.clip(noise(x,y,z,8)-1.25,0,.6)/.6; mix([.58,.07,.06],fun*.8); pap=t
    mix([.60,.15,.125],near('uvula'),.75); 
    tn=near('tonsil'); mix([.56,.135,.11],tn,.8); mix([.72,.52,.33],tn*np.clip(noise(x+3,y,z,9)-1.5,0,.5)*1.6)
    mix([.60,.24,.17],near('epig',.14),.8); mix([.55,.15,.12],near('ary'),.6); mix([.50,.12,.10],near('ff'),.55)
    cc=np.exp(-((z-ZC-.03)/.24)**2)*s01(.42,.02,np.abs(x)-glottis(y))*s01(9.5,9.1,y); mix([.84,.70,.60],cc,.5)
    li=near('lips',.3)*s01(.5,-.1,y-face(z)); mix([.42,.13,.11],li,.1); sk=s01(.12,.5,-y+face(z))*s01(.35,.75,np.sqrt((x/2.5)**2+((z+.25)/2.1)**2)*2.1-2.1); 
    mix([.50,.29,.20],sk,0.); wet=wet*(1-.75*sk)*(1-.35*li)
    occ=np.clip(1+.10*noise(x,y,z,1.1),.7,1.2); c=c*occ[:,None]
    return c,wet,vein,pap,cc,sk

def n3(p,f,o=0):                                   # cubic noise at points
    q=[p[:,i]*f+k+o for i,k in enumerate((11.3,5.1,37.7))]; return map_coordinates(_n,q,order=3,mode='grid-wrap').astype('f4')
def vein_net(p,f,w,o,cov):
    q=p+.10*np.c_[n3(p,1.5/1,o+3),n3(p,1.5,o+7),n3(p,1.5,o+13)]
    d=np.abs(n3(q,f,o)); return s01(w,w*.2,d)*s01(cov,cov+.6,n3(p,.7*f,o+21))
def detail(v,t):
    """fine relief pushed into the vertices + matching colour"""
    from scipy.spatial import cKDTree
    c,wet,vein,pap,cc,sk=colour(v); nr=NR; rg=np.random.default_rng(5)
    calm=1-.85*cc; h=.013*n3(v,3.6)+.007*n3(v,8,9)*calm+.0035*n3(v,17,3)*calm
    A=np.flatnonzero(pap>.4)
    def seeds(r,n):
        S=v[rg.choice(A,n)]; keep=[]; T=cKDTree(S); dead=np.zeros(n,bool)
        for i in range(n):
            if not dead[i]: keep.append(i); dead[T.query_ball_point(S[i],r)]=True
        return S[keep]
    d,_=cKDTree(seeds(.082,60000)).query(v,distance_upper_bound=.2,workers=4); d=np.where(np.isfinite(d),d,.2); fil=pap*np.exp(-(d/.036)**2)
    d,_=cKDTree(seeds(.36,2500)).query(v,distance_upper_bound=.3,workers=4); d=np.where(np.isfinite(d),d,.3); fun=pap*np.exp(-(d/.055)**4)
    h+=.034*fil*(1-fun)-.012*pap+.040*fun
    c=c*(1-.22*pap[:,None]*(1-fil[:,None])); c=c+(np.array([.70,.40,.34])-c)*(fil*.32*(1-fun))[:,None]; c=c+(np.array([.62,.085,.07])-c)*(fun*.75)[:,None]
    V=np.maximum(.9*vein_net(v,2.1,.075,0,.25),.75*vein_net(v,4.3,.11,17,-.1))*vein; V=np.maximum(V,.6*vein_net(v,8.5,.17,31,-.1)*vein)
    c=c*(1-.70*V[:,None]*np.array([.42,1,.85])); h+=.004*V
    m=n3(v,2.8,40)*.6+n3(v,6.5,44)*.4; c=c*np.clip(1+.16*m[:,None]*np.array([.6,1.1,1.1]),.5,1.6)
    gl=s01(1.7,2.3,n3(v,7,60))*(1-pap)*calm; h+=.012*gl; c=c+(np.array([.70,.33,.27])-c)*(.35*gl)[:,None]     # small glands
    rough=np.clip(.36+.09*n3(v,2.2,70),.2,.6); coat=wet*np.clip(.75+.35*n3(v,1.7,80),.25,1)
    return v+nr*h[:,None],np.c_[np.clip(c,0,1),coat],np.c_[rough,pap,cc,sk]
if __name__=='__main__':
    import time,gut; t0=time.time()
    v,t=build(); K_=keys(v); print('flesh',v.shape,round(time.time()-t0,1))
    # the gullet part of this mesh takes the gullet's own relief and colour, so the next mesh continues it exactly
    c,wet,vein,pap,cc,sk=colour(v); v2,col,aux=detail(v,t); q=gut.params(v); e=(q['tube']==0)*(q['d']<.45); w=e*s01(-6.2,-7.6,v[:,2])
    g2,gc,ga=gut.detail(v,NR,q); w3=w[:,None]; v2=v2*(1-w3)+g2*w3; 
    k=1-aux[:,2]; col[:,1]*=1-.03*k; col[:,2]*=1+.10*k; col=col*(1-w3)+gc*w3; aux=aux*(1-w3)+ga*w3
    wa=e*s01(-5.6,-7.,v[:,2])*s01(9.35,9.75,v[:,1]); wa=np.maximum(wa,e*s01(-7,-8,v[:,2]))
    np.savez('work/flesh.npz',v=v2.astype('f4'),t=t,col=col.astype('f4'),aux=aux.astype('f4'),s=q['s'].astype('f4'),ax=(q['ax']*wa[:,None]).astype('f4'),**{'k_'+k:d.astype('f4') for k,d in K_.items()})
    print(round(time.time()-t0,1))
    v,t,c,j=all_teeth(); K_=keys(v,j); p=v.astype('f4'); u,sh,ty=c.T
    base=np.array([.60,.44,.23])+(np.array([.80,.73,.59])-np.array([.60,.44,.23]))*s01(0,.6,u)[:,None]; base+=(np.array([.66,.65,.61])-base)*(.7*s01(.8,1,u))[:,None]
    base+=(np.array([.66,.53,.33])-base)*(.5*sh)[:,None]; st=s01(.2,1.4,n3(p,2.6,5))*s01(.55,.05,u); base+=(np.array([.30,.17,.06])-base)*(.75*st)[:,None]
    np.savez('work/teeth.npz',v=v.astype('f4'),t=t,col=np.c_[np.clip(base*(1+.05*n3(p,5,9)[:,None]),0,1),ty].astype('f4'),**{'k_'+k:d.astype('f4') for k,d in K_.items()})
    print('teeth',v.shape,round(time.time()-t0,1))
