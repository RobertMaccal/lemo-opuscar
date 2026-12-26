"""Part two of the shot: duodenum -> papilla -> gallbladder -> liver -> back -> small bowel -> colon -> out. Same clock and same camera as scene.py up to 29.4 s. -> journey2.blend"""
import re,gut2 as g2,sys
_src=open('scene.py').read(); _st=open('stomach.py').read()
exec(_src.split('flesh=mesh(')[0]); N0=N; DUR=73.; N=int(FPS*DUR)
MESH={n:mesh(n,f'work/{n}.npz',dict(col='col',aux='aux')) for n in('Papilla','Duct','Gallbladder','Lobule','Small','Colon')}; guts=list(MESH.values())
exec(_src[_src.index('# ---------- materials'):_src.index('for o,m in((flesh,FM)')])
LM=FM.copy(); LM.name='Liver'; _n=LM.node_tree; _p=[q for q in _n.nodes if q.type=='BSDF_PRINCIPLED'][0]; _a=[q for q in _n.nodes if q.type=='SEPARATE_COLOR' or q.bl_idname=='ShaderNodeSeparateColor'][0]; _m=_n.nodes.new('ShaderNodeMath'); _m.operation='MULTIPLY'; _m.name='Pulse'; _m.inputs[1].default_value=.5; _n.links.new(_a.outputs[1],_m.inputs[0]); _n.links.new(_m.outputs[0],_p.inputs['Emission Strength']); _p.inputs['Emission Color'].default_value=(.45,.9,.05,1)
for o in guts:
    o.data.materials.append(LM if o.name=='Lobule' else GM if o.name=='Colon' else FM); v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); o.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',v)
T=np.arange(N)/FPS
exec(_src[_src.index('def curve(k)'):_src.index('key=dict(')]); exec(_src[_src.index('def fc(ob_id'):_src.index('for o in(flesh,teeth,*ST)')])
# ---------- camera ----------
from scipy.ndimage import gaussian_filter1d as gf
exec(re.search(r'WP=np\.array\(\[.*?\]\]\)',_src,re.S).group(0)); PC,TIP,w_=g2.PC,g2.TIP,g2._w; cen=g2._c
def route(pts,sm=.35,step=.03):                    # smooth 3-D curve by arc length
    pts=np.array(pts); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; k=np.r_[True,np.diff(L)>1e-6]; pts,L=pts[k],L[k]; u=np.arange(0,L[-1],step); q=np.stack([PchipInterpolator(L,pts[:,i])(u) for i in range(3)],1); q2=gf(q,sm/step,axis=0,mode='nearest'); f=np.clip(np.minimum(u,u[-1]-u)/(3*sm),0,1)[:,None]; return u,q*(1-f)+q2*f
bl=lambda s:g2.at(g2.BL,s); cy=lambda s:g2.at(g2.CY,s)
A=list(bl(np.arange(300,g2.S_CY-.7,.3))); B1=list(cy(np.arange(400.9,406.2,.3))); GBL=[(-10.95,5.75,-41.0),(-11.45,4.9,-42.0),(-12.0,4.0,-42.7),(-12.45,3.35,-42.4),(-12.25,3.5,-41.7),(-11.6,4.6,-40.95),(-10.75,6.15,-39.95)]; B2_=list(cy(np.arange(404.9,400.8,-.3))); HE=list(bl(np.arange(g2.S_CY+.9,331,.3)))
R1=route([TIP-.5*w_]+A+B1+GBL+B2_+HE,.28); R2=route([TIP-.5*w_]+list(bl(np.arange(300,331,.3))),.28); R3=route(list(g2.at(g2.G,np.arange(134.6,g2.S_IL,.4)))+[(-11.2,2.85,-72.1),(-12.4,2.85,-72.3),(-13.1,2.8,-71.4),(-13.05,2.95,-69.6)]+list(g2.at(g2.CO,np.arange(612,g2.S_END,.4)))+[(0,8.9,-92),(0,8.9,-97)],.5)
near=lambda R,p:R[0][np.argmin(((R[1]-np.array(p))**2).sum(1))]
def tb(R,rows): r=np.array(rows,float); return gf(PchipInterpolator(r[:,0],r[:,1])(np.clip(T,r[0,0],r[-1,0])),4,mode='nearest')
def smp(R,s): 
    e=R[1][-1]-R[1][-5]; e/=np.linalg.norm(e); return np.stack([np.interp(s,R[0],R[1][:,i]) for i in range(3)],1)+np.maximum(s-R[0][-1],0)[:,None]*e
iGB=near(R1,GBL[2]); iN=float(R1[0][np.argmin(np.where(R1[0]<iGB,((R1[1]-np.array((-9.9,7.6,-39.2)))**2).sum(1),99))]); L1=R1[0][-1]; iJ2=L1-(331-g2.S_CY); iLO=L1-(331-g2.S_LO)
ts0,ts1,ts2,ts3=35.2,48.6,51.6,52.6
s1=tb(R1,[(ts0-.4,0),(35.8,1.5),(37.1,6.6),(38.5,iN-4.9),(39.6,iN),(40.6,iGB-1.4),(41.7,iGB+.3),(42.9,iGB+3.0),(44.2,iJ2-.3),(45.6,iLO-1.2),(46.6,iLO+2.0),(48.2,L1-3.6),(48.9,L1-3.3)]); l1=curve([(35,1.2),(38.6,.9),(39.6,1.3),(41.2,.9),(42.5,.9),(43.6,.8),(45,1.4),(46.5,2.4),(49,2.6)])
L2=R2[0][-1]; s2=tb(R2,[(48.2,L2-3.6),(48.9,L2-3.3),(49.5,L2-7),(50.3,L2*.45),(51.1,1.7),(51.7,.1),(52.2,0)])
i3=lambda s:near(R3,g2.at(g2.G,np.array([s]))[0]) if s<300 else near(R3,g2.at(g2.CO,np.array([s]))[0])
iV=i3(g2.S_IL-.3); iA=i3(g2.S_AN)
s3=tb(R3,[(52.3,.4),(53.3,i3(139)),(55.2,i3(147)),(57.2,i3(165)),(58.8,i3(184)),(60.2,iV-6),(61.2,iV-1.9),(61.9,iV+.2),(62.8,iV+3.6),(63.8,i3(617)),(66.0,i3(641)),(68.4,i3(672)),(69.8,i3(692)),(71.0,iA-6.5),(72.2,iA-1.6),(72.9,iA+1.4),(73.5,iA+5)]); l3=curve([(52,2.4),(60,2.),(61.9,1.6),(63.2,2.2),(65,3.8),(70,3.8),(72,3.),(73.5,3)])
rowsA=[r for r in WP.tolist() if r[0]<31.2]+[[31.9,-9.72,10.72,-45.0,-9.65,11.1,-49.],[32.7,-10.25,10.85,-46.9,*PC],[33.6,-10.55,10.72,-48.55,*PC],[34.4,-10.52,10.75,-49.7,*(PC+.2*w_)],[35.1,*(TIP-.52*w_),*bl(np.array([301.3]))[0]],[36,*TIP,*bl(np.array([302.3]))[0]]]
W2=np.array(rowsA); PA=gf(np.stack([PchipInterpolator(W2[:,0],W2[:,i])(np.clip(T,0,36)) for i in range(1,7)],1),5,axis=0,mode='nearest'); FA=PA[:,3:]-PA[:,:3]
def dirs(R,s,l): d=smp(R,s+l)-smp(R,s); return d
P1,F1=smp(R1,s1),dirs(R1,s1,l1); P2,F2=smp(R2,s2),dirs(R2,s2,np.interp(s2,[0,2,8],[1.2,1.0,1.4])*np.where(T<49.5,1.5,1)); P3,F3=smp(R3,s3),dirs(R3,s3,l3)
nz=lambda d:d/np.linalg.norm(d,axis=1,keepdims=True)
W3=np.array([[51.3,*(TIP-.45*w_),*PC],[51.9,*(cen-.52*w_+np.array([0,0,.15])),*(PC+.1*w_)],[52.6,-10.3,10.85,-50.35,-9.7,11.0,-52.2],[53.4,-9.95,10.98,-51.9,-9.4,10.8,-54.4],[54,-9.8,10.95,-52.8,-9,10.6,-55]]); PT=np.stack([PchipInterpolator(W3[:,0],W3[:,i])(np.clip(T,51.3,54)) for i in range(1,7)],1); FT=PT[:,3:]-PT[:,:3]
ss=lambda a,b:(lambda x:x*x*(3-2*x))(np.clip((T-a)/(b-a),0,1))[:,None]
POS=PA[:,:3]; DIR=nz(FA)
for (a,b),(p_,f_) in (((34.95,35.7),(P1,F1)),((48.55,48.75),(P2,F2)),((51.35,51.75),(PT[:,:3],FT)),((52.7,53.9),(P3,F3))): k=ss(a,b); POS=POS*(1-k)+p_*k; DIR=nz(DIR*(1-k)+nz(f_)*k)
q=ss(33.5,34.8); POS=POS*(1-q)+gf(POS,1.5,axis=0)*q; q=ss(40.7,41.5)*(1-ss(42.1,42.9))*.62; DIR=nz(DIR*(1-q)+nz(np.array([-12.3,3.0,-44.4])-POS)*q); q=ss(37,38)*(1-ss(45,46)); DIR=nz(DIR*(1-q)+gf(DIR,10,axis=0,mode='nearest')*q); q=ss(35,36); DIR=nz(DIR*(1-q)+gf(DIR,4.5,axis=0,mode='nearest')*q)
rng=np.random.default_rng(2); hh=gf(rng.standard_normal((288,3)),7,axis=0); hh/=hh.std(0); h2=gf(rng.standard_normal((N0,3)),9,axis=0); h2/=h2.std(0); h3=gf(np.random.default_rng(3).standard_normal((N,3)),9,axis=0); h3/=h3.std(0); k=np.clip((np.arange(N)-740)/20,0,1)[:,None]; h2=np.r_[h2,np.zeros((N-N0,3))]; hh=(h2*(1-k)+h3*k)*.8
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); col.objects.link(cam); sc.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.01; cd.clip_end=100; cam.rotation_mode='QUATERNION'; Q=[]; pq=None; pu=None; I0=250
for i in range(N):
    f=(Vector(DIR[i])*(np.linalg.norm(FA[i]) if T[i]<34 else 2.5)+Vector(hh[i]*.02)).normalized(); pitch=math.asin(max(-1,min(1,-f.z))); u=Vector((0,math.sin(pitch),math.cos(pitch)))
    if i>=250: w=Vector((0,0,1)); k=.035*(1-abs(f.z)); u=(pu*(1-k)+w*k) if i>400 else (pu*.9+u*.1)
    r=f.cross(u).normalized(); u=r.cross(f); pu=u.copy(); q=(Matrix((r,u,-f)).transposed().to_4x4()@Matrix.Rotation(.004*hh[i,2],4,'Z')).to_quaternion()
    if pq and pq.dot(q)<0: q=-q
    pq=q; Q.append(list(q))
Q=np.array(Q); [fc(cam,'location',i,POS[:,i]) for i in range(3)]; [fc(cam,'rotation_quaternion',i,Q[:,i]) for i in range(4)]; P=np.c_[POS,POS+DIR]
np.savez('work/cam2.npz',pos=POS,dir=DIR)
fc(cd,'lens',-1,curve([(0,17),(28,17),(32.5,16),(33.6,17.5),(35,17.5),(36,15),(39,15),(40.2,14.5),(43,14.5),(44.5,15.5),(46.5,14.5),(49,14.5),(51.5,16),(53,17),(60,17),(62,15.5),(70,15.5),(73.5,16)]))
cd.dof.use_dof=True; cd.dof.aperture_fstop=22.; fc(cd,'dof.focus_distance',-1,curve([(28,2.5),(30,3),(32.5,3),(34,1.7),(35,1.),(36.5,1.3),(39,1.2),(40.5,2),(43,1.2),(45.5,1.2),(47,2.8),(49,2.5),(50.5,1.2),(52,1.5),(54,2.5),(60,2.5),(62,4),(70,5),(72,2.5),(73.5,4)]))
# ---------- light ----------
exec(_src[_src.index('def light('):_src.index("lamp=linear(")])
off=curve([(0,1),(29.6,1),(30.4,1.45),(32.5,1.42),(34.2,1.2),(34.9,.35),(35.6,.36),(36.6,.60),(39.0,.55),(39.7,.8),(40.4,1.5),(42.2,1.5),(43.1,.6),(43.6,.55),(45.2,.45),(45.8,.5),(46.6,2.),(48.7,2.2),(49.0,.9),(49.3,.55),(50.9,.5),(51.3,.25),(51.7,.7),(52.4,1.2),(60.5,1.2),(61.2,.7),(62.0,.8),(63,3),(70.5,3),(72.0,1.),(72.8,.8),(73.5,1)])
lamp=linear(light('Lamp','SPOT',1.,(1,.93,.88),.10,cam,(.42,.55,.10),(-.10,.07,0),spot_size=math.radians(96),spot_blend=1.)); fc(lamp.data,'spot_size',-1,np.radians(curve([(29,88),(31.5,88),(34,96)]))); fc(lamp.data,'shadow_soft_size',-1,.10*np.clip(off,.2,2)**curve([(30,0),(33,1)]))
fc(lamp.data,'energy',-1,curve([(0,62),(28.8,62),(30,80),(32.5,80),(33.6,62),(34.6,40),(35.3,34),(36.2,46),(38.8,40),(39.7,46),(40.6,66),(42.0,62),(43.2,42),(45.0,36),(45.8,40),(46.6,95),(48.4,130),(48.9,90),(49.4,42),(50.9,38),(51.5,40),(52.4,66),(55,84),(60.4,84),(61.2,60),(61.8,120),(62.6,190),(64,210),(69.5,200),(71.2,150),(72.2,60),(73.5,40)]))
for i_,b_ in enumerate((.22,.27,.04)): fc(lamp,'location',i_,b_*off)
fill=light('Fill','POINT',1.,(1,.55,.50),.25,cam); [fc(fill,'location',i_,b_*np.minimum(off,1.3)) for i_,b_ in enumerate((-.14,-.12,.03))]; fc(fill.data,'energy',-1,3*np.clip(off,.12,2)); fc(fill.data,'shadow_soft_size',-1,.25*np.clip(off,.15,1))
gl=linear(light('Bile','POINT',12,(1,.62,.14),.5,None,(-9.9,11,-51.5))); fc(gl.data,'energy',-1,curve([(29,12),(31.4,12),(33,2),(52,2),(53,0)]))
linear(light('GBglow','POINT',16,(1,.80,.22),.5,None,(-12.2,4.6,-41.2))); linear(light('Vein','POINT',60,(1,.10,.05),.5,None,(-17.3,5.9,-24.9))); linear(light('Lob','POINT',22,(.8,1,.25),.8,None,(-14.6,8.3,-26.6)))
ex=light('Exit','AREA',1.,(1,.97,.92),2.4,None,(0,8.9,-93.),(math.pi,0,0)); fc(ex.data,'energy',-1,curve([(69,0),(71.2,60),(72.2,900),(73.5,2600)]))
# ---------- muscle rings ----------
exec(_st[:_st.index('camS=np.array')].replace('SA=gut.S_LES; ',''))
exec(_st[_st.index('def ring('):_st.index("ring('UES'")]); SP=gut.S_PYL
wv=lambda p,q=0:np.sin(2*np.pi*T/p+q)
ring('Duo',one*(SP+8.5)+.8*wv(2.4),.8,(.30+.15*wv(2.4,1))*curve([(0,1),(30.6,1),(31.8,0)])); ring('Pap',one*300.1,.55,curve([(0,.93),(32.6,.93),(33.0,.70),(33.35,.92),(33.9,.86),(34.8,0),(51.9,0),(52.6,.85)]))
cs3=np.interp(s3,R3[0],np.where(R3[0]<=iV,g2.G[2][[np.argmin(((g2.G[0][:,:3]-p)**2).sum(1)) for p in R3[1]]],206.)); cc3=np.array([g2.CO[2][np.argmin(((g2.CO[0][:,:3]-p)**2).sum(1))] for p in POS])
ring('SbA',cs3+4.6+1.0*wv(2.1),1.0,(.34+.22*wv(2.1,2))*curve([(52.5,0),(54,1),(59.6,1),(60.4,0)])); ring('Valve',one*(g2.S_IL-.35),.75,curve([(0,.94),(60.6,.94),(60.85,.80),(61.1,.92),(61.75,-.25),(63,-.2)]))
ring('CoA',cc3+9.+1.5*wv(3.),1.7,(.30+.15*wv(3.,1))*curve([(63,0),(64,1),(68,1),(69,0)])); ring('Anal',one*(g2.S_AN+1.2),1.25,curve([(0,.95),(71.3,.95),(71.55,.86),(71.75,.93),(72.5,-.25),(73.5,-.6)]))
exec(_st[_st.index('sv=gn.nodes.new'):_st.index('for o in(flesh,*guts)')]); [o.modifiers.new('Squeeze','NODES').__setattr__('node_group',gn) for o in guts if o.name not in('Lobule','Gallbladder')]
# ---------- villi: a velvet of fingers on the small bowel ----------
n_,k_=6,8; z_=np.linspace(0,1,n_); R_=np.array([.030,.031,.030,.027,.019,.002]); V_=np.stack([np.concatenate([R_[i]*np.cos(np.arange(k_)*2*np.pi/k_)+.012*z_[i]**2 for i in range(n_)]),np.concatenate([R_[i]*np.sin(np.arange(k_)*2*np.pi/k_)*.7 for i in range(n_)]),np.repeat(z_*.155,k_)],1)
vm=bpy.data.meshes.new('Villus'); vm.from_pydata(V_.tolist(),[],[(i*k_+j,i*k_+(j+1)%k_,(i+1)*k_+(j+1)%k_,(i+1)*k_+j) for i in range(n_-1) for j in range(k_)]); vm.polygons.foreach_set('use_smooth',[True]*len(vm.polygons)); a=vm.color_attributes.new('col','FLOAT_COLOR','POINT'); zz=np.repeat(z_,k_)[:,None]; a.data.foreach_set('color',np.c_[np.array([.52,.12,.10])*(1-zz)+np.array([.84,.38,.30])*zz,np.ones(len(zz))].astype('f4').ravel())
VM=NT('Villus'); vp=VM.n('ShaderNodeBsdfPrincipled',{'Base Color':VM.n('ShaderNodeAttribute',attribute_name='col').outputs[0],'Roughness':.38,'Coat Weight':.8,'Coat Roughness':.12}); out(VM,vp.outputs[0]); vm.materials.append(VM.m); vo=bpy.data.objects.new('Villus',vm); col.objects.link(vo); vo.hide_render=True; vo.location=(0,0,50)
vg=bpy.data.node_groups.new('Villi','GeometryNodeTree'); vg.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); vg.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); nn=vg.nodes.new; ln=vg.links.new
I_=nn('NodeGroupInput'); O_=nn('NodeGroupOutput'); D_=nn('GeometryNodeDistributePointsOnFaces'); D_.distribute_method='RANDOM'; na=nn('GeometryNodeInputNamedAttribute'); na.data_type='FLOAT'; na.inputs[0].default_value='s'; mr=nn('ShaderNodeMapRange'); ln([o for o in na.outputs if o.enabled][0],mr.inputs[0]); [mr.inputs.__getitem__(i).__setattr__('default_value',float(x)) for i,x in((1,g2.S_J-4.),(2,g2.S_J),(3,0),(4,270))]
mr2=nn('ShaderNodeMapRange'); ln([o for o in na.outputs if o.enabled][0],mr2.inputs[0]); [mr2.inputs.__getitem__(i).__setattr__('default_value',float(x)) for i,x in((1,g2.S_IL-2.2),(2,g2.S_IL-.8),(3,1),(4,0))]; mu=nn('ShaderNodeMath'); mu.operation='MULTIPLY'; ln(mr.outputs[0],mu.inputs[0]); ln(mr2.outputs[0],mu.inputs[1])
ln(I_.outputs[0],D_.inputs[0]); ln(mu.outputs[0],D_.inputs['Density']); oi=nn('GeometryNodeObjectInfo'); oi.inputs[0].default_value=vo; IP=nn('GeometryNodeInstanceOnPoints'); ln(D_.outputs[0],IP.inputs[0]); ln(oi.outputs['Geometry'],IP.inputs['Instance'])
rr=nn('FunctionNodeRandomValue'); rr.data_type='FLOAT_VECTOR'; rr.inputs[0].default_value=(-.38,-.38,-3.14); rr.inputs[1].default_value=(.38,.38,3.14); er=nn('FunctionNodeEulerToRotation'); ln(rr.outputs[0],er.inputs[0]); rt=nn('FunctionNodeRotateRotation'); rt.rotation_space='LOCAL'; ln(D_.outputs['Rotation'],rt.inputs[0]); ln(er.outputs[0],rt.inputs[1]); ln(rt.outputs[0],IP.inputs['Rotation'])
rs=nn('FunctionNodeRandomValue'); rs.data_type='FLOAT'; fl=[i for i in rs.inputs if i.enabled]; fl[0].default_value=.65; fl[1].default_value=1.25; ln([o for o in rs.outputs if o.enabled][0],IP.inputs['Scale']); J_=nn('GeometryNodeJoinGeometry'); ln(IP.outputs[0],J_.inputs[0]); ln(I_.outputs[0],J_.inputs[0]); ln(J_.outputs[0],O_.inputs[0]); [MESH[k].modifiers.new('Villi','NODES').__setattr__('node_group',vg) for k in('Small','Papilla')]
# ---------- things in the way ----------
exec(_st[_st.index('# ---- food'):_st.index('def keyed(')]); exec(_st[_st.index('def fcs('):_st.index('foods=[]')]); rf=np.random.default_rng(12)
def put_(name,m,p,sc_,rot): o=bpy.data.objects.new(name,m); col.objects.link(o); o.location=p; o.scale=(sc_,)*3 if np.isscalar(sc_) else sc_; o.rotation_euler=rot; return o
def cloud(nm,pts,rad,cols,mat,k=2):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=k,radius=1.); V=np.array([q.co for q in b.verts]); F=np.array([[q.index for q in f_.verts] for f_ in b.faces]); b.free(); n=len(pts); U=V[None]*rad[:,None,None]*rf.uniform(.5,1.3,(n,1,3)); U*=1+.3*MM.n3((V[None]+np.arange(n)[:,None,None]*1.7).reshape(-1,3),1.).reshape(n,-1,1); U+=pts[:,None]
    m=bpy.data.meshes.new(nm); m.from_pydata(U.reshape(-1,3).tolist(),[],(F[None]+np.arange(n)[:,None,None]*len(V)).reshape(-1,3).tolist()); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); a=m.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.repeat(cols,len(V),0),np.ones(n*len(V))].astype('f4').ravel()); m.materials.append(mat); o=bpy.data.objects.new(nm,m); col.objects.link(o); return o
from scipy.spatial import cKDTree
KP=cKDTree(POS[int(31*FPS):]); 
def inside(F_,lo,hi,n,wall,near_):
    o_=[]
    while len(o_)<n: q=rf.uniform(lo,hi,(6000,3)); q=q[F_(q)>wall]; o_+=list(q[KP.query(q)[0]>near_])
    return np.array(o_[:n])
pal=np.array([[.62,.50,.10],[.42,.30,.05],[.66,.58,.30],[.30,.28,.04]])
sp1=cloud('BileSpecks',inside(g2.f_bile,(-14,1.5,-49),(-2.5,13,-29.5),900,.04,.07),rf.lognormal(-4.3,.5,900).clip(.005,.045),pal[rf.integers(0,4,900)],FO.m)
def stone(seed):
    import bmesh
    r=np.random.default_rng(seed); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=5,radius=1.); V=np.array([q.co for q in b.verts]); F=[[q.index for q in f_.verts] for f_ in b.faces]; b.free(); n=r.standard_normal((9,3)); n/=np.linalg.norm(n,axis=1,keepdims=True); d=r.uniform(.68,.92,9); a=V@n.T; k=np.min(np.where(a>.05,d/np.maximum(a,.05),9),1); rad=-np.log(np.exp(-14*np.minimum(k,3))+np.exp(-14*1.))/14; U=V*rad[:,None]*(1+.035*MM.n3(V+seed,2.5)[:,None]+.012*MM.n3(V+seed,9)[:,None])
    C=np.array([[.50,.33,.07],[.36,.20,.04],[.58,.46,.17],[.20,.12,.03]])[seed%4]*(1+.22*MM.n3(V+seed,3)[:,None]+.12*MM.n3(V+seed,8)[:,None]); m=bpy.data.meshes.new('Stone'); m.from_pydata(U.tolist(),[],F); m.polygons.foreach_set('use_smooth',[True]*len(F)); m.color_attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.clip(C,.01,1),np.ones(len(C))].astype('f4').ravel()); m.materials.append(FO.m); return m
SM=[stone(i) for i in range(6)]; stones=[]; pl=[]
for z0 in np.linspace(-44.6,-41.6,6000):           # pile them up from the bottom
    p=np.array([rf.uniform(-13.4,-9.8),rf.uniform(2,6.6),z0]); r_=rf.choice([.20,.27,.36,.46],p=[.15,.25,.33,.27]); f=g2.f_bile(p[None])[0]
    if not(.72*r_<f<1.5*r_) or KP.query(p)[0]<r_+.30 or any(np.linalg.norm(p-q)<.86*(r_+s_) for q,s_ in pl): continue
    pl.append((p,r_)); stones.append(put_('Stone',SM[len(pl)%6],p,r_,rf.uniform(0,6.28,3)))
    if len(pl)>34: break
print('stones',len(pl))
# red cells streaming to the central vein
th_=np.linspace(0,np.pi*2,20,endpoint=False); rr_=np.array([0,.3,.55,.75,.9,1.,.93,.78,.55,.3,0]); hz_=np.array([.07,.09,.16,.21,.18,0,-.18,-.21,-.16,-.09,-.07]); RV=np.stack([np.outer(rr_,np.cos(th_)),np.outer(rr_,np.sin(th_)),np.repeat(hz_[:,None],20,1)],-1).reshape(-1,3); rm=bpy.data.meshes.new('RBC'); rm.from_pydata(RV.tolist(),[],[(i*20+j,i*20+(j+1)%20,(i+1)*20+(j+1)%20,(i+1)*20+j) for i in range(10) for j in range(20)]); rm.polygons.foreach_set('use_smooth',[True]*200)
RM=NT('RBC'); out(RM,RM.n('ShaderNodeBsdfPrincipled',{'Base Color':(.42,.014,.010,1),'Roughness':.32,'Subsurface Weight':.3,'Subsurface Radius':(.12,.02,.01),'Subsurface Scale':1.,'Coat Weight':.8,'Coat Roughness':.1},subsurface_method='BURLEY').outputs[0]); rm.materials.append(RM.m); rbc=[]
f_l=lambda p:-gut.tube(p,g2.BL)[0]; cand=inside(f_l,(-19,3.5,-29),(-13,10,-22.5),170,.30,.42)
for p in cand:
    o=put_('RBC',rm,p,rf.uniform(.13,.19),rf.uniform(0,6.28,3)); s_=np.array([-1.,-.32,.80]); s_/=np.linalg.norm(s_); v_=rf.uniform(.15,.35); fr=np.array([45,52.])*FPS+1
    for a_ in range(3): fcs(o,'location',a_,fr,np.array([p[a_]-s_[a_]*v_*2.,p[a_]+s_[a_]*v_*5]),'LINEAR'); fcs(o,'rotation_euler',a_,fr,np.array([0,rf.uniform(-3,3)])+o.rotation_euler[a_],'LINEAR')
    rbc.append(o)
# what is left of dinner, on the floor of the colon
lumps=[]; brown=[]
for k in range(3):
    m=MS['meat'][k%len(MS['meat'])].copy(); c=np.empty(len(m.vertices)*4,'f4'); m.color_attributes['col'].data.foreach_get('color',c); c=c.reshape(-1,4); c[:,:3]=np.array([.20,.095,.03])*np.clip(c[:,:3].sum(1,keepdims=True)/.42,.4,1.7); m.color_attributes['col'].data.foreach_set('color',c.ravel()); brown.append(m)
_ds=g2.CO[2]; 
for s_ in np.r_[rf.uniform(606,614,5),rf.uniform(622,696,24)]:
    c=g2.at(g2.CO,np.array([s_]),4)[0]; t_=g2.CO[1][np.argmin(abs(_ds-s_))]; d=rf.standard_normal(3)*.45+np.array([0,0,-1.]) if abs(t_[2])<.7 else rf.standard_normal(3); d-=(d@t_)*t_; d/=np.linalg.norm(d); corn=rf.random()<.35; r_=rf.uniform(.8,1.15) if corn else rf.uniform(.45,1.0); p=c[:3]+d*(c[3]*.93-.22*r_)
    if KP.query(p)[0]<.95: continue
    lumps.append(put_('Lump',MS['corn'][0] if corn else brown[rf.integers(3)],p,r_,rf.uniform(0,6.28,3)))
print('lumps',len(lumps))
wp=bpy.data.meshes.new('White'); wp.from_pydata([(-30,-20,-94.),(30,-20,-94.),(30,40,-94.),(-30,40,-94.)],[],[(0,1,2,3)]); WM=NT('White'); we=WM.n('ShaderNodeEmission',{0:(1,.98,.95,1),1:1.}); we.name='W'; WM.n('ShaderNodeOutputMaterial',{0:we.outputs[0]}); wp.materials.append(WM.m); wo=bpy.data.objects.new('White',wp); col.objects.link(wo); wo.visible_diffuse=wo.visible_glossy=False; fc(WM.t,'nodes["W"].inputs[1].default_value',-1,curve([(71,.6),(72,3),(72.8,9),(73.5,22)]))
# ---------- haze ----------
den=curve([(0,.13),(29.4,.13),(30.2,.075),(32.5,.085),(34.6,.09),(35.6,.13),(38.8,.13),(40,.08),(42.4,.08),(43.4,.14),(45.8,.14),(46.6,.055),(48.6,.05),(49.4,.12),(51,.13),(52,.10),(54,.10),(60.5,.11),(61.6,.10),(62.6,.045),(70,.045),(73.5,.03)])
C_=[(0,(.052,.024,.006)),(34.6,(.052,.024,.006)),(35.8,(.10,.060,.008)),(39,(.09,.06,.007)),(40.2,(.060,.048,.007)),(42.5,(.060,.048,.007)),(43.5,(.09,.05,.007)),(45.5,(.06,.022,.006)),(46.6,(.060,.010,.005)),(48.7,(.060,.010,.005)),(49.5,(.08,.04,.007)),(51.2,(.09,.05,.007)),(52.2,(.052,.020,.006)),(61.5,(.045,.014,.007)),(63,(.030,.012,.006)),(70,(.030,.010,.005)),(72,(.12,.06,.04)),(73.5,(.5,.4,.3))]
cm=np.stack([curve([(t_,c[i]) for t_,c in C_]) for i in range(3)],1); fc(MURK,'nodes["Density"].outputs[0].default_value',-1,den); [fc(MURK,'nodes["Colour"].inputs[0].default_value',i,cm[:,i]) for i in range(3)]
fc(LM.node_tree,'nodes["Pulse"].inputs[1].default_value',-1,.16+.12*wv(1.1))
def show(o,*ab):
    v=np.ones(N); [v.__setitem__((T>=a)&(T<=b),0.) for a,b in ab]; o.hide_render=False; fc(o,'hide_render',-1,v)
show(MESH['Papilla'],(0,37.6),(49.6,55.6)); show(MESH['Duct'],(31.5,52.8)); show(MESH['Gallbladder'],(37.2,43.8)); show(MESH['Lobule'],(43.6,50.4)); show(MESH['Small'],(32,33.),(50.8,62.6)) if 0 else show(MESH['Small'],(29,34.6),(51.3,62.6)); show(MESH['Colon'],(60.2,74)); show(sp1,(34,46.4),(49,52)); [show(o,(37.2,43.8)) for o in stones]; [show(o,(44.4,50.)) for o in rbc]; [show(o,(60.4,72)) for o in lumps]; show(wo,(70.5,74))
for n_,ab in(('Bile',(0,53)),('GBglow',(38,43.6)),('Vein',(45,50)),('Lob',(45,50)),('Exit',(69,74))): show(bpy.data.objects[n_],ab)
wd=bpy.data.worlds.new('W'); sc.world=wd; wd.use_nodes=True; _w=wd.node_tree; _bg=_w.nodes['Background']; _lp=_w.nodes.new('ShaderNodeLightPath'); _w.links.new(_lp.outputs['Is Camera Ray'],_bg.inputs[1]); [fc(_w,'nodes["Background"].inputs[0].default_value',i,cm[:,i]) for i in range(3)]
exec(_src[_src.index('# ---------- render'):_src.index('r.use_motion_blur=True')]); r.use_motion_blur=True
for g in guts: g.cycles.use_motion_blur=False
r.motion_blur_shutter=.4; r.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'
# clearance: how near does the lens come to a wall?
tr={n:cKDTree(np.load(f'work/{n}.npz')['v'][::2]) for n in MESH}; rg=dict(Papilla=(30,34.6,51.8,54.6),Duct=(36,39.4,43,45.8,49.4,51),Gallbladder=(39.8,42.6),Lobule=(46.4,49),Small=(55,60.6),Colon=(63,71.2))
for n,ab in rg.items():
    for a,b in zip(ab[::2],ab[1::2]): i=np.arange(int(a*FPS),int(b*FPS)); d=tr[n].query(POS[i])[0]; print(n,(a,b),'min clear',round(float(d.min()),2),'at',round(float(T[i[d.argmin()]]),2))
v_=np.linalg.norm(np.diff(POS,axis=0),axis=1)*FPS; a_=np.degrees(np.arccos(np.clip((DIR[1:]*DIR[:-1]).sum(1),-1,1)))*FPS; print('speed',[(t,round(float(v_[t*FPS]),1),int(a_[t*FPS:(t+1)*FPS].max())) for t in range(30,73)])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('journey2.blend'),compress=False); print('saved')
