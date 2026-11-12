import sys,json,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'.'); import numpy as np
from research.ee_v3 import context as CX
import engine2 as E; from produce2 import PROD; from dealstats import deals, stats
d,I,tls,sect=E.load(); ctx=CX.load(); F=ctx['F']; cal=[str(x) for x in d['cal']]; S=[str(s) for s in d['sym']]; AC=d['AdjClose']
def res(cfg,tag):
    r=E.run(cfg,log=False); m=E.metrics(r); st=stats(r['trades']); D=deals(r['trades'])
    eq=r['eq']; h=next(k for k,e in enumerate(eq) if e[0]>='2023-01-01')
    h1=eq[h-1][1]/eq[0][1]-1; h2=eq[-1][1]/eq[h-1][1]-1
    yr={}; p=None; g={}
    for e in eq: g.setdefault(e[0][:4],[]).append(e[1])
    for y in sorted(g):
        s0=p if p else g[y][0]; yr[y[2:]]=round((g[y][-1]/s0-1)*100); p=g[y][-1]
    print(f"{tag:34s} ret {m['total_return']*100:8.1f}% DD {m['maxdd']*100:5.2f} PF {m['pf']} Sh {m['sharpe']} deals {st['deals']} win {st['winrate']} exp {st['expectancy']} | 19-22 {h1*100:6.1f} 23-26 {h2*100:6.1f} | {yr}",flush=True)
    return r
B=dict(PROD,chot_phut=None)
res(PROD,'PROD'); r0=res(B,'PROD dong cua (khong chot 14:25)')
trig=(I['pct']>=0.04)
def pset(cond):
    c1=np.vstack([np.zeros((1,cond.shape[1]),bool),cond[:-1]])   # dieu kien tai t-1
    ii,jj=np.where(trig & c1); return {(cal[i],S[j]) for i,j in zip(ii,jj)}
with np.errstate(invalid='ignore'):
    ma50=AC>F['ma50']; hl=F['higher_low'].astype(bool); sl=F['ma50_slope10']>=0; near=(AC>=0.85*F['hi250'])
for tag,c in (('chi mua khi > MA50 (t-1)',ma50),('chi mua khi day cao dan',hl),('MA50 hoac day cao dan',ma50|hl),('MA50 doc len',sl),('cach dinh 52w <=15%',near),('MA50 & day cao dan',ma50&hl)):
    res(dict(B,pre_set=pset(c)),tag)
# tach cua
D=deals(r0['trades']); vk={(t['sym'],t['entry']) for t in r0['trades'] if t.get('door')=='V'}
for nm,X in (('cua chinh',[x for x in D if (x['sym'],x['entry']) not in vk]),('cua V',[x for x in D if (x['sym'],x['entry']) in vk])):
    print(nm,len(X),'win',round(np.mean([x['pnl_pct']>0 for x in X]),3),'tb',round(np.mean([x['pnl_pct'] for x in X]),2),'lai tr',round(sum(x['pnl_vnd'] for x in X)/1e6))
from collections import Counter
print(Counter(x['reason'] for x in D).most_common(12))
for rs,_ in Counter(x['reason'] for x in D).most_common(8):
    X=[x for x in D if x['reason']==rs]; print('  ',rs,len(X),'tb',round(np.mean([x['pnl_pct'] for x in X]),2),'lai tr',round(sum(x['pnl_vnd'] for x in X)/1e6))
