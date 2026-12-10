import sys,numpy as np;sys.path.insert(0,'tools');from texseg import fmap,mask;from PIL import Image
f=fmap(); t=int(sys.argv[1]); m=mask(Image.open('work/gim/'+f[t]))
for band in sys.argv[2:]:
    x0,x1=map(int,band.split(','))
    c=m[:,x0:x1].any(1); runs=[];y=0;H=len(c)
    while y<H:
        if c[y]:
            s=y
            while y<H and c[y]: y+=1
            xs=np.where(m[s:y,x0:x1].any(0))[0]
            runs.append([s,y,x0+xs[0],x0+xs[-1]+1])
        else: y+=1
    print(band,runs)
