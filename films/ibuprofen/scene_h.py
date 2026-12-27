"""film 82.4 - 95.7 s: the sore spot, larger than life: an enzyme on a membrane makes red messengers, a nerve fires; ibuprofen plugs it and the nerve goes quiet (all new; 1 unit = about 1 nanometre)"""
import sys; from micro import *; from scipy.ndimage import gaussian_filter1d as gf,gaussian_filter,map_coordinates; from skimage.measure import marching_cubes; from scipy.spatial import cKDTree
F0,F1=1976,2300; F=np.arange(F0,F1+1); t=(F-1)/FPS; N=len(F); FOG=(.060,.012,.010); s,cam=empty(F0,F1,world=FOG); rg=np.random.default_rng(12); PLUG=(88.35,89.0); calm=s01(88.4,92.4,t); MX=5.0
# fog that cools down as the pain does
fcol=np.array([.070,.013,.008])[None]*(1-calm)[:,None]+np.array([.010,.020,.042])[None]*calm[:,None]; [fc(s.world.node_tree,'nodes["Background"].inputs[0].default_value',i,F,fcol[:,i]) for i in range(3)]
def fogc(m,sh,a,b):
    lp=m.n('ShaderNodeLightPath').outputs['Is Camera Ray']; k=m.M('MULTIPLY',m.ramp(dist(m),a,b),lp); e=m.n('ShaderNodeEmission',{1:1.}); e.name='FogE'; [fc(m.t,'nodes["FogE"].inputs[0].default_value',i,F,fcol[:,i]) for i in range(3)]; return m.n('ShaderNodeMixShader',{0:k,1:sh,2:e.outputs[0]}).outputs[0]
def val(m,n,x): nd=m.n('ShaderNodeValue'); nd.name=n; fc(m.t,f'nodes["{n}"].outputs[0].default_value',-1,F,x); return nd.outputs[0]
# ---------- the membrane: a floor of lipid heads ----------
hx=np.array([(i*1.06+(j%2)*.53,j*.918) for i in range(-46,47) for j in range(-26,62)],float); hx+=rg.normal(0,.07,hx.shape); hx=hx[(np.abs(hx[:,0])<16+.62*(hx[:,1]+24))]; V2,F2=GR.ico(2); nh=len(hx); hr=rg.uniform(.50,.60,nh); hc=np.array([.66,.30,.22])*(1+rg.uniform(-.22,.22,(nh,1)))+rg.normal(0,.02,(nh,3)); LM=HK.NT('Lipid'); LM.out(fogc(LM,LM.n('ShaderNodeBsdfPrincipled',{'Base Color':LM.at('col').outputs[0],'Roughness':.34,'Subsurface Weight':.45,'Subsurface Radius':(.5,.2,.12),'Subsurface Scale':1.,'Coat Weight':.6,'Coat Roughness':.12},subsurface_method='BURLEY').outputs[0],22.,58.)); V3,F3=GR.ico(3); NB=(np.abs(hx[:,0]-2)<13)&(hx[:,1]<-3.5)&(hx[:,1]>-22); lip=many('Lipids',V2,F2,int((~NB).sum()),LM.m,hc[~NB]); lipn=many('LipidsNear',V3,F3,int(NB.sum()),LM.m,hc[NB]); print('near',NB.sum()); print('lipids',nh)
wave=lambda p,x:.55*np.sin(p[:,0]*.21+x*.8)*np.cos(p[:,1]*.17+x*.55)+.25*np.sin(p[:,0]*.5-x*1.3+p[:,1]*.4)
# ---------- the enzyme: two lobes of folded chain ----------
def lobe(q,seed):
    r=np.random.default_rng(seed); n=360; c=[]; p=np.zeros(3); d=nz(r.normal(size=3)); R=np.array([4.5,4.2,4.9])
    for i in range(n):
        d=nz(d+r.normal(0,.55,3)); k=np.linalg.norm(p/R); d=nz(d-p/R/R*3*max(k-.72,0)*3); p=p+d*1.05; p=p/max(1,np.linalg.norm(p/R)); c.append(p.copy())
    c=np.array(c); return np.c_[c[:,0]*q+q*4.55,c[:,1],c[:,2]+4.9]
A=np.concatenate([lobe(1,3),lobe(-1,3)]); nA=len(A); h=.17; lo=np.array([-10.6,-6.2,-1.]); dim=np.array([125,74,76]); g=np.stack(np.meshgrid(*[lo[k]+h*np.arange(dim[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3); sd=-np.log(sum(np.exp(-5.5*np.clip(d,0,9)) for d in cKDTree(A).query(g,14,workers=3)[0].T))/5.5-.95
MO=[np.array([q*4.7,-5.2,3.1]) for q in(1,-1)]; TD=nz(np.array([0,1.,.10]))
def capsule(p,a,d,L,r0,r1): u=np.clip((p-a)@d,-2,L); return np.linalg.norm(p-a-u[:,None]*d,axis=1)-(r0+(r1-r0)*np.exp(-np.clip(u,0,9)/.9))
solid=np.linalg.norm((g-[0,0,4.6])/[7.2,3.2,3.5],axis=1)-1; sd=np.minimum(sd,solid*2.2)
for a in MO: k=capsule(g,a,TD,6.2,1.22,1.75); sd=-np.log(np.exp(-3*(-sd))+np.exp(-3*(-k)))/-3. if 0 else np.maximum(sd,-k)
sd=gaussian_filter(sd.reshape(dim),.6); ev,ef,_,_=marching_cubes(sd,0,spacing=(h,)*3); ev=ev+lo; ef=ef[:,::-1]; print('enzyme',len(ev)); own=cKDTree(A).query(ev)[1]; hue=PL.n3(ev,.35,3); mxs=s01(-1.6,1.6,ev[:,0])[:,None]; ec=(np.array([.30,.17,.46])*mxs+np.array([.36,.15,.40])*(1-mxs))*(1+.18*hue)[:,None]+.05*np.sin(own*.9)[:,None]*np.array([1,.5,.8]); td=np.min([np.maximum(capsule(ev,a,TD,6.2,1.22,1.75),0) for a in MO],0); ins=np.exp(-td/.35)*np.max([s01(-.6,1.6,(ev-a)@TD) for a in MO],0)
en=HK.mk('Enzyme',ev,ef,np.clip(ec,.01,1)); en.data.attributes.new('ins','FLOAT','POINT').data.foreach_set('value',ins.astype('f4')); en.data.attributes.new('side','FLOAT','POINT').data.foreach_set('value',(ev[:,0]>0).astype('f4')); EM=HK.NT('EnzymeM'); co=EM.n('ShaderNodeTexCoord').outputs['Object']; b1=EM.n('ShaderNodeTexNoise',{'Vector':co,'Scale':2.6,'Detail':3.}).outputs[0]
acR=val(EM,'aR',(1-s01(PLUG[0]-.05,PLUG[0]+.25,t))*(.75+.25*np.sin(t*11))); acL=val(EM,'aL',(1-s01(PLUG[1]-.05,PLUG[1]+.25,t))*(.75+.25*np.sin(t*9.+1))); sdn=EM.at('side').outputs['Fac']; act=EM.M('ADD',EM.M('MULTIPLY',sdn,acR),EM.M('MULTIPLY',EM.M('SUBTRACT',1.,sdn),acL)); gl=EM.M('MULTIPLY',EM.at('ins').outputs['Fac'],act)
p=EM.n('ShaderNodeBsdfPrincipled',{'Base Color':EM.at('col').outputs[0],'Roughness':.36,'Subsurface Weight':.4,'Subsurface Radius':(.8,.35,.6),'Subsurface Scale':1.,'Coat Weight':.55,'Coat Roughness':.14,'Emission Color':(1,.13,.02,1),'Emission Strength':EM.M('MULTIPLY',gl,1.15),'Normal':EM.n('ShaderNodeBump',{'Height':b1,'Strength':.35,'Distance':.25}).outputs[0]},subsurface_method='BURLEY').outputs[0]; EM.out(fogc(EM,p,26.,62.)); en.data.materials.clear(); en.data.materials.append(EM.m)
# ---------- the nerve above ----------
def tube(c,r,ns=40):
    T_=nz(np.gradient(c,axis=0)); X=nz(np.cross(T_,[.2,.3,1.])); Y=np.cross(T_,X); th=np.arange(ns)*2*np.pi/ns; v=(c[:,None]+r[:,None,None]*(X[:,None]*np.cos(th)[None,:,None]+Y[:,None]*np.sin(th)[None,:,None])).reshape(-1,3); return v,grid(len(c),ns)
def crv(pts,n): pts=np.array(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=np.linspace(0,L[-1],n); return gf(PchipInterpolator(L,pts)(u),n/60,axis=0,mode='nearest'),u
trunk=[(34,46,40),(22,30,30),(11,17,22.5),(3,9.5,19)]; tips=[[(3,9.5,19),(2.2,7.6,18.2),(5.0,5.2,17.6),(6.0,3.6,15.8),(6.9,1.8,13.4)],[(5.0,5.2,17.6),(6.8,4.2,17.6),(8.6,3.4,16.2),(9.8,1.6,15.0)],[(3,9.5,19),(-.2,8.0,19.0),(-3.0,6.0,18.2),(-5.2,3.4,16.0),(-6.6,1.4,14.0)],[(-3.0,6.0,18.2),(-5.6,5.6,18.6),(-8.0,4.4,17.4),(-9.8,2.0,16.4)],[(3,9.5,19),(1.6,7.4,18.0),(.2,5.0,16.4),(-.4,2.8,15.6),(-.9,.8,13.8)],[(.2,5.0,16.4),(1.6,3.8,15.8),(2.6,2.2,14.8),(2.6,.6,13.4)]]; sv,sf=GR.ico(4); NM=HK.NT('NerveM'); acts=[]; TIP=[]; LT=None
def BD(u,i):
    r=np.random.default_rng(40+i); x=1.3; y=0*u
    while x<u[-1]-.9: w=r.uniform(.22,.42); y=np.maximum(y,r.uniform(.05,.15)*np.exp(-((u-x)/w)**2)); x+=r.uniform(.9,2.3)
    return y
for i,pt in enumerate([trunk]+tips):
    c,u=crv(pt,220); big=i in(1,3,5); r=np.linspace(1.5,1.0,220) if i==0 else (.62 if big else .22)*np.exp(-u/3.6)+.21+BD(u,i)+.30*np.exp(-((u-u[-1]+.25)/.42)**2); 
    if i==0: end=np.clip((u[-1]-u)/1.1,0,1); r=r*np.sqrt(1-(1-end)**2+1e-4)
    if i: end=np.clip((u[-1]-u)/.45,0,1); r=r*np.sqrt(1-(1-end)**2+1e-4); TIP.append(c[-1])
    v,fq=tube(c,r); v=v+nz(v-np.repeat(c,40,0))*((.14 if i==0 else .05)*PL.n3(v,.8 if i==0 else 1.8,5+i))[:,None]; o=HK.mk(f'Nerve{i}',v,fq); d=(-u if i==0 else 0*u); dv=np.repeat((u[-1]-u) if i else (u[-1]-u)+9.,40) ; o.data.attributes.new('d','FLOAT','POINT').data.foreach_set('value',dv.astype('f4')); o.data.materials.clear(); o.data.materials.append(NM.m)
d=NM.at('d').outputs['Fac']; rate=2.6*(1-calm)+.42*calm; phs=np.cumsum(rate)/FPS; phn=val(NM,'ph',phs); ampn=val(NM,'amp',cv(t,[(82,.9),(88.4,1.),(92.2,.10),(96,.04)])); w_=NM.M('FRACT',NM.M('SUBTRACT',NM.M('MULTIPLY',d,1/13.),phn)); pul=NM.M('EXPONENT',NM.M('MULTIPLY',NM.M('POWER',NM.M('MULTIPLY',NM.M('SUBTRACT',w_,.5),6.2),2.),-1.)); nn=NM.n('ShaderNodeTexNoise',{'Vector':NM.n('ShaderNodeTexCoord').outputs['Object'],'Scale':1.7,'Detail':4.}).outputs[0]; fcg=NM.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']
bc=NM.n('ShaderNodeMix',{0:nn,6:(.74,.40,.20,1),7:(.90,.68,.40,1)},data_type='RGBA').outputs[2]; pr=NM.n('ShaderNodeBsdfPrincipled',{'Base Color':bc,'Roughness':.35,'Subsurface Weight':.7,'Subsurface Radius':(.5,.25,.12),'Subsurface Scale':1.,'Coat Weight':.6,'Coat Roughness':.12,'Emission Color':(1,.24,.04,1),'Emission Strength':NM.M('MULTIPLY',NM.M('MULTIPLY',pul,ampn),NM.M('ADD',1.0,NM.M('MULTIPLY',NM.M('SUBTRACT',1.,fcg),2.6))),'Normal':NM.n('ShaderNodeBump',{'Height':nn,'Strength':.4,'Distance':.2}).outputs[0]},subsurface_method='BURLEY').outputs[0]; NM.out(fogc(NM,pr,24.,70.)); TIP=np.array(TIP)
# ---------- messengers ----------
RMt=HK.NT('Messenger'); lw=RMt.M('SUBTRACT',1.,RMt.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']); cr=RMt.M('POWER',lw,2.); RMt.out(RMt.n('ShaderNodeMixShader',{0:RMt.M('MINIMUM',RMt.M('ADD',.14,RMt.M('MULTIPLY',cr,1.6)),1.),1:RMt.n('ShaderNodeBsdfTransparent').outputs[0],2:RMt.n('ShaderNodeEmission',{0:RMt.n('ShaderNodeMix',{0:cr,6:(.75,.02,.004,1),7:(1.,.11,.012,1)},data_type='RGBA').outputs[2],1:RMt.M('ADD',.5,RMt.M('MULTIPLY',cr,1.7))}).outputs[0]}).outputs[0])
nr=520; sd_=rg.integers(0,2,nr); tb=rg.uniform(77.5,89.0,nr); tb=np.where(tb>np.array(PLUG)[sd_]-.05,rg.uniform(78,88,nr),tb); tb=np.where(tb>np.array(PLUG)[sd_]-.05,85.,tb); life=rg.uniform(3.2,4.6,nr); tp=rg.integers(0,6,nr); W2,Wf=GR.ico(3); mr=rg.uniform(.13,.25,nr); ph=rg.uniform(0,6.28,(nr,3)); st_=rg.random(nr)<.45; dr=nz(rg.normal(size=(nr,3))+[0,-.4,.7]); ms=GR.cloudmesh(bpy,'Messengers',W2,Wf,nr,RMt.m,np.ones((nr,3))); ms.visible_shadow=False; mpos=np.array(MO)[sd_]
# ---------- camera ----------
C=cv(t,[(82.2,3.4,-6.8,16.2),(83.4,1.6,-15,11.5),(84.8,-3.0,-20.5,8.2),(86.4,-1.2,-18.5,7.6),(87.6,3.6,-14.5,5.8),(88.4,4.9,-12.4,4.7),(89.6,3.6,-14.5,5.6),(91.2,-.6,-20,8.2),(93.0,-3.0,-20.5,11.6),(94.6,.6,-11.5,14.6),(95.8,3.6,-6.2,16.0)]); T_=cv(t,[(82.2,5.8,3.5,15.2),(83.4,3.0,1.,10.5),(84.8,.4,0,7.6),(86.4,1.6,-.5,7.2),(87.6,4.2,-4.0,4.0),(88.4,4.7,-4.8,3.3),(89.6,3.2,-3,4.8),(91.2,.3,0,8.6),(93.0,.6,2.0,11.8),(94.6,3.6,3.2,15.0),(95.8,5.2,4.2,16.0)]); C=gf(C,6,axis=0,mode='nearest'); T_=gf(T_,6,axis=0,mode='nearest'); C+=np.stack([.10*np.sin(t*.9),.0*t,.08*np.sin(t*1.2)],1); M=campath(cam,F,C,T_-C,(0,0,1.),.2); fc(cam.data,'lens',-1,F,cv(t,[(82.2,20),(84.8,22),(88.4,24),(92,22),(95.8,20)])); cam.data.dof.use_dof=True; fc(cam.data,'dof.focus_distance',-1,F,np.linalg.norm(T_-C,axis=1)); cam.data.dof.aperture_fstop=.55; cam.data.clip_start=.05
np.savez('work/cam_h.npz',C=C,M=M,F=F)
CQ=C[t>88]
# ---------- ibuprofen: its real shape, 15 heavy atoms ----------
c6=[(1.40*math.cos(a),1.40*math.sin(a),0) for a in np.arange(6)*np.pi/3]; at=np.array(c6+[(2.91,0,0),(3.45,.72,1.24),(4.97,.70,1.22),(2.98,2.16,1.25),(-2.91,0,0),(-3.42,-.73,-1.24),(-3.42,1.43,-.05),(-4.62,1.68,-.10),(-2.55,2.42,-.02)]); bd=[(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,6),(6,7),(7,8),(7,9),(3,10),(10,11),(10,12),(12,13),(12,14)]; oxy={13,14}; IV=[];IF=[];IC=[];off=0
def addp(v,f,c):
    global off
    IV.append(v); IF.append(np.asarray(f)+off); IC.append(np.tile(c,(len(v),1))); off+=len(v)
for i,a in enumerate(at): addp(a+W2*(.52 if i in oxy else .47),Wf,(.75,.95,1.) if i in oxy else (.04,.45,.95))
SB=0.34; qv=[];
for a,b in bd: c=np.linspace(at[a],at[b],6); v,f=tube(c,np.full(6,.20),14); addp(v,np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]),(.05,.50,.95))
IV,IF,IC=np.concatenate(IV)*SB,np.concatenate(IF),np.concatenate(IC); IM=HK.NT('Ibu'); fa=IM.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']; IM.out(IM.n('ShaderNodeBsdfPrincipled',{'Base Color':IM.at('col').outputs[0],'Roughness':.18,'Coat Weight':1.,'Coat Roughness':.05,'Emission Color':IM.at('col').outputs[0],'Emission Strength':IM.M('ADD',.45,IM.M('MULTIPLY',fa,1.1))}).outputs[0]); im=HK.mk('IbuMesh',IV,IF,IC); im.data.materials.clear(); im.data.materials.append(IM.m); imesh=im.data; bpy.data.objects.remove(im)
def ibu(nm,P,ax_,spin,sc): 
    o=bpy.data.objects.new(nm,imesh); s.collection.objects.link(o); o.rotation_mode='QUATERNION'; o.scale=(sc,)*3; fcs(o,'location',F,P); a=nz(ax_); up=np.tile([.2,.1,1.],(N,1)); Y=nz(np.cross(up,a)); Z=np.cross(a,Y); c,s_=np.cos(spin)[:,None],np.sin(spin)[:,None]; fcs(o,'rotation_quaternion',F,quats(np.stack([a,Y*c+Z*s_,-Y*s_+Z*c],-1))); return o
NC=[]
for i,pt in enumerate([trunk]+tips): NC.append(crv(pt,60)[0])
NC=np.concatenate(NC)
heroes=[]
for k,(a,q) in enumerate(((MO[0],1),(MO[1],-1))):
    tP=PLUG[k]; pts=[(tP-3.2,a+[q*3.+(3 if k==0 else -3),-15,9.]),(tP-1.7,a+[q*1.6,-8.5,4.2]),(tP-.7,a-TD*3.4+[0,0,.5]),(tP,a+TD*1.15),(tP+.35,a+TD*1.42),(97,a+TD*1.42)]; P_=gf(cv(t,[(x,*y) for x,y in pts]),2.5,axis=0,mode='nearest'); P_+=.05*np.sin(t*2.2+k)[:,None]*np.array([1,0,.6])*(1-s01(tP-.6,tP,t))[:,None]; vdir=np.tile(TD,(N,1))*s01(tP-1.9,tP-.5,t)[:,None]+np.array([.8*q,.5,.35])*(1-s01(tP-1.9,tP-.5,t))[:,None]; heroes.append(ibu(f'Hero{k}',P_,vdir,(t-tP)*1.9*(1-s01(tP-.4,tP+.4,t)),1.18))
fp=[]; Cq=None
for _ in range(40000):
    p=rg.uniform([-11,-10,2.0],[11,12,18.5])
    if np.linalg.norm((p-[0,0,4.8])/[11.8,7.8,8.6])<1 or np.linalg.norm(NC-p,axis=1).min()<2.6 or np.linalg.norm(CQ-p,axis=1).min()<4.2: continue
    if all(np.linalg.norm(p-q)>4.6 for q in fp): fp.append(p)
    if len(fp)>=26: break
fp=np.array(fp); nf=len(fp); print('free',nf)
for i in range(nf):
    e=1-s01(86.2+rg.uniform(0,2.),89.5+rg.uniform(0,2.2),t); P_=fp[i]+np.array([-16.,-9,10])*e[:,None]*1.5+np.stack([.5*np.sin(t*.6+i),.5*np.sin(t*.5+2*i),.4*np.sin(t*.7+3*i)],1); o=ibu(f'Free{i}',P_,np.tile(rg.normal(size=3),(N,1))+np.stack([np.sin(t*.4+i),np.cos(t*.3+i),np.sin(t*.35+2*i)],1)*.5,t*rg.uniform(-.8,.8)+i,rg.uniform(.75,1.)); fc(o,'hide_render',-1,F,(e>.995).astype(float))
bh=wave(hx,0)
def cb(f):
    n=f-F0; x=t[n]; z=wave(hx,x)-.62; q=np.linalg.norm(hx/[10.5,6.2],axis=1); z=z*s01(.7,1.5,q)-.55*(1-s01(.75,1.1,q)); LP=np.c_[hx+.05*np.sin(hx[:,::-1]*2+x*1.6),z]
    for o_,k_,V_ in((lip,~NB,V2),(lipn,NB,V3)): GR.setv(o_,(LP[k_][:,None]+V_[None]*(hr[k_][:,None,None]*np.array([1,1,.9]))).reshape(-1,3))
    u=(x-tb)/life; on=(u>0)&(u<1); k=np.clip(u,0,1); e=k**1.15; a=mpos+TD*1.5*(1-s01(0,.10,k))[:,None]-TD*(3.6*np.sin(np.pi*np.minimum(k*1.15,1)))[:,None]; tgt=np.where(st_[:,None],mpos+dr*13,TIP[tp]+dr*.35); q=a*(1-e)[:,None]+tgt*e[:,None]+np.sin(np.pi*k)[:,None]*(.9*np.sin(ph+x*np.array([1.1,.8,1.4]))); d=q-C[n]; l=np.linalg.norm(d,axis=1); q=q+nz(d)*np.maximum(1.6-l,0)[:,None]; g_=np.clip(k*14,0,1)*(1-s01(.9,1,k))*on; GR.setv(ms,(q[:,None]+W2[None]*(mr*g_)[:,None,None]).reshape(-1,3))
# ---------- light ----------
k1=light(s,'Key','AREA',2600.,(1,.86,.76),5.,F=F); aim(k1,F,np.tile([-13.,-17,22],(N,1)),np.tile([0,0,5.],(N,1))); fc(k1.data,'energy',-1,F,2600*(1-.25*calm)); [fc(k1.data,'color',i,F,np.array([1,.80,.68])[i]*(1-calm)+np.array([.80,.92,1.])[i]*calm) for i in range(3)]
k2=light(s,'Rim','AREA',1.,(1,.30,.12),6.,F=F); aim(k2,F,np.tile([12.,20,17],(N,1)),np.tile([0,0,6.],(N,1))); fc(k2.data,'energy',-1,F,5200*(1-.35*calm)); [fc(k2.data,'color',i,F,np.array([1,.26,.10])[i]*(1-calm)+np.array([.20,.55,1.])[i]*calm) for i in range(3)]
for k,a in enumerate(MO): l=light(s,f'Mouth{k}','POINT',1.,(1,.16,.03),.5,a-TD*1.2); fc(l.data,'energy',-1,F,80*(1-s01(PLUG[k]-.05,PLUG[k]+.3,t))); l=light(s,f'MouthC{k}','POINT',1.,(.1,.6,1.),.4,a-TD*1.3); fc(l.data,'energy',-1,F,70*s01(PLUG[k]-.5,PLUG[k],t)+260*np.exp(-((t-PLUG[k]-.05)/.12)**2))
light(s,'Soft','POINT',500.,(.75,.55,.75),4.,(0,-22,10))
if __name__=='__main__': a=sys.argv[1:]; render(s,a[0],a[1],a[2],frames(a[3:]),cb)
