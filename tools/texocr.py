"""Template-OCR text labels against known game strings -> work/ocr.json"""
import json,glob,sys,numpy as np
from PIL import Image,ImageFont,ImageDraw
sys.path.insert(0,'tools'); from texseg import fmap,mask
src=json.load(open('translation/src_eboot.json',encoding='utf-8'))
ko={}
for f in glob.glob('translation/batches/b*_ko.json'): ko.update(json.load(open(f,encoding='utf-8')))
J2K={}
for it in src:
    s=it['ja']
    if '\n' in s or '$' in s or len(s)>18: continue
    J2K.setdefault(s,ko.get(it['id']))
cands=list(J2K)
for s in list(cands):
    if len(s)==2: cands.append(s[0]+'　'+s[1])
F=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',32)
R={}
for s in cands:
    im=Image.new('L',(40*len(s)+20,48)); ImageDraw.Draw(im).text((4,4),s,font=F,fill=255)
    a=np.asarray(im); ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
    if len(xs): R[s]=Image.fromarray(a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1])
def norm(a):
    a=a.astype(float); a-=a.mean(); n=np.sqrt((a*a).sum()); return a/n if n else a
T=json.load(open('work/tt.json'))['T']; L=json.load(open('work/labels.json')); f2=fmap(); out={}
for t in T:
    m=mask(Image.open('work/gim/'+f2[t])).astype(np.uint8)*255; res=[]
    for b in L[str(t)]:
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; asp=w/h
        H=16; W=max(4,int(round(H*asp)))
        q=norm(np.asarray(Image.fromarray(m[y0:y1,x0:x1]).resize((W,H),Image.BILINEAR)))
        best=(-1,None)
        for s,r in R.items():
            ra=r.width/r.height
            if not (0.75<ra/asp<1.33): continue
            c=(q*norm(np.asarray(r.resize((W,H),Image.BILINEAR)))).sum()
            if c>best[0]: best=(c,s)
        res.append([b,round(float(best[0]),3),best[1],J2K.get(best[1]) if best[1] else None])
    out[t]=res; print(t,len(res),flush=True)
json.dump(out,open('work/ocr.json','w',encoding='utf-8'),ensure_ascii=False)
