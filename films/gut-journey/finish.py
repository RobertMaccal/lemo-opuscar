"""the new mouth (frames0, 72 frames of lead-in) + frames + mix -> gut-journey.mp4: joins the two interior scenes and the finale, evens lamp flicker, lens ripple, grade, bloom, grain."""
import numpy as np,subprocess,sys; from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter,gaussian_filter1d
W,H,FPS=1080,1920,24; HIT=22.02; TOTAL=90.6; PRE=72; NF=2088+PRE; J0,J1=712,728; M0,M1=304,322            # J0-J1: old and new duodenum overlap (old numbering); M0-M1: new mouth into the gulp
def src(n): return f'frames/{n:04d}.png' if n<J0 else f'frames2/{n:04d}.png'
def load(p,size): return Image.open(p).convert('RGB').resize(size,Image.LANCZOS)
def frame(n,size=(W,H)):
    if n<=M1:
        a=np.asarray(load(f'frames0/{n:04d}.png',size),'f4')
        if n>=M0: k=(n-M0+1)/(M1-M0+2); k=k*k*(3-2*k); a=a*(1-k)+old(n-PRE,size)*k
        return a
    return old(n-PRE,size)
def old(n,size=(W,H)):
    a=np.asarray(load(src(n),size),'f4')
    if J0<=n<J1: k=(n-J0+1)/(J1-J0+1); a=a*k+np.asarray(load(f'frames/{n:04d}.png',size),'f4')*(1-k)
    return a
def mean(n): return frame(n,(54,96)).mean()
def work(q):
    i,gain=q; t=i/FPS; n=i+1
    if n>NF: return np.zeros((H,W,3),'u1').tobytes()
    im=frame(n)*gain; t-=PRE/FPS; u=t-HIT
    if -.03<=u<1.3:                                # water running over the lens
        yy,xx=np.mgrid[0:H,0:W].astype('f4'); a=26*np.exp(-max(u,0)*3.2); r=np.hypot(xx-W/2,(yy-H/2)); dx=a*np.sin(yy/75+u*17)+.7*a*np.sin(r/60-u*26)*(xx-W/2)/600; dy=a*np.cos(xx/90+u*14)+.7*a*np.sin(r/60-u*26)*(yy-H/2)/900
        im=np.stack([map_coordinates(im[...,c],[yy+dy*(1+.08*c),xx+dx*(1+.08*c)],order=1,mode='reflect') for c in range(3)],-1); s=5*np.exp(-max(u,0)*7)
        if s>.4: im=gaussian_filter(im,(s,s,0))
    im=np.clip(im,0,255); g=np.interp(t,[4.5,8.8,16.6,18.4,30,34,72.6,73],[1.10,1.28,1.28,1.05,1.05,1.12,1.12,1.0]); im=255*(im/255)**(1/g)
    b=np.interp(t,[70.8,72.4,73,75,79,80],[0,.8,.8,.10,.10,.55])
    if b>0:                                        # bloom
        q=np.maximum(im[::4,::4]-168,0); q=gaussian_filter(q,(5,5,0))*.9+gaussian_filter(q,(22,22,0))*1.1; q=np.stack([np.asarray(Image.fromarray(q[...,c]).resize((W,H),Image.BICUBIC)) for c in range(3)],-1); im=255-(255-im)*(1-np.clip(b*q/255,0,1))
    w=np.interp(t,[72.35,72.8,73.05,74.5],[0,1,1,0])**1.4; im=im*(1-w)+np.array([255,252,246.])*w; im=im*np.interp(t,[86.0,87.0],[1,0])
    return np.clip(im,0,255).astype('u1').tobytes()
if __name__=='__main__':
    out,a,b=(sys.argv[1:]+['gut-journey.mp4','0',str(TOTAL)])[:3] if len(sys.argv)>3 else ('gut-journey.mp4','0',str(TOTAL)); a,b=float(a),float(b); I=range(int(a*FPS),int(b*FPS))
    with Pool(4) as P:
        k=np.arange(max(1,I[0]-12),min(NF,I[-1]+13)+1); m=np.array(P.map(mean,k.tolist(),32)); gn=np.clip(gaussian_filter1d(m,3.,mode='nearest')/np.maximum(m,1),.85,1.4); o=k-PRE; gn[(k<M0)|((o>522)&(o<=542))|(o>1690)]=1; G=dict(zip(k.tolist(),gn))
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-ss',str(a),'-i','work/mix_full.wav','-filter_complex','[0:v]unsharp=5:5:0.45:5:5:0,eq=contrast=1.08:saturation=0.94,noise=alls=3:allf=t,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.2:LRA=14,volume=-0.4dB,aresample=48000[a]','-map','[v]','-map','[a]','-t',str(b-a),'-c:v','libx264','-preset','medium','-crf','19','-maxrate','8.2M','-bufsize','18M','-c:a','aac','-b:a','256k','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for q in P.imap(work,[(i,G.get(i+1,1.)) for i in I],2): ff.stdin.write(q)
    ff.stdin.close(); assert ff.wait()==0
    if out=='gut-journey.mp4': subprocess.run(['ffmpeg','-v','error','-y','-ss','88.3','-i',out,'-frames:v','1','-q:v','2','poster.jpg'],check=True)
