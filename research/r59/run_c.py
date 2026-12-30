from run_b import *
from run_b import C0
if __name__=='__main__':
    d,I,tls,sect=E.load();S=[str(x) for x in d['sym']];cal=[str(x) for x in d['cal']];ix={c:i for i,c in enumerate(cal)};jx={s:j for j,s in enumerate(S)}
    W=pickle.load(open('/tmp/wl.pkl','rb'));cho={k for k,v in W.items() if v>=45}
    pct=I['pct'];thr=I['thr_hard'] if I['thr_hard'].ndim==2 else None
    vr=I['volr']
    def no(i,j): return pct[i,j]>=.056 and vr[i,j]>=2        # phien bung no: gia + KL
    def manh(i,j): return pct[i,j]>=.056                         # phien gan tran, khong xet KL
    A=chay('PROD');sg={(s['sym'],s['date']):s for s in A['signals']}
    T=[t for t in A['trades'] if t.get('door')!='V']
    for ten,f in(('bung no gia+KL',no),('gan tran (khong xet KL)',manh)):
        for n in(1,3,5):
            g=[t for t in T if any(f(ix[t['entry']]-k,jx[t['sym']]) for k in range(1,n+1))];h=[t for t in T if t not in g]
            q=lambda x:f"{len(x)} lenh, thang {100*np.mean([t['pnl_pct']>0 for t in x]):.0f}%, TB {np.mean([t['pnl_pct'] for t in x]):+.2f}%, tong {sum(t['pnl_vnd'] for t in x)/1e6:+.0f}tr"
            print(ten,n,'phien: DUOI',q(g),'| tu 2023:',len([t for t in g if t['entry']>='2023']),'| CON LAI',q(h))
            if n in(1,3) :print('    ',[(t['sym'],t['entry'],round(t['pnl_pct'],1)) for t in sorted(g,key=lambda t:-abs(t['pnl_pct']))[:12]])
    allk=None
    def tap(f,n,base=None):
        s=set()
        for i in range(ix['2019-01-02'],len(cal)):
            bad=np.zeros(len(S),bool)
            for k in range(1,n+1): bad|=(pct[i-k]>=.056)&((vr[i-k]>=2) if f=='no' else True)
            for j in np.where(~bad)[0]:
                kk=(cal[i],S[j])
                if base is None or kk in base: s.add(kk)
        return s
    for f in('no','manh'):
        for n in(1,3,5): chay(f'Cam duoi {f} {n} phien',wl_set=tap(f,n))
    chay('Cam duoi no 1 + chi watchlist',wl_set=tap('no',1,cho))
    chay('Cam duoi manh 1 truot 0,2%',wl_set=tap('manh',1),slip=.002);chay('Cam duoi no 3 truot 0,2%',wl_set=tap('no',3),slip=.002)
