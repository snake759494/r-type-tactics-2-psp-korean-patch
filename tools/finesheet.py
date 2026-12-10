import json,sys,os,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'tools'); import texseg
f2=texseg.fmap(); p='translation/tex_fine.json'
FS=json.load(open(p)) if os.path.exists(p) else {}
for t in sys.argv[1:]:
    m=texseg.mask(Image.open('work/gim/'+f2[int(t)]))
    if t not in FS:
        bx=texseg.seg(m,gf=0.5); FS[t]=[list(map(int,b)) for b in sorted(bx,key=lambda b:(b[0]//60,b[1],b[0]))]
    im=Image.open('work/gim/'+f2[int(t)]).convert('RGBA'); sc=3
    bg=Image.new('RGBA',im.size,(40,40,70,255)); bg.alpha_composite(im); bg=bg.resize((im.width*sc,im.height*sc),Image.NEAREST); d=ImageDraw.Draw(bg)
    for i,(x0,y0,x1,y1) in enumerate(FS[t]):
        d.rectangle((x0*sc-1,y0*sc-1,x1*sc,y1*sc),outline=(255,0,0)); d.text((x0*sc+1,y0*sc-1),str(i),fill=(255,255,0))
    bg.save('work/sheets/F%s.png'%t)
json.dump(FS,open(p,'w'))
