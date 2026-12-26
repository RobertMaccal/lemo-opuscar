import bpy,sys,numpy as np
f,out=sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(f) as (a,b): b.collections=['Body Male - Realistic','Skeleton - Realistic']
for c in b.collections: bpy.context.scene.collection.children.link(c)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='MULTIRES': m.levels=m.render_levels=3
        if m.type=='SUBSURF': m.levels=2
dg=bpy.context.evaluated_depsgraph_get(); D={}; V=[];F=[];n=0
for o in bpy.data.objects:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); v=np.empty(len(e.vertices)*3,'f4'); e.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]; t=np.empty(len(e.loop_triangles)*3,'i4'); e.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    if 'male_realistic' in o.name:
        k='body' if 'eye' not in o.name else 'eye'+o.name[-1]; D[k+'_v'],D[k+'_t']=v,t; print(k,len(v),len(t),v.min(0),v.max(0))
    else:
        V.append(v);F.append(t+n);n+=len(v)
D['bone_v'],D['bone_t']=np.concatenate(V),np.concatenate(F); print('bones',n,D['bone_v'].min(0),D['bone_v'].max(0)); np.savez(out,**D)
np.savez(out,**dict(D,body_v=D['body_v']-[-2.26435,0,0],eyeL_v=D['eyeL_v']-[-2.26435,0,0],eyeR_v=D['eyeR_v']-[-2.26435,0,0],bone_v=D['bone_v']-[-7.41057,0,0]))
