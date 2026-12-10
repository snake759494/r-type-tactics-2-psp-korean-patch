"""Build the Korean ISO.  python tools/build.py [--partial]"""
import sys,os,re,json,glob,struct,shutil
sys.path.insert(0,os.path.dirname(__file__))
import eb,ebstr,extract_text as X,fat,ifat,mkpgf,isobuild
ROOT=eb.ROOT
SRC_ISO=os.path.join(ROOT,'R-Type Tactics II - Operation Bitter Chocolate (Japan) (v1.05).iso')
DST_ISO=os.path.join(ROOT,'R-Type Tactics II - Operation Bitter Chocolate (Korean).iso')
PARTIAL='--partial' in sys.argv
CMN=os.path.join(ROOT,'work','cmn')

def load_ko():
    ko={}
    for f in sorted(glob.glob(os.path.join(ROOT,'translation','batches','b??.json'))):
        kf=f[:-5]+'_ko.json'
        src=json.load(open(f,encoding='utf-8'))
        K=json.load(open(kf,encoding='utf-8')) if os.path.exists(kf) else {}
        for x in src:
            if x['id'] in K: ko[(x['id'][0],x['ja'])]=K[x['id']]
            elif not PARTIAL: raise SystemExit('missing '+x['id'])
    fx=os.path.join(ROOT,'translation','fix.json')   # manual overrides {"ja": "ko"}
    FIX=json.load(open(fx,encoding='utf-8')) if os.path.exists(fx) else {}
    return ko,FIX

# ---------- hangul -> kanji slot table
def ks_hangul():
    out=[]
    for hi in range(0xb0,0xc9):
        for lo in range(0xa1,0xff):
            try: out.append(bytes([hi,lo]).decode('euc-kr'))
            except: pass
    return out
def kanji_slots(exclude):
    """SJIS kanji codes (level 2 first, then level 1 backwards) not in 'exclude'"""
    sl=[]
    order=list(range(0x989f,0xeaa5))+list(range(0x9872,0x889e,-1))
    for c in order:
        hi,lo=c>>8,c&0xff
        if lo<0x40 or lo==0x7f or lo>0xfc: continue
        try: ch=bytes([hi,lo]).decode('cp932')
        except: continue
        if not ('一'<=ch<='鿿') or ch in exclude: continue
        sl.append((bytes([hi,lo]),ch))
    return sl
class Enc:
    def __init__(self,texts,pgfobj,uims):
        import collections
        used=set(c for t in texts for c in t if '一'<=c<='鿿')
        freq=collections.Counter(c for t in texts for c in t if '가'<=c<='힣')
        H=[h for h,n in freq.most_common()]
        good=[];ok=[]
        for sj,ch in kanji_slots(used):
            i=pgfobj.index(ord(ch))
            if i is None: continue
            g=pgfobj.glyph(i); l,t,w,h=g['left'],g['top'],g['w'],g['h']
            if not (l<=0 and t>=15 and l+w>=17 and t-h<=-2): continue
            pres=[x.index(ord(ch)) is not None for x in uims]
            if all(pres): good.append((sj,ch))
            elif pres[0] and pres[1]: ok.append((sj,ch))
        slots=good+ok
        assert len(slots)>=len(H),(len(slots),len(H))
        self.map={h:slots[i] for i,h in enumerate(H)}
        self.n_all3=min(len(good),len(H))
    def enc(self,t):
        out=bytearray()
        for c in t:
            if '가'<=c<='힣': out+=self.map[c][0]
            else: out+=c.encode('cp932')
        return bytes(out)

# ---------- EBOOT
def build_eboot(tr,E):
    b=bytearray(open(eb.EB,'rb').read())
    L=ebstr.inventory()
    R=[x for x in L if x['refs']]
    starts={x['off'] for x in R}
    # free intervals
    iv=[]
    for x in R:
        end=x['off']+x['len']+1
        nz=end
        while nz<len(b) and b[nz]==0: nz+=1
        lim=nz if nz in starts else min(nz,(end+3)&~3)
        iv.append([x['off'],lim])
    for s,e in iv: b[s:e]=bytes(e-s)
    iv.sort(); merged=[]
    for s,e in iv:
        if merged and s<=merged[-1][1]: merged[-1][1]=max(merged[-1][1],e)
        else: merged.append([s,e])
    free=[[(s+3)&~3,e] for s,e in merged]
    want={}
    for x in R:
        want.setdefault(E.enc(tr(x['ja'])),[]).extend(x['refs'])
    total=sum(len(k)+1 for k in want); cap=sum(e-s for s,e in free)
    print('eboot strings',len(want),'bytes',total,'space',cap)
    for data,refs in sorted(want.items(),key=lambda kv:-len(kv[0])):
        n=len(data)+1
        best=None
        for f in free:
            if f[1]-f[0]>=n and (best is None or f[1]-f[0]<best[1]-best[0]): best=f
        if best is None: raise SystemExit('EBOOT string space exhausted')
        at=best[0]; b[at:at+len(data)]=data; b[at+len(data)]=0
        best[0]=(at+n+3)&~3
        for r in refs: struct.pack_into('<I',b,r,eb.o2v(at))
    # unreferenced strings: in place
    for x in L:
        if not x['refs'] and x['ja'] in ('地球サイド','アイレムソフト'):
            d=E.enc(tr(x['ja']))
            assert len(d)<=x['cap'],x['ja']
            b[x['off']:x['off']+x['cap']]=d+bytes(x['cap']-len(d))
    import ebnames; ebnames.apply(b,lambda t:E.enc(t))
    return bytes(b)

# ---------- CFG / CHAP BIN (in place)
def build_cfg(path,tr,E):
    b=bytearray(open(path,'rb').read())
    for o,t in X.cfg_strings(path):
        n=len(t.encode('cp932'))
        d=E.enc(tr(t))
        if len(d)>n:
            print('  CFG overflow, truncated:',os.path.basename(path),hex(o)); d=d[:n]
        b[o:o+n]=d+bytes(n-len(d))
    return bytes(b)

def main():
    ko,FIX=load_ko()
    def tr_e(j): return FIX.get(j,ko.get(('e',j),j))
    def tr_c(j): return FIX.get(j,ko.get(('c',j),j))
    pgfpath=glob.glob(os.path.join(CMN,'*_DFHMGW7.PGF'))[0]
    import pgf
    P=pgf.PGF(open(pgfpath,'rb').read())
    texts=[tr_e(x['ja']) for x in ebstr.inventory() if x['refs']]
    cfgs=X.cfg_files()
    texts+=[tr_c(t) for f in cfgs for o,t in X.cfg_strings(f)]
    import uimg
    UN=('UIMG0','UIMG1','UIMG1S')
    U={n:uimg.UIM(open(glob.glob(os.path.join(CMN,'*_%s.BIN'%n))[0],'rb').read()) for n in UN}
    E=Enc(texts,P,[U[n] for n in UN])
    print('hangul used',len(E.map),'in all atlases',E.n_all3)
    repl={ord(E.map[h][1]):h for h in E.map}
    newfiles={}; rows={}
    newfiles[os.path.basename(pgfpath).split('_',1)[1]]=mkpgf.build(P.d,repl,rows)
    for n in UN:
        for u,r in rows.items(): U[n].put(u,r)
        newfiles[n+'.BIN']=U[n].bytes()
    import texbuild
    newfiles.update(texbuild.build())
    for f in cfgs: newfiles[os.path.basename(f).split('_',1)[1]]=build_cfg(f,tr_c,E)
    ebo=build_eboot(tr_e,E)
    os.makedirs(os.path.join(ROOT,'work','out'),exist_ok=True)
    open(os.path.join(ROOT,'work','out','EBOOT.BIN'),'wb').write(ebo)
    json.dump({h:E.map[h][1] for h in E.map},open(os.path.join(ROOT,'work','out','hangul_map.json'),'w',encoding='utf-8'),ensure_ascii=False)
    # ---- ISO
    iso=isobuild.Iso(SRC_ISO,DST_ISO)
    print('EBOOT',iso.replace('/PSP_GAME/SYSDIR/EBOOT.BIN',ebo))
    md=os.path.join(ROOT,'work','out','movie')
    if os.path.isdir(md):
        for fn in sorted(os.listdir(md)):
            print('MOVIE',fn,iso.replace('/PSP_GAME/USRDIR/PSMF/'+fn,open(os.path.join(md,fn),'rb').read()))
    _,_,_,dat_lba,dat_size=iso.find('/PSP_GAME/USRDIR/CMN/CMN.DAT')
    F=bytearray(iso.read('/PSP_GAME/USRDIR/CMN/CMN.FAT'))
    ents=fat.entries(fat.FAT)
    offs=sorted(e[1] for e in ents)+[dat_size]
    import bisect
    over=[]
    for i,(eo,off,sz,z,nm) in enumerate(ents):
        key='%04d_%s'%(i,nm)
        if nm not in newfiles: continue
        d=newfiles[nm]
        nxt=offs[bisect.bisect_right(offs,off)]
        if len(d)>nxt-off: over.append((eo,nm,d)); continue
        iso.f.seek(dat_lba*2048+off); iso.f.write(d)
        struct.pack_into('<I',F,eo+4,len(d))
        print(' CMN',nm,sz,'->',len(d))
    if over:
        crc=iso.read('/PSP_GAME/USRDIR/CMN/CMN.CRC')
        pos=(dat_size+2047)//2048*2048
        for eo,nm,d in over:
            iso.f.seek(dat_lba*2048+pos); iso.f.write(d)
            struct.pack_into('<II',F,eo,pos,len(d)); print(' CMN+',nm,len(d),'@',pos)
            pos=(pos+len(d)+2047)//2048*2048
        dl,dln,roff,_,_=iso.find('/PSP_GAME/USRDIR/CMN/CMN.DAT')
        iso._set_rec(dl,roff,dat_lba,pos)
        iso.end=max(iso.end,dat_lba*2048+pos)
        for pth,dd in (('/PSP_GAME/USRDIR/CMN/CMN.FAT',bytes(F)),('/PSP_GAME/USRDIR/CMN/CMN.CRC',crc)):
            a,b_,r_,_,_=iso.find(pth); nl=iso._append(dd); iso._set_rec(a,r_,nl,len(dd))
        print(' CMN.DAT extended to',pos)
    else:
        iso.replace('/PSP_GAME/USRDIR/CMN/CMN.FAT',bytes(F))
    iso.close()
    print('built',DST_ISO)
if __name__=='__main__': main()
