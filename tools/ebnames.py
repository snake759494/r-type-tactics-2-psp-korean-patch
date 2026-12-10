# 포인터 참조가 없는(코드 직접참조) 기본 이름 테이블 등: 제자리 치환
import re
import json,os
N=json.load(open(os.path.join(os.path.dirname(__file__),'..','translation','ebnames.json'),encoding='utf-8'))

def apply(b,enc):
    n=0
    for ja,ko in N.items():
        p=ja.encode('cp932')+b'\0'
        for m in re.finditer(re.escape(p),bytes(b)):
            s=m.start(); e=m.end()-1
            if s and b[s-1] not in (0,0xff,0xf3) and s%4: continue
            while e<len(b) and b[e]==0: e+=1
            cap=e-s-1
            d=enc(ko)
            if len(d)>cap: print('  NAME too long',ja,len(d),cap); continue
            b[s:e]=d+bytes(e-s-len(d)); n+=1
    print('  names in place',n)
