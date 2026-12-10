"""Build translation sources: translation/src_eboot.json, src_cfg.json and batches."""
import sys,os,re,json,glob
sys.path.insert(0,os.path.dirname(__file__)); import ebstr,sjscan,eb
ROOT=eb.ROOT
CODE=re.compile(r'\$[0-9a-zA-Z][0-9a-zA-Z]')
def width(line):
    line=CODE.sub('',line)
    return sum(1 if ord(c)<0x80 else 2 for c in line)
def widths(t): return [width(l) for l in t.split('\n')]
SKIP=re.compile(r'^[０-９，：あ]+$')
def eboot_items():
    L=ebstr.inventory()
    R=[x for x in L if x['refs'] or x['ja'] in ('地球サイド','アイレムソフト')]
    seen={};items=[]
    for x in R:
        if SKIP.match(x['ja']): continue
        if re.search('[｡-ﾟ]',x['ja']): continue
        if x['ja'] not in seen:
            seen[x['ja']]=len(items); items.append(dict(id='e%05d'%len(items),ja=x['ja'],w=widths(x['ja'])))
    return items
def cfg_files():
    return sorted(glob.glob(os.path.join(ROOT,'work','cmn','*_CHAP000?.CFG'))+glob.glob(os.path.join(ROOT,'work','cmn','*_ONLINE0?00.CFG'))+glob.glob(os.path.join(ROOT,'work','cmn','*_CHAP000?.BIN')))
def pool_start(b):
    """CFG string pool = trailing run of NUL-separated text tokens"""
    end=len(b)
    while end and b[end-1]==0: end-=1
    toks=b[:end].split(b'\0'); pos=end; start=end
    for t in reversed(toks):
        pos-=len(t)
        if t:
            try: u=t.decode('cp932')
            except: break
            if any(ord(c)<0x20 and c!='\n' for c in u) or any(0xff61<=ord(c)<=0xff9f for c in u): break
            if not (JPC.search(u) or re.fullmatch(r'[\x20-\x7e]+',u)): break
            start=pos
        pos-=1
    return start
JPC=re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
def cfg_strings(path):
    b=open(path,'rb').read()
    lo=pool_start(b) if path.endswith('.CFG') else 0
    out=[]
    for o,t in sjscan.scan(b[lo:],1):
        o+=lo
        if o and b[o-1]!=0: continue
        if b[o+len(t.encode('cp932'))]!=0: continue
        out.append((o,t))
    return out
def cfg_items():
    seen={};items=[]
    for f in cfg_files():
        b=open(f,'rb').read()
        for o,t in cfg_strings(f):
            n=len(t.encode('cp932'))
            if t in seen: items[seen[t]]['max']=min(items[seen[t]]['max'],n); continue
            seen[t]=len(items); items.append(dict(id='c%04d'%len(items),ja=t,w=widths(t),max=n))
    return items
if __name__=='__main__':
    E=eboot_items(); C=cfg_items()
    os.makedirs(os.path.join(ROOT,'translation','batches'),exist_ok=True)
    json.dump(E,open(os.path.join(ROOT,'translation','src_eboot.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    json.dump(C,open(os.path.join(ROOT,'translation','src_cfg.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(len(E),sum(len(x['ja']) for x in E),len(C),sum(len(x['ja']) for x in C))
