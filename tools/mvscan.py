import av,numpy as np,sys
from PIL import Image,ImageDraw
m=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); step=int(sys.argv[3]) if len(sys.argv)>3 else 10
c=av.open('work/mv/%s.mps'%m,format='mpeg'); sig=[];crops={}
for i,f in enumerate(c.decode(video=0)):
    if i%step: continue
    a=f.to_ndarray(format='rgb24')[y0:y1,x0:x1]
    w=(a.min(2)>170)&(a.max(2)-a.min(2)<40)
    sig.append((i,w)); crops[i]=a
# segments: consecutive with high IoU and enough pixels
segs=[];cur=None
for i,w in sig:
    n=w.sum()
    if n<40: 
        if cur: segs.append(cur); cur=None
        continue
    if cur and (w&cur['m']).sum()>0.6*min(n,cur['m'].sum()):
        cur['end']=i; cur['n'].append((n,i))
    else:
        if cur: segs.append(cur)
        cur={'start':i,'end':i,'m':w,'n':[(n,i)]}
if cur: segs.append(cur)
segs=[s for s in segs if s['end']-s['start']>=2*step]
print(len(segs))
import json
out=[]
for s in segs:
    pk=max(s['n'])[1]; out.append([s['start'],s['end'],pk])
json.dump(out,open('work/mv/%s_segs.json'%m,'w'))
ims=[Image.fromarray(crops[p]) for _,_,p in out]
W=x1-x0;H=y1-y0; cols=max(1,1400//(W+4)); rows=(len(ims)+cols-1)//cols
C=Image.new('RGB',(cols*(W+4),rows*(H+14))); d=ImageDraw.Draw(C)
for k,(im,(s,e,p)) in enumerate(zip(ims,out)):
    x=(k%cols)*(W+4); y=(k//cols)*(H+14); C.paste(im,(x,y+14)); d.text((x,y),'%d:%d-%d'%(k,s,e),fill=(255,255,0))
C.save('work/mv/%s_scan.png'%m); print(C.size)
