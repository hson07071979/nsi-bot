# -*- coding: utf-8 -*-
"""CUA V (R50, PROD tu 11/11/2026) — cua vao thu hai: ma pha nen roi giat nguoc chu V.
Khoa lai: (1) tin hieu khong nhin truoc, (2) luat mua dung PROD (co, 1 ma/phien, toi da 3 vi the, cua chinh
khong bi dong), (3) bang theo doi cho phien toi khop tin hieu bo may, (4) tran thoi gian trong exit_rules,
(5) tat cua V thi khong con lenh V nao. Phan can du lieu tu bo qua khi khong co data/fa.npz (CI)."""
import os, sys, warnings
warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
HAVE = os.path.exists(os.path.join(ROOT, 'data', 'fa.npz'))
from produce2 import PROD
import exit_rules as ER
import allocator as AL


def test_prod_bat_cua_v_dung_cau_hinh():
    assert PROD.get('v_door') is True and PROD.get('v_exit') == 'main'
    assert PROD['v_size'] <= 0.30 and PROD['v_max_n'] == 3 and PROD['v_per_day'] == 1   # R55 13/11/2026: v_size 15% -> 30%
    assert PROD['v_hold_cap'] == 40 and PROD['v_up'] == 0.18 and PROD['v_win'] == 10   # R54 12/11/2026: v_up 20% -> 18%


def test_exit_rules_tran_thoi_gian_chi_cho_cua_v():
    C = dict(PROD)
    d = ER.decide(C, 0.07, 0.10, 40, door='V')
    assert d['rule'] == 'Cửa V: hết 40 phiên', d
    assert ER.decide(C, 0.07, 0.10, 39, door='V')['rule'] is None
    assert ER.decide(C, 0.07, 0.10, 60)['rule'] is None                       # cua chinh: khong co tran thoi gian
    # luat som hon van thang: hard stop, khoa lai
    assert ER.decide(C, -0.11, 0.0, 41, door='V')['rule'].startswith('Hard stop')
    k = ER.ke_hoach_ban(C, 10000.0, 0.10, 40, [10700.0] * 35, door='V')
    assert k['viec'] == 'BAN' and 'Cửa V' in k['ly_do'], k
    assert ER.ke_hoach_ban(C, 10000.0, 0.10, 40, [10700.0] * 35)['viec'] != 'BAN'


def test_cua_v_khong_bi_doi_ngua_va_khong_dem_lenh_thu_3():
    C = dict(PROD)
    ds = [dict(sym='AAA', gain=0.01, held=5, stage=0, hard='V'), dict(sym='BBB', gain=0.03, held=5, stage=0, hard=None)]
    assert AL.chon_doi_ngua(ds, C)['sym'] == 'BBB'
    # co lenh cua V: v_size NAV (30% tu R55), khong nhan den, khong x0,5
    A = AL.entry_target(1e9, 1e9, 0.0, 0.0, 0, None, cfg=dict(C, base_size=C['v_size'], nth_mul=None), light_mul=1.0)
    assert abs(A['actual'] - C['v_size'] * 1e9) < 1, A


def _chay():
    import engine2 as E
    return E, E.run(PROD, log=True)


def test_bo_may_mua_cua_v_dung_luat():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    E, r = _chay()
    v = [s for s in r['signals'] if s.get('door') == 'V']
    assert len(v) >= 20, len(v)
    assert all(s['size_pct'] <= PROD['v_size'] * 100 + 0.01 for s in v), max(s['size_pct'] for s in v)
    ngay = {}
    for s in v: ngay[s['date']] = ngay.get(s['date'], 0) + 1
    assert max(ngay.values()) <= PROD['v_per_day']
    # toi da v_max_n vi the V cung luc
    tv = [t for t in r['trades'] if t.get('door') == 'V'] + \
         [dict(entry=str(r['cal'][p.ei]), exit='9999') for p in r['pos'].values() if getattr(p, 'door', None) == 'V']
    for s in v:
        dang = sum(1 for t in tv if t['entry'] <= s['date'] < t['exit'])
        assert dang <= PROD['v_max_n'], (s['date'], dang)
    # khong mua lai ma vua ban trong chinh phien do
    ban = {(t['sym'], t['exit']) for t in r['trades']}
    assert not [s for s in v if (s['sym'], s['date']) in ban]
    # lenh V thoat bang bo thoat cua cua chinh hoac tran 40 phien, khong giu qua 40 phien (+ phien cho ve)
    assert all(t['held'] <= PROD['v_hold_cap'] for t in r['trades'] if t.get('door') == 'V')


def test_tat_cua_v_thi_khong_con_lenh_v():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    import engine2 as E
    r = E.run(dict(PROD, v_door=False), log=True)
    assert not [t for t in r['trades'] if t.get('door')] and not [s for s in r['signals'] if s.get('door')]


def test_tin_hieu_khong_nhin_truoc_va_bang_theo_doi_khop():
    """Cat du lieu tai phien M: tin hieu cac phien < M phai y het ban day du; va bang theo doi lap tu du lieu
    toi phien M-1 phai chua dung ma bo may bao tin hieu o phien M, voi gia `can` <= gia dong cua phien M."""
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    import numpy as np, engine2 as E
    from fa_ind import indicators
    from vn300 import build_topn
    d, I, tls, sect = E.load()
    C = dict(E.CFG); C.update(PROD)
    br, _, TOPN, _ = E.prep_masks(d, I, C)
    V = E.v_signals(d, I, C, br, TOPN)
    N = len(d['cal'])
    # 3 phien gan nhat ma bo may THUC SU mua bang cua V (da qua cong rui ro, con tien)
    cal = [str(x) for x in d['cal']]
    mua = {}
    for x in E.run(PROD, log=True)['signals']:
        if x.get('door') == 'V': mua.setdefault(cal.index(x['date']), []).append(x['sym'])
    ds = sorted(mua)
    assert ds, 'bo may khong mua lenh V nao'
    for M in ds[-3:]:
        d2 = {k: (v[:M] if (hasattr(v, 'shape') and v.shape[:1] == (N,)) else v) for k, v in d.items()}
        E._CACHE.pop('_mc_ff', None); E._CACHE.pop('_mc_eff', None)
        I2 = indicators(d2)
        br2 = (I2['base_hi'] - I2['base_lo']) / np.where(I2['base_lo'] > 0, I2['base_lo'], np.nan)
        T2 = build_topn(I2, int(C['top_n']))
        V2 = E.v_signals(d2, I2, C, br2, T2)
        assert (V2['sig'] == V['sig'][:M]).all(), f'tin hieu doi khi cat tai {d["cal"][M]}'
        td = {x['sym']: x for x in E.v_theo_doi(d2, I2, C, br2, T2, tls, sect)}
        for j in np.where(V['sig'][M])[0]:
            sym = str(d['sym'][j])
            if sym not in td:        # ma bi cong rui ro chan / TOP-N doi dung phien M: bo may cung khong mua qua cong FA
                continue
            assert td[sym]['can'] <= float(d['PriceClose'][M, j]) + 1, (sym, td[sym], float(d['PriceClose'][M, j]))
        assert all(sym in td for sym in mua[M]), (cal[M], mua[M], list(td)[:8])
    E._CACHE.pop('_mc_ff', None); E._CACHE.pop('_mc_eff', None)


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); print('PASS', k); n += 1
    print(f'{n}/{n} passed')
