import json,sys
from PIL import Image,ImageDraw
sys.path.insert(0,'tools'); from texseg import fmap
L=json.load(open('work/labels.json')); f2=fmap()
def sheet(t,out,sc=2):
    im=Image.open('work/gim/'+f2[int(t)]).convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,70,255)); bg.alpha_composite(im)
    bg=bg.resize((im.width*sc,im.height*sc),Image.NEAREST); d=ImageDraw.Draw(bg)
    for i,(x0,y0,x1,y1) in enumerate(L[str(t)]):
        d.rectangle((x0*sc-1,y0*sc-1,x1*sc,y1*sc),outline=(255,0,0)); d.text((x1*sc+1,y0*sc-2),str(i),fill=(255,255,0))
    bg.save(out)
for t in sys.argv[1:]: sheet(t,'work/sheets/L%s.png'%t)
