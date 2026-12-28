"""cut the take into lines, lay them on the film clock, word times with real onsets -> work/voice.wav, work/words.json"""
import json,subprocess,numpy as np,soundfile as sf; from scipy.signal import butter,sosfiltfilt
SR=44100; TOTAL=106.4; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/take2.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
SEG=[('A',0,6.95,0.10),('B',7.12,12.24,7.7),('C',12.46,20.02,13.6),('D',20.15,26.2,21.5),('E1',27.22,28.12,29.0),('E2',28.13,32.55,31.1),('F',32.80,39.38,35.9),('G',39.78,44.55,42.9),('H',44.80,50.25,48.4),('I',51.10,60.92,55.2),('J',60.96,65.15,65.9),('K',65.80,71.95,74.2),('L',72.18,82.65,82.4),('M',82.86,86.05,93.6),('N',86.24,88.72,98.0),('O',88.84,91.25,101.2)]
W=json.load(open('audio/w2.json')); w=[]
for x in W:
    if x[0].startswith('-') and w: w[-1]=[w[-1][0]+x[0],w[-1][1],x[2]]
    else: w.append(list(x))
W=[['this' if x[0]=='THIS' else x[0],x[1],x[2]] for x in w]; h=int(.005*SR); hp=sosfiltfilt(butter(2,80,'high',fs=SR,output='sos'),a); e=np.sqrt(np.convolve(hp**2,np.ones(int(.012*SR))/int(.012*SR),'same'))[::h]; db=20*np.log10(e+1e-6); thr=np.percentile(db,95)-27; T=np.arange(len(db))*.005
out=np.zeros(int(TOTAL*SR)); words=[]  # the voice as delivered: cut, faded at the edges, placed; never EQ'd, compressed or stretched (hp is only for finding onsets)
for n,s,f,at in SEG:
    x=a[int(s*SR):int(f*SR)].copy(); k=int(.012*SR); x[:k]*=np.linspace(0,1,k); x[-k*3:]*=np.linspace(1,0,k*3); i=int(at*SR); out[i:i+len(x)]+=x
    for j,q in enumerate(W):
        if s-.12<=q[1]<f-.05 and not any(z[3]==j for z in words):
            on=max(q[1],s); gap=on-(W[j-1][2] if j else -1); m=(T>=on-.06)&(T<on+.35); 
            if gap>.10 or j==0 or on<=s+.02:
                m2=np.flatnonzero(m&(db>thr)); on=max(on,T[m2[0]]) if len(m2) else on
            words.append([q[0],round(on-s+at+.015,3),round(min(q[2],f)-s+at,3),j])
assert len(words)==len(W),(len(words),len(W),[q for j,q in enumerate(W) if j not in [z[3] for z in words]])
# a fader, nothing else: one constant volume per phrase, moved only inside the pauses
ph=[[words[0]]]
for p,q in zip(words,words[1:]): (ph.append([q]) if q[1]-p[2]>.10 else ph[-1].append(q))
X=[];Y=[]; B=[(p[0][1]-.06 if u==0 else max(p[0][1]-.26,ph[u-1][-1][2]+.05),p[-1][2]+.03) for u,p in enumerate(ph)]
for u,(s,f) in enumerate(B):
    nx=B[u+1][0] if u+1<len(B) else TOTAL; x=np.abs(out[int((s-.05)*SR):int(max(f,nx-.02)*SR)]); r=20*np.log10(np.sqrt((x[x>.02]**2).mean())); G=min(.8*(-14.2-r)+.2*7,-1.0-20*np.log10(x.max())); X+=[s,max(f,s+.01)]; Y+=[G,G]
X=np.maximum.accumulate(np.array(X)); out*=10**(np.interp(np.arange(len(out))/SR,X,Y)/20); print('fader dB',np.round(Y[::2],1).tolist(),'peak',round(float(np.abs(out).max()),2)); out/=np.abs(out).max()/.9; sf.write('work/voice.wav',out,SR); json.dump([z[:3] for z in words],open('work/words.json','w')); print(len(words),'words'); prev=0
for x in words: 
    if x[1]-prev>.25: print(f'\n[{x[1]:.2f}]',end=' ')
    print(x[0],end=' '); prev=x[2]
