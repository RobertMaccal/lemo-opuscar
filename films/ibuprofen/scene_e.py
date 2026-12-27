"""film 55.2 - 74 s: the liver, then with the filler the long way out (journey2.blend, its own camera, clock bent)"""
import sys; from kit import *; import grains as GR,motes as MT,handkit as HK,gut2 as g2; from scipy.ndimage import gaussian_filter1d as gf
F0,F1=1326,1776; F=np.arange(F0,F1+1); t=(F-1)/FPS; N=len(F); s=openb('journey2.blend'); cam=s.camera; D=np.load('../gut-journey/work/cam2.npz'); pos,TO=D['pos'],np.arange(len(D['pos']))/FPS
TM=cv(t,[(55.2,46.12),(56.0,46.42),(58,46.95),(61,47.65),(63.2,48.25),(64.2,48.85),(65.3,50.3),(66.3,51.85),(67.2,53.2),(68.4,56.0),(69.6,59.6),(70.5,62.0),(71.6,66.0),(72.6,70.2),(73.3,72.2),(74,73.3)]); TM=gf(TM,3,mode='nearest')
rb=[o for o in bpy.data.objects if o.name.startswith('RBC')]; keep={}
for o in rb: keep[o.name]={(c.data_path,c.array_index):get(c) for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves}
retime(F,TM*FPS+1); s.frame_start=F0; s.frame_end=F1; tr=45.6+(t-55.2)*.66
for o in rb:
    for (p,i),(x,y) in keep[o.name].items():
        if 'hide' in p: fc(o,p,-1,F,(t>65.2).astype(float))
        else: k=(y[-1]-y[0])/(x[-1]-x[0]); fc(o,p,i,F,y[0]+k*(tr*FPS+1-x[0]))
C=np.stack([np.interp(TM,TO,pos[:,i]) for i in range(3)],1)
# a slow look round while we drift through the lobule
bag=cam.animation_data.action.layers[0].strips[0].channelbags[0]; q=np.stack([get([c for c in bag.fcurves if c.data_path=='rotation_quaternion' and c.array_index==i][0])[1] for i in range(4)],1); ya=.16*np.sin((t-55.2)*.62)*s01(55.6,57.5,t)*(1-s01(62.6,64.2,t)); pi_=.10*np.sin((t-55.2)*.83+.6)*s01(55.6,57.5,t)*(1-s01(62.6,64.2,t)); Q=[]; pq=None
for i in range(N):
    m=(Quaternion(q[i]).to_matrix()@Matrix.Rotation(ya[i],3,'Y')@Matrix.Rotation(pi_[i],3,'X')).to_quaternion(); m=-m if pq and pq.dot(m)<0 else m; pq=m; Q.append(list(m))
fcs(cam,'rotation_quaternion',F,np.array(Q)); MC=np.array([np.array(Quaternion(x).to_matrix()) for x in Q])
_l=(t>55.6)&(t<64.4)
for o in rb:                                        # none may brush the lens
    p=np.stack([get([c for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if c.data_path=='location' and c.array_index==i][0])[1] for i in range(3)],1)
    if (np.linalg.norm(p-C,axis=1)[_l]).min()<.85: o.scale=(1e-4,)*3
# ---------- drug in the liver ----------
BL=g2.BL; s0,s1=g2.S_LO+.9,float(BL[2][-1])-.25; P0,TG,_s=BL; E1=nz(np.cross(TG,[.2,.9,.3])); E2=np.cross(TG,E1); at=lambda x,X:np.stack([np.interp(x,_s,X[:,i]) for i in range(X.shape[1])],-1); rg=np.random.default_rng(31); nm=1500; W0,Wf=GR.ico(2)
L=s1-s0; a0=rg.random(nm); la=nz(rg.normal(size=(nm,2)))*np.sqrt(rg.random(nm))[:,None]; sp=rg.uniform(.05,.10,nm); mr=rg.lognormal(-3.75,.32,nm).clip(.013,.050); ph=rg.uniform(0,6.28,(nm,3)); td=np.where(rg.random(nm)<.16,rg.uniform(58.2,62.4,nm),np.where(rg.random(nm)<.42,rg.uniform(63.62,64.22,nm),99.))
mo=GR.cloudmesh(bpy,'Motes',W0,Wf,nm,MT.material('MoteL',dull=True),np.ones((nm,3))); mo.visible_shadow=False; lv=mo.data.attributes.new('live','FLOAT','POINT'); fc(mo,'hide_render',-1,F,(t>65.4).astype(float)); print('liver s',s0,s1,'radius',at(np.array([s0,(s0+s1)/2,s1]),P0)[:,3])
# ---------- the filler ----------
PK=GR.Pack(1700,9,-3.45,.014,.075,.42); V2,F2=GR.ico(2); PK.shapes(V2); rr=np.random.default_rng(1); cols=np.array([[.56,.47,.29],[.45,.36,.20],[.64,.57,.40]])[rr.integers(0,3,PK.n)]; GM_=HK.NT('Grain'); GM_.out(GM_.n('ShaderNodeBsdfPrincipled',{'Base Color':GM_.at('col').outputs[0],'Roughness':.5,'Coat Weight':.4,'Subsurface Weight':.35,'Subsurface Radius':(.06,.05,.04),'Subsurface Scale':1.},subsurface_method='BURLEY').outputs[0]); go=GR.cloudmesh(bpy,'Grains',V2,F2,PK.n,GM_.m,cols); fc(go,'hide_render',-1,F,((t<66.6)|(t>73.4)).astype(float))
Pl=np.r_[pos,pos[-1:]+(pos[-1]-pos[-2])*np.arange(1,60)[:,None]]; Lp=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Pl,axis=0),axis=1))]; Tp=nz(gf(np.gradient(Pl,axis=0),8,axis=0,mode='nearest')); J1=nz(np.cross(Tp,[.15,.3,1.])); J2=np.cross(Tp,J1); g=np.maximum.accumulate(Lp+np.arange(len(Lp))*1e-6); pa=lambda x,X:np.stack([np.interp(x,g,X[:,i]) for i in range(3)],-1); ld=1.2+6.8*rg.random(PK.n)**.8; l2=nz(rg.normal(size=(PK.n,2)))*np.sqrt(rg.random(PK.n))[:,None]
def cb(f):
    n=f-F0; x=t[n]
    if x<65.4:
        u=(a0+sp*(x-55))%1.; c=at(s0+L*u,P0); sw=la+.06*np.sin(ph[:,:2]+x*.9); p=c[:,:3]+(at(s0+L*u,E1)*sw[:,:1]+at(s0+L*u,E2)*sw[:,1:])*(c[:,3]*.86)[:,None]; d=p-C[n]; l=np.linalg.norm(d,axis=1); p=p+nz(d)*np.maximum(.32-l,0)[:,None]; k=s01(0,.45,x-td); g_=np.clip(np.minimum(u,1-u)*12,0,1)*(1-.45*k)*(1+.9*np.exp(-((x-td-.12)/.12)**2)); GR.setv(mo,(p[:,None]+W0[None]*(mr*g_*np.clip(.4+l*.35,.4,1))[:,None,None]).reshape(-1,3)); lv.data.foreach_set('value',np.repeat(1-k,len(W0)).astype('f4'))
    if 66.5<x<73.5:
        o=np.interp(TM[n],TO,Lp[:len(TO)]); q=o+ld+.25*np.sin(PK.w[:,0]+x*1.3); w=float(cv(TM[n],[(52,.55),(54,.85),(60,.85),(61,.30),(62.4,.40),(64,1.3),(70,1.3),(71.6,.45),(73,.3)]));  p=pa(q,Pl)+(pa(q,J1)*l2[:,:1]+pa(q,J2)*l2[:,1:])*w; d=p-C[n]; l=np.linalg.norm(d,axis=1); p=p+nz(d)*np.maximum(.55-l,0)[:,None]; U=np.einsum('nij,nkj->nki',PK.turn(PK.w[:,5]*(x-66)*.8),PK.U); GR.setv(go,(p[:,None]+U*PK.R[:,None,None]*min(1.,(x-66.5)*2.)).reshape(-1,3))
g1=bpy.data.lights.new('DrugGlow','POINT'); g1.color=(.25,.72,1.); g1.shadow_soft_size=.8; go1=bpy.data.objects.new('DrugGlow',g1); s.collection.objects.link(go1); go1.visible_camera=False; fcs(go1,'location',F,C-MC[:,:,2]*2.2+MC[:,:,1]*.6); fc(g1,'energy',-1,F,cv(t,[(55.2,16),(63.6,16),(64.8,6),(65.3,0)]))
if __name__=='__main__': a=sys.argv[1:]; render(s,a[0],a[1],a[2],frames(a[3:]),cb)
