"""shared: open a scene of the first film, bend its clock, add keys, render with a per-frame callback"""
import bpy,sys,os,time,math,numpy as np
from scipy.interpolate import PchipInterpolator
from mathutils import Matrix,Vector,Quaternion
FPS=24; HERE=os.path.dirname(os.path.abspath(__file__)); GJ=os.path.join(HERE,'../gut-journey')
def s01(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(a): a=np.asarray(a,float); return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def cv(t,k): k=np.array(k,float); return PchipInterpolator(k[:,0],k[:,1:])(np.clip(t,k[0,0],k[-1,0])).squeeze()
def curves():
    for a in bpy.data.actions:
        for l in a.layers:
            for st in l.strips:
                for bag in st.channelbags: yield from bag.fcurves
def get(c): n=len(c.keyframe_points); x=np.empty(2*n,'f4'); c.keyframe_points.foreach_get('co',x); return x[::2].astype(float),x[1::2].astype(float)
def put(c,fr,v):
    kp=c.keyframe_points; n=len(fr)
    if len(kp)!=n: kp.clear(); kp.add(n)
    kp.foreach_set('co',np.c_[fr,v].ravel().astype('f4')); kp.foreach_set('interpolation',np.full(n,1,'i4')); c.update()
def retime(fr,old):
    """every key of the file: value at new frame fr[i] = old value at old frame old[i]"""
    for c in curves():
        x,y=get(c); v=np.interp(old,x,y)
        if 'hide' in c.data_path: v=np.round(v)
        put(c,fr,v)
def fc(idb,path,idx,fr,v):
    if not idb.animation_data or not idb.animation_data.action: idb.keyframe_insert(path,index=idx,frame=1)
    ad=idb.animation_data; bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot); f=[c for c in (bag.fcurves if bag else []) if c.data_path==path and (idx<0 or c.array_index==idx)]
    if not f: idb.keyframe_insert(path,index=idx,frame=1); bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot); f=[c for c in bag.fcurves if c.data_path==path and (idx<0 or c.array_index==idx)]
    put(f[0],fr,np.broadcast_to(np.asarray(v,float),(len(fr),)))
def fcs(idb,path,fr,V): [fc(idb,path,i,fr,V[:,i]) for i in range(V.shape[1])]
def quats(R):                                        # n x 3 x 3 -> continuous quaternions
    o=[]; p=None
    for m in R:
        q=Matrix(m.tolist()).to_quaternion()
        if p and p.dot(q)<0: q=-q
        p=q; o.append(list(q))
    return np.array(o)
def lookat(f,u): r=nz(np.cross(f,u)); u=np.cross(r,f); return np.stack([r,u,-f],-1)      # columns
def openb(name): bpy.ops.wm.open_mainfile(filepath=os.path.join(GJ,name)); return bpy.context.scene
def render(s,out,pct,smp,frames,cb=None):
    os.makedirs(out,exist_ok=True); s.render.resolution_percentage=int(pct); s.cycles.samples=int(smp)
    for f in frames:
        p=os.path.abspath(f'{out}/{f:04d}.png')
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f)
        if cb: cb(f)
        s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.rename(p+'.tmp.png',p); print('FRAME',f,round(time.time()-t,1),flush=True)
def frames(a):
    F=[]
    for f in a:
        st=1
        if ':' in f: f,st=f.split(':')
        x,_,y=f.partition('-'); F+=range(int(x),int(y or x)+1,int(st))
    return F
