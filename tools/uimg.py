"""UIM glyph atlas (UIMG0: 4bpp; UIMG1/UIMG1S: two 2-bit layers in a 4bpp texture), 256 px wide."""
import struct,numpy as np
class UIM:
    def __init__(self,d):
        self.d=bytearray(d)
        h=self.h=struct.unpack_from('<8I',d)
        self.type=h[3]; self.l1,self.l2,self.rec,self.dat=h[4],h[5],h[6],h[7]
        self.L1=struct.unpack_from('<%dH'%((self.l2-self.l1)//2),d,self.l1)
        self.L2=struct.unpack_from('<%dH'%((self.rec-self.l2)//2),d,self.l2)
        t=np.frombuffer(bytes(d[self.dat:]),np.uint8)
        self.px=np.stack([t&15,t>>4],1).reshape(-1,256).copy()
    def index(self,u):
        b=u>>5
        if b>=len(self.L1) or self.L1[b]==0xffff: return None
        i=self.L2[self.L1[b]*32+(u&31)]
        return None if i==0xffff else i
    def pos(self,i):
        a,b,c=struct.unpack_from('<3I',self.d,self.rec+12*i)
        return b&0xff, ((a&0x3f)<<8)|((b>>8)&0xff), (a>>6)&1
    def put(self,u,rows):
        """rows: h x w values 0..15 (same box as the PGF glyph of u)"""
        i=self.index(u)
        if i is None: return False
        x,y,layer=self.pos(i)
        r=np.array(rows,np.uint8); h,w=r.shape
        reg=self.px[y:y+h,x:x+w]
        if self.type==1: reg[:,:]=r
        else:
            v=(r.astype(np.int32)*3+7)//15
            m=3<<(2*layer)
            reg[:,:]=((reg.astype(np.int32)&(15^m))|(v<<(2*layer))).astype(np.uint8)
        return True
    def bytes(self):
        p=self.px.reshape(-1,2)
        return bytes(self.d[:self.dat])+((p[:,0]|(p[:,1]<<4)).astype(np.uint8)).tobytes()
