# -*- coding: utf-8 -*-
"""Phần viết tay cho bản brief trang KH (Claude, 13/12/2026) — các mã đã Tầm soát / kiểm số gốc.
Mỗi mục: (so, nhan, tieu_de, noi_dung[, nguon]). Lời dễ hiểu, thuật ngữ giải nghĩa ngay trong câu.
Bản Tầm soát đầy đủ (nội bộ): phan_tich/giai_ngan/<MÃ>.md"""

TS = {
    'CTG': dict(
        A=('+34%', 'lãi 9 tháng so cùng kỳ', 'Số khớp báo cáo — nhưng nợ xấu tăng nhanh hơn bản cũ ghi',
           'Lãi 9 tháng 31.492 tỷ (+34%), 9 chỉ tiêu chính khớp báo cáo tài chính quý 3. Điểm phải nói rõ: '
           'nợ xấu (khoản vay khó đòi) tăng ~18% từ đầu năm, nhóm nợ "có dấu hiệu khó trả" tăng ~5 lần — bản cũ ghi +2,8% là '
           'so với quý trước, không phải từ đầu năm. Bù lại, ngân hàng đã để riêng tiền phòng hờ nhiều hơn mức cần khoảng 6.800 tỷ.',
           'BCTC hợp nhất Q3/2026 · MBS 17/11 · NSI đối chiếu'),
        B=('23%', 'lãi trên vốn cổ đông/năm', 'Ngân hàng nhà nước lãi tốt nhất nhóm',
           'CTG kiếm tiền chủ yếu từ chênh lệch lãi cho vay và lãi huy động (~80% thu nhập), phần còn lại từ phí dịch vụ (+57% quý 3). '
           'Mỗi 100 đồng vốn cổ đông đang lãi ~23 đồng/năm — cao nhất trong các ngân hàng có vốn nhà nước. '
           'Lợi nhuận 2027 dự kiến chỉ tăng ~8% vì phải để riêng nhiều tiền hơn cho nợ xấu.'),
        C=('1/2027', 'mốc gần nhất', 'Mốc gần: lãi quý 4 và hạn mức cho vay 2027',
           'Cuối 1/2027 có kết quả quý 4 — quý mà CTG thường để riêng ít tiền phòng nợ xấu nhất, nên lãi hay đẹp. '
           'Đầu 2027 Ngân hàng Nhà nước giao hạn mức cho vay: nếu CTG chỉ được tăng 8–10% thay vì ~15%, giá trị hợp lý giảm còn ~42 nghìn — vẫn cao hơn giá hiện tại ~40%.'),
        D=('+62%', 'giá trị hợp lý 48,0 nghìn', 'Đang ở vùng rẻ nhất vài năm qua',
           'Giá hiện bằng 1,11 lần tài sản ròng mỗi cổ phiếu — ngang đáy năm 2022, trong khi bình thường là ~1,34 lần. '
           'NSI tính giá trị hợp lý ~48 nghìn (+62%); 7 công ty chứng khoán khác cho 38,8–50,2 nghìn, trung vị 48,3. '
           'Nếu dùng giả định lãi suất khắt khe hơn, giá trị vẫn ~41,5 nghìn (+40%).'),
        E=('0%', 'giá trị khi thị trường bi quan nhất', 'Nếu nợ xấu bùng như 2023: vẫn không lỗ so với giá hiện tại',
           'Rủi ro thật là nợ xấu tiếp tục tăng làm ngân hàng phải để riêng thêm nhiều tiền, ăn vào lợi nhuận. '
           'Thử kịch bản nợ xấu kiểu 2023 (thêm ~40.000 tỷ dự phòng): giá trị ~35,5 nghìn, vẫn trên giá hiện tại. '
           'Chỉ khi thị trường trả giá thấp hơn mọi mức từng có (0,9 lần tài sản ròng) thì giá trị mới về đúng bằng giá hiện tại (~29,6 nghìn). '
           'Dấu hiệu cần lo: nợ xấu cộng nợ cần chú ý vượt 2,8% tổng cho vay.'),
        F=('8%', 'tỷ trọng tối đa trong danh mục mẫu', 'Tích cực — đủ chuẩn giải ngân, nhưng chỉ ở mức vừa',
           'CTG là mã duy nhất trong rổ 150 qua đủ bộ lọc giải ngân của NSI: rẻ nhất vài năm, lãi tốt, kịch bản xấu vẫn không lỗ. '
           'Vì nợ xấu đang tăng, NSI chỉ dành tối đa 8% danh mục (không phải 12%), và bán nếu giá đóng cửa dưới giá mua 15%. '
           'Xem lại sau báo cáo quý 4, chậm nhất 15/2/2027.'),
    ),
    'MBB': dict(
        A=('1,67%', 'tỷ lệ nợ xấu quý 3', 'Lãi tăng mạnh, nhưng nợ xấu cao hơn bản cũ ghi',
           'Lãi trước thuế 9 tháng 30.518 tỷ (+32%), khớp báo cáo. Sửa lại: nợ xấu (khoản vay khó đòi) là 1,67% chứ không phải 1,42% — '
           'tăng nhanh trong quý 3. Tiền ngân hàng để riêng phòng hờ chỉ còn đủ 85% số nợ xấu, từ 94% quý trước.',
           'ACBS 11/2026 · NSI đối chiếu'),
        B=('34%', 'tiền gửi không kỳ hạn', 'Ngân hàng chi phí vốn rẻ, nhưng đang cho vay nhanh hơn huy động',
           'MB có nhiều tiền gửi thanh toán (lãi gần 0%) nên biên lãi cao (4,2%). Nhưng năm nay cho vay tăng ~37%, gấp ba ngành, '
           'riêng bất động sản – xây dựng +71%; tiền huy động chỉ +17% — gần như toàn bộ tiền gửi đã được cho vay hết.'),
        C=('+25–30%', 'lãi 2026', 'Lãi năm nay gần như chắc, nhưng chưa có cú hích mới',
           'Kết quả 2026 tốt đã được giá phản ánh phần lớn. Trong 1–2 quý tới, điều quyết định là ngân hàng phải trích bao nhiêu tiền phòng hờ.'),
        D=('~24k', 'giá hợp lý sau điều chỉnh', 'Vẫn rẻ, nhưng không rẻ như bản cũ tính',
           'Giá đang ~1,15 lần giá trị sổ sách, dưới trung bình. Nếu chi phí xử lý nợ xấu 2027 cao như dự báo, giá hợp lý ~24 nghìn '
           '(+30%) thay vì 27 nghìn.'),
        E=('~16k', 'nếu nợ xấu tiếp tục tăng', 'Rủi ro chính: nợ xấu vượt 1,8%',
           'Nếu nợ xấu tăng như quý 3 thêm 2 quý, sẽ vượt 1,8% — mốc NSI coi là luận điểm sai. Khi đó giá có thể về ~16 nghìn (−15%).'),
        F=('Chưa', 'sẵn sàng giải ngân', 'Doanh nghiệp tốt, thời điểm chưa tốt',
           'Theo dõi. Chỉ mua khi quý 4 cho thấy nợ xấu mới chậm lại và tiền phòng hờ quay về ≥85%. Xem lại 15/2/2027.'),
    ),
    'SHB': dict(
        A=('82%', 'tiền phòng hờ / nợ xấu', 'Số liệu khớp; nợ cần chú ý đang tăng',
           'Lãi 4 quý gần nhất 13.658 tỷ, khớp báo cáo. Tiền ngân hàng để riêng phòng hờ đủ 82% số nợ xấu. '
           'Nhóm nợ "cần chú ý" (có thể thành nợ xấu) tăng lên 1,4%.', 'TCBS 11/2026 · NSI đối chiếu'),
        B=('Thấp', 'chi phí vận hành', 'Vận hành tiết kiệm, nhưng tiền huy động đắt',
           'SHB thuộc nhóm chi phí vận hành thấp nhất ngành. Điểm yếu là ít tiền gửi thanh toán, nên khi lãi tiết kiệm tăng thì biên lãi bị ép.'),
        C=('1 lần', 'lãi bán SHBFinance', 'Lãi quý 4 đẹp nhưng không lặp lại',
           'Quý 4 có khoản lãi bán công ty tài chính con — chỉ có một lần. Ngân hàng cũng đang phát hành thêm cổ phiếu (vốn lên hơn 58.000 tỷ), '
           'phần lãi mỗi cổ phiếu sẽ bị chia mỏng ~9%.'),
        D=('~14k', 'giá hợp lý NSI', 'Rẻ, nhưng không rẻ như bản cũ tính',
           'Giá đang 0,69 lần giá trị sổ sách — thấp nhất nhóm. Bản cũ giả định về 1,0 lần (+77%); NSI thấy 0,85 lần hợp lý hơn với ngân hàng '
           'có chi phí vốn cao → ~14 nghìn (+35–40%).'),
        E=('~8k', 'nếu nợ xấu bùng', 'Rủi ro: nợ cần chú ý chuyển thành nợ xấu',
           'Nếu tiền phòng hờ tụt dưới 75% nợ xấu, thị trường có thể định giá ~0,55 lần sổ sách → ~8 nghìn (−20%).'),
        F=('Chưa', 'sẵn sàng giải ngân', 'Rẻ thật, nhưng chờ quý 4 "sạch"',
           'Theo dõi. Mua khi lãi quý 4 (trừ khoản bán SHBFinance) vẫn tăng ≥15% và nợ cần chú ý giảm dưới 1,2%. Xem lại 15/2/2027.'),
    ),
    'TPB': dict(
        A=('57%', 'tiền phòng hờ / nợ xấu', 'Nợ xấu tăng, tiền phòng hờ lại giảm',
           'Quý 3 nợ xấu tăng thêm 750 tỷ lên 7.029 tỷ, nhưng tiền ngân hàng để riêng phòng hờ lại giảm 169 tỷ. '
           'Giờ chỉ đủ 57% số nợ xấu (trung bình ngành 75%).', 'BCTC Q3/2026 · NSI đối chiếu'),
        B=('Kém', 'chất lượng lợi nhuận', 'Lãi tăng một phần nhờ trích phòng hờ ít đi',
           'Lợi nhuận quý 3 đẹp hơn vì ngân hàng trích ít tiền phòng hờ, đúng lúc nợ xấu tăng — lợi nhuận "mượn" từ tương lai.'),
        C=('Không', 'cú hích', 'Chưa có lý do để giá đi lên',
           'Ngược lại, rủi ro là phải trích bù: để về mức trung bình ngành cần ~1.260 tỷ, khoảng 15% lãi cả năm.'),
        D=('Không', 'đủ cơ sở', 'Trông rẻ nhưng cái rẻ có lý do',
           'Giá 0,76 lần sổ sách. Bản cũ giả định lên 1,1 lần (+78%) — không hợp lý khi tiền phòng hờ mỏng như hiện tại.'),
        E=('~10k', 'nếu phải trích bù', 'Rủi ro: lợi nhuận 2027 bị cắt',
           'Nếu ngân hàng buộc phải trích bù, giá có thể về ~10 nghìn (−20%).'),
        F=('Loại', 'khỏi danh sách giải ngân', 'Không mua',
           'Chất lượng tài sản đang xấu đi và lợi nhuận phụ thuộc vào việc trích ít phòng hờ. Xem lại khi tiền phòng hờ về trên 70% nợ xấu.'),
    ),
    'MWG': dict(
        A=('0,2', 'lần: tiền thu về / lợi nhuận', 'Lãi kỷ lục khớp báo cáo — nhưng tiền thật về chậm',
           'Quý 3 lãi kỷ lục 3.521 tỷ, 9 tháng phần của cổ đông 9.111 tỷ (+84%), khớp báo cáo tài chính hợp nhất. '
           'Nhưng tiền thật thu về từ kinh doanh 9 tháng chỉ 3.044 tỷ (cùng kỳ 6.708 tỷ) vì hàng tồn kho tăng thêm ~8.000 tỷ. '
           'Khoảng 27% lợi nhuận là lãi tiền gửi, trái phiếu từ "kho tiền" ~59.800 tỷ, không phải từ bán hàng.',
           'BCTC hợp nhất Q3/2026 · Doanh nghiệp Kinh tế Xanh · Mekong ASEAN · vnfinance'),
        B=('86%', 'phần MWG còn giữ ở Điện Máy Xanh', 'Bán hàng lãi hơn, nhưng từ nay phải chia bớt cho cổ đông khác',
           'Cứ 100 đồng bán hàng, MWG giữ lại ~22 đồng sau giá vốn (năm trước ~19). Bách Hóa Xanh 9 tháng lãi 1.469 tỷ, cửa hàng mới mở có lãi. '
           'Điểm mới quan trọng: quý 3 Điện Máy Xanh bán cổ phần cho nhà đầu tư khác, MWG chỉ còn giữ ~86% (trước ~99%) — '
           'nên ~14% lợi nhuận của mảng lớn nhất từ nay thuộc về người khác.',
           'Thuyết minh BCTC Q3/2026 qua docnhanh, vnfinance'),
        F=('Chưa', 'đủ chuẩn giải ngân', 'Tích cực về giá, nhưng chưa đủ chuẩn giải ngân của NSI',
           'Giá rẻ so với lịch sử và lợi nhuận tăng mạnh là thật. Nhưng NSI chưa giải ngân vì hai điều: tiền thật về còn yếu so với lợi nhuận, '
           'và năm 2026 có thể là đỉnh tăng trưởng (2027 dự kiến chỉ +9%). Chờ báo cáo quý 4: hàng tồn kho phải giảm và tiền thu về phải bắt kịp lợi nhuận.'),
    ),
    'VNM': dict(
        A=('10%', 'lợi nhuận trích quỹ khen thưởng', 'Số khớp báo cáo — và đã trừ phần lợi nhuận không về cổ đông',
           'Báo cáo tài chính quý 3 (KPMG soát xét, ý kiến sạch): 9 tháng lãi 8.560 tỷ (+30%), tiền thu về 7.746 tỷ — lãi có tiền thật. '
           'Tiền mặt và tiền gửi trừ nợ vay còn ~18.500 tỷ. Lưu ý NSI đã sửa: VNM trích ~10% lợi nhuận vào quỹ khen thưởng, phúc lợi cho nhân viên '
           'trước khi chia cho cổ đông; bản cũ chưa trừ nên giá trị hợp lý bị tính cao hơn ~10%.',
           'BCTC hợp nhất Q3/2026 (bản gốc) · NSI đọc'),
        F=('Quan sát', '', 'Doanh nghiệp tốt, nhưng giá đã gần giá trị hợp lý',
           'Sau khi trừ quỹ khen thưởng, giá trị hợp lý ~57 nghìn, chỉ cao hơn giá hiện tại ~5%. '
           'Phần chắc chắn là cổ tức ~8%/năm; phần tăng giá cần lợi nhuận 2027 vượt mức đi ngang hiện dự kiến (giá sữa bột nguyên liệu tăng mạnh). '
           'NSI xem lại sau báo cáo quý 4.'),
    ),
}
