"""render.py OUTDIR PCT SAMPLES frames...   (a-b ranges; skips frames that exist)"""
import bpy,sys,os,time
out,pct,sm,*fr=sys.argv[1:]; F=[]
for f in fr:
    a,_,b=f.partition('-'); F+=range(int(a),int(b or a)+1)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.environ.get('BLEND','gut-journey.blend'))); s=bpy.context.scene
s.render.resolution_percentage=int(pct); s.cycles.samples=int(sm)
for f in F:
    p=os.path.abspath(f'{out}/{f:04d}.png')
    if os.path.exists(p): continue
    t=time.time(); s.frame_set(f); s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.rename(p+'.tmp.png',p); print('FRAME',f,round(time.time()-t,1),flush=True)
