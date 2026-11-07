# -*- coding: utf-8 -*-
"""R36c (07/11/2026) — kiem DO BEN: san 45 ngay (PROD, ban C) vs san 10 ngay (ban B).
CHI NGHIEN CUU — khong doi PROD. MO_SOM tat trong bai nay (so sanh hai luat thuan).

  0. Lenh VIX 02/07/2025: cai gi chan co lenh (binding: cash / sector_cap / max_total /
     light / theoretical...), den luc do, % ly thuyet vs % thuc, cac vi the dang cam ngay do.
  1. Bo top 1/3/5 deal (dong gop NAV) cua moi ben.
  2. Bootstrap co hoan lai muc deal (5.000 lan): % lai trung binh moi deal.
  3. Monte Carlo lo 10% lenh x NSEED hat giong.
  4. Xao thu tu uu tien ngau nhien (rank_mode='random') x NSEED hat giong.
  5. Tung nam + 2 nua ky.
Ket qua: evidence/r36c_do_ben.json
"""
import os, sys, json, warnings; warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np
from multiprocessing import get_context
import prep

NSEED = int(os.environ.get('NSEED', '30'))
OUT = 'evidence/r36c_do_ben.json'
if not os.path.exists(prep.NGAY_FILE):
    import subprocess
    subprocess.run([sys.executable, 'fetch_ngay_cong_bo.py'], check=True)

_E = None; _C = None


def _dat(san):
    prep.MO_SOM = None; prep.NGAY_DA_NGUON = True; prep.SAN_NGAY = san; prep._ngay_cache.clear()


def _init(san):
    global _E, _C
    _dat(san)
    import engine2 as E
    from research import common as C
    E._CACHE.clear(); E.load(); _E = E; _C = C


def job(k):
    kind, sd = k
    c = dict(_C.PROD)
    if kind == 'mc': c.update(miss_prob=0.10, miss_seed=1000 + sd)
    else: c.update(rank_mode='random', rank_seed=sd)
    return kind, float(_E.metrics(_E.run(c, log=False))['total_return'])


def phien(san, ten):
    _init(san)
    s, r = _C.run({}, name=ten, keep=True)
    print(_C.line(s), flush=True)
    from dealstats import deals as D
    dl = D(r['trades'])
    nav0 = r['eq'][0][1]; navT = r['eq'][-1][1]
    top = sorted(dl, key=lambda x: -x['pnl_vnd'])
    bo_top = {k: round(float((navT - sum(x['pnl_vnd'] for x in top[:k])) / nav0 - 1), 4) for k in (1, 3, 5)}
    rng = np.random.default_rng(11)
    a = np.array([x.get('pnl_pct') or 0.0 for x in dl], float)
    b = np.array([a[rng.integers(0, len(a), len(a))].mean() for _ in range(5000)])
    boot = dict(n=len(a), tb=round(float(a.mean()), 3), p05=round(float(np.quantile(b, .05)), 3),
                p50=round(float(np.median(b)), 3), p95=round(float(np.quantile(b, .95)), 3))
    # 0. chan dan VIX
    vix = [g for g in r['signals'] if g['sym'] == 'VIX' and g['date'] == '2025-07-02']
    nav = {d: v for d, v, *_ in r['eq']}
    dang = sorted({(t['sym'], t['sector'], t['entry']) for t in r['trades']
                   if t['entry'] < '2025-07-02' <= t['exit']})
    cam = []
    for sym, sec, en in dang:
        von = sum(t['sh'] * t['entry_px'] for t in r['trades'] if t['sym'] == sym and t['entry'] == en)
        cam.append(dict(sym=sym, nganh=sec, mua=en, pct_nav_luc_mua=round(von / nav[en] * 100, 1) if nav.get(en) else None))
    vix_info = dict(lenh=[{k: g.get(k) for k in ('date', 'score', 'size_pct', 'theo_pct', 'binding', 'light', 'rmul', 'sector', 'mode')}
                          for g in vix], dang_cam=cam)
    print(ten, 'VIX 02/07/2025:', vix_info, flush=True)
    print(ten, 'bo top deal:', bo_top, '| boot:', boot, flush=True)
    with get_context('fork').Pool(int(os.environ.get('PROCS', 4))) as pool:
        res = pool.map(job, [('mc', i) for i in range(NSEED)] + [('rd', i) for i in range(NSEED)])
    mc = np.array([v for k, v in res if k == 'mc']); rd = np.array([v for k, v in res if k == 'rd'])
    q = lambda x: dict(p10=round(float(np.quantile(x, .1)), 3), p50=round(float(np.median(x)), 3),
                       p90=round(float(np.quantile(x, .9)), 3))
    out = dict(tom_tat=s, bo_top=bo_top, boot_deal=boot, mc=q(mc), xao_uu_tien=q(rd), vix=vix_info,
               mc_all=mc.round(3).tolist(), rd_all=rd.round(3).tolist())
    print(ten, 'MC:', out['mc'], '| xao uu tien:', out['xao_uu_tien'], flush=True)
    return out


A = phien(45, 'PROD_san45')
B = phien(10, 'B_san10')
# cap tung hat giong (cung hat giong -> cung lenh bi lo / cung thu tu) -> B thang bao nhieu lan
thang = dict(mc=int(sum(b > a for a, b in zip(A['mc_all'], B['mc_all']))),
             xao=int(sum(b > a for a, b in zip(A['rd_all'], B['rd_all']))), n=NSEED)
print('B thang A (cung hat giong):', thang)
_dat(45)
os.makedirs('evidence', exist_ok=True)
json.dump(dict(PROD_san45=A, B_san10=B, B_thang=thang), open(OUT, 'w', encoding='utf-8'),
          ensure_ascii=False, default=str, indent=1)
print('ghi', OUT)
