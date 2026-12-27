"""The tablet (cm): 1.65 x .82 x .56 film-coated oval, 'IBU 400' pressed into one face, a score line on the other. pill() -> mesh object; material Coat (dry) with a 'wet' value."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
L,W,H=.825,.41,.28; FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../core/fonts')
def n3(p,f,seed=0):
    r=np.random.default_rng(seed); o=0
    for k in range(7): a=r.normal(size=3); a/=np.linalg.norm(a); o=o+np.sin(p@a*f*r.uniform(.7,1.5)*2.2+r.uniform(0,6.28))
    return o/2.4
def stamp(txt,w=1650,h=820,size=300):
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); f=None
    for c in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(c): f=ImageFont.truetype(c,size); break
    d.text((w/2,h/2),txt,255,font=f,anchor='mm'); return np.asarray(im.filter(ImageFilter.GaussianBlur(9)),'f4')/255
def shape(nr=230,na=520):
    """polar grid on both faces + rounded band; returns verts, faces, face id"""
    th=np.arange(na)*2*np.pi/na; ex=2.35; c,s=np.cos(th),np.sin(th); R=(np.abs(c)**ex+np.abs(s)**ex)**(-1/ex); u=1-(1-np.linspace(0,1,nr))**1.35
    V=[]; T1=stamp('IBU 400'); 
    for sg in(1,-1):
        x=L*np.outer(u,R*c); y=W*np.outer(u,R*s); dome=.13*(1-u**2.4)[:,None]*np.ones_like(x); bev=-.030*np.clip((u-.93)/.07,0,1)[:,None]**2; z=H-.13+dome+bev
        if sg>0:
            px=np.clip((x/L*.5+.5)*(T1.shape[1]-1),0,T1.shape[1]-1).astype(int); py=np.clip((.5-y/W*.5)*(T1.shape[0]-1),0,T1.shape[0]-1).astype(int); z=z-.030*T1[py,px]
        else: z=z-.045*np.exp(-(x/.030)**2)*np.clip((1-u)[:,None]*9,0,1)
        V.append(np.stack([x,y if sg>0 else -y,sg*z],-1))
    # band: sweep from top rim to bottom rim, slightly bulged
    top=V[0][-1]; nb=26; q=np.linspace(0,1,nb)[1:-1]; z0=top[0,2]
    band=np.stack([np.stack([top[:,0]*(1+.018*np.sin(np.pi*k)**.6),top[:,1]*(1+.036*np.sin(np.pi*k)**.6),np.full(na,z0*(1-2*k))],-1) for k in q])
    vb=V[1].copy(); vb[...,1]*=-1                    # same angular order as the top
    G=np.concatenate([V[0],band,vb[::-1]]); n=len(G); i=np.arange(n*na).reshape(n,na); a=i[:-1]; b=i[1:]; F=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4)
    P=G.reshape(-1,3); P=P*(1+.0012*n3(P,16)[:,None]+.0010*n3(P,38,3)[:,None]); return P,F
def pill(bpy,name='Pill'):
    P,F=shape(); m=bpy.data.meshes.new(name); m.from_pydata(P.tolist(),[],F.tolist()); m.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); m.materials.append(coat(bpy)); o.rotation_mode='QUATERNION'; o.cycles.use_motion_blur=True; return o
def coat(bpy):
    m=bpy.data.materials.new('Coat'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; K=t.links.new
    tc=N('ShaderNodeTexCoord').outputs['Object']; w=N('ShaderNodeValue'); w.name='wet'; w.outputs[0].default_value=0.
    def noise(s,d): q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=d; K(tc,q.inputs['Vector']); return q.outputs[0]
    def M(op,a,b):
        q=N('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b)):
            if hasattr(v,'links'): K(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    p=N('ShaderNodeBsdfPrincipled'); p.subsurface_method='BURLEY'; I=p.inputs; mx=N('ShaderNodeMix'); mx.data_type='RGBA'; K(noise(9,3),mx.inputs[0]); mx.inputs[6].default_value=(.80,.775,.725,1); mx.inputs[7].default_value=(.86,.845,.81,1); K(mx.outputs[2],I['Base Color'])
    b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.006; K(M('ADD',noise(42,2),M('MULTIPLY',noise(150,1),.35)),b.inputs['Height']); K(b.outputs[0],I['Normal'])
    K(M('SUBTRACT',M('ADD',.34,M('MULTIPLY',noise(20,2),.12)),M('MULTIPLY',w.outputs[0],.22)),I['Roughness']); I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(.06,.05,.04); I['Subsurface Scale'].default_value=1.; I['IOR'].default_value=1.48
    K(M('ADD',.25,M('MULTIPLY',w.outputs[0],.75)),I['Coat Weight']); I['Coat Roughness'].default_value=.06; b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.02; K(noise(6,1),b2.inputs['Height']); K(b2.outputs[0],I['Coat Normal'])
    o=N('ShaderNodeOutputMaterial'); K(p.outputs[0],o.inputs[0]); return m
if __name__=='__main__':
    import bpy,math; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; o=pill(bpy); q=pill(bpy,'P2'); q.location=(.2,-1.0,.05); q.rotation_mode='XYZ'; q.rotation_euler=(2.6,.2,.4)
    c=bpy.data.objects.new('C',bpy.data.cameras.new('C')); s.collection.objects.link(c); s.camera=c; c.location=(.4,-2.6,3.2); c.rotation_euler=(Vector((0,-.3,0))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=50
    for loc,e,sz in(((3,2,3),60,1.),((-3,-1,2),14,.3)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; a=bpy.data.objects.new('l',l); a.location=loc; a.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(a)
    s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.render.resolution_x=900; s.render.resolution_y=700; s.render.filepath=os.path.abspath('work/pill.png'); s.view_settings.look='AgX - High Contrast'; bpy.ops.render.render(write_still=True)
