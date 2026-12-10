import struct,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAT=os.path.join(ROOT,'work/iso/PSP_GAME/USRDIR/CMN/CMN.FAT')
DAT=os.path.join(ROOT,'work/iso/PSP_GAME/USRDIR/CMN/CMN.DAT')
def entries(fat=None):
    F=open(fat or FAT,'rb').read()
    out=[];o=0x100
    while o+16<=len(F):
        off,sz,z,no=struct.unpack_from('<4I',F,o)
        if no<0x100 or no>=len(F): break
        nm=F[no:F.index(b'\0',no)].decode('latin1')
        out.append((o,off,sz,z,nm)); o+=16
    return out
if __name__=='__main__':
    E=entries(); print(len(E))
    for e in E: print(hex(e[0]),hex(e[1]),e[2],e[3],e[4])
