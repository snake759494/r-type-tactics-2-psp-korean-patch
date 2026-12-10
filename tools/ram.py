import sys,os,base64
sys.path.insert(0,os.path.dirname(__file__))
import emu
from ppsspp_rpc import readmem
d=emu.dbg()
cmd=sys.argv[1]
if cmd=='dump':
    open(sys.argv[2],'wb').write(readmem(d,0x08800000,0x1800000))
elif cmd=='w16':
    import struct
    for a in sys.argv[3:]:
        d.call('memory.write',address=int(a,16),base64=base64.b64encode(struct.pack('<H',int(sys.argv[2]))).decode())
