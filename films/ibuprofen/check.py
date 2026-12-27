"""check.py DIR...: every rendered frame: missing numbers, half-written files, one-frame jumps in the picture (spikes), brightness flicker, holes of pure black"""
import sys,glob,os,numpy as np; from PIL import Image; from multiprocessing import Pool; from scipy.ndimage import median_filter
def rd(p):
    im=Image.open(p).convert('RGB'); a=np.asarray(im.resize((90,160),Image.BOX),'f4'); return a
if __name__=='__main__':
    for d in sys.argv[1:]:
        fs=sorted(x for x in glob.glob(f'{d}/*.png') if 'tmp' not in x); n=np.array([int(os.path.basename(f)[:4]) for f in fs]); gaps=[(int(a),int(b)) for a,b in zip(n,n[1:]) if b-a>1]
        with Pool(2) as P: A=np.stack(P.map(rd,fs,16))
        dd=np.abs(np.diff(A,axis=0)).mean((1,2,3)); dd[np.diff(n)>1]=np.nan; med=median_filter(np.nan_to_num(dd),9); sp=[(int(n[i+1]),round(float(dd[i]),1),round(float(med[i]),1)) for i in range(len(dd)) if dd[i]>max(2.2*med[i],med[i]+2.5)]
        # a pop: the frame differs from both neighbours more than they differ from each other
        p=np.abs(A[1:-1]-(A[:-2]+A[2:])/2).mean((1,2,3)); mp=median_filter(p,9); pop=[(int(n[i+1]),round(float(p[i]),2),round(float(mp[i]),2)) for i in range(len(p)) if n[i+2]-n[i]==2 and p[i]>max(2.5*mp[i],mp[i]+1.)]
        m=A.mean((1,2,3)); fl=np.abs(m[1:-1]-(m[:-2]+m[2:])/2); f=[(int(n[i+1]),round(float(fl[i]),2)) for i in range(len(fl)) if n[i+2]-n[i]==2 and fl[i]>1.2]
        print(f'{d}: {len(fs)} frames {n[0]}-{n[-1]} gaps {gaps[:5]} tmp {len(glob.glob(d+"/*tmp*"))} | mean {m.min():.0f}-{m.max():.0f} | jumps {sp[:12]} | pops {pop[:12]} | flicker {f[:12]}')
