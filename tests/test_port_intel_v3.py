# -*- coding: utf-8 -*-
"""NSI Port Intelligence V3 (12/11/2026): bất biến WATCHLIST/READY, chặn P0, dữ liệu cũ/thiếu, idempotency,
không nhìn trước, learning curve chỉ từ sổ thật, sửa lý do nhận định với trọng số thang nhỏ."""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'port'))
import intel as IN  # noqa: E402
import learning_curve as LC  # noqa: E402
import nhan_dinh as ND  # noqa: E402

Q = ['Q4/23', 'Q1/24', 'Q2/24', 'Q3/24', 'Q4/24', 'Q1/25', 'Q2/25', 'Q3/25', 'Q4/25', 'Q1/26', 'Q2/26', 'Q3/26']


def _funda(np_=None, rev=None):
    np_ = np_ or [100 + 10 * i for i in range(12)]
    rev = rev or [1000 + 50 * i for i in range(12)]
    return dict(q=Q, np=np_, rev=rev, ny=[20] * 12, ry=[10] * 12, roe=[18] * 12, pe=[10] * 12, pb=[1.5] * 12, tim=[0] * 12)


def _luan(ma, tt='nghien_cuu', quy='Q3/26', kc=None, tong=70):
    return dict(luan=dict(ma=ma, trang_thai=tt, chieu='tang', quy_bctc=quy, vo_hieu='bác bỏ khi X', pitch='p',
                          kiem_chung=kc or [dict(id='K1', loai='funda', quy='Q4/26')],
                          pitch_diem=dict(tong=tong, ket_luan='ĐỦ ĐỂ XUỐNG TIỀN')),
                kiem_chung=[dict(k, trang_thai='mo') for k in (kc or [dict(id='K1', loai='funda', quy='Q4/26')])],
                ho_so=dict(nguoc=[], chua_tra_loi=[]), thieu=[], gia=10.0)


def _bundle(n=14, ready=(), asof='2026-11-11', tot=True):
    the = [_luan(f'M{i:02d}', tt='nghien_cuu' if i < 3 else 'theo_doi') for i in range(n)]
    nm = dict(bctc='funda_raw2.json (luồng cơ bản)', gia_nhan_dinh='port_gia.npz (giá điều chỉnh từ 2019)') if tot else {}
    ds = dict(giai_ngan=[dict(ma=m, duoc_mua=True) for m in ready], can_them=[], giu_khong_mua=[], loai=[], ung_vien=[])
    return dict(asof=asof, luan_diem=the, nguon_moi=nm, danh_sach=ds, pool=dict(bang=[]))


def _D(n=14):
    lk = {f'M{i:02d}': dict(sector='Bán lẻ' if i % 2 else 'Ngân hàng', inuni=True, cfo_ty=500.0, name=f'Cty {i}') for i in range(n)}
    return dict(lookup=lk, funda={s: _funda() for s in lk})


def _root():
    d = Path(tempfile.mkdtemp())
    (d / 'ho_so').mkdir()
    for i in range(20):
        (d / 'ho_so' / f'M{i:02d}.json').write_text('{}')
    return d


QA_PASS = {f'M{i:02d}': 'QA_PASS' for i in range(20)}


def test_watchlist_toi_da_10_va_ready_la_tap_con():
    kq = IN.chay(_bundle(14, ready=('M00', 'M13')), _D(14), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert len(kq['watchlist']) == 10
    assert set(kq['ready']) <= {r['ma'] for r in kq['watchlist']}
    assert 'M13' not in kq['ready']          # ngoài watchlist thì không READY dù ở danh sách giải ngân cũ


def test_luan_diem_dang_chay_giu_cho_truoc():
    kq = IN.chay(_bundle(14), _D(14), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert [r['ma'] for r in kq['watchlist'][:3]] == ['M00', 'M01', 'M02'] or \
        {r['ma'] for r in kq['watchlist'][:3]} == {'M00', 'M01', 'M02'}


def test_ready_chi_khi_qua_moi_cong():
    kq = IN.chay(_bundle(5, ready=('M01',)), _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert kq['ready'] == ['M01'], kq['watchlist'][1]['WHY_NOT_READY']


def test_khong_ma_nao_dat_thi_0_ready_hop_le():
    kq = IN.chay(_bundle(5, ready=()), _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert kq['ready'] == [] and kq['pheu']['ready'] == 0
    assert all(r['WHY_NOT_READY'] for r in kq['watchlist'])


def test_du_lieu_thieu_hoac_cu_khoa_ready():
    kq = IN.chay(_bundle(5, ready=('M01',), tot=False), _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert kq['ready'] == [] and not kq['du_lieu']['ok']
    kq = IN.chay(_bundle(5, ready=('M01',), asof='2026-11-01'), _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert kq['ready'] == [] and any('cũ' in x for x in kq['du_lieu']['ly_do'])


def test_p0_chan_ready_moc_sai_hai_lan_la_bac_bo():
    b = _bundle(5, ready=('M01',))
    b['luan_diem'][1]['kiem_chung'] = [dict(id='K1', loai='funda', trang_thai='dong', ket_qua='SAI', gia_tri=-5),
                                      dict(id='K2', loai='funda', trang_thai='dong', ket_qua='SAI', gia_tri=-9)]
    kq = IN.chay(b, _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    r = next(x for x in kq['watchlist'] if x['ma'] == 'M01')
    assert r['review']['trang_thai'] == 'INVALIDATED'
    assert any(i['muc'] == 'P0' for i in r['issues']) and not r['ready']


def test_bao_cao_tre_luan_diem_cu_can_bang_chung():
    b = _bundle(3, ready=('M01',))
    b['luan_diem'][1]['luan']['quy_bctc'] = 'Q2/26'          # đã có Q3/26 mà luận điểm chưa đọc
    kq = IN.chay(b, _D(3), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    r = next(x for x in kq['watchlist'] if x['ma'] == 'M01')
    assert r['review']['trang_thai'] == 'NEEDS_EVIDENCE' and not r['ready']


def test_bat_bien_bat_loi_khi_ready_ngoai_watchlist():
    kq = IN.chay(_bundle(3), _D(3), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    kq['ready'] = ['ZZZ']
    try:
        IN.kiem_bat_bien(kq)
    except AssertionError:
        return
    raise AssertionError('kiem_bat_bien không bắt READY ngoài watchlist')


def test_co_ban_nan_none_khong_vo():
    f = _funda()
    f['np'] = [None] * 12
    f['roe'] = []
    c = IN.co_ban(f, {}, 'san_xuat')
    assert c['np4_yoy'] is None and c['loai_tang_truong']['nhan'] == 'THIẾU DỮ LIỆU'
    assert IN.chat_luong(c, 'san_xuat')['tong'] >= 0
    c = IN.co_ban(None, None, 'ngan_hang')
    assert c['so_quy'] == 0


def test_phuc_hoi_chu_ky_khong_goi_la_tang_truong_that():
    f = _funda(np_=[-50, -40, -30, -20, -10, -5, 5, 10, 50, 60, 70, 80])
    c = IN.co_ban(f, dict(cfo_ty=300.0), 'san_xuat')
    assert c['loai_tang_truong']['nhan'] == 'PHỤC HỒI CHU KỲ'


def test_lai_bat_thuong_bi_gan_co():
    f = _funda()
    f['tim'] = [0] * 11 + [1]
    c = IN.co_ban(f, dict(cfo_ty=300.0), 'san_xuat')
    assert c['loai_tang_truong']['nhan'] == 'LÃI BẤT THƯỜNG'


def test_ghi_so_idempotent_va_khong_sua_lich_su():
    st = Path(tempfile.mkdtemp())
    kq = IN.chay(_bundle(4), _D(4), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    gia = {'VNINDEX': {'2026-11-11': 1700.0}, **{f'M{i:02d}': {'2026-11-11': 10.0} for i in range(4)}}
    a = IN.ghi_so(st, kq, gia)
    b = IN.ghi_so(st, kq, gia)                                # chạy lại cùng dữ liệu
    assert a['dong_moi'] == 4 and b['dong_moi'] == 0 and b['review_moi'] == 0
    assert b['so_dong'] == 4


def test_cham_so_khong_nhin_truoc():
    so = [dict(ma='A', ngay='2026-01-01', gia0=10.0, vni0=100.0)]
    gia = {'VNINDEX': {f'2026-01-{d:02d}': 100.0 for d in range(2, 25)}, 'A': {f'2026-01-{d:02d}': 11.0 for d in range(2, 25)}}
    r = IN.cham_so(so, gia, moc=(20, 60))[0]
    assert r['vuot_20'] == round(10.0 - IN.PHI_KHU_HOI, 2)     # trừ phí khứ hồi
    assert 'vuot_60' not in r                                  # chưa đủ 60 phiên → không chấm


def test_learning_curve_chi_tu_so_that():
    st = Path(tempfile.mkdtemp())
    out = LC.chay(st, None, None, [])
    assert out['live']['nhan_dinh']['5p']['theo_ngay'] == []
    assert 'CHƯA ĐỦ MẪU' in out['live']['nhan_dinh']['5p']['ket_luan']
    (st / 'so_nhan_dinh').mkdir()
    rows = [dict(ma=f'S{i}', ngay='2026-10-21', diem=float(i), vuot_5=float(i), kq_5='ĐÚNG', trong_so='v1') for i in range(12)]
    (st / 'so_nhan_dinh' / '2026-10.json').write_text(json.dumps(rows))
    out = LC.chay(st, None, None, [])
    d = out['live']['nhan_dinh']['5p']['theo_ngay']
    assert len(d) == 1 and abs(d[0]['ic'] - 1.0) < 1e-9


def test_ly_do_khong_rong_voi_trong_so_thang_nho():
    ts = dict(w={k: 0.0 for k in ND.DAC_TRUNG}, b=0.0)
    ts['w'].update(dinh_gia=0.0295, ma200=-0.0123)               # thang của bộ ridge tự đổi 06/11
    z = {k: 0.0 for k in ND.DAC_TRUNG}
    z.update(dinh_gia=-2.0, ma200=1.0)
    f = dict(dinh_gia=-0.5, ma200=0.1)
    assert len(ND.ly_do(z, ts, f)) == 2


def test_v3_khong_dung_file_prod():
    """Lớp V3 không import/ghi module PROD (engine/produce/publish/allocator) và không mở URL ghi."""
    for f in ('intel.py', 'learning_curve.py'):
        s = (ROOT / 'port' / f).read_text(encoding='utf-8')
        for cam in ('engine2', 'produce2', 'publish', 'allocator', 'requests.put', 'nguyensoninvest/'):
            assert cam not in s, (f, cam)


def test_su_kien_trong_yeu_mo_review_som():
    b = _bundle(3, ready=('M01',))
    b['luan_diem'][1]['ho_so']['may'] = dict(tin=dict(bang_chung=[dict(ngay='2026-11-10', muc='mã', tieu_de='M01 phát hành 50 triệu cổ phiếu riêng lẻ')]))
    kq = IN.chay(b, _D(3), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    r = next(x for x in kq['watchlist'] if x['ma'] == 'M01')
    assert any(i['id'] == 'EVENT_REVIEW' for i in r['issues']) and not r['ready']


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q']))
