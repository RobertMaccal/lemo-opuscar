"""frames + mix -> gut-journey.mp4: same size for every frame, lens ripple at the plunge, grade, grain, cut to black on the last hit."""
import numpy as np,subprocess,glob
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
W,H,FPS=1080,1920,24; HIT=22.02; END=32.3; TOTAL=33.4
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i','work/mix.wav','-filter_complex',
 '[0:v]unsharp=5:5:0.45:5:5:0,eq=contrast=1.08:saturation=0.94,noise=alls=3:allf=t,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.2:LRA=14,volume=-1.4dB,aresample=48000[a]','-map','[v]','-map','[a]',
 '-t',str(TOTAL),'-c:v','libx264','-preset','slow','-crf','19','-maxrate','13M','-bufsize','30M','-c:a','aac','-b:a','256k','-movflags','+faststart','gut-journey.mp4'],stdin=subprocess.PIPE)
from scipy.ndimage import gaussian_filter1d
m=np.array([np.asarray(Image.open(f'frames/{k+1:04d}.png').convert('L').resize((54,96))).mean() for k in range(780)]); gain=np.clip(gaussian_filter1d(m,3.,mode='nearest')/m,.85,1.4); gain[522:542]=1; gain[:154]=1   # even out lamp flicker
yy,xx=np.mgrid[0:H,0:W].astype('f4')
for i in range(int(TOTAL*FPS)):
    t=i/FPS
    if t>=END+.02: im=np.zeros((H,W,3),'u1')
    else:
        im=np.asarray(Image.open(f'frames/{i+1:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS)); u=t-HIT; im=np.clip(im*gain[i],0,255).astype('u1')
        if -.03<=u<1.3:                            # water running over the lens
            a=26*np.exp(-max(u,0)*3.2); r=np.hypot(xx-W/2,(yy-H/2)); dx=a*np.sin(yy/75+u*17)+.7*a*np.sin(r/60-u*26)*(xx-W/2)/600; dy=a*np.cos(xx/90+u*14)+.7*a*np.sin(r/60-u*26)*(yy-H/2)/900
            im=np.stack([map_coordinates(im[...,c],[yy+dy*(1+.08*c),xx+dx*(1+.08*c)],order=1,mode='reflect') for c in range(3)],-1); s=5*np.exp(-max(u,0)*7)
            if s>.4: im=gaussian_filter(im.astype('f4'),(s,s,0)).astype('u1')
    g=np.interp(t,[16.6,18.4],[1.28,1.05]); im=(255*(np.arange(256)/255)**(1/g)+.5).astype('u1')[im]          # the mouth is dark and needs lifting; the stomach should stay deep
    ff.stdin.write(im.tobytes())
ff.stdin.close(); assert ff.wait()==0
subprocess.run(['ffmpeg','-v','error','-y','-ss','19.4','-i','gut-journey.mp4','-frames:v','1','-q:v','2','poster.jpg'],check=True)
