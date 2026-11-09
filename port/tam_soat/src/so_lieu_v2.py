# -*- coding: utf-8 -*-
"""Toan bo so lieu + gia dinh cho tam soat HAG, KDH (ban 2, 08/11/2026).
Don vi: ty dong, tru khi ghi khac. Moi gia dinh co nguon di kem."""

GIA_NGAY = '06/11/2026'

# ============================================================ HAG
HAG = dict(
    ma='HAG', ten='CTCP Hoàng Anh Gia Lai (HAGL)', gia=13600, so_cp=1267.399283,  # triệu cp
    vcsh_me=17590.7 - 1646.5,  # VCSH 30/09/2026 trừ lợi ích cổ đông không kiểm soát
    vay=5472.8 + 3250.7, tien=87.3, tien_gui=400.0,
    # Thuyết minh 5 BCTC Q3/2026 (đầu tư nắm giữ đến ngày đáo hạn): bản 2.3 gộp nhầm cả 1.572,2 tỷ là tiền gửi.
    cho_vay=1055.9, lai_cho_vay=116.3,          # cho vay ngắn hạn (Souk Houng Heang Savannakhet 431,4; TACN Đông Gia Lai 178,9; khác 445,6) + lãi phải thu
    hop_tac=1251.5 + 29.5,                       # hợp đồng hợp tác kinh doanh dài hạn (Stung Treng 670; Savannakhet 316; Cà phê Champa 250; khác) + lãi
    hgi_ipo=1139.0,                              # TM 4.2: tiền nhận từ HGI chào bán cổ phiếu, tài khoản phong tỏa, giải tỏa 07/10/2026 (đồng thời là khoản phải trả 1.139 ở TM 24)
)

# Doanh thu, giá vốn theo mảng (tỷ). Nguồn: 2021–2025 sheet 'PT theo nganh' của file mẫu (lấy từ thuyết minh BCTC năm);
# Q1/26 sheet mẫu (BCTC Q1 công bố lần đầu); 6T/26 = 9T/26 − Q3/26 (BCTC Q3/26 thuyết minh 27–28, cùng cách ghi với bản soát xét 6T);
# Q3/26, 9T/26, 9T/25 = BCTC hợp nhất Q3/2026, thuyết minh 27–28.
HAG_COT = ['2021', '2022', '2023', '2024', '2025', 'Q1/26*', '6T/26', 'Q3/26', '9T/26', '9T/25']
HAG_MANG = {
    'Trái cây (chuối, sầu riêng, dâu tằm…)': dict(
        dt=[1003.6, 2155.7, 2975.2, 4138.8, 5712.7, 1314.7, 2693.2, 1460.3, 4153.5, 4408.4],
        gv=[696.0, 1512.3, 1847.7, 2091.8, 2927.1, 684.6, 1410.7, 661.1, 2071.8, 2236.1]),
    'Hàng hóa (vật tư, phân bón…)': dict(
        dt=[None, None, None, None, None, None, 133.9, 401.0, 534.9, 1005.4],
        gv=[None, None, None, None, None, None, 128.1, 334.1, 462.2, 904.1]),
    'Dịch vụ': dict(
        dt=[None, None, None, None, None, None, 22.6, 12.2, 34.8, 15.1],
        gv=[None, None, None, None, None, None, 42.7, 17.9, 60.6, 50.5]),
    'Hàng hóa + dịch vụ (gộp, như BCTC năm)': dict(
        dt=[536.2, 1257.9, 1458.9, 638.1, 1510.4, 453.7, 156.5, 413.2, 569.7, 1020.5],
        gv=[529.8, 1154.8, 1354.1, 594.5, 1427.9, 449.1, 170.8, 352.0, 522.8, 954.6]),
    'Heo (vật nuôi)': dict(
        dt=[557.6, 1697.2, 1963.8, 1003.8, 209.2, 15.6, 189.3, 35.4, 224.8, 173.6],
        gv=[364.7, 1270.3, 1899.2, 917.6, 371.0, 24.6, 180.1, 24.8, 204.9, 198.3]),
    'Khác (cao su, bò)': dict(
        dt=[0, 0, 44.5, 2.3, 0, 0, 0, 0, 0, 0],
        gv=[0, 0, 47.9, 7.2, 0.8, 0, 0, 0, 0, 0]),
}
HAG_TONG_KEYS = ['Trái cây (chuối, sầu riêng, dâu tằm…)', 'Hàng hóa + dịch vụ (gộp, như BCTC năm)', 'Heo (vật nuôi)', 'Khác (cao su, bò)']

# Trái cây theo quý (tỷ): Q1/25 file mẫu; Q2/25 = 9T/25 − Q1 − Q3; Q3/25 thuyết minh BCTC Q3/26 (cột so sánh);
# Q4/25 = năm 2025 − 9T/25; Q1/26 file mẫu; Q2/26 = 6T/26 − Q1/26; Q3/26 BCTC.
HAG_TRAI_CAY_QUY = [
    ('Q1/25', 989.9, 438.7), ('Q2/25', 1999.3, 1032.7), ('Q3/25', 1419.2, 764.7), ('Q4/25', 1304.3, 691.0),
    ('Q1/26', 1314.7, 684.6), ('Q2/26', 1378.5, 726.1), ('Q3/26', 1460.3, 661.1),
]

# Lợi nhuận mẹ theo quý: báo cáo vs. sau khi loại khoản một lần (A08).
# Khoản loại: DATC miễn lãi trái phiếu 1.534,5 tỷ trước thuế (Q1 ghi ~750,5 vào chi phí tài chính; Q2 đảo lại và ghi
# cả 1.534,5 vào thu nhập khác → ảnh hưởng ròng Q2 ~784,0); lãi thanh lý phần vốn còn lại ở HNG ~46,4 tỷ Q1/26 (OCBS cập nhật Q1/2026).
# Giả định cơ sở: hai khoản không chịu thuế và thuộc 100% cổ đông mẹ (trái phiếu do công ty mẹ phát hành). Cận trên: nếu
# toàn bộ thuế 6T (85,9 tỷ) gắn với khoản miễn lãi thì lãi sau loại cao hơn 85,9 tỷ. Chưa xác minh bằng thuyết minh thuế.
HAG_LN_QUY = [  # (quý, LN mẹ báo cáo, sau khi loại khoản một lần, ghi chú)
    ('Q1/25', 340.7, 340.7, ''), ('Q2/25', 492.9, 492.9, ''), ('Q3/25', 416.0, 416.0, ''),
    ('Q4/25', 873.2, None, '~1.056 miễn lãi + −369 lỗ thanh lý vườn: chưa tách đủ'),
    ('Q1/26', 1125.5635, 1125.5635 - 750.5 - 46.4, 'miễn lãi 750,5 + lãi thanh lý HNG 46,4'),
    ('Q2/26', 900.1796, 900.1796 - 784.005, 'miễn lãi ròng 784,0'),
    ('Q3/26', 405.796, 405.796, ''),
]
HAG_LN_9T_SAU_LOAI = sum(x[2] for x in HAG_LN_QUY[4:])  # 850,7
HAG_LN_9T_CAN_TREN = HAG_LN_9T_SAU_LOAI + 85.9

# ---- Gia dinh uoc tinh Q4/2026 (ba kich ban: thap, co so, cao)
HAG_GD_Q4 = [
    # (mã, tên, đơn vị, thấp, cơ sở, cao, nguồn/lý do)
    ('ch_sl', 'Chuối: sản lượng bán trong quý', 'tấn', 100000, 108000, 112000,
     'Q1/26 bán 108.557 tấn (OCBS, báo cáo cập nhật Q1/2026). Diện tích ~7.000 ha không đổi.'),
    ('ch_gia', 'Chuối: giá bán bình quân', 'triệu đ/tấn', 10.5, 11.5, 12.0,
     'Q1/26: 11,66 triệu/tấn (OCBS). Lấy thấp hơn chút vì quý 4 thường là mùa giá yếu ở Trung Quốc.'),
    ('ch_bien', 'Chuối: biên lợi nhuận gộp', '%', 44, 47, 50,
     'Q1/26: giá vốn 6,17 triệu/tấn → biên ~47% (OCBS). Biên trái cây 2025: 48,8%.'),
    ('sr_ha', 'Sầu riêng Lào trái vụ: diện tích cho trái', 'ha', 1200, 1200, 1400,
     '1.700 ha ở Lào, ~1.200 ha thu hoạch trái vụ tháng 10–11 (fireant 07/2025, Tạp chí Công Thương). 80% diện tích cho trái từ 2026.'),
    ('sr_ns', 'Sầu riêng: năng suất', 'tấn/ha', 2.5, 4.0, 6.0,
     '2025 cả công ty thu 3.975 tấn (OCBS). Báo chí nêu 600 ha cho trái 2025 và 1.200 ha Lào trái vụ — chưa rõ diện tích thật cho trái. Cơ sở: 1.200 ha × 4 tấn = 4.800 tấn (+20% so cả năm 2025). Vườn trưởng thành công ty kỳ vọng ~30 tấn/ha.'),
    ('sr_gia', 'Sầu riêng: giá bán', 'triệu đ/tấn', 70, 80, 90,
     '2025 bình quân 95,1 triệu/tấn (OCBS). Hạ ~15% thận trọng vì nguồn cung Đông Nam Á tăng.'),
    ('sr_bien', 'Sầu riêng: biên lợi nhuận gộp', '%', 50, 55, 60,
     '2025: ~50,8% (OCBS). Q3/26 biên trái cây 54,7% khi có sầu riêng Việt Nam.'),
    ('dau', 'Dâu tằm (lá + kén): doanh thu quý', 'tỷ', 40, 50, 60, 'Q1/26: lá dâu 44,8 tỷ + kén 1,8 tỷ (OCBS).'),
    ('dau_bien', 'Dâu tằm: biên gộp', '%', 65, 70, 75, 'Q1/26 lá dâu: giá vốn 2,57 triệu/tấn so giá bán 11,16 → biên ~77% (OCBS).'),
    ('hh', 'Hàng hóa: doanh thu quý', 'tỷ', 250, 300, 400, 'Q3/26: 401 tỷ; 9T/26: 535 tỷ (BCTC, ghi theo thuần từ bản soát xét).'),
    ('hh_bien', 'Hàng hóa: biên gộp', '%', 12, 15, 17, 'Q3/26: 16,7%; 9T/26: 13,6% (BCTC).'),
    ('dv', 'Dịch vụ: doanh thu quý', 'tỷ', 12, 12, 12, 'Q3/26: 12,2 tỷ (BCTC).'),
    ('dv_bien', 'Dịch vụ: biên gộp', '%', -50, -45, -40, 'Q3/26: −47% (giá vốn > doanh thu) (BCTC).'),
    ('heo', 'Heo: doanh thu quý', 'tỷ', 30, 35, 40, 'Q3/26: 35,4 tỷ (BCTC).'),
    ('heo_bien', 'Heo: biên gộp', '%', 20, 30, 30, 'Q3/26: 29,9% (BCTC).'),
    ('cp_bh', 'Chi phí bán hàng + quản lý', 'tỷ', 130, 120, 115, 'Q3/26: 109,8 tỷ; Q4/25: 171 tỷ (BCTC).'),
    ('lai_vay', 'Chi phí lãi vay', 'tỷ', 265, 255, 250, 'Q3/26: 248,3 tỷ; dư nợ vay 8.724 tỷ 30/09 (BCTC).'),
    ('tc_thu', 'Doanh thu tài chính', 'tỷ', 50, 55, 60, 'Q3/26: 55,3 tỷ (BCTC).'),
    ('khac', 'Lãi/lỗ khác', 'tỷ', -80, -40, -20, 'Q3/26: −78 tỷ; Q1/26: −18 tỷ (BCTC).'),
    ('thue', 'Thuế thu nhập', '% lợi nhuận trước thuế', 4, 4, 4, 'Q3/26: 3,6% (vườn ở Lào, Campuchia được ưu đãi) (BCTC).'),
    ('ts', 'Phần của cổ đông thiểu số', '% LNST', 13.7, 13.7, 13.7, 'Q3/26: LNST 470,3 → LN mẹ 405,8 = 13,7% (BCTC).'),
]

# ---- Gia dinh uoc tinh nam 2027
HAG_GD_27 = [
    ('ch_ha', 'Chuối: diện tích', 'ha', 7000, 7000, 7000, 'Tạp chí Công Thương: 7.000 ha VN + Lào.'),
    ('ch_ns', 'Chuối: năng suất', 'tấn/ha/năm', 58, 62, 64, 'Q1/26 108.557 tấn × 4 quý ÷ 7.000 ha ≈ 62 tấn/ha (OCBS).'),
    ('ch_gia', 'Chuối: giá bán', 'triệu đ/tấn', 10.5, 11.5, 12.0, 'Q1/26: 11,66 triệu/tấn (OCBS).'),
    ('ch_bien', 'Chuối: biên gộp', '%', 44, 47, 50, 'Q1/26 ~47% (OCBS).'),
    ('srvn_ha', 'Sầu riêng VN: diện tích', 'ha', 300, 300, 300, '300 ha ở Việt Nam (Tạp chí Công Thương).'),
    ('srvn_ns', 'Sầu riêng VN: năng suất', 'tấn/ha', 10, 12, 15, 'Vườn VN trồng sớm hơn; giả định 12 tấn/ha (doanh nghiệp kỳ vọng 30 tấn/ha khi trưởng thành).'),
    ('srvn_gia', 'Sầu riêng VN: giá (chính vụ)', 'triệu đ/tấn', 45, 55, 65, 'Giá chính vụ thấp hơn trái vụ; giá Ri6 xô từng 25–27 nghìn/kg (fireant 07/2025), hàng xuất khẩu cao hơn.'),
    ('srl_ha', 'Sầu riêng Lào: diện tích cho trái', 'ha', 1400, 1700, 1700, '1.700 ha ở Lào (Tạp chí Công Thương).'),
    ('srl_ns', 'Sầu riêng Lào: năng suất', 'tấn/ha', 4, 6, 9, 'Tăng dần theo tuổi cây; 2026 giả định 4 tấn/ha.'),
    ('srl_gia', 'Sầu riêng Lào: giá (trái vụ)', 'triệu đ/tấn', 70, 80, 90, '2025 bình quân 95,1 triệu/tấn (OCBS).'),
    ('sr_bien', 'Sầu riêng: biên gộp', '%', 50, 55, 60, '2025 ~50,8% (OCBS).'),
    ('cf_ha', 'Cà phê: diện tích cho vụ đầu', 'ha', 2000, 3000, 3000, 'Gần 3.000 ha sắp thu hoạch, vụ đầu từ 10/2027 (thông tin doanh nghiệp, báo chí 10/2026).'),
    ('cf_ns', 'Cà phê: năng suất vụ đầu', 'tấn nhân/ha', 0.6, 1.0, 1.5, 'Mục tiêu khi trưởng thành: Arabica 4,7, Robusta 7,4 tấn/ha. Vụ đầu thường chỉ 20–30%.'),
    ('cf_gia', 'Cà phê: giá bán', 'triệu đ/tấn', 100, 130, 160, 'Hợp đồng 1.000 tấn Arabica sang Trung Quốc giá 182.000 đ/kg (10/2026); Robusta thấp hơn.'),
    ('cf_ghi', 'Cà phê: phần vụ đầu ghi trong năm 2027', '%', 30, 50, 60, 'Vụ bắt đầu tháng 10/2027, kéo sang đầu 2028.'),
    ('cf_bien', 'Cà phê: biên gộp', '%', 25, 35, 45, 'Năm đầu chi phí khấu hao vườn cao; giả định.'),
    ('dau', 'Dâu tằm – tơ: doanh thu năm', 'tỷ', 200, 300, 400, 'Q1/26 ~47 tỷ/quý; +1.000 ha dâu và nhà máy tơ (280 + 1.000 tấn/năm) trong 2026.'),
    ('dau_bien', 'Dâu tằm – tơ: biên gộp', '%', 40, 50, 60, 'Lá dâu ~77%, tơ thấp hơn.'),
    ('hh', 'Hàng hóa + dịch vụ: doanh thu', 'tỷ', 1000, 1200, 1500, '9T/26: 570 tỷ (ghi thuần). Quý 3: 413 tỷ.'),
    ('hh_bien', 'Hàng hóa + dịch vụ: biên gộp', '%', 8, 11, 14, '9T/26: 8,2%; Q3/26: 14,8% (BCTC).'),
    ('heo', 'Heo: doanh thu', 'tỷ', 100, 150, 200, '9T/26: 225 tỷ (BCTC).'),
    ('heo_bien', 'Heo: biên gộp', '%', 5, 15, 25, '9T/26: 8,9%; Q3/26: 29,9% (BCTC).'),
    ('cp_bh', 'Chi phí bán hàng + quản lý', 'tỷ', 560, 520, 480, '9T/26: 375 tỷ → ~500 tỷ/năm; thêm cà phê.'),
    ('lai_vay', 'Chi phí lãi vay', 'tỷ', 1250, 1150, 1050, 'Quý 3 × 4 = 993 tỷ; dư nợ tăng để trồng 7.000 ha cà phê (~5.300 tỷ).'),
    ('tc_thu', 'Doanh thu tài chính', 'tỷ', 150, 200, 250, '9T/26 (bỏ miễn lãi) ~220 tỷ.'),
    ('khac', 'Lãi/lỗ khác', 'tỷ', -200, -100, -50, '2025: −472 tỷ (thanh lý vườn); 9T/26: −96 tỷ (bỏ miễn lãi).'),
    ('thue', 'Thuế', '%', 5, 5, 5, 'Q3/26: 3,6%.'),
    ('ts', 'Cổ đông thiểu số', '% LNST', 14, 14, 14, 'Q3/26: 13,7%.'),
]

# ============================================================ KDH
KDH = dict(
    ma='KDH', ten='CTCP Đầu tư và Kinh doanh Nhà Khang Điền', gia=15100, so_cp=1245.297704,
    vcsh_me=20145.0 - 1361.3, vay=1651.0 + 16125.5, tien=6199.1, dt_nh=284.7, ts_lk=1276.5,
    thieu_so=1361.3, htk=29912.7, htk_q3_25=23086.4,
)

# Dự án và quỹ đất. Nguồn ghi từng dòng.
KDH_DU_AN = [
    dict(ten='Gladia by the Waters – thấp tầng (Clarita + Emeria)', noi='Bình Trưng (Thủ Đức cũ)', ha='11,8 (cả dự án)',
         sp='226 căn (159 Clarita + 67 Emeria)', so_huu='48,95% (từ 23/06/2026; trước đó 50,95%)',
         tien_do='Đã có sổ hồng (25/01/2026). Bàn giao lũy kế 95 căn đến 30/09/2026; ~60% đã bán (đến Q2/26).',
         doanh_thu='Đang ghi từ Q3/2025. Q4/26: 15 căn; 2027: 30 căn.',
         loi_nhuan='~18 tỷ lãi/căn ở cấp dự án (sau thuế) → ~8,85 tỷ/căn phần KDH (Q3/26: 132,7 tỷ lãi liên doanh / 15 căn).',
         nguon='Vietcap IQ qua 24hmoney (Q3/26); HSC qua elibook (08/2026); nhadautu 27/01/2026; BSC 08/2025'),
    dict(ten='Gladia Heights – cao tầng', noi='Bình Trưng (Thủ Đức cũ)', ha='trong 11,8 ha',
         sp='616 căn hộ + 23 căn thương mại', so_huu='48,95%',
         tien_do='Giấy phép xây dựng 02/02/2026; xong phần móng (07/2026). Mở bán 01/08/2026 ~500 căn, >90% khách đặt mua, giá trị ~4.000 tỷ. Đợt 2 dự kiến Q4/2026.',
         doanh_thu='Bàn giao từ Q4/2027.',
         loi_nhuan='Doanh thu cả dự án ~6.000 tỷ, lợi nhuận ~2.000 tỷ (cấp dự án) → phần KDH ~980 tỷ, ghi 2027–2028. Giá rao bán 83–91 triệu/m².',
         nguon='CafeF 30/07 và 04/08/2026; tin rao batdongsan.com.vn, guland (giá/m²)'),
    dict(ten='Bình Trưng Đông (Bình Trưng mở rộng)', noi='Bình Trưng (Thủ Đức cũ)', ha='18,2',
         sp='~200 thấp tầng + 3.100–3.500 căn hộ', so_huu='100% (MBS 10/2025); có thể bán bớt vốn (ACBS)',
         tien_do='Đã giải phóng mặt bằng; đang hoàn thiện pháp lý. Dự kiến khởi công Q4/2026.',
         doanh_thu='Mở bán dự kiến Q1/2027, bàn giao từ Q4/2028.',
         loi_nhuan='MBS định giá theo giá sổ sách: 7.146 tỷ (gộp Bình Trưng – Bình Trưng Đông).',
         nguon='MBS 30/10/2025; BSC 08/2025; ACBS; báo chí (lịch mở bán)'),
    dict(ten='The Solina (dự án 11A)', noi='Bình Hưng, Bình Chánh', ha='16,6',
         sp='Giai đoạn 1: ~500 thấp tầng (cả dự án ~1.500 sản phẩm)', so_huu='100%',
         tien_do='Có giấy phép xây dựng và đã nộp tiền sử dụng đất giai đoạn 1 (13 ha).',
         doanh_thu='Mở bán dự kiến 2H/2027, bàn giao 2028.',
         loi_nhuan='MBS: giá trị hiện tại 3.090 tỷ.', nguon='BSC 08/2025; MBS 30/10/2025; elibook 08/2025'),
    dict(ten='KCN Lê Minh Xuân mở rộng', noi='Bình Chánh', ha='109,9 (102 ha đất cho thuê)',
         sp='Đất khu công nghiệp', so_huu='100%',
         tien_do='Giai đoạn 1 (89 ha) đã giao đất, có giấy phép xây dựng. Tiền sử dụng đất 2.689 tỷ.',
         doanh_thu='Cho thuê từ 2027, kéo dài 2027–2032.',
         loi_nhuan='MBS: giá trị hiện tại 1.982 tỷ.', nguon='BSC 08/2025; MBS 30/10/2025; Vietcap 11/2025'),
    dict(ten='Khu dân cư Tân Tạo', noi='Bình Tân', ha='330 (58,3 ha đất ở thương phẩm)',
         sp='Nhà ở', so_huu='100%',
         tien_do='Có chủ trương đầu tư, quy hoạch 1/500; giải phóng mặt bằng ~90%.',
         doanh_thu='Khởi công 2027, bàn giao 2028–2033.',
         loi_nhuan='MBS: giá trị hiện tại 25.352 tỷ — chiếm ~50% tổng giá trị KDH.', nguon='BSC 08/2025; MBS 30/10/2025; Vietcap 11/2025'),
    dict(ten='Phong Phú 2 (MBS gọi Green Village)', noi='Bình Chánh', ha='132,9 (61 ha thương phẩm)',
         sp='Nhà ở', so_huu='100%', tien_do='Đã giải phóng mặt bằng; pháp lý đang làm.',
         doanh_thu='Chưa có lịch.', loi_nhuan='MBS: giá sổ sách 4.661 tỷ.', nguon='BSC 08/2025; MBS 30/10/2025 (tên gọi cần đối chiếu)'),
    dict(ten='An Lập (khu nhà ở phường Cát Lái)', noi='Cát Lái (Thủ Đức cũ); BCTC xếp nhóm Bình Trưng Đông', ha='8,2', sp='Nhà ở', so_huu='99%',
         tien_do='Mua 02/03/2026 giá 2.552,8 tỷ; tại ngày mua: hàng tồn kho theo giá trị hợp lý 5.429,5 tỷ, kèm nợ OCB 2.100 tỷ và thuế hoãn lại 517,2 tỷ; lãi mua rẻ 285,2 tỷ. Có quy hoạch 1/500. Tồn kho 30/09/2026: 5.566,8 tỷ.',
         doanh_thu='Chưa có lịch.', loi_nhuan='Tính theo giá sổ sách 5.566,8 tỷ (đã gồm phần đánh giá lại); nợ và thuế hoãn lại trừ ở dòng chung.', nguon='BCTC Q3/26 thuyết minh 4.1, 10, 23'),
    dict(ten='Mả Lạng và Chợ Gà – Gạo (dự án BT, trung tâm TP.HCM)', noi='Quận 1 cũ', ha='~4,01',
         sp='Chỉnh trang đô thị (đổi đất lấy hạ tầng)', so_huu='Đang lập quy hoạch',
         tien_do='Được giao lập quy hoạch (05/2026). Hạn mức tín dụng VietinBank ~13.500 tỷ ký 22/10/2026.',
         doanh_thu='Chưa có lịch.', loi_nhuan='Chưa đưa vào định giá.', nguon='DSC Q1/2026; Vietcap IQ qua 24hmoney (11/2026)'),
]

# KDH: cầu nối từng khoản một lần (A07). Số trước thuế; thuế cả quý là trần thuế có thể gắn với khoản đó.
# (quý, doanh thu, LNTT, thuế cả quý, NCI, LN mẹ, khoản một lần trước thuế, mô tả, thuế tối thiểu gắn khoản, thuế tối đa gắn khoản)
KDH_CAU_NOI = [
    ('Q1/26', 281.4, 355.7, 28.6, 45.7, 281.4, 285.2, 'lãi mua rẻ An Lập (thu nhập kế toán, thường không chịu thuế)', 0.0, 0.0),
    ('Q2/26', 160.6, 802.1, 30.3, 20.2, 751.6, 896.3, 'ghi nhận lại 874,7 tỷ lãi cũ khi mất quyền kiểm soát Bình Trưng Mới + 21,6 tỷ lãi bán 2% vốn (TM 4.3); TM 31: không có thuế trong lãi lỗ gắn khoản này', 0.0, 0.0),
    ('Q3/26', 41.4, 189.0, 20.3, -6.9, 175.6, 129.4, 'bồi thường chấm dứt hợp đồng đất', 0.0, 20.3),
]
KDH_LN_QUY = [  # (quý, doanh thu, LN mẹ, sau loại (thấp), sau loại (cao), ghi chú)
    ('Q1/25', 709.9, 121.9, 121.9, 121.9, ''), ('Q2/25', 1049.3, 199.0, 199.0, 199.0, ''),
    ('Q3/25', 1098.2, 235.8, 235.8, 235.8, 'Gladia hợp nhất 51%'), ('Q4/25', 1793.6, 488.7, 488.7, 488.7, 'Gladia hợp nhất 51%'),
] + [(q, dt, me, me - mot + tmin, me - mot + tmax, mt) for q, dt, lntt, th, nci, me, mot, mt, tmin, tmax in KDH_CAU_NOI]
KDH_9T_SAU_LOAI = (sum(x[3] for x in KDH_LN_QUY[4:]), sum(x[4] for x in KDH_LN_QUY[4:]))

KDH_GD_Q4 = [
    ('gl_can', 'Gladia thấp tầng: số căn bàn giao', 'căn', 10, 15, 20, 'Vietcap IQ qua 24hmoney: dự kiến 15 căn Q4/26.'),
    ('gl_lai', 'Lãi phần KDH mỗi căn', 'tỷ/căn', 7.5, 8.85, 10.0, 'Q3/26: lãi liên doanh 132,7 tỷ / 15 căn = 8,85 tỷ (BCTC + 24hmoney).'),
    ('bds', 'Doanh thu BĐS tự làm (căn, lô lẻ)', 'tỷ', 20, 30, 60, 'Q3/26: ~25 tỷ (BCTC).'),
    ('bds_bien', 'Biên gộp BĐS tự làm', '%', 20, 30, 40, 'Giả định; Q3/26 biên chung 14,9%.'),
    ('dv', 'Dịch vụ + cho thuê', 'tỷ', 16, 17, 18, 'Q3/26: 12,9 + 3,5 tỷ (BCTC).'),
    ('dv_bien', 'Biên gộp dịch vụ', '%', 0, 0, 0, 'Q3/26 lãi gộp cả công ty chỉ 6,2 tỷ.'),
    ('cp_bh', 'Chi phí bán hàng + quản lý', 'tỷ', 90, 75, 65, 'Q3/26: 67 tỷ; Q2/26: 132,5 tỷ (BCTC).'),
    ('tc_chi', 'Chi phí tài chính (lãi vay không vốn hóa)', 'tỷ', 15, 13, 12, 'Q3/26: 12,5 tỷ; phần lớn lãi vay được vốn hóa vào dự án (~822 tỷ 9T) (BCTC).'),
    ('tc_thu', 'Doanh thu tài chính', 'tỷ', 3, 5, 8, 'Q3/26: 3 tỷ; tiền 6.199 tỷ cuối Q3 (BCTC).'),
]

KDH_GD_27 = [
    ('gl_can', 'Gladia thấp tầng: số căn bàn giao', 'căn', 20, 30, 40, 'Vietcap IQ: 30 căn năm 2027.'),
    ('gl_lai', 'Lãi phần KDH mỗi căn', 'tỷ/căn', 7.5, 8.85, 10.0, 'Q3/26.'),
    ('gh_tl', 'Gladia Heights: tỷ lệ bàn giao trong 2027', '%', 0, 35, 60, 'Bàn giao từ Q4/2027 (CafeF 30/07/2026) → chỉ một phần rơi vào 2027.'),
    ('gh_ln', 'Gladia Heights: lợi nhuận cả dự án', 'tỷ', 1700, 2000, 2200, 'CafeF/elibook 08/2026: ~2.000 tỷ.'),
    ('gh_sh', 'Phần KDH', '%', 48.95, 48.95, 48.95, 'BCTC Q3/26 thuyết minh 4.3, 15: 48,95% từ 23/06/2026.'),
    ('kcn_ha', 'KCN Lê Minh Xuân: diện tích cho thuê trong năm', 'ha', 5, 15, 25, 'Giả định; kinh doanh từ 2027 (BSC, Vietcap).'),
    ('kcn_gia', 'Giá thuê đất KCN (trả một lần)', 'triệu đ/m²', 4.5, 5.5, 6.5, 'Giả định ~200–250 USD/m² cho KCN TP.HCM — cần kiểm lại bằng báo cáo thị trường.'),
    ('kcn_bien', 'Biên gộp KCN', '%', 25, 35, 45, 'Tiền sử dụng đất 2.689 tỷ / ~102 ha ≈ 2,6 triệu/m² + hạ tầng (MBS).'),
    ('bds', 'BĐS tự làm khác', 'tỷ', 50, 100, 200, 'Giả định.'),
    ('bds_bien', 'Biên gộp', '%', 20, 30, 40, 'Giả định.'),
    ('dv', 'Dịch vụ + cho thuê', 'tỷ', 70, 70, 70, '~17 tỷ/quý.'),
    ('cp_bh', 'Chi phí bán hàng + quản lý', 'tỷ', 360, 320, 280, '9T/26: 296 tỷ.'),
    ('tc_chi', 'Lãi vay không vốn hóa', 'tỷ', 200, 100, 60, 'Khi dự án mở bán, phần lãi vay vốn hóa giảm dần.'),
    ('tc_thu', 'Doanh thu tài chính', 'tỷ', 30, 60, 90, 'Tiền mặt lớn (6.199 tỷ).'),
    ('thue', 'Thuế trên phần tự làm', '%', 20, 20, 20, 'Thuế suất 20%.'),
]

# RNAV: giá trị từng dự án (tỷ), cột: tên, giá trị MBS, phần KDH, cách tính, nguồn
# RNAV bản 2.4: dự án định giá bằng giá sổ sách lấy theo thuyết minh 10 BCTC Q3/2026 (30/09/2026);
# dự án định giá bằng chiết khấu dòng tiền giữ theo MBS 30/10/2025 (chưa cập nhật theo ngày — ghi rõ).
KDH_RNAV = [  # (tên, giá trị gốc, hệ số, cách tính, nguồn)
    ('Gladia: lãi còn lại phần KDH, chiết khấu theo lịch bàn giao (12%/năm)', None, 'tính riêng',
     'thấp tầng 15 căn Q4/26, 30 căn 2027, 86 căn 2028; cao tầng 2.000 tỷ: 35% 2027, 65% 2028; × 48,95%', 'Tự tính từ BCTC Q3/26, 24hmoney, CafeF'),
    ('Khoản đầu tư vào liên doanh Gladia (vốn góp 1.143,7 + lãi đã ghi 132,7)', 1276.5, 1.0, 'giá sổ sách, chiết khấu đến mốc hoàn vốn giả định', 'BCTC Q3/26 thuyết minh 15'),
    ('The Solina (11A)', 3090, 1.0, 'MBS: chiết khấu dòng tiền (10/2025)', 'MBS 30/10/2025'),
    ('Tân Tạo (đã trừ 30% rủi ro pháp lý)', 25352, 0.7, 'MBS: chiết khấu dòng tiền (10/2025) × 70%', 'MBS 30/10/2025; NSI trừ 30%'),
    ('KCN Lê Minh Xuân mở rộng', 1982, 1.0, 'MBS: chiết khấu dòng tiền (10/2025)', 'MBS 30/10/2025'),
    ('Bình Trưng Đông (Bình Trưng 5.037,9 + Đoàn Nguyên 3.527,8)', 8565.7, 1.0, 'giá sổ sách 30/09/2026', 'BCTC Q3/26 thuyết minh 10'),
    ('An Lập (khu nhà ở phường Cát Lái; BCTC xếp nhóm Bình Trưng Đông)', 5566.8, 1.0, 'giá sổ sách 30/09/2026 (giá trị hợp lý lúc mua 5.429,5 + chi thêm)', 'BCTC Q3/26 thuyết minh 4.1, 10'),
    ('Phong Phú 2', 1959.7, 1.0, 'giá sổ sách 30/09/2026', 'BCTC Q3/26 thuyết minh 10'),
    ('Các dự án khác', 2283.6, 1.0, 'giá sổ sách 30/09/2026', 'BCTC Q3/26 thuyết minh 10'),
]
KDH_THUE_HOAN_LAI = 1056.1  # thuế TNDN hoãn lại phải trả 30/09/2026 (gồm 517,2 từ mua An Lập theo giá trị hợp lý)
KDH_HTK_DU_AN = [  # thuyết minh 10 (ngàn tỷ → tỷ): (dự án, 30/09/2026, 31/12/2025)
    ('Khang Phúc – Khu dân cư Tân Tạo', 9377.9, 8680.5), ('An Lập – Bình Trưng Đông', 5566.8, 0.0),
    ('Bình Trưng – Bình Trưng Đông', 5037.9, 4825.1), ('Đoàn Nguyên – Bình Trưng Đông', 3527.8, 3482.7),
    ('Khang Phúc – Khu dân cư Bình Hưng 11A (The Solina)', 2158.3, 2005.1), ('Khang Phúc – Khu định cư Phong Phú 2', 1959.7, 1891.5),
    ('Các dự án khác', 2283.6, 2374.3),
]
KDH_VAY = [  # thuyết minh 23 (tỷ): (ngân hàng, khoản, dư nợ, bắt đầu trả gốc, kết thúc, mục đích)
    ('OCB Q4', 'ngắn hạn', 1479.0, '2027-04-20', '2027-04-20', 'nhận chuyển nhượng đất xã Bình Hưng'),
    ('Bên liên quan', 'ngắn hạn', 172.0, '2027-06-30', '2027-06-30', 'vay bên liên quan (kỳ hạn chưa ghi — giả định trong 12 tháng)'),
    ('OCB Q4', 'dài hạn 1', 2100.0, '2028-10-26', '2030-01-28', 'dự án nhà ở phường Cát Lái (An Lập)'),
    ('OCB Phú Nhuận', 'dài hạn 1', 605.0, '2030-03-25', '2033-06-19', 'đất xã Bình Hưng'),
    ('OCB Phú Nhuận', 'dài hạn 2', 1165.0, '2030-03-25', '2033-06-29', 'nhận chuyển nhượng vốn Bình Trưng Mới'),
    ('MB', 'dài hạn 1', 3025.4, '2028-07-25', '2032-05-07', 'KCN Lê Minh Xuân GĐ1, 11A GĐ1, Tân Tạo A'),
    ('MB', 'dài hạn 2', 2815.4, '2029-03-25', '2033-01-19', 'KCN Lê Minh Xuân GĐ2–3, 11A GĐ2, Tân Tạo A'),
    ('MB', 'dài hạn 3', 479.8, '2029-06-25', '2033-03-31', 'góp vốn Công ty TNHH Tư vấn Quốc tế'),
    ('VietinBank', 'dài hạn 1', 3015.7, '2027-02-24', '2031-02-24', 'Tân Tạo – Khu A'),
    ('VietinBank', 'dài hạn 2', 219.3, '2028-04-01', '2030-04-01', 'Đoàn Nguyên – Bình Trưng Đông cao tầng'),
    ('VietinBank', 'dài hạn 3', 2700.0, '2029-09-25', '2033-09-25', 'nhà ở Bình Trưng, Cát Lái'),
]
KDH_HTK_TANG = 29912.7 - 23086.4 - 2553  # chỉ dùng trong độ nhạy (A18)

# So sánh
PEERS = {  # P/E, P/B (Vietcap IQ, Q3/2026, lấy ngày 08/11/2026)
    'PAN': (3.44, 0.76, 'Nông nghiệp'), 'DBC': (6.65, 0.77, 'Chăn nuôi'), 'BAF': (122.3, 2.51, 'Chăn nuôi'),
    'HNG': (None, 9.70, 'Nông nghiệp (lỗ)'),
    'NLG': (22.35, 0.88, 'BĐS'), 'DIG': (13.40, 0.87, 'BĐS'), 'DXG': (120.0, 0.97, 'BĐS'), 'VHM': (5.16, 1.78, 'BĐS'),
    'HAG': (5.22, 1.08, ''), 'KDH': (10.99, 0.99, ''),
}
LICH_SU = {  # giá cuối năm (giá đã điều chỉnh), P/E, P/B (VCSH gồm cổ đông thiểu số)
    'HAG': {2021: (60.75, 2.64), 2022: (7.53, 1.64), 2023: (7.36, 1.83), 2024: (12.57, 1.37), 2025: (10.48, 1.57)},
    'KDH': {2021: (16.93, 1.99), 2022: (11.76, 1.10), 2023: (26.35, 1.21), 2024: (37.22, 1.55), 2025: (30.74, 1.52)},
}
