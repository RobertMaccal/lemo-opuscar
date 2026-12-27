"""film 0 - 21.5 s: the hand, the throw, the mouth, the swallow (mouth.blend of the first film, its clock bent)"""
import numpy as np,sys,math; sys.path.insert(0,'../gut-journey'); from kit import *; import handkit as HK,pill as PL,hand as H
N=528; F=np.arange(1,N+1); t=(F-1)/FPS
TM=cv(t,[(0,-3.),(5.2,-2.3),(6.9,-1.15),(7.6,-.45),(8.4,.55),(12.0,4.5),(13.6,6.1),(14.6,7.1),(18.,8.3),(21.,10.83),(22,11.5)])   # film time -> clock of the first film
s=openb('mouth.blend'); cam=s.camera; retime(F,TM*FPS+73); s.frame_start=1; s.frame_end=N
OL=np.stack([get(c)[1] for i in range(3) for c in cam.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if c.data_path=='location' and c.array_index==i],1)
OQ=np.stack([get(c)[1] for i in range(4) for c in cam.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if c.data_path=='rotation_quaternion' and c.array_index==i],1)
OM=np.array([np.array(Quaternion(q).to_matrix()) for q in OQ]); OF=-OM[:,:,2]; OU=OM[:,:,1]
gs=lambda x,k=3: __import__('scipy.ndimage',fromlist=['g']).gaussian_filter1d(x,k,axis=0,mode='nearest')
# ---------- the hand and the tablet in it ----------
K=HK.Kit(); Z=K.Z; Rp,cp=Z['R'],Z['c']; pl=PL.pill(bpy); wet=pl.data.materials[0].node_tree.nodes['wet']
def euler(rx,ry,rz): return np.array((Matrix.Rotation(rz,3,'Z')@Matrix.Rotation(ry,3,'Y')@Matrix.Rotation(rx,3,'X')))
B0=np.array([[-1,0,0],[0,0,1],[0,1,0]],float).T
THROW=6.62; fT=int(round(THROW*FPS))+1
hc=cv(t,[(0,0,-15.,-1.0),(3.6,0,-15.,-.9),(4.7,0,-14.2,-.7),(5.6,.05,-9.4,-.55),(6.15,.1,-5.9,-.75),(6.42,.1,-5.5,-.95),(6.62,.1,-4.6,-.55),(6.85,-.6,-4.7,-1.3),(7.15,-3.6,-6.4,-4.4),(7.6,-9.5,-9.5,-10),(22,-30,-12,-20)]); hc=gs(hc,1.4)
br=.02*np.stack([np.sin(t*2.1),np.sin(t*1.7+1),np.sin(t*2.6+2)],1)+.006*gs(np.random.default_rng(4).standard_normal((N,3)),2)*4; hc=hc+br
ang=np.radians(cv(t,[(0,-6,4,-10),(2.2,-2,2,-3),(3.6,0,0,3),(4.7,4,-3,5),(5.6,5,-7,8),(6.2,8,-8,10),(6.45,14,-7,10),(6.62,-8,-6,10),(6.9,-20,-4,16),(7.6,-10,10,0),(22,-10,10,0)])); ang=gs(ang,1.2)
OPEN=dict(index=(38,-7,4,0),thumb=tuple(np.array(K.hold['thumb'])+[-10,-20,-6,-8,0]),middle=(34,-3,20,10),ring=(42,0,32,16),pinky=(48,4,38,18))
HOLD2=dict(K.hold,middle=(20,-4,34,14),ring=(34,-1,44,22),pinky=(42,4,50,24)); OPEN.update(middle=(14,-4,22,10),ring=(26,0,32,16),pinky=(34,4,38,18))
ok=s01(THROW-.045,THROW+.11,t)
Pw=np.array([euler(*a)@B0 for a in ang]); Rw=Pw@Rp.T; tw=hc-np.einsum('nij,j->ni',Rw,cp)
hands=[K.o,K.hair,*K.n.values()]; Qh=quats(Rw)
for o in hands: o.rotation_mode='QUATERNION'; fcs(o,'location',F,tw); fcs(o,'rotation_quaternion',F,Qh); fc(o,'hide_render',-1,F,(t>7.7).astype(float)); o.cycles.use_motion_blur=True
I4=np.eye(4)
def fingers(f): K.update(HK.blend(HK.blend(K.hold,HOLD2,float(s01(4.6,5.8,t[f-1]))),OPEN,float(ok[f-1])),I4,(Rp,cp),float(1-s01(THROW-.05,THROW+.02,t[f-1])))
# ---------- the tongue's ridge line, frame by frame ----------
D=np.load('../gut-journey/work/flesh2.npz'); v=D['v']; ti=np.flatnonzero((np.abs(v[:,0])<.75)&(v[:,1]>2.4)&(v[:,1]<7.75)&(v[:,2]<.4)&(v[:,2]>-4.4)); kb=bpy.data.objects['Flesh'].data.shape_keys
def keyv(n): c=[c for c in kb.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if c.data_path==f'key_blocks["{n}"].value'][0]; return get(c)[1]
JW=keyv('jaw_close'); jw2=JW+cv(t,[(0,.42),(4.4,.40),(5.6,.02),(6.6,-.04),(7.4,0),(22,0)])     # lips parted at first, wide open for the throw
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys and 'jaw_close' in o.data.shape_keys.key_blocks and o.data.shape_keys.animation_data: fc(o.data.shape_keys,'key_blocks["jaw_close"].value',-1,F,jw2)
ta,tb=keyv('tongue_a'),keyv('tongue_b'); vt,kj,ka,kb_=v[ti],D['k_jaw_close'][ti],D['k_tongue_a'][ti],D['k_tongue_b'][ti]; YG=np.linspace(2.8,7.5,48)
def ridge(i):
    p=vt+jw2[i]*kj+ta[i]*ka+tb[i]*kb_; b=np.clip(((p[:,1]-YG[0])/(YG[1]-YG[0])+.5).astype(int),0,47); o=np.full(48,-9.); np.maximum.at(o,b,p[:,2]); return np.convolve(np.pad(o,2,'edge'),np.ones(5)/5,'valid')
RG={i:ridge(i) for i in range(fT-1,int(14.6*FPS))}
# ---------- the tablet's way ----------
W=np.zeros((N,3)); QP=np.zeros((N,3,3)); LAND=THROW+.33; y0=4.35; camy=OL[:,1]
W[:]=hc; QP[:]=Pw; iT=fT-1; iL=int(round(LAND*FPS)); a0=W[iT-1].copy(); v0=(W[iT-1]-W[iT-2])
yy=y0+.42*(1-np.exp(-np.clip(t-LAND,0,9)/.12)); push=camy+cv(t,[(0,2.6),(10,2.55),(11.6,2.6),(12.6,2.9),(13.4,2.6),(14,1.6)]); yy=np.log(np.exp(3*yy)+np.exp(3*push))/3; yy=np.minimum(yy,7.12); yy=gs(yy,3)
def Rfrom(x,up): x=nz(x); y_=nz(np.cross(up,x)); z_=np.cross(x,y_); return np.stack([x,y_,z_],-1)
hop=np.where(t>LAND,.16*np.exp(-(t-LAND)*7)*np.abs(np.sin((t-LAND)*17)),0)
IE=int(13.5*FPS)
for i in range(iL,int(14.5*FPS)):
    r=RG[i]; z=np.interp(yy[i],YG,r); sl=(np.interp(yy[i]+.5,YG,r)-np.interp(yy[i]-.5,YG,r)); yaw=.35+.25*np.sin(t[i]*1.3)+1.6*math.exp(-(t[i]-LAND)*4); x=np.array([np.sin(yaw),np.cos(yaw),sl*np.cos(yaw)]); u=nz(np.array([.10*np.sin(t[i]*2.2),-sl,1.]))
    W[i]=[.10*np.sin(t[i]*.9),yy[i],z+.235+hop[i]]; QP[i]=Rfrom(x,u)
land=W[iL].copy(); QL=Matrix(QP[iL].tolist()).to_quaternion(); Q0=Matrix(QP[iT-1].tolist()).to_quaternion()
for i in range(iT,iL):
    k=(i-iT+1)/(iL-iT+1); W[i]=a0*(1-k)+land*k+[0,0,.75*4*k*(1-k)]; QP[i]=np.array((Q0.slerp(QL,k)).to_matrix())@euler(2*math.pi*k*1.,0,0)
# throat: perched on the tongue root, then over the closed lid and down the gullet
ts=14.1; sway=lambda i:.03*np.sin(t[i]*3.1)
TP=np.array([(13.0,.0,7.02,0),(14.0,.03,7.42,-2.12),(15.2,.03,7.45,-2.18),(16.8,.02,7.46,-2.25),(17.7,.02,7.60,-2.75),(18.35,.0,8.05,-3.45),(18.9,.0,8.75,-3.90),(19.4,.0,9.40,-4.32),(19.9,.0,9.92,-5.15),(20.5,.0,10.12,-6.6),(21.2,.0,10.18,-8.4),(22,.0,10.2,-10.4)]); i0=int(13.0*FPS); TP[0,1:]=W[i0]
j=np.arange(i0,N); W[j]=cv(t[j],TP); W[:]=np.where((t>12.6)[:,None]&(t<13.5)[:,None],gs(W,3),W)
AX=nz(cv(t,[(13.0,.5,1,-.25),(14.2,.75,.8,-.55),(16.8,.55,.8,-.75),(17.7,.2,.7,-.8),(18.4,.05,.8,-.55),(19.3,0,.85,-.55),(19.9,0,.35,-1),(20.6,0,.05,-1),(22,0,.03,-1)])); UP=nz(cv(t,[(13.0,0,.2,1),(14.2,.0,.85,.65),(17.7,0,.75,.6),(18.4,0,.55,.85),(19.3,0,.5,.9),(19.9,0,1,.3),(22,0,1,0)]))
QA=quats(np.array([QP[i] if i<i0 else Rfrom(AX[i],UP[i]) for i in range(N)])); QA=np.where((t>12.4)[:,None],nz(gs(QA,5)),QA); QA=nz(QA)
pl.rotation_mode='QUATERNION'; fcs(pl,'location',F,W); fcs(pl,'rotation_quaternion',F,QA); fc(pl.data.materials[0].node_tree,'nodes["wet"].outputs[0].default_value',-1,F,s01(LAND,LAND+2.2,t))
# ---------- camera ----------
ph=np.radians(cv(t,[(0,-20),(1.6,-4),(2.6,8),(3.5,30),(4.3,92),(5.1,158),(5.6,164),(6.6,166),(22,176)])); ds=cv(t,[(0,7.6),(1.6,6.4),(2.9,5.6),(3.6,6.2),(4.3,8.0),(5.1,8.4),(5.8,7.2),(6.6,5.2),(22,5)]); hz=cv(t,[(0,1.9),(1.6,1.2),(2.9,.7),(3.6,.9),(4.3,1.6),(5.1,1.5),(5.8,1.0),(6.6,1.3),(22,1)])
ct=gs(hc,6); C1=ct+np.stack([ds*np.sin(ph),ds*np.cos(ph),hz],1); C1=gs(C1,3)
w=s01(5.9,7.35,t)[:,None]; C=C1*(1-w)+OL*w
T1=ct+cv(t,[(0,.15,0,-.10),(3.4,.1,0,0),(4.6,0,0,0),(5.6,0,2.5,.25),(6.6,0,4,.3),(22,0,4,.3)]); TT=OL+OF*4.; mt=.42*s01(7.2,8.4,t)[:,None]*(1-s01(12.9,14.0,t))[:,None]; Lk=TT*(1-mt)+(W*1.)*mt; LK=T1*(1-w)+Lk*w
# above the swallow
C3=cv(t,[(13.2,*OL[int(13.2*FPS)]),(14.3,.25,8.55,-.30),(15.3,.10,9.30,-.78),(17.,.0,9.42,-.95),(18.4,.0,9.45,-1.15),(19.1,.0,9.50,-1.75),(19.8,.0,9.62,-2.95),(20.4,.0,9.82,-4.30),(21.0,.0,10.02,-5.85),(22,.02,10.12,-8.1)]); L3=cv(t,[(13.2,*(LK[int(13.2*FPS)])),(14.3,.1,8.2,-4.2),(15.3,0,8.28,-5.6),(17,0,8.30,-5.7),(18.4,0,8.50,-5.4),(19.1,0,8.95,-5.4),(19.8,0,9.55,-6.0),(20.4,0,9.95,-7.6),(21,0,10.12,-9.6),(22,.02,10.15,-12)])
w3=s01(13.0,14.2,t)[:,None]; C=C*(1-w3)+C3*w3; LK=LK*(1-w3)+L3*w3; rs=np.random.default_rng(8); hh=gs(rs.standard_normal((N,3)),9); hh/=hh.std(0); C=gs(C,2.2)+hh*.012; LK=gs(LK,3)
fw=nz(LK-C); sp=np.clip(-fw[:,2],-1,1); up=np.stack([0*sp,np.clip(sp,0,1),np.sqrt(np.clip(1-sp**2,0,1))],1); up=np.where((t<6.6)[:,None],nz(np.array([[0,0,1.]])*(1-w)+up*w),up); rl=.012*np.sin(t*1.1)+.02*np.sin(ph)*(1-w[:,0]); M=lookat(fw,up); cr,sr=np.cos(rl),np.sin(rl); M=np.stack([M[:,:,0]*cr[:,None]+M[:,:,1]*sr[:,None],-M[:,:,0]*sr[:,None]+M[:,:,1]*cr[:,None],M[:,:,2]],-1)
fcs(cam,'location',F,C); fcs(cam,'rotation_quaternion',F,quats(M))
olens=np.interp(TM,[-3,-.5,2.2,6,8,9.7,11],[18.6,18.8,20.3,20,19,20.5,17]); lens=cv(t,[(0,40),(2.9,38),(4.3,31),(5.4,25),(7.2,18.8),(22,18.8)]); lens=np.where(t<7.2,lens,olens); lens=gs(lens,4); fc(cam.data,'lens',-1,F,lens)
dp=np.einsum('ni,ni->n',W-C,fw); dh=np.einsum('ni,ni->n',hc-C,fw); foc=np.where(t<THROW,dh-.25,np.clip(dp,1.2,6)); foc=gs(foc,3); foc=foc*(1-s01(13.2,14.4,t))+3.6*s01(13.2,14.4,t); rad=cv(t,[(0,.075),(3.0,.065),(4.6,.11),(5.6,.09),(6.6,.035),(7.6,.008),(9,.004),(22,.002)]); cam.data.dof.use_dof=True; fc(cam.data,'dof.focus_distance',-1,F,foc); fc(cam.data,'dof.aperture_fstop',-1,F,lens/1000/(2*rad))
# ---------- the swallow ----------
fl=bpy.data.objects['Flesh']; ZW=np.load('work/swallow.npz'); n=len(fl.data.vertices); base=np.empty(n*3,'f4'); fl.data.vertices.foreach_get('co',base); base=base.reshape(-1,3); g=s01(16.75,17.75,t)
wk=dict(fold1=np.interp(g,[0,1/3,2/3,1],[0,1,0,0]),fold2=np.interp(g,[0,1/3,2/3,1],[0,0,1,0]),fold3=np.interp(g,[0,1/3,2/3,1],[0,0,0,1]),lift=s01(16.55,17.55,t))
for k_,val in wk.items():
    b=base.copy(); b[ZW['i']]+=ZW[k_]; q=fl.shape_key_add(name=k_); q.slider_min=-1; q.slider_max=2; q.data.foreach_set('co',b.ravel()); fc(fl.data.shape_keys,f'key_blocks["{k_}"].value',-1,F,val+.02*np.sin(t*9)*0)
idle=.10+.05*np.sin(t*2.2); fc(fl.data.shape_keys,'key_blocks["cords_close"].value',-1,F,idle*(1-s01(16.35,16.8,t))+s01(16.35,16.8,t)); fc(fl.data.shape_keys,'key_blocks["false_close"].value',-1,F,s01(16.45,17.0,t)); fc(fl.data.shape_keys,'key_blocks["squeeze"].value',-1,F,.15*np.sin(t*2.6)*(t>12)+.8*np.exp(-((t-18.0)/.5)**2))
# ---------- light on the hand: a cold window, a warm bedside lamp; the room far out of focus ----------
gr=bpy.data.collections.new('HandLit'); [gr.objects.link(o) for o in (*hands,pl)]
def lamp(name,e,size,col,off,at=(0,0,0)):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.color=col; o=bpy.data.objects.new(name,l); s.collection.objects.link(o); o.visible_camera=False; o.rotation_mode='QUATERNION'; p=ct+off; fcs(o,'location',F,p); fcs(o,'rotation_quaternion',F,quats(lookat(nz(ct+np.array(at)-p),np.tile([0,0,1.],(N,1))))); o.light_linking.receiver_collection=gr; fc(l,'energy',-1,F,e*(1-s01(6.9,7.7,t))); return o
fr_=s01(3.4,4.9,t)[:,None]
lamp('KeyCold',760,4.5,(.70,.85,1.),np.array([[6.,8.5,4.8]])*(1-fr_)+np.array([[7.,-6.5,8.]])*fr_)
lamp('RimWarm',260,1.6,(1,.60,.30),np.array([[-6.,-5.,3.5]])*(1-fr_)+np.array([[-6.5,4.5,4.]])*fr_)
lamp('Under',130,3.,(.75,.80,1.),np.array([[3.,6.,-6.]])*(1-fr_)+np.array([[2.,-7.,-5.]])*fr_)
def card(name,p,w_,h_,col,e):
    m=bpy.data.meshes.new(name); x,y,z=p; m.from_pydata([(x-w_,y,z-h_),(x+w_,y,z-h_),(x+w_,y,z+h_),(x-w_,y,z+h_)],[],[(0,1,2,3)]); o=bpy.data.objects.new(name,m); s.collection.objects.link(o); q=HK.NT(name); m.materials.append(q.out(q.n('ShaderNodeEmission',{0:(*col,1),1:e}).outputs[0])); o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=o.visible_volume_scatter=False
for i,(x,z) in enumerate(((-16,17),(-5,17),(-16,2),(-5,2))): card(f'Win{i}',(x,-95,z),4.6,6.6,(.20,.36,.60),.50)
card('LampShade',(23,-80,-3),5.5,4.5,(1,.42,.12),.9); card('Table',(18,-86,-16),16,3.,(.35,.13,.05),.12)
nr=s01(18.6,19.6,t)
for i,(a_,b_) in enumerate(((.42,.09),(.55,-.07),(.10,.02))): fc(bpy.data.objects['Lamp'],'location',i,F,a_+(b_-a_)*nr)
for i,(a_,b_) in enumerate(((-.35,-.10),(-.15,-.08),(.25,.02))): fc(bpy.data.objects['Fill'],'location',i,F,a_+(b_-a_)*nr)
np.savez('work/cam_a.npz',C=C,M=M,lens=lens,foc=foc,pill=W,q=QA)
dy=bpy.data.objects['Daylight']; dy.visible_camera=False; bpy.data.objects['Bedside'].visible_camera=False
FX,FZ,FH=6.5,.2,8.
# the face melts into the dark before its cut edge
fm=bpy.data.objects['Face'].data.materials[0].copy(); bpy.data.objects['Face'].data.materials[0]=fm; q=fm.node_tree; on=[n for n in q.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=on.inputs[0].links[0].from_socket; geo=q.nodes.new('ShaderNodeNewGeometry'); sx=q.nodes.new('ShaderNodeSeparateXYZ'); q.links.new(geo.outputs['Position'],sx.inputs[0])
def nd(op,a,b):
    m=q.nodes.new('ShaderNodeMath'); m.operation=op
    for i,v_ in enumerate((a,b)):
        if hasattr(v_,'links'): q.links.new(v_,m.inputs[i])
        else: m.inputs[i].default_value=v_
    return m.outputs[0]
rr=nd('SQRT',nd('ADD',nd('POWER',nd('ABSOLUTE',nd('DIVIDE',sx.outputs[0],FX),0.),2.4),nd('POWER',nd('ABSOLUTE',nd('DIVIDE',nd('SUBTRACT',sx.outputs[2],FZ),FH),0.),2.4)),0.); mr=q.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.62; mr.inputs[2].default_value=.97; q.links.new(rr,mr.inputs[0]); mx=q.nodes.new('ShaderNodeMixShader'); em=q.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=0; q.links.new(mr.outputs[0],mx.inputs[0]); q.links.new(src,mx.inputs[1]); q.links.new(em.outputs[0],mx.inputs[2]); q.links.new(mx.outputs[0],on.inputs[0])
s.cycles.sample_clamp_indirect=3
def cb(f):
    if t[f-1]<7.75: fingers(f)
if __name__=='__main__':
    a=sys.argv[1:]; render(s,a[0],a[1],a[2],frames(a[3:]),cb)
