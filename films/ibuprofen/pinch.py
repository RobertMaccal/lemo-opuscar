"""finds the finger angles that hold the tablet between thumb and index -> work/pinch.npz"""
import numpy as np,hand as H; from scipy.optimize import least_squares
h=H.Hand(); W_=.41
def padpt(n,frac):
    q=h.R[n]; s,th,r=H.local(h.v.astype(float),q); k=(np.abs(s-(q['len'][2]+frac*(q['len'][3]-q['len'][2])))<.10)&(np.abs(np.abs(th)-np.pi)<.22)&(h.W[:,1+3*H.NAMES.index(n)+2]>.9); p=h.v[k].mean(0); return p,-q['N'][2]
PI,NI=padpt('index',.62); PT,NT=padpt('thumb',.60); PM,NM=padpt('middle',.70); print(PI,PT)
def unpack(x): return dict(index=(x[0],x[1],x[2],x[3]),thumb=(x[4],x[5],x[6],x[7],x[8]))
x0=np.array([62,0,26,12,30,-14,20,14,30.]); sc=np.array([16,7,14,9,26,26,16,14,40.])
def res(x):
    M=h.bones(unpack(x)); a=h.point(M,'index',PI); b=h.point(M,'thumb',PT); d=a-b; L=np.linalg.norm(d); d=d/L; ni=M[1+3*1+2][0]@NI; nt=M[1+2][0]@NT
    ti=M[1+3*1+2][0]@h.R['index']['T'][2]; tt=M[1+2][0]@h.R['thumb']['T'][2]
    return np.r_[(L-2*W_+.05)*12,(ni+d)*2.2,(nt-d)*2.2,((ti@tt)-.80)*3.0,(x-x0)/sc*.42]
best=min((least_squares(res,x0+np.random.default_rng(i).normal(0,.6,9)*sc) for i in range(40)),key=lambda r:r.cost); x=best.x; print('cost',best.cost,x.round(1)); M=h.bones(unpack(x)); a=h.point(M,'index',PI); b=h.point(M,'thumb',PT); d=H.nz(a-b); ti=M[1+3*1+2][0]@h.R['index']['T'][2]; tt=M[1+2][0]@h.R['thumb']['T'][2]; print('gap',np.linalg.norm(a-b),'tips',ti@tt,'normals',(M[1+3*1+2][0]@NI)@d,(M[3][0]@NT)@d)
lng=H.nz((ti+tt)-((ti+tt)@d)*d); lng=-lng; face=np.cross(lng,d); c=(a+b)/2-lng*.16
np.savez('work/pinch.npz',x=x,c=c,R=np.stack([lng,d,face],1)); print('centre',c,'long',lng.round(2),'face',face.round(2),'pinch',d.round(2))
