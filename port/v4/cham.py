# -*- coding: utf-8 -*-
"""PHIẾU CHẤM CỦA CLAUDE + MÁY KIỂM TRA NHẤT QUÁN (NSI V4, 22/11/2026).

Claude chấm Top 20 trong đợt review quý (anh Sơn chốt 22/11). Mỗi mã một phiếu: state/v4/cham/<MÃ>.json
  {
    "ma", "ky": "2026Q4", "nguoi_cham", "ngay",
    "loai_co_hoi": phuc_hoi_chu_ky | bi_ha_dinh_gia | tai_cau_truc | tang_truong_gia_hop_ly | mo_khoa_tai_san |
                   tich_luy_dai_han | tinh_huong_dac_biet | khong_co_co_hoi,
    "luan_diem": "một câu: thị trường đang sai ở đâu",
    "chuoi_nhan_qua": [{"buoc": "sự kiện|hoạt động|chỉ tiêu tài chính|giá trị|kỳ vọng thị trường", "noi_dung", "bang_chung": [..]}],
    "da_vao_gia": "phần nào đã vào giá, vì sao",
    "sai_khi": ["điều kiện làm luận điểm sai", ...],
    "bon_dieu_kien": {"1": "nhận định + bằng chứng", "2": .., "3": .., "4": ..},      # cho mã bị hạ định giá / phục hồi
    "can_the_catalyst": bool, "the_catalyst": {"chi_truoc", "hoa_von", "dieu_kien_can", "dieu_kien_du", "tien_ve", "moc_quy"},
    "giai_thich_chu_ky": "bắt buộc nếu máy cờ ĐỈNH CHU KỲ mà vẫn chấm catalyst > 15",
    "dinh_gia_rieng": {"phuong_phap", "gia_dinh", "bear", "base", "bull"}            # bắt buộc nếu chấm định giá > 10 khi định giá máy base ≤ 0
    "diem": {"catalyst": {"d": 0-30, "ly_do", "bang_chung": [..]}, "bang_chung": {...0-25}, "dinh_gia": {...0-20},
             "chat_luong": {...0-15}, "thoi_diem": {...0-10}},
    "pitch": {"why","now","mis","chg","bad","miss","alt"}                           # 7 câu — bắt buộc để vào Pitch 8
  }
Anh Sơn 22/11 (đợt 1 "hơi lỏng"): điểm thời điểm ≤ thế nền máy đo (sang.the_nen.tran); mã ĐÔNG NGƯỜI catalyst ≤ 12.
Máy KHÔNG tự cho điểm. Máy chỉ HẠ điểm khi điểm không khớp bằng chứng (ghi rõ vì sao) — `kiem()`.
"""
from __future__ import annotations

from . import luu as IO

THANG = dict(catalyst=30, bang_chung=25, dinh_gia=20, chat_luong=15, thoi_diem=10)
PHIEN_BAN = 'thang-30-25-20-15-10/claude-cham/the-nen/2026-11-22'
CATALYST_DONG = 12
LOAI = ('phuc_hoi_chu_ky', 'bi_ha_dinh_gia', 'tai_cau_truc', 'tang_truong_gia_hop_ly', 'mo_khoa_tai_san', 'tich_luy_dai_han',
        'tinh_huong_dac_biet', 'khong_co_co_hoi')
TRAN_BANG_CHUNG = dict(VERIFIED=25, PARTIAL=14, STALE=6, CONFLICT=0, MISSING=0)   # anh Sơn 22/11: siết — chưa đọc thuyết minh thì chưa quá nửa
CAU_PITCH = ('why', 'now', 'mis', 'chg', 'bad', 'miss', 'alt')


def doc(ma: str) -> dict | None:
    return IO.rj(IO.STATE / 'cham' / f'{ma}.json')


def tat_ca() -> dict[str, dict]:
    d = IO.STATE / 'cham'
    return {p.stem: IO.rj(p) for p in sorted(d.glob('*.json'))} if d.exists() else {}


def kiem(ph: dict, sang: dict, tt: dict, dg: dict, ky_nay: str, pt: dict | None = None) -> dict:
    """→ {diem, thanh_phan (sau khi hạ), ha: [lý do hạ], du_pitch, cu: phiếu kỳ cũ?}."""
    ha, tp = [], {}
    dm = ph.get('diem') or {}
    for k, tran in THANG.items():
        x = dm.get(k) or {}
        d = x.get('d')
        if not isinstance(d, (int, float)):
            tp[k] = 0.0
            ha.append(f'{k}: chưa chấm')
            continue
        d = max(0.0, min(float(d), tran))
        if not (x.get('ly_do') or '').strip() or not x.get('bang_chung'):
            ha.append(f'{k}: thiếu lý do hoặc bằng chứng → 0')
            d = 0.0
        tp[k] = d
    # catalyst phải có chuỗi nhân quả có bằng chứng
    chuoi = [b for b in ph.get('chuoi_nhan_qua') or [] if (b.get('noi_dung') or '').strip()]
    co_bc = [b for b in chuoi if b.get('bang_chung')]
    if tp['catalyst'] > 10 and (len(chuoi) < 3 or len(co_bc) < len(chuoi)):
        ha.append(f'catalyst {tp["catalyst"]:.0f} > 10 nhưng chuỗi nhân quả {len(chuoi)} bước, {len(co_bc)} bước có bằng chứng (cần ≥ 3, đủ cả) → 10')
        tp['catalyst'] = 10.0
    if ph.get('can_the_catalyst'):
        th = ph.get('the_catalyst') or {}
        thieu = [k for k in ('chi_truoc', 'hoa_von', 'dieu_kien_can', 'dieu_kien_du', 'tien_ve') if not th.get(k)]
        if thieu and tp['catalyst'] > 10:
            ha.append('catalyst cần chi tiền trước nhưng thẻ catalyst thiếu ' + ', '.join(thieu) + ' → 10')
            tp['catalyst'] = 10.0
    if (sang.get('chu_ky') or {}).get('vi_tri') == 'dinh' and tp['catalyst'] > 15 and not (ph.get('giai_thich_chu_ky') or '').strip():
        ha.append('máy cờ ĐỈNH CHU KỲ lợi nhuận, catalyst > 15 mà không giải thích vì sao không phải bẫy đỉnh → 15')
        tp['catalyst'] = 15.0
    # anh Sơn 22/11: đông người → khó có chuyện thị trường định giá sai, khó chạy
    if ((sang.get('the_nen') or {}).get('do_dong') or {}).get('muc') == 'dong' and tp['catalyst'] > CATALYST_DONG:
        ha.append(f"mã ĐÔNG NGƯỜI (nhiều người để ý) → catalyst {tp['catalyst']:.0f} chặn {CATALYST_DONG}")
        tp['catalyst'] = float(CATALYST_DONG)
    tn = (sang.get('the_nen') or {}).get('tran')
    if isinstance(tn, (int, float)) and tp['thoi_diem'] > tn:
        ha.append(f"thời điểm {tp['thoi_diem']:.0f} vượt thế nền máy đo {tn} ({'; '.join((sang.get('the_nen') or {}).get('ly_do') or [])}) → {tn}")
        tp['thoi_diem'] = float(tn)
    # bằng chứng không vượt trạng thái dữ liệu
    tran = TRAN_BANG_CHUNG.get((tt or {}).get('bang_chung'), 0)
    if (tt or {}).get('bang_chung') == 'PARTIAL' and (tt or {}).get('doi_chieu') == 0:
        tran = 10
    if tp['bang_chung'] > tran:
        ha.append(f"bằng chứng {tp['bang_chung']:.0f} vượt trần {tran} của trạng thái dữ liệu {(tt or {}).get('bang_chung')} → {tran}")
        tp['bang_chung'] = float(tran)
    # định giá: lệch hẳn định giá máy thì phải có định giá riêng
    base = (((dg or {}).get('kich_ban') or {}).get('base') or {}).get('so_voi_gia')
    if tp['dinh_gia'] > 10 and (base is None or base <= 0) and not (ph.get('dinh_gia_rieng') or {}).get('gia_dinh'):
        ha.append('định giá > 10 trong khi định giá máy base ≤ 0 và không có định giá riêng có giả định → 10')
        tp['dinh_gia'] = 10.0
    # 11/12/2026 đối chiếu trang Phân tích (SPEC 10/12): báo cáo cùng mã TIÊU CỰC (giá cao hơn giá trị cơ sở > 5%) mà phiếu
    # chấm định giá > 10 thì phải có định giá riêng giải thích vì sao lệch báo cáo; không có → 10
    if (pt or {}).get('nhan') == 'TIEU_CUC' and tp['dinh_gia'] > 10 and not (ph.get('dinh_gia_rieng') or {}).get('gia_dinh'):
        ha.append(f"định giá > 10 trong khi báo cáo Phân tích TIÊU CỰC ({pt.get('tiem_nang') or 0:+.0%}) và phiếu không có định giá riêng → 10")
        tp['dinh_gia'] = 10.0
    if ph.get('loai_co_hoi') not in LOAI:
        ha.append(f"loại cơ hội '{ph.get('loai_co_hoi')}' không hợp lệ")
    if ph.get('loai_co_hoi') == 'khong_co_co_hoi':
        tp = {k: 0.0 for k in tp}
    if not ph.get('sai_khi'):
        ha.append('không ghi điều kiện làm luận điểm sai → chất lượng/rủi ro tối đa 5')
        tp['chat_luong'] = min(tp['chat_luong'], 5.0)
    pitch = ph.get('pitch') or {}
    du_pitch = all((pitch.get(c) or '').strip() for c in CAU_PITCH)
    cu = ph.get('ky') != ky_nay
    return dict(diem=round(sum(tp.values()), 1), thanh_phan=tp, ha=ha, du_pitch=du_pitch, cu=cu, ky=ph.get('ky'),
                loai_co_hoi=ph.get('loai_co_hoi'), luan_diem=ph.get('luan_diem'), nguoi_cham=ph.get('nguoi_cham'), ngay=ph.get('ngay'))
