# -*- coding: utf-8 -*-
"""PROD R49 (anh Son chot 08/11/2026): san 10 ngay + lenh thu 3 x0,5 + doi ngua (R49b A_duoi5),
ap tu phien 10/11/2026, giu nguyen lich su."""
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
    assert PROD['nth_mul'] == (2, 0.5) and PROD['nth_tu'] is None
    assert prep.SAN_NGAY == 45 and prep.SAN_MOI == (10, D(2000, 1, 1))


@test
def test_san_10_tu_dau():
    # 09/11/2026: ap tu dau -> moi quy dung luat 10 ngay
    assert prep._san(2026, 2, D(2026, 7, 28)) == D(2026, 7, 29)
    assert prep._san(2025, 1, D(2025, 4, 5)) == D(2025, 4, 10)
    assert prep._san(2026, 3, D(2026, 10, 29)) == D(2026, 10, 30)
    # co che ngay hieu luc van dung neu dat lai
    cu = prep.SAN_MOI
    try:
        prep.SAN_MOI = (10, D(2026, 11, 10))
        assert prep._san(2026, 3, D(2026, 10, 29)) == D(2026, 11, 10)
        assert prep._san(2026, 2, D(2026, 7, 28)) == D(2026, 8, 14)
    finally:
        prep.SAN_MOI = cu


@test
def test_san_moi_cac_truong_hop():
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


@test
def test_prod_doi_ngua():
    from produce2 import PROD
    assert PROD['rot_mode'] == 'duoi5' and PROD['rot_short'] == 0.5 and PROD['rot_per_day'] == 1
    assert PROD['rot_tu'] is None


@test
def test_allocator_lenh_thu_3_theo_so_ma():
    import allocator as AL
    cf = dict(nth_mul=(2, 0.5))
    a = AL.entry_target(1e9, 1e9, 0, 0, 1, 'XANH', cfg=cf)
    b = AL.entry_target(1e9, 1e9, 0, 0, 2, 'XANH', cfg=cf)
    assert abs(a['theoretical'] - 0.42e9) < 1 and abs(b['theoretical'] - 0.21e9) < 1
    # engine2 goi voi n_open=0 -> khong nhan hai lan
    assert abs(AL.entry_target(1e9, 1e9, 0, 0, 0, 'XANH', cfg=cf)['theoretical'] - 0.42e9) < 1
    assert abs(AL.entry_target(1e9, 1e9, 0, 0, 5, 'XANH', cfg={})['theoretical'] - 0.42e9) < 1


@test
def test_chon_doi_ngua():
    import allocator as AL
    cf = dict(rot_mode='duoi5', sell_from=3)
    P = [dict(sym='A', gain=0.02, held=5, stage=0), dict(sym='B', gain=-0.01, held=2, stage=0),   # B chua ve tk
         dict(sym='C', gain=-0.04, held=6, stage=1), dict(sym='D', gain=0.12, held=9, stage=2),   # C lenh do cho
         dict(sym='E', gain=-0.02, held=8, stage=0, hard='mua'), dict(sym='F', gain=0.049, held=3, stage=2)]
    assert AL.chon_doi_ngua(P, cf)['sym'] == 'A'
    assert AL.chon_doi_ngua(P, dict(cf, rot_mode='lo')) is None
    assert AL.chon_doi_ngua(P, dict(cf, rot_mode='bat_ky'))['sym'] == 'A'
    assert AL.chon_doi_ngua(P, dict(cf, rot_mode=None)) is None
    assert AL.chon_doi_ngua(P, cf, bo=('A',))['sym'] == 'F'


@test
def test_can_doi_ngua():
    import allocator as AL
    cf = dict(rot_mode='duoi5', nth_mul=(2, 0.5))
    A = AL.entry_target(1e9, 1e8, 9e8, 0, 3, 'XANH', cfg=cf)           # co 21%, chi con 10% (tran tong)
    assert A['binding'] in ('max_total', 'cash') and AL.can_doi_ngua(A, 9e8, 1e9, cf)
    A = AL.entry_target(1e9, 1.8e8, 8.2e8, 0, 3, 'XANH', cfg=cf)        # con 18% >= 50% x 21% -> khong doi
    assert not AL.can_doi_ngua(A, 8.2e8, 1e9, cf)
    assert AL.can_doi_ngua(A, 1e9, 1e9, cf)                              # tong da cham tran
    assert not AL.can_doi_ngua(A, 9e8, 1e9, dict(cf, rot_mode=None))


@test
def test_engine_doi_ngua_co_ngay():
    s = open(os.path.join(ROOT, 'engine2.py'), encoding='utf-8').read()
    assert "AL.can_doi_ngua(" in s and "AL.chon_doi_ngua(" in s and "C['rot_tu']" in s and 'ban_doi=_doi' in s
    p = open(os.path.join(ROOT, 'produce2.py'), encoding='utf-8').read()
    assert p.count("ban_doi=x.get('ban_doi')") == 2 and "'cost_raw':" in p and "'stage':" in p


if __name__ == '__main__':
    print('%d/%d passed' % (len(OK), 12))
