import os,sys
sys.path.insert(0,os.path.dirname(__file__)); import fat
D=open(fat.DAT,'rb')
out=os.path.join(fat.ROOT,'work','cmn')
os.makedirs(out,exist_ok=True)
for i,(o,off,sz,z,nm) in enumerate(fat.entries()):
    D.seek(off); open(os.path.join(out,'%04d_%s'%(i,nm or 'noname')),'wb').write(D.read(sz))
