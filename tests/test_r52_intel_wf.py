# -*- coding: utf-8 -*-
"""R52 (12/11/2026): kiểm ngoài mẫu điểm chất lượng intel — không nhìn trước BCTC, vũ trụ theo ngày, nhãn trừ phí,
cổng nghiệm thu bắt được tín hiệu thật và KHÔNG cho qua nhiễu. Dữ liệu tổng hợp có hạt giống cố định."""
import random
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'research'))
sys.path.insert(0, str(ROOT / 'port'))
import r52_intel_wf as R  # noqa: E402


def _lich(n):
    d, out = date(2019, 1, 1), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _quy(y0=2017, n=36):
    y, q, out = y0, 1, []
    for _ in range(n):
        out.append((y, q))
        y, q = (y, q + 1) if q < 4 else (y + 1, 1)
    return out


def _rows(tang: float, roe: float, cfo_k: float):
    """LN quý tăng `tang`/quý; avail = 30 ngày sau hết quý."""
    out, v = [], 100.0
    for y, q in _quy():
        v *= 1 + tang
        het = date(y + (q == 4), (q * 3) % 12 + 1, 1)
        out.append(dict(y=y, q=q, avail=het + timedelta(days=30), npat=v, rev=v * 10, roe=roe, cfo=v * cfo_k, pe=10, pb=1.5))
    return out


def _the_gioi(co_tin_hieu: bool, seed=7, n_ma=60, n_phien=1700):
    rnd = random.Random(seed)
    cal = _lich(n_phien)
    sym = [f'M{k:02d}' for k in range(n_ma)]
    q = [rnd.random() for _ in sym]                       # chất lượng thật 0..1
    rows = {s: _rows(-0.02 + 0.08 * q[k], 0.05 + 0.20 * q[k], 0.2 + 1.0 * q[k]) for k, s in enumerate(sym)}
    C = [[100.0] * n_ma]
    vni = [1000.0]
    for _ in range(1, n_phien):
        C.append([C[-1][k] * (1 + (0.0006 * (q[k] - 0.5) if co_tin_hieu else 0) + rnd.gauss(0, 0.012)) for k in range(n_ma)])
        vni.append(vni[-1] * (1 + rnd.gauss(0, 0.006)))
    TV = [[1e10] * n_ma for _ in range(n_phien)]
    return cal, sym, C, vni, TV, rows


def test_khong_nhin_truoc_bctc():
    rows = _rows(0.03, 0.2, 1.0)
    F = R.Funda({'A': rows})
    d = '2022-06-15'
    a = R.diem_ngay(F, 'A', d, 'Bán lẻ')
    sau = [dict(r, npat=r['npat'] * 50, roe=0.9, cfo=-1e9) if r['avail'].isoformat() > d else r for r in rows]
    b = R.diem_ngay(R.Funda({'A': sau}), 'A', d, 'Bán lẻ')
    assert a == b                                          # đổi số các quý CHƯA công bố → điểm ngày d không đổi
    f, _ = R.Funda({'A': rows}).tai('A', d)
    het_quy_cuoi = f['q'][-1]
    assert het_quy_cuoi == 'Q1/22'                         # Q2/22 (avail 31/07/2022) chưa được thấy ngày 15/06/2022


def test_chuoi_cat_tai_cho_hong_khong_noi_suy():
    rows = [r for r in _rows(0.03, 0.2, 1.0) if (r['y'], r['q']) != (2021, 2)]
    x = R.chuoi_pit([r for r in rows if r['avail'].isoformat() <= '2022-12-31'])
    assert x is None or x[0]['q'][0] == 'Q3/21'            # thiếu Q2/21 → chuỗi bắt đầu sau chỗ hổng (5 quý < 8 → None)


def test_vu_tru_chi_dung_gtgd_truoc_ngay_mau():
    TV = [[1.0, 5.0, 9.0] for _ in range(100)]
    for t in range(70, 100):
        TV[t] = [99.0, 5.0, 0.0]                           # từ phiên 70 mã 0 mới thanh khoản
    assert R.vu_tru_ngay(TV, 70, top=1) == [2]             # tại phiên 70 chỉ thấy tới phiên 69
    assert R.vu_tru_ngay(TV, 99, top=1) == [0]


def test_nhan_tru_phi_va_khong_doan_khi_thieu_phien():
    C = [[100.0], [110.0]]
    vni = [1000.0, 1000.0]
    assert abs(R.nhan(C, vni, 0, 0, 1) - (10.0 - R.PHI)) < 1e-9
    assert R.nhan(C, vni, 0, 0, 2) is None and R.nhan(C, vni, 1, 0, 1) is None


def test_cong_bat_duoc_tin_hieu_that():
    cal, sym, C, vni, TV, rows = _the_gioi(True)
    kq = R.danh_gia(R.lay_mau(cal, sym, C, vni, TV, rows, {}))
    k = kq['ky']['120p']
    assert k['ic_tb'] > 0.05 and kq['cong']['qua'], kq['cong']
    assert k['so_nam'] >= 3 and k['ic_khong_chong']['n'] < k['so_ngay']      # t chỉ tính trên ngày không chồng nhãn


def test_cong_khong_cho_qua_nhieu():
    qua = 0
    for seed in (1, 2, 3, 4, 5):
        cal, sym, C, vni, TV, rows = _the_gioi(False, seed=seed, n_ma=40, n_phien=1500)
        qua += R.danh_gia(R.lay_mau(cal, sym, C, vni, TV, rows, {}))['cong']['qua']
    assert qua <= 1                                        # nhiễu thuần: không quá 1/5 lần lọt cổng


def test_thieu_mau_thi_khong_qua():
    assert R.cong(dict(so_nam=2, nam_ic_duong=2, ic_tb=0.3, ic_khong_chong=dict(t=9)))['ket_luan'] == 'CHƯA ĐỦ MẪU'
    assert not R.cong(dict(so_nam=0))['qua']


def test_r52b_tach_phi_tai_chinh_bat_nhieu_cau_truc():
    """Nhóm tài chính tự có điểm tiền/lãi cao VÀ (cài sẵn) chạy hơn → IC cả rổ của phần đó dương giả.
    Đo riêng phi tài chính (chất lượng không liên quan giá) phải không còn tín hiệu."""
    rnd = random.Random(11)
    cal = _lich(1500)
    sym = [f'M{k:02d}' for k in range(50)]
    tc = {s: k < 15 for k, s in enumerate(sym)}
    rows = {s: _rows(0.01, 0.08 + 0.15 * rnd.random(), 0.2 + rnd.random()) for s in sym}
    C, vni = [[100.0] * 50], [1000.0]
    for _ in range(1, 1500):
        C.append([C[-1][k] * (1 + (0.0006 if tc[s] else 0) + rnd.gauss(0, 0.012)) for k, s in enumerate(sym)])
        vni.append(vni[-1] * (1 + rnd.gauss(0, 0.006)))
    TV = [[1e10] * 50 for _ in range(1500)]
    nganh = {s: ('Ngân hàng' if tc[s] else 'Hóa chất') for s in sym}
    kq = R.danh_gia(R.lay_mau(cal, sym, C, vni, TV, rows, nganh))
    ca_ro = kq['tung_phan']['tien_hoac_sach']['120p']['ic_tb']
    phi = kq['phi_tai_chinh']['tung_phan']['tien_hoac_sach']['120p']['ic_tb']
    assert ca_ro > 0.10 and abs(phi) < 0.05, (ca_ro, phi)
    assert kq['theo_nhom']['ngan_hang']['so_ngay'] > 0                  # 15 mã/ngày vẫn được chấm nhờ ngưỡng nhóm 8
    assert kq['tai_chinh_vs_phi']['tai_chinh']['vuot_tb_sau_phi'] > kq['tai_chinh_vs_phi']['phi_tai_chinh']['vuot_tb_sau_phi']
