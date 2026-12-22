"""ref.py <out> <height> name,name+name,...  drawings on a mid blue, '+' stacks layers"""
import cv2,numpy as np,sys
o=[]
for n in sys.argv[3].split(','):
    b=None
    for q in n.split('+'):
        a=cv2.imread(f'out/art/{q}.png',-1).astype(np.float32); a=a if a.shape[2]==4 else np.dstack([a,np.full(a.shape[:2],255,np.float32)]); k=int(sys.argv[2])/a.shape[0]; a[...,:3]*=a[...,3:]/255; a=cv2.resize(a,None,fx=k,fy=k,interpolation=3); al=a[...,3:]/255
        b=np.full(a.shape[:2]+(3,),np.float32([150,110,80])) if b is None else b; b=b*(1-al)+a[...,:3]
    o.append(b)
cv2.imwrite(sys.argv[1],np.hstack(o).clip(0,255).astype(np.uint8))
