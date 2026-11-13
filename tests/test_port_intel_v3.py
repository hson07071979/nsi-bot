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


# ---------------------------------------------------------------- 12/11/2026 phiên 2 (audit lại + sửa)
def test_cham_so_qua_ngay_chia_quyen_dung_gia_dieu_chinh():
    """P1-L7: mã chia thưởng 1:1 ở phiên 3 — giá thô tụt 50% nhưng cổ đông không lỗ. Ảnh chụp giá thô báo −50%;
    bảng giá điều chỉnh phải báo ~0% (trừ phí) và đếm phiên theo lịch thật kể cả ngày workflow không chụp."""
    lich = [f'2026-11-{d:02d}' for d in range(2, 30)]
    tho = {d: (100.0 if k < 3 else 50.0) for k, d in enumerate(lich)}
    dc = {d: 50.0 for d in lich}                                      # điều chỉnh lùi: phẳng
    B = ND.Bang(lich, [1000.0] * len(lich), {'AAA': dc})
    gia = dict(VNINDEX={d: 1000.0 for d in lich[::2]}, AAA={d: tho[d] for d in lich[::2]})     # ảnh chụp thiếu nửa số phiên
    so = [dict(id='x', ngay=lich[0], ma='AAA', gia0=100.0, vni0=1000.0)]
    a = IN.cham_so(so, gia, moc=(10, 20), bang=B)[0]
    assert a['vuot_10'] == -IN.PHI_KHU_HOI and a['vuot_20'] == -IN.PHI_KHU_HOI and 'điều chỉnh' in a['nguon_cham']
    b = IN.cham_so(so, gia, moc=(10, 20))[0]
    assert b['vuot_10'] < -40 and 'thô' in b['nguon_cham']           # đường cũ sai và phải tự gắn nhãn độ tin cậy thấp
    assert 'vuot_20' not in b                                         # 13 ảnh chụp < 20 → không đoán
    assert 'vuot_10' not in so[0]                                     # không sửa dòng sổ gốc


def test_cham_so_gia_dieu_chinh_khong_nhin_truoc():
    lich = [f'2026-11-{d:02d}' for d in range(2, 14)]
    B = ND.Bang(lich, [1000.0] * len(lich), {'AAA': {d: 10.0 + k for k, d in enumerate(lich)}})
    so = [dict(id='x', ngay=lich[5], ma='AAA', gia0=15.0, vni0=1000.0)]
    a = IN.cham_so(so, {}, moc=(5, 20), bang=B)[0]
    assert a['vuot_5'] == round((20.0 / 15.0 - 1) * 100 - IN.PHI_KHU_HOI, 2) and 'vuot_20' not in a


def test_learning_curve_ic_cu_va_lich_su_thieu_ngay():
    st = Path(tempfile.mkdtemp())
    (st / 'pool_hoc.json').write_text(json.dumps(dict(ic_cu=-0.04, ic_moi=None, theo_nam=[])))
    (st / 'lich_su_trong_so_tu_hoc.json').write_text(json.dumps([dict(cu=dict(ten='a'), moi=dict(ten='b')),
                                                                 dict(ngay_ap='2026-11-06', cu=dict(ten='a'), moi=dict(ten='b'))]))
    kq = LC.chay(st, None, None, [])
    assert kq['chay_lui']['pool']['ic_cu'] == -0.04                   # trước: ic_moi rỗng làm mất ic_cu
    assert kq['chay_lui']['pool']['canh_bao']
    assert [x['ngay'] for x in kq['so_mo_hinh']['lich_su_doi']] == ['2026-11-06']     # dòng thiếu ngày áp không làm vỡ
    assert all(x['ket_luan'].startswith('CHƯA ĐỦ MẪU') for x in kq['live']['intel'])


def test_tu_gia_han_khong_thay_nguoi_review():
    """P1-T4: máy tự gia hạn (quy_tu_dong = tu_gia_han) khi luận điểm còn ghi quý cũ → không được READY, bằng chứng ≤ C."""
    b = _bundle(3, ready=('M00', 'M01'))
    b['luan_diem'][0] = _luan('M00', quy='Q2/26')                       # chưa đọc Q3/26
    b['danh_sach']['giai_ngan'] = [dict(ma='M00', duoc_mua=True, quy_tu_dong=dict(trang_thai='tu_gia_han')),
                                   dict(ma='M01', duoc_mua=True)]
    kq = IN.chay(b, _D(3), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    r = {x['ma']: x for x in kq['watchlist']}
    assert 'AUTO_EXTENDED' in [i['id'] for i in r['M00']['issues']]
    assert r['M00']['evidence_level'] == 'C' and 'M00' not in kq['ready']
    assert 'M01' in kq['ready']                                         # mã đã đọc quý mới không bị ảnh hưởng


def test_r52_phuong_an_chi_de_so_sanh():
    """Sau R52 TRƯỢT: phương án xếp hạng chỉ hiển thị — WATCHLIST/READY thật giữ nguyên; A trùng WATCHLIST thật."""
    b = _bundle(14, ready=('M00', 'M01'))
    kq = IN.chay(b, _D(14), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    pa = kq['phuong_an_xep_hang']
    k0 = IN.CONG_THUC_UU_TIEN
    assert pa[k0]['watchlist'] == [r['ma'] for r in kq['watchlist']] and pa[k0]['dang_dung']
    assert sum(1 for k in 'AB' if pa[k]['dang_dung']) == 1 and 'C' not in pa
    for k in ('A', 'B'):
        assert len(pa[k]['watchlist']) <= IN.TOI_DA_WATCHLIST
        assert set(pa[k]['vao']) == set(pa[k]['watchlist']) - set(pa[IN.CONG_THUC_UU_TIEN]['watchlist'])
    assert kq['r52']['ket_luan'] == 'TRƯỢT' and 'R52 TRƯỢT' in kq['watchlist'][0]['chat_luong']['trang_thai']


def test_cong_thuc_b_tam_dung_va_quay_ve_a():
    """12/11: tạm dùng B — điểm chất lượng KHÔNG ảnh hưởng xếp hạng; đổi công tắc về 'A' phải ra đúng công thức cũ."""
    b = _bundle(14, ready=('M00', 'M01'))
    kq = IN.chay(b, _D(14), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    assert IN.CONG_THUC_UU_TIEN == 'B' and kq['luat']['cong_thuc_uu_tien'] == 'B'
    for r in kq['watchlist']:
        p0 = sum(1 for i in r['issues'] if i['muc'] == 'P0')
        assert r['uu_tien'] == round((r['diem_pitch'] or 0) - 10 * p0, 1)
        assert r['uu_tien_a'] == round(0.6 * r['chat_luong']['tong'] + 0.4 * (r['diem_pitch'] or 0) - 10 * p0, 1)
        assert any('chỉ mô tả' in w for w in r['WHY_IN'] if w.startswith('chất lượng'))
    cu = IN.CONG_THUC_UU_TIEN
    try:
        IN.CONG_THUC_UU_TIEN = 'A'
        ka = IN.chay(b, _D(14), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
        assert all(r['uu_tien'] == r['uu_tien_a'] for r in ka['watchlist'])
        assert [r['ma'] for r in ka['watchlist']] == kq['phuong_an_xep_hang']['A']['watchlist']
    finally:
        IN.CONG_THUC_UU_TIEN = cu


# ---------------------------------------------------------------- 12/11 17h30: audit trước merge công thức B
def test_so_intel_tach_cong_thuc_A_B_cung_ngay_cung_ma_khong_ghi_de():
    """Cùng asof, cùng mã: A ghi trước, B ghi sau → hai dòng riêng; dòng A cũ (không có trường công thức) giữ nguyên."""
    st = Path(tempfile.mkdtemp())
    cu = [dict(id='2026-11-11|M00|' + IN.MO_HINH, ngay='2026-11-11', ma='M00', mo_hinh=IN.MO_HINH, uu_tien=70.0)]   # dòng cũ, không có công thức
    (st / 'so_intel.json').write_text(json.dumps(cu))
    b = _bundle(5, ready=('M01',))
    goc = IN.CONG_THUC_UU_TIEN
    try:
        IN.CONG_THUC_UU_TIEN = 'A'
        IN.ghi_so(st, IN.chay(b, _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS), {})
        IN.CONG_THUC_UU_TIEN = 'B'
        IN.ghi_so(st, IN.chay(b, _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS), {})
        IN.ghi_so(st, IN.chay(b, _D(5), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS), {})        # chạy lại: không thêm
    finally:
        IN.CONG_THUC_UU_TIEN = goc
    so = json.loads((st / 'so_intel.json').read_text())
    m00 = [r for r in so if r['ma'] == 'M00']
    assert m00[0] == cu[0]                                                   # dòng cũ không bị sửa, không bị ghi đè
    assert sorted(IN.cong_thuc_cua_dong(r) for r in m00) == ['A', 'B']        # A (dòng cũ) + B — không trùng A
    assert len({r['id'] for r in so}) == len(so) and sum(1 for r in so if IN.cong_thuc_cua_dong(r) == 'B') == 5
    lc = LC.chay(st, None, None, [dict(r, vuot_20=1.0) for r in so])['live']['intel']
    assert {x['cong_thuc_uu_tien'] for x in lc} == {'A', 'B'}                 # learning curve không gộp A và B
    assert [x['mau'] for x in lc if x['cong_thuc_uu_tien'] == 'B' and x['ky'] == 20] == [5]


def _bundle_bien(ready_ma):
    """12 mã theo_doi (không giữ chỗ); điểm pitch giảm dần theo thứ tự → vị trí 10/11 xác định."""
    the = [_luan(f'M{i:02d}', tt='theo_doi', tong=90 - i) for i in range(12)]
    b = _bundle(12, ready=ready_ma)
    b['luan_diem'] = the
    return b


def test_ready_ma_du_dieu_kien_bi_day_ra_vi_tri_11_duoc_bao():
    """Mã đủ mọi điều kiện READY nằm ở vị trí 11 → không READY (READY ⊆ WATCHLIST) nhưng PHẢI được báo, không biến mất lặng lẽ."""
    kq = IN.chay(_bundle_bien(('M09', 'M10')), _D(12), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    wl = [r['ma'] for r in kq['watchlist']]
    assert wl[-1] == 'M09' and 'M10' not in wl
    assert kq['ready'] == ['M09']
    assert [x['ma'] for x in kq['du_dieu_kien_ready_ngoai_watchlist']] == ['M10']
    assert kq['phuong_an_xep_hang'][IN.CONG_THUC_UU_TIEN]['du_dk_ready_trong_wl'] == ['M09']


def test_dong_hang_tai_vi_tri_10_khong_duoc_ready_nho_A_Z():
    """M09 và M10 cùng điểm ở ranh giới top 10: M09 vào chỉ nhờ A–Z → không READY, cả hai được ghi đồng hạng."""
    b = _bundle_bien(('M09', 'M10'))
    b['luan_diem'][10] = _luan('M10', tt='theo_doi', tong=81)                 # = điểm M09 (90 − 9)
    kq = IN.chay(b, _D(12), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    r = {x['ma']: x for x in kq['watchlist']}
    assert r['M09']['dong_hang_voi'] == ['M10'] and r['M09']['vao_nho_hoa_diem']
    assert 'M09' not in kq['ready'] and any('A–Z' in w for w in r['M09']['WHY_NOT_READY'])
    ng = {x['ma']: x for x in kq['ngoai_watchlist']}
    assert ng['M10']['ra_do_hoa_diem'] and 'A–Z' in ng['M10']['ly_do']
    assert [x['ma'] for x in kq['du_dieu_kien_ready_ngoai_watchlist']] == ['M10']
    for x in kq['watchlist']:                                                  # mã không hòa ở ranh giới thì không bị ảnh hưởng
        if x['ma'] != 'M09':
            assert not x['vao_nho_hoa_diem']


def test_dong_hang_ben_trong_top10_chi_ghi_nhan_khong_chan():
    b = _bundle_bien(('M01',))
    b['luan_diem'][2] = _luan('M02', tt='theo_doi', tong=89)                  # = M01
    kq = IN.chay(b, _D(12), _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS)
    r = {x['ma']: x for x in kq['watchlist']}
    assert r['M01']['dong_hang_voi'] == ['M02'] and not r['M01']['vao_nho_hoa_diem'] and kq['ready'] == ['M01']


# ---------------------------------------------------------------- 14/11: nối sổ bằng chứng hồ sơ v2 (máy chỉ hạ, không nâng)
import ho_so_v2 as HV  # noqa: E402


def _v2(n_ver=10, khai='QA_PASS', nguoi='Nguyễn Hoàng Sơn', ky='Q3/26', **kw):
    hs = dict(schema=2, nguon_ct=[dict(id='G0', loai='BCTC_GOC', url_hoac_so_van_ban='https://x/y.pdf', ten='BCTC', ngay='2026-10-30')],
              so_lieu=[dict(id=f'G{k}', chi_tieu='x', gia_tri=1, ky=ky, nguon='G0', trang='tr.4', trang_thai='VERIFIED', ngay_kiem='2026-11-14')
                       for k in range(n_ver)],
              trang_thai_van_ban=dict(lam_gi='VERIFIED'), mau_thuan=[], qa=dict(trang_thai=khai, nguoi_duyet=nguoi))
    hs.update(kw)
    return hs


def test_v2_qa_pass_chi_khi_du_bang_chung_va_co_nguoi_duyet():
    assert HV.danh_gia(_v2(), 'Q3/26')['qa'] == 'QA_PASS'
    ha = [
        _v2(nguoi=None), _v2(nguoi='Claude Fable 5.2'), _v2(n_ver=7), _v2(ky='Q2/26'),
        _v2(mau_thuan=[dict(chi_tieu='nợ xấu')]), _v2(trang_thai_van_ban=dict(lam_gi='SOURCE_PENDING')),
    ]
    for hs in ha:
        e = HV.danh_gia(hs, 'Q3/26')
        assert e['qa'] == 'NEEDS_EVIDENCE' and e['ly_do'], hs['qa']
    # VERIFIED giả (thiếu trang / nguồn không phải BCTC gốc) không được đếm và bị nêu tên
    hs = _v2()
    hs['so_lieu'][0]['trang'] = ''
    hs['nguon_ct'].append(dict(id='N3', loai='BAO_CHI', url_hoac_so_van_ban='https://bao'))
    hs['so_lieu'][1]['nguon'] = 'N3'
    e = HV.danh_gia(hs, 'Q3/26')
    assert e['so_verified'] == 8 and e['qa'] == 'NEEDS_EVIDENCE' and 'thiếu nguồn gốc' in e['ly_do'][0]
    # mâu thuẫn đã đóng thì không chặn
    assert HV.danh_gia(_v2(mau_thuan=[dict(chi_tieu='x', da_dong=True)]), 'Q3/26')['qa'] == 'QA_PASS'


def test_v2_may_khong_tu_nang_qa():
    """Đủ mọi điều kiện cơ học nhưng file chưa ghi QA_PASS → vẫn chưa đạt; hàm không sửa hồ sơ."""
    hs = _v2(khai='NEEDS_EVIDENCE')
    truoc = json.dumps(hs, sort_keys=True)
    e = HV.danh_gia(hs, 'Q3/26')
    assert e['qa'] == 'NEEDS_EVIDENCE' and 'chờ người duyệt' in e['ly_do'][0] and json.dumps(hs, sort_keys=True) == truoc
    assert HV.danh_gia(_v2(khai='BỊA'), 'Q3/26')['qa'] == 'NEEDS_EVIDENCE'


def test_v2_ky_khop():
    assert all(HV._ky_khop(k, 'Q3/26') for k in ('Q3/26', '9T/26', '30/09/2026'))
    assert not any(HV._ky_khop(k, 'Q3/26') for k in ('Q2/26', '6T/26', '30/09/2025', ''))


def test_intel_dung_v2_thay_rubric_cu_va_tat_duoc():
    """v2 chưa đạt → chặn READY dù rubric cũ ghi QA_PASS (hạ được); v2 đạt → READY; tắt công tắc → quay về rubric cũ."""
    b = _bundle(3, ready=('M00', 'M01'))
    D = _D(3)
    v2 = dict(M00=_v2(nguoi=None), M01=_v2())
    kq = IN.chay(b, D, _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS, ho_so_v2=v2)
    r = {x['ma']: x for x in kq['watchlist']}
    assert r['M00']['qa_ho_so'] == 'NEEDS_EVIDENCE' and 'M00' not in kq['ready']
    assert 'chưa có người duyệt' in [i for i in r['M00']['issues'] if i['id'] == 'PROFILE_QA'][0]['cau']
    assert r['M00']['bang_chung_ho_so']['qa_rubric_cu'] == 'QA_PASS'
    assert r['M01']['qa_ho_so'] == 'QA_PASS' and 'M01' in kq['ready'] and r['M01']['bang_chung_ho_so']['so_verified'] == 10
    assert r['M02']['bang_chung_ho_so'] is None                                 # mã không có v2: giữ rubric cũ
    # v2 KHÔNG nâng được mã mà rubric cũ chưa đạt nếu v2 cũng chưa đạt; và v2 hỏng không làm vỡ lượt chạy
    kq2 = IN.chay(b, D, _root(), '2026-11-12T06:30', qa_ho_so={}, ho_so_v2=dict(M00='hỏng'))
    assert {x['ma'] for x in kq2['watchlist']} == {x['ma'] for x in kq['watchlist']}
    cu = IN.DUNG_HO_SO_V2
    try:
        IN.DUNG_HO_SO_V2 = False
        kq3 = IN.chay(b, D, _root(), '2026-11-12T06:30', qa_ho_so=QA_PASS, ho_so_v2=v2)
        assert 'M00' in kq3['ready'] and all(x['bang_chung_ho_so'] is None for x in kq3['watchlist'])
    finally:
        IN.DUNG_HO_SO_V2 = cu


def test_v2_that_trong_repo_chua_ma_nao_qa_pass():
    """Hiện trạng 14/11 phiên 5: CTG 32, MWG 29 số VERIFIED; thiếu đúng một điều kiện là người duyệt.
    Mã nào chưa có qa.nguoi_duyet thì không bao giờ QA_PASS (khi Sơn duyệt, test vẫn đúng)."""
    v2 = HV.doc(ROOT / 'NSI_PORT_INTELLIGENCE_V3' / 'data' / 'ho_so_v2')
    e = {m: HV.danh_gia(h, 'Q3/26') for m, h in v2.items()}
    assert e['CTG']['so_verified'] >= 32 and e['MWG']['so_verified'] >= 29 and e['VCB']['so_verified'] == 0
    assert e['CTG']['verified_quy_moi'] > 0
    for m, h in v2.items():
        if not str((h.get('qa') or {}).get('nguoi_duyet') or '').strip():
            assert e[m]['qa'] != 'QA_PASS', m
    for m in ('CTG', 'MWG'):
        if not (v2[m].get('qa') or {}).get('nguoi_duyet'):
            assert e[m]['ly_do'] == ['chưa có người duyệt (qa.nguoi_duyet)'], (m, e[m]['ly_do'])


def test_port_thu_chi_doc():
    """P1-O5: workflow chạy thử nhánh không được có quyền ghi, secret, lệnh đẩy git/KV hay chuông."""
    t = (ROOT / '.github' / 'workflows' / 'port_thu.yml').read_text(encoding='utf-8')
    ma = '\n'.join(d for d in t.splitlines() if not d.strip().startswith('#'))
    assert 'contents: read' in ma and 'contents: write' not in ma
    for cam in ('secrets.', 'git push', 'git commit', 'CF_API_TOKEN', 'NTFY', 'TELEGRAM', 'PORT_CHUONG:', 'schedule:', 'workflow_run:', 'push:'):
        assert cam not in ma, cam
    assert "PORT_KHONG_CHUONG: '1'" in ma and 'persist-credentials: false' in ma
    live = (ROOT / '.github' / 'workflows' / 'port.yml').read_text(encoding='utf-8')
    assert 'ref: main' in live                                    # đường live vẫn chỉ chạy mã main


def test_doi_chieu_gia_tho_do_dung_va_khong_sua_so():
    """P1-L7 (chỉ đo): mã chia thưởng 1:1 giữa kỳ → giá thô báo −46%, điều chỉnh +8% → 1 dòng lệch + đổi đúng/sai; mã thường không lệch."""
    lich = [f'2026-10-{d:02d}' for d in range(1, 31)]
    B = ND.Bang(lich, [1000.0] * 30, dict(AAA={d: 50.0 + k * 0.2 for k, d in enumerate(lich)}, BBB={d: 20.0 + k * 0.1 for k, d in enumerate(lich)}))
    gia = dict(VNINDEX={d: 1000.0 for d in lich}, AAA={d: (50.0 + k * 0.2) * (2 if k < 5 else 1) for k, d in enumerate(lich)},
               BBB={d: 20.0 + k * 0.1 for k, d in enumerate(lich)})
    so = [dict(ma='AAA', ngay=lich[0], chieu=1), dict(ma='BBB', ngay=lich[0], chieu=1), dict(ma='ZZZ', ngay=lich[0], chieu=1)]
    truoc = json.dumps(so)
    kq = LC.doi_chieu_gia_tho(so, gia, B, moc=(20, 60))
    k20 = kq['ky'][0]
    assert (k20['so_sanh_duoc'], k20['lech_qua_nguong'], k20['doi_ket_luan_dung_sai'], k20['sai_phien_thu_n']) == (2, 1, 1, 0)
    assert k20['vi_du'][0]['ma'] == 'AAA' and k20['vi_du'][0]['gia_tho'] < -40 and k20['vi_du'][0]['dieu_chinh'] == 8.0
    assert kq['ky'][1]['so_sanh_duoc'] == 0 and json.dumps(so) == truoc          # chưa đủ 60 phiên → không đoán; sổ không bị sửa
    # ảnh chụp thiếu ngày → "phiên thứ n" theo ảnh chụp không phải phiên thứ n thật
    gia2 = dict(gia, BBB={d: p for k, (d, p) in enumerate(gia['BBB'].items()) if k % 2 == 0}, VNINDEX=gia['VNINDEX'])
    assert LC.doi_chieu_gia_tho([so[1]], gia2, B, moc=(10,))['ky'][0]['sai_phien_thu_n'] == 1
    assert LC.doi_chieu_gia_tho(so, gia, None)['co'] is False


# ---------------------------------------------------------------- 14/11: bốn quyết định của anh Sơn
import danh_sach as DSM  # noqa: E402
import luat as LU  # noqa: E402
import pool as PO  # noqa: E402
import sim as SMM  # noqa: E402


def test_luat_hien_hanh_mot_nguon():
    """P0-R1: luật hiện hành = bộ 24–28/10, đọc thẳng từ sim/danh_sach; bộ R40 ghi rõ không hiệu lực; các nơi thi hành khớp nhau."""
    L = LU.hien_hanh()
    assert LU.kiem_khop() == []
    assert (L['toi_da_ma'], L['tran_ma_pct'], L['tran_nganh_pct'], L['tran_tong_pct']) == (10, 15.0, 30.0, 90.0)
    assert L['ty_trong_pct'] == dict(du_70=12.0, du_60=8.0, cho_phep_thu=4.0) and L['vao_mot_lan'] is True
    assert L['cong_vn_index'] is None and L['nhip_mo_ma_moi'] is None
    assert L['toi_da_ma'] == SMM.TOI_DA_MA == DSM.TOI_DA_MA
    assert L['khong_hieu_luc']['noi_dung']['toi_da_ma'] == 8 and L['khong_hieu_luc']['noi_dung']['tran_ma_pct'] == 12.5
    b = dict(luan_diem=[dict(giai_ngan=dict(muc='cho_luot', hanh_dong='x'))], luot=dict(slot=1), nhiet=dict(tran=10))
    LU.gan_nhan_khong_hieu_luc(b)
    assert b['luan_diem'][0]['giai_ngan']['hieu_luc'] is False and b['luan_diem'][0]['giai_ngan']['muc'] == 'cho_luot'
    assert b['luot'] == dict(slot=1, hieu_luc=False) and b['nhiet']['hieu_luc'] is False
    trang = (ROOT / 'port' / 'trang_port.html').read_text(encoding='utf-8')
    assert '12% NAV' in trang and '8%' in trang                       # trang nói đúng tỷ trọng của luật hiện hành


def test_pool_chi_loc_khong_xep_hang_bang_diem():
    """P0-M1/M2: điểm pool cao KHÔNG còn giúp vào pool; thứ tự theo độ chặt nền; luật loại cứng giữ nguyên; bật lại được."""
    def r(ma, diem, nen, dat=True, wl=False):
        return dict(ma=ma, diem=diem, dat=dat, trong_wl=wl, top110=True, f=dict(nen30=nen))
    bang = [r('CAO', 95, 0.19), r('CHAT', 40, 0.05), r('VUA', 70, 0.10), r('TRUOT', 99, 0.03, dat=False), r('WL', 10, 0.2, wl=True)]
    assert PO.XEP_HANG_BANG_DIEM is False
    tu_wl, rieng = PO.chon_pool(bang, n_rieng=2)
    assert tu_wl == ['WL'] and rieng == ['CHAT', 'VUA']               # mã điểm 95 nhưng nền lỏng bị xếp sau; mã trượt lọc không vào
    cu = PO.XEP_HANG_BANG_DIEM
    try:
        PO.XEP_HANG_BANG_DIEM = True
        assert PO.chon_pool(bang, n_rieng=2)[1] == ['CAO', 'VUA']
    finally:
        PO.XEP_HANG_BANG_DIEM = cu
    # thiếu số nền → xếp cuối, không đoán
    assert PO.chon_pool([r('A', 1, None), r('B', 1, 0.3)], 2)[1] == ['B', 'A']


def test_chan_danh_sach_khi_thieu_du_lieu():
    """P0-D1: thiếu dữ liệu → không mã nào được mua, lý do ghi rõ, bản đủ gần nhất chỉ để xem; đủ dữ liệu → không đổi + lưu bản."""
    def ds():
        return dict(giai_ngan=[dict(ma='AAA', duoc_mua=True, vi_sao=''), dict(ma='BBB', duoc_mua=False, vi_sao='đã đủ 10 mã')],
                    can_them=[dict(ma='CCC', duoc_mua=True)], giu_khong_mua=[dict(ma='DDD')])
    d, luu = DSM.chan_thieu_du_lieu(ds(), [], None, '2026-11-13')
    assert DSM.ma_duoc_mua(d) == dict(AAA='du', CCC='cho') and luu == dict(ngay='2026-11-13', giai_ngan=['AAA'], can_them=['CCC'])
    cu = dict(ngay='2026-11-12', giai_ngan=['ZZZ'], can_them=[])
    d, luu = DSM.chan_thieu_du_lieu(ds(), ['bảng giá dài (port_gia.npz)'], cu, '2026-11-13')
    assert DSM.ma_duoc_mua(d) == {} and luu is None                   # không ghi đè bản đủ bằng bản thiếu
    c = d['chan_thieu_du_lieu']
    assert c['chan'] and c['ma_bi_chan'] == ['AAA', 'CCC'] and c['ban_du_gan_nhat'] == cu
    assert 'tạm chặn' in d['giai_ngan'][0]['vi_sao'] and d['giai_ngan'][1]['vi_sao'] == 'đã đủ 10 mã'
    assert d['giu_khong_mua'] == [dict(ma='DDD')]                      # mã đang cầm vẫn giữ
    assert 'ZZZ' not in DSM.ma_duoc_mua(d)                             # bản cũ KHÔNG dùng để mua
    g = DSM.CHAN_KHI_THIEU_DU_LIEU
    try:
        DSM.CHAN_KHI_THIEU_DU_LIEU = False
        assert DSM.ma_duoc_mua(DSM.chan_thieu_du_lieu(ds(), ['x'], None, 'd')[0]) == dict(AAA='du', CCC='cho')
    finally:
        DSM.CHAN_KHI_THIEU_DU_LIEU = g


def test_cong_thuc_B_chinh_thuc():
    assert IN.CONG_THUC_UU_TIEN == 'B' and set(IN.PHIEN_BAN_XEP_HANG) == {'A', 'B'}


def test_luan_diem_hong_khong_bi_bo_qua_im_lang(tmp_path, monkeypatch):
    """14/11: CTG.json hỏng JSON làm lượt 04:11 chỉ còn 110 luận điểm mà không báo gì. Giờ phải ghi tên + chặn mua."""
    import importlib, sys as _s
    _s.path.insert(0, str(ROOT / 'port'))
    BU = importlib.import_module('build')
    (tmp_path / 'AAA.json').write_text('{"ma":"AAA"}', encoding='utf-8')
    (tmp_path / 'CTG.json').write_text('{"ma":"CTG"}\n"quy_bctc": "Q3/26"\n', encoding='utf-8')
    monkeypatch.setattr(BU, 'LUAN', tmp_path)
    out = BU.load_luan()
    assert set(out) == {'AAA'} and BU.LUAN_HONG == ['CTG']
    import danh_sach as DS
    ds = dict(giai_ngan=[dict(ma='MWG', duoc_mua=True)], can_them=[])
    ds2, ban = DS.chan_thieu_du_lieu(ds, ['luận điểm đọc không được: CTG'], None, '2026-11-13')
    assert ban is None and ds2['giai_ngan'][0]['duoc_mua'] is False
    src = (ROOT / 'port' / 'vong_moi.py').read_text(encoding='utf-8')
    assert "luận điểm đọc không được" in src and 'luan_hong' in src
