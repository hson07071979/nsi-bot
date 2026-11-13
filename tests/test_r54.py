# -*- coding: utf-8 -*-
"""R54 (12/11/2026) — tang so lenh: TOP120 + cua V nguong hoi 18%. Nut nhoi pyr_* mac dinh = luat cu.
Chay: python tests/test_r54.py  (phan bo may tu bo qua khi khong co data/fa.npz)"""
import os, sys, warnings
warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
HAVE = os.path.exists(os.path.join(ROOT, 'data', 'fa.npz'))
from produce2 import PROD, PRESETS


def test_prod_r54():
    assert PROD['top_n'] == 120 and PROD['v_up'] == 0.18 and PROD['v_win'] == 10
    assert 90 <= PROD['top_n'] <= 120                       # vung anh Son cho phep
    assert not [k for k in PROD if k.startswith('pyr_') and k != 'pyr_caps']   # nhoi mo rong KHONG len PROD
    assert PRESETS['truoc_r54'][1] == dict(top_n=110, v_up=0.20)
    # R55 (13/11/2026): lai lon 20%, cua V 30% NAV
    assert PROD['big_win'] == 0.20 and PROD['v_size'] == 0.30
    assert PRESETS['truoc_r55'][1] == dict(big_win=0.19, v_size=0.15)


def test_nut_nhoi_mac_dinh_bang_luat_cu():
    src = open(os.path.join(ROOT, 'engine2.py'), encoding='utf-8').read()
    assert "C.get('pyr_lights') or ('XANH',)" in src and "C.get('pyr_win') or (4,7)" in src
    assert "C.get('pyr_gain',0.10)" in src and "C.get('pyr_frac',0.5)" in src and "C.get('pyr_max',1)" in src
    import engine2 as E
    assert not [k for k in E.CFG if k.startswith('pyr_') and k != 'pyr_caps']


def test_trang_doc_so_tu_cau_hinh():
    p15 = open(os.path.join(ROOT, 'site', 'p15.js'), encoding='utf-8').read()
    assert '(CP.v_up ?? 0.18)' in p15 and 'từ 20% trở lên' not in p15
    assert '(CP.v_size ?? 0.30)' in p15 and 'mua thẳng 15% NAV' not in p15
    assert 'CP.top_n ?? 120' in open(os.path.join(ROOT, 'site', 'part2.js'), encoding='utf-8').read()


def test_bo_may_nut_nhoi_tuong_minh_bang_mac_dinh():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    import engine2 as E
    a = E.run(PROD, log=False)
    b = E.run(dict(PROD, pyr_lights=('XANH',), pyr_win=(4, 7), pyr_gain=0.10, pyr_frac=0.5, pyr_max=1), log=False)
    k = lambda r: [(t['sym'], t['entry'], t['exit'], t['pnl_vnd']) for t in r['trades']]
    assert k(a) == k(b)
    assert sum(1 for t in a['trades'] if t.get('door') == 'V') >= 50


if __name__ == '__main__':
    fs = [(k, v) for k, v in list(globals().items()) if k.startswith('test_') and callable(v)]
    bad = 0
    for k, f in fs:
        try:
            f(); print('PASS', k)
        except Exception as e:
            bad += 1; print('FAIL', k, repr(e)[:300])
    print(f'{len(fs) - bad}/{len(fs)} passed'); sys.exit(1 if bad else 0)
