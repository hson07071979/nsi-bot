import sys,os,json,warnings,datetime as dt; warnings.filterwarnings('ignore')
sys.path.insert(0,'.'); import numpy as np
from research.ee_v3 import context as CX, setups as ST, backtest as BT, metrics as MX, exits as EX
import engine2 as E; from engine import as_of, risk_gate, canslim_score
from produce2 import PROD; from regime2 import build_regime; from dealstats import deals
d,I,tls,sect=E.load(); ctx=CX.load(); cal=[str(x) for x in ctx['cal']]; ci={x:i for i,x in enumerate(cal)}
T0=int(np.searchsorted(ctx['cal'],'2019-01-02')); F=ctx['F']; AC=d['AdjClose']
def fa_ok(s):
    t,j=s['t'],s['j']; tl=tls.get(s['sym'])
    f=as_of(tl,dt.date.fromisoformat(cal[t])) if tl else None
    if f is None: return False,None
    blk,_,_=risk_gate(s['sym'],f)
    if blk: return False,None
    npg=f.get('npat_yoy')
    if npg is not None and 0.0<=npg<0.25: return False,None
    sc,_=canslim_score(f,I['rs'][t,j],I['mom3'][t,j],float(AC[t,j]/I['hi52'][t,j]-1) if I['hi52'][t,j]>0 else None,float(I['volr'][t,j]),float(I['tvma20'][t,j]))
    return sc>=PROD.get('score_floor',45),sc
def mt(T):
    m={}
    for x in T:
        if not x['open_end']: m.setdefault(x['entry'][:7],[]).append(x['pnl'])
    mm=np.array([np.mean(v) for v in m.values()])
    return round(mm.mean()/(mm.std(ddof=1)/np.sqrt(len(mm))),2) if len(mm)>2 else None
def show(tag,T):
    for st in ('PR','CV','TC'):
        A=[x for x in T if x['setup']==st]; s=MX.stats(A)
        O=MX.stats([x for x in A if x['entry'][:4]>='2021'])
        yr={y:(v['n'],round(v['expectancy']*100,2)) for y,v in MX.by([dict(x,nam=x['entry'][:4]) for x in A if not x['open_end']],'nam').items()}
        print(f"{tag:28s} {st} n {s['n']:4d} win {s.get('win_rate')} exp {s.get('expectancy')} PF {s.get('profit_factor')} t_thang {mt(A)} | 21-26 n {O['n']} exp {O.get('expectancy')} PF {O.get('profit_factor')} | {yr}")
sig=ST.scan(ctx,t0=T0)
PL=dict(EX.XH,use_mf=False,use_mf_rsi=False,use_dist=False,use_vr=False)
fa=[s for s in sig if fa_ok(s)[0]]
print('tin hieu',len(sig),'qua cong FA PROD',len(fa))
show('goc',BT.run(ctx,sig,'trades')['trades'])
show('FA gate',BT.run(ctx,fa,'trades')['trades'])
show('thoat kieu PROD',BT.run(ctx,sig,'trades',X=PL)['trades'])
show('FA + thoat kieu PROD',BT.run(ctx,fa,'trades',X=PL)['trades'])
# den PROD
R=build_regime(d,I,dict(E.CFG,**PROD)); L=R['light']
tr=BT.run(ctx,fa,'trades',X=PL)['trades']
for st in ('PR','TC'):
    print(st,'FA+PRODexit theo den:',{l:(lambda s:(s['n'],s.get('expectancy'),s.get('profit_factor')))(MX.stats([x for x in tr if x['setup']==st and L[ci[x['sig_date']]]==l])) for l in ('XANH','VANG','CAM','DO')})
# TC bat o DOWN
from research.ee_v3.regime import UP,SIDE,DOWN
s2=ST.scan(ctx,('TC',),ST.hyp(dict(tc_rv={UP:1.0,SIDE:1.3,DOWN:1.3})),t0=T0)
t2=[x for x in BT.run(ctx,s2,'trades')['trades'] if x['regime']=='DOWN' and not x['open_end']]
print('TC o DOWN theo nam',{y:(v['n'],v['expectancy']) for y,v in MX.by([dict(x,nam=x['entry'][:4]) for x in t2],'nam').items()},'t_thang',mt(t2))
# CV-day timing: so tin hieu CV/ngay -> loi suat VNI 20 phien sau
vni=ctx['regime']['vni']; n=len(vni); fwd=np.full(n,np.nan); fwd[:-20]=vni[20:]/vni[:-20]-1
from collections import Counter
cnt=Counter(s['t'] for s in sig if s['setup']=='CV')
for k in (1,3,5):
    days=[t for t,v in cnt.items() if v>=k and t+20<n]
    # gop cum 10 phien
    days=sorted(days); cl=[days[0]] if days else []
    for t in days[1:]:
        if t-cl[-1]>10: cl.append(t)
    print('ngay co >=',k,'tin hieu CV: cum',len(cl),'VNI +20 phien tb',round(float(np.nanmean(fwd[cl])),4) if cl else None,'thang',round(float(np.mean(fwd[cl]>0)),2) if cl else None,'| vo dieu kien',round(float(np.nanmean(fwd[T0:])),4), [cal[t] for t in cl][:12])
# ---- PROD deals x dac trung EE tai t-1
r=E.run(PROD,log=False); D=deals(r['trades']); sj={str(s):j for j,s in enumerate(d['sym'])}
print('PROD deals',len(D),'win',round(np.mean([x['pnl_pct']>0 for x in D]),3),'tb',round(np.mean([x['pnl_pct'] for x in D]),2))
rows=[]
for x in D:
    j=sj[x['sym']]; t=ci[x['entry']]-1
    rows.append(dict(p=x['pnl_pct'],v=x['pnl_vnd'],reg=str(ctx['regime']['label'][t]),light=L[t+1],rsi=float(F['rsi'][t,j]),dd60=float(F['dd60'][t,j]),
        d250=float(1-F['dd250'][t,j]),beta=float(F['beta120'][t,j]),grp=ctx['group'][j],dist10=float(F['dist10'][t,j]),ma50=bool(AC[t,j]>F['ma50'][t,j]),
        slope=float(F['ma50_slope10'][t,j]),hl=bool(F['higher_low'][t,j]),atr=float(F['atr'][t,j]),b60=float(F['base60_rng'][t,j]),yr=x['entry'][:4]))
def buck(name,key,edges=None):
    out={}
    for q in rows:
        v=q[key]
        if edges is not None:
            if v!=v: k='nan'
            else:
                k=next((f'<{e}' for e in edges if v<e),f'>={edges[-1]}')
        else: k=str(v)
        out.setdefault(k,[]).append(q)
    print(name,{k:(len(v),round(np.mean([a['p']>0 for a in v]),2),round(np.mean([a['p'] for a in v]),2),round(sum(a['v'] for a in v)/1e6)) for k,v in sorted(out.items())})
print('(n, win, tb %, lai tr)')
buck('regime EE','reg'); buck('den','light'); buck('RSI t-1','rsi',[40,50,60,70]); buck('dd60','dd60',[0.05,0.10,0.20]); buck('gan dinh 52w','d250',[0.7,0.85,0.95])
buck('beta','beta',[0.8,1.2]); buck('nhom','grp'); buck('ngay pp 10','dist10',[1,2,3]); buck('tren MA50','ma50'); buck('MA50 doc','slope',[0]); buck('day cao dan','hl'); buck('ATR','atr',[0.025,0.035,0.045]); buck('nen 60','b60',[0.15,0.25,0.4])
json.dump(rows,open('/tmp/prod_rows.json','w'))
