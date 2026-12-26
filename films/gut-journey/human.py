"""Finale: out of the light, round a whole human being; the skin turns to glass and the route we took lights up. metres. -> human.blend (frames 1753..)
Body and skeleton: Blender Studio Human Base Meshes 1.4.1 (CC0), exported to work/human.npz by human_export.py"""
import numpy as np,gut,gut2 as g2
from gut import s01
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
_src=open('scene.py').read(); exec(_src.split('flesh=mesh(')[0]); DUR=87.5; N=int(FPS*DUR); T=np.arange(N)/FPS; F0=1753
exec(_src[_src.index('# ---------- materials'):_src.index('def murk_group')]); exec(_src[_src.index('def curve(k)'):_src.index('key=dict(')]); exec(_src[_src.index('def fc(ob_id'):_src.index('for o in(flesh,teeth,*ST)')])
D=np.load('work/human.npz'); B,BT=D['body_v'].astype(float),D['body_t']; n3=gut.n3
def add(name,v,t,colr=None,mat=None,extra={}):
    m=bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',np.asarray(v,'f4').ravel()); m.loops.add(t.size); m.loops.foreach_set('vertex_index',np.asarray(t,'i4').ravel()); m.polygons.add(len(t)); m.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i4')); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
    m.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(v,'f4').ravel())
    if colr is not None: m.color_attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.asarray(np.c_[colr,np.ones((len(v),4-colr.shape[1]))],'f4').ravel())
    for k,x in extra.items(): m.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(x,'f4'))
    o=bpy.data.objects.new(name,m); col.objects.link(o); m.materials.append(mat) if mat else 0; o.cycles.use_motion_blur=False; return o
def vnorm(v,t): f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.stack([np.bincount(t.ravel(),np.repeat(f[:,i],3),len(v)) for i in range(3)],1); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def smooth(v,t,n,w=None):
    e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; a=np.r_[e[:,0],e[:,1]]; b=np.r_[e[:,1],e[:,0]]; c=np.bincount(a,minlength=len(v))
    for _ in range(n): v=np.stack([np.bincount(a,v[b,i],len(v)) for i in range(3)],1)/np.maximum(c,1)[:,None]
    return v
# ---- the change from skin to glass: a wave from the navel ----
WAVE=np.interp(T,[0,79.2,79.6,81.4,99],[-.3,-.3,.0,1.25,1.3])
def glass(t,sh,rim=(.16,.50,1.,1),keep=.02,gain=1.5,edge=3.):
    co=t.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; d=t.n('ShaderNodeVectorMath',{0:co,1:(0,-.09,1.04)},operation='DISTANCE').outputs['Value']; nz_=t.n('ShaderNodeTexNoise',{'Vector':co,'Scale':14.,'Detail':3.}).outputs[0]
    R=t.n('ShaderNodeValue'); R.name='Wave'; fc(t.t,'nodes["Wave"].outputs[0].default_value',-1,WAVE); q=t.M('SUBTRACT',t.M('SUBTRACT',R.outputs[0],d),t.M('MULTIPLY',t.M('SUBTRACT',nz_,.5),.16)); f=t.ramp(q,-.005,.03)
    fac=t.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']; p=t.M('POWER',fac,2.6); em=t.n('ShaderNodeEmission',{0:rim,1:gain}); tr=t.n('ShaderNodeBsdfTransparent'); g=t.n('ShaderNodeMixShader',{0:t.M('MULTIPLY',t.M('ADD',keep,t.M('MULTIPLY',p,.62)),t.M('SUBTRACT',1.,t.n('ShaderNodeAttribute',attribute_name='inner').outputs['Fac'])),1:tr.outputs[0],2:em.outputs[0]})
    band=t.M('EXPONENT',t.M('MULTIPLY',t.M('POWER',t.M('MULTIPLY',q,130.),2.),-1.)); be=t.n('ShaderNodeEmission',{0:(.35,.75,1.,1),1:t.M('MULTIPLY',band,edge)}); m=t.n('ShaderNodeMixShader',{0:f,1:sh,2:g.outputs[0]}); a=t.n('ShaderNodeAddShader',{0:m.outputs[0],1:be.outputs[0]}); t.n('ShaderNodeOutputMaterial',{0:a.outputs[0]})
# ---- skin ----
x,y,z=B.T; ax=abs(x); nr=vnorm(B,BT); cm=B*100
lo=n3(cm,.12,1); mid=n3(cm,.5,2); fi=n3(cm,2.2,3); C=np.tile([.46,.225,.145],(len(B),1)); C=C*(1+.05*lo+.05*mid+.05*fi)[:,None]; mx=lambda col,w:C+(np.array(col)-C)*np.clip(w,0,1)[:,None]; G=lambda p,r:np.exp(-(((np.c_[ax,y,z]-np.array(p))/np.array(r))**2).sum(1))
C=mx((.50,.16,.105),.55*G((.045,-.125,1.54),(.026,.03,.02))+.6*G((0,-.17,1.535),(.018,.03,.016))+.6*(ax>.078)*(z>1.51)*(z<1.6)+.35*s01(.80,.74,z)*(ax>.33)+.3*G((.125,-.05,.47),(.06,.06,.05))+.35*s01(.05,.0,z))
hz_=np.interp(y,[-.14,-.115,-.095,-.078,-.062,-.045,0,.03,.07],[1.655,1.647,1.632,1.606,1.572,1.578,1.545,1.518,1.505]); ear=(ax>.0765)&(y>-.075)&(y<-.005)&(z<1.583); hair=s01(-.004,.006,z-hz_+.0025*n3(cm,2.,9))*(z>1.5)*(~ear); C=mx((.075,.045,.032),hair*.70)
beard=s01(1.518,1.500,z)*s01(1.425,1.45,z)*(y<-.055)*(1-s01(1.55,1.56,z)); C=mx((.24,.135,.105),(beard+.7*G((0,-.155,1.517),(.03,.02,.006)))*.42*(1+.3*fi))
lipz=np.where(z>1.5025,(z-1.5025)/(.0085*(1-.35*(ax/.030)**2)),(1.5025-z)/(.0105*(1-.45*(ax/.030)**2))); lip=s01(1.12,.85,lipz)*s01(.031,.027,ax)*(y<-.115); C=mx((.40,.115,.095),lip*.85)
bz=1.5885+.0045*np.sin(np.clip((ax-.012)/.042,0,1)*np.pi*.75)-.004*s01(.04,.055,ax); brow=np.exp(-((z-bz)/.0042)**2)*s01(.010,.016,ax)*s01(.056,.046,ax)*(y<-.09); C=mx((.05,.03,.022),brow*.50)
C=mx((.27,.10,.075),.9*s01(.0145,.0115,np.sqrt((ax-.121)**2+(z-1.2)**2))*(y<-.05)); C=mx((.30,.12,.085),.5*G((0,-.12,1.016),(.008,.05,.008)))
V=gut.vein_net(cm,.13,.035,4,.35)*(.35+.65*(ax>.24)+.4*(z<.5)); C=C*(1-.16*np.clip(V,0,1)[:,None]*np.array([1,.55,.3])); mole=s01(3.0,3.3,n3(cm,2.8,77)); C=mx((.14,.06,.04),mole*.55); fre=s01(1.4,2.4,n3(cm,4.,78))*s01(1.2,1.4,z); C=C*(1-.14*fre)[:,None]
S=NT('Skin'); S.co=S.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; vo=S.n('ShaderNodeTexVoronoi',{'Vector':S.co,'Scale':520.}).outputs[0]; hh_=S.M('ADD',S.M('MULTIPLY',vo,.5),S.M('MULTIPLY',S.noise(150.,4.),1.)); bp=S.n('ShaderNodeBump',{'Height':hh_,'Strength':.38,'Distance':.0016}).outputs[0]
rg=S.M('ADD',.36,S.M('ADD',S.M('MULTIPLY',S.noise(30.,3.),.22),S.M('MULTIPLY',S.n('ShaderNodeAttribute',attribute_name='hair').outputs['Fac'],.35))); sk=S.n('ShaderNodeBsdfPrincipled',{'Base Color':S.n('ShaderNodeAttribute',attribute_name='col').outputs[0],'Roughness':rg,'Subsurface Weight':.22,'Subsurface Radius':(1.,.35,.2),'Subsurface Scale':.007,'IOR':1.4,'Normal':bp,'Coat Weight':S.M('MULTIPLY',.14,S.M('SUBTRACT',1.,S.n('ShaderNodeAttribute',attribute_name='hair').outputs['Fac'])),'Coat Roughness':.28},subsurface_method='BURLEY'); glass(S,sk.outputs[0])
# the lining of mouth and eye sockets would show as pockets once the skin is glass: a point is lining when it looks at more skin close by
from mathutils.bvhtree import BVHTree
ec=[(D[f'eye{s}_v'].max(0)+D[f'eye{s}_v'].min(0))/2 for s in'LR']; reg=((ax<.056)&(z>1.455)&(z<1.575)&(y<0))|(np.min([np.linalg.norm(B-e,axis=1) for e in ec],0)<.020); near_=(ax<.12)&(z>1.38)&(z<1.70); Tn=BT[near_[BT].any(1)]; bv=BVHTree.FromPolygons(B.tolist(),Tn.tolist()); inner=np.zeros(len(B)); ri=np.where(reg)[0]
for i in ri: inner[i]=bv.ray_cast(Vector(B[i]+nr[i]*.0004),Vector(nr[i]),.075)[0] is not None
E_=np.r_[BT[:,:2],BT[:,1:],BT[:,::2]]; cnt=np.maximum(np.bincount(E_.ravel(),minlength=len(B)),1)
for _ in range(6): inner=.5*inner+.5*(np.bincount(E_[:,0],inner[E_[:,1]],len(B))+np.bincount(E_[:,1],inner[E_[:,0]],len(B)))/cnt
inner=s01(.35,.65,inner)
fz=(ax<.066)&(z>1.45)&(z<1.63)&(y<.01); gx,gz=((x+.09)/.003).astype(int),((z-1.44)/.003).astype(int); ym=np.full((64,70),9.); np.minimum.at(ym,(gx[fz],gz[fz]),y[fz]); beh=np.zeros(len(B)); beh[fz]=y[fz]-ym[gx[fz],gz[fz]]      # how far behind the face
ed=np.min([np.linalg.norm(B-e,axis=1) for e in ec],0)
print('lining',int((inner>.5).sum()),'of',len(ri))
body=add('Body',B,BT,np.clip(C,.005,1),S.m,{'hair':hair,'brow':brow,'inner':inner}); body.shape_key_add(name='Basis'); k=body.shape_key_add(name='breath'); w=np.exp(-((z-1.2)/.13)**2)*(ax<.19)*s01(.2,.15,ax)*(.35+.65*s01(.02,-.06,y))+.35*np.exp(-((z-1.42)/.05)**2)*s01(.2,.1,ax); k.data.foreach_set('co',(B+nr*(.0085*w)[:,None]).astype('f4').ravel()); fc(body.data.shape_keys,'key_blocks["breath"].value',-1,.5-.5*np.cos(2*np.pi*(T-73)/3.6))
# ---- eyes ----
EY=NT('Eye'); ep=EY.n('ShaderNodeBsdfPrincipled',{'Base Color':EY.n('ShaderNodeAttribute',attribute_name='col').outputs[0],'Roughness':.22,'Coat Weight':1.,'Coat Roughness':.02,'IOR':1.4}); glass(EY,ep.outputs[0])
for s in'LR':
    v=D[f'eye{s}_v'].astype(float); c=(v.max(0)+v.min(0))/2
    from skimage.measure import marching_cubes
    th=np.linspace(0,np.pi,60); ph=np.linspace(0,2*np.pi,90,endpoint=False); q=np.stack([np.outer(np.sin(th),np.cos(ph)),-np.repeat(np.cos(th)[:,None],90,1),np.outer(np.sin(th),np.sin(ph))],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(59),np.arange(90),indexing='ij'); a=i*90+j; b=i*90+(j+1)%90; t=np.stack([np.c_[a.ravel(),b.ravel(),b.ravel()+90],np.c_[a.ravel(),b.ravel()+90,a.ravel()+90]],1).reshape(-1,3)
    r=np.repeat(th,90); an=np.tile(ph,60); ir=.46; e=np.tile([.70,.64,.60],(len(q),1)); red=s01(.7,1.3,r)*.35; e=e+(np.array([.62,.36,.30])-e)*red[:,None]; f=.5+.5*np.sin(an*23+3*np.sin(an*5)); ic=np.array([.085,.045,.018])*(.55+.8*f[:,None]*s01(.17,.42,r)[:,None]); w=s01(ir+.02,ir-.03,r)[:,None]; e=e*(1-w)+ic*w; e=e*(1-.75*np.exp(-((r-ir)/.03)**2))[:,None]; e=np.where((r<.175)[:,None],.002,e)
    R_=(v.max(0)-v.min(0)).mean()/2; v2=c+q*R_*(1+.045*s01(.5,.2,r))[:,None]; o=add('Eye'+s,v2,t[:,::-1],np.clip(e,0,1),EY.m,{'inner':np.ones(len(v2))})
# ---- hair: a buzz cut and eyebrows ----
def rods(nm,mask_attr,dens,L,rad,tilt,colr):
    n_,k_=4,3; zz=np.linspace(0,1,n_); V_=np.stack([np.repeat(tilt*zz**1.5*L,k_)+np.concatenate([rad*(1-.75*u)*np.cos(np.arange(3)*2.094) for u in zz]),np.concatenate([rad*(1-.75*u)*np.sin(np.arange(3)*2.094) for u in zz]),np.repeat(zz*L,k_)],1); m=bpy.data.meshes.new(nm); m.from_pydata(V_.tolist(),[],[(i*3+j,i*3+(j+1)%3,(i+1)*3+(j+1)%3,(i+1)*3+j) for i in range(n_-1) for j in range(3)]); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    p=body.data; H=NT(nm); pr=H.n('ShaderNodeBsdfPrincipled',{'Base Color':(*colr,1),'Roughness':.42}); fade=H.n('ShaderNodeValue'); fade.name='F'; fc(H.t,'nodes["F"].outputs[0].default_value',-1,np.interp(T,[80.0,80.6],[0,1])); H.n('ShaderNodeOutputMaterial',{0:H.n('ShaderNodeMixShader',{0:fade.outputs[0],1:pr.outputs[0],2:H.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]}); m.materials.append(H.m); so=bpy.data.objects.new(nm+'0',m); col.objects.link(so); so.hide_render=True
    k_f=(mask_attr[BT].min(1)>.35); tt=BT[k_f]; ar=np.linalg.norm(np.cross(B[tt[:,1]]-B[tt[:,0]],B[tt[:,2]]-B[tt[:,0]]),axis=1)/2; r=np.random.default_rng(5); n=int(ar.sum()*dens); pick=r.choice(len(tt),n,p=ar/ar.sum()); u=r.random((n,2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); P_=B[tt[pick,0]]*(1-u.sum(1))[:,None]+B[tt[pick,1]]*u[:,:1]+B[tt[pick,2]]*u[:,1:]; Nn=nr[tt[pick,0]]; return so,P_,Nn,r
def inst(nm,so,P_,Nn,Tn,sc_):                      # instances on a point mesh, z along Nn, x along Tn
    X=Tn-(Tn*Nn).sum(1,keepdims=True)*Nn; X/=np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(Nn,X); M_=np.stack([X,Y,Nn],2); from scipy.spatial.transform import Rotation as Ro; q=Ro.from_matrix(M_).as_euler('xyz'); m=bpy.data.meshes.new(nm); m.vertices.add(len(P_)); m.vertices.foreach_set('co',P_.astype('f4').ravel()); m.attributes.new('rot','FLOAT_VECTOR','POINT').data.foreach_set('vector',q.astype('f4').ravel()); m.attributes.new('sz','FLOAT','POINT').data.foreach_set('value',sc_.astype('f4')); o=bpy.data.objects.new(nm,m); col.objects.link(o)
    g=bpy.data.node_groups.new(nm,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); nn=g.nodes.new; ln=g.links.new; I_=nn('NodeGroupInput'); O_=nn('NodeGroupOutput'); oi=nn('GeometryNodeObjectInfo'); oi.inputs[0].default_value=so; ip=nn('GeometryNodeInstanceOnPoints'); ln(I_.outputs[0],ip.inputs[0]); ln(oi.outputs['Geometry'],ip.inputs['Instance'])
    a=nn('GeometryNodeInputNamedAttribute'); a.data_type='FLOAT_VECTOR'; a.inputs[0].default_value='rot'; er=nn('FunctionNodeEulerToRotation'); ln([q for q in a.outputs if q.enabled][0],er.inputs[0]); ln(er.outputs[0],ip.inputs['Rotation']); b=nn('GeometryNodeInputNamedAttribute'); b.data_type='FLOAT'; b.inputs[0].default_value='sz'; ln([q for q in b.outputs if q.enabled][0],ip.inputs['Scale']); ln(ip.outputs[0],O_.inputs[0]); o.modifiers.new('i','NODES').node_group=g; return o
so,P_,Nn,r=rods('Hair',hair,1.5e6,.0085,.000085,.70,(.030,.018,.012)); dirn=np.stack([.25*P_[:,0]/.08,-.6-0*P_[:,1],-.8+0*P_[:,2]],1)+r.normal(0,.35,(len(P_),3)); inst('HairI',so,P_,nz2:=(Nn+r.normal(0,.10,Nn.shape))/np.linalg.norm(Nn+0,axis=1,keepdims=True),dirn,r.uniform(.6,1.25,len(P_))); print('hair',len(P_))
so,P_,Nn,r=rods('Brow',brow,1.6e6,.0070,.000058,1.6,(.030,.018,.012)); dirn=np.stack([np.sign(P_[:,0]),0*P_[:,1],.35-12*(abs(P_[:,0])-.02)],1)+r.normal(0,.22,(len(P_),3)); inst('BrowI',so,P_,Nn,dirn,r.uniform(.6,1.2,len(P_))); print('brow',len(P_))
# ---- shorts ----
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter,map_coordinates
hs=.0024; lo_=np.array([-.26,-.19,.575]); nn_=np.array([217,152,185]); sel=(ax<.262)&(z>.52)&(z<1.04)&~((ax>.225)&(z>.70)&(z<.95)&(cKDTree(B[(ax>.30)&(z<.98)]).query(B)[0]<.03)); tb_=cKDTree(B[sel]); Bs,Ns=B[sel],nr[sel]
g_=np.stack(np.meshgrid(*[lo_[k]+hs*np.arange(nn_[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3); dd,ii=tb_.query(g_,workers=4); sd=(np.where(((g_-Bs[ii])*Ns[ii]).sum(1)<0,-dd,dd)).reshape(nn_); cl_=.026                 # signed distance to the skin
o_=sd<cl_; sd2=np.where(o_,-edt(o_),edt(~o_))*hs+cl_; X_=g_.reshape(*nn_,3); sd2=gaussian_filter(np.minimum(sd2,sd),2.2)                                             # closing: cloth bridges the hollows
c_=g_*100; an_=np.arctan2(g_[:,1],abs(g_[:,0])-.1); fold=(.0020*n3(c_*[1,1,.45],.22,31)+.0010*n3(c_*[1,1,.6],.6,32)+.0013*np.sin(g_[:,2]*95+2.2*n3(c_,.15,33))*s01(.82,.74,g_[:,2])).reshape(nn_); zz_=X_[...,2]; wzz=.975+.008*np.cos(np.arctan2(X_[...,1],X_[...,0])*2); wb=s01(wzz-.036,wzz-.033,zz_); fold=np.where(fold<-.002,-.002,fold)*(1-wb)
F_=np.maximum(np.maximum(sd2-(.0062+fold+.0012*wb+.0012*s01(.624,.621,zz_)),zz_-wzz),.602-zz_); v,tt,_,_=marching_cubes(gaussian_filter(F_,.6),0,spacing=(hs,)*3); v=v+lo_
q_=tb_.query(v,workers=4)[1]; dp=((v-Bs[q_])*Ns[q_]).sum(1); n_=vnorm(v,tt); n_=n_ if (n_*(v-np.array([0,0,0])*1)*[1,1,0]).sum()>0 else -n_; lid=(dp<.0005); tt=tt[~lid[tt].all(1)]; side=abs(n_[:,2])<.6; v=v+Ns[q_]*(np.maximum(.0035-dp,0)*side*(~lid))[:,None]; wb=s01(-.037,-.034,v[:,2]-(.975+.008*np.cos(np.arctan2(v[:,1],v[:,0])*2))); print('shorts',len(v))
cc=np.tile([.018,.020,.026],(len(v),1)); cc=np.where((wb>.5)[:,None],np.array([.045,.05,.06]),cc); FA_=NT('Cloth'); FA_.co=FA_.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; wv_=FA_.n('ShaderNodeTexWave',{'Vector':FA_.co,'Scale':260.,'Distortion':1.},bands_direction='Z').outputs[1]; cl=FA_.n('ShaderNodeBsdfPrincipled',{'Base Color':FA_.n('ShaderNodeAttribute',attribute_name='col').outputs[0],'Roughness':.75,'Sheen Weight':.5,'Sheen Roughness':.4,'Normal':FA_.n('ShaderNodeBump',{'Height':wv_,'Strength':.25,'Distance':.0008}).outputs[0]}); glass(FA_,cl.outputs[0],rim=(.10,.30,.75,1),keep=.10,gain=.55,edge=3.); sh=add('Shorts',v,tt,cc,FA_.m);
# ---- skeleton: thin-plate warp from its own proportions to this man's ----
LMK=[((0,-.03,1.76),(0,-.03,1.668)),((0,.055,1.67),(0,.048,1.60)),((0,-.147,1.70),(0,-.118,1.625)),((.032,-.13,1.655),(.032,-.108,1.574)),((0,-.135,1.555),(0,-.122,1.462)),((.07,-.03,1.66),(.066,-.035,1.59)),((0,.02,1.46),(0,.032,1.395)),((0,-.045,1.445),(0,-.050,1.375)),((0,-.135,1.27),(0,-.112,1.215)),((.14,-.05,1.20),(.128,-.045,1.165)),((0,.085,1.30),(0,.075,1.245)),((.175,0,1.42),(.172,.012,1.335)),((.09,-.03,1.455),(.085,-.022,1.385)),((.335,.0,1.165),(.292,.018,1.085)),((.42,-.02,.955),(.372,-.055,.862)),((.43,-.115,.78),(.424,-.115,.722)),((.415,-.17,.88),(.36,-.150,.80)),
 ((.135,-.05,1.06),(.128,-.045,1.015)),((.125,-.02,.905),(.105,-.012,.868)),((0,.06,1.0),(0,.058,.955)),((0,-.07,.90),(0,-.065,.855)),((0,.02,1.1),(0,.022,1.05)),((.11,-.02,.485),(.125,-.022,.475)),((.125,-.01,.08),(.178,.052,.082)),((.17,-.2,.012),(.245,-.108,.018)),((.115,.04,.03),(.172,.088,.028))]
a=np.array([p for p,_ in LMK]); b=np.array([q for _,q in LMK]); mir=a[:,0]>.001; fl=np.array([-1,1,1]); a=np.r_[a,a[mir]*fl]; b=np.r_[b,b[mir]*fl]; O=D['bone_v'].astype(float); O2=np.concatenate([RBFInterpolator(a,b,kernel='thin_plate_spline',smoothing=1e-6)(q) for q in np.array_split(O,12)])
out0=(inner<.02)&(beh<.008)&(ed>.019); Bo,No=B[out0],nr[out0]; tr=cKDTree(Bo)      # outer skin only
teeth=s01(.056,.046,abs(O2[:,0]))*s01(1.45,1.465,O2[:,2])*s01(1.59,1.575,O2[:,2])*s01(-.02,-.04,O2[:,1])      # jaws keep their true shape
for _ in range(6): dd,ii=tr.query(O2,workers=4); dep=((Bo[ii]-O2)*No[ii]).sum(1); out_=dep<.0035; O2=O2-No[ii]*(np.maximum(.0035-dep,0)*out_*(1-teeth))[:,None]
for _ in range(4):                                # then slide them back as one piece until the lips cover them
    _,ii=tr.query(O2,workers=4); need=((.003-((Bo[ii]-O2)*No[ii]).sum(1))*(teeth>.9)*(No[ii][:,1]<-.5)); sh_=float(np.percentile(need[teeth>.9],99.8)); print('jaw back mm',round(sh_*1000,1)); O2[:,1]+=max(sh_,0)*teeth
dep=((Bo[tr.query(O2,workers=4)[1]]-O2)*No[tr.query(O2,workers=4)[1]]).sum(1)
print('bones outside after fit',int((dep<0).sum()),'of',len(O2))
_f=teeth>.9; _d=O2[_f,1]-np.minimum(ym,0)[np.clip(((O2[_f,0]+.09)/.003).astype(int),0,63),np.clip(((O2[_f,2]-1.44)/.003).astype(int),0,69)]; print('jaw behind face, mm: min',round(1000*float(_d.min()),1),'p1',round(1000*float(np.percentile(_d,1)),1))
BO=NT('Bone'); BO.co=BO.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; bn=BO.noise(60.,4.); bc=BO.mix(bn,(.55,.50,.40,1),(.80,.76,.66,1)); bpn=BO.n('ShaderNodeBsdfPrincipled',{'Base Color':bc,'Roughness':.5,'Emission Color':(.55,.72,1.,1),'Emission Strength':.06,'Normal':BO.n('ShaderNodeBump',{'Height':BO.noise(240.,3.),'Strength':.3,'Distance':.001}).outputs[0]}); BO.n('ShaderNodeOutputMaterial',{0:bpn.outputs[0]}); bones=add('Skeleton',O2,D['bone_t'],None,BO.m)
# ---- organs: the very tubes we flew through, in place ----
MP=lambda p:np.stack([p[:,0]*.0080,-.128+p[:,1]*.0117,1.520+p[:,2]*.0083],1)
def pipe(C_,s0,s1,ds,nth,rf,cf):
    S_=np.arange(s0,s1,ds); c=g2.at(C_,S_); c=c+C_[1][-1]*np.maximum(S_-C_[2][-1],0)[:,None]; r=np.interp(S_,C_[2],C_[0][:,3]); T_=np.gradient(c,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); Y=np.empty_like(T_); y_=np.array([0,1.,0])
    for i in range(len(S_)): y_=y_-(y_@T_[i])*T_[i]; y_/=np.linalg.norm(y_); Y[i]=y_
    X=np.cross(T_,Y); th=np.arange(nth)*2*np.pi/nth; ss=np.repeat(S_,nth); tt=np.tile(th,len(S_)); D_=(X[:,None]*np.cos(th)[None,:,None]+Y[:,None]*np.sin(th)[None,:,None]).reshape(-1,3); cc=np.repeat(c,nth,0); R_=rf(ss,tt,np.repeat(r,nth),cc+D_); v=MP(cc+D_*R_[:,None]); i,j=np.meshgrid(np.arange(len(S_)-1),np.arange(nth),indexing='ij'); a=i*nth+j; b=i*nth+(j+1)%nth; t=np.stack([np.c_[a.ravel(),b.ravel()+nth,b.ravel()],np.c_[a.ravel(),a.ravel()+nth,b.ravel()+nth]],1).reshape(-1,3); return v,t,np.clip(cf(ss,tt,v*100),0,1)
def organ_mat(nm,alpha,glow):
    t=NT(nm); t.co=t.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; A=t.n('ShaderNodeAttribute',attribute_name='col').outputs[0]; p=t.n('ShaderNodeBsdfPrincipled',{'Base Color':A,'Roughness':.3,'Coat Weight':.7,'Coat Roughness':.1,'Emission Color':A,'Emission Strength':glow,'Normal':t.n('ShaderNodeBump',{'Height':t.noise(160.,4.),'Strength':.35,'Distance':.002}).outputs[0]}); fa=t.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']; t.n('ShaderNodeOutputMaterial',{0:t.n('ShaderNodeMixShader',{0:t.M('ADD',alpha,t.M('MULTIPLY',t.M('POWER',fa,1.6),1-alpha)),1:t.n('ShaderNodeBsdfTransparent').outputs[0],2:p.outputs[0]}).outputs[0]}); return t.m
OM=organ_mat('Organ',.42,.30); OL=organ_mat('Liver',.30,.16); OU=organ_mat('Lung',.05,.12)
tint=lambda c,f=.12:lambda s,th,v:np.array(c)*(1+f*n3(v,.6,5)+.10*n3(v,2.,6))[:,None]
PH=gut.dense(np.array([(0,-.3,-.1,.9),(0,2.5,.2,1.3),(0,6,.2,1.4),(0,8.6,-.6,1.2),(0,9.6,-2.8,1.0),(0,10.,-5.6,.75)]),160,-20)
pr=[('Pharynx',PH,-20,PH[2][-1],.1,40,lambda s,th,r,p:r,tint((.62,.16,.12))),('Oesophagus',gut.CA,0,gut.CA[2][-1],.12,40,lambda s,th,r,p:r*1.05*(1+.05*np.sin(s*5)),tint((.66,.20,.15))),('Stomach',gut.CB,100,gut.S_PYL,.12,90,lambda s,th,r,p:(r+.25)*(1+.02*n3(p,.5,3))*np.sqrt(np.clip((s-99.2)/2.2,0,1)),tint((.72,.22,.14))),
 ('SmallBowel',g2.G,gut.S_PYL,g2.S_IL,.10,44,lambda s,th,r,p:(r+.12)*(1+.045*np.sin(s*2.6+n3(p,.4,2))),tint((.80,.36,.24))),('Colon',g2.CO,600.2,g2.S_END,.10,72,lambda s,th,r,p:(r+.15)*(1-.17*(1-s01(698,702,s))*np.exp(-(np.abs((s/2.75+.33*np.floor(th/2.094))%1-.5)/.16)**2)-.07*np.abs(np.cos(1.5*th))**12),tint((.60,.26,.20))),
 ('Duct',g2.BL,300.4,g2.S_LO,.1,24,lambda s,th,r,p:r*.75,tint((.35,.45,.05))),('Gallbladder',g2.CY,400,g2.CY[2][-1]+1.2,.08,48,lambda s,th,r,p:r*np.sqrt(np.clip((g2.CY[2][-1]+1.2-s)/1.3,0,1)),tint((.20,.42,.06)))]
orgs=[]
def tuck(v,m=.012):                                # keep every organ under the skin
    v=np.array(v,float)
    for _ in range(5): _,ii=tr.query(v,workers=4); dep=((Bo[ii]-v)*No[ii]).sum(1); v=v-No[ii]*np.maximum(m-dep,0)[:,None]
    _,ii=tr.query(v,workers=4); print('least depth mm',round(1000*float(((Bo[ii]-v)*No[ii]).sum(1).min()),1)); return v
rw_=[]; 
for k,z_ in enumerate(np.arange(-53.5,-71,-2.75)): w_=7.6-.35*abs(k-2.5); xs=np.linspace(-w_,w_,7)*(1 if k%2 else -1); rw_+=[(x_+.4*np.sin(k*3+i_),8.6+.7*np.sin(i_*2.1+k),z_+.55*np.sin(i_*1.7+k*2),1.12) for i_,x_ in enumerate(xs)]
LP=g2.line(rw_,800); pr.append(('Loops',LP,800,LP[2][-1],.1,40,pr[3][6],pr[3][7]))
for nm,C_,s0,s1,ds,nth,rf_,cf in pr:
    s0=float(C_[2][np.argmax(MP(C_[0][:,:3])[:,2]<1.478)]) if nm=='Pharynx' else s0
    v,t,c=pipe(C_,s0,s1,ds,nth,rf_,cf); v=tuck(v) if nm not in('Pharynx',) else v; orgs.append(add(nm,v,t,c,OM))
def blob(nm,F_,lo,hi,h,cf,mat):
    ax_=[np.arange(a,b,h) for a,b in zip(lo,hi)]; g=np.stack(np.meshgrid(*ax_,indexing='ij'),-1); f=F_(g.reshape(-1,3)).reshape(g.shape[:3]); v,t,_,_=marching_cubes(f,0,spacing=(h,)*3); v=tuck(v+np.array(lo)); orgs.append(add(nm,v,t[:,::-1],np.clip(cf(0,0,v*100),0,1),mat))
el=lambda p,c,r:(np.sqrt((((p-np.array(c))/np.array(r))**2).sum(1))-1)*min(r); sm_=gut.smin; nn3=lambda p,f,s:n3(p*100,f,s)
ins=lambda p,m:(lambda q:m-((Bo[q[1]]-p)*No[q[1]]).sum(1))(tr.query(p,workers=4))     # keep organs inside the skin
blob('LiverO',lambda p:np.maximum(np.maximum(sm_(el(p,(-.060,-.035,1.215),(.078,.062,.062)),el(p,(.020,-.055,1.235),(.062,.036,.030)),.02),-(p[:,2]-(1.163+.35*(p[:,0]+.12)))*.9)+.0015*nn3(p,.35,8),ins(p,.018)),(-.15,-.115,1.13),(.095,.045,1.30),.0032,tint((.36,.07,.045)),OL)
for sg in(-1,1): blob('LungO',lambda p,sg=sg:np.maximum(np.maximum(el(p,(sg*.074,-.012,1.30),(.058,.075,.118)),-el(p,(.022,-.055,1.245),(.050,.052,.062))-.004),ins(p,.018))+.001*nn3(p,.5,4),(sg*.074-.07,-.10,1.17),(sg*.074+.07,.08,1.43),.0034,tint((.75,.36,.36)),OU)
blob('Heart',lambda p:sm_(el(p@np.array([[.82,0,-.57],[0,1,0],[.57,0,.82]]).T+0,np.array([[.82,0,-.57],[0,1,0],[.57,0,.82]])@np.array([.020,-.055,1.262]),(.036,.034,.050)),el(p,(0.004,-.035,1.318),(.017,.017,.034)),.015)+.0012*nn3(p,.7,3),(-.05,-.10,1.19),(.085,.01,1.37),.0026,tint((.50,.05,.045),.25),OM)
hb=orgs[-1]; bt=np.exp(-((T%.92)/.10)**2)+.6*np.exp(-(((T%.92)-.24)/.10)**2); ce=np.array([.02,-.055,1.262])
for i in range(3): fc(hb,'scale',i,1+.06*bt); fc(hb,'location',i,-ce[i]*.06*bt)
# ---- the light that retraces the way ----
def trail(nm,pts,r_,u0=0,L=None):
    p=np.array(pts); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; k=np.r_[True,np.diff(d)>1e-6]; p,d=p[k],d[k]; u=np.arange(0,d[-1],.0025); c=np.stack([np.interp(u,d,p[:,i]) for i in range(3)],1); c=gf1(c,3,axis=0,mode='nearest'); T_=np.gradient(c,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); n=10; A_=np.cross(T_,[.3,.9,.31]); A_/=np.linalg.norm(A_,axis=1,keepdims=True); E_=np.cross(T_,A_); th=np.arange(n)*2*np.pi/n; v=(c[:,None]+r_*(A_[:,None]*np.cos(th)[None,:,None]+E_[:,None]*np.sin(th)[None,:,None])).reshape(-1,3); i,j=np.meshgrid(np.arange(len(u)-1),np.arange(n),indexing='ij'); a=i*n+j; b=i*n+(j+1)%n; t=np.stack([np.c_[a.ravel(),b.ravel()+n,b.ravel()],np.c_[a.ravel(),a.ravel()+n,b.ravel()+n]],1).reshape(-1,3); return v,t,np.repeat(u,n),d[-1]
from scipy.ndimage import gaussian_filter1d as gf1
_p=MP(PH[0][:,:3]); _p=_p[_p[:,2]<1.488]; from scipy.interpolate import PchipInterpolator as _P; _w=np.array([(0,-.140,1.5035),(0,-.115,1.507),(0,-.088,1.507),(0,-.066,1.497),tuple(_p[0]+[0,0,.012]),tuple(_p[0])]); _u=np.linspace(0,5,120); PHm=np.concatenate([np.stack([_P(np.arange(6),_w[:,i])(_u) for i in range(3)],1),_p[1:]])
main=np.concatenate([PHm,MP(gut.CA[0][:-6,:3]),MP(gut.CB[0][(gut.CB[2]>102)&(gut.CB[2]<gut.S_PYL),:3]),MP(g2.G[0][g2.G[2]>gut.S_PYL,:3]),MP(g2.CO[0][g2.CO[2]>605,:3])]); v,t,u,L=trail('T',main,.0030); us=np.array([0,.10,.33,.62,1.])*L; HEAD=np.interp(T,[81.2,81.7,82.4,83.6,85.0],[0,.09*L,.24*L,.58*L,1.02*L]); HEAD=gf1(HEAD,4)
TM=NT('Trail'); ua=TM.n('ShaderNodeAttribute',attribute_name='u').outputs['Fac']; hd=TM.n('ShaderNodeValue'); hd.name='H'; fc(TM.t,'nodes["H"].outputs[0].default_value',-1,HEAD-.001); q=TM.M('SUBTRACT',hd.outputs[0],ua); on=TM.ramp(q,0.,.004); hot=TM.M('EXPONENT',TM.M('MULTIPLY',q,-16.)); te=TM.n('ShaderNodeEmission',{0:TM.mix(TM.M('MINIMUM',hot,1.),(1.,.42,.07,1),(1.,.88,.62,1)),1:TM.M('ADD',5.,TM.M('MULTIPLY',hot,22.))}); TM.n('ShaderNodeOutputMaterial',{0:TM.n('ShaderNodeMixShader',{0:on,1:TM.n('ShaderNodeBsdfTransparent').outputs[0],2:te.outputs[0]}).outputs[0]}); tro=add('Trail',np.where((v[:,2]<1.4)[:,None],tuck(v,.016),v),t,None,TM.m,{'u':u})
ub=np.interp(0,[0],[0]); ip=np.argmin(np.linalg.norm(main-MP(g2.PC[None])[0],axis=1)); up=np.linalg.norm(np.diff(main[:ip+1],axis=0),axis=1).sum(); v,t,u2,_=trail('B',np.concatenate([MP(g2.BL[0][:,:3])]),.0022); add('TrailB',v,t,None,TM.m,{'u':u2+up})
for i in range(1): 
    hp=np.stack([np.interp(HEAD,np.r_[0,np.cumsum(np.linalg.norm(np.diff(main,axis=0),axis=1))],main[:,k]) for k in range(3)],1)
# ---------- camera ----------
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); col.objects.link(cam); sc.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.01; cd.clip_end=60; cam.rotation_mode='QUATERNION'
az=np.radians(gf1(curve([(72.9,97),(74.,104),(76.,165),(78.0,238),(79.4,268),(82,276),(85,266),(87.5,262)]),6,mode='nearest')); di=gf1(curve([(72.9,.42),(74.2,.95),(76.0,1.9),(78.3,3.05),(80.2,3.0),(82.2,1.62),(83.5,1.55),(85.2,2.75),(87.5,3.1)]),6,mode='nearest'); zc=gf1(curve([(72.9,1.03),(74.2,1.06),(76,1.28),(78.3,1.12),(80.2,1.05),(82.2,1.22),(83.5,1.10),(85.2,.98),(87.5,.98)]),6,mode='nearest'); zl=gf1(curve([(72.9,1.03),(74.2,1.04),(76,1.10),(78.3,.90),(80.2,.90),(82.2,1.20),(83.5,1.08),(85.2,.88),(87.5,.86)]),6,mode='nearest')
rn=gf1(np.random.default_rng(6).standard_normal((N,3)),12,axis=0); rn/=rn.std(0); Lc=np.stack([di*np.cos(az),di*np.sin(az)-.03,zc],1)+rn*.0035; pq=None; Q=[]
for i in range(N):
    f=(Vector((0,-.03,zl[i]))-Vector(Lc[i])).normalized(); q=f.to_track_quat('-Z','Y'); q=-q if pq and pq.dot(q)<0 else q; pq=q; Q.append(list(q))
Q=np.array(Q); [fc(cam,'location',i,Lc[:,i]) for i in range(3)]; [fc(cam,'rotation_quaternion',i,Q[:,i]) for i in range(4)]; fc(cd,'lens',-1,curve([(73,38),(76,44),(78.3,50),(87.5,50)])); cd.dof.use_dof=False
# ---------- light ----------
def area(nm,loc,to,e,c,sx,sy):
    l=bpy.data.lights.new(nm,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=bpy.data.objects.new(nm,l); col.objects.link(o); o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.visible_camera=False; return o
dim=np.interp(T,[79.2,81.2,85,86.5],[1,.42,.42,.42])
for nm,loc,to,e,c,sx,sy in(('Key',(-1.7,-2.4,2.5),(0,0,1.15),95,(1,.90,.80),1.,1.4),('Fill',(2.4,-2.,1.2),(0,0,1.),16,(.65,.80,1),1.6,2.),('RimL',(-1.5,1.9,1.9),(0,0,1.1),95,(.55,.78,1),.5,2.),('RimR',(1.6,1.7,1.5),(0,0,1.),110,(1,.72,.50),.5,2.),('Top',(0,.4,3.2),(0,0,1.2),40,(.8,.9,1),1.,1.)): o=area(nm,loc,to,e,c,sx,sy); fc(o.data,'energy',-1,e*dim*(np.interp(T,[73,75.4,77.6],[.38,.42,1.]) if nm[:3]=='Rim' else 1))
# floor and backdrop
fl_=bpy.data.meshes.new('Floor'); fl_.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]); FL=NT('Floor'); gc=FL.n('ShaderNodeNewGeometry').outputs['Position']; ds_=FL.n('ShaderNodeVectorMath',{0:gc,1:(0,0,0)},operation='DISTANCE').outputs['Value']; FL.co=gc; fp=FL.n('ShaderNodeBsdfPrincipled',{'Base Color':(.012,.015,.020,1),'Roughness':FL.M('ADD',.16,FL.M('MULTIPLY',FL.noise(3.,4.),.16)),'IOR':1.5,'Specular IOR Level':.4}); FL.n('ShaderNodeOutputMaterial',{0:FL.n('ShaderNodeMixShader',{0:FL.ramp(ds_,1.2,3.4),1:fp.outputs[0],2:FL.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]}); fl_.materials.append(FL.m); fo=bpy.data.objects.new('Floor',fl_); col.objects.link(fo)
lk=bpy.data.collections.new('NoFloor'); lk.objects.link(fo); lk.collection_objects[0].light_linking.link_state='EXCLUDE'
for nm in('Key','Fill','RimL','RimR','Top'): bpy.data.objects[nm].light_linking.receiver_collection=lk      # the floor mirrors the man, not the lamps
wd=bpy.data.worlds.new('W'); sc.world=wd; wd.use_nodes=True; w=wd.node_tree; w.nodes.clear(); n=w.nodes.new; tc=n('ShaderNodeTexCoord'); vm_=n('ShaderNodeVectorMath'); vm_.operation='SUBTRACT'; vm_.inputs[1].default_value=(.5,.52,0); vs_=n('ShaderNodeVectorMath'); vs_.operation='MULTIPLY'; vs_.inputs[1].default_value=(.75,1,0); vl=n('ShaderNodeVectorMath'); vl.operation='LENGTH'; mr=n('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'; mr.inputs[1].default_value=0; mr.inputs[2].default_value=.62; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; mxc=n('ShaderNodeMix'); mxc.data_type='RGBA'; bg=n('ShaderNodeBackground'); bg.name='B'; ow=n('ShaderNodeOutputWorld'); w.links.new(tc.outputs['Window'],vm_.inputs[0]); w.links.new(vm_.outputs[0],vs_.inputs[0]); w.links.new(vs_.outputs[0],vl.inputs[0]); w.links.new(vl.outputs['Value'],mr.inputs[0]); w.links.new(mr.outputs[0],mxc.inputs[0]); I=[i for i in mxc.inputs if i.enabled]; I[1].default_value=(.0025,.0035,.006,1); I[2].default_value=(.030,.050,.075,1); w.links.new([o for o in mxc.outputs if o.enabled][0],bg.inputs[0]); w.links.new(bg.outputs[0],ow.inputs[0]); fc(w,'nodes["B"].inputs[1].default_value',-1,np.interp(T,[73,74.5,79.2,81.2],[2.2,1.,1.,.5]))
def show(o,a,b): v=np.where((T>=a)&(T<=b),0.,1.); fc(o,'hide_render',-1,v)
for o in(*orgs,bones,tro,bpy.data.objects['TrailB']): show(o,79.1,99)
r=sc.render; r.engine='CYCLES'; r.resolution_x=1080; r.resolution_y=1920; r.fps=FPS; sc.frame_start=F0; sc.frame_end=N; c=sc.cycles; c.device='CPU'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=24; c.sample_clamp_indirect=3; c.use_animated_seed=True; c.use_light_tree=False
r.use_motion_blur=True; r.motion_blur_shutter=.4; r.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('human.blend'),compress=False); print('saved',N)
