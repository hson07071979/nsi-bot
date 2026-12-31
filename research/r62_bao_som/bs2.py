import sys,os,json,datetime as dt,collections,warnings;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w6');os.chdir('/tmp/w6')
import numpy as np,engine2 as E,produce2 as P,spec_export as SX,signal_spec as SP
C=dict(E.CFG);C.update(P.PROD);C['chi_vao_khi_bao_tu']='2025-01-02'      # chi tinh lenh chuong KIP bao
d,I,tls,sect=E.load();cal=[str(x)[:10] for x in d['cal']];ci={x:i for i,x in enumerate(cal)};J={str(s):j for j,s in enumerate(d['sym'])};PB,PC,AC,EX=d['PriceBasic'],d['PriceClose'],d['AdjClose'],d['exch']
G=dict(E.phut_chot());VC=[(9.25,.02),(9.5,.10),(10,.22),(10.5,.31),(11,.40),(11.5,.51),(13,.53),(13.5,.65),(14,.80),(14.25,.87),(14.5,.92),(14.7,.95),(14.75,1)]
fr=lambda hm:float(np.interp(hm//100+hm%100/60,[a for a,_ in VC],[b for _,b in VC]))
def tran(ref,ex):
    x=ref*(1.10 if ex=='HNX' else 1.07);b=100 if ex=='HNX' else 10 if x<10000 else 50 if x<50000 else 100;return np.floor(round(x/b,6))*b
M={}
for s in G:
    f=f'/tmp/ph/{s}.npz'
    if s in J and os.path.exists(f):
        z=np.load(f);R,D=z['r'],z['d']
        for ng in np.unique(D):
            if ng>='2025' and ng in ci: M[s,str(ng)]=R[D==ng]
PR={}
c0=SP.chot_du
def cd(sp,st,ref,cfg,ar=1.0):
    if st and len(st)>6:
        r=c0(sp,st[:6],ref,dict(cfg,vol_floor=st[6],gtgd_min=cfg['gtgd_min']*st[6]/2),ar);r['gia']=st[7];return r
    return c0(sp,st,ref,cfg,ar)
SP.chot_du=cd
def spec(s,ng):
    if (s,ng) not in PR: i=ci[ng];PR[s,ng]=SX.sp_ma(d,I,tls,sect,C,i-1,J[s],dt.date.fromisoformat(ng))
    return PR[s,ng]
print('cap (ma, phien) co nen phut:',len(M),flush=True)
def tim(s,ng,kieu,m=2.,p=0,t0=915,t1=1410,tr=True,tre=2):
    """-> trang thai tai phut bao, hoac None. kieu 'moc': tai t1; 'ngay': phut dau tien du trong [t0,t1)"""
    A=M[s,ng];i,j=ci[ng],J[s];ref=float(PB[i,j]);sp=spec(s,ng)
    if sp is None or sp.get('blocked'): return None
    ar=float(PC[i,j]/AC[i,j]);cl=tran(ref,str(EX[j]));q=np.where(A[:,0]<t1)[0]
    if not len(q): return None
    if kieu=='moc': q=q[-1:]
    else:
        vm=float(sp['vol_s19']/max(sp['vol_c19'],1));q=q[(A[q,0]>=t0)&(A[q,1]/ref-1>=.0555)&(A[q,4]>=.9*m*vm*.95)]
        if p: q=np.array([k for k in q if A[k,4]/fr(int(A[k,0]))>=p*vm],int)
        if tr: q=q[A[q,1]<cl-1]
        if len(q)>40: q=np.r_[q[:15],q[15::6]]
    for k in q:
        h=min(k+tre,len(A)-1);st=[int(A[k,0])]+[float(x) for x in A[k,1:6]]+[m,float(A[h,1])]
        if c0(sp,st[:6],ref,dict(C,vol_floor=m,gtgd_min=C['gtgd_min']*m/2),ar)['ok']: return st
    return None
base_ok={}
def chay(ten,**k):
    H={};by=collections.defaultdict(list)
    for (s,ng) in M:
        st=tim(s,ng,**k)
        if st: by[ng].append((st[0],s,st))
    X={s:dict(v) for s,v in G.items()}
    for ng,L in by.items():
        if k['kieu']=='ngay': t=min(x[0] for x in L);L=[x for x in L if x[0]==t]
        for s in X: X[s].pop(ng,None)
        for _,s,st in L: X.setdefault(s,{})[ng]=st
    E._CACHE['_phut']=X;out(ten,sum(len(L) for L in by.values()))
def out(ten,nb,miss=None):
    r=E.run(dict(C,force_miss=miss or []),log=True);e=[(str(a[0]),float(a[1])) for a in r['eq']];z=[v for a,v in e if a<'2025'][-1:]+[v for a,v in e if a>='2025'];z=np.array(z);dd=(1-z/np.maximum.accumulate(z)).max()*100
    T=[t for t in r['trades'] if t['entry']>='2025' and t.get('door')!='V'];g=sum(t['pnl_vnd'] for t in T if t['pnl_vnd']>0);l=-sum(t['pnl_vnd'] for t in T if t['pnl_vnd']<0)
    S=[s for s in r['signals'] if s['date']>='2025' and s.get('door')!='V'];nt=nk=ns=0;hm=[];xt=[];kc=[]
    for s in S:
        i,j=ci[s['date']],J[s['sym']];cl=tran(float(PB[i,j]),str(EX[j]));px=float(s['raw_px']);A=M.get((s['sym'],s['date']))
        t_=s.get('chot') or (1430 if s.get('mode')=='du_phong' else None)
        if s.get('chot'): ns+=1;hm.append(s['chot'])
        if px>=cl-1:
            nt+=1;xt.append((s['sym'],s['date']))
            if A is not None and t_:
                q=A[A[:,0]>t_+1];sau=q[:,7]@q[:,1]/1e9 if len(q) else 0;mo=(q[:,6]<cl-1).any() if len(q) else False
                if sau<3 and not mo: nk+=1;kc.append((s['sym'],s['date']))
    a=dict(ten=ten,lai=(z[-1]/z[0]-1)*100,dd=dd,pf=g/max(l,1),n=len(S),thang=100*np.mean([t['pnl_pct']>0 for t in T]),chot=ns,gio=int(np.median(hm)) if hm else 0,tran=nt,khoa=nk)
    if miss is None:
        for p_ in(.25,.5):
            h=[]
            for u in range(40):
                rg=np.random.default_rng(u);q=[x for x in xt if rg.random()<p_ or x in kc];rr=E.run(dict(C,force_miss=q),log=False);w=[(str(b[0]),float(b[1])) for b in rr['eq']];h.append((w[-1][1]/[v for b,v in w if b<'2025'][-1]-1)*100)
            a['that%d'%(p_*100)]=(round(np.median(h)),round(np.percentile(h,10)),round(np.percentile(h,90)))
        a['that']=0
        print(f"{ten:30} bao {nb:3d} | tu 2025 {a['lai']:+5.0f}% DD {dd:4.1f} PF {a['pf']:.2f} | lenh {a['n']:3d} (khoa som {ns}, gio giua {a['gio']}) thang {a['thang']:.0f}% | mua gia tran {nt} ({100*nt/max(1,len(S)):.0f}%) khoa cung {nk} | hut 1/4 {a['that25']} | hut 1/2 {a['that50']}",flush=True)
    return a
if __name__=='__main__':
    k=int(sys.argv[1]);L=[('dang chay (14:10)',None),('moc 1345',dict(kieu='moc',t1=1345)),('moc 1330',dict(kieu='moc',t1=1330))]+[(f'du la bao KL {m}x du phong {p}x',dict(kieu='ngay',m=m,p=p)) for m,p in((1,3.5),(1,3),(1,4),(.8,3.5),(1.2,3.5),(1.5,3.5),(1,2.5),(2,0))]+[('KL 1x du phong 3.5x, tu 10:00',dict(kieu='ngay',m=1,p=3.5,t0=1000))]
    for n,(t,q) in enumerate(L):
        if n%2!=k: continue
        if q is None: E._CACHE['_phut']=G;out(t,0)
        else: chay(t,**q)
    print('XONG')
