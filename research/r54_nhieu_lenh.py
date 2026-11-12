# -*- coding: utf-8 -*-
"""R54 (12/11/2026) — TANG SO LENH ma khong lam hong he thong (anh Son: moi gioi, chap nhan lai it hon chut).
Moi bien the = PROD + MOT nut (doi mot thu moi lan). Khong doi PROD.
CONG (dat truoc khi chay):
  C1 so lenh >= PROD x 1,10
  C2 loi nhuan toan ky >= 90% PROD;  PF >= 4,0;  sut giam <= PROD + 2 diem
  C3 tung nam 2021-2026 khong kem PROD qua 8 diem
  C4 Monte Carlo lo 10% lenh (100 lan): p10 >= 90% p10 PROD, trung vi >= 90% trung vi PROD
Chay: python research/r54_nhieu_lenh.py [sweep|mc]"""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E
from produce2 import PROD
from dealstats import stats as dstats

VARS = {
    'PROD': {},
    'TOP120': dict(top_n=120),
    'diem san 40': dict(score_floor=40),
    'nen 28%': dict(base_range=0.28),
    'DK9 1,2': dict(ordimb_min=1.2),
    'toi da 2 lenh do treo': dict(max_unconf=2),
    'KL 1,8x (nghien cuu)': dict(vol_floor=1.8),
    'GTGD 10 ty': dict(gtgd_min=10e9),
    'bien do 5% / 8%': dict(trig_hose=0.05, trig_hnx=0.08),
    'toi da 15 ma': dict(max_pos_n=15),
    'cua V 4 ma, 2/phien': dict(v_max_n=4, v_per_day=2),
    'cua V hoi 18%': dict(v_up=0.18),
    # vong 2: lan can (do ben) + ghep hai nut tot nhat vong 1
    'TOP115': dict(top_n=115),
    'cua V hoi 16%': dict(v_up=0.16),
    'cua V hoi 17%': dict(v_up=0.17),
    'cua V hoi 19%': dict(v_up=0.19),
    'TOP120 + V 18%': dict(top_n=120, v_up=0.18),
    'TOP115 + V 18%': dict(top_n=115, v_up=0.18),
    'TOP120 + V 17%': dict(top_n=120, v_up=0.17),
    'TOP120 + V 19%': dict(top_n=120, v_up=0.19),
    'TOP120 + V 18% + V 4 ma': dict(top_n=120, v_up=0.18, v_max_n=4, v_per_day=2),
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
    r = E.run(dict(PROD, **over), log=False)
    m = E.metrics(r); st = dstats(r['trades'])
    nv = sum(1 for t in r['trades'] if t.get('door') == 'V')
    return dict(ten=name, cfg=over, ret=round(m['total_return'] * 100, 1), dd=round(m['maxdd'] * 100, 2), pf=m['pf'],
                sharpe=m['sharpe'], deals=st['deals'], win=st['winrate'], exp=st['expectancy'], v=nv, nam=years(r['eq']))


def pmap(jobs, procs=2):
    E.load()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(procs) as P:
        return P.map(one, jobs)


def gates(x, P):
    yrs = [y for y in x['nam'] if y >= '2021']
    worst = min(x['nam'][y] - P['nam'][y] for y in yrs)
    return dict(C1=x['deals'] >= P['deals'] * 1.10,
                C2=(x['ret'] >= 0.9 * P['ret'] and (x['pf'] or 0) >= 4.0 and x['dd'] <= P['dd'] + 2),
                C3=worst >= -8, nam_kem_nhat=round(worst, 1))


if __name__ == '__main__':
    part = sys.argv[1] if len(sys.argv) > 1 else 'sweep'
    if part == 'sweep':
        res = pmap(list(VARS.items()))
        P = res[0]
        for x in res:
            g = gates(x, P); x['cong'] = g
            print(f"{x['ten']:24s} lenh {x['deals']:3d} (V {x['v']:2d}) ret {x['ret']:8.1f}% PF {x['pf']} DD {x['dd']:5.2f} win {x['win']} exp {x['exp']} | "
                  f"C1 {'D' if g['C1'] else '-'} C2 {'D' if g['C2'] else '-'} C3 {'D' if g['C3'] else '-'} ({g['nam_kem_nhat']}) | "
                  + ' '.join(f"{y[2:]}:{v:.0f}" for y, v in x['nam'].items()), flush=True)
        json.dump(res, open('evidence/r54_sweep.json', 'w'), ensure_ascii=False, indent=1)
    else:
        names = sys.argv[2].split('|')
        n = int(os.environ.get('NSEED', 100))
        jobs = []
        for nm in names:
            for s in range(1, n + 1):
                jobs.append((f'{nm}#{s}', dict(VARS[nm], miss_prob=0.10, miss_seed=s)))
        res = pmap(jobs)
        out = {}
        for nm in names:
            R = np.array([x['ret'] for x in res if x['ten'].split('#')[0] == nm]); D = np.array([x['dd'] for x in res if x['ten'].split('#')[0] == nm])
            L = np.array([x['deals'] for x in res if x['ten'].split('#')[0] == nm])
            out[nm] = dict(p10=round(float(np.percentile(R, 10)), 1), p50=round(float(np.median(R)), 1), p90=round(float(np.percentile(R, 90)), 1),
                           dd_p50=round(float(np.median(D)), 2), dd_p90=round(float(np.percentile(D, 90)), 2), lenh_p50=float(np.median(L)))
            print(nm, out[nm], flush=True)
        json.dump(out, open(f'evidence/r54_mc_{len(names)}.json', 'w'), ensure_ascii=False, indent=1)
