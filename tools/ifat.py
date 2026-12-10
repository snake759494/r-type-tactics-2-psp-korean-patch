"""inner 'FAT ' archive: hdr@0xF0 (0, tbl, names, data); entries (off, csize, rsize, nameoff); gzip if csize!=rsize"""
import struct,gzip,zlib
def parse(b):
    _,tbl,names,data=struct.unpack_from('<4I',b,0xf0)
    n=(names-tbl)//16
    out=[]
    for i in range(n):
        off,cs,rs,no=struct.unpack_from('<4I',b,tbl+16*i)
        nm=b[no:b.index(b'\0',no)].decode('latin1')
        raw=b[data+off:data+off+cs]
        if raw[:2]==b'\x1f\x8b': raw=gzip.decompress(raw)
        out.append(dict(name=nm,off=off,cs=cs,rs=rs,data=raw))
    return out,(tbl,names,data)
