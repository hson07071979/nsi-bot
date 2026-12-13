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
        F=('≤29.700đ', 'giá mua tham khảo', 'Đã xác nhận — có thể mua',
           'Rẻ nhất vài năm, lãi tốt, và kể cả kịch bản xấu giá trị vẫn cao hơn giá hiện tại. Mua quanh hoặc dưới 29.700đ. '
           'Vì nợ xấu đang tăng nên không nên mua quá tay; nếu giá đóng cửa dưới 25.250đ (−15%) thì cắt lỗ. '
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
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Doanh nghiệp tốt, thời điểm chưa tốt',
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
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Rẻ thật, nhưng chờ quý 4 "sạch"',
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
        F=('Không mua', 'khuyến nghị hiện tại', 'Rủi ro lớn hơn mức rẻ',
           'Chất lượng tài sản đang xấu đi và lợi nhuận phụ thuộc vào việc trích ít phòng hờ. Xem lại khi tiền phòng hờ về trên 70% nợ xấu.'),
    ),
    'CTR': dict(
        A=('1,4 lần', 'tiền thu về / lợi nhuận', 'Lãi chắc, tiền về đủ', 'Lãi 4 quý gần nhất 669 tỷ, tiền thu thật từ kinh doanh 936 tỷ — lãi trên giấy đi kèm tiền thật.'),
        B=('Viettel', 'khách hàng chính', 'Xây và vận hành hạ tầng viễn thông', 'Công ty xây trạm phát sóng, vận hành mạng và cho thuê trạm, chủ yếu cho Viettel. Ổn định, nhưng phụ thuộc một khách hàng.'),
        C=('+9%', 'lãi 2027 dự kiến', 'Chưa có cú hích mới', 'Tăng trưởng đang chậm lại. Mốc cần xem: quý 4 (mùa cao điểm) và kế hoạch 2027.'),
        D=('~83k', 'giá hợp lý', 'Rẻ hơn lịch sử', 'Giá đang thấp hơn hầu hết thời gian trước đây so với lợi nhuận. Giá hợp lý ~83 nghìn (+35%).'),
        E=('~50k', 'nếu Viettel giảm đầu tư', 'Rủi ro: khách hàng lớn chậm chi', 'Nếu Viettel giãn đầu tư 5G, lãi đi ngang, giá có thể về ~50 nghìn (−18%).'),
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Tốt nhưng thiếu động lực', 'Theo dõi. Mua khi lãi quý 4 ≥200 tỷ và kế hoạch 2027 tăng ≥15%. Xem lại 15/2/2027.'),
    ),
    'FPT': dict(
        A=('~12%', 'tiền thu về / lợi nhuận 9 tháng', 'Lãi tăng, nhưng tiền thu về rất yếu',
           'Lãi 9 tháng 7.778 tỷ (+13%), quý 3 kỷ lục. Nhưng tiền thu thật từ kinh doanh chỉ ~950 tỷ — khách hàng trả chậm hơn. '
           'Doanh thu giảm từ quý 2 là do đổi cách ghi FPT Telecom, không phải kinh doanh sụt.', 'BCTC Q3/2026 · NSI đối chiếu'),
        B=('+3,7%', 'CNTT nước ngoài quý 3', 'Đầu tàu đang chậm lại', 'Mảng làm phần mềm cho khách nước ngoài là động lực chính, nhưng quý 3 chỉ tăng 3,7%; hợp đồng mới ký chỉ ngang doanh thu.'),
        C=('Quý 4', 'mốc kiểm tra', 'Chờ hợp đồng mới', 'Thị trường lo AI làm giảm nhu cầu thuê ngoài lập trình. Quý 4 cần hợp đồng mới ≥1,2 lần doanh thu để xóa nỗi lo này.'),
        D=('~69k', 'giá hợp lý', 'Rẻ nhất lịch sử — nhưng rẻ có lý do', 'Giá chỉ ~9 lần lợi nhuận, so với trung bình 19 lần. Nếu tăng trưởng giữ ~10%, giá hợp lý ~69 nghìn (+43%).'),
        E=('~38k', 'nếu nước ngoài đi ngang', 'Rủi ro: nỗi lo AI thành thật', 'Nếu mảng nước ngoài không tăng năm 2027, giá có thể về ~38 nghìn (−21%).'),
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Doanh nghiệp tốt, chờ bằng chứng', 'Mua khi quý 4 có hợp đồng mới ≥1,2 lần doanh thu và tiền thu về bắt kịp lợi nhuận. Xem lại 15/2/2027.'),
    ),
    'IDC': dict(
        A=('0,65 lần', 'tiền thu về / lợi nhuận', 'Lãi đi ngang, tiền về yếu', 'Lãi 4 quý 1.823 tỷ nhưng tiền thu thật chỉ 1.182 tỷ. Lãi khu công nghiệp ghi nhận theo đợt bàn giao nên lên xuống mạnh.'),
        B=('KCN', 'mảng chính', 'Cho thuê đất khu công nghiệp và bán điện', 'Thu tiền thuê đất theo từng đợt bàn giao; muốn tăng trưởng phải có khu mới được duyệt.'),
        C=('−4%', 'lãi 2026', 'Không có động lực tăng trưởng', 'Lãi 2026 giảm nhẹ, 2027 chỉ +2%. Chưa có khu công nghiệp mới để kỳ vọng.'),
        D=('~45k', 'giá hợp lý', 'Rẻ vừa phải nhưng không tăng trưởng', 'Giá hợp lý ~45 nghìn (+25%), nhưng phần tăng này chỉ đến từ thị trường trả giá cao hơn, không từ lãi tăng.'),
        E=('~27k', 'nếu bàn giao chậm', 'Rủi ro: lãi 2027 giảm', 'Nếu bàn giao đất chậm, lãi có thể giảm ~15%, giá về ~27 nghìn (−25%).'),
        F=('Không mua', 'khuyến nghị hiện tại', 'Chưa có lý do để mua', 'Xem lại khi có khu công nghiệp mới được duyệt hoặc hợp đồng thuê lớn.'),
    ),
    'VGC': dict(
        A=('1,1 lần', 'tiền thu về / lợi nhuận', 'Lãi có tiền thật đi kèm', 'Lãi 4 quý 1.795 tỷ, tiền thu thật 1.955 tỷ. Lãi theo quý lên xuống do ghi nhận khu công nghiệp theo đợt.'),
        B=('2 mảng', 'KCN + vật liệu xây dựng', 'Khu công nghiệp nuôi lãi, vật liệu xây dựng biên mỏng', 'Lãi chính từ cho thuê đất khu công nghiệp; mảng kính, gạch, sứ đi theo thị trường bất động sản và lãi mỏng.'),
        C=('+5%', 'lãi 2027 dự kiến', 'Năm 2027 chậm lại', 'Lãi 2026 tăng 22% nhưng 2027 dự kiến chỉ +5%.'),
        D=('~48k', 'giá hợp lý', 'Không còn rẻ nhiều', 'Giá hợp lý ~48 nghìn, chỉ cao hơn giá hiện tại ~22% — biên an toàn mỏng.'),
        E=('~33k', 'nếu vật liệu lỗ', 'Rủi ro: bất động sản trầm lắng', 'Nếu mảng vật liệu lỗ và khu công nghiệp chậm, giá có thể về ~33 nghìn (−16%).'),
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Tốt nhưng chưa đủ rẻ', 'Mua khi giá ≤35 nghìn hoặc kế hoạch 2027 tăng ≥15%. Xem lại 15/2/2027.'),
    ),
    'VPB': dict(
        A=('+47%', 'lãi trước thuế 9 tháng', 'Lãi tăng mạnh; cần xem thêm tiền phòng hờ',
           'Lãi trước thuế 9 tháng ~30.000 tỷ (+47%). Nợ xấu ngân hàng mẹ ~2%, cả tập đoàn (gồm FE Credit) dưới 3%. '
           'Số liệu tiền phòng hờ sẽ được cập nhật khi có báo cáo chi tiết.', 'Thông cáo VPBank Q3/2026 · NSI đối chiếu'),
        B=('FE Credit', 'công ty cho vay tiêu dùng', 'Ngân hàng lớn + công ty tài chính đang hồi phục', 'Lãi đến từ cho vay doanh nghiệp, cá nhân và FE Credit. FE Credit từng lỗ nặng, nay đã có lãi trở lại.'),
        C=('+26%', 'lãi 2027 dự kiến', 'Có động lực rõ', 'FE Credit hồi phục và tín dụng tăng giúp lãi 2027 dự kiến tăng thêm ~26%.'),
        D=('~27,5k', 'giá hợp lý NSI', 'Rẻ hơn hầu hết lịch sử', 'Giá đang thấp hơn gần như mọi thời điểm trước so với giá trị sổ sách. NSI tính thận trọng ~27,5 nghìn (+37%).'),
        E=('~17k', 'nếu FE Credit xấu lại', 'Rủi ro: cho vay tiêu dùng', 'Nếu nợ xấu cho vay tiêu dùng tăng lại, lãi 2027 đi ngang, giá có thể về ~17 nghìn (−15%).'),
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Ứng viên sáng giá, chờ kiểm nốt', 'Mua khi báo cáo cho thấy tiền phòng hờ đủ ≥60% nợ xấu và nợ cần chú ý không tăng. Xem lại 15/2/2027.'),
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
        F=('Chưa mua', 'khuyến nghị hiện tại', 'Giá hấp dẫn, nhưng chưa đến lúc mua',
           'Giá rẻ so với lịch sử và lợi nhuận tăng mạnh là thật. Nhưng chưa nên mua vì hai điều: tiền thật về còn yếu so với lợi nhuận, '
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
