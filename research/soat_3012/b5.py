import json,subprocess,sys,random,re
import numpy as np
z=np.load('/tmp/w2/data/fa.npz',allow_pickle=True);J={str(s):j for j,s in enumerate(z['sym'])};cal=[str(x) for x in z['cal']]
R='/home/claude/hson07071979/nguyensoninvest';git=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True,text=True).stdout
hit=[];n=0
for c in git('log','origin/main','--reverse','--since=2026-11-20','--format=%h','--','thresholds.json').split():
    t=json.loads(git('show',c+':thresholds.json'));d=t['asof'];k=cal.index(d)+1
    if k>=len(cal): continue
    for x in (t.get('cua_v') or {}).get('ds') or []:
        n+=1;j=J.get(x['sym']);p=z['PriceClose'][k,j]
        if p>=x['can']: hit.append((cal[k],x['sym'],float(p),x['can'],x.get('fa') or x.get('ly_do') or x.get('ok')))
print('46 cua V theo doi',n,'luot; cham gia:',hit)
sys.path.insert(0,'/home/claude/nguyensoninvest');import live_scan as L,inspect
print(inspect.signature(L.chi_watchlist),inspect.signature(L.ha_ma_tre))
print(inspect.getsource(L.chi_watchlist))
bad=0;N=0
for lvl in('MUA','MUA_DO','SAP_DU','DE_MAT','THEO_DOI'):
  for st in('cho','fa','khongdat','chan','loai',None):
    for ms in([],['ordimb'],['score'],['vol'],['score','vol'],['pct','vol','score']):
      for cam in(False,True):
        r=L.chi_watchlist(lvl,'x',st,ms,cam);r=r[0] if isinstance(r,tuple) else r;N+=1
        if r=='SAP_DU' and st!='cho' : bad+=1
        if lvl in('MUA','MUA_DO') and r!=lvl: print('doi muc mua',lvl,st,ms,r);bad+=1
        if lvl in('DE_MAT','THEO_DOI') and r in('MUA','SAP_DU'): bad+=1
print('47 to hop',N,'sai',bad)
