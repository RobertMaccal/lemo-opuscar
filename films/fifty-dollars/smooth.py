"""smooth.py: small motion proof of many moments; prints any frame whose change jumps against its neighbours"""
import comp,cv2,numpy as np,sys,time
i=int(sys.argv[1]); S=[(1.2,1.0),(4.0,1.0),(8.0,.8),(12.0,.8),(15.0,1.0),(19.8,1.0),(24.2,.7),(38.6,1.3),(40.2,1.2),(43.8,1.2),(46.0,1.4),(59.8,1.0),(66.0,1.2),(73.6,1.4),(78.0,1.0),(84.8,1.0)]
for a,d in S[i::4]:
    P=None; D=[]
    for f in range(int(a*30),int((a+d)*30)):
        x=cv2.resize(comp.frame(f),(270,480),interpolation=cv2.INTER_AREA)[:300].astype(np.float32).mean(2)
        if P is not None: D.append(np.abs(x-P).mean())
        P=x
    D=np.array(D); m=np.array([np.median(D[max(0,k-3):k+4]) for k in range(len(D))]); bad=[(round(a+(k+1)/30,2),round(float(D[k]/m[k]),1)) for k in range(len(D)) if D[k]>2.2*m[k]+.25]; print(f'{a:5.1f}s  mean {D.mean():.2f} max {D.max():.2f}',bad,flush=True)
