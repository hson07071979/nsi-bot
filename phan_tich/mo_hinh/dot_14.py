# -*- coding: utf-8 -*-
"""Đợt 14 (Claude, 11/12/2026): CTG, MBB, TCB, VCB chuyển từ bản viết tay sang nhóm tự động (anh Sơn duyệt).

Cùng logic với 14 ngân hàng tự động: Gordon g 6%, chi phí vốn hạ 1,5 điểm (cơ sở 15,5%), xấu/tốt = cơ sở ∓ 0,25.
Giữ giả định 2027 viết tay (Q4E, thu nhập lãi, phí, khác, chi phí, dự phòng) và giữ phần chữ của bản viết tay
— đọc từ viet_tay/<MÃ>.json (bản đóng băng 11/12). Phần số (định giá, khâu 5, bốn điều kiện, Q4) máy tự tính lại.
Bản viết tay cũ: viet_tay/<ma>.py — không chạy nữa."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

HERE = os.path.dirname(os.path.abspath(__file__))


def kb(x, c, t):
    k = ('g_nii', 'g_phi', 'khac', 'g_cp', 'dp')
    return {'xau': dict(zip(k, x)), 'co_so': dict(zip(k, c)), 'tot': dict(zip(k, t))}


MO_HINH = {
    'CTG': dict(q4=dict(nii=22300, phi=2500, toi=29300, cp=9500, dp=5000), tl=0.796, coe=(0.185, 0.17, 0.155), g=(0.05, 0.09, 0.12),
                kb_tay=kb((0.05, 0.05, 13000, 0.09, 34000), (0.09, 0.12, 15500, 0.08, 27000), (0.12, 0.15, 17500, 0.07, 23000))),
    'MBB': dict(q4=dict(nii=18500, phi=2000, toi=22500, cp=6700, dp=5000), tl=0.779, coe=(0.185, 0.17, 0.155), g=(0.07, 0.12, 0.15),
                kb_tay=kb((0.07, 0.05, 5000, 0.11, 26000), (0.12, 0.10, 6500, 0.10, 20000), (0.15, 0.15, 7500, 0.09, 17000))),
    'TCB': dict(q4=dict(nii=12000, phi=3800, toi=17000, cp=5800, dp=1000), tl=0.76, coe=(0.175, 0.16, 0.145), g=(0.06, 0.12, 0.16),
                kb_tay=kb((0.06, 0.08, 3500, 0.11, 9000), (0.12, 0.15, 4200, 0.10, 4500), (0.16, 0.20, 4800, 0.09, 3500))),
    'VCB': dict(q4=dict(nii=21000, phi=950, toi=26000, cp=9000, dp=2500), tl=0.817, coe=(0.16, 0.145, 0.13), g=(0.06, 0.10, 0.13),
                kb_tay=kb((0.06, 0.03, 12000, 0.09, 14000), (0.10, 0.05, 15000, 0.08, 8000), (0.13, 0.08, 17000, 0.07, 6000))),
}


def spec(ma):
    R = json.load(open(os.path.join(HERE, 'viet_tay', f'{ma}.json'), encoding='utf-8'))
    ld = R['luan_diem']
    ld0 = ld[0] if ld and ld[0]['nhan'].startswith('P/B hiện tại') else None
    ld_rieng = [x for x in ld[1 if ld0 else 0:] if not str(x.get('nguon', '')).startswith('mô hình')]
    cat = [c for c in R['catalyst'] if not c['tieu_de'].startswith('KQKD Q4/2026')]
    L = R['lop_nsi']; K5 = L['khau5']
    sp = dict(ma=ma, ten=R['ten'], nganh=R['nganh'], loai='nh', tieu_de=R['tieu_de'],
              ld0=ld0, ld=[(x['so'], x['nhan'], x['tieu_de'], x['noi_dung'], x.get('nguon', '')) for x in ld_rieng],
              cat=[(c['thoi_diem'], c['loai'], c['tieu_de'], c['noi_dung'], c.get('theo_doi', ''), c.get('muc')) for c in cat],
              bay=L['bay_dinh'], sai=L['sai_khi'],
              k5=dict(nguoi_ban=K5['nguoi_ban'], tin_xau_ke_tiep=K5['tin_xau_ke_tiep']),
              nguon=[(n['ten'], n['url']) for n in R['trang2']['nguon'] if 'kho facts NSI' not in n['ten']],
              ctck=R['dinh_gia'].get('ctck'), tt=R.get('thong_tin'))
    sp.update(MO_HINH[ma])
    return sp


SPECS = [spec(m) for m in ('CTG', 'MBB', 'TCB', 'VCB')]

if __name__ == '__main__':
    chay(SPECS)
