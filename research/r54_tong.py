# -*- coding: utf-8 -*-
"""R54 TONG — he thong moi (TOP120 + cua V 18% + nhoi mo rong) vs PROD cu: theo nam, truot gia, Monte Carlo."""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E
from produce2 import PROD, PRESETS
from dealstats import stats as dstats
CU = PRESETS['truoc_r54'][1]


def years(eq):
    g = {}
    for e in eq: g.setdefault(e[0][:4], []).append(float(e[1]))
    o = {}; p = None
    for y in sorted(g):
        s0 = p if p is not None else g[y][0]; o[y] = round((g[y][-1] / s0 - 1) * 100, 2); p = g[y][-1]
    return o


def one(a):
    nm, over = a
    r = E.run(dict(PROD, **over), log=False); m = E.metrics(r); st = dstats(r['trades'])
    return dict(ten=nm, ret=round(m['total_return'] * 100, 1), dd=round(m['maxdd'] * 100, 2), pf=m['pf'], cagr=m['cagr'],
                sharpe=m['sharpe'], deals=st['deals'], win=st['winrate'], exp=st['expectancy'], nam=years(r['eq']))


if __name__ == '__main__':
    E.load()
    import multiprocessing as mp
    jobs = [('cu', CU), ('moi', {}), ('cu truot 0,2%', dict(CU, slip=0.002)), ('moi truot 0,2%', dict(slip=0.002)),
            ('cu tu 2023', dict(CU, start='2023-01-03')), ('moi tu 2023', dict(start='2023-01-03'))]
    n = int(os.environ.get('NSEED', 100))
    jobs += [(f'cu#{s}', dict(CU, miss_prob=0.10, miss_seed=s)) for s in range(1, n + 1)]
    jobs += [(f'moi#{s}', dict(miss_prob=0.10, miss_seed=s)) for s in range(1, n + 1)]
    with mp.get_context('fork').Pool(2) as P:
        res = P.map(one, jobs)
    out = dict(chinh=[x for x in res if '#' not in x['ten']])
    for x in out['chinh']:
        print(x['ten'], x['ret'], 'PF', x['pf'], 'DD', x['dd'], 'lenh', x['deals'], 'thang', x['win'], x['nam'])
    for k in ('cu', 'moi'):
        X = [x for x in res if x['ten'].split('#')[0] == k and '#' in x['ten']]
        R = np.array([x['ret'] for x in X]); D = np.array([x['dd'] for x in X])
        out['mc_' + k] = dict(p10=round(float(np.percentile(R, 10)), 1), p50=round(float(np.median(R)), 1), p90=round(float(np.percentile(R, 90)), 1),
                             dd_p50=round(float(np.median(D)), 2), dd_p90=round(float(np.percentile(D, 90)), 2))
        print('MC', k, out['mc_' + k])
    A = [x['ret'] for x in res if x['ten'].startswith('cu#')]; B = [x['ret'] for x in res if x['ten'].startswith('moi#')]
    out['moi_hon_cu_cung_hat'] = float(np.mean(np.array(B) > np.array(A))); print('cung hat moi > cu', out['moi_hon_cu_cung_hat'])
    json.dump(out, open('evidence/r54_tong.json', 'w'), ensure_ascii=False, indent=1)
