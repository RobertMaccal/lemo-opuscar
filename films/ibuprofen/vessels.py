"""the body's blood vessels: main arteries by hand, everything finer grown from them by a balanced minimum spanning tree -> work/vessels.npz (metres, space of human.blend)"""
from kit import *; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d as gf
s=openb('human.blend'); o=bpy.data.objects['Body']; n=len(o.data.vertices); B=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',B); B=B.reshape(-1,3).astype(float); Nn=np.empty(n*3,'f4'); o.data.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3).astype(float)
inn=np.empty(n,'f4'); a=o.data.attributes.get('inner'); a and a.data.foreach_get('value',inn); ok=inn<.05; B,Nn=B[ok],Nn[ok]; tb=cKDTree(B); depth=lambda p:((B[tb.query(p)[1]]-p)*Nn[tb.query(p)[1]]).sum(1)
H=(.012,-.03,1.30); M=[[H,(.0,-.03,1.345),(-.004,-.005,1.352),(.008,.025,1.33),(.010,.035,1.25),(.006,.030,1.12),(.002,.022,1.02)]]
for q in(1,-1): M+=[[(0,-.02,1.35),(q*.018,-.02,1.385),(q*.032,-.018,1.44),(q*.040,-.030,1.50),(q*.045,-.03,1.56),(q*.05,-.02,1.62)],[(0,-.015,1.352),(q*.05,-.02,1.385),(q*.11,-.018,1.375),(q*.160,.0,1.33),(q*.205,.012,1.25),(q*.25,.012,1.165),(q*.285,-.002,1.09),(q*.32,-.018,1.0),(q*.355,-.05,.90),(q*.375,-.065,.855),(q*.398,-.09,.80)],[(q*.285,-.002,1.09),(q*.33,.005,1.0),(q*.375,-.04,.895),(q*.395,-.075,.84)],
 [(.002,.022,1.02),(q*.03,.02,.985),(q*.065,-.005,.94),(q*.085,-.045,.89),(q*.092,-.05,.80),(q*.095,-.035,.68),(q*.105,-.005,.57),(q*.118,.018,.48),(q*.130,.020,.41),(q*.145,.025,.28),(q*.165,.035,.14),(q*.180,.02,.06),(q*.205,-.04,.032),(q*.225,-.085,.022)],[(q*.118,.018,.48),(q*.125,.0,.43),(q*.150,-.005,.33),(q*.175,.015,.17),(q*.185,.0,.075)],[(q*.085,-.045,.89),(q*.115,-.01,.80),(q*.125,.0,.66),(q*.128,-.0,.56)]]
P=[];par=[];key={}
def node(p,pa):
    P.append(p); par.append(pa); return len(P)-1
for ln in M:                                        # resample the big ones
    c=np.array(ln,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; u=np.linspace(0,L[-1],max(3,int(L[-1]/.006))); c=PchipInterpolator(L,c)(u); 
    if not P: last=node(c[0],-1)
    else: last=int(np.argmin(np.linalg.norm(np.array(P)-c[0],axis=1)))
    for p in c[1:]: last=node(p,last)
nm=len(P); P=np.array(P)
for _ in range(12): q=tb.query(P)[1]; dp=((B[q]-P)*Nn[q]).sum(1); P-=Nn[q]*np.maximum(.0062-dp,0)[:,None]
P=[p for p in P]; print('main nodes',nm,'least depth',round(float(depth(np.array(P)).min()),4))
r=np.random.default_rng(4); w=np.ones(len(B)); w*=1+1.0*(B[:,2]>1.42)+1.2*(np.abs(B[:,0])>.33)+.8*(B[:,2]<.12)+1.4*np.exp(-((B[:,2]-.475)/.09)**2); i=r.choice(len(B),11000,p=w/w.sum()); d=np.where(r.random(11000)<.6,r.uniform(.0035,.012,11000),r.uniform(.012,.040,11000)); X=B[i]-Nn[i]*d[:,None]; X=X[depth(X)>.0032]
k=[]; tr_=cKDTree(X); gone=np.zeros(len(X),bool)       # thin out
for j in range(len(X)):
    if not gone[j]: k.append(j); gone[tr_.query_ball_point(X[j],.0082)]=True
X=X[k]; print('points',len(X))
P=np.array(P); par=list(par); plen=np.zeros(nm)
for j in range(1,nm): plen[j]=plen[par[j]]+np.linalg.norm(P[j]-P[par[j]])
bf=.32; best=np.full(len(X),np.inf); who=np.zeros(len(X),int)
for j in range(nm): c=np.linalg.norm(X-P[j],axis=1)+bf*plen[j]*.5; m=c<best; best[m]=c[m]; who[m]=j
PP=list(P); pl=list(plen); left=np.ones(len(X),bool)
for _ in range(len(X)):
    j=int(np.argmin(np.where(left,best,np.inf))); left[j]=False; pa=int(who[j]); PP.append(X[j]); par.append(pa); pl.append(pl[pa]+np.linalg.norm(X[j]-PP[pa])); q=len(PP)-1; c=np.linalg.norm(X-X[j],axis=1)+bf*pl[q]*.5; m=(c<best)&left; best[m]=c[m]; who[m]=q
P=np.array(PP); par=np.array(par); pl=np.array(pl); ch=[[] for _ in P]; [ch[p].append(j) for j,p in enumerate(par) if p>=0]
R3=np.zeros(len(P))
for j in np.argsort(-pl): R3[j]=max(R3[j],.00050**2.6); R3[par[j]]+=R3[j] if par[j]>=0 else 0
R=np.minimum(R3**(1/2.6)*.62,.0085); R=np.where(np.arange(len(P))<nm,np.maximum(R,.0016),R)
V=[];Fc=[];U=[];off=0; NS=7; th=np.arange(NS)*2*np.pi/NS; seen=0
starts=[(p,c) for p in range(len(P)) for c in ch[p] if p==0 or c!=max(ch[p],key=lambda z:R[z])]
for p,c in starts:
    line=[p,c]
    while ch[line[-1]]: line.append(max(ch[line[-1]],key=lambda z:R[z]))
    q=P[line]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; m=max(4,int(L[-1]/.0035)); u=np.linspace(0,L[-1],m); q2=PchipInterpolator(L,q)(u) if len(L)>2 else np.stack([np.interp(u,L,q[:,i]) for i in range(3)],1); e=np.minimum(1,np.minimum(u,L[-1]-u)/.006)[:,None]; q2=q2*(1-e)+gf(q2,1.6,axis=0,mode='nearest')*e; rad=np.interp(u,L,np.r_[R[c],R[line[1:]]]); rad[-1]*=.3; T=nz(np.gradient(q2,axis=0)); A=nz(np.cross(T,[.31,.87,.38])); E=np.cross(T,A)
    V.append((q2[:,None]+rad[:,None,None]*(A[:,None]*np.cos(th)[None,:,None]+E[:,None]*np.sin(th)[None,:,None])).reshape(-1,3)); i_,j_=np.meshgrid(np.arange(m-1),np.arange(NS),indexing='ij'); a=i_*NS+j_; b=i_*NS+(j_+1)%NS; Fc.append(np.stack([a.ravel(),b.ravel(),b.ravel()+NS,a.ravel()+NS],1)+off); U.append(np.repeat(np.c_[pl[p]+u,rad],NS,0)); off+=m*NS
V,Fc,U=np.concatenate(V),np.concatenate(Fc),np.concatenate(U); print('verts',len(V),'max path',pl.max(),'outside',int((depth(V[::7])<0).sum())); np.savez('work/vessels.npz',v=V,f=Fc,d=U[:,0],r=U[:,1])
