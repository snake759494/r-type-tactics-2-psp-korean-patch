import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__))
import emu
from ppsspp_rpc import readmem
d=emu.dbg()
B=0x8d135e8
for k in range(9):
    a=B+k*0x298; r=readmem(d,a,0xe0)
    if r[:8]!=b'\xff'*8: continue
    hp,mx,fu,sp=struct.unpack_from('<ffff',r,0xc0); c=struct.unpack_from('<I',r,0xd0)[0]
    x,y=struct.unpack_from('<II',r,0x90)
    print(hex(a),'pos',(x,y),'hp %.1f/%.1f'%(hp,mx),'fuel %.1f sp %.1f cnt %d'%(fu,sp,c))
