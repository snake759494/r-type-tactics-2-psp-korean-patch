"""Build modified inner archives with translated textures -> {cmn_name: bytes}"""
import json,os,sys,struct,gzip,glob,numpy as np
sys.path.insert(0,os.path.dirname(__file__)); import gim,ifat,texapply
ROOT=texapply.ROOT
G=json.load(open(os.path.join(ROOT,'work','sprites.json'),encoding='utf-8'))['gims']
def quant(g,rgba):
    pal=g.pal.astype(int); n=len(pal)
    if g.bpp==4: pal=pal[:16]
    p=rgba.reshape(-1,4).astype(int)
    pa=pal[:,3:4]/255.0; pp=np.concatenate([pal[:,:3]*pa,pal[:,3:4]],1)
    qa=p[:,3:4]/255.0; qq=np.concatenate([p[:,:3]*qa,p[:,3:4]],1)
    # chunked nearest
    out=np.empty(len(p),np.uint8); U,inv=np.unique(qq,axis=0,return_inverse=True)
    d=((U[:,None,:]-pp[None,:,:])**2).sum(2); best=d.argmin(1)
    out=best[inv.ravel()].astype(np.uint8)
    return out.reshape(rgba.shape[:2])
def patch_gim(t,d):
    g=gim.GIM(d); img=g.rgba()
    new=texapply.apply(t,img)
    if (new==img).all(): return None
    ch=(new!=img).any(2)
    idx=g.index(); q=quant(g,new); idx[ch]=q[ch]; g.set_index(idx); return g.bytes()
def rebuild(b,repl,all9=False):
    es,(tbl,names,data)=ifat.parse(b)
    if not all9:
        pass
    out=bytearray(b[:data]); pos=0
    for i,e in enumerate(es):
        raw=b[data+e['off']:data+e['off']+e['cs']]
        if e['name'] in repl or (all9 and e['cs']!=e['rs']):
            nd=repl.get(e['name'],e['data'])
            raw=gzip.compress(nd,9,mtime=0) if e['cs']!=e['rs'] else nd
            struct.pack_into('<II',out,tbl+16*i+4,len(raw),len(nd))
        pos=(pos+63)//64*64
        out+=bytes(data+pos-len(out)); struct.pack_into('<I',out,tbl+16*i,pos); out+=raw; pos+=len(raw)
    pad=len(b)-len(out)
    if pad<0 and not all9: return rebuild(b,repl,True)
    if pad>0: out+=bytes(pad)
    else: out+=bytes((-len(out))%64)
    return bytes(out)
def build(ids=None):
    specs=[int(os.path.basename(p)[:-4]) for p in glob.glob(os.path.join(ROOT,'translation','tex','*.txt'))]
    if ids: specs=[s for s in specs if s in ids]
    per={}
    for t in specs:
        for a,n in G.get(str(t),[]):
            per.setdefault(a,{})[n]=t
    res={}
    for a,m in per.items():
        if a=='':
            for n,t in m.items():
                b=open(os.path.join(ROOT,'work','cmn',n),'rb').read(); nd=patch_gim(t,b)
                if nd: res[n.split('_',1)[1]]=nd; print(' tex bare',n,len(b),len(nd))
            continue
        path=os.path.join(ROOT,'work','cmn',a); b=open(path,'rb').read()
        es,_=ifat.parse(b); repl={}
        for e in es:
            if e['name'] in m:
                nd=patch_gim(m[e['name']],e['data'])
                if nd: repl[e['name']]=nd
        if repl:
            res[a.split('_',1)[1]]=rebuild(b,repl); print(' tex',a,len(repl),len(b),'->',len(res[a.split('_',1)[1]]))
    return res
if __name__=='__main__': build()
