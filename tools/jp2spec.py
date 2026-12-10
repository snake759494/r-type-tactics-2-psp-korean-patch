import sys,os,json;sys.path.insert(0,'tools');import jk
sys.stdout.reconfigure(encoding='utf-8')
t=sys.argv[1]; L=[l.rstrip('\n') for l in open('work/jp/%s.txt'%t,encoding='utf-8')]
out=[];miss=[]
for i,j in enumerate(L):
    if not j or j=='-': continue
    k=jk.D.get(j) or jk.N.get(jk.nz(j))
    import unicodedata
    pre='s' if '--fine' in sys.argv else ''
    suf=('|'+sys.argv[sys.argv.index('--opt')+1]) if '--opt' in sys.argv else ''
    out.append('%s%d|%s%s'%(pre,i,unicodedata.normalize('NFKC',k) if k else '??'+j,suf)); 
    if not k: miss.append((i,j))
p='translation/tex/%s.txt'%t
if not os.path.exists(p) or '--force' in sys.argv: open(p,'w',encoding='utf-8').write('\n'.join(out)+'\n')
print(len(out),'miss',miss)
