import json,glob,sys,difflib,unicodedata
N=lambda s:unicodedata.normalize('NFKC',s).strip()
D={}
for p in glob.glob('translation/batches/b??.json'):
    K=json.load(open(p[:-5]+'_ko.json',encoding='utf-8'))
    for e in json.load(open(p,encoding='utf-8')):
        j=N(e.get('ja','')); k=K.get(e['id'])
        if 0<len(j)<=20 and '\n' not in j and isinstance(k,str): D.setdefault(j,N(k))
keys=list(D)
t=sys.argv[1]; out=[]
for i,l in enumerate(open('work/jp/%s.txt'%t,encoding='utf-8').read().split('\n')):
    l=N(l)
    if not l: continue
    if l.startswith('='): out.append('s%d|%s'%(i,l[1:])); continue
    m=difflib.get_close_matches(l,keys,1,0.6)
    k=D[m[0]] if m else '??'+l
    out.append('s%d|%s'%(i,k)); sys.stdout.buffer.write(('%d %s -> %s %s\n'%(i,l,m[0] if m else '-',k)).encode('utf-8'))
open('translation/tex/%s.txt'%t,'w',encoding='utf-8').write('\n'.join(x+'|blk h11' for x in out)+'\n')
