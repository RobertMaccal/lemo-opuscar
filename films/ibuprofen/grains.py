"""the tablet coming apart: a pack of crumbs that is the tablet, then a cloud, then nothing but a glow. Positions are a function of film time only."""
import numpy as np
from kit import s01,nz,cv
import pill as PL
def ico(k):
    import bpy,bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=k,radius=1.); V=np.array([q.co for q in b.verts]); F=np.array([[q.index for q in f.verts] for f in b.faces]); b.free(); return V,F
def cloudmesh(bpy,name,V,F,n,mat,cols=None):
    m=bpy.data.meshes.new(name); nv=len(V)*n; ff=(F[None]+np.arange(n)[:,None,None]*len(V)).reshape(-1); m.vertices.add(nv); m.loops.add(len(ff)); m.loops.foreach_set('vertex_index',ff.astype('i4')); m.polygons.add(len(ff)//3); m.polygons.foreach_set('loop_start',np.arange(0,len(ff),3,dtype='i4')); m.vertices.foreach_set('co',np.zeros(nv*3,'f4')); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.ones(len(ff)//3,bool)); m.materials.append(mat)
    if cols is not None: m.color_attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.repeat(cols,len(V),0),np.ones(nv)].astype('f4').ravel())
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def setv(o,X): o.data.vertices.foreach_set('co',X.astype('f4').ravel()); o.data.update()
class Pack:
    """crumbs that fill the tablet's own shape"""
    def __init__(s,n=2600,seed=5,med=-3.15,lo=.016,hi=.115,sg=.42):
        r=np.random.default_rng(seed); L,W,H=PL.L*.97,PL.W*.97,PL.H*.95; P=[]; R=[]
        rad=np.sort(np.exp(r.normal(med,sg,n)).clip(lo,hi))[::-1]
        from scipy.spatial import cKDTree
        c=r.uniform(-1,1,(400000,3))*[L,W,H]; k=(np.abs(c[:,0]/L)**2.35+np.abs(c[:,1]/W)**2.35)**(1/2.35); c=c[(k<1)&(np.abs(c[:,2])<H-.11*k**2.4)]; k=(np.abs(c[:,0]/L)**2.35+np.abs(c[:,1]/W)**2.35)**(1/2.35)
        dep=np.minimum((1-k)*W,H-.11*k**2.4-np.abs(c[:,2])); used=np.zeros(len(c),bool); T=cKDTree(c)
        for q in rad:                                 # big ones first, each keeps its neighbours off
            i=np.flatnonzero(~used&(dep>q*.55))
            if not len(i): i=np.flatnonzero(dep>q*.4)
            j=i[r.integers(len(i))]; P.append(c[j]); R.append(q); used[T.query_ball_point(c[j],q*1.05)]=True
        s.P=np.array(P); s.R=np.array(R); s.n=n; s.k=r.random(n); s.v=nz(s.P/[L,W,H]+r.normal(0,.35,(n,3)))*r.uniform(.4,1.,(n,1)); s.w=r.normal(0,1,(n,6)); s.spin=nz(r.normal(size=(n,3))); s.ds=r.normal(0,1,n); s.lat=r.normal(0,1,(n,2)); s.lat*=np.minimum(1,1.9/np.linalg.norm(s.lat,axis=1))[:,None]; s.r=r
        s.sh=1+.0*s.k
    def shapes(s,V,rough=.32):
        r=np.random.default_rng(3); U=np.empty((s.n,len(V),3)); 
        for i in range(s.n):
            a=nz(r.normal(size=(9,3))); d=r.uniform(.50,.95,9); q=V@a.T; k=np.min(np.where(q>.05,d/np.maximum(q,.05),9),1); k=np.minimum(k,1.15); w=r.normal(size=(4,3)); g=np.sin(V@w.T*2.4+r.uniform(0,6.28,4)).sum(1)/2; U[i]=V*(k*(1+rough*.35*g))[:,None]*r.uniform(.72,1.30,3)*1.15
        s.U=U
    def turn(s,a):                                    # Rodrigues, one angle per crumb
        k=s.spin; c,q=np.cos(a),np.sin(a); K=np.zeros((s.n,3,3)); K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-k[:,2],k[:,1],k[:,2],-k[:,0],-k[:,1],k[:,0]; return np.eye(3)[None]+q[:,None,None]*K+(1-c)[:,None,None]*(K@K)

import track as K,gut
lr=lambda p:gut.CB[0][np.argmin(((gut.CB[0][None,::3,:3]-p[:,None])**2).sum(2),1)*3,3]
E1=nz(np.cross(K.TAN,[.1,.2,1.])); E2=np.cross(K.TAN,E1)
def cloud(x,A,Rn,scn,Cn,Pn,dust=False):
    """crumb centres at film time x; Rn tablet rotation, scn place on the line, Cn lens, Pn tablet centre"""
    sw=1+.20*float(s01(32.8,34.1,x)); X=(A.P*sw)@Rn.T; dv=A.v@Rn.T; dep=1-np.linalg.norm(A.P/[PL.L,PL.W,PL.H],axis=1).clip(0,1); t0=(31.5+2.6*A.k if dust else 34.0+1.35*np.clip(.75*dep*1.6+.5*A.k-.1,0,1.2)); u=np.maximum(x-t0,0); g=.62*(1-np.exp(-u/1.6))+.045*u
    X=X+dv*g[:,None]*(1.15 if dust else 1.)+.035*np.sqrt(np.minimum(u,4))[:,None]*np.sin(A.w[:,:3]*3+u[:,None]*(.6+.3*A.w[:,3:]))
    ss=float(cv(x,[(34,0),(35.6,.05),(37.5,.32),(40,1.0),(41.5,1.4),(43.2,1.5),(46.5,1.9)])); la=float(cv(x,[(34,0),(35.6,.04),(37.5,.22),(40,.42),(43,.36),(44.5,.55),(46.5,.65)])); keep=1-.75*float(s01(37.,42.6,x)); X*=keep; sg=scn+(A.ds.clip(-1.,2.6)*.62+.18)*ss; c_=K.at(sg); X=X+A.lat[:,:1]*la*np.stack([np.interp(sg,K.G,E1[:,i]) for i in range(3)],1)+A.lat[:,1:]*la*np.stack([np.interp(sg,K.G,E2[:,i]) for i in range(3)],1)
    if x>38: q=np.linalg.norm(X,axis=1); lim=.80*lr(c_); lim=np.minimum(lim,np.sqrt(.46**2+(.75*(sg-K.sT(28.0)))**2)); m=float(s01(38,40,x)); X*=(1-m+m*lim*np.tanh(q/lim)/np.maximum(q,1e-6))[:,None]
    X=X+c_+(Pn-K.at(scn))*(1-float(s01(36,40,x))); d_=X-Cn; q=np.linalg.norm(d_,axis=1); return X+d_/np.maximum(q,1e-6)[:,None]*np.maximum(.42-q,0)[:,None],u
