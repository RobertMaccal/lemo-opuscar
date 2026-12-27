"""The hand: CC0 base (Blender human base meshes) -> subdivided, rigged by joints, sculpted nails, folds, creases, veins -> work/hand.npz
Units cm, rest frame of the base: fingers down -z, back of the hand towards -y, thumb at +x (right hand)."""
import numpy as np,sys
FING=dict(thumb=(23,22,21),index=(19,16,3),middle=(18,15,4),ring=(17,14,5),pinky=(13,12,11)); NAMES=list(FING)
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def s01(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def n3(p,f,seed=0,k=8):
    r=np.random.default_rng(seed); o=0
    for _ in range(k): a=r.normal(size=3); a/=np.linalg.norm(a); o=o+np.sin(p@a*f*r.uniform(.6,1.6)*2.2+r.uniform(0,6.28))
    return o/np.sqrt(k/2)*.72
def base():
    D=np.load('work/hand0.npz'); v0=D['v0'].astype(float)*100; n0=D['n0']; l0=D['l0']; fs=D['fs']; st=np.r_[0,np.cumsum(n0)[:-1]]; F0=[l0[s:s+n] for s,n in zip(st,n0)]; v1=D['v1'].astype(float)*100; F1=D['l1'].reshape(-1,4); fs1=np.repeat(fs,np.where(n0==4,4,n0)); return v0,F0,fs,v1,F1,fs1
def rig(v0,F0,fs):
    vs=lambda k:set(np.concatenate([F0[i] for i in np.flatnonzero(fs==k)]).tolist()); fc=lambda k:np.array([v0[F0[i]].mean(0) for i in np.flatnonzero(fs==k)])
    def nrm(i): f=v0[F0[i]]; return nz(np.cross(f[2]-f[0],f[3]-f[1]))
    ni=np.flatnonzero(fs==10); nc=np.array([v0[F0[i]].mean(0) for i in ni]); nn=np.array([nrm(i) for i in ni]); R={}
    for n,(a,b,c) in FING.items():
        allp=set().union(*[vs(k) for k in np.unique(fs) if k not in(a,b,c,10)]); m=lambda x,y:v0[sorted(vs(x)&y)].mean(0)
        J0=m(a,allp); J1=m(b,vs(a)); J2=m(c,vs(b)); pts=v0[sorted(vs(c))]; d=nz(J2-J1); tip=J2+d*((pts-J2)@d).max(); near=np.linalg.norm(nc-pts.mean(0),axis=1).argsort()[:4]; N=nz(nn[near].mean(0)); C=nc[near].mean(0)
        if (C-pts.mean(0))@N<0: N=-N
        ax_t=nz(tip-J2); N=nz(N-(N@ax_t)*ax_t); J0=np.array([2.5,.75,-2.3]) if n=='thumb' else J0; R[n]=dict(J=np.array([J0,J1,J2,tip]),dors=N,nail=C)
    return R
def subdiv(v1,F1,att,lev):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); m=bpy.data.meshes.new('h'); m.from_pydata(v1.tolist(),[],F1.tolist()); o=bpy.data.objects.new('h',m); bpy.context.scene.collection.objects.link(o)
    for k,x in att.items(): a=m.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',x.astype('f4'))
    s=o.modifiers.new('s','SUBSURF'); s.levels=lev; s.render_levels=lev; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); v=np.empty(len(q.vertices)*3,'f4'); q.vertices.foreach_get('co',v); f=np.empty(len(q.loops),'i4'); q.loops.foreach_get('vertex_index',f); A={}
    for k in att: x=np.empty(len(q.vertices),'f4'); q.attributes[k].data.foreach_get('value',x); A[k]=x
    return v.reshape(-1,3).astype(float),f.reshape(-1,4),A
def normals(v,F):
    n=np.cross(v[F[:,2]]-v[F[:,0]],v[F[:,3]]-v[F[:,1]]); o=np.zeros_like(v)
    for i in range(4): 
        for c in range(3): o[:,c]+=np.bincount(F[:,i],n[:,c],len(v))
    return nz(o)
def frames(R):                                       # per finger, per bone: axis, dorsal, lateral
    for n,q in R.items():
        J=q['J']; T=nz(np.diff(J,axis=0)); q['T']=T; q['N']=nz(q['dors']-(T@q['dors'])[:,None]*T); q['X']=np.cross(T,q['N']); q['len']=np.r_[0,np.cumsum(np.linalg.norm(np.diff(J,axis=0),axis=1))]
        q['bis']=nz(np.stack([T[0],T[0]+T[1],T[1]+T[2]]))
    return R
def local(v,q):                                      # along (s), round (th, 0 = dorsal), distance from the bone
    J,T=q['J'],q['T']; best=np.full(len(v),1e9); s=np.zeros(len(v)); w=np.zeros((len(v),3)); L=np.diff(q['len'])
    for k in range(3):
        u=(v-J[k])@T[k]; uc=np.clip(u,-9 if k==0 else 0,L[k]+(2 if k==2 else 0)); d=v-J[k]-uc[:,None]*T[k]; r=np.linalg.norm(d,axis=1); b=r<best; best[b]=r[b]; s[b]=q['len'][k]+uc[b]; w[b]=np.stack([d[b]@q['X'][k],d[b]@q['N'][k],r[b]],1)
    return s,np.arctan2(w[:,0],w[:,1]),best
NW=dict(thumb=(.66,.60),index=(.52,.51),middle=(.54,.53),ring=(.50,.50),pinky=(.41,.42))   # half width, half length of the nail
def nailframe(q,n): T=q['T'][2]; N=q['N'][2]; return np.stack([np.cross(T,N),T,N])                 # rows: across, to the tip, up
def outline(x,y,w,l):                                # signed distance-ish to the nail's edge; the cuticle end rounder than the free edge
    p=np.where(y<0,2.5,3.6); q=(np.abs(x/w)**p+np.abs(y/l)**p)**(1/p); return (q-1)*np.minimum(w,l)
def build(lev=4):
    v0,F0,fs,v1,F1,fs1=base(); R=frames(rig(v0,F0,fs)); att={}
    owner=np.array([next((i for i,n in enumerate(NAMES) if k in FING[n]),-1) for k in fs1])
    C1=v1[F1].mean(1)
    for j in np.flatnonzero(fs1==10): owner[j]=int(np.argmin([np.linalg.norm(C1[j]-R[n]['nail']) for n in NAMES]))
    for i,n in enumerate(NAMES):
        w=np.zeros(len(v1)); c=np.zeros(len(v1)); hit=(owner==i).astype(float)
        for k in range(4): w+=np.bincount(F1[:,k],hit,len(v1)); c+=np.bincount(F1[:,k],minlength=len(v1))
        att['m_'+n]=w/c
    v,F,A=subdiv(v1,F1,att,lev); nr=normals(v,F); print('fine',len(v),len(F)); W=np.zeros((len(v),16)); W[:,0]=1    # bone 0 = palm
    h=np.zeros(len(v)); col=np.tile([.640,.400,.300],(len(v),1)); fp=np.zeros((len(v),3)); pad=np.zeros(len(v)); dor=np.zeros(len(v)); Vn=v.copy(); wet=np.zeros(len(v)); tipm=np.zeros(len(v)); NP={}
    mixc=lambda k,c: col.__setitem__(slice(None),col+(np.array(c)-col)*np.clip(k,0,1)[:,None])
    big=n3(v,.7,1); mid=n3(v,2.2,2); fine=n3(v,7,3)
    col*=(1+.07*big+.05*mid)[:,None]; mixc(.14*s01(.2,1.4,n3(v,1.1,9)),(.66,.32,.25))
    back=s01(-.1,.55,-nr[:,1]); mixc(.35*(1-back),(.70,.40,.31))
    vein=np.exp(-(n3(v*[1,1,.38],.62,21)/.10)**2)*back*s01(-12.5,-10.8,v[:,2])*s01(3,-4,v[:,2]); h+=.060*vein; mixc(.42*vein,(.40,.33,.33))
    for i,n in enumerate(NAMES):
        q=R[n]; m=np.clip(A['m_'+n],0,1); s,th,r=local(v,q); L=q['len']; st=[]
        for k in range(3): st.append(s01(-.62,.62,(v-q['J'][k])@q['bis'][k])*(m if k==0 else s01(.35,.9,m)) )
        if n=='thumb':                               # the ball of the thumb moves with it: broad, soft hinge at the wrist end
            t0=q['T'][0]; u=(v-q['J'][0])@t0; dl=np.linalg.norm(v-q['J'][0]-u[:,None]*t0,axis=1); then=s01(-1.0,3.0,u)*s01(3.0,1.2,dl-.25*np.clip(u,0,3)); oth=np.clip(sum(A['m_'+k] for k in NAMES if k!='thumb'),0,1); st[0]=np.maximum(st[0]*s01(-.5,2.,u),then*(1-oth)); st[1]=np.minimum(st[1],s01(.2,.8,m)); st[2]=np.minimum(st[2],st[1])
        st.append(np.zeros(len(v)))
        for k in range(3): W[:,1+3*i+k]=st[k]-np.minimum(st[k+1],st[k])
        W[:,0]-=st[0]
        g=s01(.5,.95,m); d=s01(1.35,.75,np.abs(th))*g; p=s01(1.55,2.35,np.abs(th))*g; wav=.05*n3(v,2.0,30+i)+.02*n3(v,6,40+i)
        for k,(am,wd) in ((1,(.030,.50)),(2,(.020,.30))):
            u=s-L[k]+.10*(th/1.2)**2*np.sign(s-L[k]); e=np.exp(-(u/wd)**2)*d; h+=am*e*(.30-1.25*np.exp(-(np.sin(np.pi*(u+wav)/(.215 if k==1 else .17))/.42)**2)+.35*n3(v,5,50+i)); h+=.035*e*(k==1); mixc(.45*e,(.60,.27,.20)); mixc(.30*e*np.exp(-(np.sin(np.pi*(u+wav)/(.215 if k==1 else .17))/.30)**2),(.42,.18,.13))
        for k,off in((1,-.09),(1,.10),(2,0.)):
            e=np.exp(-((s-L[k]-off+wav*.8+.05*np.cos(th*2))/.040)**2)*s01(1.15,1.75,np.abs(th))*g; h-=.050*e; mixc(.35*e,(.50,.20,.15))
        h+=.03*p*np.exp(-((s-(L[1]+L[2])/2)/.6)**2)
        tp=s01(L[2]-.1,L[2]+.8,s)*g; tipm=np.maximum(tipm,tp); mixc(.38*tp,(.72,.32,.255)); pad=np.maximum(pad,p*s01(L[2]-.3,L[2]+.2,s)); dor=np.maximum(dor,d)
        c0=q['J'][3]-.80*q['T'][2]-q['N'][2]*.55; loc=(v-c0)@np.stack([q['X'][2],q['T'][2],q['N'][2]]).T; fp[g>.5]=loc[g>.5]
        # nail: a curved plate, the skin tucked under it and swollen round it
        B=nailframe(q,n); w,l=NW[n]; ctr=q['J'][3]-q['T'][2]*(l+.045); X=(v-ctr)@B.T; top=(X[:,2]>-.05)&(np.abs(X[:,0])<w*1.1)&(np.abs(X[:,1])<l*1.05)&(m>.5); a=X[top]; Q=lambda x,y:np.stack([np.ones_like(x),x*x,y,y*y],1); k_,*_=np.linalg.lstsq(Q(a[:,0]*0+a[:,0],a[:,1]),a[:,2],rcond=None); k_[1]=min(k_[1],-.30/w); k_[3]=np.clip(k_[3],-.34,-.20)*(.55/l); k_[2]=np.clip(k_[2],-.16,-.04)
        plate=lambda x,y:(Q(x,y)@k_)-.10*np.abs(x/w)**5; o=outline(X[:,0],X[:,1],w,l); sel=(m>.4)&(X[:,2]>-.75)&(o<.55); free=s01(l*.60,l*.95,X[:,1]); pz=plate(np.clip(X[:,0],-w*1.02,w*1.02),np.clip(X[:,1],-l*1.02,l*1.0))
        under=pz-.045-.16*free; fold=pz+(.050+.022*(X[:,1]<-l*.3))*np.exp(-((o-.075)/.085)**2)*(1-free)-.55*np.maximum(o-.10,0)**1.15
        # known: the bed under the plate, the swollen fold round three sides, the untouched finger further out; everything between is stretched smoothly (Laplace)
        reg=np.flatnonzero((m>.3)&(o<1.0)&(X[:,2]>-1.1)); O=o[reg]; Y=X[reg,1]; z0=X[reg,2]; dep=pz[reg]-z0; yy=Y/l; dz=np.zeros(len(reg)); fix=(O>.62)|(dep>.56); bed=(O<-.005)&(yy<.62)&(dep<.17); fd=(O>.045)&(O<.115)&(yy<.30)&(dep<.22); tk=(O<.02)&(yy>=.62)&(dep<.20)
        fade=s01(.30,-.35,yy); fh=(.018+.030*fade+.018*s01(-.55,-.9,yy)); dz[bed]=(pz[reg]-.045-z0)[bed]; dz[fd]=(pz[reg]+fh-z0)[fd]; dz[tk]=np.minimum(pz[reg]-.045-.05*s01(.62,.95,yy)-z0,0)[tk]; known=fix|bed|fd|tk
        from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import spsolve
        ix=np.full(len(v),-1); ix[reg]=np.arange(len(reg)); E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=ix[E]; E=E[(E>=0).all(1)]; G=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(reg),)*2).tocsr(); G.data[:]=1; Lp=diags(np.asarray(G.sum(1)).ravel())-G; u_=np.flatnonzero(~known); k2=np.flatnonzero(known); dz[u_]=spsolve(Lp[u_][:,u_].tocsc(),-Lp[u_][:,k2]@dz[k2]); W1=diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G; ms=s01(-.01,.05,O)*(O<.6)+(O<0)*s01(.50,.62,yy); ms=np.clip(ms,0,1)*(~fix)
        for _ in range(90): dz+=(W1@dz-dz)*ms*(1-.75*np.exp(-((O-.06)/.05)**2)*(yy<.2))*.7
        Vn[reg]+=dz[:,None]*B[2]; hb=np.zeros(len(v)); hb[reg]=s01(.62,.2,O); h*=1-hb*.9; sel=np.zeros(len(v)); sel[reg]=s01(.40,.20,dep)
        free=s01(l*.35,l*.7,X[:,1])
        mixc(.55*sel*np.exp(-((o-.05)/.07)**2)*(1-free),(.74,.42,.35)); mixc(.5*sel*np.exp(-((o-.01)/.03)**2)*(1-free),(.52,.22,.17)); h+=sel*(1-free)*.010*np.exp(-((o-.12)/.10)**2)*n3(v,11,60+i)
        nr_,na=26,120; t_=np.arange(na)*2*np.pi/na; rr=np.r_[np.linspace(0,.985,nr_-3),1.0,1.004,.99]; ex=np.where(np.sin(t_)<0,2.5,3.6); rad=(np.abs(np.cos(t_))**ex+np.abs(np.sin(t_))**ex)**(-1/ex); x=np.outer(rr,rad*np.cos(t_))*w; y=np.outer(rr,rad*np.sin(t_))*l; y=y+np.where(y>0,.050*(y/l)**3,0); zz=plate(x.ravel(),y.ravel()).reshape(x.shape)+.006*np.sin(x*31+i)*0; zz[-2]-=.018; zz[-1]-=.042
        NP['np_v_'+n]=np.stack([x,y,zz],-1).reshape(-1,3)@B+ctr; NP['np_uv_'+n]=np.stack([x/w,y/l],-1).reshape(-1,2)
        ii=np.arange(nr_*na).reshape(nr_,na); NP['np_f']=np.stack([ii[:-1],ii[1:],np.roll(ii[1:],-1,1),np.roll(ii[:-1],-1,1)],-1).reshape(-1,4)
    fre=s01(1.25,1.75,n3(v,5.2,77))*back*(1-dor*.5); mixc(.35*fre,(.40,.20,.12))
    nr=normals(Vn,F); Vn+=nr*(h+.0035*fine)[:,None]; W=np.clip(W,0,1); W/=W.sum(1,keepdims=True)
    np.savez('work/hand.npz',v=Vn.astype('f4'),F=F.astype('i4'),W=W.astype('f4'),col=np.clip(col,.01,1).astype('f4'),fp=fp.astype('f4'),msk=np.stack([pad,dor,tipm],1).astype('f4'),**{k:x.astype('f4' if k!='np_f' else 'i4') for k,x in NP.items()},**{f'J_{n}':R[n]['J'] for n in NAMES},**{f'D_{n}':R[n]['dors'] for n in NAMES})
class Hand:
    """pose(angles) -> skin and nail vertices. angles[finger] = (mcp flex, mcp spread, pip flex, dip flex[, twist]) in degrees"""
    def __init__(s):
        D=np.load('work/hand.npz'); s.D=D; s.v=D['v'].astype('f4'); s.F=D['F']; s.W=D['W']; s.R=frames({n:dict(J=D[f'J_{n}'],dors=D[f'D_{n}']) for n in NAMES})
        s.use=[np.flatnonzero(s.W[:,k]>1e-4) for k in range(16)]
    @staticmethod
    def rot(ax,a): 
        a=np.radians(a); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
    def bones(s,A):
        M=[(np.eye(3),np.zeros(3))]
        for n in NAMES:
            q=s.R[n]; a=list(A.get(n,(0,0,0,0)))+[0]; Rk=np.eye(3); tk=np.zeros(3)
            for k,(fx,sp,tw) in enumerate(((a[0],a[1],a[4]),(a[2],0,0),(a[3],0,0))):
                L=s.rot(q['X'][k],fx)                # flex: tip moves away from the dorsal side
                if (L@q['T'][k])@q['N'][k]>0 and fx>0: L=s.rot(q['X'][k],-fx)
                elif (L@q['T'][k])@q['N'][k]<0 and fx<0: L=s.rot(q['X'][k],-fx)
                L=s.rot(q['N'][k],sp)@s.rot(q['T'][k],tw)@L; J=q['J'][k]; t2=J-L@J; Rk,tk=Rk@L,Rk@t2+tk; M.append((Rk,tk))
        return M
    def skin(s,M,v=None):
        v=s.v if v is None else v; o=np.zeros_like(v)
        for k,(R,t) in enumerate(M):
            i=s.use[k]
            if len(i): o[i]+=s.W[i,k,None]*(v[i]@R.T.astype('f4')+t.astype('f4'))
        return o
    def nail(s,M,n): R,t=M[1+3*NAMES.index(n)+2]; return s.D['np_v_'+n]@R.T+t
    def point(s,M,n,p,k=2): R,t=M[1+3*NAMES.index(n)+k]; return R@p+t
if __name__=='__main__': build(int(sys.argv[1]) if len(sys.argv)>1 else 4)
