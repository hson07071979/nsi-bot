import sys,os,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'.')
import engine2 as E, multiprocessing as mp
from produce2 import PROD
from dealstats import stats
def yrs(eq):
    g={};o={};p=None
    for e in eq: g.setdefault(e[0][:4],[]).append(e[1])
    for y in sorted(g): s0=p if p else g[y][0]; o[y]=round((g[y][-1]/s0-1)*100); p=g[y][-1]
    return o
def one(a):
    b,s,sl=a; o=dict(base_range=b,slip=sl)
    if s: o.update(miss_prob=0.1,miss_seed=s)
    r=E.run(dict(PROD,**o),log=False);m=E.metrics(r)
    return dict(b=b,s=s,sl=sl,ret=m['total_return']*100,dd=m['maxdd']*100,pf=m['pf'],n=stats(r['trades'])['deals'],nam=None if s else yrs(r['eq']))
B=[0.20,0.21,0.22,0.23,0.24,0.25,0.26]
E.load()
with mp.get_context('fork').Pool(2) as P: res=P.map(one,[(b,0,sl) for b in B for sl in (0,0.002)]+[(b,s,0) for b in (0.22,0.23,0.24,0.25) for s in range(1,61)])
base={x['s']:x['ret'] for x in res if x['b']==0.24 and x['s']}
out={}
for b in B:
    f0=next(x for x in res if x['b']==b and not x['s'] and x['sl']==0); f2=next(x for x in res if x['b']==b and not x['s'] and x['sl']==0.002)
    M=[x for x in res if x['b']==b and x['s']]
    o=dict(ret=round(f0['ret']),dd=round(f0['dd'],2),pf=f0['pf'],lenh=f0['n'],ret_s2=round(f2['ret']),dd_s2=round(f2['dd'],2),nam=f0['nam'])
    if M:
        R=np.array([x['ret'] for x in M]);D=np.array([x['dd'] for x in M])
        o.update(mc_p10=round(float(np.percentile(R,10))),mc_p50=round(float(np.median(R))),mc_ddp90=round(float(np.percentile(D,90)),2),hon_024=round(float(np.mean([x['ret']>base[x['s']] for x in M])),2))
    out[str(b)]=o; print(b,o,flush=True)
json.dump(out,open('evidence/r55d_nen.json','w'),indent=1)
