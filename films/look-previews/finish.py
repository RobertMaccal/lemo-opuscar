"""glow, soft vignette, paper/film grain; pencil contours for look B -> previews/*.jpg"""
import sys,os,cv2,numpy as np; from PIL import Image
os.makedirs('previews',exist_ok=True); rg=np.random.default_rng(1)
def bl(a,s):
    r=cv2.GaussianBlur(a.astype(np.float32),(0,0),s); return r if r.ndim==3 else r[...,None]
def load(p): return np.asarray(Image.open(p).convert('RGB').resize((1080,1920),Image.LANCZOS),np.float32)/255
N=dict(A='A_painted-night',B='B_ink-and-paper',C='C_dusk-duotone')
for k in 'ABC':
    for s in ('port','wide'):
        x=load(f'out/r_{k}_{s}.png')
        if k!='B': g=np.clip(x-.62,0,1); x=1-(1-x)*(1-np.clip(.55*bl(g,14)+.75*bl(g,55),0,1))
        else:
            n=bl(load(f'out/n_B_{s}.png'),1.0)
            e=np.sqrt(sum((np.gradient(n[...,i],axis=a))**2 for i in range(3) for a in (0,1))); e=np.clip((e-.028)*16,0,1)
            w=bl(rg.standard_normal((1920,1080,1))*6,3)[...,0]; e=e*np.clip(.75+.5*w,.25,1)*.62; x=x*(1-e[...,None])+np.array([.12,.12,.14])*e[...,None]
        Y,X=np.mgrid[-1:1:1920j,-1:1:1080j]; x=x*(1-(.10 if k=='B' else .24)*np.clip(X**2*.5+Y**2*.7,0,1.2)[...,None])
        x=x+bl(rg.standard_normal((1920,1080,1)),.7)*(.022 if k=='B' else .026)
        Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(f'previews/{N[k]}_{dict(port="1-close",wide="2-wide")[s]}.jpg',quality=93)
