# -*- coding: utf-8 -*-
"""R55 (13/11/2026) — moi con so cua PROD (sau R54) da o dinh / giua vung phang chua?
Bo sung cac num robustness.py (perturb) KHONG quet: bien do, GTGD, bien dong, do dai nen, luat ban, cua V, chia von.
Mot num moi lan, quanh gia tri PROD. Chay: python research/r55_dinh_curve.py [slip]"""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import engine2 as E
from produce2 import PROD
from dealstats import stats as dstats
SL = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
PL = PROD['profit_lock']
GRID = [
    ('trig_hose', 'ĐK1 biên độ HOSE', [0.050, 0.053, 0.056, 0.058, 0.060, 0.062]),
    ('trig_hnx', 'ĐK1 biên độ HNX', [0.080, 0.085, 0.088, 0.090, 0.095]),
    ('gtgd_min', 'ĐK3 GTGD phiên (tỷ)', [10e9, 12e9, 15e9, 18e9, 20e9, 25e9]),
    ('volat_min', 'ĐK7 biến động TB20', [0.010, 0.0125, 0.015, 0.0175, 0.020]),
    ('base_len', 'Độ dài nền (phiên)', [20, 25, 30, 35, 40]),
    ('mo_by', 'Không chạy: phiên kiểm', [2, 3, 4, 5]),
    ('mo_need', 'Không chạy: lãi cần đạt', [0.0, 0.005, 0.01, 0.015, 0.02, 0.03]),
    ('t_valve', 'Van thời gian', [3, 4, 5]),
    ('stop', 'Cắt lỗ', [-0.05, -0.06, -0.07, -0.08, -0.10]),
    ('trail_fast', 'MA để lãi chạy', [5, 10, 20]),
    ('conf', 'Số phiên xác nhận gãy MA', [1, 2, 3]),
    ('big_win', 'Ngưỡng lãi lớn', [0.17, 0.19, 0.20, 0.21, 0.22, 0.25]),
    ('profit_lock', 'Khoá lãi 3 nấc (nhân hệ số)', [[[a * k, b * k] for a, b in PL] for k in (0.75, 0.9, 1.0, 1.1, 1.25)] + [[]]),
    ('v_size', 'Cửa V: cỡ lệnh', [0.10, 0.12, 0.15, 0.18, 0.20]),
    ('v_brk', 'Cửa V: độ thủng nền', [0.03, 0.05, 0.07, 0.09, 0.11]),
    ('v_base', 'Cửa V: biên độ nền trước', [0.18, 0.21, 0.24, 0.27, 0.30]),
    ('v_win', 'Cửa V: cửa sổ đáy (phiên)', [7, 8, 10, 12, 15]),
    ('v_hold_cap', 'Cửa V: giữ tối đa (phiên)', [20, 30, 40, 50, 60]),
    ('v_max_n', 'Cửa V: số mã tối đa', [2, 3, 4, 5]),
    ('max_pos', 'Trần một mã', [0.40, 0.45, 0.50, 0.55, 0.60]),
    ('sector_cap', 'Trần ngành', [0.25, 0.30, 0.35, 0.40]),
    ('nth_mul', 'Lệnh thứ 3+: hệ số', [(2, 0.35), (2, 0.5), (2, 0.65), (2, 0.8), (2, 1.0)]),
    ('size_map', 'Hệ số đèn Vàng', [dict(PROD['size_map'], VANG=x) for x in (0.4, 0.5, 0.6, 0.7, 0.8)]),
]


def one(a):
    k, v = a
    r = E.run(dict(PROD, **{k: v}, slip=SL), log=False); m = E.metrics(r)
    return dict(k=k, v=v, ret=round(m['total_return'] * 100, 1), pf=m['pf'], dd=round(m['maxdd'] * 100, 2),
                sh=m['sharpe'], deals=dstats(r['trades'])['deals'], win=round(m['winrate'], 3))


if __name__ == '__main__':
    E.load()
    import multiprocessing as mp
    jobs = [(k, v) for k, _, vs in GRID for v in vs]
    with mp.get_context('fork').Pool(2) as P:
        res = P.map(one, jobs)
    json.dump(dict(slip=SL, rows=res), open(f'evidence/r55_dinh_curve_s{int(SL*1000)}.json', 'w'), ensure_ascii=False, indent=1, default=str)
    for k, ten, vs in GRID:
        print(f'\n== {k} — {ten}')
        for x in [x for x in res if x['k'] == k]:
            cur = (x['v'] == PROD.get(k))
            vv = x['v'] if k not in ('profit_lock', 'size_map') else (x['v'] if k == 'profit_lock' and x['v'] == [] else (round(x['v'][0][0], 3) if k == 'profit_lock' else x['v']['VANG']))
            print(f"  {str(vv):10s} {'<PROD' if cur else '     '} ret {x['ret']:7.0f}% PF {x['pf']} DD {x['dd']:5.2f} Sh {x['sh']} lenh {x['deals']}", flush=True)
