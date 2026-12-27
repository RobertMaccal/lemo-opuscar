"""the one line through the gut, film clock 21 s on: the camera of the first film as far as the duodenum, then past the papilla into the small bowel"""
import numpy as np,sys; sys.path.insert(0,'../gut-journey'); from kit import *; import gut
from scipy.ndimage import gaussian_filter1d as gf
D=np.load('../gut-journey/work/cam2.npz'); pos,dr=D['pos'],D['dir']; TB=[(21,10.83),(22,11.5),(25,14.4),(27.4,17.3),(29.2,20.0),(30.6,22.02),(31.6,22.8),(33.5,23.45),(36,24.4),(40,26.3),(43.2,28.05),(45.,29.6),(46.2,31.)]
i1=int(31.0*FPS); i2=int(53.2*FPS); mid=[p[:3] for p in gut.CB[0][::6] if -50.4<p[2]<-44.6 and p[0]<-9.3 and p[1]>10.4]
Q=np.concatenate([pos[int(10*FPS):i1],mid,pos[i2:int(63*FPS)]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; k=np.r_[True,np.diff(L)>1e-4]; Q,L=Q[k],L[k]; G=np.arange(0,L[-1],.04); LINE=np.stack([np.interp(G,L,Q[:,i]) for i in range(3)],1); a=(L[-1]*0+G>np.interp(29.5,np.arange(int(10*FPS),i1)/FPS,np.r_[0,np.cumsum(np.linalg.norm(np.diff(pos[int(10*FPS):i1],axis=0),axis=1))])); sm=gf(LINE,12,axis=0,mode='nearest'); b=gf(a.astype(float),14)[:,None]; LINE=LINE*(1-b)+sm*b
G=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LINE,axis=0),axis=1))]; TAN=nz(np.gradient(gf(LINE,6,axis=0,mode='nearest'),axis=0))
at=lambda s,X=None:np.stack([np.interp(s,G,(LINE if X is None else X)[:,i]) for i in range(3)],-1)
def s_of(p): return float(G[np.argmin(((LINE-np.asarray(p))**2).sum(1))])
sT=lambda T: s_of(np.array([np.interp(T,np.arange(len(pos))/FPS,pos[:,i]) for i in range(3)]))
