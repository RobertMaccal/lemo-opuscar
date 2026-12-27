"""the swallow, as extra shapes for the flesh: epiglottis folding back over the airway (3 stages), larynx lifting up and forward -> work/swallow.npz"""
import numpy as np,sys; sys.path.insert(0,'../gut-journey'); import model as M
from kit import s01
def lid(v):
    """fold at 0..1 -> displacement. The leaf is bent along its own centre line; tissue in front of it stretches along"""
    x,y,z=v.T.astype(float); Z0=-5.5; L=2.15; yc=lambda z_:7.35+.62*((z_+6.1)/2.75)+.16*((z_+6.1)/2.75)**2-.12
    e=M.epig(x,y,z); cur=.32*x**2; n=y-(yc(np.clip(z,-6.1,-3.3))+cur)
    w=s01(.42,.02,e)*s01(-5.9,-5.0,z); front=s01(-1.15,-.10,n)*(n<0)*s01(1.7,.7,np.abs(x))*s01(-3.2,-4.0,z)*s01(-6.2,-5.0,z)*.85; w=np.maximum(w,front)
    s=np.clip((z-Z0)/L,0,1.05); g=np.linspace(0,1.05,300); out={}
    for i,k in enumerate((.34,.67,1.)):
        base=np.arctan2(1.,.33); ang=base-np.radians(99)*k*s01(-.05,.55,g); st=1+.16*k; dy=np.cos(ang)*L*st; dz=np.sin(ang)*L*st; cy=np.r_[0,np.cumsum((dy[1:]+dy[:-1])/2)*(g[1]-g[0])]; cz=np.r_[0,np.cumsum((dz[1:]+dz[:-1])/2)*(g[1]-g[0])]
        A=np.interp(s,g,ang); Cy=yc(Z0)+np.interp(s,g,cy); Cz=Z0+np.interp(s,g,cz); nn=np.clip(n+cur*(1-.6*k),-.5,1.2)
        ny=Cy+nn*np.sin(A); nz_=Cz-nn*np.cos(A); d=np.zeros((len(v),3)); d[:,1]=(ny-y)*w; d[:,2]=(nz_-z)*w; out[f'fold{i+1}']=d.astype('f4')
    return out
def lift(v):
    x,y,z=v.T.astype(float); w=s01(10.0,9.55,y)*s01(-3.6,-5.2,z)*s01(-13.5,-9.,z)*s01(2.1,1.3,np.abs(x)); d=np.zeros((len(v),3)); d[:,1]=-.42*w; d[:,2]=.62*w; return d.astype('f4')
if __name__=='__main__':
    D=np.load('../gut-journey/work/flesh2.npz'); v=D['v']; i=np.flatnonzero((v[:,2]<-2.6)&(v[:,2]>-14)&(v[:,1]>5)); K=lid(v[i]); 
    from scipy.sparse import coo_matrix,diags                                 # iron out the crease in front of the leaf
    ix=np.full(len(v),-1); ix[i]=np.arange(len(i)); t=ix[D['t']]; t=t[(t>=0).all(1)]; a=np.r_[t[:,0],t[:,1],t[:,2],t[:,1],t[:,2],t[:,0]]; b=np.r_[t[:,1],t[:,2],t[:,0],t[:,0],t[:,1],t[:,2]]; G=coo_matrix((np.ones(len(a)),(a,b)),(len(i),)*2).tocsr(); G.data[:]=1; G=diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
    x,y,z=v[i].T.astype(float); nn=y-(7.35+.62*((z+6.1)/2.75)+.16*((z+6.1)/2.75)**2-.12); m=(s01(.02,-.22,nn)*s01(-3.3,-3.7,z)+s01(-4.7,-5.1,z)*s01(8.6,8.,y))[:,None]; m=np.clip(m,0,1)
    for k in K:
        d=K[k].astype(float)
        for _ in range(500): d+= (G@d-d)*m*.8
        K[k]=d.astype('f4')
    e=M.epig(x,y,z); m2=np.maximum(s01(.30,.10,e)*s01(-5.6,-5.1,z),m[:,0])[:,None]; u=v[i].astype(float)       # and the voxel steps that stretching would show
    for k,q in(('fold1',50),('fold2',130),('fold3',220)):
        p=u+K[k]
        for _ in range(q): p+=(G@p-p)*m2*.6; 
        K[k]=(p-u).astype('f4')
    K['lift']=lift(v[i]); np.savez('work/swallow.npz',i=i.astype('i4'),**K); print({k:(np.linalg.norm(x,axis=1)>.01).sum() for k,x in K.items()})
    from PIL import Image; S=95; o=Image.new('L',(4*520,620),255); p=np.asarray(o).copy(); u=v[i]; k=np.abs(u[:,0])<.05; k2=np.abs(u[:,0]-.6)<.05
    for j,q in enumerate((u,u+K['fold1']+.34*K['lift'],u+K['fold2']+.67*K['lift'],u+K['fold3']+K['lift'])):
        for kk,c in((k2,170),(k,0)): a=((q[kk,1]-5.6)*S).astype(int); b=(620-(q[kk,2]+9)*S).astype(int); m=(a>=0)&(a<518)&(b>=0)&(b<620); p[b[m],a[m]+520*j]=c
    Image.fromarray(p).save('work/lid.png')
