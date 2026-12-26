# squeezing rings (geometry nodes), acid lake, food, bubbles, murk. Runs inside scene.py.
SA=gut.S_LES; SP=gut.S_PYL
# ---- rings: position s0, width, amount (1 = shut) ----
gn=bpy.data.node_groups.new('Squeeze','GeometryNodeTree'); gn.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); gn.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
gi=gn.nodes.new('NodeGroupInput'); go=gn.nodes.new('NodeGroupOutput')
def attr(nm,ty):
    q=gn.nodes.new('GeometryNodeInputNamedAttribute'); q.data_type=ty; q.inputs[0].default_value=nm; return [o for o in q.outputs if o.enabled][0]
def gm(op,a,b=0.,c=0.):
    q=gn.nodes.new('ShaderNodeMath'); q.operation=op
    for i,v in enumerate((a,b,c)):
        if isinstance(v,bpy.types.NodeSocket): gn.links.new(v,q.inputs[i])
        else: q.inputs[i].default_value=v
    return q.outputs[0]
aS,aX=attr('s','FLOAT'),attr('ax','FLOAT_VECTOR'); keep=1.
def val(nm,k):
    q=gn.nodes.new('ShaderNodeValue'); q.name=nm; fc(gn,f'nodes["{nm}"].outputs[0].default_value',-1,k); return q.outputs[0]
camS=np.array([gut.CA[2][np.argmin(((gut.CA[0][:,:3]-p)**2).sum(1))] for p in P[:,:3]])
def ring(nm,s0,w,amt):
    global keep
    d=gm('DIVIDE',gm('SUBTRACT',aS,val(nm+'_s',s0)),w); g=gm('EXPONENT',gm('MULTIPLY',gm('MULTIPLY',d,d),-1.)); keep=gm('MULTIPLY',keep,gm('SUBTRACT',1.,gm('MULTIPLY',g,val(nm+'_a',amt))))
one=np.ones(N)
ring('UES',one*(gut.S_UES+.5),1.1,curve([(0,.94),(9.86,.94),(10.45,.0),(13,0)]))
# swallowing waves: a ring ahead of us that tightens and lets go as we come, twice each second and a half
gate=curve([(0,0),(10.6,0),(11.4,1),(15.4,1),(16.2,0)]); lead=3.4+.9*np.sin(2*np.pi*T/1.86)
ring('WaveA',camS+lead,.75,gate*(.55+.30*np.sin(2*np.pi*T/1.86+2.2))); ring('WaveB',camS+7.2+1.3*np.sin(2*np.pi*T/2.48),.9,gate*.72)
ring('LES',one*SA,.62,curve([(0,.95),(16.5,.95),(16.75,.88),(16.95,.93),(17.45,.0),(18.6,0),(19.4,.9)])); ring('LES2',one*(SA-1.0),.9,curve([(0,.55),(16.4,.55),(17.3,0),(33,0)]))
ring('Antral',curve([(0,gut.S_ANT-6),(19,gut.S_ANT-6),(23,gut.S_ANT-2),(27.6,SP-1.7),(29,SP-1.2)]),1.3,curve([(0,.12),(22,.18),(25,.30),(27.4,.28),(28,.0),(33,0)]))
ring('Pylorus',one*SP,.60,curve([(0,.93),(27.0,.93),(27.25,.82),(27.5,.90),(28.15,.0),(30,.0)])+.0)
ring('Duo',np.where(T<31,SP+8.5,SP+8.5)+.8*np.sin(2*np.pi*T/2.4),.8,.30+.15*np.sin(2*np.pi*T/2.4+1))
sv=gn.nodes.new('ShaderNodeVectorMath'); sv.operation='SCALE'; gn.links.new(aX,sv.inputs[0]); gn.links.new(gm('SUBTRACT',1.,keep),sv.inputs['Scale'])
sp_=gn.nodes.new('GeometryNodeSetPosition'); gn.links.new(gi.outputs[0],sp_.inputs[0]); gn.links.new(sv.outputs[0],sp_.inputs['Offset']); gn.links.new(sp_.outputs[0],go.inputs[0])
for o in(flesh,*guts): o.modifiers.new('Squeeze','NODES').node_group=gn
# ---- acid lake ----
HIT=(4.55,8.05); T_HIT=float(np.interp(-gut.ACID,-P[:,2][460:560],T[460:560])); print('plunge at',round(T_HIT,2))
gx,gy=np.meshgrid(np.arange(-3.5,10.5,.05),np.arange(3.6,13,.05),indexing='ij'); X=np.stack([gx.ravel(),gy.ravel(),0*gx.ravel()+gut.ACID],1); nx,ny=gx.shape
ii=np.arange(nx*ny).reshape(nx,ny); f=np.stack([ii[:-1,:-1],ii[1:,:-1],ii[1:,1:],ii[:-1,1:]],-1).reshape(-1,4)
me=bpy.data.meshes.new('Acid'); me.vertices.add(len(X)); me.vertices.foreach_set('co',X.ravel().astype('f4')); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
acid=bpy.data.objects.new('Acid',me); col.objects.link(acid); acid.shape_key_add(name='Basis')
rr=np.hypot(X[:,0]-HIT[0],X[:,1]-HIT[1])
def akey(nm,h,k):
    q=acid.shape_key_add(name=nm); q.slider_min=-3; q.slider_max=3; Y=X.copy(); Y[:,2]+=h; q.data.foreach_set('co',Y.ravel().astype('f4')); fc(acid.data.shape_keys,f'key_blocks["{nm}"].value',-1,k)
rw=np.random.default_rng(8)
for i in range(4):                                 # four slow swells, each a sine/cosine pair
    a=rw.uniform(0,6.28); k=(1.1,1.9,3.1,5.2)[i]; ph=(X[:,0]*np.cos(a)+X[:,1]*np.sin(a))*k; am=(.07,.045,.025,.012)[i]; w=2*np.pi/(3.4,2.3,1.5,.9)[i]
    akey(f'w{i}s',am*np.sin(ph),np.cos(w*T)); akey(f'w{i}c',am*np.cos(ph),np.sin(w*T))
u=T-T_HIT; akey('crater',-.9*np.exp(-(rr/.55)**2)+.42*np.exp(-((rr-1.0)/.28)**2),np.where(u<-.12,0,np.exp(-np.clip(u,0,9)*3)*s01_(u))) if 0 else akey('crater',-.9*np.exp(-(rr/.55)**2)+.42*np.exp(-((rr-1.0)/.28)**2),np.clip((u+.16)/.2,0,1)*np.exp(-np.clip(u-.04,0,9)*3.))
A_=NT('Acid'); A_.co=A_.n('ShaderNodeNewGeometry').outputs['Position']; gz=A_.n('ShaderNodeNewGeometry').outputs['Backfacing']
foam=A_.ramp(A_.noise(1.1,5.,1.2),.56,.68); c_=A_.mix(foam,(.21,.185,.016,1),(.50,.42,.19,1)); oil=A_.ramp(A_.noise(.55,2.,2.),.5,.62); c_=A_.mix(A_.M('MULTIPLY',oil,.4),c_,(.22,.10,.02,1))
bb=A_.n('ShaderNodeBump',{'Height':A_.noise(5.,3.,.6),'Strength':.35,'Distance':.05}).outputs[0]
pr=A_.n('ShaderNodeBsdfPrincipled',{'Base Color':c_,'Roughness':A_.M('ADD',.07,A_.M('MULTIPLY',foam,.4)),'IOR':1.36,'Normal':bb,'Coat Weight':.6,'Coat Roughness':.03,'Emission Color':(.40,.50,.03,1),'Emission Strength':.02})
under=A_.n('ShaderNodeEmission',{0:A_.mix(A_.ramp(A_.noise(1.6,3.,1.5),.35,.7),(.10,.12,.01,1),(.62,.66,.16,1)),1:.55}); mx=A_.n('ShaderNodeMixShader',{0:gz}); A_.t.links.new(pr.outputs[0],mx.inputs[1]); A_.t.links.new(under.outputs[0],mx.inputs[2]); out(A_,mx.outputs[0]); me.materials.append(A_.m)
# ---- food: chewed, half dissolved ----
import model as MM
def blob(kind,seed):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=5,radius=1.); V=np.array([q.co for q in b.verts]); F=[[q.index for q in fc_.verts] for fc_ in b.faces]; b.free(); o=seed*3.7; n1=lambda f:MM.n3(V+o,f)
    U=V.copy(); 
    if kind=='pea': U*=.23*(1+.03*n1(1.5)[:,None]); C=np.array([.23,.36,.05]); C=np.tile(C,(len(U),1))*(1+.12*n1(2)[:,None])
    elif kind=='corn': U=np.sign(V)*np.abs(V)**.75*np.array([.24,.17,.30])*(1+.03*n1(1.5)[:,None]); w=MM.s01(-.3,-.9,V[:,2]); C=np.array([.78,.50,.05])*(1-w[:,None])+np.array([.72,.66,.44])*w[:,None]
    elif kind=='carrot': rr_=np.hypot(V[:,0],V[:,1]); U=np.stack([V[:,0],V[:,1],0*rr_],1)/np.maximum(np.maximum(rr_,np.abs(V[:,2])),.3)[:,None]*.52; U[:,2]=np.sign(V[:,2])*np.abs(V[:,2])**.35*.13; U*=(1+.05*n1(1.4)[:,None]); core=MM.s01(.30,.22,np.hypot(U[:,0],U[:,1])); C=np.array([.72,.24,.03])+(np.array([.78,.40,.08])-np.array([.72,.24,.03]))*core[:,None]
    elif kind=='rice': U=V*np.array([.075,.075,.27]); C=np.tile([.72,.66,.52],(len(U),1))
    elif kind=='tomato': U=V*np.array([.62,.5,.06]); U[:,2]+=.28*(V[:,0]**2)+.08*n1(1.2); U*=1+.12*n1(1.5)[:,None]; C=np.tile([.50,.045,.02],(len(U),1))
    elif kind=='leaf': U=V*np.array([.8,.55,.025]); U[:,2]+=.16*n1(.9)+.07*n1(2.); U[:,:2]*=1+.16*n1(1.3)[:,None]; vv=MM.s01(.07,.0,np.abs(U[:,1])); C=np.array([.16,.24,.04])+(np.array([.45,.48,.2])-np.array([.16,.24,.04]))*vv[:,None]
    else:
        W=V*(np.array([.45,1.9,1.9]) if kind=='meat' else 1.); n2=lambda f,k:MM.n3(W+o+k,f); g=.42*n1(.75)+.34*np.abs(n1(1.15))+(.16*n2(2.2,1)+.09*n2(4.6,2) if kind=='meat' else +.38*n2(1.5,7)-.34*MM.s01(.1,1.1,n2(2.6,1))-.18*MM.s01(.3,1.2,n2(4.6,2)))
        sz=dict(meat=.55,bread=.60)[kind]; U=np.sign(V)*np.abs(V)**.8*np.array([1,.72,.55])*sz*np.clip(1+.62*g[:,None],.35,2); C=np.tile(dict(meat=[.30,.10,.06],bread=[.62,.43,.21])[kind],(len(U),1))*np.clip(1+.30*n2(3.4,5)[:,None]+.5*np.minimum(g,0)[:,None],.25,1.6)
    ht=MM.s01(.9,1.8,n1(1.6+.1*seed)); U=U*(1-.22*ht[:,None]); C=C*(1-.35*ht[:,None])          # eaten away
    C=np.clip(C,.005,1); C=C*.82+np.array([.34,.31,.06])*.18; m=bpy.data.meshes.new(kind); m.from_pydata(U.tolist(),[],F); m.polygons.foreach_set('use_smooth',[True]*len(F)); a=m.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel()); m.materials.append(FO.m); return m
FO=NT('Food'); FO.co=FO.n('ShaderNodeTexCoord').outputs['Object']; fp=FO.n('ShaderNodeBsdfPrincipled',{'Base Color':FO.n('ShaderNodeAttribute',attribute_name='col').outputs[0],'Roughness':.55,'Subsurface Weight':.25,'Subsurface Radius':(.12,.08,.04),'Subsurface Scale':1.,'Coat Weight':.30,'Coat Roughness':.16,'Normal':FO.n('ShaderNodeBump',{'Height':FO.noise(7.,4.,.4,.65),'Strength':.8,'Distance':.09}).outputs[0]},subsurface_method='BURLEY'); out(FO,fp.outputs[0])
KIND=['pea','corn','carrot','rice','tomato','leaf','meat','bread']; MS={k:[blob(k,i*5+j) for j in range(2 if k in('pea','corn','carrot','rice') else 3)] for i,k in enumerate(KIND)}
def keyed(o,loc,rot):                              # sparse keys, smooth
    fr=np.linspace(1,N,len(loc))
    for path,A2 in(('location',loc),('rotation_euler',rot)):
        for ax_ in range(3): fcs(o,path,ax_,fr,A2[:,ax_])
def fcs(o,path,idx,fr,v,mode='BEZIER'):
    o.keyframe_insert(path,index=idx,frame=1); ad=o.animation_data; bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot); f=[c for c in bag.fcurves if c.data_path==path and c.array_index==max(idx,0)][0]
    f.keyframe_points.clear(); f.keyframe_points.add(len(fr)); f.keyframe_points.foreach_set('co',np.c_[fr,v].ravel().astype('f4'))
    for kp in f.keyframe_points: kp.interpolation=mode; kp.handle_left_type=kp.handle_right_type='AUTO_CLAMPED'
    f.update()
foods=[]; rf=np.random.default_rng(12); path=P[430:680,:3]; mn=lambda p:np.sqrt(((path-p)**2).sum(1)).min()
def spawn(p,k,drift,spin,float_=False):
    m=MS[k][rf.integers(len(MS[k]))]; o=bpy.data.objects.new('Food_'+k,m); col.objects.link(o); o.scale=(rf.uniform(.8,1.2),)*3; n=14; t_=np.linspace(0,DUR,n); w=rf.uniform(0,6.28,6)
    loc=np.stack([p[i]+drift*np.sin(t_*rf.uniform(.25,.5)+w[i]) for i in range(3)],1); 
    if float_: t2=np.linspace(0,DUR,n); loc[:,2]=p[2]+.05*np.sin(t2*1.7+w[2])
    rot=np.stack([w[3+i]+(spin if not float_ else .12)*(np.sin(t_*.4+w[i]) if float_ else t_) *rf.uniform(-1,1) for i in range(3)],1)
    if float_ and k in('carrot','leaf','tomato'): rot[:,:2]=.15*np.sin(t_[:,None]*.7+w[:2])
    keyed(o,loc,rot); foods.append((o,'top' if float_ else 'in'))
c1=0
while c1<44:                                       # floating
    p=np.array([rf.uniform(.8,8.8),rf.uniform(4.6,11.8),gut.ACID+rf.uniform(-.06,.05)]); 
    if gut.field(p[None])[0]<.75 or np.hypot(p[0]-HIT[0],p[1]-HIT[1])<1.15: continue
    spawn(p,rf.choice(KIND,p=[.16,.18,.14,.14,.09,.12,.08,.09]),.12,.1,True); c1+=1
c1=0
while c1<62:                                       # suspended in the acid, down to the pylorus
    p=np.array([rf.uniform(-4.2,8),rf.uniform(4.8,11.5),rf.uniform(-46.6,-40.6)])
    if gut.field(p[None])[0]<.55 or mn(p)<1.12: continue
    spawn(p,rf.choice(KIND,p=[.14,.16,.13,.16,.09,.12,.10,.10]),.18,.25); c1+=1
# ---- debris: fine specks hanging in the acid, crumbs and foam bubbles on top ----
def cluster(nm,pts,rad,cols,flat,mat):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=1.); V=np.array([q.co for q in b.verts]); F=np.array([[q.index for q in f_.verts] for f_ in b.faces]); b.free(); Vs=[];Fs=[];Cs=[]
    for i,(p,r_,c_1) in enumerate(zip(pts,rad,cols)):
        U=V*r_*rf.uniform(.5,1.3,3)*np.array([1,1,flat])*(1+.34*MM.n3(V+i*1.7,1.0)[:,None]+.22*MM.n3(V+i*2.3,2.2)[:,None]) if mat is FO.m else V*r_
        Vs.append(U+p); Fs.append(F+i*len(V)); Cs.append(np.tile(np.r_[c_1,1],(len(V),1)))
    m=bpy.data.meshes.new(nm); m.from_pydata(np.concatenate(Vs).tolist(),[],np.concatenate(Fs).tolist()); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); a=m.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate(Cs).astype('f4').ravel()); m.materials.append(mat); o=bpy.data.objects.new(nm,m); col.objects.link(o); return o
def pick(n,zlo,zhi,wall,near):
    out_=[]; ent=P[int((T_HIT-.8)*FPS):int((T_HIT+.5)*FPS),:2]
    while len(out_)<n:
        q=np.c_[rf.uniform(-5,9,4000),rf.uniform(4.2,12.2,4000),rf.uniform(zlo,zhi,4000)]; k=gut.field(q)>wall; q=q[k]; q=q[np.min(np.linalg.norm(q[:,None,:2]-ent[None],axis=2),1)>(.75 if zhi>-40.2 else 0)]; q=q[[mn(x)>near for x in q]] if near else q; out_+=list(q)
    return np.array(out_[:n])
pal=np.array([[.50,.40,.16],[.30,.12,.05],[.22,.26,.05],[.60,.52,.30],[.45,.10,.04]])
specks=cluster('Specks',pick(2600,-46.8,-40.3,.1,.13),rf.lognormal(-3.9,.55,2600).clip(.006,.07),pal[rf.integers(0,5,2600)],.7,FO.m)
crumbs=cluster('Crumbs',pick(420,-40.02,-39.94,.3,0),rf.lognormal(-2.7,.5,420).clip(.03,.2),pal[rf.integers(0,5,420)],.5,FO.m)
# ---- bubbles: a burst on the plunge, then lazy strings ----
BM=NT('Bubble'); fr_=BM.n('ShaderNodeLayerWeight',{'Blend':.35}).outputs['Facing']; be=BM.n('ShaderNodeBsdfPrincipled',{'Base Color':(.75,.80,.45,1),'Roughness':.03,'Coat Weight':1.}); tr=BM.n('ShaderNodeBsdfTransparent'); mb=BM.n('ShaderNodeMixShader',{0:BM.M('ADD',.10,BM.M('MULTIPLY',BM.M('POWER',fr_,2.2),.85))}); BM.t.links.new(tr.outputs[0],mb.inputs[1]); BM.t.links.new(be.outputs[0],mb.inputs[2]); out(BM,mb.outputs[0])
import bmesh; b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=12,radius=1.); bmB=bpy.data.meshes.new('Bubble'); b.to_mesh(bmB); b.free(); bmB.polygons.foreach_set('use_smooth',[True]*len(bmB.polygons)); bmB.materials.append(BM.m); bubbles=[]
def bubble(p0,p1,t0,t1,r_):
    o=bpy.data.objects.new('Bubble',bmB); col.objects.link(o); f0,f1=t0*FPS+1,t1*FPS+1
    for ax_ in range(3):
        k=np.linspace(0,1,7); wob=(.06*np.sin(k*9+r_*300+ax_*2) if ax_<2 else 0*k); fcs(o,'location',ax_,f0+(f1-f0)*k,p0[ax_]+(p1[ax_]-p0[ax_])*(k if ax_<2 else k**1.0)+wob)
    for ax_ in range(3): fcs(o,'scale',ax_,np.array([f0-1,f0,f1,f1+1]),np.array([0,r_,r_*1.15,0]),'CONSTANT')
    bubbles.append(o)
ci=lambda t:P[min(N-1,int(t*FPS)),:3]
for i in range(130):                               # dragged down with us, then racing up past the lens
    t0=T_HIT+abs(rf.normal(0,.22))+.02; a=rf.uniform(0,6.28); q=rf.uniform(.28,1.5); base=ci(t0+rf.uniform(.0,.45)); p0=base+np.array([q*np.cos(a),q*np.sin(a),-rf.uniform(.2,1.8)]); L_=gut.ACID-p0[2]
    if L_<.15: continue
    bubble(p0,p0+np.array([rf.normal(0,.3),rf.normal(0,.3),L_]),t0,t0+L_/rf.uniform(1.6,3.6),float(np.clip(rf.lognormal(-3.05,.55),.015,.17)))
for i in range(80):
    t0=rf.uniform(22.8,28.5); c0=ci(t0+rf.uniform(.3,1.6)); p0=c0+np.array([rf.uniform(-1.6,1.6),rf.uniform(-1.6,1.6),-rf.uniform(.5,1.6)])
    if gut.field(p0[None])[0]<.1 or p0[0]<-4.6: continue
    top=p0.copy()
    while gut.field(top[None])[0]>.12 and top[2]<gut.ACID: top[2]+=.1
    if np.sqrt((((P[int(t0*FPS):int(t0*FPS)+70,:3])[:,:2]-p0[:2])**2).sum(1)).min()<.22: continue
    bubble(p0,top,t0,t0+max(.4,(top[2]-p0[2])/rf.uniform(.7,1.3)),float(np.clip(rf.lognormal(-3.3,.5),.012,.1)))
fp_=pick(9,-40.01,-39.99,.5,0); fq=np.concatenate([q+np.c_[rf.normal(0,.28,34),rf.normal(0,.28,34),0*np.arange(34)] for q in fp_]); fq=fq[(gut.field(fq)>.05)&(np.min(np.linalg.norm(fq[:,None,:2]-P[int((T_HIT-.8)*FPS):int((T_HIT+.5)*FPS),:2][None],axis=2),1)>.6)]; froth=cluster('Froth',fq,rf.lognormal(-2.6,.45,len(fq)).clip(.03,.2),pal[[3]*len(fq)],1.,BM.m)
# ---- murk by region ----
dk=T-T_HIT; inA=(dk>=0)&(T<29.6)
den=curve([(0,0),(10,0),(11.2,.10),(16,.12),(17.6,.06),(18.6,.035),(21,.035),(21.6,.04)]); den=np.where(dk>=0,curve([(0,.30),(T_HIT,.34),(T_HIT+1.,.20),(24.5,.135),(27.5,.15),(28.6,.17),(29.4,.13),(30.2,.075),(32.5,.085)]),den)
cA=np.array([.004,.001,.001]); cH=np.array([.020,.012,.005]); cL=np.array([.078,.078,.008]); cD=np.array([.052,.024,.006]); k1=curve([(0,0),(17,0),(18.6,1),(33,1)])[:,None]; k2=curve([(0,0),(28.3,0),(29.8,1),(33,1)])[:,None]
cm=np.where((dk>=0)[:,None],cL*(1-k2)+cD*k2,cA*(1-k1)+cH*k1)
fc(MURK,'nodes["Density"].outputs[0].default_value',-1,den)
for i in range(3): fc(MURK,'nodes["Colour"].inputs[0].default_value',i,cm[:,i])
# ---- only what can be seen is loaded ----
def show(o,a,b):
    v=np.where((T>=a)&(T<=b),0.,1.); o.hide_render=False; fc(o,'hide_render',-1,v)
show(flesh,0,13.6); show(teeth,0,8.); [show(q,0,8.) for q in ST]; show(guts[0],10,18.4); show(guts[1],15,30.6); show(guts[2],20,33); show(acid,17,26.5); show(specks,21.8,29.4); show(crumbs,17,24); show(froth,17,24)
for o,k in foods: show(o,17,29.2 if k=='in' else 26.)
for n_ in('Daylight','Deep','Rim'): show(bpy.data.objects[n_],0,11.6)
show(bpy.data.objects['Glow'],17,30); show(bpy.data.objects['Fundus'],17,26); show(bpy.data.objects['Bile'],27,33)
