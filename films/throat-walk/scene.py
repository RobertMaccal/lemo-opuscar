"""Meshes -> fully keyframed throat-walk.blend (camera, lamp, shape keys, materials)."""
import bpy,numpy as np,math,os
from mathutils import Vector,Matrix
from scipy.interpolate import PchipInterpolator,CubicSpline
FPS=24; DUR=12.0; N=int(FPS*DUR)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def mesh(name,f,attrs):
    d=np.load(f); v,t=d['v'],d['t']; m=bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel())
    m.loops.add(t.size); m.loops.foreach_set('vertex_index',t.ravel().astype('i4')); m.polygons.add(len(t)); m.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i4'))
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    for an,k in attrs.items():
        a=m.color_attributes.new(an,'FLOAT_COLOR','POINT'); q=d[k]; q=np.c_[q,np.ones((len(q),4-q.shape[1]))] if q.shape[1]<4 else q; a.data.foreach_set('color',q.astype('f4').ravel())
    o=bpy.data.objects.new(name,m); col.objects.link(o); o.shape_key_add(name='Basis')
    for k in d.files:
        if k.startswith('k_'):
            s=o.shape_key_add(name=k[2:]); s.slider_min=-2; s.slider_max=2; s.data.foreach_set('co',(v+d[k]).astype('f4').ravel())
    return o
flesh=mesh('Flesh','work/flesh.npz',dict(col='col',aux='aux')); teeth=mesh('Teeth','work/teeth.npz',dict(col='col'))
# ---------- materials ----------
class NT:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
    def n(s,typ,inp={},**kw):
        q=s.t.nodes.new(typ)
        for k,v in kw.items(): setattr(q,k,v)
        for k,v in inp.items():
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,q.inputs[k])
            else: q.inputs[k].default_value=v
        return q
    def M(s,op,a,b=0.,c=0.): return s.n('ShaderNodeMath',{0:a,1:b,2:c},operation=op).outputs[0]
    def mix(s,f,a,b,t='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=t); I=[i for i in q.inputs if i.enabled]
        for i,v in zip(I,(f,a,b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v
        return [o for o in q.outputs if o.enabled][0]
    def ramp(s,f,a,b): return s.n('ShaderNodeMapRange',{0:f,1:a,2:b,3:0.,4:1.},interpolation_type='SMOOTHSTEP').outputs[0]
    def noise(s,scale,detail=3.,dist=0.,rough=.5): return s.n('ShaderNodeTexNoise',{'Vector':s.co,'Scale':scale,'Detail':detail,'Distortion':dist,'Roughness':rough}).outputs[0]
def flesh_mat():                                   # all colour and relief is baked in the mesh; one noise keeps close-ups crisp
    t=NT('Mucosa'); t.co=t.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']
    A=t.n('ShaderNodeAttribute',attribute_name='col'); B=t.n('ShaderNodeSeparateColor',{0:t.n('ShaderNodeAttribute',attribute_name='aux').outputs[0]}).outputs
    b=t.n('ShaderNodeBump',{'Height':t.noise(30.,1.),'Strength':.45,'Distance':.02}).outputs[0]
    b2=t.n('ShaderNodeBump',{'Height':t.noise(9.,1.),'Strength':.35,'Distance':.03}).outputs[0]
    p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':A.outputs[0],'Roughness':B[0],'Subsurface Weight':.35,'Subsurface Radius':(.20,.05,.03),'Subsurface Scale':1.,'IOR':1.38,'Normal':b,'Coat Weight':A.outputs['Alpha'],'Coat Roughness':.07,'Coat Normal':b2,'Coat IOR':1.42},subsurface_method='BURLEY')
    t.n('ShaderNodeOutputMaterial',{0:p.outputs[0]}); return t.m
def tooth_mat():
    t=NT('Enamel'); A=t.n('ShaderNodeAttribute',attribute_name='col')
    p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':A.outputs[0],'Roughness':.25,'Subsurface Weight':.3,'Subsurface Radius':(.10,.08,.05),'Subsurface Scale':1.,'IOR':1.55,'Coat Weight':.6,'Coat Roughness':.05},subsurface_method='BURLEY')
    t.n('ShaderNodeOutputMaterial',{0:p.outputs[0]}); return t.m
for o,m in((flesh,flesh_mat()),(teeth,tooth_mat())):
    o.data.materials.append(m); v=np.empty(len(o.data.vertices)*3,'f4'); o.data.shape_keys.key_blocks[0].data.foreach_get('co',v)
    a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v)
# ---------- saliva strands (tube meshes, ends ride the jaw) ----------
w=NT('Saliva'); g=w.n('ShaderNodeBsdfPrincipled',{'Base Color':(.95,.93,.90,1),'Roughness':.08,'Transmission Weight':.45,'IOR':1.34,'Coat Weight':1.}); w.n('ShaderNodeOutputMaterial',{0:g.outputs[0]})
from model import jaw_rot,TH,tongue_s
def strand(name,a,b,jb,r,sag):
    n,k=40,8; u=np.linspace(0,1,n); a,b=map(np.array,(a,b))
    def tube(b2,thin):
        P=a+(b2-a)*u[:,None]; P[:,2]-=sag*4*u*(1-u); P[:,1]+=.1*np.sin(u*np.pi)
        rr=r*(thin+(1.0)*(np.abs(2*u-1)**6)*2.2+.8*np.exp(-((u-.62)/.05)**2)); th=np.arange(k)*2*np.pi/k
        return (P[:,None]+np.stack([np.cos(th),np.sin(th),0*th],1)[None]*rr[:,None,None]).reshape(-1,3)
    f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]
    me=bpy.data.meshes.new(name); V=tube(b,.55); me.from_pydata(V.tolist(),[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=bpy.data.objects.new(name,me); col.objects.link(o); me.materials.append(w.m)
    o.shape_key_add(name='Basis'); s=o.shape_key_add(name='jaw_close'); y,z=jaw_rot(b[1],b[2],np.radians(-18.5)); b2=np.array([b[0],y if jb else b[1],z if jb else b[2]]); s.data.foreach_set('co',tube(b2,1.).ravel()); return o
def low(x,y,z): Y,Z=jaw_rot(y,z,TH); return (x,float(Y),float(Z))
ST=[strand('Strand1',(-1.13,1.42,1.24),low(-1.02,1.5,1.0),True,.022,.02),strand('Strand2',(.62,1.12,1.2),low(.80,1.32,1.0),True,.014,.05),strand('Strand3',(2.0,3.2,1.25),low(1.9,3.3,1.0),True,.024,.05)]
# ---------- timing ----------
T=np.arange(N)/FPS
def curve(k): k=np.array(k,float); return PchipInterpolator(k[:,0],k[:,1])(T)
key=dict(
 jaw_close=curve([(0,.95),(.2,.90),(1.2,.03),(1.8,0),(5,.04),(12,.06)]),
 uvula_x=.42*np.sin(2*np.pi*T/2.3)*curve([(0,.3),(4.5,.4),(6.0,1),(6.6,1.5),(8,.5),(12,.2)])+curve([(0,0),(5.9,0),(6.7,-1.0),(7.6,-.6),(12,0)]),
 uvula_y=.35*np.sin(2*np.pi*T/1.7+1)*curve([(0,.3),(5,.7),(12,.3)]),
 tongue_a=.8*np.sin(2*np.pi*T/2.6),tongue_b=.8*np.cos(2*np.pi*T/2.6),
 squeeze=.35*np.sin(2*np.pi*T/2.2)+curve([(0,0),(7,0),(8,.5),(9,0),(12,0)]),
 cords_close=curve([(0,.1),(9.0,.12),(9.7,.38),(10.4,.06),(10.95,-.08),(11.20,-.10),(11.36,1.),(12,1.)])+.012*np.sin(2*np.pi*T*9)*(T<11.2),
 false_close=curve([(0,0),(11.2,0),(11.42,1),(12,1)]))
def fc(ob_id,path,idx,vals):
    if not ob_id.animation_data: ob_id.animation_data_create()
    ob_id.keyframe_insert(path,index=idx,frame=1) if idx>=0 else ob_id.keyframe_insert(path,frame=1)
    ad=ob_id.animation_data; bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot); f=[c for c in bag.fcurves if c.data_path==path and (idx<0 or c.array_index==idx)][0]
    f.keyframe_points.clear(); f.keyframe_points.add(N); f.keyframe_points.foreach_set('co',np.c_[np.arange(1,N+1),vals].ravel().astype('f4'))
    for kp in f.keyframe_points: kp.interpolation='LINEAR'
    f.update()
for o in(flesh,teeth,*ST):
    sk=o.data.shape_keys
    for k in sk.key_blocks:
        if k.name in key: k.slider_min=-2;k.slider_max=2; fc(sk,f'key_blocks["{k.name}"].value',-1,key[k.name])
# ---------- camera: walking pace, then the drop ----------
WP=np.array([ # t, x,y,z, look x,y,z
 [0.0,.10,-2.25,.75,  0,3,.80],[.8,.06,-1.85,.45, 0,3.5,.35],[1.7,0,-.55,-.05, 0,5,.0],[2.7,-.12,.95,.02, 0,6.5,.15],[3.8,-.05,2.6,.18, 0,7.3,.35],[4.9,.10,4.15,.22, -.05,7.6,.45],
 [5.9,.32,5.55,.02, -.1,7.7,.30],[6.6,.50,6.7,-.20, .1,9.2,-1.9],[7.2,.42,7.75,-.50, .05,9.1,-4.6],[8.0,.14,8.8,-1.6, 0,8.6,-6.4],[8.9,0,9.12,-3.1, 0,8.3,-7.6],[9.7,0,9.0,-4.35, 0,8.25,-8.4],[10.6,0,8.66,-5.6, 0,8.2,-8.6],[11.3,0,8.42,-6.45, 0,8.2,-8.7],[12,0,8.40,-6.55, 0,8.2,-8.7]])
P=np.stack([PchipInterpolator(WP[:,0],WP[:,i])(T) for i in range(1,7)],1)
from scipy.ndimage import gaussian_filter1d
P=gaussian_filter1d(P,5,axis=0,mode='nearest')
STEP=.62; amp=curve([(0,0),(1.2,.3),(1.8,1),(5.8,1),(6.8,.25),(7.6,0),(12,0)])   # footfalls every STEP s
ph=np.pi*(T-1.24)/STEP; bob=amp*(.055*np.abs(np.sin(ph))-.03); swx=amp*.045*np.sin(ph); roll=amp*.012*np.sin(ph+.4)
rng=np.random.default_rng(2); hh=gaussian_filter1d(rng.standard_normal((N,3)),7,axis=0); hh/=hh.std(0)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); col.objects.link(cam); sc.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.01; cd.clip_end=100
cam.rotation_mode='QUATERNION'; Q=[]; L=[]; up=Vector((0,0,1)); pq=None
for i in range(N):
    p=Vector(P[i,:3])+Vector((swx[i],0,bob[i])); f=(Vector(P[i,3:])+Vector(hh[i]*.02)-p).normalized()
    pitch=math.asin(max(-1,min(1,-f.z))); u=Vector((0,math.sin(pitch),math.cos(pitch)))
    r=f.cross(u).normalized(); u=r.cross(f); m=Matrix((r,u,-f)).transposed().to_4x4()@Matrix.Rotation(roll[i]+.004*hh[i,2],4,'Z'); q=m.to_quaternion()
    if pq and pq.dot(q)<0: q=-q
    pq=q; Q.append(q); L.append(p)
Q=np.array([list(q) for q in Q]); L=np.array([list(p) for p in L])
for i in range(3): fc(cam,'location',i,L[:,i])
for i in range(4): fc(cam,'rotation_quaternion',i,Q[:,i])
fc(cd,'lens',-1,curve([(0,25),(2,20.5),(6,20),(8,19),(9.8,22),(12,27)]))
cd.dof.use_dof=True; fc(cd,'dof.focus_distance',-1,curve([(0,3.3),(1.5,3.0),(3,3.4),(4.6,3.2),(5.9,2.1),(6.6,2.),(7.5,3.),(9,4.),(10,3.3),(11.3,1.95),(12,1.9)])); cd.dof.aperture_fstop=22.
# ---------- light ----------
def light(name,typ,e,c,size,parent=None,loc=(0,0,0),rot=(0,0,0),**kw):
    l=bpy.data.lights.new(name,typ); l.energy=e; l.color=c
    if typ=='AREA': l.size=size
    else: l.shadow_soft_size=size
    for k,vv in kw.items(): setattr(l,k,vv)
    o=bpy.data.objects.new(name,l); col.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=parent; return o
def linear(o):                                     # softer fall-off so the depth stays readable
    l=o.data; l.use_nodes=True; nt=l.node_tree; e=nt.nodes['Emission']; f=nt.nodes.new('ShaderNodeLightFalloff'); f.inputs[0].default_value=1.; nt.links.new(f.outputs['Linear'],e.inputs['Strength']); return o
lamp=linear(light('Lamp','SPOT',1.,(1,.93,.88),.10,cam,(.42,.55,.10),(-.10,.07,0),spot_size=math.radians(88),spot_blend=1.))
fc(lamp.data,'energy',-1,curve([(0,46),(1.5,70),(3,92),(5,92),(6.2,70),(7,64),(8,80),(9,92),(10,80),(11.2,60),(12,60)]))
fill=light('Fill','POINT',1.,(1,.55,.50),.25,cam,(-.35,-.15,.25)); fc(fill.data,'energy',-1,curve([(0,4),(3,5),(6,3),(8,5),(12,3)]))
day=light('Daylight','AREA',160,(.62,.76,1),5,None,(1.8,-6,4),(math.radians(58),0,math.radians(16)))
deep=light('Deep','POINT',15,(1,.12,.09),.3,None,(0,8.3,-11.2)); rim=light('Rim','POINT',7,(1,.30,.26),.35,None,(-.6,9.2,-2.2))
wd=bpy.data.worlds.new('W'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
# ---------- render ----------
r=sc.render; r.engine='CYCLES'; r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=100; r.fps=FPS; sc.frame_start=1; sc.frame_end=N
c=sc.cycles; c.device='CPU'; c.samples=40; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.use_light_tree=False; c.transmission_bounces=4; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False; c.seed=0; c.use_animated_seed=True
r.use_motion_blur=True; flesh.cycles.use_motion_blur=teeth.cycles.use_motion_blur=False; r.motion_blur_shutter=.4; r.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('throat-walk.blend'),compress=True); print('saved')
