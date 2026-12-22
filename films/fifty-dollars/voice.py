"""voice.py <take.mp3> <words.json from align.py>: natural speed, longer silences only at the emotional beats -> audio/voice.wav, audio/words.json"""
import json,sys,re,numpy as np,soundfile as sf,subprocess
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-ac','1','-ar','48000','out/t0.wav'],check=True); x,sr=sf.read('out/t0.wav'); W=json.load(open(sys.argv[2]))
HOLD=[('left. first',.10),('night. he',.35),('thought. so',.35),('day. that',.45),('it." "no!',.10),('home." and',.55),('close. "now',.15),('one." last',.65),('everything. so',.35)]   # seconds added after "word nextword"
n=lambda s:re.sub(r'[^a-z]','',s.lower()); key=[n(w['text']) for w in W]; add={}
for k,s in HOLD:
    a,b=map(n,k.split()); I=[i for i in range(len(W)-1) if key[i]==a and key[i+1]==b]; I=[i for i in I if W[i]['text'][-1:] in '."”']; assert len(I)==1,(k,I); add[I[0]]=s
e=lambda i:(x[i:i+480]**2).mean(); out=[];p=0;shift=[];S=0
for i,w in enumerate(W):
    shift.append(S)
    if i in add:
        a,b=int(w['end']*sr),int(W[i+1]['start']*sr); a=max(a-int(.05*sr),0); b=b+int(.02*sr); c=min(range(a,b-480,240),key=e)+240   # cut where the gap is quietest
        f=np.linspace(1,0,96); y=x[p:c].copy(); y[-96:]*=f; out+=[y,np.zeros(int(add[i]*sr))]; x[c:c+96]*=f[::-1]; p=c; S+=add[i]
out.append(x[p:]); y=np.concatenate(out); end=W[-1]['end']+S; y=y[:int((end+.6)*sr)]
sf.write('audio/voice.wav',y,sr); json.dump([dict(t=w['text'],a=round(w['start']+s,3),b=round(w['end']+s,3)) for w,s in zip(W,shift)],open('audio/words.json','w')); print(len(W),'words, ends',round(end,2))
