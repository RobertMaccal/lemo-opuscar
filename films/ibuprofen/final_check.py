"""on the finished mp4: jumps/pops/flicker frame by frame, black or frozen frames, captions never early and one yellow word at a time"""
import subprocess,sys,numpy as np; from scipy.ndimage import median_filter
f=sys.argv[1]; w,h=108,192; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'crop=1080:1290:0:0,scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,'u1').reshape(-1,h,w,3).astype('f4'); m=a.mean((1,2,3)); d=np.abs(np.diff(a,axis=0)).mean((1,2,3)); p=np.abs(a[1:-1]-(a[:-2]+a[2:])/2).mean((1,2,3)); mp=median_filter(p,9); fl=np.abs(m[1:-1]-(m[:-2]+m[2:])/2)
print(len(a),'frames | dark',[int(i)+1 for i in np.flatnonzero(m[:-22]<9)][:8],'| frozen',[int(i)+2 for i in np.flatnonzero(d<.03)][:8],'| pops',[(int(i)+2,round(float(p[i]),1)) for i in np.flatnonzero(p>np.maximum(2.6*mp,mp+3))],'| flicker',[(int(i)+2,round(float(fl[i]),1)) for i in np.flatnonzero(fl>2.6)])
import cap; e=mu=0; S=set(); b=np.full((1920,1080,3),64,'f4')
for n in range(1,len(a)+1):
    t=(n-1)/24; L=[c for c in cap.C if c[1]<=t<c[2]]; assert len(L)<=1
    if not L: continue
    r=cap.draw(b.copy(),t)[cap.Y:cap.Y+cap.HH]; y=0
    for j,((g,_),(on,_e)) in enumerate(zip(cap.glyphs(L[0][0]),L[0][3])):
        q=np.asarray(g)>240; x=r[q]; vis=(x.max(1)>150).mean()>.5
        if vis: S.add((L[0][1],j)); e+=t<on-1e-6; y+=(x[:,2]<115).mean()>.5
    mu+=y>1
print('captions: words shown',len(S),'of',len(cap.WD),'| shown early',e,'| frames with two yellow words',mu)
