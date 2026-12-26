"""Gullet, stomach, duodenum: tubes along two centrelines (cm). s = arc length (tube A 0.., tube B 100..), ax = vector to the axis (used to squeeze)."""
import numpy as np, model as M
from model import n3,s01,vein_net,smin
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator
A=np.array([(0,10.0,-5.6,.70),(0,10.25,-6.8,.62),(0,10.2,-8.5,.80),(0,10.2,-14,.85),(.1,9.95,-20,.90),(.35,9.6,-26,.95),(.9,9.35,-28.8,.85),(1.4,9.25,-30.1,.66),(2.0,9.1,-31.1,.95),(2.9,8.9,-32.3,1.3)])
B=np.array([(6.4,9.7,-29.4,3.5),(6.2,9.2,-32.5,4.0),(5.9,8.6,-36,4.15),(5.1,8.2,-39.5,3.9),(3.2,7.9,-42.6,3.3),(.4,7.8,-44.3,2.6),(-2.6,8,-44.7,2.0),(-4.6,8.3,-44.4,1.15),(-5.6,8.5,-44.1,.62),(-6.4,8.75,-43.7,.95),(-7.4,9.1,-43.2,1.5),(-8.9,9.9,-43.3,1.4),(-9.8,10.7,-45,1.25),(-10,11,-48,1.3),(-9.9,11,-51,1.3),(-9.3,10.8,-55,1.3)])
def dense(P,n,s0):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))]; u=np.linspace(0,L[-1],n); q=np.stack([PchipInterpolator(L,P[:,i])(u) for i in range(4)],1)
    T=np.gradient(q[:,:3],axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); return q,T,u+s0
CA=dense(A,150,0); CB=dense(B,330,100)
near_s=lambda C,p: C[2][np.argmin(((C[0][:,:3]-np.array(p))**2).sum(1))]
S_UES=near_s(CA,(0,10.25,-6.9)); S_LES=near_s(CA,(1.4,9.25,-30.1)); S_PYL=near_s(CB,(-5.6,8.5,-44.1)); S_ANT=near_s(CB,(.4,7.8,-44.3)); ACID=-40.
def tube(p,C,ch=60000):
    q=C[0].astype('f4'); d=np.empty(len(p),'f4'); k=np.empty(len(p),'i4'); r2=(q[:,:3]**2).sum(1)
    for i in range(0,len(p),ch):
        x=p[i:i+ch].astype('f4'); D=np.sqrt(np.maximum((x**2).sum(1)[:,None]+r2-2*x@q[:,:3].T,0))-q[:,3]; k[i:i+ch]=j=D.argmin(1); d[i:i+ch]=D[np.arange(len(x)),j]
    return d,k
def params(v):
    da,ka=tube(v,CA); db,kb=tube(v,CB); a=da<db; o={'tube':np.where(a,0,1),'d':np.abs(np.minimum(da,db))}
    c=np.where(a[:,None],CA[0][ka,:3],CB[0][kb,:3]); T=np.where(a[:,None],CA[1][ka],CB[1][kb]); w=v-c; w=w-(w*T).sum(1)[:,None]*T
    Y=np.array([0,1.,0])-T[:,1:2]*T; Y/=np.linalg.norm(Y,axis=1,keepdims=True); X=np.cross(T,Y)
    ds=((v-c)*T).sum(1); o['s']=np.where(a,CA[2][ka],CB[2][kb])+np.clip(ds,-.1,.1); o['th']=np.arctan2((w*Y).sum(1),(w*X).sum(1)); o['ax']=-w; o['r']=np.where(a,CA[0][ka,3],CB[0][kb,3]); return o
mixc=lambda c,col,w: c+(np.array(col)-c)*np.clip(w,0,1)[:,None]
def detail(v,nr,q):
    s,th,A_=q['s'],q['th'],q['tube']==0; z=v[:,2]
    les=A_*s01(S_LES-3,S_LES,s); eso=A_*1.
    b=~A_; ant=b*s01(S_ANT-5,S_ANT+1,s)*(s<S_PYL+.3); duo=b*s01(S_PYL-.1,S_PYL+.5,s); body=b*(1-ant)*(1-duo)*1.
    lo=n3(v,.45,50); lo2=n3(v,.30,90); mid=n3(v,1.3,20)
    # relief
    wv=n3(v,.55,120); ef=np.abs(np.sin(3*th+1.5*lo+.8*wv+.35*mid))**.8*(.75+.25*np.clip(wv,-1,1)); h=eso*((.17+.08*les)*(ef-.5)+.035*np.sin(s*2*np.pi/1.15+.8*lo)*(1-les))*np.clip(s-.6,0,1)+eso*np.clip(s-.6,0,1)*(.030*n3(v,2.4,130)+.030*s01(.9,1.9,n3(v,3.1,140)))
    ph=9*th+2.6*lo+1.1*mid; rf=np.abs(np.sin(ph))**.62; h1=.52*(rf-.6)+.10*np.abs(np.sin(s*1.5+2.*lo2+ph*.3))
    edge=s01(1.5,3.,np.linalg.norm(v-np.array([2.0,9.1,-31.1]),axis=1)); h+=body*edge*h1
    af=np.abs(np.sin(4*th+1.2*lo))**.7; h+=ant*(.10+.22*s01(S_PYL-3.5,S_PYL-.3,s))*(af-.6)
    pl=(np.sin(np.pi*s/.78+.8*lo+.35*mid+.7*np.sin(th*2+s*.6))**2+.012)**.30; pd=duo*s01(S_PYL+2.2,S_PYL+4.2,s); h+=pd*(-.34*pl+.10)
    ar=n3(v,3.3,11); cob=s01(.0,-.55,np.abs(ar)*-1+.0) ; h+=(body*1.9+ant)*.036*np.minimum(np.abs(ar),1.1)+body*(.030*n3(v,1.9,35)+.018*n3(v,5.2,36))+.010*n3(v,7,33)+.004*n3(v,15,3)
    vil=duo*n3(v,13,71); h+=.013*vil
    # colour
    c=np.zeros((len(v),3)); c=mixc(c,(.62,.215,.185),eso); c=mixc(c,(.62,.155,.125),body); c=mixc(c,(.62,.20,.165),ant); c=mixc(c,(.64,.27,.19),duo)
    zl=A_*s01(-.12,.12,s-(S_LES-1.1+.38*np.abs(np.sin(5*th+lo))+.12*mid)); c=mixc(c,(.60,.10,.085),zl)          # Z-line
    groove=body*edge*s01(.55,.0,rf)+pd*s01(.35,.95,pl)*.7+eso*s01(.4,0,ef)*.5; c=c*(1-.55*groove[:,None]*np.array([.7,1,1])); c=mixc(c,(.72,.33,.24),body*edge*s01(.75,1.,rf)*.45)
    c=mixc(c,(.66,.50,.13),pd*(1-pl)*.30+duo*s01(.6,1.6,mid)*.35); c=mixc(c,(.45,.40,.07),(body+ant)*s01(ACID+.7,ACID-.2,z+.35*mid)*.22)      # bile, acid stain
    V=np.maximum(.9*vein_net(v,1.5,.07,0,.1),.7*vein_net(v,3.4,.11,17,0.)); lv=eso*s01(.16,.03,np.abs(np.sin(4*th+.9*lo+.4*mid)))*s01(-.2,.7,lo2); V=np.maximum(V*(.75-.45*(body+ant)),.55*lv); c=c*(1-.62*V[:,None]*np.array([.42,1,.8])); 
    m=.6*n3(v,2.2,40)+.4*n3(v,5.5,44); c=c*np.clip(1+.15*m[:,None]*np.array([.6,1.1,1.1]),.5,1.6)
    fr=body*s01(.25,.0,np.abs(ar)); c=c*(1-.42*fr[:,None]*np.array([.6,1,.95])); c=mixc(c,(.74,.40,.30),body*s01(.8,1.7,n3(v,3.4,150))*.35); c=mixc(c,(.60,.52,.28),body*s01(1.0,1.8,n3(v,1.0,160))*.30)   # gastric mosaic, mucus
    pet=(body+ant)*s01(1.9,2.4,n3(v,5,61)); c=mixc(c,(.36,.02,.02),pet*.7)                                        # tiny haemorrhages
    rough=np.clip(.33+.08*n3(v,2.2,70),.2,.55); coat=np.clip(.95+.3*n3(v,1.4,80),.5,1)
    return v+nr*h[:,None],np.c_[np.clip(c,0,1),coat],np.c_[rough,0*s,0*s,0*s]
def field(p):                                      # >0 = lumen
    return -smin(tube(p,CA)[0],tube(p,CB)[0],.35)
def mesh(lo,hi,n):
    """n = fine step; tube field on a 4x coarser grid, cubic up"""
    from scipy.ndimage import zoom
    lo,hi=np.array(lo,float),np.array(hi,float); g=n*4; N=np.ceil((hi-lo)/g).astype(int)+1; ax=[lo[i]+g*np.arange(N[i]) for i in range(3)]
    F=field(np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)).reshape(N).astype('f4')
    G=zoom(F,[(4*(k-1)+1)/k for k in N],order=3,grid_mode=False,mode='nearest')
    v,t,_,_=marching_cubes(G,0,spacing=(n,)*3); u=(v/g).T; nr=np.stack([map_coordinates(q,u,order=1,mode='nearest') for q in np.gradient(F)],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9)
    return v+lo,t,nr
def inner(v,t,nr):                                 # winding so that faces look into the lumen
    a,b,c=(v[t[:,i]] for i in range(3)); return t if (np.cross(b-a,c-a)*nr[t[:,0]]).sum()>0 else t[:,::-1]
PARTS=dict(Gullet=((-1.7,7.8,-31.),(3.3,11.7,-13.9),.032),Stomach=((-7.2,3.6,-48.),(11,14.2,-25.),.045),Duodenum=((-12,6.6,-54.5),(-4.8,13,-41),.032))
def own(name,q):
    a=q['tube']==0; s=q['s']
    if name=='Gullet': return a&(s<S_LES-2.)
    if name=='Stomach': return (a&(s>S_LES-2.08))|(~a&(s<S_PYL-.9))
    return ~a&(s>S_PYL-.98)
if __name__=='__main__':
    import time
    for name,(lo,hi,n) in PARTS.items():
        t0=time.time(); v,t,nr=mesh(lo,hi,n); q=params(v); k=own(name,q)[t].all(1); t=t[k]; use=np.unique(t); ix=np.full(len(v),-1); ix[use]=np.arange(len(use)); t=ix[t]; v=v[use]; nr=nr[use]; q={a:b[use] for a,b in q.items()}
        t=inner(v,t,nr); v2,col,aux=detail(v,nr,q)
        np.savez(f'work/{name}.npz',v=v2.astype('f4'),t=t.astype('i4'),col=col.astype('f4'),aux=aux.astype('f4'),s=q['s'].astype('f4'),ax=(q['ax']-nr*0).astype('f4')); print(name,len(v),len(t),round(time.time()-t0,1),flush=True)
