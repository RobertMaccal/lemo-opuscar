import sys; from PIL import Image
o,c,*f=sys.argv[1:]; I=[Image.open(p).convert('RGB') for p in f]; c=int(c); w,h=I[0].size
S=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,m in enumerate(I): S.paste(m,(i%c*w,i//c*h))
S.save(o)
