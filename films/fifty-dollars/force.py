"""force.py <take.mp3> <words.json> <out.json>: forced alignment of the script to the sound (wav2vec2 CTC, 20 ms steps), starts snapped to where the voice really begins"""
import sys,json,re,subprocess,numpy as np,soundfile as sf,onnxruntime as ort
W=json.load(open(sys.argv[2])); V=json.load(open('out/w2v/vocab.json')); subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-ac','1','-ar','16000','out/f.wav'],check=True); x,sr=sf.read('out/f.wav',dtype='float32')
h_=160; e_=np.array([np.sqrt((x[i:i+h_*2]**2).mean()) for i in range(0,len(x)-h_*2,h_)]); q_=e_<np.percentile(e_,95)*10**(-32/20); cuts=[0];i=0
while i<len(q_):
    if q_[i]:
        j=i
        while j<len(q_) and q_[j]: j+=1
        if j-i>=22 and (i+j)/2*h_-cuts[-1]>1.2*sr: cuts.append(int((i+j)/2)*h_)
        i=j
    else: i+=1
cuts.append(len(x)); s=ort.InferenceSession('out/w2v/model.onnx'); LL=[];TT=[]
for a_,b_ in zip(cuts,cuts[1:]):   # sentence by sentence: the letters come out clean
    y=x[a_:b_]; y=(y-y.mean())/y.std(); l=s.run(None,{s.get_inputs()[0].name:y[None]})[0][0]; l=l-np.log(np.exp(l).sum(1,keepdims=True)); LL.append(l); TT+=list((a_+np.arange(len(l))*(b_-a_)/len(l))/sr)
L=np.vstack(LL); T=len(L); TT.append(len(x)/sr)
tok=[];own=[]
for i,w in enumerate(W):
    for c in re.sub(r"[^A-Z']",'',w['text'].upper().replace('’',"'")): tok.append(V[c]); own.append(i)
    tok.append(V['|']); own.append(-1)
S=[0]; 
for t in tok: S+=[t,0]
own2=[-1]
for o in own: own2+=[o,-1]
N=len(S); D=np.full((T,N),-1e9,np.float32); B=np.zeros((T,N),np.int8); E=L[:,S]; D[0,0]=E[0,0]; D[0,1]=E[0,1]; sa=np.array(S); skip=np.zeros(N,bool); skip[3::2]=sa[3::2]!=sa[1:-2:2]
for t in range(1,T):
    a=D[t-1]; b=np.r_[-1e9,a[:-1]]; c=np.where(skip,np.r_[-1e9,-1e9,a[:-2]],-1e9); M=np.stack([a,b,c]); k=M.argmax(0); D[t]=M[k,np.arange(N)]+E[t]; B[t]=k
j=N-1 if D[-1,-1]>D[-1,-2] else N-2; P=[]
for t in range(T-1,-1,-1): P.append(j); j-=int(B[t,j])
P=P[::-1]; st={};en={}; conf={}
for t,j in enumerate(P):
    o=own2[j]
    if o>=0: st.setdefault(o,TT[t]); en[o]=TT[t+1]; conf.setdefault(o,[]).append(float(E[t,j]))
h=80; e=np.array([np.sqrt((x[i:i+h*3]**2).mean()) for i in range(0,len(x)-h*3,h)]); th=np.percentile(e,95)*10**(-30/20); v=e>th; f=sr/h; R=[]
for i,w in enumerate(W):
    a,b=st[i],en[i]; k=int(a*f); p=int((en[i-1] if i else 0)*f)
    m=k
    while m>max(p,k-int(.16*f)) and v[m-1]: m-=1      # voice already sounding before the first letter was recognised
    if m>max(p,k-int(.16*f)): a=m/f                    # a real onset after silence
    else: a=max(a-.03,p/f)
    R.append([a,b])
out=[dict(text=w['text'],start=round(a,3),end=round(max(b,a+.06),3)) for w,(a,b) in zip(W,R)]; json.dump(out,open(sys.argv[3],'w'))
print('weakest words',sorted((round(np.mean(conf[i]),1),W[i]['text'],round(st[i],2)) for i in conf)[:6])
on=[k/f for k in range(20,len(v)) if v[k] and not v[k-20:k].any()]   # starts after 0.1 s of silence
near=lambda A:np.array([min(abs(o-a) for a in A) for o in on]); 
for n_,A in (('forced',[r[0] for r in R]),('whisper',[w['start'] for w in W])): q=near(A); print(n_,len(on),'onsets: median error',round(float(np.median(q)),3),'90%',round(float(np.percentile(q,90)),3),'max',round(float(q.max()),2))
