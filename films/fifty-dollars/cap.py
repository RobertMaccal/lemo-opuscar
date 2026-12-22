"""cap.py <part> <parts>: captions onto the clean frames (out/base -> out/fr); a caption change takes a minute, not a full render"""
import comp,cv2,numpy as np,sys
i,n=int(sys.argv[1]),int(sys.argv[2])
for f in range(i*comp.NF//n,(i+1)*comp.NF//n):
    x=cv2.imread(f'out/base/{f:05d}.jpg')[...,::-1].astype(np.float32)/255; cv2.imwrite(f'out/fr/{f:05d}.jpg',(np.clip(comp.captions(x,f/comp.FPS),0,1)*255+.5).astype(np.uint8)[...,::-1],[1,97])
