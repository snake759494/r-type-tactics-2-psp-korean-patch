import json,glob,sys
src=[x for f in sorted(glob.glob('translation/batches/b??.json')) for x in json.load(open(f,encoding='utf-8'))]
ko={}
for f in glob.glob('translation/batches/b*_ko.json'): ko.update(json.load(open(f,encoding='utf-8')))
D={}
for it in src: D.setdefault(it['ja'],ko.get(it['id']))
import unicodedata
def nz(x): return unicodedata.normalize('NFKC',x).replace('Ⅱ','II').replace(' ','')
N={}
for k,v in D.items(): N.setdefault(nz(k),v)
def look(q):
    if q in D: return [(q,D[q])]
    return [(k,v) for k,v in D.items() if q in k and len(k)<len(q)+8][:4]
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for q in sys.argv[1:]: print(q,'=>',look(q))
