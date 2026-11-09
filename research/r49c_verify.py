# -*- coding: utf-8 -*-
"""R49c — kiem PROD moi (san 10 + lenh thu 3 x0,5 tu 10/11/2026) KHONG doi lich su:
backtest toi phien cuoi co du lieu phai trung tung lenh voi PROD cu (SAN_MOI=None, nth_mul=None).
Kem so doi chieu neu ap tu 2019 (nth_tu=None, SAN_MOI tu 2019) — phai ra ~ +1.117% nhu R49."""
import os, sys, json, datetime as dt, warnings; warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import prep
if not os.path.exists(prep.NGAY_FILE):
    import subprocess; subprocess.run([sys.executable, 'fetch_ngay_cong_bo.py'], check=True)
import engine2 as E
from produce2 import PROD


def chay(san_moi, over):
    prep.SAN_MOI = san_moi; prep._ngay_cache.clear(); E._CACHE.clear(); E.load()
    c = dict(PROD); c.update(over)
    r = E.run(c, log=True)
    return r, E.metrics(r)


rn, mn = chay(prep.SAN_MOI, {})   # PROD dung nhu dang chay
ro, mo = chay(None, dict(nth_mul=None, nth_tu=None, rot_mode=None))
ra, ma = chay((10, dt.date(2019, 1, 1)), dict(nth_tu=None, rot_mode=None))
_sm0 = prep.SAN_MOI
rb, mb = chay((10, dt.date(2019, 1, 1)), dict(nth_tu=None, rot_tu=None))
k = lambda r: [(t['sym'], t['entry'], t['exit'], t['sh'], t['pnl_vnd']) for t in r['trades']]
trung = k(rn) == k(ro) and [x[1] for x in rn['eq']] == [x[1] for x in ro['eq']]
pos = lambda r: sorted((p.sym, int(p.sh)) for p in r['pos'].values())
_dn = [{k: t[k] for k in ('sym','entry','exit','pnl_pct','reason')} for t in rb['trades'] if 'Đổi ngựa' in str(t.get('reason'))]
out = dict(asof=str(rn['cal'][-1]), trung_lich_su=trung, moi=mn, cu=mo, c50_tu_2019=ma, c50_doi_ngua_tu_2019=mb, doi_ngua=_dn,
           vi_the_moi=pos(rn), vi_the_cu=pos(ro))
print(json.dumps(out, ensure_ascii=False, default=str, indent=1))
os.makedirs('evidence', exist_ok=True)
json.dump(out, open('evidence/r49c_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, default=str, indent=1)
# 09/11: PROD ap tu dau -> 'moi' phai bang ban ap tu 2019 co doi ngua (~ +1.130,6%)
assert abs(mn['total_return'] - mb['total_return']) < 1e-9, 'PROD MOI KHAC BAN AP TU 2019'
