"""pv.py out names...  plates side by side (bg + set)"""
import cv2,numpy as np,sys
o=[]
for n in sys.argv[2:]:
    s=cv2.imread(f'out/plates/{n}_set.png',-1).astype(np.float32)/65535; import os; al=s[...,3:]; x=s[...,:3]
    import json
    if not json.load(open(f'out/plates/{n}.json'))['one']: x=cv2.imread(f'out/plates/{n}_bg.png',-1).astype(np.float32)[...,:3]/65535*(1-al)+x*al
    o.append(cv2.resize(x,(420,747),interpolation=3))
o+=[o[0]*0]*(-len(o)%5); cv2.imwrite(sys.argv[1],(np.vstack([np.hstack(o[i:i+5]) for i in range(0,len(o),5)])*255).clip(0,255).astype(np.uint8))
