"""The sculpted cast: soldier (profile), pigeon (3D wings), broken trees, ridges."""
import numpy as np, math
from relief import smooth, xf, STONE, GOLD
G=lambda X,Y,x,y,rx,ry=None,rot=0: np.exp(-((((X-x)*math.cos(rot)+(Y-y)*math.sin(rot))/rx)**2+((-(X-x)*math.sin(rot)+(Y-y)*math.cos(rot))/(ry or rx))**2))

HEAD=[(60,20),(64.5,33),(65.5,37),(62.5,42),(65.5,48),(70.5,55.5),(72.5,59),(70,61.8),(65.5,62.6),(66.2,65.5),(68,68),(65.2,70),(66.8,72.6),(65.6,75.2),(63,77.5),(64.6,82),(64,87),(59,90.5),(50,89),(38,82),(27,80),(12,74),(6,58),(4,40),(12,20),(35,10)]
NECK=[(20,62),(48,80),(50,96),(56,118),(-4,122),(6,96),(10,76)]
def soldier(R,x,y,s,flip=False,rot=0,z=20,par=1.0,look=0.0,mat=STONE,coat=True,lod=1.0,eye=1.0,relief=1.0):
    """x,y = base of the neck; s = px per head unit (head is ~80 units tall)"""
    f=-1 if flip else 1; q=relief
    def T(P,r=0,o=(28,96)): return xf(P,x,y,s,(rot+r)*f,flip,o)
    hr=look
    def TH(P): # head turns about the neck
        P=xf(P,28,88,1,hr,False,(28,88)); return T(P)
    c,sn=math.cos(-(rot)*f),math.sin(-(rot)*f)
    def inv(X,Y):
        a=(X-x)/s; b=(Y-y)/s; u,v=c*a-sn*b, sn*a+c*b
        u=u*f+28; v=v+96; ch,sh=math.cos(-hr),math.sin(-hr); u-=28; v-=88
        return ch*u-sh*v+28, sh*u+ch*v+88
    if coat:
        back=[(-10,104),(8,97),(30,100),(52,100),(70,108),(86,122),(94,150),(98,200),(100,300),(-52,300),(-50,200),(-46,150),(-32,118)]
        folds=[(T(smooth(p,6,False)),2.2*s,5*s*q) for p in ([(66,118),(62,150),(66,200),(60,290)],[(-20,124),(-26,160),(-16,215),(-24,290)],[(30,140),(24,190),(32,290)],[(82,140),(80,190),(86,280)])] if lod>.4 else []
        R.part(T(smooth(back,6)),z,30*s*q,34*s,mat,par=par,grooves=folds,tex=.5)
        # arm
        arm=[(2,112),(20,108),(36,122),(42,160),(48,205),(60,250),(36,262),(10,215),(-4,165),(-8,130)]
        R.part(T(smooth(arm,6)),z+14*s*q,15*s*q,11*s,mat,par=par,tex=.5,grooves=[(T(smooth(p,6,False)),1.8*s,4*s*q) for p in ([(8,205),(24,200),(42,192)],[(4,186),(20,186),(36,178)])] if lod>.4 else [])
    R.part(T(smooth(NECK,6)),z+4*s*q,20*s*q,18*s,mat,par=par)
    if coat: # turned-up collar
        R.part(T(smooth([(-4,88),(14,92),(36,98),(56,96),(60,108),(48,122),(20,118),(-8,112)],6)),z+18*s*q,12*s*q,6*s,mat,par=par,tex=.4)
    def face(X,Y):
        u,v=inv(X,Y); h=0
        h=h-9*G(u,v,56.5,43.5,6.5,4.4)            # socket
        h=h+6.2*eye*G(u,v,57.4,44.4,3.6,2.4)      # eyeball/lid
        h=h+5.5*G(u,v,59,36.8,8,2.6,-.12)         # brow
        h=h+4*G(u,v,49,54,8,5,.35)                # cheekbone
        h=h-5.5*G(u,v,49,67,6,8,.2)               # hollow cheek
        h=h+3.5*G(u,v,65.2,59.6,2.8,2.4)          # nostril wing
        h=h-3*G(u,v,61,61.5,1.6,5,.5)             # nasolabial
        h=h+2.5*G(u,v,63,67,3.5,2)+2.5*G(u,v,62.5,73,3.5,2)
        h=h+4*G(u,v,60,84,6,4)+3.2*G(u,v,40,79,12,4,.3)
        return h*s*q
    gr=[]
    if lod>.4:
        gr=[(TH(smooth(p,6,False)),w*s,d*s*q) for p,w,d in (([(58,69.8),(62,69.4),(66.5,70)],1.0,3.2),([(52.6,44.0),(56,41.6),(61.4,42.8)],1.0,3.4),([(53.6,45.6),(57.5,47.2),(61.4,46)],.8,2.6),([(59.3,43),(58.7,44.6),(59.3,46.2)],1.1,2.6),([(64,61.4),(66.5,61.6)],1.1,2.5))]
    R.part(TH(smooth(HEAD,7)),z+12*s*q,24*s*q,27*s,mat,par=par,sculpt=face,grooves=gr,tex=.25)
    # ear
    R.part(TH(smooth([(29,42),(36,41),(38.5,47),(35.5,54),(32,60),(28.5,56),(27,48)],6)),z+35*s*q,5*s*q,3*s,mat,par=par,grooves=[(TH(smooth([(30.5,54),(31,46),(35,45),(35,50),(32,54)],6,False)),1.1*s,3.2*s*q)] if lod>.4 else [])
    # chin strap
    if lod>.4:
        st=smooth([(42,33),(44.5,50),(50,70),(57.5,89.5)],8,False); 
        R.part(np.concatenate([TH(st-[1.3,0]),TH(st+[1.3,0])[::-1]]),z+36.5*s*q,2.2*s*q,1.1*s,mat,par=par)
    # helmet: dome, then the wide brim
    dome=[(0,31),(1,18),(9,5),(24,-3),(40,-3),(54,4),(63,16),(66,30),(34,35)]
    R.part(TH(smooth(dome,7)),z+20*s*q,34*s*q,33*s,mat,par=par,tex=.7)
    brim=[(-17,37.5),(-8,31.5),(6,27.5),(34,26),(60,27),(76,30),(85,34.5),(78,37.5),(58,36.2),(34,36.6),(8,38.5),(-8,40.5)]
    R.part(TH(smooth(brim,7)),z+48*s*q,9*s*q,5*s,mat,par=par,tex=.6,grooves=[(TH(smooth([(-12,36.8),(8,33),(34,32),(60,32.6),(80,35)],6,False)),1.0*s,2.4*s*q)] if lod>.4 else [])

def rifle(R,x,y,s,rot,z=10,par=1.0):
    T=lambda P:xf(P,x,y,s,rot)
    R.part(T([(-3,60),(3,60),(2.6,-120),(-2.6,-120)]),z,5*s,3*s,par=par)
    R.part(T([(-1.6,-118),(1.6,-118),(1.5,-150),(0,-172),(-1.5,-150)]),z+1.5*s,4*s,1.5*s,par=par)
    R.part(T(smooth([(-4.4,60),(4.6,60),(5,-30),(3.6,-70),(-3.6,-70)],4)),z+2*s,6*s,4*s,par=par)

def tree(R,x,y,h,w,seed,z=6,par=1.0,depth=26):
    r=np.random.default_rng(seed); n=7; ys=np.linspace(0,1,n); lean=r.uniform(-.07,.07)
    cx=x+lean*h*ys+np.cumsum(r.normal(0,w*.10,n)); wd=w*(1-.5*ys)*.5
    L=np.stack([cx-wd*(1+r.uniform(-.1,.2,n)),y-ys*h],1); Rr=np.stack([cx+wd*(1+r.uniform(-.1,.2,n)),y-ys*h],1)
    top=[(cx[-1]-wd[-1]*.9,y-h*1.03),(cx[-1]-wd[-1]*.5,y-h*1.13),(cx[-1]-wd[-1]*.1,y-h*1.02),(cx[-1]+wd[-1]*.35,y-h*1.2),(cx[-1]+wd[-1]*.7,y-h*1.0)]
    P=np.concatenate([smooth(L,5,False),top,smooth(Rr[::-1],5,False)])
    gr=[]
    for k in (-.45,0.05,.5):
        gr.append((np.stack([cx+k*wd*1.2,y-ys*h],1),w*.05,w*.13))
    R.part(P,z,depth,w*.5,par=par,grooves=gr,tex=1.2)
    for k in range(2):
        t=r.uniform(.45,.85); sd=r.choice([-1,1]); bx=np.interp(t,ys,cx); by=y-t*h; l=w*r.uniform(1.1,2.0); a=-math.pi/2+sd*r.uniform(.6,1.0); b=w*.16
        d=np.array([math.cos(a),math.sin(a)]); nn=np.array([-d[1],d[0]]); o=np.array([bx,by])
        R.part(np.array([o-nn*b,o+d*l*.6-nn*b*.8,o+d*l*1.05,o+d*l*.7+nn*b*.7,o+nn*b]),z+4,depth*.7,b,par=par,tex=1)

def ridge(R,ys,z,h,r,par=1.0,seed=0,x0=-600,x1=1700,amp=30,bot=2700,tex=1.6,chis=True):
    """a carved hill line: ys = control heights spread across x0..x1"""
    xs=np.linspace(x0,x1,len(ys)); P=smooth(np.stack([xs,ys],1),14,False); g=np.random.default_rng(seed)
    P=P+np.stack([np.zeros(len(P)),np.convolve(g.normal(0,amp,len(P)+4),np.ones(5)/5,'valid')*.5],1)
    gr=[]
    if chis:
        for k in range(1,7): gr.append((P+[0,k*46+k*k*7+g.uniform(-6,6)],7,5.5/(1+.12*k)))
    R.part(np.concatenate([P,[(x1,bot),(x0,bot)]]),z,h,r,par=par,tex=tex,grooves=gr)

# ---------------------------------------------------------------- the pigeon
class Pigeon:
    """wings are built in 3D (x forward, y up, z toward us) and projected, so a wing beat is a real rotation"""
    def __init__(s,x,y,size,yaw=.5,pitch=0.,tilt=.35,roll=0.,z=70,hscale=.16): s.__dict__.update(locals())
    def pr(s,P):
        P=np.asarray(P,float); x,y,z=P[...,0],P[...,1],P[...,2]
        c,q=math.cos(s.roll),math.sin(s.roll); y,z=c*y-q*z,q*y+c*z
        c,q=math.cos(s.pitch),math.sin(s.pitch); x,y=c*x-q*y,q*x+c*y
        c,q=math.cos(s.yaw),math.sin(s.yaw); x,z=c*x+q*z,-q*x+c*z
        c,q=math.cos(s.tilt),math.sin(s.tilt); y,z=c*y-q*z,q*y+c*z
        return np.stack([s.x+x*s.size,s.y-y*s.size],-1), z*s.size
    def feather(s,R,o,d,n,L,w,z0,rise,mat=GOLD):
        """o root, d direction, n side vector (3D), a lens shape with a central shaft"""
        t=np.array([0,.12,.35,.65,.86,.96,1.0]); wd=np.array([.35,.6,.9,1.0,.92,.66,0.])*w*.5
        A=o+d*(t*L)[:,None]+n*wd[:,None]; B=o+d*(t*L)[:,None]-n*wd[:,None]
        Q,z=s.pr(np.concatenate([A,B[::-1][1:]])); sh,_=s.pr(np.stack([o,o+d*L*.96])); 
        area=abs(np.sum(Q[:,0]*np.roll(Q[:,1],-1)-Q[:,1]*np.roll(Q[:,0],-1)))/2; wpx=max(area/(max(np.linalg.norm(sh[1]-sh[0]),1)),2)
        k=s.size; zz=s.z+z0*k+z.mean()*s.hscale
        g=[(sh,.012*k,.016*k)]
        if wpx>12:
            for u in (.3,.45,.6,.75):
                for sg in (1,-1):
                    e,_=s.pr(np.stack([o+d*L*u,o+d*L*(u+.12)+n*sg*w*.42])); g.append((e,.005*k,.0035*k))
        R.part(smooth(Q,3),zz,rise*k,max(wpx*.42,2),mat,'round',grooves=g)
    def wing(s,R,side,flap,spread=1.0,mat=GOLD):
        """flap: angle above horizontal (rad); side +1 near, -1 far; spread 0 folded .. 1 open"""
        root=np.array([.16,.12,.10*side]); a1=flap; a2=flap*.55-.25*(1-abs(flap)) if flap>0 else flap*1.05
        def sd(a): return np.array([0,math.sin(a),math.cos(a)*side])
        fw=np.array([1.,0,0]); d1,d2=sd(a1),sd(a2); l1=.30*spread; l2=.34*spread
        el=root+d1*l1-fw*.05; wr=el+d2*l2+fw*.10*spread
        n2=fw
        far=0 if side>0 else -.10
        # primaries fan from the wrist
        for i in range(9,-1,-1):
            t=i/9; ang=(.12+1.30*(1-t))*(1.0 if spread>.6 else 1.25); d=d2*math.cos(ang)-fw*math.sin(ang); nn=d2*math.sin(ang)+fw*math.cos(ang)
            L=(.52+.30*math.sin(t*math.pi*.62+.3))*(.55+.45*spread); s.feather(R,wr-fw*.02,d,nn,L,.150,far+.02+.0055*(9-i),.028,mat)
        # secondaries along the arm
        for i in range(9):
            t=i/8; p=(wr+(el-wr)*t*1.7) if t<.58 else el+(root-el)*((t-.58)/.42); dn=d2 if t<.58 else d1
            ang=1.38+.16*t; d=dn*math.cos(ang)-fw*math.sin(ang); nn=dn*math.sin(ang)+fw*math.cos(ang)
            s.feather(R,p,d,nn,.47-.05*t,.155,far+.082+.005*i,.028,mat)
        # two rows of coverts
        for row,(L,w0,back,zz) in enumerate(((.27,.13,.0,.135),(.15,.11,-.02,.175))):
            m=11
            for i in range(m):
                t=i/(m-1); p=(wr+(el-wr)*t*2) if t<.5 else el+(root-el)*((t-.5)*2); dn=d2 if t<.5 else d1
                ang=.95+.5*t; d=dn*math.cos(ang)-fw*math.sin(ang); nn=dn*math.sin(ang)+fw*math.cos(ang)
                s.feather(R,p+fw*.02,d,nn,L,w0,far+zz+.003*i,.026,mat)
        # leading edge, muscle
        for a,b,r0,r1 in ((root,el,.07,.05),(el,wr,.055,.035)):
            Q,z=s.pr(np.stack([a,b])); v=Q[1]-Q[0]; l=np.linalg.norm(v)+1e-6; nn=np.array([-v[1],v[0]])/l*s.size
            P=np.array([Q[0]-v/l*r0*s.size,Q[0]+nn*r0,(Q[0]+Q[1])/2+nn*(r0+r1)*.55,Q[1]+nn*r1,Q[1]+v/l*r1*s.size,Q[1]-nn*r1,(Q[0]+Q[1])/2-nn*(r0+r1)*.55,Q[0]-nn*r0])
            R.part(smooth(P,5),s.z+(far+.17)*s.size+z.mean()*s.hscale,.05*s.size,.06*s.size,mat)
    def body(s,R,mat=GOLD,tail=1.0,head=0.0,leg=True):
        k=s.size; ax=lambda x,y,z=0:(x,y,z)
        for i in range(7):    # tail fan
            a=(i-3)*.13*tail; d=np.array([-math.cos(a),math.sin(a)*.8-.05,math.sin(a)*.6]); n=np.array([math.sin(a)*.8,math.cos(a),0])
            s.feather(R,np.array([-.40,0,0]),d,n,.44,.12,.01+.004*(3-abs(i-3)),.03,mat)
        prof=[(.42,.10),(.36,.20),(.20,.235),(.0,.20),(-.24,.11),(-.46,.035),(-.62,.01),(-.60,-.04),(-.42,-.08),(-.18,-.165),(.06,-.20),(.26,-.16),(.40,-.05)]
        Q,z=s.pr([ax(a,b) for a,b in prof])
        R.part(smooth(Q,8),s.z,.21*k,.20*k,mat)
        ch,sh=math.cos(head),math.sin(head)
        def hd(P): return [ (.36+(a-.36)*ch-(b-.12)*sh, .12+(a-.36)*sh+(b-.12)*ch,0) for a,b in P]
        Q,_=s.pr(hd([(.22,.20),(.34,.25),(.44,.315),(.53,.335),(.605,.305),(.635,.25),(.615,.195),(.56,.155),(.50,.09),(.44,.0),(.34,-.07),(.22,-.02)]))
        # breast feathers: small overlapping scales as grooves
        gr=[]
        for i in range(4):
            for j in range(4):
                c0=np.array([.24+.055*j+.012*i,.10-.062*i+.03*j]); arc=[(c0[0]+.024*math.cos(t),c0[1]+.026*math.sin(t)) for t in np.linspace(-2.7,-.4,6)]
                gr.append((s.pr(hd(arc))[0],.007*k,.010*k))
        R.part(smooth(Q,8),s.z+.05*k,.17*k,.13*k,mat,grooves=gr)
        Q,_=s.pr(hd([(.618,.272),(.66,.262),(.715,.228),(.722,.208),(.69,.212),(.655,.212),(.618,.215)])); R.part(smooth(Q,5),s.z+.12*k,.05*k,.028*k,mat,grooves=[(s.pr(hd([(.625,.236),(.70,.222)]))[0],.006*k,.014*k)])
        Q,_=s.pr(hd([(.615,.285),(.645,.285),(.655,.262),(.62,.256)])); R.part(smooth(Q,5),s.z+.15*k,.035*k,.016*k,mat)  # cere
        e=[(.562+.022*math.cos(t),.262+.022*math.sin(t)) for t in np.linspace(0,2*math.pi,12,endpoint=False)]
        Q,_=s.pr(hd(e)); R.part(Q,s.z+.20*k,.022*k,.02*k,mat)
        o=[(.562+.034*math.cos(t),.262+.032*math.sin(t)) for t in np.linspace(0,2*math.pi,18)]; Q,_=s.pr(hd(o)); R.groove(Q,.010*k,.03*k)
    def draw(s,R,flap,spread=1.0,flap2=None,tail=1.0,head=0.0,mat=GOLD):
        s.wing(R,-1,flap if flap2 is None else flap2,spread,mat); s.body(R,mat,tail,head); s.wing(R,1,flap,spread,mat)

    def folded(s,R,mat=GOLD):
        """wing closed along the back"""
        for row,(n,x0,x1,y0,y1,L,w,z0) in enumerate(((6,-.16,-.02,.10,-.06,.50,.12,.17),(7,.0,.10,.13,-.07,.34,.11,.20),(7,.13,.20,.14,-.06,.22,.095,.225),(6,.24,.27,.12,-.04,.14,.08,.245))):
            for i in range(n):
                t=i/(n-1); o=np.array([x0+(x1-x0)*t*.6,y0+(y1-y0)*t,.0]); a=.10-.16*t
                s.feather(R,o,np.array([-math.cos(a),-math.sin(a)-.02,0]),np.array([-math.sin(a),math.cos(a),0]),L*(1-.25*t),w,z0-.004*i,.03,mat)

def rays(R,x,y,r0,r1,n,grow,z=3,h=16,seed=0,jit=.0,a0=0,a1=2*math.pi,par=1.0,rot=0):
    """carved sunburst; grow 0..1"""
    g=np.random.default_rng(seed)
    for i in range(n):
        a=a0+(a1-a0)*(i+.5)/n+g.normal(0,jit)+rot; w=(a1-a0)/n*.33; l=r0+(r1*(1 if i%2 else .72)*(1+g.normal(0,jit*2))-r0)*grow
        if l<=r0+4: continue
        c,sn=math.cos(a),math.sin(a); u=np.array([c,sn]); v=np.array([-sn,c]); o=np.array([x,y])
        R.part(np.array([o+u*r0-v*r0*w,o+u*l-v*l*w*.9,o+u*(l*1.05),o+u*l+v*l*w*.9,o+u*r0+v*r0*w]),z,h*min(1,grow*3),14+l*w*.5,par=par,tex=.5)

def hand(R,x,y,s,z,flip=False,open=0.0):
    """a cupped hand under a bird: sleeve, palm, four fingers wrapping up, thumb behind"""
    T=lambda P:xf(P,x,y,s,0,flip)
    R.part(T(smooth([(-150,70),(-104,38),(-78,60),(-52,112),(-90,190),(-150,320),(-230,520),(-420,520),(-300,300),(-210,150)],7)),z-8,46*s,46*s,tex=.6,grooves=[(T(smooth([(-112,38),(-92,70),(-104,122)],6,False)),4*s,9*s),(T(smooth([(-190,150),(-150,180),(-105,190)],6,False)),4*s,6*s)])
    R.part(T(smooth([(-92,48),(-40,40),(30,44),(82,40),(98,62),(70,96),(10,112),(-50,110),(-92,98)],7)),z,44*s,40*s)
    for i in range(4):
        bx=-34+i*36; h=[74,86,84,66][i]*(1-.55*open); ln=[-6,-2,3,9][i]+[8,20,36,56][i]*open
        a=np.array([bx,74.]); b=np.array([bx+ln*.4+4,74-h*.55]); c=np.array([bx+ln-6,74-h])
        for p,q,w0,w1,zz in ((a,b,19,17,22),(b,c,17,14.5,25)):
            d=(q-p)/np.linalg.norm(q-p); n=np.array([-d[1],d[0]])
            P=[p-d*w0*.8,p+n*w0,(p+q)/2+n*(w0+w1)*.47,q+n*w1,q+d*w1*.9,q-n*w1,(p+q)/2-n*(w0+w1)*.47,p-n*w0]
            R.part(T(smooth(P,6)),z+zz*s,34*s,16*s,grooves=[(T(np.array([p-n*w0*.6,p+n*w0*.6])),2.5*s,3*s)])
        nl=[c+[-7,2],c+[-6,-10],c+[1,-13],c+[8,-9],c+[8,3]]; R.part(T(smooth(nl,5)),z+56*s,5*s,3*s)
