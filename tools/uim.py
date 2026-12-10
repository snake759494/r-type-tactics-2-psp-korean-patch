"""UIM glyph atlas (UIMG0 8bpp / UIMG1, UIMG1S 4bpp), PSP-swizzled pages."""
import struct,numpy as np
def unswizzle(buf,wbytes,h):
    # PSP swizzle: blocks of 16 bytes x 8 rows
    a=np.frombuffer(buf,np.uint8)[:wbytes*h]
    bw=wbytes//16
    a=a.reshape(h//8,bw,8,16).transpose(0,2,1,3).reshape(h,wbytes)
    return a
def swizzle(a):
    h,wbytes=a.shape; bw=wbytes//16
    return a.reshape(h//8,8,bw,16).transpose(0,2,1,3).reshape(-1).tobytes()
