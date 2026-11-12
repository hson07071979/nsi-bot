import sys,os,json,gzip,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'.'); import numpy as np
from research.ee_v3 import context as CX, setups as ST, backtest as BT, metrics as MX, exits as EX
ctx=CX.load(); cal=[str(x) for x in ctx['cal']]; ci={d:i for i,d in enumerate(cal)}
T0=int(np.searchsorted(ctx['cal'],'2019-01-02'))
sig=ST.scan(ctx,t0=T0); tr=BT.run(ctx,sig,'trades')['trades']
sj={str(s):j for j,s in enumerate(ctx['sym'])}
c=ctx['px']['c']; o=ctx['px']['o']
# 1 sticky pending: quyet dinh truoc khi hang ve, toi phien truoc khi ban gia da hoi tren muc vo hieu & lai>0
n=0; early=0; rec=[]
for x in tr:
    if x['open_end'] or not x['dec_date']: continue
    e=ci[x['entry']]; d=ci[x['dec_date']]; xt=ci[x['exit']]
    if d-e<2:
        early+=1
        j=sj[x['sym']]; g=c[xt-1,j]/x['entry_px']-1
        if xt-1>d and g>0: n+=1; rec.append(x['pnl'])
print('quyet dinh som (truoc T+2):',early,'/',len(tr),'| da hoi lai>0 truoc khi ban:',n, 'pnl tb', np.mean(rec) if rec else None)
by={}
for x in tr:
    if x['dec_date'] and ci[x['dec_date']]-ci[x['entry']]<2: by[x['rule']]=by.get(x['rule'],0)+1
print(by)
# 2 mua duoi: PR mo cua cach pivot >7%; gap mo cua so voi dong cua tin hieu
S={(s['setup'],s['sym'],s['date']):s for s in sig}
ch=0;gaps=[]
for x in tr:
    s=S[(x['setup'],x['sym'],x['sig_date'])]; j=s['j']; e=ci[x['entry']]
    gap=o[e,j]/s['close']-1; gaps.append((x['setup'],gap,x['pnl']))
    if x['setup']=='PR' and o[e,j]>s['level']*1.07: ch+=1
print('PR mua khi mo cua cach pivot >7%:',ch)
for st in ('PR','CV','TC'):
    g=np.array([(a,b) for s_,a,b in gaps if s_==st])
    hi=g[g[:,0]>0.03]; print(st,'gap>3%: n',len(hi),'pnl tb',hi[:,1].mean() if len(hi) else None,'| con lai',g[g[:,0]<=0.03][:,1].mean())
# 3 gia dieu chinh: he so co nhan (ti le) hay cong?
import engine2 as E; d=E.load()[0]
r=d['PriceClose']/d['AdjClose']; ar=d['AdjRatio']
print('PriceClose/AdjClose vs AdjRatio maxdiff', np.nanmax(np.abs(r/ar-1)))
# 4 trung lap/cum: bao nhieu lenh vao cung ngay
from collections import Counter
for st in ('PR','CV','TC'):
    cnt=Counter(x['entry'] for x in tr if x['setup']==st); v=np.array(list(cnt.values()))
    # t-stat theo cum ngay vao
    dm=np.array([np.mean([x['pnl'] for x in tr if x['setup']==st and x['entry']==dd]) for dd in cnt]) if st=='CV' else None
    print(st,'ngay co lenh',len(cnt),'max/ngay',v.max(),'top10 ngay chiem',round(np.sort(v)[-10:].sum()/v.sum(),3))
# t-stat theo thang (cum)
for st in ('PR','CV','TC'):
    m={}
    for x in tr:
        if x['setup']==st and not x['open_end']: m.setdefault(x['entry'][:7],[]).append(x['pnl'])
    mm=np.array([np.mean(v) for v in m.values()]); print(st,'t theo thang',round(mm.mean()/(mm.std(ddof=1)/np.sqrt(len(mm))),2),'n thang',len(mm))
# 5 WF ro ri: lenh vao nam Y-1 thoat nam Y
print('lenh vat nam:',sum(1 for x in tr if x['entry'][:4]!=x['exit'][:4]))
