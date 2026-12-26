import numpy as np,sys,os; from PIL import Image
a,b=int(sys.argv[1]),int(sys.argv[2]); F=[np.asarray(Image.open(f'frames/{i:04d}.png').convert('RGB').resize((94,168)),float) for i in range(a,b+1)]
m=np.array([f.mean() for f in F]); d=np.array([np.abs(x-y).mean() for x,y in zip(F,F[1:])])
print('mean',m.min().round(1),m.max().round(1)); print('jumps',[(a+i+1,round(float(d[i]),1)) for i in range(1,len(d)-1) if d[i]>1.7*max(d[i-1],d[i+1],1.2)]); print('flicker',[(a+i+1,round(float(m[i+1]-(m[i]+m[i+2])/2),2)) for i in range(len(m)-2) if abs(m[i+1]-(m[i]+m[i+2])/2)>.8])
