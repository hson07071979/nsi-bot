# -*- coding: utf-8 -*-
"""SỔ GIẢ LẬP V4 (22/11/2026 — anh Sơn chọn "đóng sổ cũ, mở sổ V4"; sổ V3 lưu trữ chỉ đọc ở state/luu_tru_v3/).

Luật giải ngân giữ nguyên những gì anh Sơn đã chốt 15/10 · 22/10 · 24/10 · 28/10/2026, chỉ đổi CỔNG MUA:
  Vốn 1 tỷ · phí mua 0,15% · phí bán 0,25% (gồm thuế) · tiền mặt không lãi · lô 100 · giá khớp = đóng cửa của phiên
  ĐẦU TIÊN SAU ngày quyết định (không mua bằng giá đã biết lúc quyết).
  MUA  — CHỈ mã đầu tư READY (Tầm soát CONFIRMED còn hiệu lực + bằng chứng không MISSING/CONFLICT/STALE).
         Tỷ trọng mục tiêu theo điểm phiếu chấm của Claude (thang 30/25/20/15/10): ≥ 70 → 12% NAV; 60–69 → 8% NAV;
         < 60 → 0 (READY mà điểm thấp = mâu thuẫn, ghi cờ, không mua). Vào đủ tỷ trọng một lần (luật 28/10).
         Trần: mỗi mã ≤ 15% NAV, mỗi ngành ≤ 30%, tổng ≤ 90% (chừa 10% tiền mặt); tối đa 10 mã có tiền.
  BÁN  — đóng cửa < giá vốn bình quân −15% → bán hết;
         Tầm soát chuyển REJECTED → bán hết ở phiên kế tiếp;
         rơi khỏi READY mà không bị bác bỏ (hết hạn review, xuống CONDITIONAL…) → GIỮ, ngừng mua thêm (luật 28/10).
  CỜ   — đóng cửa ≤ giá vốn −10% → "xem lại luận điểm", không bán.
  Đã đóng một mã thì không tự mở lại trong cùng quý (mở lại cần Tầm soát lập mới sau ngày đóng).
Sổ chỉ ghi tiếp — phiên đã xử lý không chạy lại. Đổi LUAT thì luat_hash đổi → sổ mở mới (sổ cũ chuyển vào lich_su_so).
"""
from __future__ import annotations

import hashlib
import json

from . import luu as IO

VON = 1_000_000_000
PHI_MUA, PHI_BAN, LO = 0.0015, 0.0025, 100
LUAT = dict(cong='READY (Tầm soát CONFIRMED)', ty_trong=dict(d70=12.0, d60=8.0), cat=-0.15, co_lo=-0.10,
            tran_ma=0.15, tran_nganh=0.30, tran_tong=0.90, toi_da_ma=10, vao_mot_lan=True)
LUAT_HASH = hashlib.sha1(json.dumps(LUAT, sort_keys=True).encode()).hexdigest()[:10]
FILE = 'so_gia_lap_v4.json'


def so_moi(ngay: str) -> dict:
    return dict(phien_ban='V4', luat=LUAT, luat_hash=LUAT_HASH, von=VON, tien=float(VON), mo_ngay=ngay, da_xu_ly=None,
                vi_the={}, lenh=[], nav=[], co=[], da_dong=[],
                ghi_chu='Sổ giả lập V4: không phải lệnh thật. Chỉ mua mã READY (Tầm soát CONFIRMED).')


def ty_trong(diem: float | None) -> float:
    d = diem or 0
    return LUAT['ty_trong']['d70'] if d >= 70 else (LUAT['ty_trong']['d60'] if d >= 60 else 0.0)


def chuoi_gia(D: dict) -> dict[str, dict[str, float]]:
    """Giá đóng cửa từng phiên (nến trang) + VN-Index (regime)."""
    out: dict[str, dict[str, float]] = {}
    for s, c in (D.get('candles') or {}).items():
        for b in (c or {}).get('bars') or []:
            if len(b) >= 5 and isinstance(b[4], (int, float)):
                out.setdefault(s, {})[b[0]] = float(b[4])
    for r in D.get('regime') or []:
        if r.get('date') and isinstance(r.get('vni'), (int, float)):
            out.setdefault('VNINDEX', {})[r['date']] = float(r['vni'])
    return out


def _gia(P, s, d):
    x = P.get(s) or {}
    if d in x:
        return x[d]
    k = [t for t in x if t <= d]
    return x[max(k)] if k else None


def _nav(so, P, d):
    return so['tien'] + sum(p['cp'] * (_gia(P, s, d) or 0) * 1000 for s, p in so['vi_the'].items())


def _con_cho(so, P, d, s, nav, nganh):
    gt = {k: p['cp'] * (_gia(P, k, d) or 0) * 1000 for k, p in so['vi_the'].items()}
    ng = nganh.get(s) or ''
    cn = sum(v for k, v in gt.items() if ng and nganh.get(k) == ng)
    return max(0.0, min(nav * LUAT['tran_ma'] - gt.get(s, 0.0), nav * LUAT['tran_nganh'] - cn if ng else float('inf'),
                        nav * LUAT['tran_tong'] - sum(gt.values())))


def _mua(so, s, d, px, tien, ly):
    cp = int(min(tien, so['tien']) / (px * 1000 * (1 + PHI_MUA)) // LO * LO)
    if cp <= 0:
        return False
    t = cp * px * 1000
    phi = t * PHI_MUA
    so['tien'] -= t + phi
    p = so['vi_the'][s]
    p['cp'] += cp
    p['von'] += t + phi
    p['da_mua_tien'] += t
    so['lenh'].append(dict(ngay=d, ma=s, loai='MUA', cp=cp, gia=px, tien=round(t), phi=round(phi), ly_do=ly))
    return True


def _ban(so, s, d, px, ly):
    p = so['vi_the'][s]
    t = p['cp'] * px * 1000
    phi = t * PHI_BAN
    so['tien'] += t - phi
    lai = t - phi - p['von']
    so['lenh'].append(dict(ngay=d, ma=s, loai='BÁN', cp=p['cp'], gia=px, tien=round(t), phi=round(phi), lai=round(lai),
                           lai_pct=round(lai / p['von'] * 100, 2) if p['von'] else None, ly_do=ly))
    so['da_dong'].append(dict(ma=s, mo=p['ngay_mo'], dong=d, ly_do=ly))
    del so['vi_the'][s]


def _co(so, s, d, loai, nd):
    if not any(c['ma'] == s and c['loai'] == loai and not c.get('xong') for c in so['co']):
        so['co'].append(dict(ngay=d, ma=s, loai=loai, noi_dung=nd))


def xu_ly(so: dict, P: dict, phien: list[str], ready: dict[str, dict], bac_bo: set[str], nganh: dict[str, str]) -> dict:
    """ready = {mã: {diem, ngay_qd}}; bac_bo = mã Tầm soát REJECTED. Xử lý các phiên mới sau so['da_xu_ly']."""
    for d in [x for x in phien if x >= so['mo_ngay'] and (not so['da_xu_ly'] or x > so['da_xu_ly'])]:
        nav0 = _nav(so, P, d)
        for s in list(so['vi_the']):
            p, px = so['vi_the'][s], _gia(P, s, d)
            if not px:
                continue
            if s in bac_bo:
                _ban(so, s, d, px, 'Tầm soát REJECTED — luận điểm bị bác bỏ')
                continue
            gv = p['von'] / (p['cp'] * 1000) if p['cp'] else None
            if gv and px <= gv * (1 + LUAT['cat']):
                _ban(so, s, d, px, f'đóng cửa {px} thấp hơn giá vốn {gv:.2f} quá 15%')
                continue
            if gv and px <= gv * (1 + LUAT['co_lo']):
                _co(so, s, d, 'lo_10', f'đóng cửa {px} thấp hơn giá vốn {gv:.2f} từ 10% — xem lại luận điểm')
        for s, r in sorted(ready.items()):
            px = _gia(P, s, d)
            if not px or (P.get(s) or {}).get(d) is None or d <= (r.get('ngay_qd') or ''):
                continue                                  # khớp ở phiên SAU ngày quyết định
            tt = ty_trong(r.get('diem'))
            if tt <= 0:
                continue
            if s not in so['vi_the']:
                dong = [x for x in so['da_dong'] if x['ma'] == s]
                if dong and (r.get('ngay_qd') or '') <= dong[-1]['dong']:
                    continue                              # đã đóng: chỉ mở lại khi Tầm soát lập mới sau ngày đóng
                if len(so['vi_the']) >= LUAT['toi_da_ma']:
                    continue
                so['vi_the'][s] = dict(cp=0, von=0.0, ngay_mo=d, ty_trong_muc_tieu=tt, muc_tieu_tien=nav0 * tt / 100,
                                       da_mua_tien=0.0, diem=r.get('diem'))
            p = so['vi_the'][s]
            if p.get('da_vao'):
                continue                                  # vào một lần (luật 28/10): phần lẻ do làm tròn lô không mua bù
            con = p['muc_tieu_tien'] - p['da_mua_tien']
            tien = min(con, _con_cho(so, P, d, s, nav0, nganh))
            ly = f"READY, điểm {r.get('diem')} → {tt:.0f}% NAV, vào đủ một lần" + (' (chạm trần — mua phần còn chỗ)' if tien < con else '')
            if _mua(so, s, d, px, tien, ly):
                p['da_vao'] = True
            elif not p['cp']:
                del so['vi_the'][s]
        so['nav'].append(dict(ngay=d, nav=round(_nav(so, P, d)), tien=round(so['tien']), vni=_gia(P, 'VNINDEX', d)))
        so['da_xu_ly'] = d
    return so


def tong_ket(so: dict, P: dict) -> dict:
    nav = so.get('nav') or []
    vt = []
    n1 = nav[-1] if nav else None
    for s, p in so['vi_the'].items():
        px = _gia(P, s, n1['ngay']) if n1 else None
        gt = p['cp'] * px * 1000 if px else 0
        vt.append(dict(ma=s, cp=p['cp'], gia_von=round(p['von'] / (p['cp'] * 1000), 2) if p['cp'] else None, gia=px,
                       gia_tri=round(gt), ty_trong=round(gt / n1['nav'] * 100, 1) if n1 and n1['nav'] else None,
                       lai_pct=round((gt / p['von'] - 1) * 100, 2) if p['von'] else None, ngay_mo=p['ngay_mo'],
                       ty_trong_muc_tieu=p['ty_trong_muc_tieu'], diem=p.get('diem')))
    if not n1:
        return dict(co_du_lieu=False, mo_ngay=so.get('mo_ngay'), vi_the=[], so_lenh=0)
    dinh, dd = 0, 0.0
    for r in nav:
        dinh = max(dinh, r['nav'])
        dd = min(dd, r['nav'] / dinh - 1)
    return dict(co_du_lieu=True, mo_ngay=so['mo_ngay'], den=n1['ngay'], nav=n1['nav'], lai_pct=round((n1['nav'] / VON - 1) * 100, 2),
                sut_giam_lon_nhat=round(dd * 100, 2), tien_mat_pct=round(so['tien'] / n1['nav'] * 100, 1),
                da_giai_ngan_pct=round(sum(v['gia_tri'] for v in vt) / n1['nav'] * 100, 1),
                so_lenh=len(so['lenh']), vi_the=sorted(vt, key=lambda x: -x['gia_tri']),
                co_mo=[c for c in so['co'] if not c.get('xong')], da_dong=so['da_dong'][-20:])


def chay(D: dict, ma_tt: dict, cham: dict, nganh: dict[str, str], hom_nay: str) -> dict:
    """ma_tt = trạng thái 4 chiều từng mã (chiều dau_tu, tam_soat); cham = kết quả cham.kiem từng mã (điểm)."""
    so = IO.rj(IO.STATE / FILE)
    if not so or so.get('luat_hash') != LUAT_HASH:
        if so:
            ls = IO.rj(IO.STATE / 'lich_su_so_v4.json', []) or []
            ls.append(dict(dong_ngay=hom_nay, ly_do='đổi luật sổ V4', so=so))
            IO.wj(IO.STATE / 'lich_su_so_v4.json', ls)
        so = so_moi(hom_nay)
    P = chuoi_gia(D)
    phien = sorted(P.get('VNINDEX') or {})
    ready = {m: dict(diem=(cham.get(m) or {}).get('diem'), ngay_qd=((v.get('tam_soat_ngay') or '')[:10]))
             for m, v in ma_tt.items() if v.get('dau_tu') == 'READY'}
    bac_bo = {m for m, v in ma_tt.items() if v.get('dau_tu') == 'REJECTED'}
    so = xu_ly(so, P, phien, ready, bac_bo, nganh)
    IO.wj(IO.STATE / FILE, so)
    tk = tong_ket(so, P)
    tk['ready_khong_mua'] = [dict(ma=m, diem=r['diem'], ly_do='READY nhưng điểm phiếu < 60 → tỷ trọng 0')
                             for m, r in ready.items() if ty_trong(r['diem']) <= 0]
    tk['luat'] = LUAT
    tk['lenh_gan'] = so['lenh'][-30:]
    return tk
