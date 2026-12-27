"""word-by-word captions: a word is drawn only from the moment it is spoken, yellow while it is said, then white"""
import json,functools,numpy as np; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter
W,FPS,Y,HH=1080,24,1300,260; FN='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'; SZ=80; F1=ImageFont.truetype(FN,SZ); WD=json.load(open('work/words.json')); MAXW=890
def PEN(s,c): return 230*sum(s[b-1].lower() in("the","a","an","and","of","to","so","in","that","have","but","down") for b in c)+230*sum(s[b].lower() in("it",) and s[b-1].lower() in("makes","carries") for b in c)
def lines():
    ph=[[]]
    for i,w in enumerate(WD):
        ph[-1].append(w)
        if w[0][-1] in '.,!?' or (i+1<len(WD) and WD[i+1][1]-w[2]>.45): ph.append([])
    L=[]
    for p in ph:
        if not p: continue
        s=[x[0] for x in p]; n=max(1,int(np.ceil(F1.getlength(' '.join(s))/MAXW))); best=None
        while best is None:                                    # the split with the most even lines that all fit
            from itertools import combinations
            for c in combinations(range(1,len(p)),n-1):
                q=[0,*c,len(p)]; ws=[F1.getlength(' '.join(s[a:b])) for a,b in zip(q,q[1:])]
                if max(ws)<=MAXW and (best is None or max(ws)-min(ws)+PEN(s,c)<best[0]): best=(max(ws)-min(ws)+PEN(s,c),q)
            n+=1
        L+=[p[a:b] for a,b in zip(best[1],best[1][1:])]
    # a very short phrase joins its neighbour if they fit and are said together
    out=[]
    for l in L:
        if out and len(l)+len(out[-1])<=5 and (len(l)==1 or len(out[-1])==1) and l[0][1]-out[-1][-1][2]<.35 and out[-1][-1][0][-1]==',' and F1.getlength(' '.join(x[0] for x in out[-1]+l))<=MAXW: out[-1]=out[-1]+l
        else: out.append(l)
    C=[[tuple(x[0] for x in l),l[0][1],l[-1][2]+.40,[(x[1],x[2]) for x in l]] for l in out]
    for a,b in zip(C,C[1:]): a[2]=min(a[2],b[1]) if b[1]-a[3][-1][1]>.75 else b[1]
    return C
C=lines()
@functools.lru_cache(16)
def glyphs(s):
    t=' '.join(s); X=(W-F1.getlength(t))/2; p=''; o=[]
    for v in s: im=Image.new('L',(W,HH),0); a=X+F1.getlength(p); ImageDraw.Draw(im).text((a,HH/2),v,font=F1,fill=255,anchor='lm'); o.append((im,a+F1.getlength(v)/2)); p+=v+' '
    return o
YEL=np.array([1,.80,.12],'f4'); WHT=np.array([1,.99,.96],'f4'); sm=lambda x:(lambda u:u*u*(3-2*u))(float(np.clip(x,0,1))); out3=lambda x:1-(1-float(np.clip(x,0,1)))**3
def draw(im,t):
    """im: float 0-255, H x W x 3, changed in place"""
    for s,a,b,T in C:
        if not a<=t<b: continue
        m=np.zeros((HH,W),'f4'); gl=m.copy(); col=np.zeros((HH,W,3),'f4'); fo=min(1,(b-t)/.12) if b-T[-1][1]>.36 else 1
        for j,((g,cx),(on,en)) in enumerate(zip(glyphs(s),T)):
            if t<on: break
            off=T[j+1][0] if j+1<len(T) else en; q=out3((t-on+1/FPS)/.12); d=sm((t-off+(.09 if j+1<len(T) else 0))/.10); k=1.10-.10*q
            if k>1.001: g=g.transform((W,HH),Image.AFFINE,(1/k,0,cx*(1-1/k),0,1/k,HH/2*(1-1/k)),Image.BICUBIC)
            g=np.asarray(g,'f4')/255*q*fo; c=YEL*(1-d)+WHT*d; m=np.maximum(m,g); col=np.maximum(col,(g>0)[...,None]*c); gl=np.maximum(gl,g*(1-d))
        r=im[Y:Y+HH]/255; sh=np.clip(np.clip(gaussian_filter(m,20)*1.5,0,.62)+gaussian_filter(m,3.5)*1.7,0,1)[...,None]*.86; r=r*(1-sh)+np.array([.01,.012,.02],'f4')*sh; r=r*(1-m[...,None])+col*m[...,None]; r=1-(1-np.clip(r,0,1))*(1-np.clip(gaussian_filter(gl,16)[...,None]*np.array([1,.72,.25],'f4')*.28,0,1)); im[Y:Y+HH]=r*255
    return im
if __name__=='__main__':
    for c in C: print(f'{c[1]:7.2f}-{c[2]:.2f}',' '.join(c[0]))
