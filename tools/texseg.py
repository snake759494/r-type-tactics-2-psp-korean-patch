"""Segment text labels in GIM pngs -> work/labels.json (seg + SSD rects)"""
import json,os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
def fmap():
    f2={}
    for f in sorted(os.listdir('work/gim')):
        t=f.split('__')[1][:5] if '__' in f else f.split('_',1)[1][:5]
        if t.isdigit(): f2.setdefault(int(t),f)
    return f2
def mask(im):
    a=np.asarray(im.convert('RGBA')).astype(int)
    if (a[...,3]<250).mean()>0.2: return a[...,3]>60
    l=a[...,:3].max(2); return l>110
def rowsplit(m,b,lh):
    x0,y0,x1,y1=b; h=y1-y0
    if h<=1.5*lh: return [b]
    p=m[y0:y1,x0:x1].sum(1); cuts=[0]
    n=int(round(h/lh)); 
    for k in range(1,n):
        c=int(round(k*h/n)); lo=max(1,c-3); hi=min(h-1,c+4)
        c=lo+int(np.argmin(p[lo:hi])); cuts.append(c)
    cuts.append(h); out=[]
    for a,c in zip(cuts,cuts[1:]):
        sub=m[y0+a:y0+c,x0:x1]; ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
        if len(ys): out.append((x0+xs[0],y0+a+ys[0],x0+xs[-1]+1,y0+a+ys[-1]+1))
    return out
def seg(m,lh=None,gf=1.1):
    lab,n=nd.label(m,np.ones((3,3)))
    boxes=[(s[1].start,s[0].start,s[1].stop,s[0].stop) for s in nd.find_objects(lab)]
    boxes=[b for b in boxes if (b[2]-b[0])*(b[3]-b[1])>1]
    hs=[b[3]-b[1] for b in boxes if b[3]-b[1]>=6]
    if lh is None: lh=float(np.median(hs)) if hs else 12
    nb=[]
    for b in boxes: nb+=rowsplit(m,b,lh)
    boxes=nb
    changed=True
    while changed:
        changed=False; out=[]
        while boxes:
            a=boxes.pop()
            for i,b in enumerate(boxes):
                ha=a[3]-a[1]; hb=b[3]-b[1]; h=max(ha,hb,4)
                vo=min(a[3],b[3])-max(a[1],b[1]); hg=max(a[0],b[0])-min(a[2],b[2])
                if vo>=0.5*min(ha,hb) and hg<=max(3,gf*min(h,lh*1.2)) and max(ha,hb)<=lh*1.6:
                    boxes.pop(i); boxes.append((min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3]))); changed=True; break
            else: out.append(a)
        boxes=out
    return [b for b in boxes if b[3]-b[1]>=5 and b[2]-b[0]>=5]
def tight(m,r):
    x0,y0,x1,y1=r; sub=m[y0:y1,x0:x1]
    ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
    if len(ys)==0: return None
    return (x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1)
def labels(t,f2,ssd):
    m=mask(Image.open('work/gim/'+f2[t]))
    rs=[r for r in (ssd.get(str(t)) or []) if r[2]-r[0]<=300 and r[3]-r[1]<=40]
    hs=[r[3]-r[1] for r in rs]
    lh=float(np.median(hs)) if hs else None
    sb=seg(m,lh); out=[]
    for r in rs:
        tr=tight(m,r)
        if tr: out.append(tuple(int(v) for v in tr))
    def cov(b):
        a=(b[2]-b[0])*(b[3]-b[1])
        return sum(max(0,min(b[2],r[2])-max(b[0],r[0]))*max(0,min(b[3],r[3])-max(b[1],r[1])) for r in out)/a
    out+= [tuple(int(v) for v in b) for b in sb if cov(b)<0.3]
    out=sorted(set(out),key=lambda b:(b[0]//60,b[1],b[0]))
    return [list(b) for b in out]
if __name__=='__main__':
    T=json.load(open('work/tt.json'))['T']; f2=fmap(); ssd=json.load(open('work/ssdrects.json')); L={}
    for t in T: L[t]=labels(t,f2,ssd)
    json.dump(L,open('work/labels.json','w')); print(sum(map(len,L.values())))
