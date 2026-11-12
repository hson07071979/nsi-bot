# -*- coding: utf-8 -*-
"""R52 — kiểm ngoài mẫu điểm chất lượng doanh nghiệp của Port Intelligence V3 (`port/intel.py: chat_luong`).

CHỈ NGHIÊN CỨU. Không đụng PROD, không đổi luật giải ngân, không đổi trọng số. Kết quả → evidence/r52_intel_wf.json.

Câu hỏi: điểm chất lượng (tăng trưởng 40 · chất lượng lợi nhuận 40 · an toàn 20) có xếp hạng đúng mức hơn/kém
VN-Index sau 60/120/250 phiên hay không, tính theo đúng dữ liệu đã công bố tới từng ngày?

Chống nhìn trước / rò rỉ:
  · BCTC: chỉ quý có `avail` ≤ ngày mẫu (prep.parse_funda luồng `co_ban` — phiên sau ngày công bố). Test:
    tests/test_r52_intel_wf.py::test_khong_nhin_truoc_bctc (đổi số quý CHƯA công bố → điểm không đổi).
  · Vũ trụ theo ngày: top N theo GTGD trung bình 60 phiên TRƯỚC ngày mẫu (không dùng danh sách thanh khoản hôm nay).
    Lưu ý: mã đã hủy niêm yết chỉ có mặt nếu nguồn giá còn giữ → thiên lệch sống sót giảm nhưng chưa hết.
  · Nhãn: giá điều chỉnh, (mã / VNI) sau n phiên, trừ phí khứ hồi 0,40%. Mẫu chưa đủ n phiên → bỏ (không đoán).
  · Công thức KHÔNG luyện trên dữ liệu (thang viết tay 12/11/2026) nên không có bước luyện để rò rỉ; nhưng người viết
    đã biết lịch sử → đây là kiểm định công thức cố định theo từng năm, KHÔNG phải bằng chứng live. Bằng chứng live
    duy nhất là sổ `state/so_intel.json`.
  · t-thống kê: chỉ dùng các ngày mẫu cách nhau ≥ n phiên (nhãn không chồng nhau).

Hai cột của bot không dựng lại được theo ngày và được để trung tính trong chạy lùi (ghi rõ trong kết quả):
  cờ lãi bất thường (`tim`) và cổng CFO/ICR (`block`). Vì vậy R52 kiểm phần tăng trưởng + ROE + tiền/lãi, chưa kiểm
  phần phạt lãi bất thường.

Cổng nghiệm thu (đúng cổng vòng học hiện hành, không tự nới): kỳ chính 120 phiên, IC dương ở ≥ 2/3 số năm,
IC trung bình > 0, t (không chồng) ≥ 2. Trượt → điểm chất lượng chỉ dùng để MÔ TẢ, không dùng xếp hạng Watchlist.

Chạy trên CI: Actions → "Nghiên cứu" → Run workflow → chọn nhánh này, script `r52_intel_wf.py`.
"""
from __future__ import annotations

import bisect
import json
import math
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'port'))
import intel as IN  # noqa: E402

KY = (60, 120, 250)
KY_CHINH = 120
BUOC = 5                  # 5 phiên một ngày mẫu
TU = '2020-01-01'
TOP_VU_TRU = 110          # vũ trụ theo ngày: top GTGD 60 phiên trước đó (bằng cỡ TOP110 của hệ)
MIN_MA_NGAY = 20
MIN_MA_NHOM = 8            # bảng theo nhóm: top110 chỉ có ~17 ngân hàng/ngày → ngưỡng 20 làm mất cả nhóm (R52 lượt 1)
TAI_CHINH = ('ngan_hang', 'chung_khoan', 'bao_hiem')
PHI = IN.PHI_KHU_HOI
PHAN = ('ln_4q', 'deu_dan', 'doanh_thu', 'roe', 'roe_xu_huong', 'tien_hoac_sach', 'an_toan')


def _so(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None


def _avail(r) -> str:
    a = r.get('avail')
    return a.isoformat() if isinstance(a, date) else str(a)[:10]


class Funda:
    """BCTC theo ngày được dùng. `tai(mã, ngày)` chỉ thấy quý có avail ≤ ngày."""

    def __init__(self, rows_f: dict):
        self.r = {}
        for s, rows in (rows_f or {}).items():
            rr = sorted((r for r in rows or [] if _avail(r) > '1900'), key=_avail)
            self.r[s] = (rr, [_avail(r) for r in rr])
        self.nho = {}

    def tai(self, s: str, d: str):
        if s not in self.r:
            return None
        rr, av = self.r[s]
        k = bisect.bisect_right(av, d)
        if (s, k) not in self.nho:
            self.nho[(s, k)] = chuoi_pit(rr[:k])
        return self.nho[(s, k)]


def chuoi_pit(rows: list[dict]):
    """Từ các quý ĐÃ công bố dựng (f, lk) đúng dạng `intel.co_ban` nhận: 12 quý liền nhau gần nhất.
    Thiếu quý ở giữa → cắt chuỗi tại chỗ hổng (không nội suy)."""
    idx = {(r.get('y'), r.get('q')): r for r in rows}
    if not idx:
        return None
    y, q = max(idx)
    ky = []
    for _ in range(12):
        if (y, q) not in idx:
            break
        ky.append((y, q))
        y, q = (y, q - 1) if q > 1 else (y - 1, 4)
    ky.reverse()
    if len(ky) < 8:
        return None

    def cot(k):
        return [_so(idx[t].get(k)) for t in ky]
    np_, rev = cot('npat'), cot('rev')
    roe = [None if v is None else round(v * 100 if abs(v) <= 1.5 else v, 2) for v in cot('roe')]
    ny = []
    for (yy, qq), v in zip(ky, np_):
        p = _so((idx.get((yy - 1, qq)) or {}).get('npat'))
        ny.append(None if v is None or p is None or p == 0 else round((v - p) / abs(p) * 100, 1))
    cfo4 = [_so(idx[t].get('cfo')) for t in ky[-4:]]
    f = dict(q=[f'Q{qq}/{str(yy)[2:]}' for yy, qq in ky], np=np_, rev=rev, ny=ny, roe=roe,
             pe=cot('pe'), pb=cot('pb'), tim=[])                     # tim: không dựng lại được theo ngày → trung tính
    lk = dict(cfo_ty=sum(cfo4) if all(v is not None for v in cfo4) else None, block=None)
    return f, lk


def diem_ngay(F: Funda, s: str, d: str, sector: str):
    x = F.tai(s, d)
    if not x:
        return None
    nh = IN.nhom_nganh(sector)
    c = IN.co_ban(x[0], x[1], nh)
    if c.get('np4') is None or c.get('np4_truoc') is None:
        return None
    cl = IN.chat_luong(c, nh)
    return dict(diem=cl['tong'], phan=cl['phan'], nhom=nh, loai=c['loai_tang_truong']['nhan'])


def nhan(C, vni, i: int, j: int, n: int):
    if i + n >= len(vni):
        return None
    a, b = float(C[i][j]), float(C[i + n][j])
    v0, v1 = float(vni[i]), float(vni[i + n])
    if not (a > 0 and b > 0 and v0 > 0 and v1 > 0):
        return None
    return ((b / a) / (v1 / v0) - 1) * 100 - PHI


def vu_tru_ngay(TV, i: int, top: int = TOP_VU_TRU) -> list[int]:
    """Top `top` mã theo GTGD trung bình 60 phiên TRƯỚC phiên i (không gồm phiên i trở đi)."""
    if TV is None:
        return None
    lo = max(0, i - 60)
    if i - lo < 20:
        return []
    tb = []
    for j in range(len(TV[0])):
        v = [float(TV[t][j]) for t in range(lo, i)]
        v = [x for x in v if math.isfinite(x)]
        if len(v) >= 20:
            tb.append((sum(v) / len(v), j))
    tb.sort(reverse=True)
    return [j for _, j in tb[:top]]


def lay_mau(cal, sym, C, vni, TV, rows_f: dict, nganh: dict, tu: str = TU, buoc: int = BUOC, top: int = TOP_VU_TRU):
    F = Funda(rows_f)
    i0 = max(bisect.bisect_left(list(cal), tu), 61)
    out = []
    for i in range(i0, len(cal), buoc):
        d = str(cal[i])
        js = vu_tru_ngay(TV, i, top)
        if js is None:
            js = range(len(sym))
        for j in js:
            s = str(sym[j])
            x = diem_ngay(F, s, d, nganh.get(s, ''))
            if x is None:
                continue
            y = {n: nhan(C, vni, i, j, n) for n in KY}
            if all(v is None for v in y.values()):
                continue
            out.append(dict(ngay=d, i=i, ma=s, y=y, **x))
    return out


# ---------------------------------------------------------------- chấm
def _hang(a):
    o = sorted(range(len(a)), key=lambda k: a[k])
    r = [0.0] * len(a)
    k = 0
    while k < len(o):
        m = k
        while m + 1 < len(o) and a[o[m + 1]] == a[o[k]]:
            m += 1
        for t in range(k, m + 1):
            r[o[t]] = (k + m) / 2
        k = m + 1
    return r


def spearman(x, y):
    if len(x) < 5:
        return None
    hx, hy = _hang(x), _hang(y)
    mx, my = sum(hx) / len(hx), sum(hy) / len(hy)
    sx = math.sqrt(sum((a - mx) ** 2 for a in hx))
    sy = math.sqrt(sum((b - my) ** 2 for b in hy))
    return None if sx == 0 or sy == 0 else sum((a - mx) * (b - my) for a, b in zip(hx, hy)) / (sx * sy)


def _tk(xs):
    n = len(xs)
    if n == 0:
        return dict(n=0, tb=None, t=None)
    m = sum(xs) / n
    if n < 2:
        return dict(n=n, tb=round(m, 4), t=None)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return dict(n=n, tb=round(m, 4), t=round(m / (sd / math.sqrt(n)), 2) if sd > 0 else None)


def cham(mau: list[dict], n: int, khoa=lambda m: m['diem'], loc=None, min_ma: int = None) -> dict:
    by = {}
    for m in mau:
        if m['y'].get(n) is not None and (loc is None or loc(m)):
            by.setdefault((m['i'], m['ngay']), []).append(m)
    ngay = []
    for (i, d), xs in sorted(by.items()):
        if len(xs) < (min_ma or MIN_MA_NGAY):
            continue
        sc, y = [khoa(m) for m in xs], [m['y'][n] for m in xs]
        ic = spearman(sc, y)
        if ic is None:
            continue
        o = sorted(range(len(xs)), key=lambda k: (-sc[k], xs[k]['ma']))
        top10 = o[:10]
        ngay.append(dict(i=i, ngay=d, n=len(xs), ic=ic, top10=sum(y[k] for k in top10) / len(top10) - sum(y) / len(y)))
    theo_nam = {}
    for x in ngay:
        theo_nam.setdefault(x['ngay'][:4], []).append(x)
    # ngày không chồng nhãn: cách nhau ≥ n phiên
    ko, cuoi = [], None
    for x in ngay:
        if cuoi is None or x['i'] - cuoi >= n:
            ko.append(x)
            cuoi = x['i']
    nam = [dict(nam=k, so_ngay=len(v), ic=round(sum(x['ic'] for x in v) / len(v), 4),
                top10_hon_ca_ro=round(sum(x['top10'] for x in v) / len(v), 2)) for k, v in sorted(theo_nam.items())]
    return dict(ky=n, so_ngay=len(ngay), so_mau=sum(x['n'] for x in ngay),
                ic_tb=_tk([x['ic'] for x in ngay])['tb'], ic_khong_chong=_tk([x['ic'] for x in ko]),
                top10_hon_ca_ro_khong_chong=_tk([x['top10'] for x in ko]), theo_nam=nam,
                nam_ic_duong=sum(1 for x in nam if x['ic'] > 0), so_nam=len(nam))


def cong(kq: dict) -> dict:
    """Cổng nghiệm thu: IC dương ≥ 2/3 số năm · IC TB > 0 · t không chồng ≥ 2. Thiếu mẫu → CHƯA ĐỦ MẪU (không qua)."""
    t = (kq.get('ic_khong_chong') or {}).get('t')
    if not kq.get('so_nam') or kq['so_nam'] < 3 or t is None:
        return dict(qua=False, ket_luan='CHƯA ĐỦ MẪU', ly_do=f"{kq.get('so_nam') or 0} năm, t={t}")
    dk = dict(nam=kq['nam_ic_duong'] * 3 >= kq['so_nam'] * 2, ic=(kq.get('ic_tb') or 0) > 0, t=t >= 2)
    qua = all(dk.values())
    return dict(qua=qua, dieu_kien=dk, ket_luan='QUA — đủ điều kiện ĐỀ XUẤT dùng xếp hạng (vẫn cần anh Sơn duyệt)' if qua
                else 'TRƯỢT — điểm chất lượng chỉ dùng để mô tả, không dùng xếp hạng',
                ly_do=f"IC dương {kq['nam_ic_duong']}/{kq['so_nam']} năm · IC TB {kq.get('ic_tb')} · t không chồng {t}")


def danh_gia(mau: list[dict]) -> dict:
    out = dict(ky={}, tung_phan={}, theo_nhom={}, theo_loai_tang_truong={})
    for n in KY:
        out['ky'][f'{n}p'] = cham(mau, n)
    out['cong'] = cong(out['ky'][f'{KY_CHINH}p'])
    for p in PHAN:
        out['tung_phan'][p] = {f'{n}p': {k: v for k, v in cham(mau, n, khoa=lambda m, p=p: m['phan'].get(p, 0)).items()
                                       if k in ('ic_tb', 'ic_khong_chong', 'nam_ic_duong', 'so_nam')} for n in KY}
    # R52b: trong chạy lùi cờ lãi bất thường để trung tính → MỌI mã tài chính tự có 15 (tiền/lãi) + 20 (an toàn).
    # IC của hai phần này trên cả rổ vì vậy lẫn hiệu ứng "tài chính vs phi tài chính". Đo lại riêng phi tài chính.
    phi = lambda m: m['nhom'] not in TAI_CHINH  # noqa: E731
    out['phi_tai_chinh'] = dict(tong={f'{n}p': {k: v for k, v in cham(mau, n, loc=phi).items()
                                                if k in ('so_ngay', 'so_mau', 'ic_tb', 'ic_khong_chong', 'nam_ic_duong', 'so_nam')}
                                      for n in KY})
    out['phi_tai_chinh']['cong'] = cong(cham(mau, KY_CHINH, loc=phi))
    out['phi_tai_chinh']['tung_phan'] = {
        p: {f'{n}p': {k: v for k, v in cham(mau, n, khoa=lambda m, p=p: m['phan'].get(p, 0), loc=phi).items()
                      if k in ('ic_tb', 'ic_khong_chong', 'nam_ic_duong', 'so_nam')} for n in KY} for p in PHAN}
    g = {}
    for m in mau:
        if m['y'].get(KY_CHINH) is not None:
            g.setdefault('tai_chinh' if m['nhom'] in TAI_CHINH else 'phi_tai_chinh', []).append(m['y'][KY_CHINH])
    out['tai_chinh_vs_phi'] = {k: dict(mau=len(v), vuot_tb_sau_phi=round(sum(v) / len(v), 2)) for k, v in sorted(g.items())}
    for nh in IN.TEN_NHOM:
        r = cham(mau, KY_CHINH, loc=lambda m, nh=nh: m['nhom'] == nh, min_ma=MIN_MA_NHOM)
        out['theo_nhom'][nh] = {k: r[k] for k in ('so_ngay', 'so_mau', 'ic_tb', 'ic_khong_chong', 'nam_ic_duong', 'so_nam')}
    g = {}
    for m in mau:
        if m['y'].get(KY_CHINH) is not None:
            g.setdefault(m['loai'], []).append(m['y'][KY_CHINH])
    out['theo_loai_tang_truong'] = {k: dict(mau=len(v), vuot_tb_sau_phi=round(sum(v) / len(v), 2)) for k, v in sorted(g.items())}
    return out


def main() -> int:
    os.chdir(ROOT)
    sys.path.insert(0, ROOT)
    import numpy as np
    from research import port_data as PD
    from prep import parse_funda
    d = PD.load()
    cal, sym = [str(x) for x in d['cal']], [str(x) for x in d['sym']]
    rows_f = parse_funda('data/funda_raw2.json', luong='co_ban')
    try:
        nganh = json.load(open('data/sector2.json', encoding='utf-8'))
    except (OSError, ValueError):
        nganh = {}
    C, TV, vni = np.asarray(d['C'], dtype=float), np.asarray(d['TV'], dtype=float), np.asarray(d['vni'], dtype=float)
    mau = lay_mau(cal, sym, C, vni, TV, rows_f, nganh)
    kq = danh_gia(mau)
    kq['meta'] = dict(phien_ban='r52b (tách phi tài chính, ngưỡng nhóm 8 mã)', mo_hinh=IN.MO_HINH, tu=TU, den=cal[-1], buoc=BUOC, top_vu_tru=TOP_VU_TRU, phi_khu_hoi=PHI,
                      so_mau=len(mau), so_ma=len({m['ma'] for m in mau}), git_sha=os.environ.get('GITHUB_SHA'),
                      gioi_han=['cờ lãi bất thường (tim) và cổng CFO/ICR (block) của bot để trung tính',
                                'mã hủy niêm yết chỉ có nếu nguồn giá còn giữ (sống sót giảm, chưa hết)',
                                'công thức viết sau khi đã biết lịch sử → không thay được sổ live so_intel'])
    os.makedirs('evidence', exist_ok=True)
    json.dump(kq, open('evidence/r52_intel_wf.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(dict(cong=kq['cong'], cong_phi_tai_chinh=kq['phi_tai_chinh']['cong'],
                          tien_hoac_sach_phi_tc=kq['phi_tai_chinh']['tung_phan']['tien_hoac_sach'], ky={k: {a: v[a] for a in ('so_ngay', 'so_mau', 'ic_tb', 'ic_khong_chong',
                                                                      'top10_hon_ca_ro_khong_chong', 'nam_ic_duong', 'so_nam')}
                                               for k, v in kq['ky'].items()}), ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
