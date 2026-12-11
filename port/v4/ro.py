# -*- coding: utf-8 -*-
"""Rổ nghiên cứu 120 mã — CÓ PHIÊN BẢN (NSI V4, 22/11/2026).

Vấn đề cũ: "TOP120" là cờ `inuni` của bot (TOP120 theo GTGD bình quân 20 phiên), tính lại MỖI PHIÊN. Hồ sơ, pool,
Watchlist, sổ giả lập mỗi nơi cầm một danh sách khác nhau, không lịch sử, không lý do.

Từ nay:
  · Rổ là một danh sách CỐ ĐỊNH có số phiên bản. Phiên bản 1 = 120 mã `inuni` ngày 20/11/2026 (audit V4).
  · Chỉ đổi ở KỲ RÀ SOÁT QUÝ: từ ngày đầu quý + 45 ngày (sau mùa BCTC), một lần mỗi quý. Danh sách đề xuất = TOP120 thanh
    khoản phiên đó; mỗi mã vào/ra ghi lý do. Không tự nới/thu hẹp số lượng (luôn = cờ inuni của bot, hiện 120).
  · Mã rời rổ KHÔNG bị xoá hồ sơ/kho BCTC — chỉ đổi cờ `trong_ro`.
  · Cờ thanh khoản hằng ngày của bot không bị ảnh hưởng (file này chỉ ĐỌC lookup.inuni).
File: state/v4/ro_120.json (giữ tên file cũ cho khỏi chuyển dữ liệu; số mã thật xem `so_ma`)

11/12/2026 — RỔ 150 (anh Sơn chốt 10/12, SPEC "Phân tích 150 mã"): rổ nghiên cứu = 150 mã của trang Phân tích (HOSE + HNX,
GTGD bình quân tháng trước). Lần đầu đọc được rổ 150 → lên phiên bản mới NGAY (không chờ kỳ rà soát), ghi lý do. Từ đó
kỳ rà soát quý so với rổ 150 hôm đó thay cho cờ inuni. Không đọc được rổ 150 → giữ rổ đang có, báo lệch theo inuni như cũ.
"""
from __future__ import annotations

from datetime import date, timedelta

from . import luu as IO

FILE = 'ro_120.json'
TRE_SAU_DAU_QUY = 45
GOC_V1 = dict(ngay='2026-11-20', nguon='nguyensoninvest index.html DATA.lookup[*].inuni (TOP120 GTGD TB20, R54) — audit V4 21/11/2026')


def _ky(d: date) -> str:
    return f'{d.year}Q{(d.month - 1) // 3 + 1}'


def _dau_quy(d: date) -> date:
    return date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)


def den_ky_ra_soat(ro: dict, hom_nay: date) -> bool:
    """Đã tới kỳ rà soát quý chưa: quý hiện tại chưa rà, và đã qua đầu quý + 45 ngày."""
    if hom_nay < _dau_quy(hom_nay) + timedelta(days=TRE_SAU_DAU_QUY):
        return False
    return ro.get('ky_ra_soat_cuoi') != _ky(hom_nay)


def uni_hom_nay(D: dict) -> list[str]:
    return sorted(k for k, v in (D.get('lookup') or {}).items() if (v or {}).get('inuni'))


def tao_v1(ds: list[str]) -> dict:
    ds = sorted(set(ds))
    return dict(phien_ban=1, hieu_luc_tu=GOC_V1['ngay'], ky_ra_soat_cuoi=_ky(date.fromisoformat(GOC_V1['ngay'])),
                so_ma=len(ds), ma=ds, tieu_chi='TOP120 GTGD bình quân 20 phiên (cờ inuni của bot) tại ngày hiệu lực',
                lich_su=[dict(phien_ban=1, ngay=GOC_V1['ngay'], them=ds, bot=[], ly_do='phiên bản đầu — chụp rổ thật ' + GOC_V1['nguon'])])


TIEU_CHI_150 = 'pt150'
MO_TA_150 = '150 mã trang Phân tích: HOSE + HNX, GTGD bình quân tháng trước lớn nhất (anh Sơn chốt 10/12/2026)'


def _len_150(ro: dict, ro150: list[str], hom_nay: date) -> dict:
    cur, moi = set(ro['ma']), set(ro150)
    ro = dict(ro)
    ro['phien_ban'] += 1
    ro['hieu_luc_tu'] = hom_nay.isoformat()
    ro['ma'] = sorted(moi)
    ro['so_ma'] = len(moi)
    ro['tieu_chi'] = MO_TA_150
    ro['tieu_chi_ma'] = TIEU_CHI_150
    ro['ky_ra_soat_cuoi'] = _ky(hom_nay)       # vừa đổi rổ = đã rà soát quý này
    ro['lich_su'] = list(ro.get('lich_su') or []) + [dict(
        phien_ban=ro['phien_ban'], ngay=hom_nay.isoformat(), them=sorted(moi - cur), bot=sorted(cur - moi),
        ly_do='anh Sơn chốt 10/12/2026: rổ nghiên cứu Lọc Port = rổ 150 mã của trang Phân tích (giữ nguyên phễu 20 → 8 → 5)')]
    return ro


def cap_nhat(ro: dict | None, D: dict, hom_nay: date, goc_v1: list[str] | None = None,
             ro150: list[str] | None = None) -> tuple[dict, dict]:
    """→ (rổ, báo cáo). Không tới kỳ rà soát thì rổ giữ nguyên; chỉ báo độ lệch với thanh khoản hôm nay.
    ro150 = rổ trang Phân tích hôm nay (None nếu không đọc được)."""
    if not ro:
        if not goc_v1:
            raise ValueError('chưa có rổ 120 và không có danh sách gốc phiên bản 1')
        ro = tao_v1(goc_v1)
    chuyen = False
    if ro150 and ro.get('tieu_chi_ma') != TIEU_CHI_150:
        ro, chuyen = _len_150(ro, ro150, hom_nay), True
    dung150 = ro.get('tieu_chi_ma') == TIEU_CHI_150
    if dung150 and not ro150:          # đã sang rổ 150 mà hôm nay không đọc được → không rà soát theo inuni
        bc = dict(phien_ban=ro['phien_ban'], so_ma=len(ro['ma']), lech_thanh_khoan=None, ra_soat=False,
                  ghi_chu='không đọc được rổ 150 trang Phân tích hôm nay — giữ rổ')
        return ro, bc
    uni = set(ro150) if dung150 else set(uni_hom_nay(D))
    cur = set(ro['ma'])
    bc = dict(phien_ban=ro['phien_ban'], so_ma=len(cur), lech_thanh_khoan=dict(ngoai_ro_nay_thanh_khoan=sorted(uni - cur),
              trong_ro_nay_roi_top=sorted(cur - uni)), ra_soat=False, nguon='rổ 150 Phân tích' if dung150 else 'cờ inuni',
              chuyen_150=chuyen)
    if uni and len(uni) >= 100 and den_ky_ra_soat(ro, hom_nay):
        them, bot = sorted(uni - cur), sorted(cur - uni)
        ro = dict(ro)
        ro['ky_ra_soat_cuoi'] = _ky(hom_nay)
        if them or bot:
            ro['phien_ban'] += 1
            ro['hieu_luc_tu'] = hom_nay.isoformat()
            ro['ma'] = sorted(uni)
            ro['so_ma'] = len(uni)
            ro['lich_su'] = list(ro.get('lich_su') or []) + [dict(
                phien_ban=ro['phien_ban'], ngay=hom_nay.isoformat(), them=them, bot=bot,
                ly_do=f'rà soát quý {_ky(hom_nay)}: vào/rời ' + ('rổ 150 trang Phân tích' if dung150 else f'TOP{len(uni)} GTGD bình quân 20 phiên'))]
        else:
            ro['lich_su'] = list(ro.get('lich_su') or []) + [dict(phien_ban=ro['phien_ban'], ngay=hom_nay.isoformat(), them=[], bot=[],
                                                                  ly_do=f'rà soát quý {_ky(hom_nay)}: không đổi')]
        bc['ra_soat'] = True
        bc['phien_ban'] = ro['phien_ban']
    return ro, bc


def ro_tai_ngay(ro: dict, ngay: str) -> list[str]:
    """Danh sách rổ có hiệu lực tại một ngày (cho chạy lùi không thiên lệch sống sót)."""
    ds: set[str] = set()
    for h in sorted(ro.get('lich_su') or [], key=lambda x: (x['ngay'], x['phien_ban'])):
        if h['ngay'] > ngay:
            break
        ds |= set(h.get('them') or [])
        ds -= set(h.get('bot') or [])
    return sorted(ds)


def chay(D: dict, hom_nay: date | None = None, goc_v1: list[str] | None = None,
         ro150: list[str] | None = None) -> tuple[dict, dict]:
    p = IO.STATE / FILE
    ro, bc = cap_nhat(IO.rj(p), D, hom_nay or date.fromisoformat(IO.hom_nay()), goc_v1, ro150)
    IO.wj(p, ro)
    return ro, bc
