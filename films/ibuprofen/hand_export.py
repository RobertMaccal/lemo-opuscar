import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2],use_scripts=False)
o=bpy.data.objects['Hand  - Realistic']; md=o.modifiers[0]; print('levels',md.levels,md.sculpt_levels,md.render_levels,md.total_levels)
a=o.data.attributes['.sculpt_face_set'].data; fs=np.array([q.value for q in a]); print('sets',np.unique(fs,return_counts=True))
D={}
for lv in (0,md.total_levels):
    md.levels=lv; bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); nl=np.array([p.loop_total for p in m.polygons]); lv_=np.array([l.vertex_index for l in m.loops]); k='0' if lv==0 else '1'; D['v'+k]=v.reshape(-1,3); D['l'+k]=lv_; D['n'+k]=nl; print(lv,len(v)//3,len(nl),np.unique(nl))
D['fs']=fs; D['mat']=np.array(o.matrix_world); np.savez(sys.argv[-1],**D)
