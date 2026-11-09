# -*- coding: utf-8 -*-
"""Noi dung chu cho tam soat HAG, KDH — dung chung cho Excel va trang xem truoc."""

# =================================================================== HAG
HAG_MO_TA = [
    ('Công ty làm gì',
     'HAGL là công ty nông nghiệp. Công ty quản lý hơn 14.000 ha đất ở Gia Lai (Việt Nam), Attapeu và Champasak (Lào), '
     'Stung Treng (Campuchia) để trồng cây ăn trái và cây công nghiệp, rồi bán sản phẩm tươi — chủ yếu sang Trung Quốc. '
     'Sau 10 năm tái cấu trúc nợ, công ty đã bỏ bất động sản, cao su, mía đường; giờ chỉ làm nông nghiệp.'),
    ('Tiền đang đến từ đâu (2026)',
     '1) Chuối là nguồn tiền chính: 7.000 ha, thu hoạch quanh năm, mỗi quý bán khoảng 100–110 nghìn tấn, giá khoảng '
     '11–12 triệu đồng/tấn, lãi gộp gần một nửa doanh thu. Năm 2025 chuối mang về 5.205 tỷ, khoảng 70% doanh thu.\n'
     '2) Sầu riêng: 2.000 ha (300 ha Việt Nam, 1.700 ha Lào). Vườn Lào cho trái trái vụ tháng 10–11 nên bán được giá cao. '
     'Năm 2025 mới thu 3.975 tấn (378 tỷ) vì cây còn non; mỗi năm cây lớn thêm thì sản lượng tăng.\n'
     '3) Dâu tằm: bán lá dâu và kén; lãi gộp rất cao (~77%) nhưng còn nhỏ (~45 tỷ/quý).\n'
     '4) Hàng hóa: bán lại vật tư, phân bón — doanh thu lớn nhưng lãi mỏng. Từ bản soát xét 6 tháng 2026, kiểm toán yêu cầu '
     'ghi theo giá trị thuần nên doanh thu mảng này nhỏ hẳn (không phải bán kém đi).\n'
     '5) Heo: đã thu hẹp, còn khoảng 35 tỷ/quý.'),
    ('Tiền sẽ đến từ đâu (2027–2030)',
     'Cà phê: mục tiêu 20.000 ha cuối 2028 ở Việt Nam, Lào, Campuchia; năm 2026 trồng thêm 7.000 ha (cần ~5.300 tỷ). '
     'Gần 3.000 ha cho vụ đầu từ 10/2027. Xây 4 nhà máy chế biến ướt và 1 nhà máy chiết xuất. Đã ký bán 1.000 tấn Arabica '
     'sang Trung Quốc giá 182.000 đ/kg. Năng suất mục tiêu khi vườn trưởng thành: Arabica 4,7 tấn/ha, Robusta 7,4 tấn/ha.\n'
     'Sầu riêng: thêm 700 ha năm 2026, lên 3.000 ha năm 2027; năng suất tăng dần đến ~30 tấn/ha khi vườn trưởng thành.\n'
     'Dâu tằm – tơ: thêm 1.000 ha dâu, 2 nhà máy tơ (280 và 1.000 tấn/năm), bán tơ thô sang Ấn Độ.\n'
     'Mắc ca: 650 ha, dài hạn.'),
    ('Chuỗi giá trị',
     'Đất + giống → trồng, chăm sóc (một phần phân bón lấy từ chăn nuôi — nông nghiệp tuần hoàn) → thu hoạch, đóng gói '
     'tại vườn → xe tải ra cửa khẩu/cảng → nhà nhập khẩu Trung Quốc, Nhật, Hàn → chợ đầu mối, siêu thị. '
     'Sản phẩm đạt Global GAP. Rủi ro lớn nhất nằm ở khâu cuối: phụ thuộc người mua và chính sách kiểm dịch của Trung Quốc.'),
    ('Khách hàng và đối thủ',
     'Khách hàng: nhà nhập khẩu trái cây Trung Quốc (chủ lực), Nhật Bản, Hàn Quốc; siêu thị trong nước. '
     'Đối thủ: chuối từ Philippines, Ecuador và các vườn vốn Trung Quốc ở Lào, Campuchia; sầu riêng từ Thái Lan, Malaysia '
     'và nông dân Việt Nam; cà phê từ nông dân Tây Nguyên, Brazil.'),
    ('Tiền và nợ (30/09/2026)',
     'Vốn chủ sở hữu (phần công ty mẹ) 15.944 tỷ. Nợ vay 8.724 tỷ: ngắn hạn 5.473 tỷ (OCB khoảng 3.843 tỷ, TPBank 674, '
     'HDBank 259, ngân hàng Lào/Campuchia), dài hạn 3.251 tỷ (gồm trái phiếu 2.000 tỷ đáo hạn 2029 và 1.000 tỷ đáo hạn 2028, '
     'OCBS thu xếp). Tiền mặt chỉ 87 tỷ, tiền gửi có kỳ hạn 400 tỷ. HAG còn cho bên ngoài vay ngắn hạn 1.056 tỷ (+116 tỷ lãi phải thu) và góp 1.252 tỷ vào hợp đồng hợp tác kinh doanh dài hạn (thuyết minh 5). Lãi vay quý 3: 248 tỷ.\n'
     'Năm 2026 DATC miễn 1.534,5 tỷ lãi trái phiếu cũ (Q1 ~750 tỷ, Q2 ~784 tỷ) — khoản một lần, không lặp lại. '
     'Tiền đang nằm trong vườn chưa cho thu: chi phí xây dựng dở dang 10.525 tỷ (cà phê 3.920; vườn cây ăn quả 5.664; '
     'chăn nuôi 765). 9 tháng 2026 tiền từ kinh doanh chỉ 353 tỷ, chi đầu tư 1.702 tỷ → phần thiếu phải đi vay.'),
    ('Lãnh đạo',
     'Chủ tịch Đoàn Nguyên Đức (bầu Đức), sở hữu khoảng 25,7%, mua thêm 21 triệu cổ phiếu trong 2026. '
     'Thaigroup là cổ đông chiến lược từ 2023. Ngân hàng OCB và OCBS là đối tác tài chính chính.'),
]

# Bang tung mang (Thong tin chung)
HAG_BANG_MANG_COT = ['Mảng', 'Quy mô hiện nay', 'Vốn đã/đang bỏ', 'Tiến độ', 'Bắt đầu có doanh thu',
                     'Doanh thu, lãi gần nhất', 'Kỳ vọng doanh thu/lãi', 'Nguồn']
HAG_BANG_MANG = [
    ['Chuối', '7.000 ha (Việt Nam + Lào)', 'Vườn đã kinh doanh (tài sản cố định)', 'Ổn định, tái canh luân phiên',
     'Đang có (từ 2018)', '2025: 5.205 tỷ. Q1/26: 1.266 tỷ, 108.557 tấn, 11,66 triệu/tấn, biên gộp ~47%',
     'Đi ngang ~5.000–5.300 tỷ/năm; lãi gộp ~2.300–2.500 tỷ', 'OCBS 31/03 và Q1/2026; BCTC'],
    ['Sầu riêng', '2.000 ha (300 VN, 1.700 Lào); +700 ha 2026; 3.000 ha năm 2027',
     'Nằm trong "vườn cây ăn quả dở dang" 5.664 tỷ (chung)', '~80% diện tích cho trái từ 2026; Lào trái vụ tháng 10–11',
     'Đang có (từ 2024–2025)', '2025: 3.975 tấn × 95,1 triệu/tấn = 378 tỷ, biên gộp ~51%',
     '2026 ước ~580 tỷ (VN ~200 + Lào ~384); 2027 ước ~1.000 tỷ; lớn dần đến 2030',
     'Tạp chí Công Thương; fireant 07/2025; OCBS'],
    ['Cà phê', '~3.000 ha đã trồng + 7.000 ha trồng mới 2026; mục tiêu 20.000 ha cuối 2028',
     'Chi phí vườn cà phê dở dang 3.920 tỷ (30/09/26); cần ~5.300 tỷ cho 7.000 ha mới + nhà máy',
     '4 nhà máy chế biến ướt + 1 nhà máy chiết xuất; MoU 5.000 ha ở Champasak', 'Vụ đầu từ 10/2027',
     'Chưa có', '2027 ước ~200 tỷ (một phần vụ đầu); 2028–2030 lớn dần khi vườn trưởng thành',
     'vnbusiness 11/2026; nhadautu 02/04/2026; OCBS; BCTC Q3/26'],
    ['Dâu tằm – tơ', 'Đang mở rộng thêm 1.000 ha (2026)', '2 nhà máy tơ 280 và 1.000 tấn/năm',
     'Đang xây nhà máy', 'Đang có (lá dâu, kén)', 'Q1/26: lá dâu 44,8 tỷ (4.012 tấn, 11,16 triệu/tấn, biên ~77%), kén 1,8 tỷ',
     '2027 ước ~300 tỷ, biên ~50%', 'OCBS Q1/2026; tinnhanhchungkhoan 25/11/2025'],
    ['Mắc ca', '650 ha', 'Trong vườn dở dang', 'Chưa cho trái thương mại', 'Sau 2028', 'Chưa có', 'Nhỏ, dài hạn', 'File mẫu; OCBS'],
    ['Heo', 'Đã thu hẹp', '765 tỷ dở dang chăn nuôi', 'Thu hẹp', 'Đang có', '9T/26: 225 tỷ, biên gộp ~9%',
     '~150 tỷ/năm, đóng góp nhỏ', 'BCTC Q3/26'],
    ['Hàng hóa, dịch vụ', 'Thương mại vật tư, phân bón', '—', 'Từ 6T/26 ghi theo giá trị thuần', 'Đang có',
     '9T/26: 570 tỷ, biên gộp ~8%', '~1.200 tỷ/năm, lãi mỏng', 'BCTC Q3/26'],
]

HAG_MOC = [
    ('Q4/2026', 'Thu hoạch sầu riêng Lào trái vụ (tháng 10–11) trên ~1.200 ha', 'Quý có lãi cao nhất năm nếu năng suất đạt; ước 384 tỷ doanh thu sầu riêng'),
    ('2026', 'Trồng mới 7.000 ha cà phê, 1.000 ha dâu, 700 ha sầu riêng', 'Tốn tiền, chưa có doanh thu; nợ vay tăng'),
    ('2026–2027', 'Niêm yết 2 công ty con (Hưng Thắng Lợi Gia Lai, Gia Súc Lơ Pang)', 'Có thể thu tiền bán bớt vốn'),
    ('10/2027', 'Vụ cà phê đầu tiên (~3.000 ha)', 'Bắt đầu có doanh thu cà phê, còn nhỏ'),
    ('2027', 'Sầu riêng lên 3.000 ha; vườn Lào lớn thêm 1 năm tuổi', 'Doanh thu sầu riêng ước ~1.000 tỷ'),
    ('08/2028', 'Đáo hạn lô trái phiếu 1.000 tỷ', 'Cần tiền trả nợ hoặc đảo nợ'),
    ('Cuối 2028', 'Mục tiêu 20.000 ha cà phê', 'Cà phê thành mảng lớn từ 2029–2030 nếu đạt'),
    ('04/2029', 'Đáo hạn lô trái phiếu 2.000 tỷ', 'Cần tiền trả nợ hoặc đảo nợ'),
]

HAG_TRANG_THAI = ('NGHIÊN CỨU — CHƯA NGHIỆM THU. Số liệu đến BCTC hợp nhất Q3/2026 (công bố 30/10/2026). Phiên bản 2.4 (09/11/2026). '
                  'Còn mở (P0): thuế và thiểu số của khoản miễn lãi DATC; bản đồ vườn đang cho trái và vườn dở dang; lịch đáo hạn từng khoản vay ngắn hạn; khả năng thu hồi 1.172 tỷ cho vay. Khi còn P0 mở, trang không phát sinh đề xuất MUA.')

HAG_KET_LUAN = ('THEO DÕI — CHƯA THẤY BIÊN AN TOÀN trong kịch bản cơ sở. Các cách định giá cho 6.500–14.200 đ (giá 13.600 đ); '
                'chỉ khi cộng toàn bộ vườn dở dang (chưa loại trùng) mới lên ~16.700 đ. Ở giá này, P/E 10 đòi lãi 2027 ~1.720 tỷ, cao hơn ước tính 1.394 tỷ.')

HAG_PITCH = (
    'Hoàng Anh Gia Lai bây giờ là một công ty trồng chuối có thêm sầu riêng, đang dồn tiền vào cà phê. '
    'Chuối mang lại khoảng 5.000 tỷ doanh thu và 2.300–2.500 tỷ lãi gộp mỗi năm, khá đều. '
    'Lợi nhuận báo cáo 9 tháng 2026 (2.432 tỷ) có 1.534 tỷ lãi trái phiếu cũ được DATC miễn và 46 tỷ lãi bán nốt cổ phần HNG — đều chỉ có một lần. '
    'Loại hai khoản đó theo giả định cơ sở (không chịu thuế, thuộc hết về công ty mẹ), lãi 9 tháng khoảng 851 tỷ, giảm 32% so với cùng kỳ; nếu gán toàn bộ thuế 6 tháng vào khoản miễn lãi thì khoảng 937 tỷ. '
    'Hai con số là hai kịch bản, chưa có thuyết minh thuế để chốt. Lý do giảm: quý 2 bán chuối kém và chi phí lãi vay tăng (~195 tỷ/quý ở 6 tháng đầu, 248 tỷ ở quý 3).\n\n'
    'Quý 3 lãi 406 tỷ, biên gộp 46%. Quý 4 là quý thu sầu riêng Lào trái vụ; ước tính cơ sở lãi quý 4 khoảng 430 tỷ (kịch bản thấp 164, cao 763 — đổi cùng lúc nhiều giả định). '
    'Riêng diện tích sầu riêng cho trái 600 ha thay vì 1.200 ha làm lãi quý 4 giảm khoảng 88 tỷ.\n\n'
    'Năm 2027 ước lãi khoảng 1.390 tỷ (1.100 đ/cổ phiếu). Tiền: bản 2.3 coi 1.660 tỷ là tiền và tiền gửi — sai. Theo thuyết minh 5, chỉ có 87 tỷ tiền và 400 tỷ tiền gửi; 1.172 tỷ còn lại là tiền HAG cho bên ngoài vay (lớn nhất là Souk Houng Heang Savannakhet 431 tỷ) và lãi phải thu. '
    'Thêm 1.139 tỷ tiền HGI (công ty con, HAG còn 74,79%) thu từ chào bán cổ phiếu, giải tỏa ngày 07/10/2026 — tiền này dùng theo phương án chào bán của HGI. '
    'Lịch tiền: nếu thu hồi được cho vay trong 2027–2028 và dùng tiền HGI cho đầu tư, HAG không cần vay thêm (kịch bản lãi cơ sở). Nếu không thu hồi được cho vay và không tính tiền HGI, cần vay thêm ~785 tỷ; đẩy nhanh cà phê (×1,5) cần ~870 tỷ; kịch bản lãi thấp cần 1.500–4.200 tỷ. '
    'Tất cả giả định ngân hàng tiếp tục đảo 5.473 tỷ nợ ngắn hạn.\n\n'
    'Định giá trong kịch bản cơ sở: P/E 10 → 11.000 đ; P/B ngang DBC, PAN (0,77) → 9.950 đ; P/B theo lợi nhuận trên vốn ~8,5% → 6.500 đ; P/B 1,1 → 14.200 đ; cộng từng mảng (không tính vườn dở dang) → 12.800 đ. '
    'Đọc ngược: ở 13.600 đ, P/E 10 đòi lãi 2027 khoảng 1.720 tỷ (≈ sầu riêng Lào 11 tấn/ha thay vì 6), P/E 12 đòi khoảng 1.440 tỷ (≈ 6,7 tấn/ha). '
    'Số sầu riêng quý 4 (BCTC cuối tháng 1/2027) là dữ liệu sắp có giúp phân biệt. Theo dõi, không mua.'
)

HAG_RUI_RO = [
    'Sầu riêng Lào quý 4: 600 ha thay vì 1.200 ha → lãi quý 4 giảm ~88 tỷ; năng suất 2,5 tấn/ha → giảm thêm.',
    'Thanh khoản: tiền thật chỉ 487 tỷ; 1.172 tỷ nằm ở khoản cho bên ngoài vay (thu hồi chưa chắc) và nợ ngắn hạn 5.473 tỷ phải đảo hằng năm. Không thu hồi được cho vay và không dùng tiền HGI → cần vay thêm ~785 tỷ đến 2028 (kịch bản lãi cơ sở).',
    'Phụ thuộc Trung Quốc: giá chuối, kiểm dịch, đóng cửa khẩu đánh thẳng vào mảng tạo ra ~70% doanh thu.',
]

HAG_DOI_Y = [
    'Ba trạng thái tách riêng: (1) trạng thái nghiên cứu (chưa nghiệm thu / đủ dữ liệu); (2) kết luận phân tích (Theo dõi / Mua / Loại); (3) hành động danh mục (do anh Sơn duyệt). Cổng: còn bất kỳ mục P0 nào mở thì không được đề xuất MUA, dù giá thấp hơn giá trị bao nhiêu.',
    'Kích hoạt XEM LẠI (không tự đổi kết luận): BCTC quý mới; giá đi ra ngoài khoảng định giá; phát hành cổ phiếu hoặc vay mới lớn; lãi sau loại một lần thấp hơn cùng kỳ ≥ 30% (so cùng mùa vụ, không dùng ngưỡng tuyệt đối).',
    'Chỉ đề xuất MUA khi đủ: đủ dữ liệu (thuyết minh thuế, bản đồ vườn); luận điểm chưa bị bác; giá thị trường thấp hơn giá trị các cách trong kịch bản cơ sở ≥ 20% — ngưỡng này là biên an toàn cho sai số mô hình, CHƯA hiệu chỉnh bằng dữ liệu; lịch tiền không cần huy động vốn làm giảm giá trị mỗi cổ phiếu.',
    'Đề xuất LOẠI khi luận điểm bị bác: chuối mất biên gộp (< 40% hai quý cùng mùa), không đảo được nợ ngắn hạn, hoặc huy động vốn ở giá làm giảm giá trị mỗi cổ phiếu. Khi tín hiệu MUA và LOẠI cùng có: giữ Theo dõi và xem lại.',
]

HAG_THAY_DOI = [
    'Kết luận vẫn “Theo dõi”. Bản 2.1 → 2.2: không còn một con số giá trị trung bình; trình bày từng cách.',
    'Lãi 9 tháng sau loại một lần: 851 tỷ (cơ sở) và 937 tỷ (kịch bản gán hết thuế 6T) — bỏ chữ “cận trên”.',
    'Cộng từng mảng: vườn dở dang tính 0 trong cơ sở (bản 2.1 tính 0,5 và gọi là “tránh trùng” — không đúng, giảm hệ số không loại được trùng). Cộng toàn bộ vườn chỉ là kịch bản.',
    'Thêm P/B theo lợi nhuận trên vốn (0,5 lần) và P/B ngang ngành (0,77) bên cạnh P/B 1,1.',
    'Lịch tiền tự khớp Q4/2026–2028 thay ước thiếu hụt 2.000–3.000 tỷ (con số cũ sai cả phép trừ: 3.500 − 2.000 = 1.500).',
]

HAG_NUMBERS = [
    ('Lãi 9T/2026 sau loại khoản một lần', '851 / 937 tỷ', 'hai kịch bản thuế; báo cáo 2.432 tỷ; 9T/2025: 1.250 tỷ'),
    ('Lãi quý 3/2026', '406 tỷ', '−2% so cùng kỳ; biên gộp 45,6% (Q3/25: 40,2%)'),
    ('Ước lãi quý 4/2026', '431 tỷ', 'thấp 164 – cao 763; nếu chỉ 600 ha sầu riêng: ~343'),
    ('Ước lãi 2027', '1.394 tỷ', 'EPS 1.100 đ; lợi nhuận trên vốn ~8,5%'),
    ('Nợ vay / tiền + tiền gửi', '8.724 / 487 tỷ', 'cho bên ngoài vay 1.172 tỷ (gồm lãi); nợ ngắn hạn 5.473 tỷ phải đảo'),
    ('Giá đang hàm ý', 'lãi 2027 ~1.720 tỷ ở P/E 10', '≈ sầu riêng Lào 11 tấn/ha (cơ sở 6)'),
    ('Các cách định giá (cơ sở)', '6.500 – 14.200 đ', 'P/E 11.000 · P/B ngành 9.950 · P/B theo ROE 6.500 · P/B 1,1 14.200 · từng mảng 12.800'),
]

HAG_CHUOI = [  # (biến số, cơ chế, độ trễ, chỉ tiêu kiểm, ngưỡng xem lại, điều gì bác bỏ cơ chế)
    ('Cầu và giá chuối Trung Quốc', 'Giá bán chuối → doanh thu, biên mảng ~70% doanh thu', '0–1 quý',
     'Giá bán/tấn trong tài liệu HAG; giá chuối nhập khẩu TQ; xuất khẩu chuối VN', 'Giá bán HAG < 10 triệu/tấn',
     'Giá nhập khẩu TQ tăng mà giá bán HAG giảm → vấn đề nằm ở HAG (chất lượng, kênh), không phải cầu'),
    ('Tuổi cây và thời tiết vườn Lào', 'Năng suất sầu riêng trái vụ → lãi quý 4', '1 năm (theo vụ)',
     'Doanh thu sầu riêng Q4; sản lượng nếu công bố; vườn cùng tuổi của doanh nghiệp khác', 'Doanh thu sầu riêng Q4/26 < 200 tỷ',
     'Năng suất không tăng theo tuổi cây qua 2 vụ → giả định đường cong năng suất sai'),
    ('Lãi suất và hạn mức tín dụng (OCB là chủ nợ chính)', 'Chi phí vay → lãi; hạn mức → tốc độ trồng cà phê', '1–2 quý',
     'Chi phí lãi vay/quý, lãi suất bình quân, trái phiếu mới, nợ ngắn hạn', 'Lãi vay > 300 tỷ/quý',
     'Lãi suất chung giảm mà chi phí vay HAG tăng → rủi ro riêng của HAG'),
]

HAG_TAI_TRO = [
    ('Tiền và tương đương tiền 30/09/2026', '87,3 tỷ', 'BCTC TM 4.1'),
    ('Tiền gửi có kỳ hạn', '400,0 tỷ', 'BCTC TM 5'),
    ('Cho bên ngoài vay ngắn hạn + lãi phải thu', '1.055,9 + 116,3 tỷ', 'TM 5: Souk Houng Heang Savannakhet 431,4; TACN Đông Gia Lai 178,9; khác 445,6 — không phải tiền gửi'),
    ('Hợp đồng hợp tác kinh doanh dài hạn + lãi', '1.251,5 + 29,5 tỷ', 'TM 5: Stung Treng 670; Savannakhet 316; Cà phê Champa 250 — không tính vào thanh khoản'),
    ('Tiền HGI chào bán cổ phiếu (phong tỏa 30/09)', '1.139,0 tỷ', 'TM 4.2, 24, 35: giải tỏa 07/10/2026; đồng thời là khoản phải trả tới khi tăng vốn (08/10)'),
    ('Tiền từ kinh doanh 9T/2026 (đã trừ tiền lãi trả)', '353 tỷ', 'BCTC lưu chuyển tiền'),
    ('Tiền lãi vay đã trả 9T', '956 tỷ', 'nằm trong dòng trên, không trừ lần nữa'),
    ('Chi xây dựng, mua tài sản 9T', '1.774 tỷ', 'BCTC (~590 tỷ/quý)'),
]

HAG_OCBS = ('So với OCBS (cập nhật Q1/2026, cùng cơ sở lãi công ty mẹ): 2027F OCBS 5.160 tỷ vs NSI 1.394 tỷ. '
            'Doanh thu: OCBS 12.804 vs NSI 7.850 tỷ. Chi phí tài chính OCBS 453 tỷ (một dòng, chưa rõ gộp hay ròng) vs NSI lãi vay 1.150 và thu tài chính 200. '
            'Chưa giải thích hết chênh lệch vì không có mô hình chi tiết của OCBS.')

KDH_MO_TA = [
    ('Công ty làm gì',
     'Khang Điền là chủ đầu tư nhà ở tại TP.HCM, tập trung khu Đông (Thủ Đức cũ) và khu Tây (Bình Chánh, Bình Tân). '
     'Công ty gom đất đã đền bù từ sớm, làm pháp lý, xây hạ tầng rồi bán nhà phố, biệt thự, căn hộ tầm trung – cao cấp. '
     'Quỹ đất hơn 600 ha. Ngoài nhà ở có một khu công nghiệp (Lê Minh Xuân mở rộng).'),
    ('Doanh thu được ghi thế nào',
     'Chỉ ghi doanh thu khi bàn giao nhà, nên doanh thu nhảy theo đợt. Tiền khách trả trước nằm ở dòng “người mua trả tiền trước” '
     '(1.864 tỷ ngày 30/09/2026, tăng từ 399 tỷ cuối quý 2 — cùng lúc mở bán Gladia Heights; cần thuyết minh BCTC để biết của dự án nào).\n'
     'Thay đổi lớn năm 2026: ngày 23/06/2026 KDH bán 2% vốn Công ty Bình Trưng Mới (chủ dự án Gladia, góp với Keppel), tỷ lệ còn 49% '
     '→ không còn hợp nhất. Từ quý 3/2026, lãi Gladia không còn nằm ở dòng doanh thu mà ở dòng “lãi từ công ty liên doanh, liên kết” '
     '(quý 3: 132,7 tỷ). Đây là phần lãi được ghi nhận, chưa chắc là tiền đã chuyển về KDH — tiền chỉ về khi liên doanh chia cổ tức hoặc hoàn vốn. Vì vậy doanh thu hợp nhất 41 tỷ của quý 3 không có nghĩa là không bán được hàng.'),
    ('Lãi các năm tới đến từ đâu',
     '2026–2027: gần như chỉ Gladia thấp tầng (còn 131 căn chưa bàn giao; quý 3 cho thấy khoảng 8,85 tỷ lãi phần KDH mỗi căn — mới có 1 quý để suy ra, nên chỉ là ước tạm).\n'
     'Q4/2027–2028: Gladia Heights (616 căn hộ; lợi nhuận cả dự án ~2.000 tỷ, KDH hưởng 48,95% ≈ 980 tỷ).\n'
     '2027: KCN Lê Minh Xuân mở rộng bắt đầu cho thuê.\n'
     '2028: Bình Trưng Đông và The Solina bắt đầu bàn giao.\n'
     '2028–2033: Tân Tạo (330 ha) — dự án lớn nhất, chiếm khoảng một nửa giá trị công ty.'),
    ('Chuỗi giá trị',
     'Mua đất, đền bù → pháp lý (chủ trương, quy hoạch 1/500, giao đất, nộp tiền sử dụng đất) → xây hạ tầng, nhà (thuê tổng thầu) '
     '→ mở bán (khách đặt cọc, trả theo tiến độ, ngân hàng cho vay mua nhà) → bàn giao, ra sổ → ghi doanh thu. '
     'Khâu chậm nhất và rủi ro nhất là pháp lý và tiền sử dụng đất.'),
    ('Khách hàng và đối thủ',
     'Khách hàng: người mua ở và nhà đầu tư cá nhân thu nhập cao ở TP.HCM, thêm khách Hà Nội. '
     'Đối thủ: Vinhomes, Nam Long, Novaland, Đất Xanh, Phát Đạt, Gamuda Land, CapitaLand.'),
    ('Tiền và nợ (30/09/2026)',
     'Vốn chủ sở hữu (phần công ty mẹ) 18.784 tỷ. Nợ vay 17.776 tỷ, tăng 75% so với đầu năm (chủ yếu dài hạn 16.125 tỷ; trả gốc rải từ 2027 đến 2033 — thuyết minh 23) để mua An Lập (kèm 2.100 tỷ nợ OCB của An Lập), '
     'nộp tiền sử dụng đất và giải phóng mặt bằng. Tiền 6.199 tỷ. Hàng tồn kho (đất, nhà đang làm) 29.913 tỷ = 69% tổng tài sản.\n'
     'Lãi vay 9 tháng khoảng 862 tỷ nhưng ~822 tỷ được cộng vào giá trị dự án (không hiện trên lãi lỗ). Chi phí này vẫn là thật — '
     'sẽ làm giá vốn dự án cao lên khi bàn giao.'),
    ('Lãnh đạo',
     'Ban điều hành làm lâu năm, có tiếng thận trọng; đối tác ngoại lớn Keppel (Singapore). Quỹ VOF (VinaCapital) đăng ký mua thêm cổ phiếu.'),
]

KDH_MOC = [
    ('Q4/2026', 'Gladia thấp tầng bàn giao ~15 căn; Gladia Heights mở bán đợt 2; Bình Trưng Đông khởi công', 'Ước lãi quý ~59 tỷ'),
    ('Q1/2027', 'Bình Trưng Đông mở bán đợt đầu', 'Tiền cọc về, chưa ghi lãi'),
    ('2027', 'Gladia thấp tầng ~30 căn; KCN Lê Minh Xuân cho thuê; The Solina mở bán (2H); Tân Tạo khởi công', 'Ước lãi 2027 ~570 tỷ'),
    ('Q4/2027', 'Gladia Heights bắt đầu bàn giao', 'Lãi Gladia Heights (~980 tỷ phần KDH) ghi dần đến 2028'),
    ('2028', 'Gladia Heights bàn giao phần còn lại; The Solina và Bình Trưng Đông (từ Q4/2028) bàn giao', 'Năm lãi lớn đầu tiên sau Gladia thấp tầng'),
    ('2028–2033', 'Tân Tạo bàn giao theo giai đoạn; KCN Lê Minh Xuân cho thuê đến 2032', 'Nguồn lãi dài hạn chính'),
]

KDH_TRANG_THAI = ('NGHIÊN CỨU — CHƯA NGHIỆM THU. Số liệu đến BCTC hợp nhất Q3/2026 (công bố 30/10/2026, bản scan đã đọc bằng OCR — có thể lệch chữ số, đã đối chiếu tổng). Phiên bản 2.4 (09/11/2026). '
                  'Còn mở (P0): giá trị các dự án chiết khấu dòng tiền vẫn lấy MBS 10/2025; lịch chia tiền liên doanh Gladia; cơ cấu căn Gladia. Khi còn P0 mở, trang không phát sinh đề xuất MUA.')

KDH_KET_LUAN = ('THEO DÕI — giá trị chưa đủ vững để làm chuẩn. RNAV ~24.400 đ/cp (dự án sổ sách cập nhật theo BCTC Q3/2026); giá 15.100 đ thấp hơn 38%. '
                'Giá trị ước tính hôm nay ~16.000 đ (+6%), nhưng chỉ đổi mức trừ Tân Tạo từ 30% lên 50% là xuống ~14.700 đ (−3%).')

KDH_PITCH = (
    'Khang Điền là công ty giữ đất sạch ở TP.HCM, kiếm tiền theo từng đợt bàn giao nhà. Năm 2026 trông xấu trên giấy: doanh thu 9 tháng chỉ 483 tỷ (−83%) '
    'và lợi nhuận 1.209 tỷ phần lớn đến từ khoản một lần — lãi mua rẻ An Lập 285 tỷ, ghi nhận lại 875 tỷ lãi cũ và 22 tỷ lãi bán vốn khi Gladia chuyển sang liên doanh, 129 tỷ bồi thường đất. '
    'Thuyết minh thuế (31) cho thấy: thuế hiện hành 9 tháng chỉ 89 tỷ, thuế hoãn lại vào lãi lỗ là thu nhập 10 tỷ; khoản thuế hoãn lại 273 tỷ liên quan việc mất quyền kiểm soát Bình Trưng Mới chỉ nằm ở bảng cân đối. '
    'Nghĩa là khoản lãi 896 tỷ quý 2 không gánh thuế trong lãi lỗ. Loại các khoản một lần, 9 tháng lỗ khoảng 82–102 tỷ (chênh do chưa biết thuế của khoản bồi thường quý 3).\n\n'
    'Doanh thu thấp phần lớn do cách ghi sổ: từ quý 3, Gladia — dự án duy nhất đang bàn giao — chỉ hiện ở dòng lãi liên doanh. '
    'Quý 3 bàn giao 15 căn, KDH ghi nhận 132,7 tỷ lãi — thuyết minh 15 cho thấy khoản này nằm trong giá trị khoản đầu tư (1.143,7 vốn góp + 132,7 lãi), chưa chia tiền về. Còn 131 căn thấp tầng. '
    'Gladia Heights mở bán 01/08/2026 khoảng 500 căn, hơn 90% có khách đặt, ~4.000 tỷ; cả dự án dự kiến lãi ~2.000 tỷ, KDH hưởng 48,95%, ghi Q4/2027–2028. '
    'Tin này có từ tháng 8; bản luận điểm 29/10 đã bỏ sót.\n\n'
    'Ước lãi quý 4/2026 khoảng 59 tỷ; năm 2027 khoảng 570 tỷ. Lãi lớn về từ 2028.\n\n'
    'Định giá: dự án định giá theo sổ sách (Bình Trưng Đông, An Lập, Phong Phú 2, khác) lấy số 30/09/2026 trong thuyết minh 10; dự án chiết khấu dòng tiền (Tân Tạo, Solina, Lê Minh Xuân) vẫn lấy MBS 10/2025, Tân Tạo trừ thêm 30%; Gladia tính theo lịch bàn giao; trừ nợ, thiểu số và 1.056 tỷ thuế hoãn lại phải trả. '
    'RNAV khoảng 24.400 đ/cổ phiếu. Kết hợp P/B 1,1, giá trị hôm nay ~16.000 đ — chỉ cao hơn giá ~6%, và mức trừ Tân Tạo 50% đã đủ làm con số này thấp hơn giá. '
    'Nợ: 17.776 tỷ; theo thuyết minh 23, trả gốc 2027 khoảng 2.300 tỷ (OCB 1.479 tỷ đến hạn 20/04/2027, VietinBank Tân Tạo bắt đầu trả 02/2027), nhỏ hơn tiền mặt 6.199 tỷ. Theo dõi.'
)

KDH_RUI_RO = [
    'Khách Gladia Heights chậm thanh toán hoặc bỏ cọc nếu lãi vay mua nhà tăng lại → lãi 2027–2028 lùi.',
    'Tân Tạo chiếm ~40% tổng giá trị dự án: trừ 50% thay vì 30% đưa giá trị ước tính từ ~16.000 xuống ~14.700 đ (thấp hơn giá).',
    'Nợ vay 17.776 tỷ; trả gốc 2029–2031 mỗi năm 3.000–4.100 tỷ (giả định trả đều theo kỳ hạn ghi trong thuyết minh 23) — cần dự án bán đúng hẹn.',
]

KDH_DOI_Y = [
    'Ba trạng thái tách riêng: trạng thái nghiên cứu; kết luận phân tích; hành động danh mục (anh Sơn duyệt). Cổng: còn mục P0 mở thì không đề xuất MUA.',
    'Kích hoạt XEM LẠI: Gladia Heights đợt 2 (Q4/2026); Bình Trưng Đông mở bán (dự kiến Q1/2027); Tân Tạo xong giải phóng mặt bằng; giá ra ngoài khoảng độ nhạy; vay tăng > 15% trong 1 quý; phát hành cổ phiếu.',
    'Chỉ đề xuất MUA khi đủ: BCTC đầy đủ đã kiểm (thuế, tồn kho theo dự án, lịch nợ); luận điểm chưa bị bác; giá thấp hơn giá trị ước tính hôm nay ≥ 25% (biên an toàn chưa hiệu chỉnh, cao hơn HAG vì phải chờ lãi đến 2028); phát hành mới (nếu có) ở giá không làm giảm RNAV mỗi cổ phiếu.',
    'Đề xuất LOẠI khi luận điểm bị bác: Gladia Heights đợt 2 bán dưới 50% và người mua trả trước giảm; không đảo được nợ đến hạn; Bình Trưng Đông hoặc The Solina trễ quá 2 quý không có lý do pháp lý rõ. Tín hiệu trái chiều: giữ Theo dõi và xem lại.',
]

KDH_THAY_DOI = [
    'Kết luận vẫn “Theo dõi”. Lý do nâng từ “Loại” (29/10): thông tin Gladia Heights mà bản 29/10 bỏ sót.',
    'Bản 2.4 đọc BCTC Q3/2026 đầy đủ (bản 2.3 ghi “chưa có” — sai, BCTC công bố 30/10 trên trang KDH).',
    'Thuế: dùng thuyết minh 31 thay suy luận; kịch bản 20% quý 2 không khớp thuyết minh. Lãi 9T sau loại một lần: −82 đến −102 tỷ.',
    'RNAV: dự án sổ sách dùng số 30/09/2026; An Lập theo giá trị hợp lý lúc mua (bản trước dùng giá mua 2.553 tỷ trong khi đã trừ cả 2.100 tỷ nợ An Lập mang theo); trừ thêm thuế hoãn lại 1.056 tỷ; tỷ lệ Gladia 48,95%. RNAV 24.200 → 24.400 đ/cp.',
    'Thêm lịch trả gốc theo năm từ thuyết minh 23.',
]

KDH_NUMBERS = [
    ('Lãi 9T/2026 báo cáo / sau loại một lần', '1.209 / −82 đến −102 tỷ', 'thuế theo thuyết minh 31; chênh do thuế khoản bồi thường Q3'),
    ('Lãi Gladia ghi nhận quý 3/2026', '132,7 tỷ', 'nằm trong khoản đầu tư 1.276,5 tỷ, chưa chia tiền về'),
    ('Gladia Heights đợt 1', '~500 căn, >90% đặt, ~4.000 tỷ', 'lãi cả dự án ~2.000 tỷ, KDH 48,95%, ghi Q4/2027–2028'),
    ('Ước lãi quý 4/2026 / năm 2027', '59 / 567 tỷ', 'cả năm 2026 báo cáo ~1.267 tỷ'),
    ('Nợ vay / tiền / trả gốc 2027', '17.776 / 6.199 / ~2.300 tỷ', 'thuyết minh 23; phân bổ đều theo kỳ hạn là giả định'),
    ('RNAV / giá hiện tại', '~24.400 / 15.100 đ', 'giá thấp hơn RNAV 38%; P/B 1,0'),
    ('Giá trị ước tính hôm nay', '~16.000 đ (+6%)', 'trừ Tân Tạo 50% → ~14.700 đ (−3%)'),
]

KDH_CHUOI = [
    ('Lãi suất cho vay mua nhà', 'Lãi suất → khả năng thanh toán của khách → tiến độ thu tiền Gladia Heights, mở bán Bình Trưng Đông', '1–3 quý',
     'Tỷ lệ hấp thụ đợt mở bán; người mua trả trước; lãi suất cho vay mua nhà', 'Đợt 2 Gladia Heights bán < 50%',
     'Lãi suất giảm mà dự án cùng phân khúc (Vinhomes, Nam Long khu Đông) vẫn bán chậm → cầu yếu vì lý do khác (giá, nguồn cung)'),
    ('Pháp lý đất TP.HCM (bảng giá đất, tiền sử dụng đất)', 'Tốc độ cấp phép, chi phí đất → thời điểm Tân Tạo, Solina giai đoạn 2', '2–8 quý',
     'Quyết định giao đất, tiền sử dụng đất trong thuyết minh; tin Sở TN-MT', 'Tân Tạo chưa xong giải phóng mặt bằng hết 2027',
     'Dự án khác cùng khu vực được duyệt nhanh mà KDH chậm → vấn đề riêng dự án, không phải chính sách'),
    ('Tín dụng bất động sản cho chủ đầu tư', 'Hạn mức → khả năng đảo nợ 17.776 tỷ, vốn xây dựng', '1–2 quý',
     'Vay mới/trả nợ trong lưu chuyển tiền; hạn mức VietinBank ~13.500 tỷ', 'Phải phát hành cổ phiếu hoặc bán vốn dự án',
     'Tín dụng BĐS toàn ngành tăng mà KDH khó vay → rủi ro riêng KDH'),
]

KDH_TAI_TRO = [
    ('Tiền từ kinh doanh 9T/2026', '470 tỷ', 'BCTC: Q1 −634; Q2 −845; Q3 +1.949 (phải trả tăng 2.531 — gồm 1.000 tỷ “phải trả khác” tăng, chưa rõ bản chất)'),
    ('Tiền lãi vay đã trả 9T / lãi vay vốn hóa 9T', '862 / 822 tỷ', 'BCTC lưu chuyển tiền; thuyết minh 10'),
    ('Tiền mặt + tiền gửi 30/09/2026', '6.483,8 tỷ', 'BCTC'),
    ('Hạn mức tín dụng VietinBank', '~13.500 tỷ', '24hmoney/Vietcap IQ 22/10/2026 — hạn mức không phải tiền khả dụng'),
    ('Vốn góp thành lập Khang Phúc An (08/2026)', '2.500 tỷ', 'thuyết minh 4.4 — chưa rõ dùng cho dự án nào'),
    ('Tiền về từ liên doanh Gladia', 'chưa có', 'thuyết minh 15: chưa chia lãi; lịch hoàn vốn chưa công bố'),
]

NHAT_KY = [  # (ngày, mã, phiên bản, nội dung)
    ('29/10/2026', 'HAG', 'luận điểm port', 'Theo dõi; P/E ~5 trên lợi nhuận gồm xóa nợ. Chưa có BCTC Q3.'),
    ('29/10/2026', 'KDH', 'luận điểm port', 'Loại. Bỏ sót tin Gladia Heights mở bán 01/08/2026 (lỗi tiếp nhận thông tin).'),
    ('07/11/2026', 'HAG', 'tầm soát 1', 'Dự báo Q4/26 lãi mẹ 394 tỷ (tăng trưởng chung). Khóa trong port/tam_soat/du_bao_khoa.json.'),
    ('08/11/2026', 'HAG, KDH', 'tầm soát 2', 'Ước từ dưới lên: HAG Q4/26 431 tỷ; KDH Q4/26 59 tỷ. Khóa trong port/tam_soat/du_bao_khoa.json.'),
    ('08/11/2026', 'HAG, KDH', 'tầm soát 2.1', 'Sửa theo audit 28 mục. Số dự báo quý 4 không đổi.'),
    ('09/11/2026', 'HAG, KDH', 'tầm soát 2.4', 'Sửa theo audit 10 vòng (chiều 09/11): HAG tách tiền 487 tỷ khỏi 1.172 tỷ cho vay; lịch tiền có thu hồi cho vay, tiền HGI và 5 kịch bản (công thức); KDH đọc BCTC Q3 đầy đủ: thuế theo TM 31, RNAV dùng sổ sách 30/09/2026, lịch trả gốc TM 23. Số dự báo quý 4 không đổi.'),
    ('09/11/2026', 'HAG, KDH', 'tầm soát 2.3', 'Sửa theo audit Excel E01–E09: một cầu nối lãi HAG (thêm HNG ở sheet HAG), định giá từng mảng và định giá ngược nối công thức, lịch Gladia nối sheet Ước tính, số cổ phiếu dùng chung, độ nhạy đọc ô tiêu đề, lỗ không tạo lợi ích thuế, dọn 21 ô lỗi mẫu gốc, thêm sheet Nguồn. Chạy 10/12 phép thử trên LibreOffice.'),
    ('09/11/2026', 'HAG, KDH', 'tầm soát 2.2', 'Sửa theo tái audit: rút “thuế là trần”, rút “vườn 0,5 là loại trùng”, lịch Gladia có số mũ, lịch tiền HAG tự khớp, rút “3%/năm”, quy tắc ba trạng thái. Đưa lên /port/tam-soat. Số dự báo quý 4 không đổi.'),
]

NGUON_CHUNG = [
    ('BCTC hợp nhất Q3/2026 KDH (công bố 30/10/2026; thuyết minh 4, 10, 15, 23, 31) — bản scan, đọc bằng OCR', 'https://www.khangdien.com.vn/wp-content/uploads/2026/10/20261030-kdh-bctc-hop-nhat-q32026-giai-trinh-sign.pdf'),
    ('BCTC hợp nhất Q3/2026 HAG (thuyết minh 27–28; công bố 30/10/2026 theo trang cổ đông HAGL)', 'https://hagl.com.vn/co-dong'),
    ('Dữ liệu tài chính quý, năm HAG, KDH (Vietcap IQ, lấy 07–08/11/2026)', 'https://trading.vietcap.com.vn'),
    ('OCBS: HAG báo cáo lần đầu 31/03/2026 và cập nhật Q1/2026', 'https://ocbs.com.vn/upload/files/HAG%20Bao%20cao%20cap%20nhat%20Q1_2026.pdf'),
    ('Tạp chí Công Thương: HAG 2.000 ha sầu riêng, 7.000 ha chuối', 'https://tapchicongthuong.vn/hoang-anh-gia-lai--hag---khoe--sap-thu-hoach-600-ha-sau-rieng--co-7-000-ha-chuoi-xuat-khau-132024.htm'),
    ('fireant 01/07/2025: kế hoạch sầu riêng Lào trái vụ', 'https://static.fireant.vn/Upload/AttachedFiles/Thuy_HAG_20250701.pdf'),
    ('vnbusiness: HAGL Q3/2026, 20.000 ha cà phê, 5.300 tỷ', 'https://vnbusiness.vn/hagl-lai-nghin-ty-bau-duc-bat-day-co-phieu-van-tam-lo.html'),
    ('Nhà đầu tư 02/04/2026: kế hoạch 2026 HAGL', 'https://nhadautu.vn/hagl-don-luc-vao-ca-phe-dau-tam-mo-chu-ky-tang-truong-moi-d103997.html'),
    ('24hmoney (Vietcap IQ): KDH Q3/2026, số căn Gladia bàn giao', 'https://24hmoney.vn/posts/-c55a2852586.html'),
    ('Báo Pháp Luật 02/11/2026: KDH Q3/2026, tồn kho, nợ', 'https://doanhnhan.baophapluat.vn/dau-tu-va-kinh-doanh-nha-khang-dien-kdh-lai-hon-1-267-ty-dong-sau-9-thang-hang-ton-kho-gan-30-000-ty.md'),
    ('CafeF 04/08/2026: Gladia Heights >90% đặt mua, ~4.000 tỷ', 'https://cafef.vn/da-cua-keppel-va-khang-dien-hon-90-khach-dat-mua-trong-ngay-mo-ban-tong-gia-tri-giao-dich-gan-4000-ty-dong-188260804115620821.chn'),
    ('CafeF 30/07/2026: Gladia Heights đủ điều kiện mở bán, bàn giao Q4/2027', 'https://cafef.vn/khu-can-ho-gladia-heights-co-van-ban-du-dieu-kien-mo-ban-nha-o-hinh-thanh-trong-tuong-lai-188260730105223331.chn'),
    ('elibook (HSC) 05/08/2026: khoản lãi tài chính Q2 của KDH', 'https://elibook.vn/2026/08/05/khoan-lai-tai-chinh-dot-bien-cua-kdh-trong-quy-2-tu-dau-ra/'),
    ('MBS 30/10/2025: bảng định giá từng dự án KDH (mục Định giá)', 'https://www.mbs.com.vn/files/uploads/2025/10/KDH_BCPT_20251030.pdf'),
    ('BSC 25/08/2025: danh sách dự án KDH', 'https://www.bsc.com.vn/Report/ReportFile/14246'),
    ('DSC Q1/2026: KDH mua An Lập, RNAV + P/B', 'https://extgw.dsc.com.vn/eback/uploads/BC_KDH_Q1_26_1_efdb045586.pdf'),
    ('Giá cổ phiếu: VNDirect dchart (đóng cửa 06/11/2026)', 'https://dchart-api.vndirect.com.vn')
    ,('elibook 2025 (Vietcap): KDH giao dịch chiết khấu ~29% so RNAV, trung bình 3 năm ~37%', 'https://elibook.vn')
    ,('IFRS Foundation, IAS 28 (nguyên lý: ghi nhận lãi liên doanh khác với nhận tiền)', 'https://www.ifrs.org/issued-standards/list-of-standards/ias-28-investments-in-associates-and-joint-ventures/'),
]

CAN_SON_GUI = [
    'Đã có (09/11): BCTC Q3/2026 đầy đủ của KDH — tải từ khangdien.com.vn, bản scan, đã OCR.',
    'KDH: tài liệu ĐHĐCĐ 2026 hoặc bản trình bày nhà đầu tư mới nhất (giá bán, tổng doanh thu dự kiến từng dự án, lịch mở bán).',
    'KDH: một báo cáo CTCK năm 2026 có bảng định giá từng dự án (MBS/Vietcap/HSC) để thay bảng MBS 10/2025.',
    'HAG: tài liệu nhà đầu tư Q3/2026 hoặc biên bản họp có sản lượng chuối, sầu riêng theo quý (BCTC không ghi sản lượng).',
    'HAG: diện tích sầu riêng thực tế cho trái năm 2026 (Lào/Việt Nam) — nguồn báo chí đang mâu thuẫn (600 ha vs 1.200 ha).',
]


AUDIT = [  # (mục, mức, trạng thái theo bằng chứng, ghi chú) — chấm lại 09/11 theo tái audit
    ('A01', 'P1', 'Một phần', 'HAG đã sửa (30/10, trang cổ đông). KDH chưa xác minh ngày chính thức.'),
    ('A02', 'P1', 'Một phần', 'Nguồn bấm được; thiếu vị trí trang/bảng cho từng số.'),
    ('A03', 'P0', 'Một phần', 'So cùng cơ sở lãi mẹ (5.160 đọc từ PDF OCBS ngày 08/11); chi phí tài chính OCBS chưa rõ gộp/ròng.'),
    ('A04', '—', 'Đóng', 'Phép tính tái lập được.'),
    ('A05', 'P1', 'Đóng', 'Dòng thuế phần tự làm KDH có trong bảng.'),
    ('A06', 'P2', 'Đóng', 'Bỏ dòng 2030 không có nguồn chi tiết.'),
    ('A07', 'P0', 'Chưa đóng — chặn', 'Rút lập luận “thuế là trần”. 3 kịch bản thuế, chưa chốt dấu. Cần thuyết minh thuế hiện hành/hoãn lại.'),
    ('A08', 'P0', 'Một phần', 'Loại HNG, đổi tên; thuế/thiểu số khoản miễn lãi và Q4/25 chưa có.'),
    ('A09', 'P1', 'Một phần', 'Câu nhân quả đã sửa; số lãi vay lấy từ Vietcap IQ, chưa đối chiếu PDF.'),
    ('A10', 'P1', 'Đóng (trình bày)', 'Có phép thử 600 ha; đầu vào vẫn là giả định.'),
    ('A11', 'P1', 'Chặn', 'Nhãn ước tạm; cần cơ cấu căn.'),
    ('A12', 'P1', 'Chặn', 'Cần thuyết minh lãi vay vốn hóa theo dự án.'),
    ('A13', 'P0', 'Một phần', 'HAG: lịch tiền Q4/26–2028 tự khớp, có kịch bản; lịch nợ đến hạn chưa có. KDH: chặn.'),
    ('A14', 'P1', 'Đóng (trình bày)', 'Phân biệt ghi nhận lãi và tiền nhận; tiền thực nhận chưa xác minh.'),
    ('A15', 'P0', 'Chưa đóng — chặn', 'Cơ sở để vườn dở dang = 0 (không cộng); cộng toàn bộ chỉ là kịch bản. Cần bản đồ vườn.'),
    ('A16', 'P0', 'Chưa đóng — chặn', 'Thiểu số 14% vẫn là xấp xỉ; cần giá trị từng công ty con.'),
    ('A17', 'P1', 'Một phần', 'Bỏ con số trung bình; thêm P/B theo ROE và ngang ngành. Nền hệ số 8–10 lần chưa có benchmark cùng cơ sở.'),
    ('A18', 'P0', 'Một phần', 'Không cộng tồn kho tăng; giá trị dự án 2025 chưa cập nhật theo thời điểm.'),
    ('A19', 'P0', 'Chưa đóng — chặn', 'Vốn liên doanh chiết khấu đến mốc giả định 09/2028; chưa biết thành phần giá sổ sách, vốn góp thêm, nợ liên doanh.'),
    ('A20', 'P1', 'Một phần', 'Có ngày và số mũ từng mốc; giả định tiền về cùng lúc ghi lãi chưa kiểm.'),
    ('A21', 'P1', 'Một phần', 'Nguồn 37% chưa có bảng gốc theo thời điểm.'),
    ('A22', 'P0', 'Đóng (trình bày)', 'Định giá ngược có điều kiện, tính khớp.'),
    ('A23', 'P0', 'Một phần', 'Bỏ OR; ngưỡng tuyệt đối đổi thành xem lại; biên an toàn 20%/25% ghi rõ chưa hiệu chỉnh.'),
    ('A24', 'P1', 'Chưa đóng', 'Đã rút “3%/năm”; chưa có giá mục tiêu ngày tương lai và cơ chế chốt lời.'),
    ('A25', 'P1', 'Một phần', 'Tách ngưỡng xem lại với điều kiện bác bỏ cơ chế; chưa có quan sát/peers thực tế.'),
    ('A26', 'P1', 'Một phần', 'Dự báo quý 4 lưu trong git (port/tam_soat/du_bao_khoa.json); chưa có chấm tự động.'),
    ('A27', 'P1', 'Chưa làm', '15 câu hỏi, quản trị (cho vay ròng 920 tỷ của HAG), lịch sử 12 quý.'),
    ('A28', 'P1/P2', 'Một phần', 'Trang đưa lên /port/tam-soat; mọi sheet Excel hiển thị trong tab “Số liệu Excel”. Chưa có cập nhật quý tự động.'),
]

EXCEL_AUDIT = [  # (mục, nội dung, trạng thái, bằng chứng)
    ('E01', 'HAG: sheet HAG O28 chưa trừ lãi HNG 46,4 tỷ', 'Đã sửa', 'O28 = N7 − 750.500 − 46.400; 9T = 850,635 tỷ; sheet Ước tính lấy 9T từ HAG!O28:Q28 (T01)'),
    ('E02', 'Dòng 28 trộn số báo cáo và sau loại', 'Một phần', 'Đổi nhãn B28 ở cả hai file; chưa tách thành hai chuỗi riêng'),
    ('E03', '“Thuế cả quý là trần”, “cận trên”', 'Đã sửa phần lời', 'Rút cả hai; bảng sau loại nối công thức với cầu nối (T02). Thuế thật vẫn chặn — cần thuyết minh'),
    ('E04', 'HAG Định giá B36:B39 nhập tay', 'Đã sửa', 'Nối công thức (lãi gộp − chi phí phân bổ) × (1 − thuế) từ sheet Ước tính (T03)'),
    ('E05', 'KDH Gladia 2.138,9 × 0,8536 nhập tay', 'Đã sửa', 'Lịch 5 đợt lấy số căn, lãi/căn, % bàn giao từ sheet Ước tính; hệ số = PV ÷ gốc (T05, T06)'),
    ('E06', 'Số cổ phiếu, độ nhạy dùng hằng số', 'Đã sửa', 'EPS chia ô Định giá!B6; độ nhạy đọc ô tiêu đề (T07, T08)'),
    ('E07', 'Định giá ngược C62:C64 nhập tay', 'Đã sửa', 'Công thức động (T04: 13.600 → 15.000 cho 11,395 → 14,298 tấn/ha)'),
    ('E08', 'Vườn dở dang và thiểu số trong định giá từng mảng', 'Một phần — chặn', 'Cơ sở vườn = 0, thiểu số thành ô giả định; cần bản đồ vườn và giá trị từng công ty con'),
    ('E09', 'KDH vốn liên doanh + lãi còn lại; RNAV trộn ngày 2025/2026', 'Một phần — chặn', 'Vốn liên doanh chiết khấu đến mốc t (ô giả định); chưa có lịch hoàn vốn và roll-forward từng dự án'),
    ('Vòng 1', '21 ô #REF!/#DIV/0! ở PT theo nganh', 'Đã sửa', 'Chia 0 trả nhãn “không có số”; ô mất tham chiếu thay bằng nhãn (T09: 0 lỗi)'),
    ('Vòng 4', 'Lỗ tạo lợi ích thuế ở HAG', 'Đã sửa', 'LNST = LNTT − MAX(LNTT,0) × thuế'),
    ('Vòng 8', 'Lịch tiền', 'Một phần', 'HAG có sheet Lịch tiền (T11); chưa có lịch đáo hạn, ràng buộc hạn mức. KDH chặn'),
    ('Vòng 10', 'TODAY(), sổ nguồn', 'Một phần', 'J2 ghi ngày dữ liệu cố định; thêm sheet Nguồn có link; thiếu trang/thuyết minh từng số'),
]

AUDIT_10V = [  # audit 10 vòng chiều 09/11/2026 — (phát hiện, mức, trạng thái, bằng chứng)
    ('HAG: 1.660 tỷ coi là tiền + tiền gửi', 'P0', 'Đã sửa', 'Đã kiểm thuyết minh 5: tiền 87,3 + tiền gửi 400; 1.055,9 cho vay + 116,3 lãi phải thu tách riêng, có hệ số thu hồi'),
    ('HAG: tiền phong tỏa 1.139 tỷ', 'P0', 'Đã sửa', 'TM 4.2, 24, 35: tiền HGI chào bán cổ phiếu, giải tỏa 07/10 — dòng riêng trong lịch tiền, có kịch bản không dùng'),
    ('HAG: “đủ tiền đến 2028 không cần vay”', 'P0', 'Rút lại', 'Kịch bản không thu hồi cho vay + không dùng tiền HGI: cần vay thêm 785 tỷ (khớp phép thử của auditor)'),
    ('HAG Lịch tiền B20:D22 nhập cứng', 'P0', 'Đã sửa', 'Bảng 5 kịch bản × 3 mức lãi bằng công thức đọc các dòng giả định'),
    ('HAG Định giá D51 nợ ròng nhập cứng', 'P0', 'Đã sửa', 'Nợ ròng = vay − tiền − tiền gửi (ô tham số) + cho vay × hệ số thu hồi + hợp tác KD × hệ số'),
    ('KDH: bỏ sót BCTC Q3 đầy đủ', 'P0', 'Đã sửa', 'Tải từ khangdien.com.vn (công bố 30/10), OCR; dùng TM 4, 10, 15, 23, 31'),
    ('KDH: thuế khoản một lần', 'P0', 'Một phần', 'TM 31: khoản 896 tỷ Q2 không có thuế trong lãi lỗ; Q3 còn khoảng. Lãi 9T sau loại: −82 đến −102 tỷ'),
    ('KDH: RNAV chưa hòa giải theo dữ liệu gốc', 'P0', 'Một phần', 'Dự án sổ sách dùng TM 10 (30/09/2026), trừ thuế hoãn lại 1.056 tỷ; dự án chiết khấu dòng tiền vẫn MBS 10/2025'),
    ('KDH: lịch nợ', 'P0', 'Một phần', 'Có bảng 11 khoản vay và lịch trả theo năm (công thức, giả định trả đều); chưa ghép với dòng tiền dự án'),
    ('KDH: vốn liên doanh + lãi Gladia', 'P0', 'Một phần', 'TM 15: 1.276,5 = vốn góp 1.143,7 + lãi đã ghi 132,7 → lãi còn lại (tương lai) không trùng với lãi đã ghi; lịch chia tiền chưa có'),
    ('KDH: 15.912 đ không vững (Tân Tạo 50% → −3%)', '—', 'Đồng ý', 'Ghi vào kết luận và rủi ro; độ nhạy giữ trên trang'),
    ('KDH B76 nhập cứng', 'P1', 'Đã sửa', 'Công thức theo RNAV, chiết khấu, P/B'),
    ('HTML hiện 0,0000 cho tỷ lệ', 'P1', 'Đã sửa', 'Tab Số liệu Excel đọc định dạng ô: ô % hiển thị %'),
    ('HAG Định giá A2 còn ghi “trung bình 3 cách”', 'P2', 'Đã sửa', ''),
    ('Liên kết ngoài từ file mẫu', 'P2', 'Đã sửa', 'Xóa khỏi workbook khi lưu'),
    ('BSC 05/11/2026 (KDH 2027 ~690 tỷ; 64% nợ 2028–2029)', '—', 'Chưa kiểm', 'Chưa tải được báo cáo BSC để lập cầu nối'),
    ('Cổng nghiệm thu', 'P1', 'Đã thêm', 'Còn mục P0 mở thì không đề xuất MUA (ghi ở quy tắc quyết định và đầu trang)'),
]

_END = 1
