"""Minimal reader for Blender's scanline ZIP float EXR: returns the red (or only) channel as float32."""
import struct,zlib,numpy as np
def read(p):
    b=open(p,'rb').read(); i=8; A={}
    def cs(i): j=b.index(0,i); return b[i:j].decode(),j+1
    while b[i]: n,i=cs(i); t,i=cs(i); z=struct.unpack_from('<i',b,i)[0]; A[n]=b[i+4:i+4+z]; i+=4+z
    i+=1; x0,y0,x1,y1=struct.unpack('<4i',A['dataWindow']); W,H=x1-x0+1,y1-y0+1; c=A['channels']; k=0; ch=[]
    while c[k]: j=c.index(0,k); ch.append((c[k:j].decode(),struct.unpack_from('<i',c,j+1)[0])); k=j+17
    comp=A['compression'][0]; L={0:1,2:1,3:16}[comp]; nb=(H+L-1)//L; off=struct.unpack_from(f'<{nb}Q',b,i); sz={1:2,2:4,0:4}; row=sum(sz[t] for _,t in ch)*W; o=np.zeros((H,W),np.float32); nm=[n for n,_ in ch]; q0=max(k for k,n in enumerate(nm) if n[-1] in 'RVZY') if any(n[-1] in 'RVZY' for n in nm) else 0; t0=ch[q0][1]; s0=sum(sz[t] for _,t in ch[:q0])*W
    for q in off:
        y,n=struct.unpack_from('<2i',b,q); d=b[q+8:q+8+n]; h=min(L,H-(y-y0))
        if comp and n<row*h: 
            a=np.frombuffer(zlib.decompress(d),np.uint8).astype(np.int64); a[1:]-=128; a=(np.cumsum(a)&255).astype(np.uint8); m=(len(a)+1)//2; u=np.empty_like(a); u[0::2]=a[:m]; u[1::2]=a[m:]; d=u.tobytes()
        r=np.frombuffer(d,np.uint8).reshape(h,row)[:,s0:s0+W*sz[t0]]; o[y-y0:y-y0+h]=np.frombuffer(r.tobytes(),{1:np.float16,2:np.float32}[t0]).reshape(h,W)
    return o
