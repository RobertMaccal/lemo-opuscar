"""Instagram cover, 1080x1920; everything that matters sits inside the 3:4 profile-grid crop (y 240-1680).  thumb.py <a|b> -> out/thumb_<v>.png"""
import sys; from comp import *
V=sys.argv[1]
def disc(x,p,rad,soft=3):
    d=np.clip((rad-up4(np.hypot(XX-p[0],YY-p[1])))/soft,0,1)[...,None]; return x*(1-d)+np.float32([.97,.985,1.0])*d
def txt(x,s,y,font,size,axes=None,gold=False,track=0):
    f=ImageFont.truetype(font,size); axes and f.set_variation_by_axes(axes); w=sum(f.getlength(c)+track for c in s)-track; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); X=(W-w)/2
    for c in s: d.text((X,y),c,font=f,fill=255,anchor='ls'); X+=f.getlength(c)+track
    m=np.asarray(im,np.float32)/255; sh=np.clip(small_blur(m,26)*1.5+bl(m,6)*.6,0,1)[...,None]*.72; x=x*(1-sh)+np.float32([.01,.012,.035])*sh
    if gold:
        g=np.clip((np.arange(H,dtype=np.float32)[:,None,None]-(y-size*.74))/(size*.76),0,1); col=np.float32([1,.95,.78])*(1-g)+np.float32([.97,.63,.22])*g; x=1-(1-np.clip(x,0,1))*(1-np.clip(small_blur(m,30)[...,None]*GOLD*.38,0,1))
    else: col=np.float32([1,.985,.95])
    return x*(1-m[...,None])+col*m[...,None],w
if V=='a':     # the man in the open door, the moon behind him like a halo
    P=plate('wide'); k=.60; cam=Cam(P,loc=(-.05,-1.85,1.16),look=(.0,2.0,1.36)); b=dusk(warp(P,cam,'bg'),(.36,.40,.60)); s,fl,_=warp(P,cam); al=s[...,3:]; S=s[...,:3]
    h=1.98; q=cam.pt((0,2.06,h*.80)); mp=(q[0]+38,q[1]-6); rad=236; b=disc(b,mp,rad); sh=shadow('back_3',cam,0,2.06,-.03,h,(.10,6.6,3.3),gz=-.01)*fl; S=S*(1-.84*sh[...,None]*np.float32([1,.94,.86])); S=S*np.float32([.86,.84,.90])
    a=stand('back_3',cam,0,2.06,-.03,h); far=[(-.62,2.7,1.95,.5,.5),(.66,2.9,1.30,2.3,.2),(-.70,3.0,.95,1.1,.9),(.55,2.5,.62,.4,.3)]; near=[(-.52,.55,1.88,.55,.4),(.50,-.1,1.70,2.6,.7),(-.47,-.55,.98,2.3,.5)]
    def bill_(x,L,mul):
        for X,Y,Z,an,ti in L: e1=A3(math.cos(an),.15,math.sin(an))*.21; e2=A3(-math.sin(an)*.8,ti,math.cos(an)*.8)*.092; x=over(x,card3('bill',cam,A3(X,Y,Z),e1,e2,blur=max(.5,3.2-1.1*(Y-cam.C[1]))),mul)
        return x
    b=bill_(b,far,(.86,.95,.95)); b=over(b,a,(.86,.86,.96)); x=b*(1-al)+S; soft=np.clip((640-np.arange(H,dtype=np.float32))/160,0,1)[:,None,None]; soft=np.maximum(soft,np.clip((np.abs(np.arange(W,dtype=np.float32)-540)-400)/50,0,1)[None,:,None]); soft=soft*np.clip((al-.5)*2,0,1); x=x*(1-soft)+bl(x,5)*soft; A=np.maximum(al[...,0],a[...,3])
    x=lens(grade(x,(1.02,1.0,1.05),1.12,1.04),1.2,mp,.50,.80,.5,1.25,1.1,.6,.10,.35,0,.34,edge=.5); x=moonface(x,mp,rad)
    m=a*(1-al); L=np.clip(a[...,:3].max(2,keepdims=True)/np.maximum(a[...,3:],.01),0,1); col=np.clip(m[...,:3],0,1)**1.12*np.float32([.92,.94,1.10]); x=x*(1-m[...,3:]*.88)+col*.88      # the figure stays dark and crisp against the glare
    e=np.clip(bl(m[...,3],1.2)-np.roll(bl(m[...,3],3.5),(4,-5),(0,1)),0,1)[...,None]*m[...,3:]; x=x+e*np.float32([.55,.72,1.0])*.55
    x=bill_(x,near,(.80,.78,.70)); y1,y2=1432,1596
else:          # falling away from us past the moon
    P=plate('fall'); cam=Cam(P,mv=(-2,3,2),ypr=(0,-.05,.03)); x,_,D=warp(P,cam); x=nightfall(x[...,:3],D); x=grade(x,(.86,.90,1.0),1.05); mp=(610,700); rad=330; x=disc(x,mp,rad); x=bills(x,2.1,4,14,70,170,.5); a=flat('fall_2',540,880,1000,.10); x=over(x,a,(.86,.88,1.0)); x=bills(x,3.3,9,3,230,330,.9)
    x=lens(x,1.2,mp,.6,1.0,.45,1.1,1.1,.7,.13,.25,1,.32,edge=.5); x=moonface(x,mp,rad); y1,y2=1400,1590
F2='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
x,_=txt(np.float32(np.clip(x,0,1)),'He jumped with',y1,F2,84); x,w=txt(x,'$200,000',y2,'Cinzel.ttf',178,[900],True); print('text width',w)
g=np.random.default_rng(1).standard_normal((H//2,W//2,1)).astype(np.float32); x=x+cv2.resize(g,(W,H))[...,None]*.010; o=(np.clip(x,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(f'out/thumb_{V}.png',o)
