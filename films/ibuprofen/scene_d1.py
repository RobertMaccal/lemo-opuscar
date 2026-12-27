"""film 48.55 - 51 s: among the villi; motes sink into them; the lens closes in on the wall of one finger (all new geometry; 1 unit = 0.4 mm)"""
import sys; from micro import *; from scipy.ndimage import gaussian_filter1d as gf
F0,F1=1166,1224; F=np.arange(F0,F1+1); t=(F-1)/FPS; N=len(F); FOG=(.045,.010,.008); s,cam=empty(F0,F1,world=FOG); rg=np.random.default_rng(3)
def finger(seed,nu=190,nv=150,H=1.75,R0=.235):
    r=np.random.default_rng(seed); u=np.linspace(0,1,nu)**.9; th=np.arange(nv)*2*np.pi/nv; k=np.clip((u-.62)/.38,0,1); pr=np.clip(1-k**2.3,0,1)**.62*(1.12-.34*u)*(1+.06*np.sin(u*6+seed*1.7)); pr=pr+.85*np.exp(-u/.07); ph=u*(H-.0)
    asp=r.uniform(.42,.60); x=np.outer(pr*R0,np.cos(th)); y=np.outer(pr*R0*asp,np.sin(th)); z=np.repeat(ph[:,None],nv,1); b=r.uniform(-.30,.30,2); b2=r.uniform(-.10,.10,2); hero=seed==0; b,b2=(np.array([.10,.10]),np.array([.03,0.])) if hero else (b,b2); pr=pr*1.22 if hero else pr; x=np.outer(pr*R0,np.cos(th)); y=np.outer(pr*R0*(.50 if hero else asp),np.sin(th)); x=x+(b[0]*u**2+b2[0]*np.sin(u*5))[:,None]; y=y+(b[1]*u**2+b2[1]*np.sin(u*4+1))[:,None]+.35*np.sin(seed*2.1+(1.2 if hero else 0))*x**2/R0*u[:,None]+.05*np.sin(x/R0*2.4+seed)*u[:,None]; V=np.stack([x,y,z],-1).reshape(-1,3)
    c=np.stack([np.repeat(b[0]*u**2+b2[0]*np.sin(u*5),nv),np.repeat(b[1]*u**2+b2[1]*np.sin(u*4+1),nv),V[:,2]],1); d=V-c; w=np.minimum(1,np.linalg.norm(d,axis=1)/.1)[:,None]; fur=np.abs(PL.n3(V*[1,1,2.6],1.9,seed+20)); g=(.012 if hero else .022)*PL.n3(V,2.4,seed)+.008*PL.n3(V*[1,1,2.],6.,seed+9); V=V+nz(d)*w*g[:,None]; F_=grid(nu,nv); return V,F_,np.repeat(u,nv),b,b2
def tissue(name,scale=1.,fogd=(3.2,7.5)):
    m=HK.NT(name); co=m.n('ShaderNodeTexCoord').outputs['Object']; warp=m.n('ShaderNodeMix',{0:.06,6:co,7:m.n('ShaderNodeTexNoise',{'Vector':co,'Scale':4.,'Detail':2.}).outputs[1]},data_type='RGBA').outputs[2]
    vo=m.n('ShaderNodeTexVoronoi',{'Vector':co,'Scale':44.,'Randomness':.75},feature='DISTANCE_TO_EDGE').outputs['Distance']; vf=m.n('ShaderNodeTexVoronoi',{'Vector':co,'Scale':44.,'Randomness':.75}); edge=m.ramp(vo,0.,.16); rnd=m.n('ShaderNodeSeparateColor',{0:vf.outputs['Color']}).outputs[0]
    net=m.n('ShaderNodeTexVoronoi',{'Vector':warp,'Scale':5.2,'Randomness':.9},feature='DISTANCE_TO_EDGE').outputs['Distance']; ves=m.M('SUBTRACT',1.,m.ramp(net,.035,.16)); net2=m.n('ShaderNodeTexVoronoi',{'Vector':warp,'Scale':9.5},feature='DISTANCE_TO_EDGE').outputs['Distance']; ves=m.M('MAXIMUM',ves,m.M('MULTIPLY',m.M('SUBTRACT',1.,m.ramp(net2,.02,.11)),.55))
    h=m.at('h').outputs['Fac']; base=m.n('ShaderNodeMix',{0:h,6:(.50,.105,.085,1),7:(.86,.40,.32,1)},data_type='RGBA').outputs[2]; base=m.n('ShaderNodeMix',{0:m.M('MULTIPLY',ves,.62),6:base,7:(.40,.018,.020,1)},data_type='RGBA').outputs[2]; base=m.n('ShaderNodeMix',{0:m.M('MULTIPLY',m.M('SUBTRACT',1.,edge),.30),6:base,7:(.45,.10,.085,1)},data_type='RGBA').outputs[2]; gob=m.M('MULTIPLY',m.M('GREATER_THAN',rnd,.90),m.ramp(vo,.06,.22)); base=m.n('ShaderNodeMix',{0:m.M('MULTIPLY',gob,.6),6:base,7:(.93,.66,.50,1)},data_type='RGBA').outputs[2]
    fuzz=m.n('ShaderNodeTexNoise',{'Vector':co,'Scale':260.,'Detail':2.}).outputs[0]; hgt=m.M('ADD',m.M('MULTIPLY',edge,1.),m.M('ADD',m.M('MULTIPLY',fuzz,.35),m.M('MULTIPLY',gob,-.5))); bp=m.n('ShaderNodeBump',{'Height':hgt,'Strength':.45,'Distance':.006}).outputs[0]
    p=m.n('ShaderNodeBsdfPrincipled',{'Base Color':base,'Roughness':.36,'Subsurface Weight':.8,'Subsurface Radius':(.20,.055,.035),'Subsurface Scale':1.,'Coat Weight':.55,'Coat Roughness':.16,'Normal':bp},subsurface_method='BURLEY'); m.out(fog(m,p.outputs[0],*fogd,FOG)); return m.m
TM_=tissue('Villi'); S=[finger(i) for i in range(8)]; ME=[]
for i,(V,Fq,u,_,_) in enumerate(S): o=HK.mk(f'V{i}',V,Fq); m=o.data; m.attributes.new('h','FLOAT','POINT').data.foreach_set('value',s01(.0,.85,u).astype('f4')); m.materials.clear(); m.materials.append(TM_); ME.append(m); bpy.data.objects.remove(o)
# hero: finger 0 at the origin; the lens comes down to its wall
_v=S[0][0]; _i=np.flatnonzero((abs(_v[:,0]-_v[(_v[:,2]>.85)&(_v[:,2]<1.)][:,0].mean())<.03)&(abs(_v[:,2]-.93)<.02)); pw=_v[_i[np.argmin(_v[_i,1])]]; print('wall',pw)
C=cv(t,[(48.5,-.75,-2.65,3.35),(49.3,-.42,-1.85,2.55),(50.1,pw[0]-.1,pw[1]-.80,1.50),(50.7,pw[0],pw[1]-.27,1.06),(51.05,pw[0],pw[1]-.085,.95)]); T_=cv(t,[(48.5,.05,.15,.75),(49.3,pw[0],.0,.85),(50.1,pw[0],pw[1],.92),(51.05,pw[0],pw[1]+.02,.93)]); C=gf(C,2.5,axis=0,mode='nearest'); M=campath(cam,F,C,T_-C,(.05,.35,1.),.06); fc(cam.data,'lens',-1,F,cv(t,[(48.5,19),(50.2,22),(51,24)])); cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=5.6; V0=S[0][0]; from scipy.spatial import cKDTree; tr=cKDTree(V0); dd=np.array([tr.query(c)[0] for c in C]); fc(cam.data,'dof.focus_distance',-1,F,np.clip(dd*1.12,.04,3)); cam.data.dof.aperture_fstop=11.
fc(cam.data,'dof.aperture_fstop',-1,F,np.clip(4.5/np.maximum(dd,.1),6,40)); print('end distance to wall',dd[[0,-20,-1]]); np.savez('work/d1.npz',dd=dd,F=F)
P_=[(0,0)]; 
while len(P_)<460:
    q=rg.uniform([-4.2,-3.4],[4.2,6.2]); 
    if min(np.hypot(*(q-np.array(p))) for p in P_)>.37 and np.min(np.hypot(C[:,0]-q[0],C[:,1]-q[1])+np.maximum(C[:,2]-1.9,0)*2.)>.33: P_.append(tuple(q))
    elif rg.random()<.0002: break
vil=[]
for i,(x,y) in enumerate(P_):
    k=0 if i==0 else int(rg.integers(1,8)); o=bpy.data.objects.new(f'Villus{i}',ME[k]); s.collection.objects.link(o); sc=1. if i==0 else rg.uniform(.78,1.12); z=-.03*(x*x+y*y)*.35; o.location=(x,y,z); o.scale=(sc,sc,sc*(1 if i==0 else rg.uniform(.85,1.1))); o.rotation_mode='XYZ'; a=0 if i==0 else rg.uniform(0,6.28); ph=rg.uniform(0,6.28,2)
    amp=.0 if i==0 else .055; fc(o,'rotation_euler',0,F,-y*.05+amp*np.sin(t*2.1+ph[0]+x)); fc(o,'rotation_euler',1,F,x*.05+amp*np.sin(t*1.8+ph[1]+y)); fc(o,'rotation_euler',2,F,a); vil.append((x,y,z,sc,k,a,o))
print('villi',len(vil))
# the floor between them, with the mouths of the crypts
g=np.linspace(-1,1,260); X,Y=np.meshgrid(g*6,g*6+1.2,indexing='ij'); Z=-.0105*(X**2+Y**2)+.03*PL.n3(np.stack([X,Y,0*X],-1).reshape(-1,3),2.,4).reshape(X.shape); r2=np.random.default_rng(8)
for q in r2.uniform([-5,-4],[5,6.5],(170,2)):
    if min(np.hypot(*(q-np.array(p))) for p in P_)>.27: Z-=.30*np.exp(-(((X-q[0])**2+(Y-q[1])**2)/.06**2))
fo=HK.mk('Floor',np.stack([X,Y,Z],-1).reshape(-1,3),grid(260,260,False)); fo.data.attributes.new('h','FLOAT','POINT').data.foreach_set('value',np.zeros(260*260,'f4')); fo.data.materials.clear(); fo.data.materials.append(TM_)
# motes: each has a place on a villus where it goes in
nm=1500; VV=[S[k][0] for k in range(8)]; NN=[]
tg=[]; tn=[]; w=np.array([1/(1+.45*np.hypot(v[0],v[1])**2) for v in vil]); w[0]*=6; pick=rg.choice(len(vil),nm,p=w/w.sum())
for i in range(nm):
    x,y,z,sc,k,a,o=vil[pick[i]]; j=rg.integers(20*150,175*150); p=VV[k][j]; ax=np.array([p[0],p[1]]); c=VV[k][(j//150)*150:(j//150+1)*150].mean(0); n=nz(p-c); ca,sa=math.cos(a),math.sin(a); Rz=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]]); tg.append(Rz@(p*sc)+[x,y,z]); tn.append(Rz@n)
tg,tn=np.array(tg),np.array(tn); ta=rg.uniform(48.7,52.6,nm); ta[pick==0]=rg.uniform(49.2,51.9,(pick==0).sum()); st=tg+tn*rg.uniform(.7,1.6,(nm,1))+np.c_[rg.normal(-.5,.5,nm),rg.normal(-.5,.5,nm),rg.uniform(.3,1.6,nm)]; ph=rg.uniform(0,6.28,(nm,3)); mr=rg.lognormal(-4.15,.28,nm).clip(.008,.028); W0,Wf=GR.ico(2); mo=GR.cloudmesh(bpy,'Motes',W0,Wf,nm,MT.material(),np.ones((nm,3))); mo.visible_shadow=False
def cb(f):
    x=t[f-F0]; k=np.clip((x-(ta-2.4))/2.4,0,1.25); e=1-(1-np.minimum(k,1))**2.1; q=st+(tg-st)*e[:,None]; mid=np.sin(np.pi*np.clip(k,0,1)); q=q+tn*(.22*mid)[:,None]+.05*mid[:,None]*np.sin(ph+x*2.2)-tn*(np.maximum(k-1,0)*.35)[:,None]; d=q-C[f-F0]; l=np.linalg.norm(d,axis=1); q=q+d/l[:,None]*np.maximum(.13-l,0)[:,None]; g=np.minimum(1,.35+k*2)*(1-s01(1.05,1.25,k)); sz=mr*np.minimum(1,.35+l*.9); GR.setv(mo,(q[:,None]+W0[None]*(sz*g)[:,None,None]).reshape(-1,3))
R,U,B=M[:,:,0],M[:,:,1],M[:,:,2]; ds=np.clip(dd,.1,3)[:,None]
k1=light(s,'Key','AREA',1.,(1,.90,.82),1.,F=F); aim(k1,F,C+(R*.75+U*.75)*np.maximum(ds,.35),T_); fc(k1.data,'energy',-1,F,np.clip(dd,.10,3)**1.75*(26+40*np.exp(-dd/.12))); fc(k1.data,'size',-1,F,np.clip(dd,.12,1.2)*.8)
light(s,'Back','AREA',95.,(1,.42,.30),2.5,(1.2,4.2,3.6)).rotation_quaternion=Vector((.25,.75,.62)).to_track_quat('Z','Y'); light(s,'Side','AREA',45.,(.45,.75,1.),1.6,(-3.2,.4,2.8)).rotation_quaternion=Vector((-.8,.1,.5)).to_track_quat('Z','Y')
if __name__=='__main__': a=sys.argv[1:]; render(s,a[0],a[1],a[2],frames(a[3:]),cb)
