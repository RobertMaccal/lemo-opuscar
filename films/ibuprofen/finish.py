"""the scenes -> work/clean/NNNN.jpg (joined, graded, 1080x1920, no words); usage: finish.py grade a-b | film out.mp4"""
import numpy as np,subprocess,sys,os; from multiprocessing import Pool; from PIL import Image; from scipy.ndimage import map_coordinates,gaussian_filter
W,H,FPS=1080,1920,24; NF=2554; TOTAL=NF/FPS; HIT=30.6; XX,YY=None,None
# (folder, first, last frame used, frames of dissolve into the next)
CL=[('fa',1,516),('fb',505,1102),('fc',1091,1181),('fd1',1168,1224),('fd2',1213,1337),('fe',1327,1772),('fg',1756,1989),('fh',1978,2293),('fg',2282,2554)]
def ws(n):                                             # which clips, with what share, make film frame n
    a=[(i,c) for i,c in enumerate(CL) if c[1]<=n<=c[2]]
    if len(a)==1: return [(a[0][1][0],1.)]
    lo,hi=a[1][1][1],a[0][1][2]; k=(n-lo+1)/(hi-lo+2); k=k*k*(3-2*k); return [(a[0][1][0],1-k),(a[1][1][0],k)]
def load(d,n,size): return np.asarray(Image.open(f'{d}/{n:04d}.png').convert('RGB').resize(size,Image.LANCZOS),'f4')
def frame(n,size=(W,H)):
    q=ws(n); return load(q[0][0],n,size) if len(q)==1 else sum(load(d,n,size)*k for d,k in q)
def gains():                                           # passages where the lamp swings: even out the brightness from frame to frame
    from scipy.ndimage import gaussian_filter1d; G={}
    for a,b,sg in((488,650,2.5),(1238,1318,3.2),(1544,1762,3.6)):
        k=np.arange(a-8,b+9); k=np.array([n for n in k if all(os.path.exists(f'{d}/{n:04d}.png') for d,_ in ws(n))]); 
        if len(k)<20: continue
        m=np.array([frame(n,(54,96)).mean() for n in k]); g=gaussian_filter1d(m,sg,mode='nearest')/np.maximum(m,1); e=np.clip(np.minimum((k-a)/6,(b-k)/6),0,1); G.update({int(n):float(1+(np.clip(q,.55,1.8)-1)*w) for n,q,w in zip(k,g,e) if w>0})
    return G
GN=None
cv=lambda t,*p:float(np.interp(t,[x[0] for x in p],[x[1] for x in p]))
up=lambda q:np.stack([np.asarray(Image.fromarray(q[...,c]).resize((W,H),Image.BICUBIC)) for c in range(3)],-1)
def grade(im,n):
    t=(n-1)/FPS; u=t-HIT
    if -.03<=u<1.3:                                    # acid running over the lens
        yy,xx=np.mgrid[0:H,0:W].astype('f4'); a=26*np.exp(-max(u,0)*3.2); r=np.hypot(xx-W/2,yy-H/2); dx=a*np.sin(yy/75+u*17)+.7*a*np.sin(r/60-u*26)*(xx-W/2)/600; dy=a*np.cos(xx/90+u*14)+.7*a*np.sin(r/60-u*26)*(yy-H/2)/900
        im=np.stack([map_coordinates(im[...,c],[yy+dy*(1+.08*c),xx+dx*(1+.08*c)],order=1,mode='reflect') for c in range(3)],-1); s=5*np.exp(-max(u,0)*7)
        if s>.4: im=gaussian_filter(im,(s,s,0))
    global GN
    if GN is None: GN=gains()
    im=np.clip(im*GN.get(n,1.),0,255); g=cv(t,(0,1.06),(4.6,1.06),(6.0,1.26),(8.5,1.22),(16,1.16),(21,1.16),(27,1.12),(31,1.05),(45,1.05),(55,1.04),(65,1.08),(72,1.08),(74,1.0)); im=255*(im/255)**(1/g)
    b=cv(t,(0,.22),(6,.22),(8,.15),(45,.15),(47,.40),(56,.40),(66,.2),(71,.2),(73.2,.8),(74.2,.7),(76,.22),(82,.30),(97,.30),(99,.40),(103,.25)); q=np.maximum(im[::4,::4]-168,0); q=up(gaussian_filter(q,(5,5,0))*.9+gaussian_filter(q,(22,22,0))*1.1); im=255-(255-im)*(1-np.clip(b*q/255,0,1))
    yy,xx=np.mgrid[0:H:8,0:W:8].astype('f4'); v=np.asarray(Image.fromarray(1-.20*np.clip((np.hypot((xx-W/2)/W*1.15,(yy-H/2)/H*1.05)-.38)/.42,0,1)**1.6).resize((W,H),Image.BICUBIC))[...,None]; im=im*(1+(v-1)*cv(t,(73,1),(73.4,0),(74.6,0),(75.4,1)))
    im=np.clip((im-118)*1.07+118-2,0,255); l=im@np.array([.2126,.7152,.0722],'f4'); im=l[...,None]+(im-l[...,None])*.97
    w=cv(t,(73.0,0),(73.42,1),(73.78,1),(74.8,0)); w2=(w*w*(3-2*w))**1.9; im=255-(255-np.clip(im*(1+1.4*w*w),0,255))*(1-w2*np.array([1,.99,.965],'f4')); return np.clip(im*cv(t,(105.4,1),(106.25,0)),0,255)
def one(n):
    o=f'work/clean/{n:04d}.jpg'
    if os.path.exists(o): return
    Image.fromarray((grade(frame(n),n)+.5).clip(0,255).astype('u1')).save(o+'.tmp','JPEG',quality=96,subsampling=0); os.replace(o+'.tmp',o)
def cap(n): import cap as C; return C.draw(np.asarray(Image.open(f'work/clean/{n:04d}.jpg'),'f4').copy(),(n-1)/FPS).clip(0,255).astype('u1').tobytes()
def film(out,a=1,b=NF,mix='work/mix_full.wav'):
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-ss',str((a-1)/FPS),'-i',mix,'-filter_complex','[0:v]unsharp=5:5:0.40:5:5:0,noise=alls=3:allf=t,format=yuv420p[v];[1:a]aresample=48000[a]','-map','[v]','-map','[a]','-t',str((b-a+1)/FPS),'-c:v','libx264','-preset','medium','-crf','19.5','-maxrate','6.9M','-bufsize','14M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for q in P.imap(cap,range(a,b+1),4): ff.stdin.write(q)
    ff.stdin.close(); assert ff.wait()==0
if __name__=='__main__':
    os.makedirs('work/clean',exist_ok=True)
    if sys.argv[1]=='grade':
        a,b=map(int,sys.argv[2].split('-'))
        with Pool(int(sys.argv[3]) if len(sys.argv)>3 else 4) as P: list(P.imap_unordered(one,range(a,b+1),4))
    else: film(sys.argv[2],*(map(int,sys.argv[3].split('-')) if len(sys.argv)>3 else ()))
