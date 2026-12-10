"""Redraw a text label inside its measured box, matching original colour/outline/height."""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VEC=os.path.join(ROOT,'NanumSquareNeo-eHv.ttf')
GAL={7:'Galmuri7.ttf',9:'Galmuri9.ttf',11:'Galmuri11-Bold.ttf'}
GALC=os.path.join(ROOT,'fonts','Galmuri11-Condensed.ttf')
from fontTools.ttLib import TTFont
_CM={}
def cmap(font):
    if font not in _CM: _CM[font]=set(TTFont(font,fontNumber=0).getBestCmap())
    return _CM[font]
FB_BMP=os.path.join(ROOT,'fonts','Galmuri9.ttf'); FB_VEC='C:/Windows/Fonts/malgunbd.ttf'
def _draw_runs(d,x,y,text,font,size,fb,fbsize):
    f=ImageFont.truetype(font,size); g=ImageFont.truetype(fb,fbsize); cm=cmap(font)
    for ch in text:
        ff=f if (ord(ch) in cm or ch==' ') else g
        d.text((x,y),ch,font=ff,fill=255); x+=ff.getlength(ch)
def _render(text,font,size,aa=True):
    im=Image.new('L',(size*len(text)*2+16,size*3)); d=ImageDraw.Draw(im)
    if not aa: d.fontmode='1'
    _draw_runs(d,4,size//2,text,font,size,FB_VEC,size)
    a=np.asarray(im); ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
    if not len(xs): return np.zeros((1,1),np.uint8)
    return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def _bitmap_line(text,font,size):
    """render bitmap font keeping baseline: crop rows using reference glyph '한' so all strings share height"""
    f=ImageFont.truetype(font,size)
    im=Image.new('L',(size*len(text)*2+16,size*3)); d=ImageDraw.Draw(im); d.fontmode='1'
    _draw_runs(d,4,size//2,text,font,size,FB_BMP,10)
    a=np.asarray(im); xs=np.where(a.any(0))[0]
    ref=Image.new('L',(size*4,size*3)); dr=ImageDraw.Draw(ref); dr.fontmode='1'; dr.text((4,size//2),'한글',font=f,fill=255)
    r=np.asarray(ref); ys=np.where(r.any(1))[0]; y0,y1=ys[0],ys[-1]+1
    ya=np.where(a.any(1))[0]
    if len(ya): y0=min(y0,ya[0]); y1=max(y1,ya[-1]+1)
    if not len(xs): return np.zeros((1,1),np.uint8)
    return a[y0:y1,xs[0]:xs[-1]+1]
def text_mask(text,h,w,bold_small=True):
    """return uint8 mask (<=h rows, <=w cols)"""
    F=lambda n:os.path.join(ROOT,'fonts',n)
    if h<14:
        if h>=11: cands=[(F('Galmuri11-Bold.ttf'),12),(F('Galmuri11-Condensed.ttf'),12),(F('Galmuri9.ttf'),10)]
        elif h>=9: cands=[(F('Galmuri9.ttf'),10),(F('Galmuri7.ttf'),8)]
        else: cands=[(F('Galmuri7.ttf'),8)]
        for i,(font,size) in enumerate(cands):
          for tx in ([text,text.replace(' ','')] if ' ' in text else [text]):
            m=_bitmap_line(tx,font,size)
            if m.shape[0]<=max(h,7) and m.shape[1]<=w: return m
            if m.shape[0]<=max(h,7) and m.shape[1]*0.82<=w: return _squeeze(m,w)
        m=_bitmap_line(text,cands[0][0],cands[0][1])
        if m.shape[1]>w and len(cands)>1:
            m2=_bitmap_line(text,cands[1][0],cands[1][1])
            if m2.shape[0]>=m.shape[0]-2: m=m2
        return _squeeze(m,w) if m.shape[1]>w else m
    best=None
    for size in range(max(6,h-4),h*2+4):
        m=_render(text,VEC,size)
        if m.shape[0]>h: break
        best=m
    if best is None: best=_render(text,VEC,h)
    if best.shape[1]>w: best=_squeeze(best,w)
    return best
def _squeeze(m,w):
    return np.asarray(Image.fromarray(m).resize((w,m.shape[0]),Image.LANCZOS))
def analyse(img,box):
    x0,y0,x1,y1=box; reg=img[y0:y1,x0:x1].astype(int)
    al=reg[...,3]; lum=reg[...,:3].max(2)
    ink=al>100
    if ink.sum()==0: return None
    hi=ink&(lum>=np.percentile(lum[ink],60))
    rows=[]
    for y in range(y1-y0):
        s=hi[y]
        rows.append(np.median(reg[y][s][:,:3],0) if s.any() else None)
    idx=[i for i,r in enumerate(rows) if r is not None]
    for i in range(len(rows)):
        if rows[i] is None: rows[i]=rows[min(idx,key=lambda j:abs(j-i))]
    dark=ink&(lum<0.45*np.median(lum[hi]))
    outline=None
    if dark.sum()>0.15*ink.sum() and np.median(lum[hi])>110:
        outline=np.median(reg[dark][:,:3],0)
    # background: transparent?
    ring=[]
    H,W=img.shape[:2]
    for x in range(max(0,x0-1),min(W,x1+1)):
        for y in (y0-1,y1):
            if 0<=y<H: ring.append(img[y,x])
    for y in range(max(0,y0-1),min(H,y1+1)):
        for x in (x0-1,x1):
            if 0<=x<W: ring.append(img[y,x])
    ring=np.array(ring) if ring else np.zeros((1,4))
    opaque_bg=(ring[:,3]>200).mean()>0.6 and (al>200).mean()>0.9
    bg=np.median(ring,0) if opaque_bg else None
    alpha=float(np.percentile(al[ink],90))
    return dict(rows=np.array(rows),outline=outline,bg=bg,alpha=alpha)
def draw_glow(img,box,text,fh=None,align='center',pad=0):
    x0,y0,x1,y1=box; h=y1-y0; w=x1-x0
    E=5; img[max(0,y0-E):y1+E,max(0,x0-E):x1+E,:3]=0
    m=text_mask(text,(fh or h),w+pad-4).astype(float)/255
    mh,mw=m.shape; ox=x0+2+((w-4-mw)//2 if align=='center' else 0); oy=y0+(h-mh)//2
    full=np.zeros(img.shape[:2]); full[oy:oy+mh,ox:ox+mw]=m
    g=nd.gaussian_filter(full,1.8)*1.2
    v=np.clip(np.maximum(full,g),0,1)
    sl=(slice(max(0,y0-3),min(img.shape[0],y1+3)),slice(max(0,x0-3),min(img.shape[1],x1+3)))
    for c in range(3): img[sl+(c,)]=np.maximum(img[sl+(c,)],(v[sl]*255).astype(np.uint8))
def erase(img,box,st,csel=False):
    x0,y0,x1,y1=box
    if csel:
        reg=img[y0:y1,x0:x1].astype(int); col=np.median(st['rows'],0)
        sel=(np.abs(reg[...,:3]-col).sum(2)<90)&(reg[...,3]>0)
        reg[sel]=0; img[y0:y1,x0:x1]=reg.astype(np.uint8); return
    if st['bg'] is not None: img[y0:y1,x0:x1]=st['bg']
    else: img[y0:y1,x0:x1]=0
def draw(img,box,text,align='left',st=None,pad=0,fh=None,do_erase=True):
    """img: HxWx4 uint8 array (modified). box tight around original ink."""
    st=st or analyse(img,box)
    if st is None: return
    x0,y0,x1,y1=box; h=y1-y0; w=x1-x0
    if do_erase: erase(img,box,st)
    if not text: return
    o=1 if st['outline'] is not None else 0
    m=text_mask(text,(fh or h)-2*o,w+pad-2*o).astype(float)/255
    mh,mw=m.shape
    ox=x0+o+(0 if align=='left' else (w-2*o-mw)//2 if align=='center' else w-2*o-mw)
    oy=max(o,y0+o+(h-2*o-mh+1)//2)
    oy=min(oy,img.shape[0]-mh-o)
    full=np.zeros(img.shape[:2]); full[oy:oy+mh,ox:ox+mw]=m
    if o:
        ol=nd.grey_dilation(full,size=(3,3))
        a=np.clip(ol,0,1)
        for c in range(3): img[...,c]=np.where(a>0,(st['outline'][c]),img[...,c])
        img[...,3]=np.maximum(img[...,3],(a*st['alpha']).astype(np.uint8)) if st['bg'] is None else img[...,3]
    rows=st['rows']
    for y in range(oy,oy+mh):
        col=rows[min(len(rows)-1,max(0,y-y0))]
        a=full[y]
        sel=a>0
        if not sel.any(): continue
        base=img[y,:,:3].astype(float)
        if st['bg'] is None and not o:
            img[y,sel,:3]=col; img[y,sel,3]=np.maximum(img[y,sel,3],(a[sel]*st['alpha']).astype(np.uint8))
        else:
            img[y,sel,:3]=(base[sel]*(1-a[sel,None])+col*a[sel,None]).astype(np.uint8)
            if st['bg'] is None: img[y,sel,3]=np.maximum(img[y,sel,3],(a[sel]*st['alpha']).astype(np.uint8))
