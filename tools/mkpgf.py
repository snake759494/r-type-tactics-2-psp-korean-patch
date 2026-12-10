"""Rebuild DFHMGW7.PGF with Hangul glyphs drawn over chosen kanji slots (tables unchanged)."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__)); import pgf,hfont
from pgf import BitWriter,bits_get,rle
FONT=os.path.join(hfont.ROOT,'NanumSquareNeo-eHv.ttf')
def cell(ch):
    """18x17 cell (baseline row 15), hangul ink in cols 0..16"""
    r=hfont.render(ch,size=17,font=FONT,cellw=17)
    return [row+[0] for row in r]
def boxed(cellrows,og):
    l,t,w,h=og['left'],og['top'],og['w'],og['h']
    return [[cellrows[15-t+y][l+x] if 0<=15-t+y<17 and 0<=l+x<18 else 0 for x in range(w)] for y in range(h)]
def glyph_bits(rows,p,og):
    left,top=og['left'],og['top']
    h=len(rows); w=len(rows[0])
    bw=BitWriter()
    bw.put(0,14); bw.put(w,7); bw.put(h,7); bw.put(left&127,7); bw.put(top&127,7)
    f=(og['flags']&0x3c)|1            # keep original metric indexing, horizontal rows
    bw.put(f,6)
    bw.put(0,2); bw.put(0,2); bw.put(0,3); bw.put(0,9)
    for flag,tab,key in ((4,p.dim,'dim'),(8,p.xadj,'xadj'),(16,p.yadj,'yadj'),(32,p.adv,'adv')):
        pair=tuple(og[key])
        if f&flag: bw.put([tuple(t) for t in tab].index(pair),8)
        else: bw.put(pair[0]&0xffffffff,32); bw.put(pair[1]&0xffffffff,32)
    for nb in rle([v for r in rows for v in r]): bw.put(nb,4)
    size=(len(bw.bits)+7)//8
    for i in range(14): bw.bits[i]=(size>>i)&1
    bw.pad32(); return bw.bytes()
def build(orig,repl,out_rows=None):
    """repl: {unicode_codepoint: hangul_char}; out_rows receives {u: boxed rows}"""
    p=pgf.PGF(orig); h=p.h
    newg={}
    for u,ch in repl.items():
        gi=p.index(u); assert gi is not None,hex(u)
        og=p.glyph(gi); rows=boxed(cell(ch),og)
        if out_rows is not None: out_rows[u]=rows
        newg[gi]=glyph_bits(rows,p,og)
    data=bytearray(); ptrs=[]; cache={}
    for i in range(h['cplen']):
        if i in newg: blob=newg[i]
        else:
            st=p.cptr[i]
            if st in cache: ptrs.append(cache[st]); continue
            g=p.glyph(i); nb=g['bits_end']-st*32
            nbytes=((nb+31)//32)*4
            blob=bytes(p.fd[st*4:st*4+nbytes])
        ptrs.append(len(data)//4)
        if i not in newg: cache[p.cptr[i]]=ptrs[-1]
        data+=blob
    cpbpe=max(h['cpbpe'],(len(data)//4).bit_length())
    def table(vals,bpe):
        bw=BitWriter()
        for v in vals: bw.put(v,bpe)
        bw.pad32(); return bw.bytes()
    hdr=bytearray(orig[:p.fdoff])
    # locate cptr table start = fdoff - len(old cptr table)
    old_cp=((h['cplen']*h['cpbpe']+31)&~31)//8
    pre=hdr[:p.fdoff-old_cp]
    struct.pack_into('<i',pre,8+5*4,cpbpe)
    return bytes(pre)+table(ptrs,cpbpe)+bytes(data)
if __name__=='__main__':
    import glob,time
    src=glob.glob(os.path.join(hfont.ROOT,'work','cmn','*DFHMGW7.PGF'))[0]
    o=open(src,'rb').read(); t=time.time()
    n=build(o,{ord('漢'):'한',ord('字'):'글'})
    print(len(o),len(n),time.time()-t)
    p=pgf.PGF(n); g=p.glyph(p.index(ord('漢'))); print(g['w'],g['h'],g['adv'])
    g=p.glyph(p.index(ord('あ'))); print(g['w'],g['h'],g['adv'])
