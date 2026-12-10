import struct,os,re,sys
sys.path.insert(0,os.path.dirname(__file__))
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EB=os.path.join(ROOT,'work','eboot_plain.bin')
BASE=0x8900000-0x54
def o2v(o): return o+BASE
def v2o(v): return v-BASE
def words(b):
    import numpy as np
    a=np.frombuffer(b[0x54:0x54+((len(b)-0x54)//4)*4],dtype='<u4')
    return a
