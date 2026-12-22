import cv2,numpy as np,os,sys
P='out/plates/'; o=[]
for s in sys.argv[1:] or 'wide port duo tray case money sunsetjet nightjet fall forest river'.split():
    a=cv2.imread(P+s+'_set.png',-1)
    if a is None: print('missing',s); continue
    a=a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255); A=a[...,3:] if a.shape[2]==4 else 1; x=a[...,:3]
    if os.path.exists(P+s+'_bg.png'): b=cv2.imread(P+s+'_bg.png',-1).astype(np.float32)/65535; x=x*A+b[...,:3]*(1-A)
    o.append(cv2.resize(x,(360,640),interpolation=cv2.INTER_AREA))
while len(o)%6: o.append(np.zeros_like(o[0]))
cv2.imwrite('out/sheet.jpg',np.vstack([np.hstack(o[i:i+6]) for i in range(0,len(o),6)])*255,[1,90])
