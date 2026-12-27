"""film 45.4 - 49.4 s: the acid is neutralised, the grains dissolve into light, the villi; ends diving at the wall (journey2.blend)"""
import sys; from kit import *; import grains as GR,track as K,gut,gut2 as g2,handkit as HK; from scipy.ndimage import gaussian_filter1d as gf
F0,F1=1091,1190; F=np.arange(F0,F1+1); t=(F-1)/FPS; N=len(F); b=np.load('work/cam_b.npz'); fb=b['F']
s=openb('journey2.blend'); cam=s.camera; TM=cv(t,[(45.4,53.0),(47,54.2),(48.4,55.0),(49.6,55.5)]); retime(F,TM*FPS+1); s.frame_start=F0; s.frame_end=F1
for n in('Papilla','Small'): fc(bpy.data.objects[n],'hide_render',-1,F,0*t)
def ext(a):                                          # scene b's track, carried on past its end
    i=np.clip(F-F0+(F0-fb[0]),0,len(fb)-1); return a[i]
Sb=b['SC']; v_=(Sb[-1]-Sb[-6])*FPS/5; ia=F-fb[0]; S0=np.where(ia<len(fb),Sb[np.clip(ia,0,len(fb)-1)],Sb[-1]+v_*(ia-len(fb)+1)/FPS)
S1=cv(t,[(45.4,Sb[F0-fb[0]]),(46.0,Sb[int(46.0*FPS)+1-fb[0]]),(46.6,56.6),(47.4,63.6),(48.0,67.6),(48.6,69.6),(49.6,70.5)]); w=s01(45.8,46.4,t); SC=gf(S0*(1-w)+S1*w,3,mode='nearest')
C0=K.at(SC); L0=nz(K.at(SC+2.6)-C0); wb=(1-s01(45.7,46.3,t))[:,None]; bi=np.clip(ia,0,len(fb)-1); C=b['C'][bi]*wb+C0*(1-wb); look=nz(-b['M'][bi][:,:,2]*wb+L0*(1-wb))
# the wall we dive at
s_w=71.6; cw=K.at(s_w); tw=K.at(s_w,K.TAN); j=np.argmin(((g2.G[0][:,:3]-cw)**2).sum(1)); cc=g2.G[0][j]; up0=np.array([0,0,1.]); dn=nz(-up0+up0@tw*tw); side=np.cross(tw,dn); dw=nz(dn*.55+side*.83); tgt=cc[:3]+dw*(cc[3]-.10); d2=nz(dw*.80+tw*.60); end=tgt-d2*.62
kd=s01(47.5,49.5,t)[:,None]; C=C*(1-kd)+(end+d2*(t-49.5)[:,None]*.25)*kd; kl=s01(47.1,48.7,t)[:,None]; look=nz(look*(1-kl)+nz(tgt-C)*kl); look=nz(gf(look,3,axis=0,mode='nearest'))
u=b['M'][0+bi[0]][:,1]; U=[]; w0=np.array([0,0,1.])
for f in look: u=u*.97+w0*.03; r=nz(np.cross(f,u)); u=np.cross(r,f); U.append(u)
U=np.array(U); M=lookat(look,U); fcs(cam,'location',F,C); fcs(cam,'rotation_quaternion',F,quats(M)); fc(cam.data,'lens',-1,F,cv(t,[(45.4,17.5),(46.4,17),(47.6,16.5),(49.6,20)])); fc(cam.data,'dof.focus_distance',-1,F,cv(t,[(45.4,2.8),(47,2.6),(48.2,1.4),(49.6,.55)])); fc(cam.data,'dof.aperture_fstop',-1,F,cv(t,[(45.4,22),(48,22),(49.4,16)]))
np.savez('work/cam_c.npz',F=F,C=C,M=M,SC=SC,tgt=tgt,d2=d2,dw=dw)
# grains, still going
ah=cv(t,[(43.2,3.0),(46.5,3.4),(48,3.4),(49.5,2.8)]); sc=np.minimum(SC+ah,999); R=b['R'][bi]; PC=K.at(sc); n1=GR.Pack(7000,5,-3.75,.009,.075,.48); V2,F2=GR.ico(2); n1.shapes(V2)
rr=np.random.default_rng(1); cols=np.array([[.72,.68,.56],[.60,.55,.42],[.80,.78,.70]])[rr.integers(0,3,n1.n)]; GM_=HK.NT('Grain'); GM_.out(GM_.n('ShaderNodeBsdfPrincipled',{'Base Color':GM_.at('col').outputs[0],'Roughness':.7,'Subsurface Weight':.35,'Subsurface Radius':(.06,.05,.04),'Subsurface Scale':1.},subsurface_method='BURLEY').outputs[0]); go=GR.cloudmesh(bpy,'Grains',V2,F2,n1.n,GM_.m,cols)
# the drug, dissolved: motes of light
nm=5200; rg=np.random.default_rng(21); par=rg.integers(0,n1.n,nm); V0,Fm=GR.ico(2); mr=rg.lognormal(-4.75,.35,nm).clip(.0045,.019); la=nz(rg.normal(size=(nm,2)))*np.sqrt(rg.random(nm))[:,None]; ds=rg.normal(0,1.,nm); tb=rg.uniform(45.75,47.35,nm); ph=rg.uniform(0,6.28,(nm,4))
import motes as MT
mo=GR.cloudmesh(bpy,'Motes',V0,Fm,nm,MT.material(),np.tile([1,1,1.],(nm,1))); mo.visible_shadow=False
def motes(n,X):
    x=t[n]; a=np.maximum(x-tb,0); p0=X[par]; sg=sc[n]+(ds*1.25+.35)*float(cv(x,[(45.7,.8),(47.5,1.25),(49.5,1.5)])); c=K.at(sg); rl=GR.lr(c)*np.minimum(1,.45+.55*s01(0,2.2,a)); T_=K.at(sg,K.TAN); e1=nz(np.cross(T_,[.1,.2,1.])); e2=np.cross(T_,e1); sw=la+.10*np.sin(ph[:,:2]*3+x*(.8+ph[:,2:]*.2)); q=c+(e1*sw[:,:1]+e2*sw[:,1:])*(rl*.97)[:,None]; k=s01(0,1.3,a)[:,None]; q=p0*(1-k)+q*k
    k2=(s01(47.7,49.4,x)*(ph[:,3]<3.4)*.0)*1.; d_=q-C[n]; l=np.linalg.norm(d_,axis=1); q=q+d_/l[:,None]*np.maximum(.28-l,0)[:,None]; return q,np.clip(a*4,0,1)*(1-0*k2)
def cb(f):
    n=f-F0; x=t[n]; X,u=GR.cloud(x,n1,R[n],sc[n],C[n],PC[n]); an=u*.5*n1.w[:,5]; Uo=np.einsum('nij,nkj->nki',n1.turn(an),n1.U); GR.setv(go,(X[:,None]+Uo*(n1.R*1.12*.58*float(1-s01(45.6,47.6,x)))[:,None,None]).reshape(-1,3)); q,g=motes(n,X); GR.setv(mo,(q[:,None]+V0[None]*(mr*g)[:,None,None]).reshape(-1,3))
# light
key=bpy.data.lights.new('PillKey','AREA'); key.size=1.1; key.color=(1.,.97,.88); ko=bpy.data.objects.new('PillKey',key); s.collection.objects.link(ko); ko.visible_camera=False; ko.rotation_mode='QUATERNION'; gr=bpy.data.collections.new('PillLit'); gr.objects.link(go); ko.light_linking.receiver_collection=gr
pp=C+M[:,:,0]*.9+M[:,:,1]*1.1-M[:,:,2]*.5; fcs(ko,'location',F,pp); fcs(ko,'rotation_quaternion',F,quats(lookat(nz(PC-pp),M[:,:,1]))); fc(key,'energy',-1,F,cv(t,[(45.4,6),(47,4),(48,0)]))
for i,(o_,e_) in enumerate(((-.6,1.),(1.4,1.))): l=bpy.data.lights.new(f'Glow{i}','POINT'); l.color=(.45,.85,1.); l.shadow_soft_size=.5; o=bpy.data.objects.new(f'Glow{i}',l); s.collection.objects.link(o); o.visible_camera=False; fcs(o,'location',F,K.at(sc+o_)); fc(l,'energy',-1,F,e_*cv(t,[(45.4,0),(46.2,2),(47.4,26),(49.6,20)]))
if __name__=='__main__': a=sys.argv[1:]; print('clear',s_w,cc[3]); render(s,a[0],a[1],a[2],frames(a[3:]),cb)
