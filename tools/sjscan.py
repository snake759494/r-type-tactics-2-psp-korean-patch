import re,sys
def scan(b,minlen=2):
    out=[]
    for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n])+',b):
        s=m.group()
        try: t=s.decode('cp932')
        except: continue
        if len(re.findall('[぀-ヿ一-鿿]',t))>=minlen: out.append((m.start(),t))
    return out
if __name__=='__main__':
    b=open(sys.argv[1],'rb').read()
    for o,t in scan(b): print(hex(o),repr(t))
