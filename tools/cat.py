import sys
from PIL import Image
names=sys.argv[1:]
ims=[Image.open('work/shots/%s.png'%n).resize((480,272)) for n in names]
c=2 if len(ims)>1 else 1;r=(len(ims)+1)//2
C=Image.new('RGB',(480*c,272*r))
for k,i in enumerate(ims): C.paste(i,((k%2)*480,(k//2)*272))
C.save('work/shots/_z.png')
