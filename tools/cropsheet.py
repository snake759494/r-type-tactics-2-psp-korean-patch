import json,sys,os
from PIL import Image,ImageDraw
sys.path.insert(0,'tools'); from texseg import fmap
B=json.load(open('translation/tex_fine.json')); f2=fmap()
def sheet(t,sc=2,cols=3):
    im=Image.open('work/gim/'+f2[int(t)]).convert('RGBA')
    bx=B[str(t)]; cw=max([b[2]-b[0] for b in bx]+[10])*sc+40; rh=max([b[3]-b[1] for b in bx]+[8])*sc+6
    rows=(len(bx)+cols-1)//cols
    C=Image.new('RGBA',(cw*cols,rows*rh+4),(40,40,70,255)); d=ImageDraw.Draw(C)
    for i,b in enumerate(bx):
        c=im.crop(tuple(b)); c=c.resize((c.width*sc,c.height*sc),Image.NEAREST)
        x=(i%cols)*cw; y=(i//cols)*rh
        d.text((x+2,y+2),str(i),fill=(255,255,0)); C.alpha_composite(c,(x+34,y+2))
    C.save('work/sheets/C%s.png'%t)
for t in sys.argv[1:]: sheet(t)
