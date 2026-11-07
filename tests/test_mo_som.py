# -*- coding: utf-8 -*-
"""MO_SOM (07/11/2026): chi Q3/2026 dung som, tu 07/11; moi quy khac giu san 45 ngay."""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import prep

D = dt.date


def test_q3_2026_dung_tu_07_11():
    san = prep.qend(2026, 3) + dt.timedelta(days=45)          # 14/11
    assert san == D(2026, 11, 14)
    assert prep._mo_som(2026, 3, D(2026, 10, 28), san) == D(2026, 11, 7)
    assert prep._mo_som(2026, 3, D(2026, 11, 8), san) == D(2026, 11, 9)
    assert prep._mo_som(2026, 3, D(2026, 11, 20), D(2026, 11, 21)) == D(2026, 11, 21)


def test_quy_khac_khong_doi():
    for (y, q) in [(2026, 2), (2026, 4), (2025, 3), (2019, 1)]:
        a = prep.qend(y, q) + dt.timedelta(days=45)
        assert prep._mo_som(y, q, prep.qend(y, q) + dt.timedelta(days=20), a) == a


def test_chan_nhin_truoc():
    san = D(2026, 11, 14)
    assert prep._mo_som(2026, 3, None, san) == san
    assert prep._mo_som(2026, 3, D(2026, 9, 15), san) == san


def test_tat_cong_tac():
    cu = prep.MO_SOM
    try:
        prep.MO_SOM = None
        assert prep._mo_som(2026, 3, D(2026, 10, 28), D(2026, 11, 14)) == D(2026, 11, 14)
    finally:
        prep.MO_SOM = cu


def test_khong_ngay_nao_truoc_07_11():
    for d in range(1, 46):
        nd = prep.qend(2026, 3) + dt.timedelta(days=d)
        assert prep._mo_som(2026, 3, nd, D(2026, 11, 14)) >= D(2026, 11, 7)


if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); print('OK', k)
