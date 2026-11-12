import sys,json,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'.'); import numpy as np
from research.ee_v3 import context as CX
import engine2 as E; from produce2 import PROD; from dealstats import deals
d,I,tls,sect=E.load(); ctx=CX.load(); F=ctx['F']; cal=[str(x) for x in d['cal']]; ci={x:i for i,x in enumerate(cal)}; sj={str(s):j for j,s in enumerate(d['sym'])}; AC=d['AdjClose']
r=E.run(dict(PROD,chot_phut=None),log=False); D=deals(r['trades']); vk={(t['sym'],t['entry']) for t in r['trades'] if t.get('door')=='V'}
ok=lambda x:(lambda t,j: bool(AC[t,j]>F['ma50'][t,j]) or bool(F['higher_low'][t,j]))(ci[x['entry']]-1,sj[x['sym']])
M=[x for x in D if (x['sym'],x['entry']) not in vk]
blk=[x for x in M if not ok(x)]
print('cua chinh',len(M),'bi loc',len(blk),'win',round(np.mean([x['pnl_pct']>0 for x in blk]),2),'tb',round(np.mean([x['pnl_pct'] for x in blk]),2),'lai tr',round(sum(x['pnl_vnd'] for x in blk)/1e6))
print('lenh bi loc lai >15%:',[(x['sym'],x['entry'],x['pnl_pct']) for x in blk if x['pnl_pct']>15])
from collections import Counter; print(Counter(x['reason'][:22] for x in blk))
print('theo nam bi loc',{y:(n,) for y,n in sorted(Counter(x['entry'][:4] for x in blk).items())}, {y:round(sum(x['pnl_vnd'] for x in blk if x['entry'][:4]==y)/1e6) for y in sorted({x['entry'][:4] for x in blk})})
for s,dd in (('PLX','2026-01-06'),('VCG','2026-06-29')):
    x=[q for q in D if q['sym']==s and q['entry']==dd]; print(s,dd,x[0]['pnl_pct'] if x else 'khong co', 'qua loc' if x and ok(x[0]) else 'BI LOC/na')
