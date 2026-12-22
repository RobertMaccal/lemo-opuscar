"""jumps.py: over all finished frames, list any change that spikes against its neighbours away from a cut, and any black or frozen frame"""
import cv2,numpy as np,json,subprocess,glob
from multiprocessing import Pool
F=sorted(glob.glob('out/fr/*.jpg'))
def g(f): x=cv2.resize(cv2.imread(f,cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240),interpolation=cv2.INTER_AREA); return x[:150].astype(np.float32)
if __name__=='__main__':
    X=np.array(Pool(4).map(g,F,32)); D=np.abs(np.diff(X,axis=0)).mean((1,2)); C=[round(float(v)*30) for v in subprocess.run(['.venv/bin/python','comp.py','cuts'],capture_output=True,text=True).stdout.split()[2:]]
    bad=[(round((i+1)/30,2),round(float(D[i]),1),round(float(np.median(D[max(0,i-4):i+5])),1)) for i in range(len(D)) if D[i]>2*np.median(D[max(0,i-4):i+5])+.3 and min(abs(i+1-c) for c in C)>1]
    print(len(F),'frames; spikes',bad); print('black',[i for i in range(len(X)) if X[i].mean()<4][:20],'frozen',[i for i in range(len(D)) if D[i]<.02][:20])
