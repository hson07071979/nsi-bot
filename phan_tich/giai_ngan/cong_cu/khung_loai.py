"""Khung gọn cho mã LOẠI (tiềm năng thấp / lãi giảm): mọi nhận định do người viết điền tay.
Q(mã, lý_do_loại, ngành, mô_tả_ngành, ln26, ln27, cf_ln, gia_hl, up, điểm_chính, rủi_ro, xem_lại)"""
KM = ('Không mua', 'khuyến nghị hiện tại')
def Q(m, ly, nganh, mo_ta, ln26, ln27, cf, gia, up, diem, rui, xem):
    H = lambda t: t[:1].upper() + t[1:]
    cfv = str(cf).replace('.', ',')
    cf_t = ('tiền thu thật âm' if str(cf).startswith('-') and cf != '-' else f'tiền thu thật bằng ~{cfv} lần lãi') if cf not in (None, '-') else 'chưa đánh giá dòng tiền'
    g = gia.lstrip('~')
    md = (f"# Tầm soát {m} — tay 13/12/2026 · LOẠI ({ly})\n"
          f"LN 2026E {ln26}, 2027E {ln27}; CFO/LN 4 quý {cf}; giá hợp lý {gia} ({up}).\n"
          f"Điểm chính: {diem}\nRủi ro: {rui}\nXem lại khi: {xem}\n")
    ts = (
        (ln26, 'lãi 2026', 'Kết quả gần đây', f'Lãi 2026 dự kiến {ln26}; {cf_t}.'),
        (nganh, 'ngành', mo_ta.split(' — ')[0], mo_ta),
        (ln27, 'lãi 2027 dự kiến', 'Triển vọng năm sau', diem),
        (up, 'so với giá hợp lý', 'Giá đã phản ánh gần đủ' if not up.startswith('+') or float(up.strip('+%').replace(',', '.')) < 15 else 'Tiềm năng có nhưng không đủ bù rủi ro',
         f'Giá hợp lý ~{g} — tiềm năng {up}, không đủ biên an toàn (cần ≥15%).'),
        ('Rủi ro', 'cần theo dõi', H(rui.split(';')[0].strip()), H(rui) + '.'),
        KM + (H(ly), f'Xem lại khi {xem}.'),
    )
    return dict(ket=('LOẠI', 'Loại — ' + ly), md=md, ts=ts)
