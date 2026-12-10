"""SSD sprite definitions: texture id list + sprite rects."""
import struct
def parse(d):
    if d[:4]!=b'SSDD': return None
    texs=[]; o=0x1c
    assert d[0x18:0x1c]==b'TEX_'
    o=0x1c
    while o<0x38:
        v=struct.unpack_from('<H',d,o)[0]
        if v==0xffff: break
        texs.append(v); o+=2
    recs=[]; o=0x80
    while o+0x14<=len(d):
        a,sid,ff,slot,x,y,w,h=struct.unpack_from('<HHHH4H',d,o)
        if ff!=0xffff: break
        recs.append(dict(slot=slot,tex=texs[slot] if slot<len(texs) else None,x=x,y=y,w=w,h=h))
        o+=0x48
    return texs,recs
