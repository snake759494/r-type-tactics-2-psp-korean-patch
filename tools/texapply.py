"""apply translation/tex/<id>.txt to texture RGBA; preview with --show"""
import json,sys,os,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); import texdraw
from texseg import fmap
ROOT=texdraw.ROOT
B=json.load(open(os.path.join(ROOT,'translation','tex_boxes.json')))
SSD=json.load(open(os.path.join(ROOT,'work','ssdrects.json'))) if os.path.exists(os.path.join(ROOT,'work','ssdrects.json')) else {}
FS=json.load(open(os.path.join(ROOT,'translation','tex_fine.json'))) if os.path.exists(os.path.join(ROOT,'translation','tex_fine.json')) else {}
def room(t,b,m):
    x0,y0,x1,y1=b; best=None
    for r in SSD.get(str(t),[]):
        ov=max(0,min(x1,r[2])-max(x0,r[0]))*max(0,min(y1,r[3])-max(y0,r[1]))
        if ov>=0.8*(x1-x0)*(y1-y0) and r[2]>=x1:
            best=r[2] if best is None else min(best,r[2])
    if best is not None: return best-x0
    W=m.shape[1]; x=x1
    while x<W and not m[y0:y1,x].any() and x<x1+0.25*(x1-x0)+2: x+=1
    if x<W and m[y0:y1,x].any(): x-=3
    return max(x1,x)-x0
def spec(t):
    p=os.path.join(ROOT,'translation','tex','%s.txt'%t); out=[]
    if not os.path.exists(p): return out
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        f=l.split('|'); k=f[0]; txt=f[1]; opt=f[2] if len(f)>2 else ''
        if '+' in k:
            bs=[FS[str(t)][int(x[1:])] if x.startswith('s') else B[str(t)][int(x)] for x in k.split('+')]
            box=[min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs)]
        elif k.startswith('r'):
            box=('r',[int(v) for v in k[1:].split(',')])
        elif ',' in k: box=[int(v) for v in k.split(',')]
        elif k.startswith('s'): box=FS[str(t)][int(k[1:])]
        else: box=B[str(t)][int(k)]
        out.append((box,txt,opt))
    return out
def norm_h(S,img):
    import collections
    hs=collections.Counter(b[3]-b[1] for b,_,_ in S)
    if not hs: return S
    out=[]
    for b,txt,opt in S:
        h=b[3]-b[1]
        cands=[k for k in hs if h<k<=h+4 and hs[k]>=2]
        if cands and 'fixh' not in opt:
            H=max(cands,key=lambda k:(hs[k],k)); d=H-h; y0=b[1]-d//2; y1=y0+H
            for c,_,_ in S:
                if c is b or c[2]<=b[0] or c[0]>=b[2]: continue
                if c[3]<=b[1]: y0=max(y0,c[3])
                if c[1]>=b[3]: y1=min(y1,c[1])
            y0=max(0,y0); y1=min(img.shape[0],y1)
            b=[b[0],y0,b[2],y1]
        out.append((b,txt,opt))
    return out
def resolve(S,img):
    from texseg import tight
    m=img[...,3]>60
    out=[]
    for b,txt,opt in S:
        if b[0]=='r':
            tb=tight(m,b[1])
            if tb is None: continue
            b=[int(v) for v in tb]
        out.append((b,txt,opt))
    return out
def apply(t,img):
    img=img.copy(); S0=resolve(spec(t),img); S=norm_h(S0,img)
    sts=[texdraw.analyse(img,b) for b,_,_ in S]
    hs=[b[3]-b[1] for b,_,_ in S0]
    def fh0(h):
        tol=2 if h>=12 else 1
        c=[k for k in hs if abs(k-h)<=tol]
        return min(max(c) if c else h,h+2)
    FH=[fh0(b[3]-b[1]) for b,_,_ in S0]
    m0=img[...,3]>60
    rooms=[room(t,b,m0) if 'tight' not in opt else b[2]-b[0] for b,txt,opt in S]
    for (b,txt,opt),st in zip(S,sts):
        if 'inv' in opt:
            x0,y0,x1,y1=b; reg=img[y0:y1,x0:x1].astype(int); lum=reg[...,:3].max(2)
            ink=(reg[...,3]>100)&(lum<110); tab=np.median(reg[(reg[...,3]>100)&(lum>=180)][:,:3],0)
            dk=np.median(reg[ink][:,:3],0); reg[ink,:3]=tab; img[y0:y1,x0:x1]=reg.astype(np.uint8)
            import re as _r2; _m=_r2.search(r'h(\d+)',opt); m=texdraw.text_mask(txt,int(_m.group(1)) if _m else y1-y0,x1-x0).astype(float)/255; mh,mw=m.shape
            ox=x0+(x1-x0-mw)//2; oy=y0+(y1-y0-mh)//2
            for yy in range(mh):
                for xx in range(mw):
                    a=m[yy,xx]
                    if a>0: img[oy+yy,ox+xx,:3]=(img[oy+yy,ox+xx,:3]*(1-a)+dk*a).astype(np.uint8)
            continue
        if st is not None and 'keep' not in opt and 'glow' not in opt: texdraw.erase(img,b,st,'csel' in opt)
    for (b,txt,opt),st,w,fhi in zip(S,sts,rooms,FH):
        if st is None or 'inv' in opt: continue
        if 'keep' in opt: continue
        if 'blk' in opt: st=dict(st,outline=np.array([3.,3.,3.]))
        if 'glow' in opt:
            texdraw.draw_glow(img,b,txt); continue
        al='center' if 'center' in opt else 'right' if 'right' in opt else 'left'
        import re as _r
        m=_r.search(r'h(\d+)',opt)
        texdraw.draw(img,b,txt,al,st,pad=w-(b[2]-b[0]),fh=int(m.group(1)) if m else min(fhi,b[3]-b[1]),do_erase=False)
    return img
if __name__=='__main__':
    f2=fmap()
    for t in sys.argv[1:]:
        im=np.asarray(Image.open(os.path.join(ROOT,'work','gim',f2[int(t)])).convert('RGBA'))
        new=apply(t,im); sc=2
        a=Image.fromarray(im); b=Image.fromarray(new)
        W=a.width; C=Image.new('RGBA',(W*2+8,a.height),(40,40,70,255))
        C.alpha_composite(a,(0,0)); C.alpha_composite(b,(W+8,0))
        C=C.resize((C.width*sc,C.height*sc),Image.NEAREST); C.save(os.path.join(ROOT,'work','sheets','P%s.png'%t))
