# -*- coding: utf-8 -*-
"""R54b (12/11/2026) — LENH NHOI (pyramid): noi tung nut mot, nen = PROD nhanh R54 (TOP120 + V 18%).
PROD hien tai: phien 4-7 sau mua, lai >= 10%, gia >= 99,9% dinh 10 phien, CHI den XANH, 1 lan, them 50%.
CONG (dat truoc): so lan nhoi >= nen + 20%; loi nhuan >= 95% nen; PF >= 4,0; DD <= nen + 1,5 diem;
  tung nam 2021-26 khong kem nen qua 6 diem; Monte Carlo lo 10% x100: p10 va trung vi >= 95% nen.
Chay: python research/r54b_nhoi.py [sweep|mc "ten|ten"] [base=r54|cu]"""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E
from produce2 import PROD
from dealstats import stats as dstats

BASE = dict(PROD)
if 'base=cu' in sys.argv: BASE.update(top_n=110, v_up=0.20)
XV = ('XANH', 'VANG')
VARS = {
    'nen (nhoi nhu PROD)': {},
    'khong nhoi': dict(use_pyramid=False),
    'den Xanh + Vang': dict(pyr_lights=XV),
    'lai >= 8%': dict(pyr_gain=0.08),
    'lai >= 6%': dict(pyr_gain=0.06),
    'cua so phien 3-10': dict(pyr_win=(3, 10)),
    'cua so phien 4-15': dict(pyr_win=(4, 15)),
    'nhoi 2 lan (4-15, +5%)': dict(pyr_max=2, pyr_win=(4, 15)),
    'nhoi 3 lan (4-20, +5%)': dict(pyr_max=3, pyr_win=(4, 20)),
    'them 30%': dict(pyr_frac=0.3),
    'them 100%': dict(pyr_frac=1.0),
    'Xanh+Vang + 2 lan': dict(pyr_lights=XV, pyr_max=2, pyr_win=(4, 15)),
    'Xanh+Vang + lai 8%': dict(pyr_lights=XV, pyr_gain=0.08),
    'Xanh+Vang + 2 lan + 30%': dict(pyr_lights=XV, pyr_max=2, pyr_win=(4, 15), pyr_frac=0.3),
    'Xanh+Vang + 3-10': dict(pyr_lights=XV, pyr_win=(3, 10)),
}


def years(eq):
    g = {}
    for e in eq: g.setdefault(e[0][:4], []).append(float(e[1]))
    o = {}; p = None
    for y in sorted(g):
        s0 = p if p is not None else g[y][0]; o[y] = round((g[y][-1] / s0 - 1) * 100, 2); p = g[y][-1]
    return o


def one(a):
    name, over = a
    r = E.run(dict(BASE, **over), log=True)
    m = E.metrics(r); st = dstats(r['trades'])
    n_add = sum(len(getattr(p, 'adds', []) or []) for p in r['pos'].values())
    # dem lan nhoi: lenh co pyr_date (lan cuoi) + so adds ghi trong trade neu co
    n_add += sum(int(t.get('n_adds') or (1 if t.get('pyr_date') else 0)) for t in r['trades'] if t.get('part') is not True)
    return dict(ten=name, cfg={k: list(v) if isinstance(v, tuple) else v for k, v in over.items()}, ret=round(m['total_return'] * 100, 1),
                dd=round(m['maxdd'] * 100, 2), pf=m['pf'], sharpe=m['sharpe'], deals=st['deals'], win=st['winrate'], exp=st['expectancy'],
                nhoi=n_add, nam=years(r['eq']))


def pmap(jobs, procs=2):
    E.load()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(procs) as P:
        return P.map(one, jobs)


if __name__ == '__main__':
    part = sys.argv[1] if len(sys.argv) > 1 else 'sweep'
    tag = 'cu' if 'base=cu' in sys.argv else 'r54'
    if part == 'sweep':
        res = pmap(list(VARS.items())); B = res[0]
        for x in res:
            worst = min(x['nam'][y] - B['nam'][y] for y in x['nam'] if y >= '2021')
            ok = dict(nhoi=x['nhoi'] >= B['nhoi'] * 1.2, lai=(x['ret'] >= 0.95 * B['ret'] and (x['pf'] or 0) >= 4.0 and x['dd'] <= B['dd'] + 1.5), nam=worst >= -6)
            x['cong'] = dict(ok, nam_kem_nhat=round(worst, 1))
            print(f"{x['ten']:26s} nhoi {x['nhoi']:3d} lenh {x['deals']} ret {x['ret']:8.1f}% PF {x['pf']} DD {x['dd']:5.2f} win {x['win']} exp {x['exp']} | "
                  f"nhoi {'D' if ok['nhoi'] else '-'} lai {'D' if ok['lai'] else '-'} nam {'D' if ok['nam'] else '-'} ({worst:.1f}) | "
                  + ' '.join(f"{y[2:]}:{v:.0f}" for y, v in x['nam'].items()), flush=True)
        json.dump(res, open(f'evidence/r54b_nhoi_sweep_{tag}.json', 'w'), ensure_ascii=False, indent=1)
    else:
        names = sys.argv[2].split('|'); n = int(os.environ.get('NSEED', 100))
        jobs = [(f'{nm}#{s}', dict(VARS[nm], miss_prob=0.10, miss_seed=s)) for nm in names for s in range(1, n + 1)]
        res = pmap(jobs); out = {}
        for nm in names:
            X = [x for x in res if x['ten'].split('#')[0] == nm]
            R = np.array([x['ret'] for x in X]); D = np.array([x['dd'] for x in X])
            out[nm] = dict(p10=round(float(np.percentile(R, 10)), 1), p50=round(float(np.median(R)), 1), p90=round(float(np.percentile(R, 90)), 1),
                           dd_p50=round(float(np.median(D)), 2), dd_p90=round(float(np.percentile(D, 90)), 2))
            print(nm, out[nm], flush=True)
        json.dump(out, open(f'evidence/r54b_nhoi_mc_{tag}.json', 'w'), ensure_ascii=False, indent=1)
