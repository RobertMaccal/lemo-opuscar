"""Part two: papilla of Vater, bile ducts, gallbladder, liver lobule (distance fields) and small bowel, colon, rectum (swept tubes). cm, same space as gut.py.
s ranges: main gut 100.., bile duct 300.., cystic duct + gallbladder 400.., colon 600.."""
import numpy as np, gut
from gut import n3,s01,vein_net,smin,mixc,inner
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates,zoom
def line(P,s0,step=.05):
    P=np.array(P,float); L=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1).sum(); return gut.dense(P,int(L/step),s0)
at=lambda C,s,k=3: np.stack([np.interp(s,C[2],C[0][:,i]) for i in range(k)],-1)
# ---- centrelines ----
SB=[(-9.3,10.8,-55,1.3),(-7.2,10.2,-58,1.3),(-2.5,8.8,-59.3,1.3),(2.5,7.8,-58.6,1.3),(5.6,6,-57.4,1.25),(7.2,3.2,-58.8,1.25),(5.5,.8,-61.2,1.25),(1,.4,-62.6,1.25),(-3.4,1.4,-64.2,1.2),(-4.4,4,-66.4,1.2),(-1,5.6,-68.2,1.2),(3.4,4.6,-69.4,1.2),(4.2,2,-72,1.2),(.6,1.8,-74,1.15),(-4,2.6,-73.6,1.1),(-7.2,2.9,-72.7,1.),(-9.2,2.85,-72.3,.8),(-10.75,2.85,-72.1,.72)]
G=line([tuple(q) for q in gut.B[5:15]]+SB,0); G=(G[0],G[1],G[2]+gut.S_PYL-gut.near_s((G[0],G[1],G[2]),(-5.6,8.5,-44.1)))
S_J=gut.near_s(G,(-9.3,10.8,-54.6)); S_IL=G[2][-1]
_c=np.array([-9.94,11.,-50.]); _w=np.array([.95,.31,0]); _w/=np.linalg.norm(_w); PC=_c+1.3*_w; TIP=_c+.72*_w; UPZ=np.array([0,0,1.])
BL=line([(*TIP,.36),(*(_c+1.02*_w),.33),(*(_c+1.5*_w+.1*UPZ),.42),(*(_c+2.15*_w+.55*UPZ),.56),(-7.0,11.95,-48,.62),(-6.7,11.8,-45,.64),(-6.6,11.4,-42,.66),(-6.6,11.0,-39.6,.70),(-6.8,10.6,-37,.60),(-7.6,10,-34.8,.56),(-9.2,9.3,-33,.50),(-11,8.6,-31.5,.44),(-12.3,8.05,-30.3,.44),(-13.3,7.55,-29.2,1.0),(-14.5,7,-27.8,2.1),(-16,6.4,-26.2,2.6),(-17.6,5.8,-24.6,2.1)],300)
S_CY=gut.near_s(BL,(-6.6,11,-39.6)); S_LO=gut.near_s(BL,(-12.6,7.9,-30.)); S_HI=gut.near_s(BL,(-7.6,10,-34.8))
CY=line([(-6.6,11,-39.6,.52),(-7.5,10.4,-38.9,.50),(-8.6,9.3,-38.7,.50),(-9.6,8,-39.1,.56),(-10.4,6.8,-39.9,1.05),(-11.1,5.2,-41.3,1.75),(-11.8,3.6,-43,1.65)],400)
S_GB=gut.near_s(CY,(-9.7,7.9,-39.2))
_st=[((-6.9,10.5,-36.4),(-5.2,10,-35),(-3,9.6,-34),.32),((-7.6,10,-34.8),(-7.2,8.6,-33.6),(-6.8,7,-32),.24),((-9.2,9.3,-33),(-9.6,10.4,-31.8),(-10,11.5,-30),.22),((-10.2,8.9,-32.2),(-10.4,7.4,-32.6),(-10.6,5.8,-33),.2),((-11.4,8.4,-31.2),(-11.2,8.9,-29.8),(-11,9.6,-28),.17),(tuple(_c+1.55*_w+.1*UPZ),(-7.6,11.7,-50.6),(-5.6,11.4,-50.8),.17)]
ST=[line([(*a,r),(*b,r),(*c,r*.7)],500+20*i) for i,(a,b,c,r) in enumerate(_st)]
CO=line([(-13,2.5,-77.6,1.),(-13,2.6,-75.8,2.6),(-13,2.8,-72,2.9),(-13,3.2,-66,2.5),(-13,3.6,-58,2.4),(-12.6,4,-51.8,2.4),(-10,3.6,-48.2,2.3),(-5,2.4,-48,2.2),(2,2,-49,2.2),(9,3,-46.6,2.2),(13,5,-45.4,2.2),(14.8,7,-48.8,2.1),(14.6,8,-54.5,2.0),(14.3,8,-62,1.9),(13.2,7.2,-69,1.8),(10.3,5.8,-73,1.8),(6.5,5.4,-73.2,1.8),(3,7,-73,1.8),(.8,9.8,-75,1.9),(.1,11.6,-79,2.3),(0,11.6,-83,2.4),(0,10.6,-86,1.7),(0,9.6,-88,.95),(0,9.1,-90,.85),(0,8.9,-91.4,1.5)],600)
S_RE=gut.near_s(CO,(.1,11.6,-78)); S_AN=gut.near_s(CO,(0,9.6,-88)); S_END=CO[2][-1]
def cell(v,f,seed):                                # Worley: distance to the border between cells, id noise
    lo=np.floor(v.min(0)*f).astype(int)-1; hi=np.ceil(v.max(0)*f).astype(int)+2; g=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3); r=np.random.default_rng(seed); g=g+r.uniform(.12,.88,g.shape); d,i=cKDTree(g).query(v*f,k=2,workers=4); return d[:,1]-d[:,0],r.standard_normal(len(g))[i[:,0]]
def par(v,C):
    d,k=gut.tube(v,C); c=C[0][k,:3]; T=C[1][k]; w=v-c; ds=(w*T).sum(1); w=w-ds[:,None]*T; Y=np.array([0,1.,0])-T[:,1:2]*T; Y/=np.maximum(np.linalg.norm(Y,axis=1,keepdims=True),1e-6); X=np.cross(T,Y)
    return dict(d=d,s=C[2][k]+np.clip(ds,-.05,.05),th=np.arctan2((w*Y).sum(1),(w*X).sum(1)),ax=-w,r=C[0][k,3],tube=np.ones(len(v)))
GD=tuple(q[(G[2]<S_J+3)] for q in G)
mound=lambda p:.62*np.exp(-((((p-PC)**2).sum(1))/.68**2)**1.2)
def f_duo(p): return -smin(gut.tube(p,GD)[0]+mound(p),gut.tube(p,BL)[0],.10)
def f_bile(p):
    a=gut.tube(p,BL)[0]
    for q in(CY,*ST): a=smin(a,gut.tube(p,q)[0],.12)
    return -a
def mesh(F_,lo,hi,n):
    lo,hi=np.array(lo,float),np.array(hi,float); g=n*3; N=np.ceil((hi-lo)/g).astype(int)+1; ax=[lo[i]+g*np.arange(N[i]) for i in range(3)]
    F=F_(np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)).reshape(N).astype('f4'); Z=zoom(F,[(3*(k-1)+1)/k for k in N],order=3,mode='nearest')
    v,t,_,_=marching_cubes(Z,0,spacing=(n,)*3); u=(v/g).T; nr=np.stack([map_coordinates(q,u,order=1,mode='nearest') for q in np.gradient(F)],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9); return v+lo,t,nr
def d_bile(v,nr,b,g):
    """colour and relief of the biliary tree; b,g = params on the duct and on the gallbladder line"""
    gb=np.where(g['d']<b['d'],1.,0.)*s01(S_GB-.6,S_GB+.8,g['s']); cy=np.where(g['d']<b['d'],1.,0.)*s01(400.35,400.8,g['s'])*(1-gb); lob=s01(S_LO,S_LO+1.6,b['s'])*(1-(gb+cy)); liv=s01(S_HI-1,S_LO-1,b['s'])*(1-(gb+cy))*(1-lob); amp=s01(301.1,300.3,b['s'])*(1-(gb+cy)); du=1-gb-cy-lob
    lo=n3(v,.6,210); mid=n3(v,2.2,211); fi=n3(v,7,212); s,th=b['s'],b['th']
    c=np.zeros((len(v),3)); c=mixc(c,(.66,.40,.16),du); c=mixc(c,(.55,.17,.10),amp*.8); c=mixc(c,(.52,.22,.09),liv); c=mixc(c,(.50,.36,.10),cy)
    pit=du*s01(1.5,2.1,n3(v,6.5,214)); fold=np.abs(np.sin(2.5*th+1.4*lo+.5*mid)); h=du*(.10*(1-fold)**2+.014*mid+.006*fi-.035*pit); c=c*(1-.55*pit[:,None]); c=mixc(c,(.46,.42,.05),du*s01(.4,1.7,lo)*.45)
    V=np.maximum(.9*vein_net(v,2.2,.07,31,0.),.6*vein_net(v,5,.10,32,0.)); c=c*(1-.75*(V*(du+cy))[:,None]*np.array([.4,1,.9]))
    sp=np.abs(np.sin(.5*g['th']+np.pi*g['s']/1.15)); h+=cy*(.17*np.exp(-(sp/.30)**2)-.03); c=c*(1-.35*cy*s01(.35,.9,sp))[:,None]
    e1,i1=cell(v,2.6,5); e2,i2=cell(v,7.5,6); rd=s01(.30,.0,e1); rd2=s01(.30,.0,e2); h+=gb*(.13*rd+.035*rd2-.04); gc=np.array([.30,.235,.045])*(1-rd[:,None])+np.array([.66,.47,.14])*rd[:,None]; gc=gc*(1+.10*i1[:,None]+.25*rd2[:,None]+.12*mid[:,None]); c=c*(1-gb[:,None])+gb[:,None]*gc       # honeycomb
    # lobule: plates of hepatocytes with green canaliculi between them, sinusoids as dark slits
    x=v; e3,i3=cell(x,2.3,7); e4,i4=cell(x,9.,8); pl=np.abs(np.sin(6*th+1.1*lo+.9*np.sin(s*.8))); slit=s01(.42,.05,pl)*s01(-.8,.2,n3(v,.9,215)); dome=np.sqrt(np.clip(e3,0,1)); h+=lob*(.20*dome-.55*slit+.012*fi-.02); can=s01(.10,.02,e3)*(1-slit)
    lc=np.array([.50,.17,.085])*(1+.16*i3[:,None]+.10*n3(v,5,216)[:,None]); lc=lc*(1-.75*slit[:,None]*np.array([.45,1,1])); lc=mixc(lc,(.34,.44,.05),can*.85); nuc=s01(.60,.85,e3)*.45; lc=mixc(lc,(.30,.05,.07),nuc); c=c*(1-lob[:,None])+lob[:,None]*lc
    c=c*np.clip(1+.12*mid[:,None],.6,1.4); rough=np.clip(.30+.08*mid,.18,.5); return h,np.clip(c,0,1),np.clip(.95+.2*lo,.5,1),rough,can*lob
def build_field(name,F_,lo,hi,n,keep):
    v,t,nr=mesh(F_,lo,hi,n); b,g=par(v,BL),par(v,CY); a=par(v,GD); k=keep(v,a,b,g)[t].all(1); t=t[k]; use=np.unique(t); ix=np.full(len(v),-1); ix[use]=np.arange(len(use)); t=ix[t]; v,nr=v[use],nr[use]; a,b,g=({q:w[use] for q,w in x.items()} for x in(a,b,g)); t=inner(v,t,nr)
    hb,cb,kb,rb,em=d_bile(v,nr,b,g); W=np.zeros(len(v)); s,ax=b['s'].copy(),b['ax'].copy(); u=(g['d']<b['d'])&(g['s']>400.5); s[u]=g['s'][u]; ax[u]=g['ax'][u]
    if name=='Papilla':
        W=1/(1+np.exp(np.clip((a['d']+mound(v)-b['d'])/.035,-40,40))); v2,cd,_=gut.detail(v,nr,a); hd=((v2-v)*nr).sum(1); r=np.linalg.norm(v-PC,axis=1); q=np.exp(-(r/.95)**4); hd=hd*(1-q)+q*(.018*n3(v,3,41)+.012*n3(v,8,42)+.02*np.cos(14*np.arctan2((v-PC)[:,2],(v-PC)@np.cross(_w,UPZ))))
        z=(v-PC)[:,2]; y=(v-PC)@np.cross(_w,UPZ); hood=np.exp(-((z-.62-.25*y**2*-1)/.13)**2)*np.exp(-(y/.7)**2); fr=np.exp(-(y/.16)**2)*s01(-.35,-.8,z)*s01(-2.6,-1.6,z); hd+=.26*hood+.10*fr
        tip=np.exp(-(np.linalg.norm(v-TIP,axis=1)/.42)**2); dc=mixc(cd[:,:3],(.70,.20,.13),q*.75); dc=mixc(dc,(.72,.10,.06),tip*.8); pet=s01(1.1,1.7,n3(v,6,43)); dc=mixc(dc,(.45,.03,.03),q*pet*.5); dc=mixc(dc,(.52,.46,.05),np.exp(-((y+.12*np.sin(z*3))/.13)**2)*s01(-.1,-.4,z)*s01(-3.2,-1.2,z)*.7)
        h=W*hd+(1-W)*hb; c=W[:,None]*dc+(1-W[:,None])*cb; rad=np.linalg.norm(b['ax'],axis=1); da=(v-TIP)@BL[1][0]; sq=300.1+np.sqrt(np.maximum(-da,0)**2+np.maximum(rad-.36,0)**2); near_=(rad<1.5)&(da<.6)&(da>-1.5); s=np.where(near_,np.maximum(sq,np.where(da>0,300.1+np.sqrt(da**2+np.maximum(rad-.36,0)**2),0)),np.where(a['d']+mound(v)<b['d'],a['s'],s)); ax=np.where((near_|(a['d']+mound(v)>=b['d']))[:,None],b['ax'],a['ax'])
    else: h,c=hb,cb
    np.savez(f'work/{name}.npz',v=(v+nr*h[:,None]).astype('f4'),t=t.astype('i4'),col=np.c_[np.clip(c,0,1),kb].astype('f4'),aux=np.c_[rb,em,0*s,0*s].astype('f4'),s=s.astype('f4'),ax=ax.astype('f4')); print(name,len(v),len(t),flush=True)
def sweep(name,C,s0,s1,ds,nth,fn,hole=None):
    S=np.arange(s0,s1,ds); c=at(C,S); r=np.interp(S,C[2],C[0][:,3]); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); Y=np.empty_like(T); y=np.array([0,1.,0]); 
    for i in range(len(S)): y=y-(y@T[i])*T[i]; y/=np.linalg.norm(y); Y[i]=y
    X=np.cross(T,Y); th=np.arange(nth)*2*np.pi/nth; D=X[:,None]*np.cos(th)[None,:,None]+Y[:,None]*np.sin(th)[None,:,None]; ss=np.repeat(S,nth); tt=np.tile(th,len(S)); D=D.reshape(-1,3); cc=np.repeat(c,nth,0); rr=np.repeat(r,nth); v=cc+D*rr[:,None]
    h,col,aux=fn(v,ss,tt,rr); v2=v-D*np.minimum(h,rr*.93)[:,None]; i,j=np.meshgrid(np.arange(len(S)-1),np.arange(nth),indexing='ij'); a=i*nth+j; b=i*nth+(j+1)%nth; t=np.stack([np.c_[a.ravel(),b.ravel(),b.ravel()+nth],np.c_[a.ravel(),b.ravel()+nth,a.ravel()+nth]],1).reshape(-1,3)
    if hole is not None: t=t[~hole(v)[t].any(1)]
    t=inner(v,t,-D); np.savez(f'work/{name}.npz',v=v2.astype('f4'),t=t.astype('i4'),col=col.astype('f4'),aux=aux.astype('f4'),s=ss.astype('f4'),ax=(-D*(rr-h)[:,None]).astype('f4')); print(name,len(v),len(t),flush=True)
def d_small(v,s,th,r):
    lo=n3(v,.45,50); lo2=n3(v,.30,90); mid=n3(v,1.3,20); il=s01(S_J+30,S_J+48,s); 
    pl=(np.sin(np.pi*s/.78+.8*lo+.35*mid+.7*np.sin(th*2+s*.6)*(1-s01(S_J,S_J+3,s)))**2+.012)**.30; amp=.34+.10*s01(S_J+2,S_J+8,s)-.30*il; brk=1-.55*s01(.3,1.1,n3(v,.7,51)); h=amp*brk*(1-pl)-.24*amp/.34*0+.10-.34+.34*0+.24*1
    h=amp*brk*(1-pl)-.05+.03*mid+.010*n3(v,7,33); e,_=cell(v,1.5,9); pey=il*s01(.5,1.2,n3(v,.5,52)); h+=pey*.10*np.sqrt(np.clip(e,0,1))
    c=np.tile([.62,.20,.16],(len(v),1)); c=mixc(c,(.60,.20,.17),il*.8); c=mixc(c,(.68,.27,.21),(1-pl)*.4); c=mixc(c,(.66,.52,.14),(1-il)*s01(.9,2.,mid)*.10); c=mixc(c,(.74,.45,.36),pey*.6)
    lip=s01(S_IL-1.0,S_IL-.1,s); thw=th+.35*np.sin(th+1.)+.30*lo; pk=np.sqrt(np.abs(np.sin(3.5*thw+.3))+.004); h+=lip*(.30*pk-.20+.045*np.abs(np.sin(8.*thw+1.5*lo))+.05*n3(v,1.1,55)+.012*n3(v,5,56)); c=mixc(c,(.72,.20,.15),lip); c=c*(1-.45*lip*s01(.55,.15,pk))[:,None]
    V=np.maximum(.9*vein_net(v,1.3,.07,3,.1),.6*vein_net(v,3.2,.10,4,0.)); c=c*(1-.5*V[:,None]*np.array([.42,1,.8])); c=c*np.clip(1+.14*n3(v,2.2,40)[:,None],.6,1.4)
    return h,np.c_[np.clip(c,0,1),np.clip(.9+.3*lo2,.5,1)],np.c_[np.clip(.36+.08*n3(v,2.2,70)-.14*lip,.16,.55),0*s,0*s,0*s]
HOU=[(S_RE+1.6,.3),(S_RE+4.0,3.4),(S_RE+6.2,.6)]
def d_colon(v,s,th,r):
    lo=n3(v,.35,60); mid=n3(v,1.1,61); fi=n3(v,3.2,62); re=s01(S_RE-1.5,S_RE+.5,s); an=s01(S_AN-1.4,S_AN-.2,s); hz=(1-re)*s01(600.6,602.4,s); de=s01(S_RE-34,S_RE-22,s)
    sec=np.floor(((th+.25*np.sin(s*.12))%(2*np.pi))/(2*np.pi/3)); t3=1.5*(th+.25*np.sin(s*.12)); win=np.abs(np.sin(t3))**.55; ph=s/2.75+.37*sec+.10*lo+.05*mid; fo=np.abs(ph-np.round(ph))*2.75; ridge=np.exp(-(fo/.24)**1.7)+.35*np.exp(-(fo/.55)**2); ten=np.abs(np.cos(t3))**10
    h=hz*(r/2.4)*((.86-.32*de)*ridge*win+.20*ten*(1-.3*de)-.12)
    for si,ti in HOU: h+=re*1.25*np.exp(-(np.abs(s-si-.15*np.cos(th*2))/.30)**1.8)*s01(-.25,.75,np.cos(th-ti))
    colm=np.abs(np.sin(5*th+.3*lo))**.8; h+=an*(.14*(colm-.4)+.02*n3(v,4,63)); h+=re*(1-an)*.05*n3(v,.8,64)+.028*mid*(1-an)+.010*fi+.004*n3(v,9,65)
    c=np.tile([.68,.27,.21],(len(v),1)); c=mixc(c,(.74,.38,.30),hz*ridge*win*.6); c=mixc(c,(.62,.20,.17),re*(1-an)*.8); c=mixc(c,(.60,.13,.12),an*(1-s01(S_AN+.5,S_AN+1.1,s))); c=mixc(c,(.62,.37,.28),s01(S_AN+.6,S_AN+1.0,s+.12*np.abs(np.sin(5*th))))
    V=np.maximum(np.maximum(vein_net(v,.55,.05,71,-.6),.9*vein_net(v,1.3,.07,72,-.6)),.7*vein_net(v,3.,.10,73,-.4))*(1-.6*an); c=c*(1-.72*V[:,None]*np.array([.38,1,.85])); c=c*np.clip(1+.12*fi[:,None]+.08*lo[:,None],.6,1.4)
    c=mixc(c,(.34,.20,.05),(1-re)*(1-de)*s01(.5,1.5,n3(v,.8,66)+.35*fi)*.65); c=mixc(c,(.22,.11,.03),(1-an)*s01(1.35,1.9,n3(v,1.1,67)+.3*fi)*.6)
    ap=np.linalg.norm(v-np.array([-13.9,1.9,-76.9]),axis=1); h+=.22*np.exp(-((ap-.55)/.2)**2)-.9*np.exp(-(ap/.34)**4); c=c*(1-.95*np.exp(-(ap/.36)**4))[:,None]
    return h,np.c_[np.clip(c,0,1),np.clip(1.+.2*lo,.6,1)*(1-.5*s01(S_AN+.6,S_AN+1.2,s))],np.c_[np.clip(.27+.06*mid,.15,.5),0*s,0*s,0*s]
if __name__=='__main__':
    import sys
    from multiprocessing import Process
    J=dict(Papilla=lambda:build_field('Papilla',f_duo,(-12,6.6,-54.9),(-4.8,13.1,-41),.036,lambda v,a,b,g:((a['d']<b['d']+.0)&(a['s']>gut.S_PYL-.98)&(a['s']<S_J))|((b['d']<=a['d'])&(b['s']<302.0)&(v[:,2]<-47.2))),
     Duct=lambda:build_field('Duct',f_bile,(-14.5,5,-51.5),(-2.4,13,-27.4),.034,lambda v,a,b,g:(b['s']>301.94)&(b['s']<S_LO+.6)&((g['s']<S_GB-.5)|(g['d']>b['d']))&~((v[:,2]<-50.3)&(b['s']<302.2))),
     Gallbladder=lambda:build_field('Gallbladder',f_bile,(-14,1.4,-45.2),(-7.9,10.6,-37.2),.036,lambda v,a,b,g:(g['s']>S_GB-.58)&(g['d']<b['d'])),
     Lobule=lambda:build_field('Lobule',f_bile,(-20.4,2.6,-29.9),(-11.8,10.8,-21.6),.042,lambda v,a,b,g:b['s']>S_LO+.52),
     Small=lambda:sweep('Small',G,S_J-.08,S_IL,.045,200,d_small),
     Colon=lambda:sweep('Colon',CO,600,S_END,.05,250,d_colon,lambda v:(gut.tube(v,G)[0]<.12)&(v[:,2]<-68)))
    ps=[Process(target=J[k]) for k in(sys.argv[1:] or J)]; [p.start() for p in ps]; [p.join() for p in ps]; print('S',dict(S_J=S_J,S_IL=S_IL,S_CY=S_CY,S_LO=S_LO,S_GB=S_GB,S_RE=S_RE,S_AN=S_AN,S_END=S_END,bile=BL[2][-1],gb=CY[2][-1],pyl=gut.S_PYL))
