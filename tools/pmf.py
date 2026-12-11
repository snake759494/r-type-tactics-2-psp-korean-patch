import struct,re
def parse(d):
    segs=[]; pos=2048
    while pos<len(d):
        p=pos+14+(d[pos+13]&7)
        while p<pos+2048 and d[p:p+3]==b'\x00\x00\x01':
            sid=d[p+3]; L=struct.unpack('>H',d[p+4:p+6])[0]
            if sid==0xE0:
                hl=d[p+8]; s=p+9+hl; segs.append((s,p+6+L-s))
            p+=6+L
        pos+=2048
    return segs
def es(d,segs): return b''.join(d[s:s+l] for s,l in segs)
def nals(e):
    return [(m.start(),e[m.end()]&31) for m in re.finditer(b'\x00\x00\x01',e)]
class BR:
    def __init__(s,b):
        b=bytes(b); o=bytearray(); i=0
        while i<len(b):
            if i+2<len(b) and b[i]==0 and b[i+1]==0 and b[i+2]==3: o+=b'\0\0'; i+=3
            else: o.append(b[i]); i+=1
        s.b=o; s.p=0
    def u(s,n):
        v=0
        for _ in range(n): v=(v<<1)|((s.b[s.p>>3]>>(7-(s.p&7)))&1); s.p+=1
        return v
    def ue(s):
        z=0
        while s.u(1)==0: z+=1
        return (1<<z)-1+s.u(z)
    def se(s):
        v=s.ue(); return (v+1)//2 if v&1 else -(v//2)
def sps(b):
    r=BR(b); pr=r.u(8); r.u(8); lv=r.u(8); r.ue()
    l2fn=r.ue()+4; poc=r.ue(); x={}
    if poc==0: x['l2poc']=r.ue()+4
    nref=r.ue(); r.u(1); w=r.ue(); h=r.ue(); fmo=r.u(1)
    return dict(profile=pr,level=lv,l2fn=l2fn,poc=poc,nref=nref,mbw=w+1,mbh=h+1,frame_mbs_only=fmo,**x)
def pps(b):
    r=BR(b); r.ue(); r.ue(); return dict(cabac=r.u(1))
def rbsp(b):
    o=bytearray(); i=0
    while i<len(b):
        if i+2<len(b) and b[i]==0 and b[i+1]==0 and b[i+2]==3: o+=b'\0\0'; i+=3
        else: o.append(b[i]); i+=1
    return bytes(o)
def ebsp(b):
    o=bytearray(); z=0
    for x in b:
        if z>=2 and x<=3: o.append(3); z=0
        o.append(x); z=z+1 if x==0 else 0
    return bytes(o)
class BW:
    def __init__(s): s.bits=[]
    def u(s,n,v): s.bits+= [(v>>(n-1-i))&1 for i in range(n)]
    def ue(s,v):
        v+=1; n=v.bit_length(); s.u(n-1,0); s.u(n,v)
    def se(s,v): s.ue(2*v-1 if v>0 else -2*v)
    def bytes(s):
        b=s.bits+[1]; b+= [0]*((-len(b))%8)
        return bytes(int(''.join(map(str,b[i:i+8])),2) for i in range(0,len(b),8))
def sps_full(b):
    r=BR(b); pr=r.u(8); r.u(8); r.u(8); r.ue()
    if pr in (100,110,122,244,44,83,86,118,128): raise ValueError('high')
    l2fn=r.ue()+4; poc=r.ue(); x={}
    if poc==0: x['l2poc']=r.ue()+4
    elif poc==1: raise ValueError('poc1')
    nref=r.ue(); r.u(1); w=r.ue(); h=r.ue()
    return dict(l2fn=l2fn,poc=poc,mbs=(w+1)*(h+1),**x)
def pps_full(b):
    r=BR(b); r.ue(); r.ue(); cab=r.u(1); r.u(1); ng=r.ue()
    assert ng==0
    nref0=r.ue(); r.ue(); wp=r.u(1); r.u(2); r.se(); r.se(); r.se(); dfc=r.u(1)
    return dict(cabac=cab,nref0=nref0,wp=wp,dfc=dfc)
def skip_slice(nal,S,P):
    """CAVLC P 슬라이스 nal(시작코드 제외, 헤더바이트 포함)의 헤더를 유지하고 데이터는 전체 스킵으로"""
    hdr=nal[0]; r=BR(nal[1:]); w=BW()
    w.ue(r.ue()); st=r.ue(); w.ue(st); w.ue(r.ue()); w.u(S['l2fn'],r.u(S['l2fn']))
    if S['poc']==0: w.u(S['l2poc'],r.u(S['l2poc']))
    o=r.u(1); w.u(1,o)
    if o: w.ue(r.ue())
    m=r.u(1); w.u(1,m); assert m==0
    if hdr>>5: a=r.u(1); w.u(1,a); assert a==0
    w.se(r.se())
    if P['dfc']:
        i=r.ue(); w.ue(i)
        if i!=1: w.se(r.se()); w.se(r.se())
    w.ue(S['mbs'])
    return bytes([hdr])+ebsp(w.bytes())
class BRb:
    """비트 리더(이미 RBSP)"""
    def __init__(s,b): s.b=b; s.p=0
    def u(s,n):
        v=0
        for _ in range(n): v=(v<<1)|((s.b[s.p>>3]>>(7-(s.p&7)))&1); s.p+=1
        return v
    def ue(s):
        z=0
        while s.u(1)==0: z+=1
        return (1<<z)-1+s.u(z)
    def se(s):
        v=s.ue(); return (v+1)//2 if v&1 else -(v//2)
def reslice(nal,S,P,l2fn_new,ppsid=1,fn_new=None):
    """슬라이스 NAL(시작코드 제외)의 frame_num 비트 폭을 l2fn_new로 바꿔 다시 씀 (CABAC/CAVLC, P/I)"""
    hdr=nal[0]; idr=(hdr&31)==5; ref=hdr>>5
    b=rbsp(nal[1:]); r=BRb(b); w=BW()
    w.ue(r.ue()); st=r.ue(); w.ue(st); r.ue(); w.ue(ppsid)
    fn=r.u(S['l2fn']); fn=fn if fn_new is None else fn_new; w.u(l2fn_new,fn%(1<<l2fn_new))
    if idr: w.ue(r.ue())
    if S['poc']==0: w.u(S['l2poc'],r.u(S['l2poc']))
    isP=st%5==0; assert st%5 in (0,2),st
    if isP:
        o=r.u(1); w.u(1,o)
        if o: w.ue(r.ue())
        m=r.u(1); w.u(1,m); assert m==0
        assert not P['wp']
    if ref:
        if idr: w.u(1,r.u(1)); w.u(1,r.u(1))
        else: a=r.u(1); w.u(1,a); assert a==0
    if P['cabac'] and isP: w.ue(r.ue())
    w.se(r.se())
    if P['dfc']:
        i=r.ue(); w.ue(i)
        if i!=1: w.se(r.se()); w.se(r.se())
    bits=w.bits
    if P['cabac']:
        while r.p%8: assert r.u(1)==1
        while len(bits)%8: bits.append(1)
        body=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))+b[r.p//8:]
    else:
        tot=len(b)*8
        while not (b[(tot-1)>>3]>>(7-((tot-1)&7)))&1: tot-=1
        while r.p<tot-1: bits.append(r.u(1))
        bits=bits+[1]; bits+=[0]*((-len(bits))%8)
        body=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
    return bytes([hdr])+ebsp(body)

def repps(nal,ppsid=1):
    """PPS NAL(시작코드 제외)의 pps_id를 바꾸고 nal_ref_idc=1"""
    b=rbsp(nal[1:]); r=BRb(b); w=BW(); r.ue(); w.ue(ppsid)
    tot=len(b)*8
    while not (b[(tot-1)>>3]>>(7-((tot-1)&7)))&1: tot-=1
    while r.p<tot-1: w.bits.append(r.u(1))
    return bytes([(nal[0]&0x9f)|0x20])+ebsp(w.bytes())

def ppsx(nal):
    """PPS NAL(시작코드 제외, 헤더 포함) 전체 필드"""
    r=BRb(rbsp(nal[1:]))
    return dict(id=r.ue(),sps=r.ue(),cabac=r.u(1),bot=r.u(1),ng=r.ue(),nr0=r.ue()+1,nr1=r.ue()+1,wp=r.u(1),wb=r.u(2),qp=26+r.se(),qs=26+r.se(),cqo=r.se(),dfc=r.u(1),ci=r.u(1),rp=r.u(1))
def reslice0(nal,S,Px,Po,l2fn_new,fn_new):
    """x264 슬라이스를 원본 PPS(Po, id 0) 기준으로 다시 씀: frame_num 폭, pps_id, slice_qp_delta, 가중 예측 표"""
    for k in ('cabac','nr0','cqo','dfc','ci','rp','bot','ng'): assert Px[k]==Po[k],(k,Px,Po)
    assert not Px['wp']
    hdr=nal[0]; idr=(hdr&31)==5; ref=hdr>>5
    b=rbsp(nal[1:]); r=BRb(b); w=BW()
    w.ue(r.ue()); st=r.ue(); w.ue(st); r.ue(); w.ue(Po['id'])
    r.u(S['l2fn']); w.u(l2fn_new,fn_new%(1<<l2fn_new))
    if idr: w.ue(r.ue())
    assert S['poc']==2
    isP=st%5==0; assert st%5 in (0,2),st
    if isP:
        o=r.u(1); w.u(1,o)
        if o: w.ue(r.ue())
        m=r.u(1); w.u(1,m); assert m==0
        if Po['wp']: w.ue(0); w.ue(0); w.u(1,0); w.u(1,0)
    if ref:
        if idr: w.u(1,r.u(1)); w.u(1,r.u(1))
        else: a=r.u(1); w.u(1,a); assert a==0
    if isP: w.ue(r.ue())
    w.se(Px['qp']+r.se()-Po['qp'])
    i=r.ue(); w.ue(i)
    if i!=1: w.se(r.se()); w.se(r.se())
    bits=w.bits
    while r.p%8: assert r.u(1)==1
    while len(bits)%8: bits.append(1)
    body=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))+b[r.p//8:]
    return bytes([hdr])+ebsp(body)
