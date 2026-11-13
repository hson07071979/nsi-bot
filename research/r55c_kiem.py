# -*- coding: utf-8 -*-
"""R55c — tim diem dao chieu cua v_size, va kiem cac ung vien: big_win 0,20, v_size, size_map Cam/Do (R37)."""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, engine2 as E
from produce2 import PROD
from dealstats import stats as dstats
SM = dict(PROD['size_map'])
VALL = {'PROD': {}, 'big_win 0,20': dict(big_win=0.20),
     'V 18%': dict(v_size=0.18), 'V 20%': dict(v_size=0.20), 'V 22%': dict(v_size=0.22), 'V 25%': dict(v_size=0.25), 'V 30%': dict(v_size=0.30),
     'Cam 0,45 Do 0,4 (R37)': dict(size_map=dict(SM, CAM=0.45, DO=0.4)),
     'bw20 + V 20%': dict(big_win=0.20, v_size=0.20), 'bw20 + V 25%': dict(big_win=0.20, v_size=0.25),
     'bw20 + V 30%': dict(big_win=0.20, v_size=0.30), 'bw20 + V 35%': dict(big_win=0.20, v_size=0.35)}
CHON = os.environ.get('CHON')
V = {k: v for k, v in VALL.items() if not CHON or k in CHON.split('|')}


def years(eq):
    g = {}
    for e in eq: g.setdefault(e[0][:4], []).append(float(e[1]))
    o = {}; p = None
    for y in sorted(g):
        s0 = p if p is not None else g[y][0]; o[y] = round((g[y][-1] / s0 - 1) * 100, 1); p = g[y][-1]
    return o


def one(a):
    nm, s, sl = a
    over = dict(V[nm], slip=sl)
    if s: over.update(miss_prob=0.10, miss_seed=s)
    r = E.run(dict(PROD, **over), log=False); m = E.metrics(r)
    return dict(nm=nm, s=s, sl=sl, ret=m['total_return'] * 100, dd=m['maxdd'] * 100, pf=m['pf'], deals=dstats(r['trades'])['deals'],
                nam=years(r['eq']) if not s else None)


if __name__ == '__main__':
    n = int(os.environ.get('NSEED', 60)); E.load()
    import multiprocessing as mp
    jobs = [(k, 0, sl) for k in V for sl in (0.0, 0.002)] + [(k, s, 0.0) for k in V for s in range(1, n + 1)]
    with mp.get_context('fork').Pool(2) as P:
        res = P.map(one, jobs)
    base = {x['s']: x['ret'] for x in res if x['nm'] == 'PROD' and x['s']}
    out = {}
    for k in V:
        f0 = next(x for x in res if x['nm'] == k and not x['s'] and x['sl'] == 0)
        f2 = next(x for x in res if x['nm'] == k and not x['s'] and x['sl'] == 0.002)
        M = [x for x in res if x['nm'] == k and x['s']]
        R = np.array([x['ret'] for x in M]); D = np.array([x['dd'] for x in M])
        out[k] = dict(ret=round(f0['ret']), dd=round(f0['dd'], 2), pf=f0['pf'], lenh=f0['deals'], ret_s2=round(f2['ret']), dd_s2=round(f2['dd'], 2),
                      mc_p10=round(float(np.percentile(R, 10))), mc_p50=round(float(np.median(R))), mc_dd_p90=round(float(np.percentile(D, 90)), 2),
                      hon=round(float(np.mean([x['ret'] > base[x['s']] for x in M])), 2), nam=f0['nam'])
        o = out[k]
        print(f"{k:24s} {o['ret']:6d}% DD {o['dd']:5.2f} PF {o['pf']} | truot0,2: {o['ret_s2']:6d}% DD {o['dd_s2']:5.2f} | MC p10 {o['mc_p10']} p50 {o['mc_p50']} DDp90 {o['mc_dd_p90']} hon {o['hon']} | "
              + ' '.join(f"{y[2:]}:{v:.0f}" for y, v in o['nam'].items()), flush=True)
    json.dump(out, open('evidence/r55c_kiem%s.json' % ('_' + os.environ['TAG'] if os.environ.get('TAG') else ''), 'w'), ensure_ascii=False, indent=1)
