"""poster.jpg: the tablet at the lips (scene A, rendered large) with a short headline"""
import sys,numpy as np,finish; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter
src,n=sys.argv[1],int(sys.argv[2]); im=np.asarray(Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS),'f4'); im=255*(im/255)**(1/1.22); im=finish.grade(im,n)
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/{n}.otf',s); m=Image.new('L',(1080,1920),0); y=Image.new('L',(1080,1920),0); a,b=F('InterDisplay-SemiBold',104),F('InterDisplay-Black',150)
ImageDraw.Draw(m).text((540,1452),'You swallow it.',font=a,fill=255,anchor='mm'); ImageDraw.Draw(y).text((540,1600),'Then what?',font=b,fill=255,anchor='mm')
m,y=np.asarray(m,'f4')/255,np.asarray(y,'f4')/255; s=np.clip(gaussian_filter(m+y,26)*1.3,0,1)[...,None]*.75; im=im*(1-s)+4*s
for k,c in((m,(255,252,245)),(y,(255,204,31))): im=im*(1-k[...,None])+np.array(c,'f4')*k[...,None]
Image.fromarray(im.clip(0,255).astype('u1')).save('poster.jpg',quality=93)
