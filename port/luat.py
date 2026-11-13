# -*- coding: utf-8 -*-
"""LUẬT GIẢI NGÂN HIỆN HÀNH của Lọc port — một nguồn duy nhất (anh Sơn chốt 14/11/2026: "Bộ 24–28/10").

Trước 14/11 mã có hai bộ luật mâu thuẫn (audit P0-R1):
  · Bộ 24–28/10 (sim.py + danh_sach.py): tối đa 10 mã, trần mã 15%, ngành 30%, tổng 90% NAV, không cổng VN-Index,
    không giới hạn nhịp mở, mã ĐỦ vào đủ tỷ trọng một lần.                                   → HIỆN HÀNH
  · Bộ R38/R40 15/10 (giai_ngan.py): 8 mã × 12,5%, chỉ mở mới khi VN-Index ≤ −10% so đỉnh, ≤ 2 mã / 20 phiên,
    3 đợt 1/3, cổng giá −25%.                                                                → KHÔNG HIỆU LỰC
File này KHÔNG chứa ngưỡng riêng: mọi con số đọc từ sim.py / danh_sach.py (nơi luật thật sự được thi hành) để không
thể lệch. Các trường `giai_ngan`, `luot`, `nhiet` trong gói (tính bằng giai_ngan.py) được gắn `hieu_luc=False`; không
trang nào hiển thị chúng. Phần quản trị rủi ro từng mã của giai_ngan.py (ngừng mua thêm −7%, bán −15%) không mâu thuẫn
với sim (cờ xem lại −10%, cắt −15%) và giữ nguyên.
tests/test_port_intel_v3.py::test_luat_hien_hanh_mot_nguon khoá sự nhất quán.
"""
from __future__ import annotations

import danh_sach as DS
import giai_ngan as G
import sim as SM

TEN = 'Bộ 24–28/10/2026 (sim.py + danh_sach.py)'


def hien_hanh() -> dict:
    L = SM.LUAT
    return dict(
        ten=TEN, chot='anh Sơn 14/11/2026', thi_hanh_boi=['port/danh_sach.py (ai được mua)', 'port/sim.py (mua bao nhiêu, trần, cắt lỗ)'],
        toi_da_ma=SM.TOI_DA_MA, ty_trong_pct=dict(L['ty_trong']), tran_ma_pct=round(L['tran_ma'] * 100, 1),
        tran_nganh_pct=round(L['tran_nganh'] * 100, 1), tran_tong_pct=round(L['tran_tong'] * 100, 1),
        vao_mot_lan=SM.VAO_MOT_LAN, vao_mot_lan_tu=SM.VAO_MOT_LAN_TU, cat_lo_pct=round(L['cat'] * 100, 1),
        co_xem_lai_pct=round(L['co_lo'] * 100, 1), cong_vn_index=None, nhip_mo_ma_moi=None,
        dieu_kien_vao=dict(diem_70_30_toi_thieu=DS.DIEM_TOI_THIEU, nen_can_bang=DS.NEN_CAN_BANG, bon_dieu_kien='a b c d (danh_sach.bon_dieu_kien)',
                           loc_cung='pool.py: cách đỉnh 250 phiên ≥ 15% và biên độ 30 phiên ≤ 20%'),
        khong_hieu_luc=dict(ten='Bộ R38/R40 15/10/2026 (giai_ngan.py — lớp danh mục)',
                            noi_dung=dict(toi_da_ma=G.K_TOI_DA, tran_ma_pct=G.TRAN_MA, mo_moi_khi_vni=G.MO_MOI_VNI,
                                          nhip=f'{G.NHIP_MO} mã / {G.NHIP_PHIEN} phiên', cong_gia=G.CONG_GIA),
                            ghi_chu='vẫn được tính trong gói để đối chiếu; gắn hieu_luc=False; không trang nào hiển thị'))


def kiem_khop() -> list[str]:
    """Các chỗ thi hành luật phải khớp nhau. Trả danh sách lệch (rỗng = khớp)."""
    lech = []
    if SM.TOI_DA_MA != DS.TOI_DA_MA:
        lech.append(f'tối đa mã: sim {SM.TOI_DA_MA} ≠ danh_sach {DS.TOI_DA_MA}')
    if (SM.DU, SM.CHO) != (DS.DU, DS.CHO):
        lech.append('nhãn kết luận ĐỦ/CHỜ khác nhau giữa sim và danh_sach')
    tt = SM.LUAT['ty_trong']
    if max(tt.values()) > SM.LUAT['tran_ma'] * 100:
        lech.append('tỷ trọng mục tiêu vượt trần mã')
    if SM.TOI_DA_MA * min(tt['du_70'], tt['du_60']) > SM.LUAT['tran_tong'] * 100 + 1e-9 and SM.TOI_DA_MA * tt['du_60'] > 100:
        lech.append('10 mã × tỷ trọng thấp nhất vượt 100% NAV')
    return lech


def gan_nhan_khong_hieu_luc(bundle: dict) -> None:
    """Gắn nhãn các trường tính theo bộ R38/R40 trong gói — không đổi giá trị."""
    for x in bundle.get('luan_diem') or []:
        if isinstance(x.get('giai_ngan'), dict):
            x['giai_ngan']['hieu_luc'] = False
            x['giai_ngan']['luat'] = 'R38/R40 (không hiệu lực từ 14/11/2026 — xem luat_hien_hanh, danh_sach)'
    for k in ('luot', 'nhiet'):
        if isinstance(bundle.get(k), dict):
            bundle[k]['hieu_luc'] = False
