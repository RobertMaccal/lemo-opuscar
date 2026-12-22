"""capcheck.py: at every frame, is any word on screen before it is spoken, and is more than one word yellow?"""
import comp,numpy as np
early=0;multi=0;seen={}
W=comp.WD; k=0; base=np.full((comp.H,comp.W,3),.25,np.float32)
for s,a,b,T in comp.C:
    L=comp.capwords(s.lstrip('#'),s[0]=='#'); y=1470 if s[:6]=='#Brick' else 1290
    for f in range(int(a*30)-2,int(np.ceil(b*30))+1):
        t=f/30
        if not a<=t<b: continue
        r=comp.captions(base.copy(),t)[y:y+260]; yel=0
        for j,(m,cx) in enumerate(L):
            q=m>.95; p=r[q]; on=(p.max(1)>.6).mean()>.5
            if on and t<T[j][0]-1e-6: early+=1
            if on: seen.setdefault((k,j),t-T[j][0]); yel+=(p[:,2]<.45).mean()>.5
        multi+=yel>1
    k+=1
d=np.array(list(seen.values())); print('words shown',len(d),'of',len(W),'| early:',early,'| frames with two yellow words:',multi,'| delay after he starts: median %.3f max %.3f s'%(np.median(d),d.max()))
