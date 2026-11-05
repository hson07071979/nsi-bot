# -*- coding: utf-8 -*-
"""R45 (04/11/2026, anh Son chot): dieu kien von hoa >= 1.000 ty dung VON HOA PHIEN T-1.
TCH 04/11: luc 20:03 FireAnt chua dien MarketCap phien -> bi cham 'thieu von hoa' va bien mat khoi trang.
Khoa: engine2.mc_hieu_luc = von hoa > 0 gan nhat tinh toi t-1; signal_spec dung sp['mc_last'] y het.
Run: python3 tests/test_von_hoa_t1.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import engine2 as E
import signal_spec as SP


def test_engine_t1_va_lap_cho_trong():
    E._CACHE.pop('_mc_eff', None); E._CACHE.pop('_mc_ff', None)
    MC = np.array([[900e9, 2e12], [1200e9, np.nan], [0.0, 3e12], [np.nan, 0.0]], dtype=np.float32)
    d = dict(MarketCap=MC)
    g = E.mc_hieu_luc(d)
    assert np.isnan(g[0]).all()                       # phien dau: chua co t-1
    assert g[1, 0] == np.float32(900e9) and g[2, 0] == np.float32(1200e9)
    assert g[3, 0] == np.float32(1200e9)              # t-1 = 0 -> so > 0 gan nhat
    assert g[2, 1] == np.float32(2e12)                # t-1 trong -> so truoc do
    assert g[3, 1] == np.float32(3e12)
    assert not (g[1, 0] > 1000e9) and g[2, 0] > 1000e9   # cong dung von hoa hom truoc
    ff = E.mc_gan_nhat(d)
    assert (np.nan_to_num(g[1:]) == np.nan_to_num(ff[:-1])).all()


def test_live_bo_qua_marketcap_phien():
    cfg = dict(min_mktcap=1000e9)
    row = dict(PriceClose=12750, PriceBasic=11950, AdjClose=12750, AdjHigh=12750, AdjLow=12000,
               Volume=1, TotalValue=1, MarketCap=0)        # FireAnt chua dien so phien
    sp = dict(thr=0.06, mc_last=11989588055600.0)
    U = dict(top_n=110)
    r = SP.evaluate(sp, row, U, dict(cfg, vol_floor=2.0, gtgd_min=15e9, volat_min=0.0, min_history=250,
                                     base_range=0.18, score_floor=45, ordimb_min=1.4, use_top_liquid=False), None)
    assert r['ok']['mcap'] is True and r['values']['mcap'] == SP.f32(11989588055600.0)
    sp2 = dict(sp, mc_last=None)                        # dac ta moi nhung khong co so -> truot, nhu engine
    r2 = SP.evaluate(sp2, dict(row, MarketCap=5e12), U, dict(cfg, vol_floor=2.0, gtgd_min=15e9, volat_min=0.0,
                     min_history=250, base_range=0.18, score_floor=45, ordimb_min=1.4, use_top_liquid=False), None)
    assert r2['ok']['mcap'] is False
    sp3 = {k: v for k, v in sp.items() if k != 'mc_last'}   # dac ta cu -> so cua phien nhu truoc
    r3 = SP.evaluate(sp3, dict(row, MarketCap=5e12), U, dict(cfg, vol_floor=2.0, gtgd_min=15e9, volat_min=0.0,
                     min_history=250, base_range=0.18, score_floor=45, ordimb_min=1.4, use_top_liquid=False), None)
    assert r3['ok']['mcap'] is True
    assert SP.labels(dict(cfg))['mcap'] == 'Vốn hoá phiên trước ≥ 1000 tỷ'


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); n += 1; print('PASS', k)
    print(f'{n}/{n} passed')
