# -*- coding: utf-8 -*-
"""DỮ LIỆU CHO TRANG "HỆ THỐNG CÓ HỢP VỚI BẠN?" (02/01/2027, anh Sơn).

Khách vào ở một phiên bất kỳ thì chỉ nhận được các lệnh phát sinh SAU ngày họ vào, không có phần lãi của mã hệ thống
đang giữ sẵn. Muốn tính đúng thì cần từng lệnh: mua phiên nào, bao nhiêu % tài khoản, giá trị đi ra sao tới lúc bán.
File này chỉ gói lại kết quả backtest đã có; KHÔNG tính tín hiệu, không đổi luật, không vào prod_config_hash.
Phần chạy lại cho từng ngày vào nằm ở site/p31.js (htChay); tests/test_hanh_trinh.py đối chiếu với đường vốn.
"""
TU = '2023-01-01'


def khoi(trades, curve, gia, tu=TU):
    """trades, curve = out['prod'][...]; gia(ma, i) -> giá điều chỉnh phiên i (i = vị trí trong curve) hoặc None.
    Trả dict(tu, lenh=[[i_mua, i_ban, w, gần_trần, ma, [giá trị so với vốn bỏ ra từng phiên]]])."""
    ix = {c[0]: i for i, c in enumerate(curve)}
    nav0 = 1e9 / curve[0][1]
    ra = []
    for t in trades:
        if t['entry'] < tu or not t.get('exit'):
            continue
        a, b = ix.get(t['entry']), ix.get(t['exit'])
        if a is None or b is None or b <= a:
            continue
        von = t['pnl_vnd'] / (t['pnl_pct'] / 100) if t['pnl_pct'] else t['sh'] * t['entry_px']
        p0 = gia(t['sym'], a)
        v, cuoi = [], 1.0
        for i in range(a, b + 1):
            p = gia(t['sym'], i)
            if p and p0 and p == p and p0 == p0:
                cuoi = float(p) / float(p0)
            v.append(round(cuoi, 4))
        v[-1] = round(1 + t['pnl_pct'] / 100, 4)          # phiên bán: đúng lãi/lỗ của bộ máy, đã trừ phí
        ra.append([a, b, round(von / (curve[a][1] * nav0), 4), int(((t.get('f') or {}).get('ngay') or 0) >= 6.6), t['sym'], v])
    return dict(tu=tu, lenh=ra)
