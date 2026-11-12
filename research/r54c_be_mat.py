# -*- coding: utf-8 -*-
"""R54c (13/11/2026) — BE MAT top_n x v_up: TOP120 / V 18% co phai dinh (diem dao chieu) cua curve?
Ngoai vung TOP90-120 chi de VE curve, khong de chon (rang buoc cua anh Son)."""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, engine2 as E
from produce2 import PROD
from dealstats import stats as dstats
TOPS = [100, 105, 110, 115, 120, 125, 130, 140]
VUPS = [0.16, 0.17, 0.18, 0.19, 0.20, 0.22]


def one(a):
    t, v, sl = a
    r = E.run(dict(PROD, top_n=t, v_up=v, slip=sl), log=False); m = E.metrics(r)
    return dict(top=t, v=v, slip=sl, ret=round(m['total_return'] * 100, 1), pf=m['pf'], dd=round(m['maxdd'] * 100, 2), deals=dstats(r['trades'])['deals'])


if __name__ == '__main__':
    E.load()
    import multiprocessing as mp
    jobs = [(t, v, sl) for sl in (0.0, 0.002) for t in TOPS for v in VUPS]
    with mp.get_context('fork').Pool(2) as P:
        res = P.map(one, jobs)
    json.dump(res, open('evidence/r54c_be_mat.json', 'w'), indent=1)
    for sl in (0.0, 0.002):
        for key in ('ret', 'dd', 'deals'):
            print(f'\n== {key} (truot {sl*100:.1f}%) ==   ' + '  '.join(f'V{int(v*100):>2d}%' for v in VUPS))
            for t in TOPS:
                row = {x['v']: x[key] for x in res if x['top'] == t and x['slip'] == sl}
                print(f'TOP{t:<4d}' + ''.join(f'{row[v]:>8}' for v in VUPS))
