# -*- coding: utf-8 -*-
"""Cả một sàn không có giao dịch: sàn nghỉ / không còn cổ phiếu thật, hay nguồn trả dòng rỗng? (24/12/2026)

24–25/12/2026 HNX ngừng giao dịch cả 299 mã để chuyển sang HOSE, từ 28/12 HNX không còn cổ phiếu niêm yết. verify_build tính
0 mã / 0 mã = 0% nên chặn đăng, và sẽ chặn mãi. Chỉ cho qua khi chứng minh được; không chứng minh được thì vẫn chặn."""
NGHI_DA_BIET = {('HNX', '2026-12-24'), ('HNX', '2026-12-25')}


def vndirect_kl(san, ngay):
    """Tổng khối lượng của sàn theo VNDIRECT; None nếu nguồn không trả lời hoặc chưa có phiên."""
    from nguon_dp import gia
    rows = gia.vndirect(ngay)
    if not rows or sum(1 for r in rows.values() if r.get('_khop')) < 100:      # cả thị trường phải có giao dịch thì phiên đó mới tin được
        return None
    return sum(r.get('Volume') or 0 for r in rows.values() if r.get('_san') == san)


def xet(san, ngay, so_ma, kl, hoi=vndirect_kl):
    """-> (cho đăng?, lý do)"""
    if so_ma == 0:
        return san != 'HOSE', 'không còn mã nào niêm yết trên sàn này'
    if san == 'HOSE':
        return False, 'HOSE không có mã thanh khoản: chắc chắn thiếu dữ liệu'
    if kl == 0 and (san, ngay) in NGHI_DA_BIET:
        return True, 'sàn nghỉ theo thông báo (chuyển sang HOSE)'
    try:
        v = hoi(san, ngay)
    except Exception as e:
        return False, f'không hỏi được nguồn thứ hai: {type(e).__name__}'
    if v is None:
        return False, 'nguồn thứ hai không trả lời'
    if v < 5e5:
        return True, f'VNDIRECT cũng ghi sàn gần như không giao dịch ({v:,.0f} cp)'
    return False, f'VNDIRECT ghi {v:,.0f} cp nhưng nguồn chính trống: nguồn chính thiếu dữ liệu'
