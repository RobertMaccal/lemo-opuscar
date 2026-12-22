"""Master out/mix.wav to -14 LUFS with an oversampled look-ahead limiter (-1.8 dBTP), then mux. (ffmpeg 6 loudnorm cuts the tail.)"""
import os,re,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
H=os.path.dirname(os.path.abspath(__file__));o=os.path.join(H,'out');x,sr=sf.read(o+'/mix.wav')
def lufs(p):
    s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+)',s)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',s)[-1])
C=10**(-1.8/20);g=1.
for _ in range(4):
    y=x*g;up=np.abs(resample_poly(y,4,1,axis=0)).max(1)[:len(y)*4].reshape(-1,4).max(1)
    r=np.minimum(1,C/np.maximum(up,1e-9));w=int(.004*sr);r=uniform_filter1d(minimum_filter1d(r,2*w+1),w)
    y=y*r[:,None];sf.write(o+'/master.wav',y,sr,subtype='PCM_24');I,P=lufs(o+'/master.wav');g*=10**((-14-I)/20)
subprocess.check_call(['ffmpeg','-v','error','-y','-i',o+'/video.mp4','-i',o+'/master.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',H+'/titanium.mp4'])
print('film: %.1f LUFS, true peak %.1f dB'%lufs(H+'/titanium.mp4'))
