"""audio/score.mp3 (ElevenLabs, 97 BPM) cut on the beat so its hits land on the picture -> work/score.wav. Never stretched: only moved, joined, and one passage repeated where the film is longer"""
import subprocess,numpy as np,soundfile as sf; from scipy.signal import fftconvolve
SR=44100; D=106.4; T=.61865; Z=54.44                                  # beat length, one downbeat of the take
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/score.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).astype(float)
b=lambda n:Z+n*T                                                      # beat n of the take, counted from there
# (film time, time in the take, crossfade): the hits  throw 6.95 | flap 16.85 | plunge 30.6 | dissolves 45.45 | liver 55.35 | out 73.9 | glass 76.0 | enzyme 88.35
H=30.6; L=H+24*T; X=L+16*T; E=88.35
CUT=[(0.,b(-64)-6.95,.01),(6.95+16*T+4*T,b(-53),.05),(28.95,b(-32)-(H-28.95),.5),(H+12*T,b(-28),.05),(X+20*T,b(22),.05),(X+30*T+.35,b(36)-(E-20*T-X-30*T-.35),.25),(E-12*T,b(40),.05)]
out=np.zeros((int(D*SR),2)); m=a.mean(1); pend=0
for i,(f,s,x) in enumerate(CUT):
    end=CUT[i+1][0]+CUT[i+1][2] if i+1<len(CUT) else D; k=0; pre=.02 if i and x<.1 else 0
    if i and x<.1:                                                    # line the waveforms up to the sample at each join
        w=int(.30*SR); p=out[int((f-.02)*SR)-w:int((f-.02)*SR)].mean(1); r=int(.012*SR); j=int((s-.02)*SR)-w
        # compare with what the last piece would have played next
        ref=m[int((ps+(f-pf)-.02)*SR):int((ps+(f-pf)-.02)*SR)+w]; c=[np.dot(ref,m[j+w+q:j+w+q+w])/np.linalg.norm(m[j+w+q:j+w+q+w])/np.linalg.norm(ref) for q in range(-r,r+1,4)]; k=(int(np.argmax(c))*4-r)/SR; print('join at %.2f  match %.2f  shift %+.1f ms'%(f,max(c),k*1000))
    f0=f-pre; i0=int(f0*SR); n=min(int((end-f0)*SR),len(out)-i0); j=int((s+k-pre)*SR); y=a[max(j,0):j+n].copy(); 
    if j<0: y=np.r_[np.zeros((-j,2)),y]
    y=np.r_[y,np.zeros((max(0,n-len(y)),2))][:n]; q=max(1,int(x*SR)); u=np.sin(np.linspace(0,np.pi/2,q))[:,None]
    y[:q]*=u
    if i: out[i0:i0+q]*=np.sqrt(1-u**2); out[i0+q:]=0
    out[i0:i0+n]+=y; pf,ps=f,s+k
sf.write('work/score.wav',out,SR); print('hits on film: plunge %.2f dissolves %.2f liver %.2f out %.2f glass %.2f enzyme %.2f'%(H,L,X,X+30*T,E-20*T,E))
