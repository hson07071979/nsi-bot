# -*- coding: utf-8 -*-
"""R53 (12/11/2026) — kiem dinh H1: cua chinh chi mua khi phien truoc (gia > MA50 HOAC day cao dan).
Moc so sanh 'PROD' = PROD voi h1_trend=False (PROD truoc 12/11/2026); bien the = PROD + dict(h1_trend=True, ...).
Chay: python research/r53_h1.py [phan]   phan: all | full | wf | mc | boot | deal
Ket qua: evidence/r53_h1_<phan>.json

CONG DAT (dat TRUOC khi chay, khong sua sau):
  G1 toan ky (chot 14:25 nhu PROD): loi nhuan >= PROD, PF >= PROD, sut giam <= PROD + 1 diem
  G2 walk-forward long 2021-2026 (chon bien the theo IS, ap cho nam OOS): OOS gop >= PROD; H1 co dinh
     khong thua PROD qua 5 diem o bat ky nam OOS nao; thang PROD >= 3/6 nam
  G3 Monte Carlo lo 10% tin hieu (60 lan): trung vi va p10 >= PROD
  G4 bootstrap khoi thang chenh lech loi suat ngay: P(H1 > PROD) >= 0,75
  G5 lenh that: PLX 06/01/2026 (+46,7%) khong bi chan
"""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E
from produce2 import PROD
from dealstats import deals, stats as dstats

H1 = dict(h1_trend=True)
P0 = dict(h1_trend=False)          # PROD truoc R53 (PROD hien tai da bat H1)
VARS = {
    'PROD': dict(P0),
    'H1 (MA50 hoac day cao dan 20)': dict(H1),
    'chi MA50': dict(H1, h1_mode='ma'),
    'chi day cao dan 20': dict(H1, h1_mode='hl'),
    'MA50 va day cao dan': dict(H1, h1_mode='and'),
    'MA30 hoac day 20': dict(H1, h1_ma=30),
    'MA50 hoac day 15': dict(H1, h1_win=15),
    'MA50 hoac day 30': dict(H1, h1_win=30),
}
OOS = [str(y) for y in range(2021, 2027)]
OUT = 'evidence'


def years(eq):
    g = {}
    for e in eq: g.setdefault(e[0][:4], []).append(float(e[1]))
    o = {}; p = None
    for y in sorted(g):
        s0 = p if p is not None else g[y][0]; o[y] = g[y][-1] / s0 - 1; p = g[y][-1]
    return o


def one(name, over, keep=False):
    r = E.run(dict(PROD, **over), log=False)
    m = E.metrics(r); st = dstats(r['trades'])
    out = dict(ten=name, cfg=over, ret=round(m['total_return'] * 100, 1), dd=round(m['maxdd'] * 100, 2), pf=m['pf'],
               sharpe=m['sharpe'], deals=st['deals'], win=st['winrate'], exp=st['expectancy'],
               nam={y: round(v * 100, 2) for y, v in years(r['eq']).items()})
    if keep: return out, r
    return out


def _job(a): return one(*a)


def pmap(jobs, procs=2):
    E.load()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(procs) as P:
        return P.map(_job, jobs)


def line(x):
    print(f"{x['ten']:34s} {x['ret']:8.1f}% DD {x['dd']:5.2f} PF {x['pf']} Sh {x['sharpe']} deals {x['deals']} win {x['win']} exp {x['exp']} | "
          + ' '.join(f"{y[2:]}:{v:.0f}" for y, v in x['nam'].items()), flush=True)


def dump(name, obj):
    os.makedirs(OUT, exist_ok=True)
    json.dump(obj, open(f'{OUT}/r53_h1_{name}.json', 'w'), ensure_ascii=False, indent=1, default=float)


def phan_full():
    jobs = [(k, v) for k, v in VARS.items()] + [('PROD dong cua', dict(P0, chot_phut=None)), ('H1 dong cua', dict(H1, chot_phut=None))]
    res = pmap(jobs)
    for x in res: line(x)
    dump('full', res)
    return res


def phan_wf(res=None):
    """Walk-forward LONG: moi nam OOS Y, chon bien the (ke ca PROD = khong loc) co loi nhuan gop IS tot nhat
    (2019..Y-1), ap cho Y. Bien the chay tron ky mot lan (bo may phu thuoc duong di), cat theo nam."""
    res = res or json.load(open(f'{OUT}/r53_h1_full.json'))
    V = {x['ten']: x for x in res if x['ten'] in VARS}
    folds = []; oos_sel = 1.0; oos_prod = 1.0; oos_h1 = 1.0
    for Y in OOS:
        isy = [y for y in V['PROD']['nam'] if y < Y]
        sc = {k: np.prod([1 + v['nam'][y] / 100 for y in isy]) for k, v in V.items()}
        best = max(sc, key=sc.get)
        r_sel = V[best]['nam'][Y]; r_p = V['PROD']['nam'][Y]; r_h = V['H1 (MA50 hoac day cao dan 20)']['nam'][Y]
        oos_sel *= 1 + r_sel / 100; oos_prod *= 1 + r_p / 100; oos_h1 *= 1 + r_h / 100
        folds.append(dict(nam=Y, chon=best, oos_chon=r_sel, oos_prod=r_p, oos_h1=r_h))
        print(f"OOS {Y}: chon '{best}' {r_sel:+.1f}% | PROD {r_p:+.1f}% | H1 {r_h:+.1f}%", flush=True)
    out = dict(folds=folds, oos_gop_chon=round((oos_sel - 1) * 100, 1), oos_gop_prod=round((oos_prod - 1) * 100, 1),
               oos_gop_h1=round((oos_h1 - 1) * 100, 1),
               h1_thang_nam=sum(1 for f in folds if f['oos_h1'] > f['oos_prod']),
               h1_thua_toi_da=round(min(f['oos_h1'] - f['oos_prod'] for f in folds), 2))
    print(json.dumps({k: v for k, v in out.items() if k != 'folds'}, ensure_ascii=False))
    dump('wf', out)
    return out


def phan_mc(n=60):
    jobs = []
    for s in range(1, n + 1):
        jobs.append((f'PROD#{s}', dict(P0, miss_prob=0.10, miss_seed=s)))
        jobs.append((f'H1#{s}', dict(H1, miss_prob=0.10, miss_seed=s)))
    res = pmap(jobs)
    P = np.array([x['ret'] for x in res if x['ten'].startswith('PROD')]); H = np.array([x['ret'] for x in res if x['ten'].startswith('H1')])
    Pd = np.array([x['dd'] for x in res if x['ten'].startswith('PROD')]); Hd = np.array([x['dd'] for x in res if x['ten'].startswith('H1')])
    out = dict(n=n, prod=dict(p10=float(np.percentile(P, 10)), p50=float(np.median(P)), p90=float(np.percentile(P, 90)), dd_p50=float(np.median(Pd)), dd_p90=float(np.percentile(Pd, 90))),
               h1=dict(p10=float(np.percentile(H, 10)), p50=float(np.median(H)), p90=float(np.percentile(H, 90)), dd_p50=float(np.median(Hd)), dd_p90=float(np.percentile(Hd, 90))),
               h1_hon_cung_hat=float(np.mean(H > P)))
    print(json.dumps(out, ensure_ascii=False))
    dump('mc', out)
    return out


def phan_boot_deal(B=2000):
    a, ra = one('PROD', dict(P0), keep=True); b, rb = one('H1', H1, keep=True)
    ea = {e[0]: float(e[1]) for e in ra['eq']}; eb = {e[0]: float(e[1]) for e in rb['eq']}
    ds = sorted(set(ea) & set(eb))
    va = np.array([ea[d] for d in ds]); vb = np.array([eb[d] for d in ds])
    diff = np.diff(np.log(vb)) - np.diff(np.log(va)); mon = np.array([d[:7] for d in ds[1:]])
    um = sorted(set(mon)); blocks = [diff[mon == m] for m in um]
    rng = np.random.default_rng(53); tot = []
    for _ in range(B):
        k = rng.integers(0, len(blocks), len(blocks)); tot.append(sum(blocks[i].sum() for i in k))
    tot = np.array(tot)
    yrs = len(ds) / 250
    boot = dict(p_h1_hon=float(np.mean(tot > 0)), vuot_nam_tb_pct=round(float(np.mean(tot) / yrs * 100), 2),
                ci90_pct_nam=[round(float(np.percentile(tot, 5) / yrs * 100), 2), round(float(np.percentile(tot, 95) / yrs * 100), 2)],
                so_thang=len(um))
    print('BOOT', json.dumps(boot, ensure_ascii=False))
    # lenh bi chan / lenh moi
    Da = {(x['sym'], x['entry']): x for x in deals(ra['trades'])}; Db = {(x['sym'], x['entry']): x for x in deals(rb['trades'])}
    chan = [Da[k] for k in Da if k not in Db]; moi = [Db[k] for k in Db if k not in Da]
    S = lambda X: dict(n=len(X), win=round(float(np.mean([x['pnl_pct'] > 0 for x in X])), 3) if X else None,
                       tb=round(float(np.mean([x['pnl_pct'] for x in X])), 2) if X else None,
                       lai_tr=round(sum(x['pnl_vnd'] for x in X) / 1e6))
    d, I, tls, sect = E.load(); XH = E.xu_huong(d, I, dict(PROD, **H1))
    cal = [str(x) for x in d['cal']]; ci = {x: i for i, x in enumerate(cal)}; sj = {str(s): j for j, s in enumerate(d['sym'])}
    def that(sym, ngay):
        i = ci.get(ngay); j = sj.get(sym)
        if i is None or j is None: return None
        return dict(ma=sym, ngay=ngay, xu_huong_phien_truoc=bool(XH[i - 1, j]),
                    gia_tren_ma50=bool(d['AdjClose'][i - 1, j] > I['ma50'][i - 1, j]),
                    trong_prod=[x['pnl_pct'] for k, x in Da.items() if k[0] == sym and abs(ci.get(k[1], -99) - i) <= 1])
    deal = dict(boot=boot, bi_chan=S(chan), lenh_moi=S(moi),
                bi_chan_chi_tiet=sorted([dict(ma=x['sym'], vao=x['entry'], lai=x['pnl_pct'], ly_do=x['reason'],
                                             cua=('V' if any(t.get('door') == 'V' for t in ra['trades'] if t['sym'] == x['sym'] and t['entry'] == x['entry']) else 'chinh'))
                                        for x in chan], key=lambda z: z['vao']),
                lenh_moi_chi_tiet=sorted([dict(ma=x['sym'], vao=x['entry'], lai=x['pnl_pct'], ly_do=x['reason']) for x in moi], key=lambda z: z['vao']),
                lenh_that=[that('PLX', '2026-01-06'), that('VCG', '2026-06-29')],
                ty_le_ma_qua_h1_trong_top=round(float(XH[-1].mean()), 3))
    print('chan', deal['bi_chan'], 'moi', deal['lenh_moi'], 'that', deal['lenh_that'])
    dump('deal', deal)
    return deal


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if p in ('all', 'full'): r = phan_full()
    if p in ('all', 'wf'): phan_wf()
    if p in ('all', 'boot', 'deal'): phan_boot_deal()
    if p in ('all', 'mc'): phan_mc(int(os.environ.get('NSEED', 60)))
