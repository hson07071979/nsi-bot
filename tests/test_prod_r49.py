# -*- coding: utf-8 -*-
"""PROD R49 (anh Son chot 08/11/2026): san 10 ngay + lenh thu 3 x0,5, ap tu phien 10/11/2026, giu nguyen lich su."""
import os, sys, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import prep
D = dt.date
OK = []


def test(f):
    f(); OK.append(f.__name__); print('PASS', f.__name__)
    return f


@test
def test_cau_hinh_prod():
    from produce2 import PROD
    assert PROD['nth_mul'] == (2, 0.5) and PROD['nth_tu'] == '2026-11-10'
    assert prep.SAN_NGAY == 45 and prep.SAN_MOI == (10, D(2026, 11, 10))


@test
def test_san_giu_lich_su():
    # quy da dung duoc truoc 10/11 theo luat cu -> khong doi
    assert prep._san(2026, 2, D(2026, 7, 28)) == D(2026, 8, 14)
    assert prep._san(2025, 1, D(2025, 4, 20)) == D(2025, 5, 15)


@test
def test_san_moi_tu_10_11():
    # Q3/26 cong bo 29/10: luat cu 14/11 -> nay 10/11 (khong som hon ngay hieu luc)
    assert prep._san(2026, 3, D(2026, 10, 29)) == D(2026, 11, 10)
    # cong bo muon 12/11 -> phien sau ngay cong bo
    assert prep._san(2026, 3, D(2026, 11, 12)) == D(2026, 11, 13)
    # Q4/26 cong bo 20/01/2027: het quy + 10 = 10/01, phien sau cong bo 21/01
    assert prep._san(2026, 4, D(2027, 1, 20)) == D(2027, 1, 21)
    # Q1/27 cong bo 05/04: het quy + 10 ngay = 10/04 (luat cu 15/05)
    assert prep._san(2027, 1, D(2027, 4, 5)) == D(2027, 4, 10)


@test
def test_tat_san_moi():
    cu = prep.SAN_MOI
    try:
        prep.SAN_MOI = None
        assert prep._san(2026, 3, D(2026, 10, 29)) == D(2026, 11, 14)
    finally:
        prep.SAN_MOI = cu


@test
def test_vithe_lenh_thu_3():
    from vithe import co_vi_the
    from produce2 import PROD
    a = co_vi_the('XANH', cfg=PROD, so_ma_dang_cam=1, tong_dang_cam=0.3, nganh_dang_cam=0.0)
    b = co_vi_the('XANH', cfg=PROD, so_ma_dang_cam=2, tong_dang_cam=0.6, nganh_dang_cam=0.0)
    # 1 ma: 42% bi tran nganh 30% cat; 2 ma: 42% x 0,5 = 21%
    assert a['pct'] == 30.0, a
    assert b['pct'] == 21.0 and b['tran'] == 'lệnh thứ 3 ×0,5', b
    assert any('×0,5' in x for x in b['vi_sao'])


@test
def test_engine_co_cong_tac_va_ngay():
    s = open(os.path.join(ROOT, 'engine2.py'), encoding='utf-8').read()
    assert "C.get('nth_mul')" in s and "C['nth_tu']" in s and 'light_mul=_lm)' in s


@test
def test_chuong_doc_nth_tu_prod():
    import alerts2
    assert alerts2._CO.get('nth_mul') == (2, 0.5)


if __name__ == '__main__':
    print('%d/%d passed' % (len(OK), 7))
