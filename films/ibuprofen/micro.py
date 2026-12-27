"""shared by the scenes that did not exist in the first film: an empty scene, tissue shader pieces, distance fog, red cells"""
from kit import *; import handkit as HK,grains as GR,motes as MT,pill as PL
from mathutils import noise as mn
def empty(F0,F1,look='AgX - High Contrast',world=(.05,.012,.010)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x=1080; r.resolution_y=1920; r.fps=FPS; s.frame_start=F0; s.frame_end=F1; c=s.cycles; c.device='CPU'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=32; c.sample_clamp_indirect=3; c.use_animated_seed=True; c.use_light_tree=False
    r.use_motion_blur=True; r.motion_blur_shutter=.4; r.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look=look
    wd=bpy.data.worlds.new('W'); s.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(*world,1); wd.node_tree.nodes['Background'].inputs[1].default_value=1.
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); s.collection.objects.link(cam); s.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.002; cd.clip_end=200; cam.rotation_mode='QUATERNION'; return s,cam
def campath(cam,F,C,L,up=(0,0,1.),k=.05,roll=None):
    """C positions, L look directions; the up vector follows without flips"""
    look=nz(L); u=nz(np.asarray(up,float)); w=np.asarray(up,float); U=[]
    for f in look: u=u*(1-k)+w*k; r=nz(np.cross(f,u)); u=np.cross(r,f); U.append(u)
    U=np.array(U); M=lookat(look,U)
    if roll is not None: c,s_=np.cos(roll)[:,None],np.sin(roll)[:,None]; X,Y=M[:,:,0]*c+M[:,:,1]*s_,-M[:,:,0]*s_+M[:,:,1]*c; M=np.stack([X,Y,M[:,:,2]],-1)
    fcs(cam,'location',F,C); fcs(cam,'rotation_quaternion',F,quats(M)); return M
def light(s,nm,typ,e,col,size,loc=None,F=None,vis=False):
    l=bpy.data.lights.new(nm,typ); l.color=col; o=bpy.data.objects.new(nm,l); s.collection.objects.link(o); o.visible_camera=vis; o.rotation_mode='QUATERNION'
    if typ=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if np.isscalar(e): l.energy=e
    else: fc(l,'energy',-1,F,e)
    if loc is not None:
        loc=np.asarray(loc,float)
        if loc.ndim==1: o.location=loc
        else: fcs(o,'location',F,loc)
    return o
def aim(o,F,P,T_): fcs(o,'location',F,P); fcs(o,'rotation_quaternion',F,quats(lookat(nz(T_-P),np.tile([.1,.05,1.],(len(F),1)))))
def dist(m): return m.n('ShaderNodeCameraData').outputs['View Distance']
def fog(m,sh,a,b,col):                               # far things sink into the dark; cheap, no noise
    lp=m.n('ShaderNodeLightPath').outputs['Is Camera Ray']; k=m.M('MULTIPLY',m.ramp(dist(m),a,b),lp); return m.n('ShaderNodeMixShader',{0:k,1:sh,2:m.n('ShaderNodeEmission',{0:(*col,1),1:1.}).outputs[0]}).outputs[0]
def near(m,sh,a,b):                                  # things touching the lens melt away
    return m.n('ShaderNodeMixShader',{0:m.ramp(dist(m),a,b),1:m.n('ShaderNodeBsdfTransparent').outputs[0],2:sh}).outputs[0]
def grid(nu,nv,close=True):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv if close else nv-1),indexing='ij'); a=i*nv+j; b=i*nv+(j+1)%nv; return np.stack([a.ravel(),b.ravel(),b.ravel()+nv,a.ravel()+nv],1)
def rbc():                                           # one red cell, radius 1
    th=np.linspace(0,np.pi*2,24,endpoint=False); rr=np.array([.02,.3,.55,.75,.9,.985,1.,.985,.93,.78,.55,.3,.02]); h=np.array([.07,.09,.16,.21,.18,.08,0,-.08,-.18,-.21,-.16,-.09,-.07]); return np.stack([np.outer(rr,np.cos(th)),np.outer(rr,np.sin(th)),np.repeat(h[:,None],24,1)],-1).reshape(-1,3),grid(13,24)
def many(name,V,F,n,mat,cols=None):
    m=bpy.data.meshes.new(name); m.from_pydata(np.zeros((n*len(V),3)).tolist(),[],(np.asarray(F)[None]+np.arange(n)[:,None,None]*len(V)).reshape(-1,np.asarray(F).shape[1]).tolist()); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.materials.append(mat); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if cols is not None: m.color_attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.repeat(cols,len(V),0),np.ones(n*len(V))].astype('f4').ravel())
    return o
def rotm(ax,an):                                     # n axes, n angles -> n x 3 x 3
    a=nz(ax); c,s_=np.cos(an)[:,None,None],np.sin(an)[:,None,None]; K_=np.zeros((len(a),3,3)); K_[:,0,1],K_[:,0,2],K_[:,1,0],K_[:,1,2],K_[:,2,0],K_[:,2,1]=-a[:,2],a[:,1],a[:,2],-a[:,0],-a[:,1],a[:,0]; return np.eye(3)[None]*c+K_*s_+(1-c)*a[:,:,None]*a[:,None,:]
