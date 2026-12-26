"""scene.py's camera, timing and gullet + the new mouth -> mouth.blend (frames 1-262)"""
import sys
src=open('scene.py').read(); a=src.index('w=NT(\'Saliva\')'); b=src.index('def low(x,y,z)'); c=src.index('ST=[strand'); d=src.index('# ---------- timing')
src=src.replace("'work/flesh.npz',dict(col='col',aux='aux')","'work/flesh2.npz',dict(col='col',aux='aux',msk='msk')").replace("'work/teeth.npz',dict(col='col')","'work/teeth2.npz',dict(col='col',aux='aux')")
a=src.index('w=NT(\'Saliva\')'); b=src.index('def low(x,y,z)'); c=src.index('ST=[strand'); d=src.index('# ---------- timing')
new='''from model import jaw_rot,TH
SM=NT('SalivaClear'); g=SM.n('ShaderNodeBsdfPrincipled',{'Base Color':(1,.99,.97,1),'Roughness':.03,'Transmission Weight':.80,'IOR':1.36,'Coat Weight':1.,'Coat Roughness':.03}); tr=SM.n('ShaderNodeBsdfTransparent',{0:(.97,.96,.95,1)}); lp=SM.n('ShaderNodeLightPath'); SM.n('ShaderNodeOutputMaterial',{0:SM.n('ShaderNodeMixShader',{0:lp.outputs['Is Shadow Ray'],1:g.outputs[0],2:tr.outputs[0]}).outputs[0]})
def strand(name,a,b,r,sag,beads):
    """two halves that meet in the middle: they stretch with the jaw, thin out, snap and shrink back to a hanging drop"""
    n,k=36,10; u=np.linspace(0,1,n); th=np.arange(k)*2*np.pi/k; a,b=np.array(a,float),np.array(b,float); f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]; F=f+[tuple(q+n*k for q in p[::-1]) for p in f]
    ring=np.stack([np.cos(th),np.sin(th),0*th],1)
    def geo(b2,thin):
        out=[]
        for top in(1,0):
            w=u*.5 if top else 1-u*.5; P=a+(b2-a)*w[:,None]; P[:,2]-=sag*4*w*(1-w)*np.linalg.norm(b2-a); P[:,1]+=.05*np.sin(w*np.pi*2)
            rr=r*thin*(1+.18*np.sin(w*31+a[0]*9))+r*3.2*np.exp(-u/.045)+sum(r*q*np.exp(-((w-c)/.018)**2) for c,q in beads); out.append((P[:,None]+ring[None]*rr[:,None,None]).reshape(-1,3))
        return np.concatenate(out)
    def snap(b2):
        out=[]
        for top in(1,0):
            L=.075 if top else .008; e=a if top else b2; P=e+np.outer(u,[0,.0,-L if top else L]); rr=r*(1.1 if top else .5)*(1+.9*np.exp(-((u-.8)/.14)**2)*top)*np.sqrt(np.clip((1-u)*14,0,1)); out.append((P[:,None]+ring[None]*rr[:,None,None]).reshape(-1,3))
        return np.concatenate(out)
    me=bpy.data.meshes.new(name); V=geo(b,.8); me.from_pydata(V.tolist(),[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new(name,me); col.objects.link(o); me.materials.append(SM.m)
    y,z=jaw_rot(b[1],b[2],np.radians(-18.5)); b2=np.array([b[0],y,z]); G1=geo(b2,1.5); S0=snap(b); S1=snap(b2); m=n*k
    o.shape_key_add(name='Basis'); s=o.shape_key_add(name='jaw_close'); s.data.foreach_set('co',G1.ravel()); s=o.shape_key_add(name='snap'); s.data.foreach_set('co',S0.ravel()); s=o.shape_key_add(name='snapjaw'); s.data.foreach_set('co',(V+(S1-S0)-(G1-V)).ravel()); return o
'''
src=src.replace("teeth=","facem=load('Face','work/face.npz',dict(col='col',aux='aux',msk='msk'))[0] if 0 else None; teeth=",1) if 0 else src
st='''STR=[(strand('Sal1',(1.36,1.46,1.18),low(1.27,1.56,1.05),.0095,.02,[(.30,1.3),(.71,.9)]),-.35),(strand('Sal2',(1.99,2.72,1.24),low(1.84,2.72,1.02),.0085,.04,[(.62,1.5),(.25,1.)]),.95),(strand('Sal3',(-.62,1.05,1.16),low(-.70,1.20,1.06),.0070,.03,[(.45,1.3)]),-1.75),(strand('Sal4',(2.20,3.5,1.20),low(2.08,3.5,1.04),.0075,.05,[(.5,1.2)]),1.7)]
ST=[]
'''
src=src[:a]+new+src[b:c]+st+src[d:]
# the mucosa shader reads the masks: orange-peel on gums, pores on skin, two scales of wet film
i=src.index('def flesh_mat()'); j=src.index('def tooth_mat()'); k=src.index('FM=flesh_mat()')
flesh='''def flesh_mat():
    t=NT('Mucosa'); t.co=t.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; A=t.n('ShaderNodeAttribute',attribute_name='col'); B=t.n('ShaderNodeSeparateColor',{0:t.n('ShaderNodeAttribute',attribute_name='aux').outputs[0]}).outputs; mk=t.n('ShaderNodeAttribute',attribute_name='msk'); K=t.n('ShaderNodeSeparateColor',{0:mk.outputs[0]}).outputs; sk=t.n('ShaderNodeAttribute',attribute_name='aux').outputs['Alpha']
    vo=t.noise(15.,0.); n1=t.noise(26.,1.); n2=t.noise(75.,1.)
    hgt=t.M('ADD',t.M('ADD',t.M('MULTIPLY',n1,.7),t.M('MULTIPLY',n2,.22)),t.M('MULTIPLY',t.M('MULTIPLY',vo,K[0]),1.1))
    b=t.n('ShaderNodeBump',{'Height':hgt,'Strength':.55,'Distance':.016}).outputs[0]; b2=t.n('ShaderNodeBump',{'Height':t.M('ADD',t.noise(7.,1.,.6),t.M('ADD',t.M('MULTIPLY',n1,.16),t.M('MULTIPLY',t.M('MULTIPLY',vo,K[0]),.35))),'Strength':.5,'Distance':.030}).outputs[0]
    cl=t.n('ShaderNodeHueSaturation',{'Value':t.M('ADD',.90,t.M('MULTIPLY',t.noise(38.,1.),.2)),'Color':A.outputs[0]}).outputs[0]
    p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':cl,'Roughness':B[0],'Subsurface Weight':.38,'Subsurface Radius':(.16,.045,.028),'Subsurface Scale':1.,'IOR':1.38,'Normal':b,'Coat Weight':A.outputs['Alpha'],'Coat Roughness':t.M('ADD',.05,t.M('MULTIPLY',t.noise(5.,0.),.12)),'Coat Normal':b2,'Coat IOR':1.36},subsurface_method='BURLEY'); out(t,p.outputs[0]); return t.m
def tooth_mat():
    t=NT('Enamel'); t.co=t.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; A=t.n('ShaderNodeAttribute',attribute_name='col'); pl=A.outputs['Alpha']; ln_=t.n('ShaderNodeVectorMath',{0:t.co,1:(3.,3.,34.)},operation='MULTIPLY').outputs[0]
    pk=t.n('ShaderNodeTexNoise',{'Vector':ln_,'Scale':1.,'Detail':2.}).outputs[0]; un=t.noise(3.2,1.); fi=t.noise(40.,1.)
    b=t.n('ShaderNodeBump',{'Height':t.M('ADD',t.M('MULTIPLY',pk,.10),t.M('ADD',t.M('MULTIPLY',un,.9),t.M('MULTIPLY',fi,t.M('ADD',.03,t.M('MULTIPLY',pl,.35))))),'Strength':.45,'Distance':.035}).outputs[0]
    b2=t.n('ShaderNodeBump',{'Height':t.M('ADD',t.noise(4.5,1.,.4),t.M('MULTIPLY',pk,.05)),'Strength':.4,'Distance':.035}).outputs[0]
    p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':A.outputs[0],'Roughness':t.M('ADD',t.M('ADD',.24,t.M('MULTIPLY',un,.14)),t.M('MULTIPLY',pl,.35)),'Subsurface Weight':.42,'Subsurface Radius':(.085,.070,.050),'Subsurface Scale':1.,'IOR':1.58,'Specular IOR Level':.45,'Normal':b,'Coat Weight':t.M('SUBTRACT',.75,t.M('MULTIPLY',pl,.6)),'Coat Roughness':t.M('ADD',.04,t.M('MULTIPLY',t.noise(6.,1.),.14)),'Coat Normal':b2,'Coat IOR':1.35},subsurface_method='BURLEY'); out(t,p.outputs[0]); return t.m
'''
src=src[:i]+flesh+src[k:]
k=src.index('# ---------- render ----------')
extra=r'''
for o,ts in STR:
    sk_=o.data.shape_keys; jc=key['jaw_close']; sn=np.interp(T,[ts,ts+.05,ts+.12],[0,.75,1.])*(1+.10*np.exp(-(T-ts)*5)*np.sin((T-ts)*40)*(T>ts))
    for nm,vl in(('jaw_close',jc),('snap',sn),('snapjaw',sn*jc)): sk_.key_blocks[nm].slider_min=-2; sk_.key_blocks[nm].slider_max=2; fc(sk_,f'key_blocks["{nm}"].value',-1,vl)
# ---------- papillae, stubble, foam: small meshes carried by points ----------
PT={**np.load('work/pts2.npz'),**np.load('work/pts_face.npz')}; rg=np.random.default_rng(3); LIB=bpy.data.collections.new('Lib')
def small(name,V,F,tip,mat,group):
    m=bpy.data.meshes.new(name); m.from_pydata(np.asarray(V).tolist(),[],F); m.polygons.foreach_set('use_smooth',[True]*len(F)); a=m.attributes.new('tip','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(tip,'f4')); m.materials.append(mat); o=bpy.data.objects.new(name,m); group.objects.link(o); return o
def horn(P,R,k=6):
    P=np.array(P); T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); A=np.cross(T_,[.31,.93,.2]); A/=np.linalg.norm(A,axis=1,keepdims=True); E=np.cross(T_,A); th=np.arange(k)*2*np.pi/k; n=len(P); V=(P[:,None]+np.asarray(R)[:,None,None]*(A[:,None]*np.cos(th)[None,:,None]+E[:,None]*np.sin(th)[None,:,None])).reshape(-1,3); return V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]
def merge(L):
    V,F,o=[],[],0
    for v,f in L: V.append(v); F+=[tuple(q+o for q in p) for p in f]; o+=len(v)
    return np.concatenate(V),F
inst=lambda t,nm:t.n('ShaderNodeAttribute',attribute_name=nm,attribute_type='INSTANCER').outputs['Fac']
FI=NT('Filiform'); tp=FI.n('ShaderNodeAttribute',attribute_name='tip').outputs['Fac']; ct=inst(FI,'coat'); rnd=FI.n('ShaderNodeObjectInfo').outputs['Random']
wh=FI.M('MULTIPLY',FI.M('POWER',tp,1.5),FI.M('ADD',.35,FI.M('MULTIPLY',ct,.45))); cc_=FI.mix(wh,(.56,.17,.145,1),(.78,.50,.42,1)); cc_=FI.mix(FI.M('MULTIPLY',rnd,.35),cc_,(.60,.25,.19,1))
q=FI.n('ShaderNodeBsdfPrincipled',{'Base Color':cc_,'Roughness':.42,'Subsurface Weight':.30,'Subsurface Radius':(.05,.018,.012),'Subsurface Scale':1.,'IOR':1.4,'Coat Weight':.55,'Coat Roughness':.12},subsurface_method='BURLEY'); out(FI,q.outputs[0])
cF=bpy.data.collections.new('cF'); cG=bpy.data.collections.new('cG'); cH=bpy.data.collections.new('cH'); cB=bpy.data.collections.new('cB')
for s_ in range(7):
    L_=[]; tz=[]; n=6
    for b_ in range(rg.integers(4,8)):
        an=rg.uniform(0,6.28); r0=rg.uniform(.002,.011); H=rg.uniform(.045,.085); le=rg.uniform(.10,.45); u=np.linspace(0,1,n); P=np.c_[np.cos(an)*(r0+le*H*u**2*.7),np.sin(an)*(r0+le*H*u**2*.7)+.018*u**2,-.012+H*u]; v_,f_=horn(P,.0085*(1-.80*u**1.3)+.0012); L_.append((v_,f_)); tz.append(np.repeat(u,6))
    u=np.linspace(0,1,5); v_,f_=horn(np.c_[0*u,.006*u,-.02+.052*u],.0175*np.sqrt(1.02-u**2),8); L_.append((v_,f_)); tz.append(np.repeat(u*.35,8)); V_,F_=merge(L_); small(f'fil{s_}',V_,F_,np.concatenate(tz),FI.m,cF)
FU=NT('Fungiform'); FU.co=FU.n('ShaderNodeTexCoord').outputs['Object']; tp=FU.n('ShaderNodeAttribute',attribute_name='tip').outputs['Fac']; q=FU.n('ShaderNodeBsdfPrincipled',{'Base Color':FU.mix(FU.M('MULTIPLY',FU.noise(60.,2.),tp),(.50,.22,.19,1),(.58,.27,.23,1)),'Roughness':.28,'Subsurface Weight':.4,'Subsurface Radius':(.08,.02,.015),'Subsurface Scale':1.,'Coat Weight':1.,'Coat Roughness':.06},subsurface_method='BURLEY'); out(FU,q.outputs[0])
for s_ in range(3):
    u=np.linspace(0,1,12); w_=np.clip(u*1.6-.6,0,1); R=np.where(u<.375,.030+.012*(u/.375)**2,.043*np.sqrt(np.clip(1-w_**2,0,1))+.0004); Z=np.where(u<.375,-.02+.05*u/.375,.030+.026*w_); V_,F_=horn(np.c_[0*u,0*u,Z],R,16); V_=V_*[1+.12*s_,1,1]; small(f'fun{s_}',V_,F_,np.repeat(u,16),FU.m,cG)
HA=NT('Stubble'); q=HA.n('ShaderNodeBsdfPrincipled',{'Base Color':(.045,.028,.018,1),'Roughness':.4}); out(HA,q.outputs[0])
for s_ in range(3): u=np.linspace(0,1,6); V_,F_=horn(np.c_[.05*u**2,.0*u,-.02+.17*u],.0042*(1-.7*u)+.0003,5); small(f'hair{s_}',V_,F_,np.repeat(u,5),HA.m,cH)
BU=NT('Bubble'); fr=BU.n('ShaderNodeLayerWeight',{'Blend':.32}); f_=BU.M('ADD',.05,BU.M('MULTIPLY',BU.M('POWER',fr.outputs['Facing'],2.4),.20)); BU.n('ShaderNodeOutputMaterial',{0:BU.n('ShaderNodeMixShader',{0:f_,1:BU.n('ShaderNodeBsdfTransparent',{0:(.99,.98,.97,1)}).outputs[0],2:BU.n('ShaderNodeBsdfGlossy',{0:(.95,.93,.9,1),'Roughness':.06}).outputs[0]}).outputs[0]})
def ball(c,r,n=12):
    th=np.linspace(0,np.pi,n); P=np.c_[0*th,0*th,-np.cos(th)*r]; v,f=horn(P,np.sin(th)*r+1e-5,14); return v+c,f
for s_ in range(6):
    L_=[]; C_=[]
    for _ in range(16):
        r=float(np.exp(rg.normal(-4.35,.5))); r=min(r,.034); a_=rg.uniform(0,6.28); c_=np.array([np.cos(a_),np.sin(a_),0])*rg.uniform(0,.085); c_[2]=r*.55
        if all(np.linalg.norm(c_-p[0])>(r+p[1])*.86 for p in C_): C_.append((c_,r)); L_.append(ball(c_,r))
    V_,F_=merge(L_); small(f'foam{s_}',V_,F_,np.zeros(len(V_)),BU.m,cB)
for k_ in('drop_a_scale','ldrop_a_scale','foam_a_scale'): PT[k_]=np.minimum(PT[k_],1.05)
def carry(nm,group,lean,spin=True):
    v,n=PT[nm+'_v'].astype(float),PT[nm+'_n'].astype(float); aim=n+np.array(lean)+rg.normal(0,.10,n.shape); aim/=np.linalg.norm(aim,axis=1,keepdims=True)
    m=bpy.data.meshes.new(nm); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype('f4').ravel()); m.attributes.new('aim','FLOAT_VECTOR','POINT').data.foreach_set('vector',aim.astype('f4').ravel())
    for k in PT:
        if k.startswith(nm+'_a_'): m.attributes.new(k[len(nm)+3:],'FLOAT','POINT').data.foreach_set('value',PT[k])
    o=bpy.data.objects.new('P_'+nm,m); col.objects.link(o); o.shape_key_add(name='Basis'); 
    for k in('jaw_close','tongue_a','tongue_b'): s=o.shape_key_add(name=k); s.slider_min=-2; s.slider_max=2; s.data.foreach_set('co',(v+PT[f'{nm}_k_{k}']).astype('f4').ravel()); fc(m.shape_keys,f'key_blocks["{k}"].value',-1,key[k])
    g=bpy.data.node_groups.new('G_'+nm,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N_=g.nodes.new; L=g.links.new
    I_=N_('NodeGroupInput'); O_=N_('NodeGroupOutput'); mp=N_('GeometryNodeMeshToPoints'); ci=N_('GeometryNodeCollectionInfo'); ci.inputs[0].default_value=group; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; ip=N_('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value=True
    def at(nm_,ty): q=N_('GeometryNodeInputNamedAttribute'); q.data_type=ty; q.inputs[0].default_value=nm_; return [s for s in q.outputs if s.enabled][0]
    al=N_('FunctionNodeAlignRotationToVector'); al.axis='Z'; L(at('aim','FLOAT_VECTOR'),al.inputs['Vector']); rot=al.outputs[0]
    if spin: rv=N_('FunctionNodeRandomValue'); rv.data_type='FLOAT_VECTOR'; rv.inputs[0].default_value=(0,0,-.5 if nm=='fil' else -3.14); rv.inputs[1].default_value=(0,0,.5 if nm=='fil' else 3.14); eu=N_('FunctionNodeEulerToRotation'); L(rv.outputs[0],eu.inputs[0]); rr=N_('FunctionNodeRotateRotation'); rr.rotation_space='LOCAL'; L(rot,rr.inputs[0]); L(eu.outputs[0],rr.inputs[1]); rot=rr.outputs[0]
    L(I_.outputs[0],mp.inputs[0]); L(mp.outputs[0],ip.inputs[0]); L(ci.outputs[0],ip.inputs['Instance']); L(rot,ip.inputs['Rotation']); L(at('scale','FLOAT'),ip.inputs['Scale']); L(ip.outputs[0],O_.inputs[0]); md=o.modifiers.new('carry','NODES'); md.node_group=g; return o
cD=bpy.data.collections.new('cD')
BD=NT('Bead'); fr=BD.n('ShaderNodeFresnel',{'IOR':1.36}); BD.n('ShaderNodeOutputMaterial',{0:BD.n('ShaderNodeMixShader',{0:BD.M('MINIMUM',fr.outputs[0],.12),1:BD.n('ShaderNodeBsdfTransparent',{0:(.96,.93,.92,1)}).outputs[0],2:BD.n('ShaderNodeBsdfGlossy',{0:(1,1,1,1),'Roughness':.10}).outputs[0]}).outputs[0]})
for s_ in range(3):
    V_,F_=ball(np.zeros(3),.013,12); V_=V_*[1.+.25*s_,1.,.50]; small(f'drop{s_}',V_,F_,np.zeros(len(V_)),BD.m,cD)
carry('fil',cF,(0,.42,0)); carry('fun',cG,(0,.05,0)); carry('foam',cB,(0,0,0)); carry('drop',cD,(0,0,0)); carry('ldrop',cD,(0,0,0)); bpy.context.scene.cycles.transparent_max_bounces=40
# ---------- light, after the reference: cool dim room outside, a small warm torch inside, depth that falls into the dark ----------
J=curve([(-3,0),(6.4,0),(9.3,1),(12,1)]); LE=curve([(0,46),(1.5,70),(3,92),(5,92),(6.2,70),(7,64),(8,80),(9,92),(9.8,74),(10.4,46),(15.6,50)]); fc(lamp.data,'energy',-1,LE*J+curve([(-3,.9),(0,2.6),(1.5,5.),(3,6.),(6.4,7.),(9.3,0)]))
tor=light('Torch','SPOT',1.,(1,.87,.74),.045,cam,(.30,.38,.10),(-.09,.06,0),spot_size=math.radians(74),spot_blend=1.); fc(tor.data,'energy',-1,curve([(-3,0),(-.6,1.),(.2,40),(1.0,125),(2.2,165),(4,190),(5.4,175),(6.3,135),(7.2,200),(8.0,150),(9.3,0)])*TORCH)
fc(fill.data,'energy',-1,curve([(-3,.0),(1,.3),(3,.7),(6.4,1.2),(9.3,5),(12,3)]))
fc(deep.data,'energy',-1,curve([(-3,0),(6.6,0),(9.2,15)])); fc(rim.data,'energy',-1,curve([(-3,.35),(3,.9),(6.6,1.6),(9.2,7)]))
day.location=(-2.6,-9.6,5.0); day.rotation_euler=(Vector((0,0,-.7))-Vector(day.location)).to_track_quat('-Z','Y').to_euler(); day.data.size=3.4; day.data.spread=math.radians(62); day.data.color=(.62,.82,1.); fc(day.data,'energy',-1,curve([(-3,330),(0,300),(2,220),(4,60),(5.5,0)])*DAY)
fc(MURK,'nodes["Density"].outputs[0].default_value',-1,den*curve([(-3,.10),(0,.18),(2,.40),(5,.6),(6.6,.8),(9,1)]))
warm=light('Bedside','AREA',1.,(1,.52,.20),.8,None,(8.5,1.2,5.5)); warm.rotation_euler=(Vector((2,-.5,0))-Vector(warm.location)).to_track_quat('-Z','Y').to_euler(); fc(warm.data,'energy',-1,curve([(-3,55),(1.5,45),(3,0)]))
gl=light('Glint','POINT',1.,(.8,.9,1.),.03,cam,(-.5,.75,-.2)); fc(gl.data,'energy',-1,curve([(-3,2.2),(0,1.6),(2,.8),(6.4,1.),(9.3,0)]))
for o in list(bpy.data.objects):                    # nothing of the mouth is hidden in the lead-in; nothing of the stomach is ever seen here
    ad=o.animation_data
    if ad and ad.action:
        for l in ad.action.layers:
            for st_ in l.strips:
                for bag in st_.channelbags:
                    for c_ in [c for c in bag.fcurves if c.data_path in('hide_render','hide_viewport')]: bag.fcurves.remove(c_)
    o.hide_render=o.name.startswith(('Food','Acid','Bubble')) or (o.type=='MESH' and len(o.data.vertices)>0 and o.name not in('Flesh','Face','Teeth','Gullet') and not o.name.startswith(('P_','Sal')) and o.name not in [q.name for g_ in (cF,cG,cB,cD) for q in g_.objects])
for nm in('Glow','Fundus','Bile'): bpy.data.objects[nm].hide_render=True
for nm in('Stomach','Duodenum'):
    if nm in bpy.data.objects: bpy.data.objects[nm].hide_render=True
'''
src=src[:k]+extra+src[k:]

def R(a,b,n=1):
    global src
    assert a in src,a; src=src.replace(a,b,n)
# 72 extra frames before the old clock starts: T runs from -3 s, blender frame = old frame + 72
R("DUR=32.5; N=int(FPS*DUR)","PRE=72; TORCH=1.7; DAY=.52; DUR=32.5; N=int(FPS*DUR)+PRE")
R("T=np.arange(N)/FPS","T=(np.arange(N)-PRE)/FPS")
R("jaw_close=curve([(0,.95),(.2,.90),(1.2,.03),(1.8,0),(5,.04),(12,.06)])","jaw_close=curve([(-3,-.20),(-1.3,-.46),(1.0,-.44),(2.4,-.22),(4.2,.02),(5,.04),(12,.06)])+.018*np.sin(2*np.pi*T/2.9)*(1-np.clip((T-3)/2,0,1))")
R("[0.0,.10,-2.25,.75,  0,3,.80],[.8,.06,-1.85,.45, 0,3.5,.35],[1.7,0,-.55,-.05, 0,5,.0],[2.7,-.12,.95,.02, 0,6.5,.15]","[-3.,.20,-6.5,.80, 0,0,-.02],[-1.6,.15,-5.35,.60, 0,1,-.20],[0.0,.10,-3.55,.32, 0,3,-.35],[1.0,.05,-1.95,.05, 0,4.2,-.35],[1.9,-.02,-.20,-.12, 0,5.4,-.2],[2.8,-.10,1.35,-.02, 0,6.6,.10]")
R("standard_normal((288,3)),7,axis=0); hh/=hh.std(0)","standard_normal((288,3)),7,axis=0); hh/=hh.std(0); N0=N-PRE")
R("h2=gaussian_filter1d(rng.standard_normal((N,3))","h2=gaussian_filter1d(rng.standard_normal((N0,3))"); R("np.arange(N)>280)[:,None]","np.arange(N0)>280)[:,None]; hh=np.concatenate([hh[1:PRE+1][::-1]*[1,1,1],hh])")
R("if i>=250:","if i>=250+PRE:"); R("if i>400 else","if i>400+PRE else")
R("(0,25),(2,20.5),(6,20)","(-3,18.6),(-.5,18.8),(2.2,20.3),(6,20)"); R("(0,3.3),(1.5,3.0),(3,3.4)","(-3,6.3),(-1,4.8),(1.5,3.0),(3,3.4)")
R("teeth=mesh('Teeth'","facem=mesh('Face','work/face.npz',dict(col='col',aux='aux',msk='msk')); teeth=mesh('Teeth'")
R("for o in(flesh,teeth,*ST):","for o in(flesh,facem,teeth,*ST):")
R("in((flesh,FM),(teeth,","in((flesh,FM),(facem,FM),(teeth,")
R("flesh.cycles.use_motion_blur=","facem.cycles.use_motion_blur=flesh.cycles.use_motion_blur=")
src=src.replace("filepath=os.path.abspath('gut-journey.blend'),compress=True","filepath=os.path.abspath('mouth.blend'),compress=False")
exec(open('mouth_light.py').read()) if __import__('os').path.exists('mouth_light.py') else None
exec(compile(src,'mouth_scene_built','exec'))
