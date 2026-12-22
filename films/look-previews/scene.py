"""Real 3D airliner (Blender Cycles) with the 2D drawn man standing in it as a lit, shadow-casting card.
scene.py <look A|B|C> <port|wide> <scale%> <samples> <threads>"""
import bpy,sys,math,random,os; from mathutils import Vector
look,shot,pc,spp,th=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); HERE=os.path.dirname(os.path.abspath(__file__)); random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def h(x): 
    v=[int(x[i:i+2],16)/255 for i in (1,3,5)]; return tuple(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in v)+(1,)
K=dict(A=dict(wall='#a09c9c',floor='#4a4a58',seat='#36507a',seat2='#c77f4a',metal='#9aa6b8',cloud='#a9bdd8',sky0='#0d1734',sky1='#4d74a4',moon='#fff2d6',mP=9,key='#bcd2ee',kP=.9,warm='#ffae62',wP=1.7,world=.32,noise=.10),
       B=dict(wall='#efeae1',floor='#d9d3c8',seat='#f3efe7',seat2='#f3efe7',metal='#e6e0d6',cloud='#fbf8f2',sky0='#cfcac0',sky1='#f2eee6',moon='#d8463a',mP=2.2,key='#fffaf0',kP=1.6,warm='#fff3e0',wP=.6,world=.75,noise=.03),
       C=dict(wall='#3a8796',floor='#123640',seat='#1b4a56',seat2='#1b4a56',metal='#3b7680',cloud='#e08a54',sky0='#0b2a35',sky1='#f0a060',moon='#ffe9c0',mP=7,key='#ffa860',kP=1.5,warm='#5fb4b8',wP=2.2,world=.55,noise=.06))[look]
def mat(n,c,rough=.75,em=0,noise=None,metal=0,scale=3):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Base Color'].default_value=h(c)
    a=K['noise'] if noise is None else noise
    if a:  # painterly brush variation in the colour
        co=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,scale,scale*4); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Detail'].default_value=6; ns.inputs['Distortion'].default_value=1.2
        hs=t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=h(c); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=1-a*2; mr.inputs['To Max'].default_value=1+a*2
        t.links.new(co.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],ns.inputs['Vector']); t.links.new(ns.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],hs.inputs['Value']); t.links.new(hs.outputs[0],b.inputs['Base Color'])
    if em: b.inputs['Emission Color'].default_value=h(c); b.inputs['Emission Strength'].default_value=em
    return m
WALL,FLOOR,SEAT,SEAT2,MET,CLOUD=mat('w',K['wall']),mat('f',K['floor']),mat('s',K['seat'],.85,scale=6),mat('s2',K['seat2'],.85),mat('m',K['metal'],.35,metal=.0 if look=='B' else .5),mat('c',K['cloud'],1,em=dict(A=.10,B=.05,C=.22)[look],noise=0)
def add(o,m,smooth=True,name=None):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth: o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def box(x,y,z,sx,sy,sz,m,bev=.02,seg=5,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False)
    b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(sx,sy,sz)*.49); b.segments=seg; b.harden_normals=False; return add(o,m)
def tube(pts,r,m,cyc=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); cu.materials.append(m); return o
def rrect(w,hh,r,n=10,cx=0,cz=0):
    out=[]
    for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):
            a=math.pi/2*(k+i/n); out.append((cx+sx*(w/2-r)+r*math.cos(a),cz+sz*(hh/2-r)+r*math.sin(a)))
    return out
def mesh(v,f,m,smooth=True):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); return add(o,m,smooth)
def loft(rings,m,cap=False):
    n=len(rings[0]); v=[p for r in rings for p in r]; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rings)-1) for j in range(n)]; return mesh(v,f,m)
def light(kind,loc,to,e,c,size=1,sy=None,vis=True):
    d=bpy.data.lights.new('l',kind); d.energy=e; d.color=h(c)[:3]
    if kind=='AREA': d.size=size; d.shape='RECTANGLE'; d.size_y=sy or size
    elif kind=='SPOT': d.spot_size=size; d.spot_blend=.8; d.shadow_soft_size=.05
    elif kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new('l',d); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); o.visible_camera=False; return o
def card(img,x,y,z,height,nrm,emit,tilt=0):
    """the drawing: partly self-lit so the painting stays true, partly lit by the scene; casts its own shadow"""
    im=bpy.data.images.load(f'{HERE}/out/{img}_{look}.png'); w=height*im.size[0]/im.size[1]
    o=mesh([(-w/2,0,0),(w/2,0,0),(w/2,0,height),(-w/2,0,height)],[(0,1,2,3)],MET,False); o.location=(x,y,z); o.rotation_euler=(tilt,0,nrm)
    uv=o.data.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
    m=bpy.data.materials.new('card'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; tx=N('ShaderNodeTexImage'); tx.image=im; e=N('ShaderNodeEmission'); e.inputs[1].default_value=emit; d=N('ShaderNodeBsdfDiffuse'); a=N('ShaderNodeAddShader'); tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); ou=N('ShaderNodeOutputMaterial')
    for p,q in ((tx.outputs[0],e.inputs[0]),(tx.outputs[0],d.inputs[0]),(e.outputs[0],a.inputs[0]),(d.outputs[0],a.inputs[1]),(tx.outputs[1],mx.inputs[0]),(tr.outputs[0],mx.inputs[1]),(a.outputs[0],mx.inputs[2]),(mx.outputs[0],ou.inputs[0])): t.links.new(p,q)
    o.data.materials.clear(); o.data.materials.append(m); return o
def clouds(area,n,rmin,rmax,vox=.35):
    obs=[]
    for i in range(n):
        x,y,z=area(i); r=random.uniform(rmin,rmax); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=(1.25,1.1,.72); obs.append(o)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o=bpy.context.object
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
    for sc_,st in ((2.4,.9),(1.0,.5),(.45,.2)):
        t=bpy.data.textures.new('t','CLOUDS'); t.noise_scale=sc_; t.noise_depth=2; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=st; d.mid_level=.5
    s=o.modifiers.new('s','SMOOTH'); s.iterations=4; add(o,CLOUD); return o
def sky(angle=0):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; co=t.nodes.new('ShaderNodeTexCoord'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.22; mr.inputs[2].default_value=.42; cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=h(K['sky1']); cr.color_ramp.elements[1].color=h(K['sky0'])
    t.links.new(co.outputs['Generated'],sp.inputs[0]); t.links.new(sp.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],cr.inputs[0]); 
    lp=t.nodes.new('ShaderNodeLightPath'); ma=t.nodes.new('ShaderNodeMapRange'); ma.inputs[3].default_value=K['world']; ma.inputs[4].default_value=1.0; t.links.new(lp.outputs[0],ma.inputs[0]); t.links.new(ma.outputs[0],bg.inputs[1]); t.links.new(cr.outputs[0],bg.inputs[0])
def moon(loc,r,to):
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=r,fill_type='NGON',location=loc); o=bpy.context.object; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('Z','Y').to_euler(); m=mat('moon',K['moon'],1,em=K['mP']*.32,noise=0); add(o,m,False); return o
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
def aim(loc,to,lens,focus,f): co.location=loc; co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.dof.use_dof=True; cam.dof.focus_distance=focus; cam.dof.aperture_fstop=f
def seat(x,y,m,face=1,d=0):
    """aircraft seat facing +x (toward the nose)"""
    box(x,y,.45,.52,.50,.16,m,.07); box(x-.29*face,y,.92,.15,.50,.86,m,.07,6,(0,-.16*face,0)); box(x-.36*face,y,1.36,.13,.34,.20,SEAT2 if look=='A' else m,.055,6,(0,-.16*face,0))
    for s in (-.27,.27): box(x+.02,y+s,.66,.46,.055,.05,MET,.02)
if shot=='port':
    # cabin wall (plane y=1) seen from the aisle; windows cut as real holes, clouds outside
    z0,z1=-.2,2.6; W=[-1.54,-.46,.62,1.70]
    def wall():
        wv,wf=[],[]; n=44
        for cx in W:
            hole=rrect(.42,.62,.18,10,cx,1.38); outer=[]
            for px,pz in hole:
                dx,dz=px-(cx),pz-1.38; k=min(.54/max(abs(dx),1e-6),(1.22 if dz>0 else 1.58)/max(abs(dz),1e-6)); outer.append((cx+dx*k,1.38+dz*k))
            b=len(wv); q=len(hole); wv+= [(x,1.0,z) for x,z in outer]+[(x,1.0,z) for x,z in hole]+[(x+ (x-cx)*-.10,1.13,z-(z-1.38)*.10) for x,z in hole]
            wf+=[(b+i,b+(i+1)%q,b+q+(i+1)%q,b+q+i) for i in range(q)]+[(b+q+i,b+q+(i+1)%q,b+2*q+(i+1)%q,b+2*q+i) for i in range(q)]
            tube([(x,.985,z) for x,z in rrect(.50,.70,.22,10,cx,1.38)],.018,MET,True)
        mesh(wv,wf,WALL,False)
    wall()
    for x in (-1.0,.08,1.16): box(x-.0,.995,1.3,.008,.01,2.6,MET,.003)
    box(0,.62,2.14,7,.72,.34,WALL,.12,8); box(0,.42,1.955,7,.05,.02,mat('strip',K['warm'],1,em=1.6 if look!='B' else .5,noise=0),.005)
    box(0,.94,.86,7,.10,.05,MET,.02); box(0,.80,2.62,7,.60,.70,WALL,.04); box(0,1.02,-.05,7,.10,.50,WALL,.01)
    seat(1.22,.46,SEAT)
    # seat of the man
    box(-.44,.56,.86,.24,.54,1.30,SEAT,.10,6,(0,-.10,0)); box(-.49,.54,1.52,.20,.38,.26,SEAT2 if look=='A' else SEAT,.06,6,(0,-.14,0))
    c=card('port',-.10,.22,-.02,1.80,0,dict(A=.62,B=.70,C=.80)[look])
    # tray and glass
    box(.72,.10,.80,.46,.36,.025,MET,.01); 
    gm=bpy.data.materials.new('glass'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.03; b.inputs['IOR'].default_value=1.06
    def cyl(r,d,x,y,z,m): bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=(x,y,z)); return add(bpy.context.object,m)
    cyl(.050,.105,.62,.02,.866,gm); tube([(.62+.050*math.cos(a*math.pi/24),.02+.050*math.sin(a*math.pi/24),.918) for a in range(48)],.0022,mat('rim','#ffffff',.2,em=.7,noise=0),True); cyl(.047,.034,.62,.02,.834,mat('bourbon',{'A':'#d9822b','B':'#c8362c','C':'#ff9a4a'}[look],.2,em=.55,noise=0))
    CL=clouds(lambda i:(random.uniform(-7,9),random.uniform(6,16),random.uniform(-2.2,.12)),60,.9,1.9,.22); sky()
    moon((2.75,19,2.55),.55,(0,0,1.4))
    light('SUN',(6,9,5),(0,0,1.2),3.2*K['kP'],K['key'],.03); light('AREA',(1.6,.75,1.5),(0,.1,1.2),7*K['kP'],K['key'],.5,.6)
    light('SPOT',(-.35,.35,1.93),(.35,.05,.8),30*K['wP'],K['warm'],1.15); light('AREA',(-1.5,-2.4,2.2),(0,.6,1.2),(10 if look!='B' else 46),K['key'] if look!='C' else K['warm'],2.5)
    aim((.16,-3.05,1.30),(.16,.4,1.22),50,3.27,2.0)
else:
    # tail of the aircraft: ribs, floor, the open rear stair, and the drop
    ring=lambda y,w=2.5,hh=2.55,cz=1.12:[(x,y,z) for x,z in rrect(w,hh,.95,14,0,cz)]
    sh=loft([ring(-3.6),ring(2.0)],WALL)
    for i in range(7): tube(ring(-3.0+i*.82,2.44,2.49),.05,MET,True)
    tube(ring(2.02,2.42,2.47),.10,MET,True)
    box(0,-.8,-.055,1.72,5.6,.09,FLOOR,.02)
    glow=mat('glow',K['warm'] if look!='C' else K['key'],1,em=(5 if look!='B' else 1.2),noise=0)
    for s in (-1,1): 
        for i in range(8): box(s*.72,-3+i*.68,.005,.035,.34,.02,glow,.008)
    n=11
    for i in range(n): box(0,2.22+i*.30,-.16-i*.215,1.15,.31,.045,FLOOR if look!='B' else MET,.012); box(0,2.08+i*.30,-.125-i*.215,1.15,.02,.02,glow,.005)
    for s in (-1,1):
        tube([(s*.63,1.9,.92),(s*.63,2.2,.86),(s*.63,2.2+n*.30,.80-n*.215)],.026,MET); 
        for i in range(0,n,2): tube([(s*.63,2.22+i*.30,-.14-i*.215),(s*.63,2.22+i*.30,.83-i*.215)],.014,MET)
        box(s*.66,2.2+n*.15,-.26-n*.1075,.05,n*.37,.12,MET,.02,4,(-math.atan(.215/.30),0,0))
    c=card('back',.0,2.06,-.035,1.86,0,dict(A=.34,B=.60,C=.42)[look])
    clouds(lambda i:((random.uniform(-26,26)),(yy:=random.uniform(12,60)),-9.5+random.uniform(-1.5,1.6)+(yy-12)*.03+abs(random.gauss(0,1))*(1.4 if random.random()<.25 else .2)),210,2.2,4.6,.55); sky()
    moon((9.2,75,9.4),4.2 if look!='B' else 4.8,(0,-4,1.5))
    light('SUN',(5,40,18),(0,0,0),(3.0 if look!='B' else 2.4)*K['kP'],K['key'],.02); light('AREA',(0,6.5,2.6),(0,0,1.0),60*K['kP'],K['key'],2.6)
    light('AREA',(0,-2.4,2.25),(0,.5,0),(14 if look!='B' else 45)*K['wP'],K['warm'],1.2)
    aim((-.28,-3.35,1.28),(.05,2.0,.86),30,5.45,2.8)
r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,pc; r.threads_mode='FIXED'; r.threads=th
cy=sc.cycles; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=6; cy.transparent_max_bounces=8; cy.sample_clamp_indirect=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
sc.view_settings.view_transform='Standard' if look=='B' else 'AgX'; sc.view_settings.look='None' if look=='B' else 'AgX - Medium High Contrast'; sc.view_settings.exposure=dict(A=1.15 if shot=='port' else .9,B=-.30,C=1.0 if shot=='port' else .8)[look]
r.image_settings.file_format='PNG'; r.filepath=f'{HERE}/out/r_{look}_{shot}.png'
if os.environ.get('ANIM'): exec(open(f'{HERE}/anim.py').read()); sys.exit()
vl=sc.view_layers[0]; bpy.ops.render.render(write_still=True)

if look=='B': # a pencil line round the 3D forms: render surface direction, find its edges later
    m=bpy.data.materials.new('n'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=(.4,.4,.4); a.inputs[2].default_value=(.5,.5,.5); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
    for ob in sc.objects:
        if ob.type in('MESH','CURVE') and ob.data.materials and ob.data.materials[0] and ob.data.materials[0].name!='card': ob.data.materials[0]=m
        elif ob.type=='LIGHT': ob.hide_render=True
    for x in bpy.data.materials['card'].node_tree.nodes:
        if x.type=='EMISSION': x.inputs[1].default_value=0
        if x.type=='BSDF_DIFFUSE':
            for l in list(x.inputs[0].links): bpy.data.materials['card'].node_tree.links.remove(l)
            x.inputs[0].default_value=(0,0,0,1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=0; [sc.world.node_tree.links.remove(l) for l in list(sc.world.node_tree.nodes['Background'].inputs[1].links)]
    cam.dof.use_dof=False; cy.samples=6; cy.use_denoising=False; sc.view_settings.exposure=0; r.filepath=f'{HERE}/out/n_{look}_{shot}.png'; bpy.ops.render.render(write_still=True)
