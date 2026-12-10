"""check a translated batch: python tools/check.py translation/batches/bNN.json  (reads bNN_ko.json)"""
import sys,json,re,os
CODE=re.compile(r'\$[0-9a-zA-Z][0-9a-zA-Z]')
def width(line):
    line=CODE.sub('',line); return sum(1 if ord(c)<0x80 else 2 for c in line)
def ks(c):
    try: return len(c.encode('euc-kr'))==2
    except: return False
def badchar(c):
    o=ord(c)
    if 0xac00<=o<=0xd7a3: return not ks(c)
    if o<0x80: return c in '\\'
    if c=='・': return False
    if 0x3040<=o<=0x30ff or 0x4e00<=o<=0x9fff or 0x3400<=o<=0x4dbf or 0xf900<=o<=0xfaff: return True
    if 0xff61<=o<=0xff9f: return True
    try: c.encode('cp932'); return False
    except: return True
def check(src,ko):
    errs=[]
    for x in src:
        k=x['id']
        if k not in ko: errs.append((k,'missing')); continue
        t=ko[k]; j=x['ja']
        if not isinstance(t,str): errs.append((k,'not str')); continue
        if t==j and not re.search('[぀-ヿ一-鿿]',j): continue
        if CODE.findall(t)!=CODE.findall(j): errs.append((k,'codes differ %s vs %s'%(CODE.findall(j),CODE.findall(t))))
        bc=sorted(set(c for c in t if badchar(c)))
        if bc: errs.append((k,'bad chars '+''.join(bc)))
        jl=j.split('\n'); tl=t.split('\n')
        if len(jl)!=len(tl): errs.append((k,'line count %d->%d'%(len(jl),len(tl))))
        else:
            for i,(a,b) in enumerate(zip(jl,tl)):
                if width(b)>max(width(a),4): errs.append((k,'line %d width %d > %d'%(i,width(b),width(a))))
        if 'max' in x:
            n=sum(1 if ord(c)<0x80 else 2 for c in t)
            if n>x['max']: errs.append((k,'bytes %d > max %d'%(n,x['max'])))
    return errs
if __name__=='__main__':
    p=sys.argv[1]; src=json.load(open(p,encoding='utf-8'))
    kp=p[:-5]+'_ko.json'
    ko=json.load(open(kp,encoding='utf-8')) if os.path.exists(kp) else {}
    e=check(src,ko)
    sys.stdout.reconfigure(encoding='utf-8')
    for k,m in e: print(k,m)
    print('errors',len(e),'of',len(src))
