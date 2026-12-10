"""dump all GIMs (top-level CMN and inside inner FATs) to work/gim/*.png"""
import sys,os,glob
sys.path.insert(0,os.path.dirname(__file__)); import gim,ifat,eb
from PIL import Image
out=os.path.join(eb.ROOT,'work','gim'); os.makedirs(out,exist_ok=True)
skip=('U','CU','M','MAPD','LIGHT','W','NPC','ST','CAMPKG','LDPL')
n=0;bad=0
for f in sorted(glob.glob(os.path.join(eb.ROOT,'work','cmn','*'))):
    base=os.path.basename(f); nm=base.split('_',1)[1]
    items=[]
    if nm.endswith('.GIM'): items=[(base,open(f,'rb').read())]
    elif nm.endswith('.FAT') or nm.endswith('_DAT.DAT'):
        b=open(f,'rb').read()
        if b[:4]!=b'FAT ': continue
        if any(nm.startswith(s) and (nm[len(s):len(s)+1].isdigit() or s in('LIGHT',)) for s in skip): continue
        try: es,_=ifat.parse(b)
        except Exception: continue
        items=[(base[:-4]+'__'+e['name'],e['data']) for e in es if e['data'][:4]==b'MIG.']
    for name,d in items:
        try:
            g=gim.GIM(d); Image.fromarray(g.rgba(),'RGBA').save(os.path.join(out,name+'.png')); n+=1
        except Exception as e: bad+=1; print('ERR',name,e)
print(n,bad)
