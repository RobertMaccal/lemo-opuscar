#!/bin/sh
# look.sh <out.jpg> <cols> <t,t,..>: frames side by side, for checking
cd "$(dirname "$0")"; o=$1 c=$2; set -- $(echo $3 | tr , ' '); n=$(( ($#+3)/4 )); rm -f out/look_*; 
echo $* | tr ' ' '\n' | xargs -n$n | tr ' ' ',' | xargs -P4 -I{} .venv/bin/python comp.py ={} 
.venv/bin/python - "$o" "$c" $* <<'P'
import cv2,sys,numpy as np
o,c,*t=sys.argv[1:]; c=int(c); I=[cv2.resize(cv2.imread(f'out/fr/{int(float(v)*24):05d}.jpg'),(432,768),interpolation=cv2.INTER_AREA) for v in t]
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,90])
P
