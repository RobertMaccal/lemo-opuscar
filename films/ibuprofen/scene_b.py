"""film 21 - 46.5 s: down the esophagus, the fall, the acid, the tablet comes apart, through the valve (gut-journey.blend, clock bent)"""
import sys; from kit import *; import grains as GR,pill as PL,track as K,gut; from scipy.ndimage import gaussian_filter1d as gf
F0,F1=505,1116; F=np.arange(F0,F1+1); t=(F-1)/FPS; N=len(F); TM=cv(t,K.TB)
s=openb('gut-journey.blend'); cam=s.camera; retime(F,TM*FPS+1); s.frame_start=F0; s.frame_end=F1
def old(path,n): return np.stack([get(c)[1] for i in range(n) for c in cam.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if c.data_path==path and c.array_index==i],1)
C=old('location',3); M=np.array([np.array(Quaternion(q).to_matrix()) for q in old('rotation_quaternion',4)])
SC=np.array([K.sT(x) for x in TM]); SC=gf(np.maximum.accumulate(SC),4,mode='nearest')
# ---------- the tablet's way ----------
pulse=np.sin(2*np.pi*t/1.86); PC=np.zeros((N,3)); AX=np.zeros((N,3)); a=np.load('work/cam_a.npz')
sp=SC+2.28+.26*np.sin(2*np.pi*t/1.86-1.1); T_F=27.55; T_S=29.75; i=t<=T_F; PC[i]=K.at(sp[i]); AX[i]=K.at(sp[i],K.TAN); jF=np.flatnonzero(i)[-1]; e=PC[jF]; v0=(PC[jF]-PC[jF-3])*FPS/3; hit=np.array([4.35,8.05,-40.0])
i=(t>T_F)&(t<=T_S); k=((t[i]-T_F)/(T_S-T_F)); d=T_S-T_F; PC[i]=np.stack([e[0]+(hit[0]-e[0])*(k*1.25-.25*k**2),e[1]+(hit[1]-e[1])*k,e[2]+(hit[2]-e[2])*(.62*k+.38*k**2)],1)
ah=cv(t,[(29.7,2.9),(30.6,2.6),(31.4,2.25),(33.5,2.0),(36,2.15),(40,2.6),(43.2,3.0),(46.5,3.4)]); sc=SC+ah; under=K.at(sc)+np.stack([.05*np.sin(t*1.1),.04*np.sin(t*.9+1),-.10+.05*np.sin(t*1.3)],1)
i=t>T_S; w=s01(T_S,31.3,t[i])[:,None]; sink=hit+np.stack([0*t[i],0*t[i],-1.1*(t[i]-T_S)],1); PC[i]=sink*(1-w)+under[i]*w; j=t>31.3; PC[j]=under[j]
al=nz(np.where((t<=T_F)[:,None],AX,AX[jF])); up=np.tile([.15,1,.2],(N,1)); R=[]; q0=None
for n in range(N):
    x=al[n]; y=nz(np.cross(up[n],x)); z=np.cross(x,y); B=np.stack([x,y,z],1); roll=.5*np.sin(t[n]*.8); tum=0 if t[n]<T_F else 4.4*(1-math.exp(-(t[n]-T_F)*1.1)) if t[n]<T_S else 4.4*(1-math.exp(-(T_S-T_F)*1.1))+.34*(t[n]-T_S)
    m=Matrix(B.tolist())@Matrix.Rotation(roll,3,'X')@Matrix.Rotation(tum,3,Vector((.25,.9,.3)).normalized()); R.append(np.array(m))
R=np.array(R); Q=quats(R)
# underwater the label turns to the lens while the film comes off
def face(n): f=nz(C[n]-PC[n]); x=nz(np.cross([0,0,1.],f)); return np.stack([x,np.cross(f,x),f],1)
want=np.array([face(n)@np.array(Matrix.Rotation(.30*math.sin(t[n]*.7),3,'Y')@Matrix.Rotation(.35+.10*(t[n]-31),3,'Z')@Matrix.Rotation(-.35,3,'X')) for n in range(N)]); QW=quats(want); w=s01(29.8,30.9,t); 
for n in range(N):
    if w[n]>0: a_=Quaternion(Q[n]); b_=Quaternion(QW[n]); b_=-b_ if a_.dot(b_)<0 else b_; Q[n]=list(a_.slerp(b_,float(w[n])))
Q=np.array([Q[0]]+[Q[n] if (Q[n]@Q[n-1])>=0 else -Q[n] for n in range(1,N)]); 
for n in range(1,N): 
    if Q[n]@Q[n-1]<0: Q[n]=-Q[n]
R=np.array([np.array(Quaternion(q).to_matrix()) for q in Q]); wa=(1-s01(21.05,21.9,t))[:,None]; ia=np.minimum(F-1,len(a['C'])-1); PC=PC*(1-wa)+a['pill'][ia]*wa; C=C*(1-wa)+a['C'][ia]*wa; qa=quats(a['M'][ia]); qb=quats(M)
QC=[]
for n in range(N): x,y=Quaternion(qb[n]),Quaternion(qa[n]); y=-y if x.dot(y)<0 else y; QC.append(list(x.slerp(y,float(wa[n,0]))))
for n in range(N): x,y=Quaternion(Q[n]),Quaternion(a['q'][ia[n]]); y=-y if x.dot(y)<0 else y; Q[n]=list(x.slerp(y,float(wa[n,0])))
# the lens keeps an eye on the tablet
look=np.array([-np.array(Quaternion(q).to_matrix())[:,2] for q in QC]); upc=np.array([np.array(Quaternion(q).to_matrix())[:,1] for q in QC]); tg=nz(PC-C); g=(.55*s01(22,23,t)*(1-s01(27.2,27.8,t))+.62*s01(27.8,28.4,t)*(1-s01(29.5,30.2,t))+.72*s01(31.0,31.8,t)*(1-s01(36,41,t)*.7)*(1-s01(42,43.4,t)))[:,None]; look=nz(look*(1-g)+tg*g); look=nz(gf(look,3,axis=0,mode='nearest'))
MC=lookat(look,upc); fcs(cam,'location',F,C); fcs(cam,'rotation_quaternion',F,quats(MC)); fc(cam.data,'dof.focus_distance',-1,F,np.clip(np.linalg.norm(PC-C,axis=1),1,6)); np.savez('work/cam_b.npz',F=F,C=C,M=MC,sc=sc,SC=SC,R=R,PC=PC)
# ---------- rings: one closes behind the tablet and pushes, the lower sphincter opens for it ----------
gp=lambda p:gut.CA[2][np.argmin(((gut.CA[0][None,:,:3]-p[:,None])**2).sum(2),1)]
pS=gf(gp(PC),2,mode='nearest'); ng=bpy.data.node_groups['Squeeze']; V=lambda n,v:fc(ng,f'nodes["{n}"].outputs[0].default_value',-1,F,v); gate=s01(21.7,22.6,t)*(1-s01(26.7,27.4,t))
V('WaveA_s',pS-1.02); V('WaveA_a',gate*(.40+.20*np.sin(2*np.pi*t/1.86-1.6))); V('WaveB_s',pS+3.0+.5*pulse); V('WaveB_a',gate*.60); lo=1-s01(gut.S_LES-1.7,gut.S_LES-.5,pS)*(t<29)-(t>=29); V('LES_a',.95*lo); V('LES2_a',.55*lo)
ok_=bpy.data.objects['Acid'].data.shape_keys; c=[c for c in ok_.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if '"crater"' in c.data_path][0]; u=t-T_S; put(c,F,get(c)[1]+.40*np.clip((u+.05)/.08,0,1)*np.exp(-np.clip(u-.04,0,9)*4))
# ---------- the tablet, its film, its crumbs ----------
pl=PL.pill(bpy); pl.rotation_mode='QUATERNION'; fcs(pl,'location',F,PC); fcs(pl,'rotation_quaternion',F,Q); P0,_=PL.shape(); L_=len(P0); nrm=np.empty(L_*3,'f4'); pl.data.vertices.foreach_get('normal',nrm); nrm=nrm.reshape(-1,3); q_=np.hypot(P0[:,0],P0[:,1])<.03; nrm[q_]=np.c_[0*P0[q_,0],0*P0[q_,0],np.sign(P0[q_,2])]
rc_=np.hypot(P0[:,0],P0[:,1]); wc_=s01(.24,.10,rc_)[:,None]; nrm=nz(nrm*(1-wc_)+np.c_[P0[:,:2]*.4,np.sign(P0[:,2])*.6]*wc_); rg=np.random.default_rng(7); n1=PL.n3(P0,2.6,3)*.6+PL.n3(P0,6.5,4)*.3+PL.n3(P0,15,9)*.14; n1=np.argsort(np.argsort(np.round(n1,5),kind='stable'))/L_; n1[q_&(P0[:,2]>0)]=n1[q_&(P0[:,2]>0)].mean(); n1[q_&(P0[:,2]<0)]=n1[q_&(P0[:,2]<0)].mean(); n2=PL.n3(P0,9,5)*.6+PL.n3(P0,24,6)*.4; n3_=(PL.n3(P0,30,8)+PL.n3(P0,46,18)+PL.n3(P0,60,28)+PL.n3(P0,38,38))/2; sd=rg.uniform(-1,1,(60,3))*[PL.L,PL.W,PL.H]*1.05; dd=np.linalg.norm(P0[:,None]-sd[None],axis=2); dd.sort(1); ck=np.exp(-(((dd[:,1]-dd[:,0])+.012*n2)/.035)**2)
import handkit as HK
def core(m,peelnode=True):
    T_=m.node_tree; on=[n for n in T_.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=on.inputs[0].links[0].from_socket; at=T_.nodes.new('ShaderNodeAttribute'); at.attribute_name='nz'; pv=T_.nodes.new('ShaderNodeValue'); pv.name='peel'; mr=T_.nodes.new('ShaderNodeMapRange'); sb=T_.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; T_.links.new(pv.outputs[0],sb.inputs[0]); T_.links.new(at.outputs['Fac'],sb.inputs[1]); T_.links.new(sb.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=-.01; mr.inputs[2].default_value=.02
    return T_,on,src,mr.outputs[0]
for o in (pl,): o.data.attributes.new('nz','FLOAT','POINT').data.foreach_set('value',n1.astype('f4'))
CH=HK.NT('Chalk'); tc=CH.n('ShaderNodeTexCoord').outputs['Object']; nn=lambda sc_,d=2.:CH.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':sc_,'Detail':d}).outputs[0]
bs=CH.n('ShaderNodeBsdfPrincipled',{'Base Color':CH.n('ShaderNodeMix',{0:nn(14.,3.),6:(.66,.60,.47,1),7:(.86,.83,.74,1)},data_type='RGBA').outputs[2],'Roughness':.75,'Subsurface Weight':.4,'Subsurface Radius':(.07,.055,.04),'Subsurface Scale':1.,'Normal':CH.n('ShaderNodeBump',{'Height':CH.M('ADD',nn(34.,2.),CH.M('MULTIPLY',nn(90.,1.),.5)),'Strength':.8,'Distance':.02}).outputs[0]},subsurface_method='BURLEY'); CH.out(bs.outputs[0])
T_,on,src,pk=core(pl.data.materials[0]); bs2=T_.nodes.new('ShaderNodeBsdfPrincipled'); bs2.subsurface_method='BURLEY'; bs2.inputs['Roughness'].default_value=.8; bs2.inputs['Subsurface Weight'].default_value=.4; bs2.inputs['Subsurface Radius'].default_value=(.07,.055,.04); bs2.inputs['Subsurface Scale'].default_value=1.
tx=T_.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=30; tx.inputs['Detail'].default_value=3; ob=T_.nodes.new('ShaderNodeTexCoord'); T_.links.new(ob.outputs['Object'],tx.inputs['Vector']); mc=T_.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; mc.inputs[6].default_value=(.60,.53,.40,1); mc.inputs[7].default_value=(.86,.82,.72,1); T_.links.new(tx.outputs[0],mc.inputs[0]); T_.links.new(mc.outputs[2],bs2.inputs['Base Color']); bp=T_.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.02; T_.links.new(tx.outputs[0],bp.inputs['Height']); T_.links.new(bp.outputs[0],bs2.inputs['Normal']); mx=T_.nodes.new('ShaderNodeMixShader'); T_.links.new(pk,mx.inputs[0]); T_.links.new(src,mx.inputs[1]); T_.links.new(bs2.outputs[0],mx.inputs[2]); T_.links.new(mx.outputs[0],on.inputs[0])
peel=cv(t,[(30.9,-.05),(31.6,.06),(32.4,.45),(33.2,.85),(33.8,1.05),(47,1.05)]); fc(T_,'nodes["peel"].outputs[0].default_value',-1,F,peel); T_.nodes['wet'].outputs[0].default_value=1.
# the film itself, lifting off in shreds
_,FA_=PL.shape(); kp_=np.hypot(P0[:,0],P0[:,1])>.05; rm_=np.cumsum(kp_)-1; fa=FA_[kp_[FA_].all(1)]; fm=HK.mk('Film',P0[kp_],rm_[fa]); fm.data.materials.append(pl.data.materials[0]); fm.rotation_mode='QUATERNION'; fcs(fm,'location',F,PC); fcs(fm,'rotation_quaternion',F,Q); fm.data.attributes.new('nz','FLOAT','POINT').data.foreach_set('value',n1[kp_].astype('f4')); FT=HK.NT('FilmMat'); at_=FT.at('nz').outputs['Fac']; pv=FT.n('ShaderNodeValue'); pv.name='peel'; hole=FT.M('MAXIMUM',FT.ramp(FT.M('SUBTRACT',pv.outputs[0],at_),.10,.13),.12); sh=FT.n('ShaderNodeBsdfPrincipled',{'Base Color':(.90,.88,.82,1),'Roughness':.28,'Subsurface Weight':.3,'Subsurface Radius':(.05,.045,.04),'Subsurface Scale':1.}); FT.out(FT.n('ShaderNodeMixShader',{0:hole,1:sh.outputs[0],2:FT.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]); fm.data.materials.clear(); fm.data.materials.append(FT.m); fc(FT.t,'nodes["peel"].outputs[0].default_value',-1,F,peel)
fc(pl,'hide_render',-1,F,(t>35.45).astype(float)); fc(fm,'hide_render',-1,F,((t<31)|(t>33.95)).astype(float))
PK=GR.Pack(7000,5,-3.75,.009,.075,.48); V2,F2=GR.ico(2); PK.shapes(V2); rr=np.random.default_rng(1); cols=np.array([[.72,.68,.56],[.60,.55,.42],[.80,.78,.70]])[rr.integers(0,3,PK.n)]; GM_=HK.NT('Grain'); GM_.out(GM_.n('ShaderNodeBsdfPrincipled',{'Base Color':GM_.at('col').outputs[0],'Roughness':.7,'Subsurface Weight':.35,'Subsurface Radius':(.06,.05,.04),'Subsurface Scale':1.,'Emission Color':(.85,.95,1,1),'Emission Strength':.0},subsurface_method='BURLEY').outputs[0])
go=GR.cloudmesh(bpy,'Grains',V2,F2,PK.n,GM_.m,cols); DU=GR.Pack(4200,11); DU.R=np.exp(np.random.default_rng(2).normal(-5.0,.35,4200)).clip(.004,.02); V1,Fa=GR.ico(1); DU.shapes(V1,.2); do=GR.cloudmesh(bpy,'Dust',V1,Fa,DU.n,GM_.m,np.tile([.75,.72,.62],(DU.n,1))); [fc(o,'hide_render',-1,F,(t<(33.6 if o is go else 31.5)).astype(float)) for o in(go,do)]
cloud=lambda n,A,dust=False:GR.cloud(t[n],A,R[n],sc[n],C[n],PC[n],dust)
def diss(x): return float(1-s01(45.2,47.4,x))                                  # the glow scene takes over from here
BV,BF=GR.ico(2); nb=150; rb=np.random.default_rng(6); bt=rb.uniform(31.1,41,nb); br_=rb.lognormal(-3.9,.45,nb).clip(.007,.045); bp0=PK.P[rb.integers(0,900,nb)]; bw=rb.uniform(0,6.28,(nb,2)); bo=GR.cloudmesh(bpy,'Fizz',BV,BF,nb,bpy.data.materials['Bubble'])
sib={q.name:q for q in bpy.data.objects}
def cb(f):
    n=f-F0; x=t[n]
    if 31<x<35.5:
        sw=1+.20*float(s01(32.8,34.1,x)); rgh=float(s01(31.9,33.6,x)); cr=float(s01(32.9,34.4,x)); kt=float(cv(x,[(33.8,0),(35.4,1.6)])); er=s01(0,.6,kt-n1*.98); X=P0*sw*(1-.42*er)[:,None]+nrm*(rgh*(.020*n2+.012*n3_)-.085*cr*ck-.02*er)[:,None]; GR.setv(pl,X)
    if 31<=x<=34: pe=peel[n]; lf=s01(-.10,.16,pe-n1); GR.setv(fm,(P0*(1.012+.0*lf)[:,None]*(1+.20*float(s01(32.8,34.1,x)))+nrm*(.004+.13*lf**1.6*(1+.5*n2))[:,None]+.05*lf[:,None]*np.sin(P0[:,[1,2,0]]*5+x*2))[kp_])
    if x>=33.6: X,u=cloud(n,PK); an=u*.5*PK.w[:,5]; U=np.einsum('nij,nkj->nki',PK.turn(an),PK.U); GR.setv(go,(X[:,None]+U*(PK.R*(1+.12*float(s01(32.8,34.1,x)))*(1-.42*float(s01(35.5,41,x)))*float(1-s01(45.6,47.6,x+.0)))[:,None,None]).reshape(-1,3))
    if x>=31.5: X,u=cloud(n,DU,True); GR.setv(do,(X[:,None]+DU.U*(DU.R*np.clip(u*3,0,1))[:,None,None]).reshape(-1,3))
    a_=x-bt; on_=(a_>0)&(a_<3.2); X=PC[n]+(bp0*1.1)@R[n].T*(1+.4*np.clip(a_,0,2))[:,None]+np.stack([.05*np.sin(a_*7+bw[:,0]),.05*np.sin(a_*6+bw[:,1]),.75*np.clip(a_,0,9)],1); GR.setv(bo,(X[:,None]+BV[None]*(br_*on_*np.clip(a_*8,0,1))[:,None,None]).reshape(-1,3))
bo.hide_render=False
# ---------- light ----------
key=bpy.data.lights.new('PillKey','AREA'); key.size=1.1; key.color=(1.,.97,.88); ko=bpy.data.objects.new('PillKey',key); s.collection.objects.link(ko); ko.visible_camera=False; ko.rotation_mode='QUATERNION'; gr=bpy.data.collections.new('PillLit'); [gr.objects.link(o) for o in (pl,fm,go,do)]; ko.light_linking.receiver_collection=gr
pp=C+MC[:,:,0]*.9+MC[:,:,1]*1.1-MC[:,:,2]*.5; fcs(ko,'location',F,pp); fcs(ko,'rotation_quaternion',F,quats(lookat(nz(PC-pp),MC[:,:,1]))); fc(key,'energy',-1,F,cv(t,[(21,0),(27.4,4),(28.2,13),(30,15),(31.2,11),(34,8),(36,7),(43,7),(46.5,6)]))
s.cycles.use_animated_seed=True; s.cycles.transparent_max_bounces=48
if __name__=='__main__': a=sys.argv[1:]; render(s,a[0],a[1],a[2],frames(a[3:]),cb)
