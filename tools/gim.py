"""GIM texture read/write (index4/index8/RGBA8888/5650/5551/4444, swizzled or not)."""
import struct,numpy as np
MAGIC=b'MIG.00.1PSP\0'
def _chunks(b,start,end):
    p=start
    while p+16<=end:
        kind,_,size,nxt,data=struct.unpack_from('<HHIII',b,p)
        if size<16 or p+size>end: return
        yield kind,p,size,data
        p+=size
def _find(b,kind):
    st=[(16,len(b))]
    while st:
        s,e=st.pop()
        for k,p,size,data in _chunks(b,s,e):
            if k==kind: return p,size,data
            if k in (2,3): st.append((p+16,p+size))
def unswz(raw,pitch,rows):
    a=np.frombuffer(raw,np.uint8)[:pitch*rows]
    return a.reshape(rows//8,pitch//16,8,16).transpose(0,2,1,3).reshape(rows,pitch)
def swz(a):
    rows,pitch=a.shape
    return a.reshape(rows//8,8,pitch//16,16).transpose(0,2,1,3).reshape(-1)
class GIM:
    def __init__(self,b):
        assert b[:12]==MAGIC
        self.b=bytearray(b)
        p,size,data=_find(b,4); h=p+16
        (hs,_,fmt,order,w,hgt,bpp,pa,ha)=struct.unpack_from('<9H',b,h)
        self.fmt,self.order,self.w,self.h=fmt,order,w,hgt
        self.bpp={0:16,1:16,2:16,3:32,4:4,5:8}[fmt]
        self.pitch=((w*self.bpp//8+pa-1)//pa)*pa
        self.rows=((hgt+ha-1)//ha)*ha
        if order: self.rows=(self.rows+7)//8*8; self.pitch=(self.pitch+15)//16*16
        self.poff=p+data+struct.unpack_from('<I',b,h+0x1c)[0]
        raw=bytes(b[self.poff:self.poff+self.pitch*self.rows])
        self.raw=unswz(raw,self.pitch,self.rows).copy() if order else np.frombuffer(raw,np.uint8).reshape(self.rows,self.pitch).copy()
        self.pal=None
        q=_find(b,5)
        if q:
            pp,ps,pd=q; ph=pp+16
            pfmt=struct.unpack_from('<H',b,ph+4)[0]; n=struct.unpack_from('<H',b,ph+8)[0]
            off=pp+pd+struct.unpack_from('<I',b,ph+0x1c)[0]
            self.pfmt=pfmt; self.poff_pal=off; self.npal=(pp+ps-off)//(4 if pfmt==3 else 2)
            self.pal=self._decode_colors(bytes(b[off:pp+ps]),pfmt)
    @staticmethod
    def _decode_colors(d,fmt):
        if fmt==3: return np.frombuffer(d[:len(d)//4*4],np.uint8).reshape(-1,4).copy()
        v=np.frombuffer(d[:len(d)//2*2],'<u2').astype(np.uint32)
        if fmt==0: r,g,bb,a=(v&31)*255//31,((v>>5)&63)*255//63,((v>>11)&31)*255//31,np.full_like(v,255)
        elif fmt==1: r,g,bb,a=(v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31,(v>>15)*255
        else: r,g,bb,a=(v&15)*17,((v>>4)&15)*17,((v>>8)&15)*17,(v>>12)*17
        return np.stack([r,g,bb,a],1).astype(np.uint8)
    def index(self):
        """pixel indices (h,w) for indexed formats"""
        if self.bpp==8: return self.raw[:self.h,:self.w].copy()
        if self.bpp==4:
            a=self.raw; px=np.stack([a&15,a>>4],2).reshape(self.rows,-1); return px[:self.h,:self.w].copy()
    def rgba(self):
        if self.fmt in (4,5): return self.pal[self.index()]
        if self.fmt==3: return self.raw.reshape(self.rows,-1,4)[:self.h,:self.w].copy()
        v=self.raw.view('<u2').astype(np.uint32)[:self.h,:self.w]
        return self._decode_colors(v.astype('<u2').tobytes(),self.fmt).reshape(self.h,self.w,4)
    def set_index(self,idx):
        idx=np.asarray(idx,np.uint8)
        if self.bpp==8: self.raw[:self.h,:self.w]=idx
        else:
            full=np.stack([self.raw&15,self.raw>>4],2).reshape(self.rows,-1)
            full[:self.h,:self.w]=idx
            self.raw=(full[:,0::2]|(full[:,1::2]<<4)).astype(np.uint8)
    def set_rgba(self,img):
        assert self.fmt==3
        r=self.raw.reshape(self.rows,-1,4); r[:self.h,:self.w]=img; self.raw=r.reshape(self.rows,-1)
    def set_palette(self,pal):
        assert self.pfmt==3
        n=min(len(pal),self.npal); self.b[self.poff_pal:self.poff_pal+4*n]=np.asarray(pal,np.uint8)[:n].tobytes(); self.pal=self._decode_colors(bytes(self.b[self.poff_pal:self.poff_pal+4*self.npal]),3)
    def bytes(self):
        raw=swz(self.raw) if self.order else self.raw.reshape(-1)
        b=bytearray(self.b); b[self.poff:self.poff+len(raw)]=raw.tobytes(); return bytes(b)
