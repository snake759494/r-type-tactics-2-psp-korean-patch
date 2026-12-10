import sys,numpy as np;sys.path.insert(0,'tools');from texseg import fmap,mask;from PIL import Image
G=int(__import__("os").environ.get("G","3")); f=fmap(); t=int(sys.argv[1]); m=mask(Image.open('work/gim/'+f[t]))
for band in sys.argv[2:]:
    y0,y1=map(int,band.split(','))
    c=m[y0:y1].any(0); runs=[];x=0;W=len(c)
    while x<W:
        if c[x]:
            s=x
            while x<W and c[x]: x+=1
            runs.append([s,x])
        else: x+=1
    mg=[]; 
    for r in runs:
        if mg and r[0]-mg[-1][1]<=G: mg[-1][1]=r[1]
        else: mg.append(r)
    print(band,mg)
