# -*- coding: utf-8 -*-
"""NỐI TRANG PHÂN TÍCH 150 MÃ VÀO LỌC PORT V4 (anh Sơn chốt 10/12/2026, làm 11/12/2026).

SPEC "Phân tích 150 mã": rổ 150 là gốc của cả hệ — Lọc Port V4 chuyển rổ 120 → 150 (giữ phễu Top 20 → Pitch 8 →
Tầm soát 5 → READY), và Port dùng trang phân tích để ĐỐI CHIẾU trước khi chọn mã giải ngân.

File này chỉ ĐỌC, không ghi gì của trang Phân tích:
  · index  = out/phan_tich/index.json (rổ 150 + nhãn + tiềm năng theo giá đóng cửa). Lượt port chạy ở workflow riêng,
             không có data/fa.npz nên đọc bản đã đăng ở repo public; chạy tay thì đọc out/ của máy.
  · báo cáo = phan_tich/bao_cao/<MÃ>.json trong mã nguồn (tiêu đề, luận điểm, bẫy đỉnh, điều kiện sai).
Không đọc được thì trả None — port chạy như cũ (rổ giữ nguyên, không đối chiếu), không bao giờ làm hỏng lượt chạy.
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
URL = 'https://raw.githubusercontent.com/hson07071979/nguyensoninvest/main/phan_tich/index.json'
SO_MA_TOI_THIEU = 140        # index thiếu mã (lỗi dựng) thì không dùng để đổi rổ
TICH_CUC, TIEU_CUC = 'TICH_CUC', 'TIEU_CUC'
TEN_NHAN = dict(TICH_CUC='TÍCH CỰC', QUAN_SAT='QUAN SÁT', TIEU_CUC='TIÊU CỰC', KHONG_DG='KHÔNG ĐỊNH GIÁ', XEM_LAI='ĐANG XEM LẠI')


def doc_index() -> dict | None:
    p = os.environ.get('PORT_PT_INDEX')
    cand = [Path(p)] if p else [REPO / 'out' / 'phan_tich' / 'index.json']
    for f in cand:
        if f.exists():
            try:
                return json.loads(f.read_text(encoding='utf-8'))
            except Exception as e:  # noqa: BLE001
                print(f'phân tích: {f} hỏng ({e!r})')
    if p or os.environ.get('PORT_PT_MANG') == '0':
        return None
    try:
        with urllib.request.urlopen(URL, timeout=30) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:  # noqa: BLE001
        print(f'phân tích: không tải được index ({e!r}) — port chạy không đối chiếu')
        return None


def ro150(idx: dict | None) -> list[str] | None:
    ds = [x['ma'] for x in (idx or {}).get('ds') or [] if x.get('ma')]
    return sorted(set(ds)) if len(ds) >= SO_MA_TOI_THIEU else None


def _bao_cao(ma: str) -> dict:
    f = REPO / 'phan_tich' / 'bao_cao' / f'{ma}.json'
    try:
        return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    except Exception:  # noqa: BLE001
        return {}


def tom(idx: dict | None, ma_ds: list[str]) -> dict[str, dict]:
    """→ {mã: tóm tắt báo cáo cho port}. Mã chưa có báo cáo: co_bao_cao=False."""
    theo = {x['ma']: x for x in (idx or {}).get('ds') or [] if x.get('ma')}
    out = {}
    for m in ma_ds:
        x = theo.get(m)
        if not x or not x.get('co_bao_cao'):
            out[m] = dict(co_bao_cao=False)
            continue
        nsi = _bao_cao(m).get('lop_nsi') or {}
        sai = nsi.get('sai_khi') or []
        out[m] = dict(co_bao_cao=True, nhan=x.get('nhan'), ten_nhan=TEN_NHAN.get(x.get('nhan'), x.get('nhan')),
                      tiem_nang=x.get('tiem_nang'), gia=x.get('gia'), xau=x.get('xau'), co_so=x.get('co_so'), tot=x.get('tot'),
                      tieu_de=x.get('tieu_de'), cap_nhat=x.get('cap_nhat'), ngay=(idx or {}).get('ngay'),
                      bay_dinh=(nsi.get('bay_dinh') or '')[:400], sai_khi=list(sai)[:6] if isinstance(sai, list) else [str(sai)])
    return out


def doi_chieu(ma: str, k: dict, p: dict | None) -> list[str]:
    """Phiếu chấm của Claude (sau cham.kiem) so với báo cáo Phân tích của cùng mã → các điểm VÊNH cần đọc lại.
    Chỉ ghi nhận, không tự đổi điểm (điểm định giá đã được chặn ở cham.kiem)."""
    if not p or not p.get('co_bao_cao') or k.get('cu'):
        return []
    tp, out = k.get('thanh_phan') or {}, []
    tn = p.get('tiem_nang')
    if p.get('nhan') == TIEU_CUC and (tp.get('dinh_gia') or 0) >= 10:
        out.append(f"phiếu chấm định giá {tp.get('dinh_gia'):.0f}/20 nhưng báo cáo Phân tích TIÊU CỰC ({tn:+.0%} so với giá trị cơ sở)")
    if p.get('nhan') == TICH_CUC and k.get('loai_co_hoi') == 'khong_co_co_hoi':
        out.append(f'phiếu ghi "không có cơ hội" nhưng báo cáo Phân tích TÍCH CỰC ({tn:+.0%})')
    if p.get('nhan') == TICH_CUC and tn is not None and tn >= 0.3 and (tp.get('dinh_gia') or 0) < 8:
        out.append(f"báo cáo Phân tích thấy rẻ ({tn:+.0%}) mà phiếu chấm định giá chỉ {tp.get('dinh_gia'):.0f}/20")
    if p.get('nhan') == 'KHONG_DG' and (tp.get('dinh_gia') or 0) > 5:
        out.append('báo cáo Phân tích không định giá được (lỗ/âm vốn) mà phiếu chấm định giá > 5')
    return out
