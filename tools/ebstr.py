"""inventory of Japanese strings in EBOOT data area with their pointer refs"""
import sys,os,re,json,collections
sys.path.insert(0,os.path.dirname(__file__)); import eb
import numpy as np
JP=re.compile('[぀-ヿ一-鿿！-～]')
def inventory():
    b=open(eb.EB,'rb').read(); a=eb.words(b)
    DATA0=0x2100d4
    # NUL-delimited chunks
    out=[]; o=DATA0; n=len(b)
    idx=collections.defaultdict(list)
    vals,cnt=np.unique(a,return_counts=True)
    pos={}
    lo,hi=eb.o2v(DATA0),eb.o2v(n)
    sel=(a>=lo)&(a<hi)
    for i in np.nonzero(sel)[0]: idx[int(a[i])].append(0x54+4*int(i))
    for m in re.finditer(rb'[^\0]+',b[DATA0:]):
        s=m.group(); st=DATA0+m.start()
        try: t=s.decode('cp932')
        except: continue
        if not JP.search(t): continue
        if any(ord(c)<0x20 and c!='\n' for c in t): continue
        # sanity: must be mostly printable, few odd chars
        end=st+len(s)
        slot=end+1
        while slot<n and b[slot]==0: slot+=1
        refs=idx.get(eb.o2v(st),[])
        out.append(dict(off=st,len=len(s),cap=slot-st-1,refs=refs,ja=t))
    return out
if __name__=='__main__':
    L=inventory()
    print(len(L), sum(1 for x in L if x['refs']), sum(1 for x in L if len(x['refs'])>1))
    nr=[x for x in L if not x['refs']]
    print('noref',len(nr))
    for x in nr[:40]: print(hex(x['off']),x['ja'][:50].replace('\n','/'))
