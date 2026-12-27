"""hand + nails + tablet as Blender objects; update(A, place) reposes them (exact skinning, pads squashed by the tablet)"""
import bpy,numpy as np,hand as H; from mathutils import Matrix
class NT:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
    def n(s,typ,inp={},**kw):
        q=s.t.nodes.new(typ)
        for k,v in kw.items(): setattr(q,k,v)
        for k,v in inp.items():
            i=q.inputs[k]
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v
        return q
    def M(s,op,a,b=0.): return s.n('ShaderNodeMath',{0:a,1:b},operation=op).outputs[0]
    def at(s,nm): return s.n('ShaderNodeAttribute',attribute_name=nm)
    def ramp(s,x,a,b): return s.n('ShaderNodeMapRange',{0:x,1:a,2:b},interpolation_type='SMOOTHSTEP').outputs[0]
    def out(s,x): s.n('ShaderNodeOutputMaterial',{0:x}); return s.m
def skin():
    t=NT('HandSkin'); r=t.at('rest').outputs['Vector']; ms=t.n('ShaderNodeSeparateColor',{0:t.at('msk').outputs[0]}).outputs; pad,dor,tip=ms[0],ms[1],ms[2]
    nz=lambda s_,d=1.: t.n('ShaderNodeTexNoise',{'Vector':r,'Scale':s_,'Detail':d}).outputs[0]
    warp=t.n('ShaderNodeVectorMath',{0:r,1:t.n('ShaderNodeVectorMath',{0:t.n('ShaderNodeTexNoise',{'Vector':r,'Scale':9.,'Detail':1.}).outputs[1],3:.05},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    cell=t.n('ShaderNodeTexVoronoi',{'Vector':warp,'Scale':25.},feature='DISTANCE_TO_EDGE').outputs[0]; cell2=t.n('ShaderNodeTexVoronoi',{'Vector':warp,'Scale':52.},feature='DISTANCE_TO_EDGE').outputs[0]
    g1=t.ramp(cell,0.,.16); g2=t.ramp(cell2,0.,.2); lines=t.M('ADD',t.M('MULTIPLY',g1,.75),t.M('MULTIPLY',g2,.35))
    # fingerprints: a loop, ridges .046 cm apart, bent by noise
    f=t.n('ShaderNodeSeparateXYZ',{0:t.at('fp').outputs['Vector']}).outputs; fn=t.n('ShaderNodeTexNoise',{'Vector':t.at('fp').outputs['Vector'],'Scale':2.2,'Detail':1.}).outputs[0]
    X=t.M('MULTIPLY',f[0],1.25); Y=t.M('ADD',f[1],.12); rad=t.M('SQRT',t.M('ADD',t.M('MULTIPLY',X,X),t.M('ADD',t.M('MULTIPLY',t.M('MULTIPLY',Y,Y),t.M('ADD',.42,t.M('MULTIPLY',t.n('ShaderNodeMath',{0:Y,1:0.},operation='GREATER_THAN').outputs[0],.5))),.004)))
    ph=t.M('MULTIPLY',t.M('ADD',rad,t.M('MULTIPLY',fn,.20)),2*np.pi/.046); ridge=t.M('SINE',ph); sweat=t.M('MULTIPLY',ridge,pad)
    ndor=t.M('SUBTRACT',1.,pad); hgt=t.M('ADD',t.M('MULTIPLY',lines,ndor),t.M('ADD',t.M('MULTIPLY',sweat,.55),t.M('MULTIPLY',nz(85.,1.),.25)))
    b=t.n('ShaderNodeBump',{'Height':hgt,'Strength':.46,'Distance':.0075}).outputs[0]; b=t.n('ShaderNodeBump',{'Height':nz(6.,2.),'Strength':.25,'Distance':.02,'Normal':b}).outputs[0]
    dark=t.M('MULTIPLY',t.M('SUBTRACT',1.,t.ramp(cell,0.,.09)),t.M('MULTIPLY',ndor,.13)); dark=t.M('ADD',dark,t.M('MULTIPLY',t.M('MULTIPLY',t.ramp(ridge,.1,-.9),pad),.16))
    c=t.n('ShaderNodeMix',{0:t.ramp(nz(3.2,3.),.35,1.05),6:t.at('col').outputs[0],7:t.n('ShaderNodeHueSaturation',{'Hue':.488,'Saturation':1.15,'Value':.92,'Color':t.at('col').outputs[0]}).outputs[0]},data_type='RGBA').outputs[2]
    c=t.n('ShaderNodeMix',{0:dark,6:c,7:(.30,.12,.085,1)},data_type='RGBA').outputs[2]
    p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':t.M('ADD',.40,t.M('MULTIPLY',nz(14.,1.),.16)),'Subsurface Weight':.42,'Subsurface Radius':(.24,.075,.040),'Subsurface Scale':1.,'IOR':1.42,'Normal':b,'Coat Weight':.16,'Coat Roughness':.28,'Coat IOR':1.4},subsurface_method='BURLEY'); return t.out(p.outputs[0])
def nail():
    t=NT('Nail'); u=t.n('ShaderNodeSeparateXYZ',{0:t.at('uvn').outputs['Vector']}).outputs; n=lambda s_,sc=(1,1,1):t.n('ShaderNodeTexNoise',{'Vector':t.n('ShaderNodeVectorMath',{0:t.at('uvn').outputs['Vector'],1:sc},operation='MULTIPLY').outputs[0],'Scale':s_,'Detail':2.}).outputs[0]
    x2=t.M('MULTIPLY',u[0],u[0]); lun=t.ramp(t.M('ADD',t.M('ADD',u[1],t.M('MULTIPLY',x2,1.1)),t.M('MULTIPLY',n(3.),.05)),-.56,-.70); fre=t.ramp(t.M('SUBTRACT',u[1],t.M('ADD',.875,t.M('ADD',t.M('MULTIPLY',x2,-.10),t.M('MULTIPLY',n(7.),.05)))),-.012,.012)
    ed=t.ramp(t.M('ABSOLUTE',u[0]),.72,.99); c=t.n('ShaderNodeMix',{0:t.ramp(n(2.2),.35,.7),6:(.70,.375,.310,1),7:(.76,.45,.375,1)},data_type='RGBA').outputs[2]
    c=t.n('ShaderNodeMix',{0:t.M('MULTIPLY',ed,.5),6:c,7:(.62,.26,.20,1)},data_type='RGBA').outputs[2]; c=t.n('ShaderNodeMix',{0:t.M('MULTIPLY',lun,.38),6:c,7:(.84,.68,.62,1)},data_type='RGBA').outputs[2]; line=t.M('MULTIPLY',t.ramp(t.M('ABSOLUTE',t.M('SUBTRACT',u[1],t.M('SUBTRACT',.86,t.M('MULTIPLY',x2,.10)))),.05,.0),.5); c=t.n('ShaderNodeMix',{0:line,6:c,7:(.60,.24,.17,1)},data_type='RGBA').outputs[2]; c=t.n('ShaderNodeMix',{0:t.M('MULTIPLY',fre,.92),6:c,7:(.74,.64,.52,1)},data_type='RGBA').outputs[2]
    b=t.n('ShaderNodeBump',{'Height':t.M('ADD',n(1.,(26,.7,1)),t.M('MULTIPLY',n(60.),.10)),'Strength':.30,'Distance':.010}).outputs[0]
    p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':t.M('ADD',.24,t.M('MULTIPLY',n(9.),.14)),'Subsurface Weight':.35,'Subsurface Radius':(.12,.05,.035),'Subsurface Scale':1.,'IOR':1.54,'Normal':b,'Coat Weight':.35,'Coat Roughness':.12},subsurface_method='BURLEY'); return t.out(p.outputs[0])
def mk(n,v,F,col=None):
    m=bpy.data.meshes.new(n); m.vertices.add(len(v)); m.vertices.foreach_set('co',np.asarray(v,'f4').ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.ravel().astype('i4')); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],dtype='i4')); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new(n,m); bpy.context.scene.collection.objects.link(o)
    if col is not None: m.color_attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.asarray(col,'f4'),np.ones(len(v),'f4')].astype('f4').ravel())
    return o
def vec(o,n,x): o.data.attributes.new(n,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(x,'f4').ravel())
class Kit:
    def __init__(s,pillobj=None):
        s.h=h=H.Hand(); s.Z=np.load('work/pinch.npz'); x=s.Z['x']; s.hold=dict(index=tuple(x[:4]),thumb=tuple(x[4:]),middle=(48,-3,30,14),ring=(56,0,44,22),pinky=(60,4,50,24))
        s.o=mk('Hand',h.v,h.F); a=s.o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[h.D['col'],np.ones(len(h.v))].astype('f4').ravel()); a=s.o.data.color_attributes.new('msk','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[h.D['msk'],np.ones(len(h.v))].astype('f4').ravel()); vec(s.o,'rest',h.v); vec(s.o,'fp',h.D['fp']); s.o.data.materials.append(skin()); nm=nail(); s.n={}
        for n in H.NAMES: q=mk('Nail_'+n,h.D['np_v_'+n],h.D['np_f']); u=h.D['np_uv_'+n]; vec(q,'uvn',np.c_[u,np.zeros(len(u))]); q.data.materials.append(nm); s.n[n]=q
        # short fair hairs on the back of the fingers and hand
        r=np.random.default_rng(5); nr=H.normals(h.v.astype(float),h.F); ow=h.W[:,[1,4,7,10,13]].max(1); w=h.D['msk'][:,1]*(ow>.8)+.35*(h.W[:,0]>.95)*(nr[:,1]<-.5)*(h.v[:,2]<2); s.hi=r.choice(len(h.v),900,False,p=w/w.sum()); s.hd=r.normal(0,1,(900,3)); s.hl=r.uniform(.22,.55,900)
        i=np.arange(900*5*3).reshape(900,5,3); a,b=i[:,:-1],i[:,1:]; F=np.stack([a,np.roll(a,-1,2),np.roll(b,-1,2),b],-1).reshape(-1,4); s.hair=mk('Hairs',np.zeros((900*15,3)),F); t=NT('Hair'); s.hair.data.materials.append(t.out(t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.10,.055,.03,1),'Roughness':.35}).outputs[0]))
    def update(s,A,Mw,pill=None,squash=1.):
        """A: finger angles; Mw: 4x4 hand frame -> world; pill: (R 3x3, c) in the hand frame, or None"""
        h=s.h; M=h.bones(A); v=h.skin(M).astype(float)
        if pill is not None and squash>0:            # soft pads: skin inside the tablet is pushed to its surface, its neighbours follow
            R,c=pill; L_,W_,H_=.835,.42,.285; i=np.flatnonzero(np.linalg.norm(v-c,axis=1)<1.5); q=(v[i]-c)@R; k=(np.abs(q[:,0]/L_)**2.35+np.abs(q[:,1]/W_)**2.35)**(1/2.35); d=(1-k)*W_; dz=H_-.10*np.clip(k,0,1)**2.4-np.abs(q[:,2]); pen=np.minimum(d,dz*1.4); sg=np.sign(q[:,1]); amt=np.where(pen>-.09,np.log1p(np.exp(np.clip(pen/.018,-20,30)))*.018,0)*np.clip(1.02-np.abs(q[:,0]/L_)**6,0,1); v[i]+=(sg*amt*squash)[:,None]*R[:,1]
        Rw,tw=Mw[:3,:3],Mw[:3,3]; put=lambda o,x:(o.data.vertices.foreach_set('co',(x@Rw.T+tw).astype('f4').ravel()),o.data.update())
        put(s.o,v); [put(q,h.nail(M,n)) for n,q in s.n.items()]
        nr=H.normals(v,h.F)[s.hi] if 1 else None; p=v[s.hi]; J=np.zeros_like(p); d=H.nz(nr*.55+H.nz(np.stack([s.hd[:,0]*.35,s.hd[:,1]*.1,-1+0*s.hd[:,2]],1)@M[4][0].T)*.9); u=np.linspace(0,1,5); P=p[:,None]+s.hl[:,None,None]*(d[:,None]*u[None,:,None]-nr[:,None]*(.35*u**2)[None,:,None]); A1=H.nz(np.cross(d,nr)); B1=np.cross(d,A1); th=np.arange(3)*2*np.pi/3; rr=.0022*(1-.75*u)+.0003; V=P[:,:,None]+rr[None,:,None,None]*(A1[:,None,None]*np.cos(th)[None,None,:,None]+B1[:,None,None]*np.sin(th)[None,None,:,None]); put(s.hair,V.reshape(-1,3))
        return M
def blend(A,B,k): return {n:tuple(np.array(A[n])*(1-k)+np.array(B[n])*k) for n in A}
if __name__=='__main__':
    import sys,os,math; from mathutils import Vector; import pill as PL
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; K=Kit(); Z=K.Z; pl=PL.pill(bpy); K.update(K.hold,np.eye(4),(Z['R'],Z['c'])); pl.rotation_quaternion=Matrix(Z['R'].tolist()).to_quaternion(); pl.location=Z['c']
    cam=bpy.data.objects.new('C',bpy.data.cameras.new('C')); s.collection.objects.link(cam); s.camera=cam; cam.data.lens=60; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.006,.008,.011,1)
    s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.render.resolution_x=720; s.render.resolution_y=900; s.view_settings.look='AgX - High Contrast'
    c=Vector(Z['c']); R=Z['R']; f,lg,d_=(Vector(R[:,i]) for i in(2,0,1)); al=[]
    for e,sz,co in((900,3,(.62,.82,1)),(60,.5,(1,.87,.74))): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; l.color=co; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); al.append(o)
    for i,(dd,r,tg) in enumerate(((f,3.4,K.h.nail(K.h.bones(K.hold),'index').mean(0)),((f+d_*-.7).normalized(),3.4,K.h.nail(K.h.bones(K.hold),'thumb').mean(0)),((f*.3+d_-lg*.5).normalized(),3.6,K.h.nail(K.h.bones(K.hold),'index').mean(0)))):
        c=Vector(tg); cam.data.lens=60; cam.location=c+dd*r*1.6; cam.rotation_euler=(-dd).to_track_quat('-Z','Y').to_euler(); sd=dd.cross(Vector((0,0,1))).normalized(); up=sd.cross(dd)
        for o,p in zip(al,(dd*6+sd*9+up*7,dd*7-sd*4+up*1)): o.location=c+p; o.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=os.path.abspath(f'work/hk{i}.png'); bpy.ops.render.render(write_still=True)
