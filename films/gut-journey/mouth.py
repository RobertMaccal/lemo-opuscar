"""The mouth, resculpted: natural teeth, scalloped stippled gums, papillae, vessels that branch, crypts, lips -> work/{flesh2,teeth2,pts2}.npz
Everything below the larynx keeps model.py's shapes and colours, so the film joins the old gullet without a step."""
import numpy as np,sys,time
import model as M
from model import s01,smin,smax,n3,noise,caps,ell,sm,jaw_rot,arch,TH,ZU,ZC,face
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
# ---------- teeth ----------
Hh=[1.04,.90,1.04,.84,.78,.74,.70]; Dd=[.62,.56,.74,.88,.90,1.08,1.06]
def widths(upper): return [w*(1 if upper else (.66 if i==0 else .84 if i==1 else .95)) for i,w in enumerate(M.W)]
def front(i,w,h,d,upper,rng):
    n=.0155; X,Y,Z=np.meshgrid(np.arange(-w*.60,w*.60,n),np.arange(-d*.72,d*.72,n),np.arange(-.7,h*1.12,n),indexing='ij'); u=np.clip(Z/h,-.7,1.12); q=np.clip(u,0,1); P=lambda a,b:sm(q,a,b)
    dist=X>0; wi=w/2*((.75 if upper else .60)+(.27 if upper else .42)*s01(0,.80,u)-.10*np.clip(-u,0,1)-np.where(dist,.07,.015)*s01(.72,1.02,u)); sx=X/wi
    if i==2: pf,pb,top=P([0,.3,.7,1],[.86,1.04,.86,.45]),P([0,.18,.6,1],[.88,.98,.55,.08]),h*(1.03-.40*np.abs(X/w*1.05+.04)**1.35)
    else: pf,pb,top=P([0,.28,.65,1],[.84,1.,.84,.50]),P([0,.16,.55,.85,1],[.86,.96,.34,-.04,-.14]),h*(1.-np.where(dist,.085,.03)*np.clip(np.abs(sx),0,1.1)**5+.007*np.cos(sx*7.3+rng.uniform(0,3)))
    gr=np.exp(-((sx-.36)/.15)**2)+np.exp(-((sx+.34)/.15)**2); yF=-d/2*pf+d*.14*np.abs(sx)**2.8+.007*gr*s01(.2,.85,u); yB=d/2*pb+.05*np.abs(sx)**2*s01(.9,.4,u)*-1
    side=np.abs(X)-wi*(1-.26*np.clip((Y+d/2)/d-.40,0,1)); f=smax(smax(yF-Y,Y-yB,.05),side,.075); f=smax(f,(Z-top)*.9,.045); f=smax(f,-Z-.55,.1); f=f+.0045*noise(X+rng.uniform(0,9),Y,Z,5)+.002*noise(X,Y+rng.uniform(0,9),Z,13)
    v,t,_,_=marching_cubes(gaussian_filter(f.astype('f4'),.6),0,spacing=(n,)*3); v+=[X[0,0,0],Y[0,0,0],Z[0,0,0]]; return v,t[:,::-1],v[:,2]/h,v[:,0]/(w/2)
def back(i,w,h,d,upper,rng):
    n=.018; X,Y,Z=np.meshgrid(np.arange(-w*.60,w*.60,n),np.arange(-d*.66,d*.66,n),np.arange(-.7,h*1.2,n),indexing='ij'); u=np.clip(Z/h,-.7,1.1); q=np.clip(u,0,1)
    wi=w/2*(.82+.20*np.sin(np.clip(q*1.25,0,1)*np.pi/2)-.10*np.clip(-u,0,1)); de=d/2*(.88+.15*np.sin(np.clip(q*1.35,0,1)*np.pi)-.20*q**2)
    if i>4: cu=[(-w*.25,-d*.24,1.),(w*.23,-d*.25,.93),(-w*.24,d*.23,.92),(w*.25,d*.21,.84)]
    else: cu=[(0,-d*.23,1.),(-w*.05,d*.22,.80)]
    H=np.zeros_like(X); 
    for a,b,k in cu: r=np.hypot((X-a)/(w*(.21 if i>4 else .33)),(Y-b)/(d*.21)); H=np.maximum(H,k*(1-.27*r**1.5))
    wob=.018*noise(X*1.,Y,Z*0+rng.uniform(0,9),6); fis=np.exp(-((Y+.05*np.sin(X*11)+wob)/(d*.028))**2)*(np.abs(X)<w*.36)
    if i>4: fis=np.maximum(fis,np.exp(-((X+.05*np.sin(Y*9)+wob)/(w*.026))**2)); 
    for a in(-.33,.33): fis=np.maximum(fis,.6*np.exp(-(((X-a*w)+.35*np.abs(Y))/(w*.024))**2)*(np.abs(Y)<d*.26))
    rim=.70+.08*np.clip(((X/wi)**4+(Y/de)**4),0,1); top=h*(np.maximum(H,rim*.92)*1.02-.075*fis)
    f=((np.abs(X)/wi)**3.+(np.abs(Y)/de)**2.7)**(1/2.8)-1; f=f*np.minimum(wi,de); f=smax(f,(Z-top)*.78,.075); f=smax(f,-Z-.55,.1); f=f+.004*noise(X+rng.uniform(0,9),Y,Z,6)
    v,t,_,_=marching_cubes(gaussian_filter(f.astype('f4'),.6),0,spacing=(n,)*3); v+=[X[0,0,0],Y[0,0,0],Z[0,0,0]]; return v,t[:,::-1],v[:,2]/h,v[:,0]/(w/2)
def all_teeth():
    V,T,C,J=[],[],[],[]; off=0
    for upper in(True,False):
        rng=np.random.default_rng(3+upper); k=1 if upper else .94; s=0
        for i,w in enumerate(widths(upper)):
            c=s+w/2; s+=w+.006; h=Hh[i]*(1 if upper else .92); d=Dd[i]
            for sd in(1,-1):
                x0,y0=arch(c,k); x1,y1=arch(c+.05,k); xm,ym=arch(max(c-.05,0),k); a=np.arctan2(y1-ym,x1-xm)
                crowd=0 if upper else [(.05,-.03),(-.14,.05),(.05,0)][i][0 if sd>0 else 1]*1. if i<3 else 0
                a=a+rng.normal(0,.028)+crowd; til=rng.normal(0,.018); v,t,u,sx=(front if i<3 else back)(i,w*(1.04 if upper else 1.075),h,d,upper,rng); px,py,pz=v.T; px=px+til*pz; nrm_y=py/d
                ca,sa=np.cos(a),np.sin(a); X=sd*(x0+px*ca-py*sa); Y=y0+px*sa+py*ca+rng.normal(0,.014)+(0 if upper or i>2 else crowd*.25); dz=rng.normal(0,.016)-(.05 if i==1 and upper else 0)
                Z=(ZU+h-pz+dz) if upper else (ZU-.06-h+pz+dz); fl=(upper)!=(sd<0); tt=t[:,::-1] if fl else t
                if not upper: Y,Z=jaw_rot(Y,Z,TH)
                V.append(np.c_[X,Y,Z]); T.append(tt+off); C.append(np.c_[u,sx,nrm_y,np.full(len(u),i),np.full(len(u),rng.uniform(0,1)),np.full(len(u),float(upper)),px*7+off%97,pz]); J.append(np.full(len(u),0. if upper else 1.)); off+=len(v)
    return map(np.concatenate,(V,T,C,J))
def tooth_colour(p,C):
    u,sx,dy,i,sh,up,q,pz=C.T; L=lambda b,c,w:b+(np.array(c)-b)*np.clip(w,0,1)[:,None]; fr=(i<3)
    b=np.tile([.68,.595,.415],(len(p),1)); b=L(b,(.62,.47,.255),.85*s01(.50,-.02,u)); b=L(b,(.72,.58,.38),.5*sh); b=L(b,(.62,.46,.25),.35*(i==2)); b=L(b,(.70,.645,.50),.40*s01(.35,.6,u)*s01(.85,.7,u))
    mam=.5+.5*np.cos(sx*7.+sh*6+1.3*n3(p,1.6,2)); tr=s01(.70,.95,u)*fr; b=L(b,(.50,.50,.48),tr*(.18+.34*mam)); b=L(b,(.80,.76,.68),fr*s01(.965,1.0,u)*.6)                # see-through edge between the lobes, pale rim
    b=L(b,(.90,.88,.82),.55*s01(1.35,2.1,n3(p,3.2,51))*s01(.1,.4,u)); b=L(b,(.55,.36,.15),.45*s01(.6,1.6,n3(p,1.7,9))*s01(.55,.1,u))
    pl=s01(.24,.02,u+.05*n3(p,6,33))*np.clip(.45+.5*n3(p,2.4,15),0,1); pl=np.maximum(pl,(1-fr)*s01(.8,1.05,np.abs(sx))*.5*s01(.8,.3,u)); b=L(b,(.72,.60,.36),.75*pl)                          # soft plaque at the neck
    st=s01(.90,1.02,np.abs(sx))*s01(.95,.4,u)*np.clip(.5+.5*n3(p,3,71),0,1); b=L(b,(.30,.17,.07),.55*st); 
    cr=np.zeros(len(p)); 
    for k in(0,1): c=(sh*7.3+k*.9)%1.4-.7; cr=np.maximum(cr,np.exp(-((sx-c-.05*n3(p,1.6,81+k))/.022)**2)*s01(.15,.4,u)*s01(1.0,.9,u)*(((sh*13+k*5)%1)>.45))
    b=L(b,(.50,.36,.20),.13*cr*fr)
    return np.clip(b*np.array([1.06,.965,.93])*(1+.035*n3(p,4,9)+.02*n3(p,13,19))[:,None],0,1),np.clip(pl+.6*st,0,1)
# ---------- soft tissue ----------
def gum(x,y,z,upper):
    k=1 if upper else .94; ws=widths(upper); ed=np.cumsum([0]+[w+.006 for w in ws]); cen=(ed[1:]+ed[:-1])/2
    if not upper: y,z=jaw_rot(y,z,-TH)
    sh=np.broadcast(x,y,z).shape; X=np.abs(x); ss=np.linspace(0,6.6,150); ax,ay=arch(ss,k); tx,ty=np.gradient(ax,ss),np.gradient(ay,ss); d2=np.full(np.broadcast(X,y).shape,99.,'f4'); sN=np.zeros_like(d2)
    for a,b,p,q,s0 in zip(ax,ay,tx,ty,ss):
        e=(X-a)**2+(y-b)**2; e=np.broadcast_to(e,d2.shape); m=e<d2; d2=np.where(m,e,d2); sN=np.where(m,s0+np.clip((X-a)*p+(y-b)*q,-.05,.05),sN)
    sN=np.clip(sN,0,ed[-1]-1e-3).astype('f4'); r=np.sqrt(d2); j=np.clip(np.searchsorted(ed,sN)-1,0,6); ph=np.clip((sN-cen[j])/(np.array(ws)[j]/2),-1,1); ph2=np.abs(ph)**2.4
    Hc=np.interp(sN,cen,[h*(1 if upper else .92) for h in Hh]); D=np.interp(sN,cen,Dd); am=np.interp(sN,[0,2,3.2,5],[.42,.40,.27,.20])*(1 if upper else .82)
    lvl=Hc*.865-am*.86*ph2; zz=(z-(ZU+lvl)) if upper else ((ZU-.06-lvl)-z); deep=s01(0,.55,zz)
    hw=D/2*(1.-.16*ph2)+.030+.015*s01(0,.08,zz)+(.10+.055*(1-ph2))*deep+.10*np.clip(zz,0,1.5)
    return smax(r-hw,-zz,.055)
def tongue_s(x,y,z):
    X=np.abs(x); edge=sm(y,[2.6,3.1,4,5.2,7,8.2],[.9,1.5,1.85,2.1,1.95,1.6])-.045*np.clip(np.sin(y*7.4),0,1)*s01(2.8,3.4,y)*s01(6.2,5.4,y)
    top=sm(y,[2.6,3.0,3.8,5.2,6.6,7.6,8.1],[-2.7,-2.05,-1.45,-1.0,-1.15,-2.1,-3.8])-.45*(X/2)**2.4-np.exp(-((x-.07*np.sin(y*1.9)-.03*np.sin(y*5.3))/.13)**2)*M.ip(y,[2.9,3.6,5.2,6.3,7],[.02,.07,.10,.06,.01])*(1+.35*np.sin(y*4.1+1))-np.exp(-(x/.55)**2)*M.ip(y,[3.,4.2,5.4,6.6],[.06,.12,.26,.22])
    return smax((z-top)*.72,smax(X-edge,smax(2.95-y,y-7.45,.3),.4),.5)
UV=((0,7.35,1.80),(.02,7.52,1.08),(.045,7.61,.50),(.06,7.59,.22))
def uvula(x,y,z):
    a=smin(caps(x,y,z,UV[0],UV[1],.50,.255),caps(x,y,z,UV[1],UV[2],.255,.285),.16); a=smin(a,caps(x,y,z,UV[2],UV[3],.285,.19),.08); return a+.016*noise(x,y,z*.45,4.5)
_r=np.random.default_rng(12); CRY=[]
for sd in(-1,1):
    for _ in range(15): th,ph=_r.uniform(1.9,4.4),_r.uniform(-1.,1.); CRY.append((sd,sd*(M.TON[0]+.62*np.cos(th)*np.cos(ph)),M.TON[1]+.52*np.sin(th)*np.cos(ph)*.9,M.TON[2]+1.0*np.sin(ph),_r.uniform(.022,.050),_r.uniform(1.6,4.5),_r.uniform(0,3.1)))
def tonsil(x,y,z):
    d=ell(np.abs(x)+.06*np.sign(x),y,z,M.TON,(.64,.54,1.0)); d=d+.075*noise(x,y,z,2.4)+.045*np.abs(noise(x,y,z,4.2))-.03+.018*noise(x,y,z,9)
    for sd,a,b,c,r,l,g in CRY: q=(y-b)*np.cos(g)+(z-c)*np.sin(g); w=-(y-b)*np.sin(g)+(z-c)*np.cos(g); d=smax(d,r*(1.25+.5*noise(x,y,z,7))-np.sqrt((x-a)**2+(q/l)**2+(w+.05*np.sin(q*17))**2),.07)
    return d
FOL=[(_r.uniform(-1.4,1.4),_r.uniform(-4.2,1.2),_r.uniform(.08,.19),_r.uniform(.8,1.9)) for _ in range(58)]
def solid(x,y,z):
    a=smin(M.air(x,y,z),y-.95-face(z),.35); s=-a+.03*noise(x,y,z,1.6)+.010*noise(x,y,z,4)
    ru=.5+.5*np.cos((y+.42*np.abs(x)**1.2+.10*noise(x,y,0*z,1.3))*2*np.pi/.50); s=s-.075*ru**2*np.clip(1-np.abs(x)/1.8,0,1)*(z>1.5)*np.clip((4.0-y)/1.2,0,1)*np.clip((y-1.7)*2,0,1)*s01(.03,.16,np.abs(x)); s=s-.045*np.exp(-(x/.06)**2)*(z>1.5)*s01(6.5,5.5,y)*s01(1.6,2.,y)
    bw=np.zeros(np.broadcast(x,y,z).shape,'f4'); 
    for fx,fz,fr,fe in FOL: bw=bw+np.exp(-2.2*(((x-fx)/fr)**2+((z-fz)/(fr*fe))**2)**1.2)
    s=s-.022*np.minimum(bw,1.3)*(1+.35*noise(x,y,z,5))*np.clip((y-9.0)*2,0,1)
    p=parts(x,y,z)
    for k in('gumU','gumL','tongue','arch1','arch2','uvula','tonsil','epig','ary','ff','cord'):
        d=p[k]
        if k=='tongue': d=d+.022*noise(x,y,z,1.7)+.014*noise(x,y,z,4.1)
        if k in('arch1','arch2'): d=np.maximum(d,-3.2-z)
        s=smin(s,d,KK[k])
    return s
KK=dict(M.K); KK.update(gumU=.16,gumL=.16,uvula=.38,tongue=.10)
M.gum=gum; M.tongue_s=tongue_s; M.uvula=uvula; M.tonsil=tonsil; M.solid=solid; parts=M.parts
# ---------- vessels: they grow, fork and thin out ----------
def vessels(v,nr,seedpool,n,r0,L,rng,step=.045,wob=.35,forkp=.055):
    sub=rng.choice(len(v),min(len(v),700000),False); T=cKDTree(v[sub]); P,Rr=[],[]
    st=[]
    for s in rng.choice(seedpool,n): d=rng.standard_normal(3); st.append((v[s],d,r0*rng.uniform(.6,1.2),L*rng.uniform(.5,1.3),0))
    while st:                                          # advance all tips together
        p=np.array([q[0] for q in st]); d=np.array([q[1] for q in st]); r=np.array([q[2] for q in st]); l=np.array([q[3] for q in st]); g=np.array([q[4] for q in st]); _,i=T.query(p,workers=4); nn=nr[sub[i]]; p=v[sub[i]]*.35+p*.65
        mv=np.stack([n3(p,.8,300+77*k)+.45*n3(p,2.6,500+31*k) for k in range(3)],1); d=d+wob*(.30*rng.standard_normal(d.shape)+.55*mv); d-=(d*nn).sum(1,keepdims=True)*nn; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; p2=p+d*step
        for k in(0,.33,.66): P.append(p+d*step*k); Rr.append(r)
        r2=r*.984; l2=l-step; new=[(p2[j],d[j]*2.2,r2[j],l2[j],g[j]) for j in range(len(st)) if l2[j]>0 and r2[j]>.0035]
        f=np.flatnonzero((rng.random(len(st))<forkp)&(g<4)&(l2>.2))
        for j in f: sdv=np.cross(nn[j],d[j])*rng.choice([-1,1]); new.append((p2[j],(d[j]*.6+sdv*.9)*2.2,r2[j]*.68,l2[j]*.7,g[j]+1))
        st=new
    P=np.concatenate(P); Rr=np.concatenate(Rr); d,i=cKDTree(P).query(v,distance_upper_bound=.14,workers=4); ok=np.isfinite(d); w=np.zeros(len(v)); rr=np.maximum(Rr[i[ok]],.010); w[ok]=np.exp(-(d[ok]/rr)**2)*np.clip(Rr[i[ok]]/.012,.35,1); return w
def poisson(v,pool,r,n,rng):
    S=rng.choice(pool,min(n,len(pool)),False); T=cKDTree(v[S]); dead=np.zeros(len(S),bool); keep=[]
    for i,nb in enumerate(T.query_ball_point(v[S],r,workers=4)):
        if not dead[i]: keep.append(i); dead[nb]=True
    return S[keep]
def detail(v,nr):
    rng=np.random.default_rng(5); x,y,z=v.T; p=M.parts(x,y,z); X=np.abs(x); near=lambda k,r=.16:s01(r,.0,p[k]); c=np.tile([.60,.215,.175],(len(v),1)); h=.013*n3(v,3.6)+.007*n3(v,8,9)+.004*n3(v,17,3); rough=np.clip(.34+.09*n3(v,2.2,70),.2,.6); wet=np.ones(len(v))
    def mix(col,w):
        nonlocal c; w=np.clip(w,0,1)[:,None]; c=c+(np.array(col)-c)*w
    oral=s01(-5.2,-4.,z)
    hard=s01(1.4,2.2,z)*s01(6.0,4.6,y); mix([.70,.37,.31],hard); soft=s01(.8,1.6,z)*s01(4.8,6.,y); mix([.64,.235,.185],soft*.8); mix([.60,.17,.135],s01(8.5,9.4,y)*oral); mix([.62,.19,.15],np.maximum(near('arch1'),near('arch2'))*.9); mix([.52,.15,.12],s01(-4.5,-6.6,z))
    # gums: coral, orange-peel on the attached band, thin redder free margin, then loose mucosa with vessels
    gm=np.maximum(near('gumU',.10),near('gumL',.10)); yl,zl=jaw_rot(y,z,-TH); hu=np.where(z>.2,z-(ZU),(ZU-.06)-zl); att=gm*s01(.35,.7,hu)*s01(1.75,1.35,hu); mix([.60,.235,.20],gm*.95); mar=gm*s01(.95,.55,hu); mix([.56,.15,.125],mar*.55); mix([.62,.17,.145],gm*s01(1.35,1.85,hu)*.85); mel=gm*np.clip(n3(v,1.1,90)-.9,0,1); mix([.40,.20,.17],mel*.35)
    # tongue
    t=near('tongue',.24)*s01(-4.3,-3.2,z)*s01(-.15,.25,nr[:,2]); side=near('tongue',.10)*(1-s01(-.15,.25,nr[:,2])); mix([.62,.20,.175],side); mix([.50,.215,.19],t); coat=t*s01(2.9,5.2,y)*s01(1.75,.5,X)*np.clip(.62+.28*n3(v,1.6,12),0,1); mix([.60,.33,.26],coat*.45); gro=t*np.exp(-((x-.05*np.sin(y*1.9))/.07)**2); mix([.44,.12,.10],gro*.5)
    fis=t*s01(.10,.0,np.abs(n3(v,1.5,140)))*s01(.0,.8,n3(v,.8,150)); h-=.022*fis; mix([.42,.11,.095],fis*.45)
    cv=[(sd*.17*k*1.15,6.75-.17*k) for k in range(6) for sd in((1,-1) if k else (1,))]; 
    for a,b in cv: r=np.hypot(x-a,(y-b)*.9); w=t*(r<.3); h+=w*(.05*s01(.115,.085,r)-.055*np.exp(-((r-.145)/.026)**2)+.02*np.exp(-((r-.205)/.035)**2)); mix([.68,.30,.25],w*s01(.12,.08,r)); mix([.40,.09,.075],w*np.exp(-((r-.145)/.03)**2)*.8)
    # uvula, tonsils, epiglottis, larynx
    mix([.68,.24,.20],near('uvula')*.75); tn=near('tonsil'); mix([.62,.20,.155],tn*.85)
    cd=np.full(len(v),9.); 
    for sd,a,b,cc_,r,l,g in CRY: q=(y-b)*np.cos(g)+(z-cc_)*np.sin(g); w_=-(y-b)*np.sin(g)+(z-cc_)*np.cos(g); cd=np.minimum(cd,np.sqrt((x-a)**2+(q/l)**2+w_**2)/r)
    mix([.40,.08,.065],tn*s01(1.9,1.1,cd)*.9); plug=tn*s01(1.05,.6,cd)*(n3(v,1.2,160)>-.1); mix([.80,.68,.46],plug*.85); h+=.02*plug
    mix([.60,.20,.155],near('epig',.14)*.8); mix([.60,.19,.155],near('ary')*.6); mix([.55,.15,.12],near('ff')*.55); cc=np.exp(-((z-ZC-.06)/.17)**2)*s01(.34,.0,X-M.glottis(y))*s01(9.45,8.9,y); mix([.80,.60,.50],cc*.92)
    # lips and the skin around them
    f_=y-face(z); rl=np.sqrt((x/2.5)**2+((z+.25)/np.where(z>-.25,2.15,2.6))**2)*2.2-2.2; li=0*x; sk=s01(.35,.75,f_*-1+.12)*0+0*x; mix([.56,.20,.175],li); th=np.arctan2(z+.25,x)
    lp=np.c_[th*17.+.35*n3(v,1.2,8),rl*1.3+5,0*x+3]; cre=np.maximum(s01(.30,.0,np.abs(n3(lp,1.,20))),.75*s01(.30,.0,np.abs(n3(lp,2.3,33)))); lw=li*(1-sk); h+=lw*(-.026*cre+.010*n3(lp,1.7,44)); c=c*(1-.24*(lw*cre)[:,None]); mix([.70,.40,.35],lw*s01(.9,1.9,n3(v,5,61))*.35); mix([.66,.40,.29],sk); mix([.56,.27,.20],sk*np.clip(n3(v,1.3,66),0,1)*.35)
    pr=poisson(v,np.flatnonzero(sk>.3),.055,60000,rng) if (sk>.3).sum()>100 else np.zeros(0,int)
    if len(pr): d,_=cKDTree(v[pr]).query(v,distance_upper_bound=.05,workers=4); po=sk*np.exp(-(np.where(np.isfinite(d),d,.05)/.017)**2); h-=.014*po; c=c*(1-.25*po[:,None])
    rough=rough*(1-.0*li)+.12*sk; wet=wet*(1-.93*sk)*(1-.45*lw)
    # vessels
    nov=np.maximum.reduce([t,att*.9,sk,lw*.8,cc,mar]); pool=lambda w:np.flatnonzero((w>.5)&(nov<.4)&(z>-6.3)&(z<3.4)&(y>-.2)); rich=pool(np.maximum.reduce([soft,near('uvula'),near('arch1'),near('arch2'),s01(9.,9.6,y)*oral])); allp=pool(np.ones(len(v)))
    print('vessel pools',len(rich),len(allp),flush=True)
    V1=vessels(v,nr,rich,75,.021,2.4,rng,wob=.42,forkp=.075); V2=vessels(v,nr,allp,190,.011,1.3,rng,wob=.6,forkp=.13); V3=vessels(v,nr,allp,36,.055,3.2,rng,wob=.2,forkp=.03); a=1-np.clip(nov,0,1); fade=s01(-6.4,-5.2,z)
    c=c*(1-(.24*V1*a*fade)[:,None]*np.array([.30,1,.90])); c=c*(1-(.22*V2*a*fade)[:,None]*np.array([.28,1,.90])); c=c*(1-(.09*V3*a*fade)[:,None]*np.array([.9,.7,.25])); h+=.005*V1*a
    # mottling, gland mouths
    m=n3(v,2.6,40)*.55+n3(v,6.5,44)*.45; c=c*np.clip(1+(.13*m+.05*n3(v,14,47))[:,None]*np.array([.5,1.15,1.1]),.5,1.6)
    gp=poisson(v,np.flatnonzero((soft>.4)|(near('uvula')>.5)|(lw>.9)),.17,30000,rng); d,_=cKDTree(v[gp]).query(v,distance_upper_bound=.09,workers=4); g=np.exp(-(np.where(np.isfinite(d),d,.09)/.030)**2)*(1-sk)*(1-lw*.7); h+=.012*g; mix([.74,.36,.29],g*.35)
    ou=s01(-5.6,-3.6,z)[:,None]; c=c*(1-ou)+ou*np.c_[c[:,0]*.80,c[:,1]*1.10+.018,c[:,2]*1.08+.014]
    return v+nr*h[:,None],np.c_[np.clip(c,0,1),np.clip(wet*np.clip(.80+.3*n3(v,1.7,80),.3,1),0,1)],np.c_[rough,t,cc,sk],np.c_[att,lw,hard,mar],dict(t=t,coat=coat,sk=sk,lw=lw,gm=gm,mar=mar,gro=gro,side=side)
if __name__=='__main__':
    t0=time.time(); import gut
    if 'teeth' in sys.argv or len(sys.argv)<2:
        v,t,C,j=all_teeth(); K_=M.keys(v,j); p=v.astype('f4'); col,pl=tooth_colour(p,C)
        np.savez('work/teeth2.npz',v=p,t=t,col=np.c_[col,pl].astype('f4'),aux=np.c_[np.clip(C[:,0],0,1),C[:,1]*.5+.5,C[:,3]/6].astype('f4'),**{'k_'+k:d.astype('f4') for k,d in K_.items()}); print('teeth',v.shape,round(time.time()-t0,1),flush=True)
    if 'flesh' in sys.argv or len(sys.argv)<2:
        v,t=M.build(float(sys.argv[sys.argv.index('-n')+1]) if '-n' in sys.argv else .042); nr=M.NR; print('flesh',v.shape,round(time.time()-t0,1),flush=True)
        v2,col,aux,msk,R=detail(v,nr); print('detail',round(time.time()-t0,1),flush=True)
        q=gut.params(v); e=(q['tube']==0)*(q['d']<.45); w=(e*s01(-6.2,-7.6,v[:,2]))[:,None]; g2,gc,ga=gut.detail(v,nr,q); v2=v2*(1-w)+g2*w; col=col*(1-w)+gc*w; aux=aux*(1-w)+ga*w; msk=msk*(1-w)
        wa=e*s01(-5.6,-7.,v[:,2])*s01(9.35,9.75,v[:,1]); wa=np.maximum(wa,e*s01(-7,-8,v[:,2])); K_=M.keys(v)
        cv,cn=v[t].mean(1),nr[t].mean(1); fy=cv[:,1]-face(cv[:,2]); front=(cv[:,2]>-7)&(((fy<1.6)&(np.abs(cn[:,1])>.55)&((np.abs(cv[:,0])>2.75)|(cv[:,2]<-3.9)|(cv[:,2]>2.9)))|((np.abs(cv[:,0])>3.6)&(cv[:,1]<6))|((cv[:,2]<-4.4)&(cv[:,1]<4)))|((cv[:,1]<5)&(cv[:,2]<-4.6)); t=t[~front]; print('hidden outside faces cut',front.sum())
        np.savez('work/flesh2.npz',v=v2.astype('f4'),t=t,col=col.astype('f4'),aux=aux.astype('f4'),msk=msk.astype('f4'),s=q['s'].astype('f4'),ax=(q['ax']*wa[:,None]).astype('f4'),**{'k_'+k:d.astype('f4') for k,d in K_.items()}); print('saved',round(time.time()-t0,1),flush=True)
        # points that carry papillae, stubble and foam; they ride the same shape keys
        rng=np.random.default_rng(8); out={}
        def put(nm,I,**a): out[nm+'_v']=v2[I].astype('f4'); out[nm+'_n']=nr[I].astype('f4'); [out.__setitem__(nm+'_k_'+k,d[I].astype('f4')) for k,d in K_.items() if k in('jaw_close','tongue_a','tongue_b')]; [out.__setitem__(nm+'_a_'+k,np.asarray(b,'f4')) for k,b in a.items()]; print(nm,len(I))
        e1=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)
        def scatter(w,n,r):
            p=e1*w[t].mean(1); f=rng.choice(len(t),n,p=p/p.sum()); b=rng.random((n,2)); o=b.sum(1)>1; b[o]=1-b[o]; b=np.c_[1-b.sum(1),b]; P=(v2[t[f]]*b[:,:,None]).sum(1)
            if r: T_=cKDTree(P); dead=np.zeros(n,bool); keep=np.zeros(n,bool); nb=T_.query_ball_point(P,r,workers=4)
            if r:
                for i in range(n):
                    if not dead[i]: keep[i]=True; dead[nb[i]]=True
                f,b,P=f[keep],b[keep],P[keep]
            return f,b,P
        def put(nm,q,**a):
            f,b,P=q; g=lambda A:(A[t[f]]*(b[:,:,None] if A.ndim>1 else b)).sum(1); out[nm+'_v']=P.astype('f4'); out[nm+'_n']=g(nr).astype('f4'); [out.__setitem__(nm+'_k_'+k,g(d).astype('f4')) for k,d in K_.items() if k in('jaw_close','tongue_a','tongue_b')]; [out.__setitem__(nm+'_a_'+k,np.asarray(c(g,P),'f4')) for k,c in a.items()]; print(nm,len(P))
        T=R['t']; put('fil',scatter((T>.35)*1.,260000,.0150),coat=lambda g,P:g(R['coat']),scale=lambda g,P:(.50+.20*g(R['coat'])+.09*n3(P,2.,210))*np.clip(g(T)*2.2-.5,.15,1))
        put('fun',scatter(np.clip(.10+.8*s01(1.0,1.8,np.abs(v[:,0]))+.7*s01(4.0,3.0,v[:,1]),0,1)*(T>.6),1300,.12),scale=lambda g,P:rng.uniform(.34,.60,len(P)))
        put('foam',scatter(np.clip(R['mar']*.6+R['side']*.5+T*s01(1.5,1.9,np.abs(v[:,0]))*.6,0,1)*s01(.4,1.4,n3(v,1.3,230))*(v[:,2]>-4)*(v[:,1]<5.2),260,0),scale=lambda g,P:np.exp(rng.normal(-.65,.45,len(P))))
        put('drop',scatter(np.clip(s01(2.2,3.,v[:,2])*.5+R['mar']*1.6+.35*T+.25,0,1.6)*(v[:,2]>-3.5)*(v[:,1]<6.2),6500,.028),scale=lambda g,P:np.exp(rng.normal(-.35,.5,len(P))))
        np.savez('work/pts2.npz',**out); print('done',round(time.time()-t0,1))
