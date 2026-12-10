"""heuristic: find GIM textures that look like text atlases; dedupe by texture id"""
import os,numpy as np
from PIL import Image
from scipy import ndimage
def boxes(alpha,th=40):
    m=alpha>th
    lab,n=ndimage.label(m)
    return [ (s[1].start,s[0].start,s[1].stop,s[0].stop) for s in ndimage.find_objects(lab)]
def score(path):
    a=np.array(Image.open(path).convert('RGBA'))
    al=a[:,:,3].astype(int)
    if al.min()>200: # opaque: use luminance contrast
        return 0,0
    bx=boxes(al)
    small=[b for b in bx if 3<=b[3]-b[1]<=22 and b[2]-b[0]<=24]
    cov=(al>40).mean()
    return len(small),cov
if __name__=='__main__':
    seen={}
    for f in sorted(os.listdir('work/gim')):
        tid=f.split('__')[1][:5] if '__' in f else f.split('_',1)[1][:5]
        if tid in seen: continue
        seen[tid]=f
    out=[]
    for tid,f in seen.items():
        n,c=score('work/gim/'+f)
        if n>=3 and c<0.6: out.append((tid,f,n,round(c,2)))
    for o in out: print(*o)
    print(len(seen),len(out))
