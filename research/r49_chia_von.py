# -*- coding: utf-8 -*-
"""R49 (07/11/2026) — 3 huong giam rui ro "trung/truot" do KET VON, chay tren CA san 45 (PROD) va san 10.
CHI NGHIEN CUU — khong doi PROD, khong dang web. Moi cong tac engine mac dinh TAT.

Boi canh (R36b/c): hai san ngang nhau o cap deal; chenh lech ca ky do mot lan ket von (TCB giu
suat -> VIX +144% chi vao 6,7% NAV). Cau hoi: sua cach chia von co (1) thu hep khoang cach 45 vs 10,
(2) thu hep do phan tan MC / xao uu tien, ma khong mat lai?

Bien the (moi bien the doi MOT lop):
  base            PROD
  B_tran90/80     max_total 0,90 / 0,80 (giu von trong)
  C_thu3_70/50    dang cam >= 2 ma -> lenh moi x0,7 / x0,5   (LUU Y: lam nho lenh do -> trai luat chu)
  A_lo / A_duoi5 / A_batky   doi ngua: tin hieu moi bi kep von (< 50% co ly thuyet) -> ban ATC ma
                  lai thap nhat (da ve tk T+3, khong phai lenh do chua xac nhan) neu ma do dang lo /
                  lai < 5% / bat ky
Moi bien the x moi san: chay day du + bo top 1/3/5 deal + MC lo 10% lenh x NSEED + xao uu tien x NSEED.
Ket qua: evidence/r49_chia_von.json
"""
import os, sys, json, warnings; warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np
from multiprocessing import get_context
import prep

NSEED = int(os.environ.get('NSEED', '20'))
PROCS = int(os.environ.get('PROCS', '4'))
OUT = 'evidence/r49_chia_von.json'
if not os.path.exists(prep.NGAY_FILE):
    import subprocess
    subprocess.run([sys.executable, 'fetch_ngay_cong_bo.py'], check=True)

_BIEN_DU = {
    'base': {},
    'B_tran90': dict(max_total=0.90),
    'B_tran80': dict(max_total=0.80),
    'C_thu3_70': dict(nth_mul=(2, 0.70)),
    'C_thu3_50': dict(nth_mul=(2, 0.50)),
    'A_lo': dict(rot_mode='lo'),
    'A_duoi5': dict(rot_mode='duoi5'),
    'A_batky': dict(rot_mode='bat_ky'),
}
# R49b: gop C_thu3_50 + A_duoi5 (chi chay khi R49B=1)
_BIEN_B = {
    'base': {},
    'C_thu3_50': dict(nth_mul=(2, 0.50)),
    'A_duoi5': dict(rot_mode='duoi5'),
    'C50_A5': dict(nth_mul=(2, 0.50), rot_mode='duoi5'),
    'C70_A5': dict(nth_mul=(2, 0.70), rot_mode='duoi5'),
}
BIEN = _BIEN_B if os.environ.get('R49B') == '1' else _BIEN_DU
if os.environ.get('R49B') == '1': OUT = 'evidence/r49b_gop.json'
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
    ten, kind, sd = k
    c = dict(_C.PROD); c.update(BIEN[ten])
    if kind == 'mc': c.update(miss_prob=0.10, miss_seed=1000 + sd)
    elif kind == 'rd': c.update(rank_mode='random', rank_seed=sd)
    if kind != 'full':
        return ten, kind, float(_E.metrics(_E.run(c, log=False))['total_return'])
    r = _E.run(c, log=True)
    s = _C.summarize(r, ten)
    from dealstats import deals as D
    dl = D(r['trades'])
    nav0 = r['eq'][0][1]; navT = r['eq'][-1][1]
    top = sorted(dl, key=lambda x: -x['pnl_vnd'])
    s['bo_top'] = {k: round(float((navT - sum(x['pnl_vnd'] for x in top[:k])) / nav0 - 1), 4) for k in (1, 3, 5)}
    a = np.array([x.get('pnl_pct') or 0.0 for x in dl], float)
    rng = np.random.default_rng(11)
    b = np.array([a[rng.integers(0, len(a), len(a))].mean() for _ in range(3000)])
    s['boot_deal'] = dict(tb=round(float(a.mean()), 3), p05=round(float(np.quantile(b, .05)), 3),
                          p95=round(float(np.quantile(b, .95)), 3))
    rot = [t for t in r['trades'] if str(t.get('reason', '')).startswith('R49')]
    s['doi_ngua'] = dict(n=len(rot), pnl_ban_ra_tb=round(float(np.mean([t['pnl_pct'] for t in rot])), 2) if rot else None,
                         vi_du=[{k: t[k] for k in ('sym', 'entry', 'exit', 'pnl_pct', 'reason')} for t in rot[:15]])
    s['vix_2025_07_02'] = [{k: g.get(k) for k in ('size_pct', 'theo_pct', 'binding')}
                           for g in r['signals'] if g['sym'] == 'VIX' and g['date'] == '2025-07-02']
    s['co_lenh_tb'] = round(float(np.mean([g['size_pct'] for g in r['signals']])), 2) if r['signals'] else None
    return ten, kind, s


def q(x):
    x = np.array(x)
    return dict(p10=round(float(np.quantile(x, .1)), 3), p50=round(float(np.median(x)), 3),
                p90=round(float(np.quantile(x, .9)), 3), rong=round(float(np.quantile(x, .9) - np.quantile(x, .1)), 3))


def phien(san):
    _init(san)
    jobs = [(t, 'full', 0) for t in BIEN] + [(t, k, i) for t in BIEN for k in ('mc', 'rd') for i in range(NSEED)]
    with get_context('fork').Pool(PROCS) as pool:
        res = pool.map(job, jobs)
    out = {}
    for t in BIEN:
        full = [v for a, k, v in res if a == t and k == 'full'][0]
        mc = [v for a, k, v in res if a == t and k == 'mc']; rd = [v for a, k, v in res if a == t and k == 'rd']
        out[t] = dict(full=full, mc=q(mc), xao=q(rd), mc_all=[round(v, 3) for v in mc], rd_all=[round(v, 3) for v in rd])
        m = full['metrics']
        print(f"san{san} {t:10s} {m['total_return']*100:+8.1f}% DD {m['maxdd']*100:5.2f}% PF {m['pf']} "
              f"deals {full['unique_deals']} | bo top5 {full['bo_top'][5]*100:+.0f}% | MC {out[t]['mc']} | xao {out[t]['xao']} "
              f"| doi ngua {full['doi_ngua']['n']} | VIX {full['vix_2025_07_02']}", flush=True)
    return out


R45 = phien(45)
R10 = phien(10)
so = {}
for t in BIEN:
    a, b = R45[t], R10[t]
    so[t] = dict(
        lech_full=round(a['full']['metrics']['total_return'] - b['full']['metrics']['total_return'], 3),
        lech_mc_p50=round(a['mc']['p50'] - b['mc']['p50'], 3), lech_xao_p50=round(a['xao']['p50'] - b['xao']['p50'], 3),
        san10_thang_mc=int(sum(y > x for x, y in zip(a['mc_all'], b['mc_all']))),
        san10_thang_xao=int(sum(y > x for x, y in zip(a['rd_all'], b['rd_all']))), n=NSEED)
    print('45 vs 10', t, so[t], flush=True)
_dat(45)
os.makedirs('evidence', exist_ok=True)
json.dump(dict(bien_the=BIEN, san45=R45, san10=R10, so_sanh=so, nseed=NSEED),
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, default=str, indent=1)
print('ghi', OUT)
