"""align.py <take.mp3> <out.json>: whisper word times laid onto the written script, so the captions keep the script's words"""
import sys,json,re,difflib; from faster_whisper import WhisperModel
P=[w['t'] for w in json.load(open('audio/words_script.json'))]; n=lambda s:re.sub(r"[^a-z0-9']",'',s.lower())
S,_=WhisperModel('small.en',compute_type='int8',cpu_threads=2).transcribe(sys.argv[1],word_timestamps=True,beam_size=5); W=[w for s in S for w in s.words]
num={'$500':['five','hundred','dollars'],'$450':['four','hundred','and','fifty','dollars'],'$50':['fifty','dollars'],'500':['five','hundred'],'450':['four','hundred','and','fifty'],'50':['fifty']}
A=[]
for w in W:
    k=w.word.strip(); b=re.sub(r'[^$0-9]','',k); L=num.get(b) or [n(k)]; d=(w.end-w.start)/len(L)
    for i,x in enumerate(L):
        if x: A.append([x,w.start+i*d,w.end-(len(L)-1-i)*d])
a=[n(x) for x in P]; b=[x[0] for x in A]; T=[None]*len(P); miss=[]
for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,False).get_opcodes():
    if op=='equal':
        for k in range(i2-i1): T[i1+k]=A[j1+k][1:]
    else: miss.append((op,a[i1:i2],b[j1:j2],round(A[min(j1,len(A)-1)][1],2)))
for i in range(len(T)):
    if T[i] is None:
        j=i
        while j<len(T) and T[j] is None: j+=1
        lo=T[i-1][1] if i else 0; hi=T[j][0] if j<len(T) else lo+.4*(j-i)
        for k in range(i,j): T[k]=[lo+(hi-lo)*(k-i)/(j-i),lo+(hi-lo)*(k-i+1)/(j-i)]
json.dump([dict(text=p,start=round(t[0],3),end=round(t[1],3)) for p,t in zip(P,T)],open(sys.argv[2],'w')); print(sys.argv[1],len(P),'words; differs from script:',miss)
