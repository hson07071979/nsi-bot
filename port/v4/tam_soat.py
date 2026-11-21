# -*- coding: utf-8 -*-
"""TẦM SOÁT (Deep Due Diligence) — kho kết luận có cấu trúc (NSI V4, 22/11/2026).

Mỗi mã Tầm soát có một file state/v4/tam_soat/<MÃ>.json do NGƯỜI hoặc phiên Claude lập (máy KHÔNG tự viết kết luận).
Máy chỉ: dựng khung checklist cho mã mới vào Top 5, kiểm hồ sơ đủ mục chưa, và HẠ kết luận khi thiếu bằng chứng.

Kết luận hợp lệ: CONFIRMED / CONDITIONAL / REJECTED / INSUFFICIENT_EVIDENCE (mặc định). Đây là kết quả nghiên cứu,
không phải lệnh. CONFIRMED chỉ có hiệu lực khi đủ 6 mục A–F có nội dung + `nguoi_lap` + `ngay` và còn hạn review.
Tầm soát có quyền bác bỏ luận điểm Lọc Port: REJECTED ghi `phan_hoi_ho_so` → trang hiện cờ "hồ sơ/luận điểm cần review"
(không tự sửa hồ sơ đã khoá).
"""
from __future__ import annotations

from datetime import date, timedelta

from . import luu as IO

MUC = (
    ('A', 'audit_du_lieu', 'Audit dữ liệu: đối chiếu BCTC gốc + thuyết minh, kỳ/phạm vi hợp nhất, số trọng yếu'),
    ('B', 'kinh_doanh_tai_chinh', 'Business & financial deep dive: động cơ lợi nhuận, dòng tiền, nợ, đầu tư, thực thi'),
    ('C', 'catalyst_stress', 'Catalyst stress test: điều kiện, thời gian, tác động tài chính, nếu trễ 6–12 tháng'),
    ('D', 'dinh_gia', 'Định giá Bull/Base/Bear riêng (DCF/SOTP/RNAV theo ngành) + độ nhạy'),
    ('E', 'bear_case', 'Bear case độc lập: giả định – bằng chứng – tác động – điều kiện xác nhận/bác bỏ'),
    ('F', 'ket_luan', 'Kết luận + lịch review tiếp theo'),
)
KET_LUAN = ('CONFIRMED', 'CONDITIONAL', 'REJECTED', 'INSUFFICIENT_EVIDENCE')
HAN_REVIEW_NGAY = 100      # quá hạn review → coi như INSUFFICIENT_EVIDENCE


def khung(ma: str, ngay: str) -> dict:
    return dict(ma=ma, tao_luc=ngay, ket_luan='INSUFFICIENT_EVIDENCE', nguoi_lap=None, ngay=None, review_tiep=None,
                muc={k: dict(ma_muc=m, mo_ta=t, noi_dung=None, nguon=[]) for m, k, t in MUC},
                phan_hoi_ho_so=[], ghi_chu='khung máy dựng khi mã vào Tầm soát 5 — chưa có nội dung')


def doc(ma: str) -> dict | None:
    return IO.rj(IO.STATE / 'tam_soat' / f'{ma}.json')


def hieu_luc(ts: dict | None, hom_nay: date) -> dict:
    """Kết luận CÓ HIỆU LỰC (máy chỉ hạ, không nâng)."""
    if not ts:
        return dict(ket_luan='INSUFFICIENT_EVIDENCE', ly_do=['chưa có hồ sơ Tầm soát'], du_muc=0)
    kl = ts.get('ket_luan') if ts.get('ket_luan') in KET_LUAN else 'INSUFFICIENT_EVIDENCE'
    muc = ts.get('muc') or {}
    du = [k for _, k, _ in MUC if (muc.get(k) or {}).get('noi_dung')]
    ly = []
    if len(du) < len(MUC):
        ly.append(f'{len(du)}/{len(MUC)} mục có nội dung')
    if not ts.get('nguoi_lap') or not ts.get('ngay'):
        ly.append('thiếu người lập / ngày')
    elif (hom_nay - date.fromisoformat(ts['ngay'][:10])).days > HAN_REVIEW_NGAY:
        ly.append(f"quá {HAN_REVIEW_NGAY} ngày từ lần lập {ts['ngay'][:10]} — cần review")
    if kl in ('CONFIRMED', 'CONDITIONAL') and ly:
        kl = 'INSUFFICIENT_EVIDENCE'
    return dict(ket_luan=kl, khai_bao=ts.get('ket_luan'), ly_do=ly, du_muc=len(du), review_tiep=ts.get('review_tiep'),
                phan_hoi_ho_so=ts.get('phan_hoi_ho_so') or [])


def dam_bao_khung(ds: list[str], hom_nay: date) -> list[str]:
    """Mã mới vào Tầm soát 5 mà chưa có file → dựng khung (không ghi đè file đã có)."""
    moi = []
    for m in ds:
        p = IO.STATE / 'tam_soat' / f'{m}.json'
        if not p.exists():
            IO.wj(p, khung(m, hom_nay.isoformat()))
            moi.append(m)
    return moi


def tat_ca(hom_nay: date) -> dict[str, dict]:
    d = IO.STATE / 'tam_soat'
    if not d.exists():
        return {}
    return {p.stem: dict(hieu_luc(IO.rj(p), hom_nay), ho_so=IO.rj(p)) for p in sorted(d.glob('*.json'))}


def review_tiep(hom_nay: date) -> str:
    return (hom_nay + timedelta(days=HAN_REVIEW_NGAY)).isoformat()
