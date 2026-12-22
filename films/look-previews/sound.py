"""cabin hum -> open door wind -> the jump. Run from the library root."""
import sys,numpy as np,soundfile as sf; sys.path.insert(0,'.')
from core.audio.sfx import *
D=7.0; N_=int(D*SR); t=np.arange(N_)/SR; b=np.zeros((N_,2),np.float32); I=np.interp
hum=sum(np.sin(2*np.pi*f*t+p)*a for f,a,p in ((58,.5,0),(87,.3,1),(116.4,.22,2),(174,.10,3)))*(1+.08*np.sin(2*np.pi*.9*t))
air=lp(noise(D),900)[:N_]; air/=air.std()
hum=hum*.05+air*.022
hum=np.where(t<2.5,hum,lp(hum,300)*.6)
b+=(hum*I(t,[0,.25,2.5,2.56,7],[0,1,1,.6,.5]))[:,None]
for c,s in ((0,1),(1,2)):   # wind rushing past the open stair, gusting
    w=bp(np.random.default_rng(s).standard_normal(N_),160,2600); w/=w.std(); g=1+.35*np.sin(2*np.pi*.63*t+s)+.2*np.sin(2*np.pi*1.7*t+2*s)
    b[:,c]+=(w*g*.085*I(t,[0,2.15,2.5,2.56,5.0,5.5,6.3,7],[0,.0,.35,1,1.15,1.0,.55,0])).astype(np.float32)
add(b,ding(.6),.95,.10,.4)
for i in range(18): add(b,norm(bp(noise(.13),120,900)*np.sin(np.pi*t_(.13)/.13)**2,.5),2.6+i*.145+(i%3)*.02,.13,-.2)
for x,g in ((3.6,.35),(4.35,.45),(4.95,.6)): add(b,heartbeat(.8),x,g)
add(b,whoosh(.9),5.2,.55); add(b,thump(1,48),5.45,.35)
b[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
sf.write('films/look-previews/out/sound.wav',np.stack([limit(b[:,c]) for c in (0,1)],1),SR); print(np.abs(b).max())
