# -*- coding: utf-8 -*-
"""R55b — Monte Carlo (lo 10% lenh) cho cac num chua o dinh: big_win, nth_mul, v_size, trig_hose."""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, engine2 as E
from produce2 import PROD
V = {'PROD': {}, 'big_win 0,20': dict(big_win=0.20), 'big_win 0,21': dict(big_win=0.21),
     'lenh 3+ x0,65': dict(nth_mul=(2, 0.65)), 'cua V 18% NAV': dict(v_size=0.18), 'cua V 20% NAV': dict(v_size=0.20),
     'bien do HOSE 6,0%': dict(trig_hose=0.060)}


def one(a):
    nm, s = a
    r = E.run(dict(PROD, **V[nm], miss_prob=0.10, miss_seed=s), log=False); m = E.metrics(r)
    return nm, s, m['total_return'] * 100, m['maxdd'] * 100


if __name__ == '__main__':
    n = int(os.environ.get('NSEED', 60)); E.load()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(2) as P:
        res = P.map(one, [(k, s) for k in V for s in range(1, n + 1)])
    base = {s: r for k, s, r, d in res if k == 'PROD'}
    out = {}
    for k in V:
        R = np.array([r for kk, s, r, d in res if kk == k]); D = np.array([d for kk, s, r, d in res if kk == k])
        hon = np.mean([r > base[s] for kk, s, r, d in res if kk == k]) if k != 'PROD' else None
        out[k] = dict(p10=round(float(np.percentile(R, 10))), p50=round(float(np.median(R))), p90=round(float(np.percentile(R, 90))),
                      dd_p50=round(float(np.median(D)), 2), dd_p90=round(float(np.percentile(D, 90)), 2), hon_prod_cung_hat=hon)
        print(k, out[k], flush=True)
    json.dump(out, open('evidence/r55b_mc.json', 'w'), ensure_ascii=False, indent=1)
