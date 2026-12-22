"""tighten take 2: shorten every pause, speed 6%, keep the word times -> audio/voice.wav, words.json"""
import json,numpy as np,soundfile as sf,subprocess,re
x,sr=sf.read('audio/take2.wav'); W=[w for w in json.load(open('audio/words2.json'))['words'] if w['type']=='word']
o=[];inb=False
for w in W:
    if w['text'].startswith('['): inb=True
    if not inb: o.append(w)
    if w['text'].endswith(']'): inb=False
hop=int(.01*sr); e=np.array([np.sqrt((x[i:i+hop]**2).mean()) for i in range(0,len(x)-hop,hop)]); q=e<10**(-40/20)
keep=np.ones(len(x),bool); i=0; big={'found.':.42,'bomb."':.42,'it.':.32,'dark.':.75,'this.':.42,'ransom.':.40,'sky.':.30,'in.':.30}
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        d=(j-i)*.01; prev=[w for w in o if w['start']<i*.01]; tx=prev[-1]['text'] if prev else ''
        g=big.get(tx,.20 if tx[-1:] in '.,"' else .12) if prev else .03
        if d>g: a=int((i*.01+g*.6)*sr); b=int((j*.01-g*.4)*sr); keep[a:b]=False
        i=j
    else: i+=1
R=1.06; cum=np.concatenate([[0],np.cumsum(keep)])/sr/R; y=x[keep]; f=int(.004*sr)
sf.write('out/v0.wav',y,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','out/v0.wav','-af',f'atempo={R}','audio/voice.wav'],check=True)
m=lambda t:float(cum[min(int(t*sr),len(x))]); json.dump([dict(t=w['text'],a=round(m(w['start']),3),b=round(m(w['end']),3)) for w in o],open('audio/words.json','w'))
print(len(y)/sr/R); print(' '.join(f"{w['t']}@{w['a']:.2f}" for w in json.load(open('audio/words.json'))))
