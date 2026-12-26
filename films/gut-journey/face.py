"""The outside of the mouth: stretched, cracked lips, cheeks, chin, nose -> work/face.npz"""
import numpy as np,time
import mouth as Q, model as M
from model import s01,smin,smax,n3,noise,caps,ell,face
from scipy.ndimage import gaussian_filter,map_coordinates,zoom
from skimage.measure import marching_cubes
A,UP,LO,C0=2.20,2.05,2.38,-.25
def oval(x,z):
    q=((np.abs(x)/A)**2.15+(np.abs(z-C0)/np.where(z>C0,UP,LO))**2.15)**(1/2.15); return (q-1)*2.2
def skin_y(x,z):
    r=np.clip(oval(x,z),-.2,9); return .16+face(z)+.075*x**2-.0006*x**4-.42*np.exp(-(r/1.5)**2)*(1-.55*np.clip(np.abs(x)/2.4,0,1)**2)
def solid(x,y,z):
    r=oval(x,z); ys=skin_y(x,z)+.03*noise(x,y,z,.9); low=s01(.3,-.6,z-C0); side=np.clip(np.abs(x)/2.6,0,1)**2*s01(1.6,.6,np.abs(z-C0))
    slab=np.maximum(ys-y,y-ys-1.75); slab=smax(slab,-(r-.10),.45)
    rr=(.29+.33*low)*(1-.25*side); rc=.19+.33*low-.04*side; cy=ys+.12-.12*low+.10*side; bow=.12*np.exp(-(x/.34)**2)*(z>C0)
    tube=(np.sqrt(((r-rc)/rr)**2+((y-cy)/(.50+.10*low))**2)-1)*rr*.9+bow*.55
    s=smin(slab,tube,.42)
    ax=np.abs(x); nose=smin(ell(x,y,z,(0,-1.75,5.15),(.86,.80,.70)),ell(ax,y,z,(.92,-.62,4.95),(.56,.85,.60)),.55); nose=smin(nose,caps(x,y,z,(0,-1.45,5.5),(0,-.45,9.),.72,.55),.7); nose=smin(nose,ell(x,y,z,(0,-.95,4.55),(.17,.75,.35)),.25); nose=smax(nose,-ell(ax,y,z,(.46,-.95,4.45),(.27,.50,.60)),.14)
    s=smin(s,nose,.7); s=smin(s,ell(x,y,z,(0,1.75,-5.7),(2.7,1.65,1.35)),1.7)
    phil=np.exp(-(x/.20)**2)*s01(2.4,2.9,z)*s01(4.1,3.7,z); s=s+.09*phil-.05*np.exp(-((np.abs(x)-.36)/.13)**2)*s01(2.4,2.9,z)*s01(4.1,3.7,z)
    fold=np.exp(-((np.abs(x)-1.55-.52*(4.6-z)+.05*(4.6-z)**2)/.16)**2)*s01(4.9,4.3,z)*s01(-1.5,.8,z); s=s+.07*fold
    return s
if __name__=='__main__':
    t0=time.time(); n=.045; lo=np.array([-6.6,-3.0,-7.2]); hi=np.array([6.6,4.6,8.6]); N=np.ceil((hi-lo)/n).astype(int); xs,ys,zs=[(lo[i]+n*np.arange(N[i])).astype('f4') for i in range(3)]; F=np.empty(N,'f4')
    from concurrent.futures import ThreadPoolExecutor
    def ch(i): F[i:i+12]=solid(xs[i:i+12,None,None],ys[None,:,None],zs[None,None,:])
    with ThreadPoolExecutor(4) as ex: list(ex.map(ch,range(0,N[0],12)))
    F[0]=F[-1]=1; F=gaussian_filter(F,.7); G=np.empty([2*k-1 for k in F.shape],'f4'); G[::2,::2,::2]=F
    for ax in range(3): G=np.moveaxis(G,ax,0); st=tuple([slice(None)]+[slice(None) if (a<ax) else slice(None,None,2) for a in range(2)]); H=G[st]; H[1:-1:2]=(H[:-2:2]+H[2::2])/2; G=np.moveaxis(G,0,ax)
    v,t,_,_=marching_cubes(G,0,spacing=(n/2,)*3); nr=np.stack([map_coordinates(g,(v/n).T,order=1,mode='nearest') for g in np.gradient(F)],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9); v=v+lo; print('face',v.shape,round(time.time()-t0,1),flush=True)
    x,y,z=v.T; r=oval(x,z); ys_=skin_y(x,z); low=s01(.3,-.6,z-C0); th=np.arctan2((z-C0)/2.2,x/A); w1=.22*n3(v,.9,8)
    edge=.43+.56*low-.12*np.clip(np.abs(x)/2.6,0,1)**2+.05*n3(v,1.8,5)-.10*np.exp(-(x/.3)**2)*(z>C0); lip=s01(edge+.10,edge-.10,r)*s01(ys_+1.3,ys_+.7,y); inner=s01(.12,-.10,r)+s01(ys_-.02,ys_+.35,y)*lip; inner=np.clip(inner,0,1)*lip
    c=np.tile([.30,.205,.17],(len(v),1)); h=.010*n3(v,2.3)+.005*n3(v,7,4)
    def mix(col,w):
        global c
        w=np.clip(w,0,1)[:,None]; c=c+(np.array(col)-c)*w
    mix([.50,.24,.19],.5*np.clip(n3(v,.8,31),0,1)); mix([.33,.19,.15],.35*np.clip(n3(v,1.9,37),0,1)); mix([.40,.185,.165],lip); mix([.44,.13,.12],inner*.8); mix([.36,.17,.15],s01(.16,.0,np.abs(r-edge))*.35)
    deep=np.maximum(s01(.34,.14,r),s01(ys_+.6,ys_+1.1,y)*s01(1.4,.9,r))*(1-lip); mix([.40,.125,.11],deep)
    s_=th*2.45; lp=lambda f,g,k:n3(np.c_[(s_+w1)*f,r*g+3,0*x+k],1.,20+k)           # creases run across the lip
    big=s01(.10,.0,np.abs(lp(2.1,.45,1)))*s01(-.5,.2,lp(.9,1.1,9)); mid=s01(.16,.0,np.abs(lp(5.0,.8,2)))*s01(-.9,.0,lp(1.4,1.7,8)); fine=s01(.30,.0,np.abs(lp(10.5,1.4,3))); cen=np.exp(-((x+.03*np.sin(z*5))/.045)**2)*low; cross=s01(.12,.0,np.abs(n3(v,3.4,77))); micro=s01(.30,0,np.abs(lp(17.,3.2,5)))
    k=lip*s01(-.35,.10,r)*(1-.35*inner); h-=k*(.060*big+.040*mid+.030*fine+.070*cen+.014*cross+.020*micro); h+=k*(.020*n3(v,3.2,71)+.008*n3(v,9,72)); dark=k*np.clip(.60*big+.48*mid+.30*fine+.18*micro+.55*cen,0,.85); c=c*(1-dark[:,None]*np.array([.55,.80,.78])); mix([.60,.38,.33],k*s01(1.0,1.9,n3(v,6,61))*.4)
    sk=(1-lip)*(1-deep); I=np.random.default_rng(2).choice(len(v),9000,False); from scipy.spatial import cKDTree; d,_=cKDTree(v[I]).query(v,distance_upper_bound=.05,workers=4); po=sk*np.exp(-(np.where(np.isfinite(d),d,.05)/.018)**2); h-=.010*po; c=c*(1-.2*po[:,None]); h-=sk*.007*s01(.2,0,np.abs(n3(v,3.2,55)))
    c=c*(1+.06*n3(v,5,81)+.03*n3(v,13,82))[:,None]; vv=.6*s01(.05,0,np.abs(n3(v,1.7,95)))*inner; c=c*(1-(vv*.35)[:,None]*np.array([.3,1,.9]))
    rough=.36*deep+.40*lip+.52*sk+.09*n3(v,2.2,70)+.05*n3(v,6,73); wet=np.clip(deep+.04*sk+lip*(.42+.58*inner)*np.clip(.8+.5*n3(v,1.5,80),.2,1),0,1)
    K_=M.keys(v); p=v+nr*h[:,None]; z0=0*x
    rg=np.random.default_rng(9); w=lip*s01(.42,.05,r)*np.clip(.3+n3(v,1.4,120),0,1)+.35*deep*(r>0); I=rg.choice(len(v),1500,False,p=w/w.sum()); np.savez('work/pts_face.npz',ldrop_v=p[I].astype('f4'),ldrop_n=nr[I].astype('f4'),ldrop_k_jaw_close=K_['jaw_close'][I].astype('f4'),ldrop_k_tongue_a=0*p[I].astype('f4'),ldrop_k_tongue_b=0*p[I].astype('f4'),ldrop_a_scale=np.exp(rg.normal(-.55,.55,len(I))).astype('f4'))
    np.savez('work/face.npz',v=p.astype('f4'),t=t,col=np.c_[np.clip(c,0,1),wet].astype('f4'),aux=np.c_[np.clip(rough,.15,.8),z0,z0,sk].astype('f4'),msk=np.c_[z0,z0,z0,z0].astype('f4'),k_jaw_close=K_['jaw_close'].astype('f4')); print('saved',round(time.time()-t0,1))
