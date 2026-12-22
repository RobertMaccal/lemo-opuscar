"""voice.py <take.wav> <words.json from the transcription>: shorten long pauses, a touch faster, keep the word times -> audio/voice.wav, audio/words.json"""
import json,sys,re,numpy as np,soundfile as sf,subprocess
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-ac','1','-ar','48000','out/t0.wav'],check=True); x,sr=sf.read('out/t0.wav'); J=json.load(open(sys.argv[2])); W=[w for w in (J['words'] if isinstance(J,dict) else J) if w.get('type','word')=='word']
o=[];inb=False
for w in W:
    if w['text'].startswith('['): inb=True
    if not inb: o.append(w)
    if w['text'].endswith(']'): inb=False
hop=int(.01*sr); e=np.array([np.sqrt((x[i:i+hop]**2).mean()) for i in range(0,len(x)-hop,hop)]); q=e<np.percentile(e,95)*10**(-32/20)
keep=np.ones(len(x),bool); i=0; big={'left':.50,'night':.55,'dollars"':.55,'thought':.40,'day':.50,'home"':.70,'one"':.75,'nothing':.45,'everything':.60,'hand':.45,'it"':.35}; cl=lambda s:re.sub(r'[.,!?“”]','',s.lower().replace('”','"').replace('."','"').replace('!"','"'))
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        d=(j-i)*.01; prev=[w for w in o if w['start']<i*.01]; tx=prev[-1]['text'] if prev else ''
        g=(big.get(cl(tx),.26) if tx[-1:] in '.,!?"”' else .13) if prev else .03
        if d>g: a=int((i*.01+g*.6)*sr); b=int((j*.01-g*.4)*sr); keep[a:b]=False
        i=j
    else: i+=1
R=float(sys.argv[3]) if len(sys.argv)>3 else 1.05; cum=np.concatenate([[0],np.cumsum(keep)])/sr/R; y=x[keep]
sf.write('out/v0.wav',y,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','out/v0.wav','-af',f'atempo={R}','audio/voice.wav'],check=True)
m=lambda t:float(cum[min(int(t*sr),len(x))]); json.dump([dict(t=w['text'],a=round(m(w['start']),3),b=round(m(w['end']),3)) for w in o],open('audio/words.json','w'))
print(len(o),'words',round(len(y)/sr/R,2),'s'); print(' '.join(f"{w['t']}@{w['a']:.2f}" for w in json.load(open('audio/words.json'))))
