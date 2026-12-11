# PMF 동영상 자막 한글화: 일본어 자막 영역 인페인팅 + 한글 합성 후 해당 GOP만 재인코딩해 같은 바이트 위치에 삽입
import av,numpy as np,cv2,json,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,'tools')); import pmf
FF=os.path.join(os.path.dirname(__import__('imageio_ffmpeg').__file__),'binaries','ffmpeg-win-x86_64-v9.0.2.exe')
W,H=480,272
def font(name,size): return ImageFont.truetype(os.path.join(ROOT,name),size)
ROT='「」『』…ー—―─（）()〜~'
def runs(v,gap):
    idx=np.where(v)[0]; out=[]
    if not len(idx): return out
    s=p=idx[0]
    for i in idx[1:]:
        if i-p>gap: out.append((s,p+1)); s=i
        p=i
    out.append((s,p+1)); return out
def white(a,thr):
    return (a.min(2)>thr)&((a.max(2).astype(int)-a.min(2))<45)
def layer_h(c,M):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    ys=np.where(M.any(1))[0]; rws=runs(M.any(1),c.get('lgap',3))
    ko=c['ko'].split('\n')
    if len(rws)!=len(ko):
        y0,y1=ys[0],ys[-1]+1; hh=(y1-y0)/len(ko); rws=[(int(y0+i*hh),int(y0+(i+1)*hh)) for i in range(len(ko))]
    for (y0,y1),t in zip(rws,ko):
        xs=np.where(M[y0:y1].any(0))[0]; x0,x1=xs[0],xs[-1]+1
        sz=c.get('size') or max(9,round((y1-y0)*c.get('scale',1.0)))
        al=c.get('align','center'); fn=c.get('font','NanumSquareNeo-cBd.ttf')
        while True:
            f=font(fn,sz); bb=d.textbbox((0,0),t,font=f); tw=bb[2]-bb[0]
            lim=W-8 if al=='center' else W-4-x0
            if tw<=lim or sz<=8: break
            sz-=1
        th=bb[3]-bb[1]; cy=(y0+y1)/2
        x=(x0+x1)/2-tw/2 if al=='center' else (x1-tw if al=='right' else x0)
        x=min(max(x,4),W-4-tw)
        d.text((x-bb[0],cy-th/2-bb[1]+c.get('dy',0)),t,font=f,fill=255)
    return L
def layer_v(c,M):
    L=Image.new('L',(W,H),0)
    cols=runs(M.any(0),c.get('cgap',3))[::-1]  # 오른쪽부터
    cols=[(a,b) for a,b in cols if b-a>=5]
    y0=min(np.where(M[:,a:b].any(1))[0][0] for a,b in cols)
    sp=int(np.median([cols[k][0]-cols[k+1][0] for k in range(len(cols)-1)])) if len(cols)>1 else 17
    sz=c.get('size',11); fn=c.get('font','NanumSquareNeo-dEb.ttf'); f=font(fn,sz)
    step=lambda ch: sz*0.45 if ch==' ' else sz*1.04
    avail=H-6-y0
    ko=[]
    for t in c['ko'].split('\n'):
        while sum(map(step,t))>avail:
            acc=0; cut=0
            for k,ch in enumerate(t):
                acc+=step(ch)
                if acc>avail: break
                if ch==' ': cut=k
            cut=cut or k
            ko.append(t[:cut].rstrip()); t=t[cut:].lstrip()
        ko.append(t)
    cx0=(cols[0][0]+cols[0][1])/2
    for ci,t in enumerate(ko):
        cx=cx0-ci*sp; y=y0
        for ch in t:
            if ch==' ': y+=step(ch); continue
            g=Image.new('L',(sz*2,sz*2),0); gd=ImageDraw.Draw(g)
            bb=gd.textbbox((0,0),ch,font=f)
            gd.text((sz-(bb[0]+bb[2])/2,sz-(bb[1]+bb[3])/2),ch,font=f,fill=255)
            if ch in ROT: g=g.rotate(-90)
            ox,oy=int(round(cx-sz)),int(round(y+sz*0.52-sz))
            if ch in '、。,.': ox+=int(sz*0.35); oy-=int(sz*0.3)
            L.paste(Image.fromarray(np.maximum(np.asarray(L.crop((ox,oy,ox+2*sz,oy+2*sz))),np.asarray(g))),(ox,oy))
            y+=step(ch)
    return L
def layer_add(c,M):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    ys=np.where(M.any(1))[0]; xs=np.where(M.any(0))[0]
    f=font(c.get('font','fonts/Galmuri9.ttf'),c.get('size',10))
    bb=d.textbbox((0,0),c['ko'],font=f); tw=bb[2]-bb[0]
    x=(xs[0]+xs[-1])/2-tw/2+c.get('dx',0); y=c.get('y',ys[-1]+1+c.get('gap',2))
    d.text((round(x-bb[0]),round(y-bb[1])),c['ko'],font=f,fill=255)
    return L
def build_layer(c,M):
    L=(layer_h if c.get('mode','h')=='h' else layer_v if c['mode']=='v' else layer_add)(c,M)
    a=np.asarray(L).astype(np.float32)/255
    sh=cv2.GaussianBlur(np.roll(np.roll(cv2.dilate(a,np.ones((2,2))),1,0),1,1),(0,0),1.0)
    sh=np.clip(sh*1.6,0,0.9)
    return a,sh
def main(name,only_preview=False):
    spec=json.load(open(os.path.join(ROOT,'translation','movie',name+'.json'),encoding='utf-8'))
    C=spec['caps']
    src=os.path.join(ROOT,'work','iso','PSP_GAME','USRDIR','PSMF',name+'.PMF')
    d=bytearray(open(src,'rb').read()); segs=pmf.parse(d); E=pmf.es(d,segs); N=pmf.nals(E)
    st=[];tp=[]
    for p,t in N:
        if t==9: st.append(p-1 if p and E[p-1]==0 else p); tp.append(set())
        elif tp: tp[-1].add(t)
    st.append(len(E)); AU=[(st[i],st[i+1]) for i in range(len(st)-1)]
    # 원본 SPS/PPS (최근 값)
    lastsp={};
    for i,(a,b) in enumerate(AU):
        pass
    global OSPS
    OSPS=[x for t,x in nal_list(E[:AU[0][1]]) if t==7][0]
    print(name,'AU',len(AU))
    # pass A: 창 내 박스 크롭 수집
    for c in C:
        c['box']=[int(v) for v in c['box']]; c['crops']=[]
    cont=av.open(os.path.join(ROOT,'work','mv',name+'.mps'),format='mpeg')
    for i,fr in enumerate(cont.decode(video=0)):
        act=[c for c in C if c['win'][0]<=i<=c['win'][1]]
        if not act: continue
        a=fr.to_ndarray(format='rgb24')
        for c in act:
            x0,y0,x1,y1=c['box']; c['crops'].append((i,a[y0:y1,x0:x1].copy()))
    cont.close()
    for c in C:
        x0,y0,x1,y1=c['box']; thr=c.get('thr',170)
        ws=[white(a,thr) for _,a in c['crops']]; cnt=np.array([w.sum() for w in ws])
        nzc=cnt[cnt>0.15*cnt.max()]; med=np.median(nzc) if len(nzc) else 0
        good=(cnt>=0.6*med)&(cnt<=1.6*med)&(cnt>0)
        sel=[w for w,g in zip(ws,good) if g]
        m=np.mean(sel,0)>=c.get('keep',0.7) if sel else np.zeros(ws[0].shape,bool)
        M=np.zeros((H,W),bool); M[y0:y1,x0:x1]=m; c['M']=M
        md=cv2.dilate(m.astype(np.uint8),np.ones((3,3)),iterations=1).astype(bool)
        ring=cv2.dilate(m.astype(np.uint8),np.ones((3,3)),iterations=4).astype(bool)&~cv2.dilate(m.astype(np.uint8),np.ones((3,3)),iterations=2).astype(bool)
        v=[]
        for _,a in c['crops']:
            l=a.mean(2); v.append(l[m].mean()-l[ring].mean() if m.any() else 0)
        v=np.array(v); ref=np.percentile(v[good],60) if good.any() else 1
        v=np.clip(v/max(ref,1),0,1); v=np.array([np.median(v[max(0,k-2):k+3]) for k in range(len(v))]); v=np.convolve(np.pad(v,4,mode='edge'),np.ones(9)/9,'valid'); v=np.where(v>0.9,1.0,np.round(v*32)/32)
        v[v<0.06]=0
        c['vis']={i:float(x) for (i,_),x in zip(c['crops'],v)}
        if 'end' in c:
            e=c['end']; c['vis']={i:(x if i<=e-15 else x*max(0,(e-i)/15)) for i,x in c['vis'].items()}
        c['Mi']=cv2.dilate(M.astype(np.uint8),np.ones((3,3)),iterations=c.get('dil',2))
        c['lay']=build_layer(c,M); del c['crops']
        nz=[i for i,x in c['vis'].items() if x>0]
        print(' cap',c['ko'].replace('\n','/')[:20],'mask',int(m.sum()),'vis',(nz[0],nz[-1]) if nz else None)
    def render(i,a):
        out=a
        for c in C:
            v=c['vis'].get(i,0)
            if v<=0: continue
            if c.get('mode')!='add':
                ys,xs=np.where(c['Mi']); y0,y1,x0,x1=max(ys.min()-8,0),min(ys.max()+9,H),max(xs.min()-8,0),min(xs.max()+9,W)
                sub=out[y0:y1,x0:x1].copy(); mk=c['Mi'][y0:y1,x0:x1].astype(bool)
                lc=c.get('_last')
                if lc is not None and lc[0]==i-1 and np.abs(sub[~mk].astype(int)-lc[1][~mk]).mean()<2.5:
                    sub[mk]=lc[2][mk]
                else:
                    inp=cv2.inpaint(np.ascontiguousarray(sub),c['Mi'][y0:y1,x0:x1].astype(np.uint8),5,cv2.INPAINT_TELEA); sub_o=sub.copy(); sub[mk]=inp[mk]
                c['_last']=(i,out[y0:y1,x0:x1].copy(),sub.copy())
                out=out.copy(); out[y0:y1,x0:x1]=sub
            ta,sh=c['lay']; o=out.astype(np.float32)
            o=o*(1-(sh*v)[...,None]); o=o*(1-(ta*v)[...,None])+255*(ta*v)[...,None]
            out=np.clip(o+0.5,0,255).astype(np.uint8)
        return out
    if only_preview:
        cont=av.open(os.path.join(ROOT,'work','mv',name+'.mps'),format='mpeg'); pv=[]
        want={int(np.mean([i for i,x in c['vis'].items() if x>0.9] or [c['win'][0]])):c for c in C}
        for i,fr in enumerate(cont.decode(video=0)):
            if i in want: a=fr.to_ndarray(format='rgb24'); pv.append(np.concatenate([a,render(i,a)],1))
            if i>max(want): break
        Image.fromarray(np.concatenate(pv,0)).save(os.path.join(ROOT,'work','mv',name+'_pv.png')); return
    # pass B: GOP 단위 재인코딩
    keys=[i for i,t in enumerate(tp) if 5 in t]+[len(AU)]
    gops=[(keys[k],keys[k+1]) for k in range(len(keys)-1)]
    act=set(i for c in C for i,x in c['vis'].items() if x>0)
    tgt=[g for g in gops if any(g[0]<=i<g[1] for i in act)]
    print(' GOPs',len(tgt),'/',len(gops))
    # ES 오프셋→파일 오프셋
    cum=np.cumsum([0]+[l for _,l in segs])
    def write_es(off,data):
        k=int(np.searchsorted(cum,off,'right')-1); p=0
        while p<len(data):
            s,l=segs[k]; o=off+p-cum[k]; n=min(l-o,len(data)-p)
            d[s+o:s+o+n]=data[p:p+n]; p+=n; k+=1
    def spspps_before(i):  # i 이전 마지막 원본 SPS/PPS 바이트
        sp=pp=None
        for j in range(i,-1,-1):
            a,b=AU[j]; seg=E[a:b]
            for p,t in pmf.nals(seg):
                q=p-1 if p and seg[p-1]==0 else p
                nx=[pp_ for pp_,_ in pmf.nals(seg) if pp_>p]
                e_=(nx[0]-(1 if seg[nx[0]-1]==0 else 0)) if nx else len(seg)
                if t==7 and sp is None: sp=bytes(seg[q:e_])
                if t==8 and pp is None: pp=bytes(seg[q:e_])
            if sp and pp: return sp+pp
        return b''
    gi=0; frames=[]
    cont=av.open(os.path.join(ROOT,'work','mv',name+'.mps'),format='mpeg')
    for i,fr in enumerate(cont.decode(video=0)):
        if gi>=len(tgt): break
        g0,g1=tgt[gi]
        if i<g0: continue
        a=fr.to_ndarray(format='rgb24')
        if frames and AU[i][1]-AU[i][0]<120: frames.append(frames[-1])
        else: frames.append(render(i,a))
        if i==g1-1:
            tail=b''
            if g1<len(AU) and 7 not in tp[g1]: tail=spspps_before(g1)
            enc_gop(frames,g0,AU,E,write_es,b'',spec.get('crf',20))
            frames=[]; gi+=1
    cont.close()
    os.makedirs(os.path.join(ROOT,'work','out','movie'),exist_ok=True)
    open(os.path.join(ROOT,'work','out','movie',name+'.PMF'),'wb').write(d); print(' wrote',len(d))
def split_aus(es):
    N=pmf.nals(es); st=[]
    for p,t in N:
        if t==9: st.append(p-1 if p and es[p-1]==0 else p)
    st.append(len(es)); out=[]
    for k in range(len(st)-1):
        seg=es[st[k]:st[k+1]]; keep=b''
        ns=pmf.nals(seg)
        for j,(p,t) in enumerate(ns):
            q=p-1 if p and seg[p-1]==0 else p
            e=(ns[j+1][0]-(1 if seg[ns[j+1][0]-1]==0 else 0)) if j+1<len(ns) else len(seg)
            if t==6: continue
            nal=seg[q:e]
            if nal[:3]==b'\0\0\1': nal=b'\0'+nal
            keep+=nal
        out.append(keep)
    return out
def skipify(au,es):
    N=pmf.nals(es); S=P=None
    for j,(p,t) in enumerate(N):
        e=N[j+1][0] if j+1<len(N) else len(es)
        if t==7 and S is None: S=pmf.sps_full(pmf.rbsp(es[p+4:e]))
        if t==8 and P is None: P=pmf.pps_full(pmf.rbsp(es[p+4:e]))
    out=b''; ns=pmf.nals(au)
    for j,(p,t) in enumerate(ns):
        e=(ns[j+1][0]-(1 if au[ns[j+1][0]-1]==0 else 0)) if j+1<len(ns) else len(au)
        nal=au[p+3:e]
        if t==1: nal=pmf.skip_slice(pmf.rbsp(nal),S,P)
        out+=b'\0\0\0\1'+nal
    return out
def nal_list(b):
    ns=pmf.nals(b); out=[]
    for j,(p,t) in enumerate(ns):
        e=(ns[j+1][0]-(1 if b[ns[j+1][0]-1]==0 else 0)) if j+1<len(ns) else len(b)
        out.append((t,bytes(b[p+3:e]).rstrip(b'\0') if j+1==len(ns) else bytes(b[p+3:e])))
    return out
def conform(aus,es,g0,AU,E):
    """x264 AU를 원본과 같은 구조로: 원본 AUD·SPS·PPS·SEI 그대로, 슬라이스는 원본 PPS(id 0) 기준으로 재작성. 새 PPS는 넣지 않음"""
    xs={t:x for t,x in nal_list(es) if t in (7,8)}
    S=pmf.sps_full(pmf.rbsp(xs[7][1:])); Px=pmf.ppsx(xs[8])
    L2=pmf.sps_full(pmf.rbsp(OSPS[1:]))['l2fn']
    Po=None; j=g0
    while Po is None:  # 이 GOP 시작 시점에 유효한 원본 PPS
        pp=[x for t,x in nal_list(E[AU[j][0]:AU[j][1]]) if t==8]
        if pp and j<=g0: Po=pmf.ppsx(pp[-1])
        j-=1
    out=[]
    for k,au in enumerate(aus):
        o=nal_list(E[AU[g0+k][0]:AU[g0+k][1]])
        r=b''
        for t,x in o:
            if t==8: Po=pmf.ppsx(x)
            if t in (9,7,8): r+=b'\0\0\0\1'+x
            elif t==6: r+=b'\0\0\1'+x
        for t,x in nal_list(au):
            if t==8: Px=pmf.ppsx(x)
            if t in (1,5):
                oh=[y[0] for tt,y in o if tt in (1,5)]; assert len(oh)==1 and (oh[0]&31)==t and x[0]>>5
                r+=b'\0\0\1'+pmf.reslice0(bytes([oh[0]])+x[1:],S,Px,Po,L2,k)
        out.append(r)
    return out
OSPS=None; CUR={}
def enc_gop(frames,g0,AU,E,write_es,tail,crf):
    n=len(frames); raw=np.stack(frames).tobytes()
    lim=[AU[g0+k][1]-AU[g0+k][0] for k in range(n)]
    qp=[crf if l>=120 else 45 for l in lim]
    qf=os.path.join('work','mv','qp_%d.txt'%os.getpid())
    cab=1; bq=crf
    for it in range(48):
        pass
        cmd=[FF,'-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r','30000/1001','-i','-',
             '-c:v','libx264','-profile:v','main','-level','2.1','-pix_fmt','yuv420p','-crf',str(bq),
             '-x264-params','keyint=9999:min-keyint=9999:scenecut=0:bframes=0:ref=1:cabac='+str(cab)+':aud=1:repeat-headers=1:weightp=0:8x8dct=0:open-gop=0:psy=0:aq-mode=0:mbtree=0:zones='+'/'.join('%d,%d,q=%d'%(k,k,qp[k]) for k in range(n)),
             '-color_range','tv','-colorspace','smpte170m','-f','h264','-']
        es=subprocess.run(cmd,input=raw,capture_output=True,cwd=ROOT).stdout
        aus=split_aus(es)
        assert len(aus)==n,(len(aus),n)
        if cab==0: aus=[skipify(x,es) if (k and lim[k]<120 and frames[k] is frames[k-1]) else x for k,x in enumerate(aus)]
        aus=conform(aus,es,g0,AU,E)
        bad=[k for k,(x,l) in enumerate(zip(aus,lim)) if len(x)>l]
        if not bad: break
        st=lambda k: max(2,int(np.ceil(6*np.log2(len(aus[k])/max(lim[k]-5,8))))+1)
        if 0 in bad: bq=min(51,bq+st(0))
        for k in bad: qp[k]=min(51,qp[k]+st(k))
        if not all(lim[k]<120 for k in bad):
            for k in bad:
                for j in range(k+1,min(n,k+4)): qp[j]=min(51,max(qp[j],qp[k]-4))
    else:
        for k in bad[:3]: print('   bad',k,[(t,) for _,t in pmf.nals(aus[k])],aus[k][:80].hex())
        raise RuntimeError('no fit %d %s'%(g0,[(k,len(aus[k]),lim[k],qp[k]) for k in bad][:10]))
    for k,x in enumerate(aus):
        l=AU[g0+k][1]-AU[g0+k][0]
        if len(x)<l:  # cabac_zero_word(00 00 03)로 슬라이스 끝을 채우고, 나머지 1~2바이트는 3바이트 시작코드를 4바이트로
            gap=l-len(x); rem=gap%3
            if rem:
                ps=[i for i in range(len(x)-2) if x[i:i+3]==b'\0\0\1' and (i==0 or x[i-1]!=0)][-rem:]
                assert len(ps)==rem
                for i in reversed(ps): x=x[:i]+b'\0'+x[i:]
            x=x+b'\0\0\3'*(gap//3)
        assert len(x)==l
        write_es(AU[g0+k][0],x)
    print('  gop',g0,n,'cab',cab,'it',it,'qp %d-%d'%(min(qp),max(q for q,l in zip(qp,lim) if l>=120) if any(l>=120 for l in lim) else 0),'fill %.0f%%'%(100*sum(map(len,aus))/sum(AU[g0+k][1]-AU[g0+k][0] for k in range(n))))
if __name__=='__main__': main(sys.argv[1],'--pv' in sys.argv)
