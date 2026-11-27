# -*- coding: utf-8 -*-
"""R57 PROD (27/11/2026): tu phien dp_ghi_tu bo may vao DUNG ma chuong da bao du phong, DUNG gia luc bao.
Kiem bang du lieu gia lap (khong can FireAnt)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E

def _d():
    cal = np.array(['2026-11-26', '2026-11-27'])
    S = np.array(['GAS', 'PLX'])
    one = np.ones((2, 2))
    d = dict(cal=cal, sym=S, PriceClose=one * 72000, AdjClose=one * 72000, PriceBasic=one * 68000)
    I = dict(tvma20=one * 1e11)
    return d, I

def test_dung_ma_dung_gia(monkeypatch=None):
    import spec_export
    goc = (spec_export.sp_ma, E._oi_arr, dict(E._CACHE))
    try:
        _chay()
    finally:
        spec_export.sp_ma, E._oi_arr = goc[0], goc[1]; E._CACHE.clear(); E._CACHE.update(goc[2])

def _chay():
    d, I = _d()
    E._CACHE.pop('_symj', None); E._CACHE.pop('_symj_k', None)
    E._CACHE['_dpg'] = {'2026-11-27': {'sym': 'GAS', 'gia': 72400, 'luc': '14:25:21', 'volr': 1.65}}
    E._CACHE['_phut'] = {}
    import spec_export
    spec_export.sp_ma = lambda *a, **k: dict(rmul=1.0, pts_static={'C1': 15}, rs_prev=80, mom_prev=1)
    E._oi_arr = lambda d_, I_, C_: np.array([[1.0, 1.0], [1.6, 1.6]])
    C = dict(E.CFG, dp_vao='T3', dp_ghi_tu='2026-11-27', ordimb_min=1.4, score_floor=45)
    base = np.zeros((2, 2))
    r = E.dp_rows(1, d, I, {}, {'GAS': 'Dầu khí'}, C, [], {}, None, base, None, None)
    assert len(r) == 1 and r[0]['sym'] == 'GAS', r
    assert r[0]['fill_raw'] == 72400 and abs(r[0]['fill_adj'] - 72400) < 1e-6
    assert r[0]['oi_ok'] is False and r[0]['dat_dk18_dong_cua'] is False        # hut KL -> ban T+3 (A)
    r2 = E.dp_rows(1, d, I, {}, {}, C, [dict(sym='GAS')], {}, None, base, None, None)
    assert r2[0]['oi_ok'] is True                                                 # du DK1-8 dong cua + DK9 1,6 -> giu
    assert E.dp_rows(1, d, I, {}, {}, C, [], {'GAS': 1}, None, base, None, None) == []   # dang cam -> khong mua
    E._CACHE['_dpg'] = {}
    assert E.dp_rows(1, d, I, {}, {}, C, [], {}, None, base, None, None) == []    # chuong khong bao -> khong vao
    print('OK')

if __name__ == '__main__':
    test_dung_ma_dung_gia()
