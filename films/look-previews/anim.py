# run inside scene.py (ANIM="first,step" or "=f,f,.."): port 60 frames, wide 108 frames, 24 fps; drawings change on twos, camera on ones
import time
A=os.environ['ANIM']; T=dict(port=60,wide=108)[shot]
fr=[int(v) for v in A[1:].split(',')] if A[0]=='=' else range(*(lambda a,s:(a,T,s))(*map(int,A.split(','))))
sm=lambda x:(lambda v:v*v*(3-2*v))(max(0,min(1,x)))
tex=[n for n in c.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0]
IM=[bpy.data.images.load(f"{HERE}/out/{'port' if shot=='port' else 'back'}_A_{i}.png") for i in range(9 if shot=='port' else 10)]
cy.max_bounces=4; r.use_persistent_data=True; cy.seed=1; base=c.location.copy(); os.makedirs(f'{HERE}/out/fr',exist_ok=True)
for f in fr:
    t=f/24; d=f//2; jit=(.0016*math.sin(t*31)+.001*math.sin(t*47),.0016*math.cos(t*37)+.001*math.sin(t*53))
    if shot=='port':
        k=f/T; tex.image=IM[max(0,min(8,(f-22)//2)) if 22<=f<40 else 0]
        c.location=base+Vector((jit[0]*.8,0,.004*math.sin(t*2.2))); CL.location.x=-t*.9
        aim((.16+.05*k+jit[0],-3.05+.42*k,1.30+jit[1]),(.16+.05*k,.4,1.22+.03*k),50,3.27-.42*k,2.0)
    else:
        k=sm(f/100)*.75+f/T*.25; tex.image=IM[d%10]; j=t-2.55  # he leans, then drops
        lean=sm(j/.45); fall=max(0,j-.32)
        c.location=base+Vector((.012*math.sin(t*1.7),.10*lean+1.5*fall,-.5*4.6*fall*fall)); c.rotation_euler=(-.20*lean-.55*fall,0,.02*math.sin(t*1.9)); c.hide_render=fall>1.15
        aim((-.28+.24*k+jit[0]*2,-3.35+1.45*k,1.28-.02*k+jit[1]*2),(.05,2.0,.86+.10*k),30,5.45-1.45*k,2.8)
    t0=time.time(); r.filepath=f'{HERE}/out/fr/{shot}_{f:03d}.png'; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t0,1),flush=True)
