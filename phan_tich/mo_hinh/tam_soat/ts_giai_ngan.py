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
    'ACB': {'A': ('~18.100 tỷ', 'lãi 4 quý', 'Ngân hàng chất lượng, chi phí phòng hờ đang tăng', 'Lãi 4 quý ~18.100 tỷ, khớp báo cáo. Tiền trích phòng hờ mỗi quý tăng rõ so với 2025 — nợ xấu toàn ngành đang tăng và ACB không ngoại lệ.'), 'B': ('Bán lẻ', 'khách hàng chính', 'Cho vay cá nhân và doanh nghiệp nhỏ có tài sản đảm bảo', 'Mô hình an toàn, nợ xấu thấp so với ngành, nhưng tăng trưởng chậm hơn các ngân hàng năng động.'), 'C': ('+11%', 'lãi 2027 dự kiến', 'Tăng đều, không có cú hích', 'Không có sự kiện riêng nào đẩy giá trong 1–2 quý tới.'), 'D': ('~25,5k', 'giá hợp lý', 'Rẻ hơn lịch sử', 'Giá thấp hơn gần như mọi thời điểm trước so với giá trị sổ sách. Giá hợp lý ~25,5 nghìn (+28%).'), 'E': ('~20k', 'nếu chi phí nợ xấu gấp đôi', 'Rủi ro thấp', 'Kể cả kịch bản xấu, giá chỉ về quanh mức hiện tại — cổ phiếu phòng thủ.'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'An toàn, nhưng có lựa chọn ngân hàng tốt hơn', 'Theo dõi như phương án dự bị trong nhóm ngân hàng. Xem lại 15/2/2027.')},
    'DHC': {'A': ('1,3 lần', 'tiền thu về / lợi nhuận', 'Lãi tốt, tiền về đủ', 'Lãi 4 quý 599 tỷ, tiền thu thật 767 tỷ. Nhưng lãi quý 3 (149 tỷ) thấp hơn quý 2 (178 tỷ).'), 'B': ('Giấy', 'bao bì công nghiệp', 'Làm giấy và thùng carton', 'Bán cho doanh nghiệp xuất khẩu đóng gói hàng; lãi theo giá giấy và đơn hàng xuất khẩu.'), 'C': ('+8%', 'lãi 2027 dự kiến', 'Phần tăng mạnh đã qua', 'Năm 2026 lãi +60% nhờ nhà máy mới chạy đủ công suất; 2027 chỉ còn +8%.'), 'D': ('~45k', 'giá hợp lý', 'Rẻ', 'Giá chỉ ~7 lần lợi nhuận, thấp hơn hầu hết lịch sử. Giá hợp lý ~45 nghìn (+30%).'), 'E': ('~27k', 'nếu giá giấy giảm', 'Rủi ro: giá giấy', 'Nếu giá giấy giảm, lãi có thể giảm ~30%, giá về ~27 nghìn (−22%).'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Rẻ nhưng đà tăng chững', 'Mua khi lãi quý 4 quay lại ≥170 tỷ hoặc giá ≤30 nghìn. Xem lại 15/2/2027.')},
    'GEE': {'A': ('0,33 lần', 'tiền thu về / lợi nhuận', 'Lãi tăng, tiền về chậm', 'Lãi 4 quý ~2.600 tỷ (đã bỏ khoản lãi bất thường năm ngoái), nhưng tiền thu thật chỉ ~870 tỷ — khách hàng nợ nhiều.'), 'B': ('Cáp điện', 'sản phẩm chính', 'Dây cáp và thiết bị điện', 'Bán cho các dự án lưới điện và xây dựng; lãi phụ thuộc giá đồng nguyên liệu.'), 'C': ('+35%', 'doanh thu quý 2–3', 'Nhu cầu lưới điện mạnh', 'Đầu tư lưới điện giúp doanh thu tăng mạnh; lãi 2027 dự kiến +16%.'), 'D': ('~72,5k', 'giá hợp lý', 'Không rẻ', 'Giá hợp lý ~72,5 nghìn, chỉ cao hơn giá hiện tại ~23%.'), 'E': ('~45k', 'nếu giá đồng tăng', 'Rủi ro: biên lãi bị ép', 'Nếu giá đồng tăng mạnh mà không chuyển được vào giá bán, giá có thể về ~45 nghìn (−24%).'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Tăng trưởng thật, nhưng chờ tiền về', 'Mua khi 2 quý liên tiếp tiền thu về ≥ lợi nhuận, hoặc giá ≤52 nghìn. Xem lại 15/2/2027.')},
    'HAH': {'A': ('1,6 lần', 'tiền thu về / lợi nhuận', 'Lãi chắc, nhiều tiền mặt', 'Lãi 4 quý 1.309 tỷ, tiền thu thật 2.101 tỷ.'), 'B': ('Tàu biển', 'vận tải container', 'Chở container và cho thuê tàu', 'Lãi theo giá cước và giá cho thuê tàu — lên xuống theo chu kỳ.'), 'C': ('−3%', 'lãi 2027 dự kiến', 'Đang ở đỉnh chu kỳ', 'Giá thuê tàu đang cao; 2027 dự kiến lãi giảm.'), 'D': ('~54k', 'giá hợp lý', 'Trông rẻ — nhưng đó là lãi đỉnh', 'Giá chỉ ~8 lần lợi nhuận, nhưng lợi nhuận đang ở đỉnh nên cái rẻ này dễ đánh lừa.'), 'E': ('~33k', 'nếu giá thuê tàu về bình thường', 'Rủi ro: chu kỳ quay đầu', 'Nếu giá thuê tàu về trung bình, lãi giảm ~30%, giá có thể về ~33 nghìn (−28%).'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Không mua ở đỉnh chu kỳ', 'Xem lại khi giá cước đã điều chỉnh xong.')},
    'VCP': {'A': ('1,6 lần', 'tiền thu về / lợi nhuận', 'Lãi tốt nhờ năm nhiều nước', 'Lãi 4 quý 701 tỷ, tiền thu thật 1.151 tỷ. Quý 3 lãi cao nhất nhờ mưa nhiều.'), 'B': ('Thủy điện', 'mảng chính', 'Bán điện cho EVN', 'Sản lượng phụ thuộc lượng mưa từng năm; giá bán theo hợp đồng.'), 'C': ('−26%', 'lãi 2027 dự kiến', 'Năm sau ít nước hơn', '2026 là năm nước tốt (+80%); 2027 dự kiến giảm 26%.'), 'D': ('~45k', 'giá hợp lý', 'Rẻ trên giấy', 'Giá hợp lý ~45 nghìn, nhưng phải giả định thị trường chấp nhận trả giá cao cho một năm lãi giảm.'), 'E': ('~25k', 'nếu năm khô hạn', 'Rủi ro: thời tiết', 'Nếu năm 2027 khô hạn, lãi có thể giảm ~45%, giá về ~25 nghìn (−25%).'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Mua thủy điện năm nước đỉnh là mua đỉnh', 'Xem lại khi bước vào năm ít nước và giá đã điều chỉnh.')},
    'ACV': {'A': ('1,1 lần', 'tiền thu về / lợi nhuận', 'Lãi có tiền thật, nhưng đang đi xuống', 'Lãi 4 quý ~10.560 tỷ, tiền thu thật ~12.000 tỷ. Lãi quý 3 thấp nhất 2 năm.'), 'B': ('Sân bay', 'độc quyền', 'Khai thác các cảng hàng không', 'Thu phí hành khách, hạ cánh, cho thuê mặt bằng — vị thế độc quyền.'), 'C': ('−10%', 'lãi 2027 dự kiến', 'Sân bay Long Thành: tốt về lâu dài, đè lãi ngắn hạn', 'Khi Long Thành vận hành, chi phí khấu hao và lãi vay tăng trước, doanh thu đến sau — lãi 2026–2027 giảm.'), 'D': ('~42k', 'giá hợp lý', 'Không rẻ khi lãi đang giảm', 'Giá hợp lý ~42 nghìn (+19%), nhưng phải trả ~17 lần lợi nhuận cho 2 năm lãi giảm.'), 'E': ('~30k', 'nếu Long Thành chậm khai thác', 'Rủi ro: lãi giảm sâu hơn', 'Nếu khai thác chậm, lãi 2027 có thể giảm 20%, giá về ~30 nghìn (−15%).'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Chờ qua giai đoạn chi phí đầu', 'Xem lại khi lãi theo quý ngừng giảm.')},
    'VCB': {'A': ('~9.000 tỷ', 'lãi lõi mỗi quý', 'Lãi ổn định, đang trích mạnh tiền phòng hờ', 'Lãi cốt lõi ~9.000 tỷ mỗi quý. Quý 3 ngân hàng trích 6.184 tỷ phòng hờ (gấp nhiều lần bình thường) — dùng lãi để dọn rủi ro sớm.'), 'B': ('Tốt nhất', 'chất lượng ngân hàng', 'Ngân hàng an toàn nhất ngành', 'Nhiều tiền gửi thanh toán, chi phí vốn thấp nhất; biên lãi hồi phục trong khi ngành giảm.'), 'C': ('+13%', 'lãi 2027 dự kiến', 'Năm 2027 "sạch" hơn', 'Trích phòng hờ sớm giúp lãi các năm sau ít bị bất ngờ.'), 'D': ('~62k', 'giá hợp lý', 'Thấp nhất lịch sử, vẫn đắt nhất nhóm', 'Giá hợp lý ~62 nghìn (+28%).'), 'E': ('~49k', 'kịch bản xấu', 'Rủi ro rất thấp', 'Kịch bản xấu giá vẫn quanh mức hiện tại — cổ phiếu phòng thủ tốt nhất nhóm.'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'An toàn nhất, nhưng tiềm năng tăng thấp hơn lựa chọn khác', 'Theo dõi. Xem lại 15/2/2027.')},
    'VVS': {'A': ('~790 tỷ', 'lãi 4 quý', 'Lãi tăng vọt năm nay', 'Lãi 4 quý ~790 tỷ, tiền thu thật tốt; nhưng quý 3 tiền thu về âm.'), 'B': ('Xe tải', 'phân phối', 'Bán xe tải, xe chuyên dụng', 'Nhu cầu theo đầu tư công và xây dựng — lên xuống theo chu kỳ.'), 'C': ('−31%', 'lãi 2027 dự kiến', 'Năm nay là đỉnh', '2026 lãi +172%, 2027 dự kiến giảm 31%.'), 'D': ('~70k', 'giá hợp lý', 'Rẻ trên lãi đỉnh — dễ đánh lừa', 'Giá chỉ ~5 lần lợi nhuận, nhưng là lợi nhuận đỉnh.'), 'E': ('~45k', 'khi chu kỳ đi xuống', 'Rủi ro: lãi giảm nhanh', 'Giá có thể về ~45 nghìn (−20%).'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Không mua ở đỉnh chu kỳ', 'Xem lại khi lãi đã giảm và giá điều chỉnh.')},
    'NAB': {'A': ('~4.930 tỷ', 'lãi 4 quý', 'Lãi tăng đều', 'Lãi 4 quý ~4.930 tỷ, khớp báo cáo; tiền trích phòng hờ lên xuống thất thường.'), 'B': ('Nhỏ', 'quy mô ngân hàng', 'Ngân hàng tầm nhỏ', 'Chi phí huy động cao hơn ngân hàng lớn; dễ bị ảnh hưởng khi nợ xấu doanh nghiệp nhỏ tăng.'), 'C': ('+8%', 'lãi 2027 dự kiến', 'Không có cú hích', 'Tăng trưởng chậm lại trong 2027.'), 'D': ('~13,7k', 'giá hợp lý (thận trọng)', 'Không đủ rẻ', 'Với mức giá thị trường thường trả cho ngân hàng nhỏ, giá hợp lý ~13,7 nghìn — chỉ cao hơn giá hiện tại ~11%.'), 'E': ('~10,5k', 'nếu nợ xấu tăng', 'Rủi ro: nợ doanh nghiệp nhỏ', 'Giá có thể về ~10,5 nghìn (−15%).'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Tiềm năng tăng chưa đủ', 'Xem lại 15/2/2027.')},
    'PVT': {'A': ('2,4 lần', 'tiền thu về / lợi nhuận', 'Lãi tốt, tiền về dồi dào', 'Lãi 4 quý ~1.540 tỷ, tiền thu thật ~3.660 tỷ.'), 'B': ('Tàu dầu', 'vận tải', 'Chở dầu, khí bằng tàu', 'Giá cước theo tình hình địa chính trị và cung tàu.'), 'C': ('−14%', 'lãi 2027 dự kiến', 'Cước đã qua đỉnh', 'Quý 2/2026 là đỉnh cước; 2027 dự kiến lãi giảm.'), 'D': ('~22k', 'giá hợp lý', 'Biên an toàn mỏng', 'Giá hợp lý ~22 nghìn, chỉ cao hơn ~18% — và tính trên lãi đỉnh.'), 'E': ('~14k', 'nếu cước về bình thường', 'Rủi ro: cước giảm', 'Giá có thể về ~14 nghìn (−24%).'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Không mua ở đỉnh cước', 'Xem lại khi cước đã hạ nhiệt.')},
    'VIB': {'A': ('+50%', 'tiền phòng hờ quý 3 so với trước', 'Lãi ổn, nhưng phải trích phòng hờ nhiều hơn', 'Lãi 4 quý ~7.700 tỷ. Quý 3 ngân hàng trích phòng hờ cao hơn ~50% so với các quý trước — nợ xấu cho vay cá nhân đang tăng.'), 'B': ('Bán lẻ', 'khách hàng chính', 'Cho vay mua nhà, mua xe, thẻ tín dụng', 'Nhóm khách cá nhân chịu ảnh hưởng nhiều khi lãi suất cao.'), 'C': ('+13%', 'lãi 2027 dự kiến', 'Tăng đều, chưa có cú hích', 'Không có sự kiện riêng trong 1–2 quý tới.'), 'D': ('~14,7k', 'giá hợp lý (thận trọng)', 'Không đủ rẻ khi nợ xấu tăng', 'Bản cũ tính +39%; với mức giá hợp lý hơn cho ngân hàng đang tăng nợ xấu, tiềm năng chỉ ~14%.'), 'E': ('~11,5k', 'nếu nợ xấu tiếp tục tăng', 'Rủi ro: nợ cá nhân', 'Giá có thể về ~11,5 nghìn (−11%).'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Chờ nợ xấu chững lại', 'Xem lại 15/2/2027.')},
    'ANV': {'A': ('0,64 lần', 'tiền thu về / lợi nhuận', 'Lãi giảm, tiền về yếu', 'Lãi 2026 dự kiến giảm 25%; tiền thu thật chỉ bằng ~2/3 lãi.'), 'B': ('Cá tra', 'xuất khẩu', 'Nuôi và xuất khẩu cá tra', 'Lãi phụ thuộc giá bán ra nước ngoài và chính sách thuế của Mỹ.'), 'C': ('−4%', 'lãi 2027 dự kiến', 'Không có động lực', 'Năm 2027 lãi tiếp tục đi xuống nhẹ.'), 'D': ('~20k', 'giá hợp lý', 'Rẻ không đủ bù lãi giảm', 'Giá hợp lý ~20 nghìn (+22%) nhưng lãi đang giảm hai năm liền.'), 'E': ('~13k', 'nếu giá cá giảm tiếp', 'Rủi ro: giá xuất khẩu', 'Giá có thể về ~13 nghìn (−20%).'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Lãi đang đi xuống', 'Xem lại khi lãi quý tăng trở lại.')},
    'HPG': {'A': ('+95%', 'lãi 9 tháng', 'Lãi gần gấp đôi — một phần không lặp lại', 'Lãi 9 tháng 23.582 tỷ nhờ nhà máy Dung Quất 2. Khoảng 4.100 tỷ lãi quý 1 đến từ hoạt động ngoài sản xuất, chỉ có một lần. Tiền thu về khớp lãi.'), 'B': ('Thép', 'số 1 Việt Nam', 'Nhà sản xuất thép lớn nhất', 'Lãi theo sản lượng và chênh lệch giá thép – quặng – than.'), 'C': ('Hết', 'công suất mới 2027', 'Động lực tăng trưởng đã chạy hết', 'Dung Quất 2 đã chạy 90–95% công suất; năm 2027 không còn sản lượng mới.'), 'D': ('Đỉnh', 'biên lãi', 'Biên lãi đang ở vùng cao của chu kỳ', 'Giá hiện tại đã phản ánh năm 2026 rất tốt.'), 'E': ('−20%', 'nếu giá thép hạ', 'Rủi ro: chu kỳ thép quay đầu', 'Nếu giá thép giảm, lãi 2027 có thể giảm ~20% và giá cổ phiếu giảm tương ứng.'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Doanh nghiệp tốt, thời điểm không tốt', 'Xem lại khi giá điều chỉnh và có kế hoạch công suất mới.')},
    'TNG': {'A': ('0,14 lần', 'tiền thu về / lợi nhuận', 'Lãi tăng nhưng gần như không có tiền về', 'Lãi 4 quý ~475 tỷ nhưng tiền thu thật chỉ ~68 tỷ — tiền nằm ở hàng tồn kho và khoản khách nợ.'), 'B': ('Dệt may', 'xuất khẩu', 'May gia công cho thương hiệu nước ngoài', 'Biên lãi mỏng, vay nợ nhiều; đơn hàng theo sức mua Mỹ, châu Âu.'), 'C': ('+12%', 'lãi 2027 dự kiến', 'Đơn hàng ổn', 'Lãi tăng đều, chưa có cú hích lớn.'), 'D': ('~25,6k', 'giá hợp lý', 'Rẻ trên giấy', 'Giá chỉ ~6 lần lợi nhuận; giá hợp lý ~25,6 nghìn — nhưng chỉ đúng nếu lãi chuyển thành tiền.'), 'E': ('−25%', 'nếu đơn hàng giảm', 'Rủi ro: vay nhiều, biên mỏng', 'Đơn hàng giảm sẽ ăn mạnh vào lãi vì chi phí vay cố định.'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Chờ tiền về bắt kịp lãi', 'Mua khi 2 quý liên tiếp tiền thu về ≥ lợi nhuận.')},
    'VRE': {'A': ('Âm', 'tiền thu về 4 quý', 'Lãi trên giấy, tiền thật âm', 'Lãi 4 quý ~7.400 tỷ nhưng tiền thu thật từ kinh doanh lại âm — bất thường với công ty cho thuê trung tâm thương mại.'), 'B': ('TTTM', 'cho thuê', 'Cho thuê trung tâm thương mại Vincom', 'Thu tiền thuê đều đặn — vì vậy dòng tiền âm là điểm cần giải thích.'), 'C': ('+5%', 'lãi 2027 dự kiến', 'Lãi đi ngang', 'Lãi 2026 không tăng, 2027 tăng nhẹ.'), 'D': ('~29k', 'giá hợp lý', 'Rẻ, nhưng chưa tin được', 'Giá hợp lý ~29 nghìn (+25%) chỉ đúng khi dòng tiền bình thường trở lại.'), 'E': ('−20%', 'nếu dòng tiền tiếp tục âm', 'Rủi ro: tiền đi đâu', 'Nếu tiền tiếp tục chảy sang giao dịch nội bộ tập đoàn, giá có thể giảm ~20%.'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Dòng tiền chưa rõ', 'Xem lại khi tiền thu về dương trở lại.')},
    'BMP': {'A': ('0,58 lần', 'tiền thu về / lợi nhuận', 'Lãi ổn, tiền về chậm hơn', 'Lãi 4 quý ~1.250 tỷ; tiền thu thật bằng ~60% lãi.'), 'B': ('Ống nhựa', 'đầu ngành', 'Sản xuất ống nhựa xây dựng', 'Biên lãi cao nhờ giá nguyên liệu nhựa thấp; trả cổ tức cao.'), 'C': ('+2%', 'lãi 2027 dự kiến', 'Không tăng trưởng', 'Lãi gần như đi ngang.'), 'D': ('~156k', 'giá hợp lý', 'Giá đã hợp lý', 'Giá hợp lý chỉ cao hơn giá hiện tại ~20%.'), 'E': ('−20%', 'nếu giá nhựa tăng', 'Rủi ro: biên lãi', 'Giá nguyên liệu tăng sẽ ép biên lãi đang ở mức cao.'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Cổ phiếu cổ tức, không phải cổ phiếu tăng trưởng', 'Phù hợp người cần cổ tức, không phải để kỳ vọng tăng giá.')},
    'CSV': {'A': ('+73%', 'lãi 2026', 'Năm 2026 đột biến', 'Lãi tăng mạnh, quý 2 là đỉnh; tiền thu về gần bằng lãi.'), 'B': ('Hóa chất', 'cơ bản', 'Sản xuất xút, axit, hóa chất công nghiệp', 'Lãi theo giá bán hóa chất.'), 'C': ('−8%', 'lãi 2027 dự kiến', 'Năm sau giảm', 'Lãi 2027 dự kiến giảm.'), 'D': ('~25,5k', 'giá hợp lý', 'Biên an toàn mỏng', 'Chỉ cao hơn giá hiện tại ~20%, tính trên lãi đỉnh.'), 'E': ('−20%', 'nếu giá hóa chất hạ', 'Rủi ro: chu kỳ', 'Giá có thể giảm ~20%.'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Không mua ở đỉnh', 'Xem lại khi giá điều chỉnh.')},
    'DPG': {'A': ('1,3 lần', 'tiền thu về / lợi nhuận', 'Lãi tăng, tiền về đủ', 'Lãi 4 quý ~420 tỷ; tiền thu thật khá, dù có quý âm.'), 'B': ('3 mảng', 'xây dựng – điện – bất động sản', 'Xây dựng hạ tầng là chính', 'Hưởng lợi đầu tư công; thêm thủy điện và dự án bất động sản ở Quảng Ngãi.'), 'C': ('+9%', 'lãi 2027 dự kiến', 'Tăng chậm lại', '2026 +41%, 2027 chỉ +9%.'), 'D': ('~36k', 'giá hợp lý', 'Rẻ vừa phải', 'Giá hợp lý ~36 nghìn (+24%).'), 'E': ('~25k', 'nếu giải ngân chậm', 'Rủi ro: đầu tư công chậm', 'Giá có thể về ~25 nghìn (−15%).'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Chưa đủ rẻ', 'Mua khi giá ≤30 nghìn. Xem lại 15/2/2027.')},
    'MSN': {'A': ('0,13 lần', 'tiền thu về / lợi nhuận', 'Lãi tăng vọt nhưng tiền về rất ít', 'Lãi quý 3 gấp 3 lần, nhưng tiền thu thật 4 quý chỉ ~1.300 tỷ so với lãi ~9.500 tỷ.'), 'B': ('3 trụ cột', 'tiêu dùng – bán lẻ – kim loại', 'Hàng tiêu dùng, siêu thị và khai khoáng', 'Masan Consumer (nước mắm, mì), WinMart (siêu thị) và mỏ vonfram.'), 'C': ('Vonfram', 'nguồn lãi đột biến', 'Phần lớn lãi tăng đến từ giá kim loại kỷ lục', 'Giá vonfram khó giữ mãi; phần đáng tin là tiêu dùng (+16%) và siêu thị (lãi +86%).'), 'D': ('Chưa', 'đánh giá được', 'Giá hợp lý phụ thuộc lãi bền vững', 'Phải bỏ phần lãi kim loại đột biến mới biết giá có rẻ thật không.'), 'E': ('Nợ vay', 'cao', 'Rủi ro: giá kim loại giảm + nợ nhiều', 'Nếu giá vonfram hạ, lãi giảm mạnh trong khi nợ vẫn cao.'), 'F': ('Chưa mua', 'khuyến nghị hiện tại', 'Mảng tiêu dùng tốt, lãi năm nay bị thổi phồng', 'Xem lại 15/2/2027.')},
    'PVP': {'A': ('+90%', 'lãi 2026', 'Lãi tăng vọt nhờ cước', 'Lãi năm nay gần gấp đôi; tiền thu về dồi dào.'), 'B': ('Tàu', 'vận tải dầu khí', 'Chở dầu, khí bằng tàu', 'Giá cước theo địa chính trị.'), 'C': ('−15%', 'lãi 2027 dự kiến', 'Cước đã qua đỉnh', 'Năm 2027 lãi dự kiến giảm.'), 'D': ('~20k', 'giá hợp lý', 'Rẻ trên lãi đỉnh', 'Giá hợp lý ~20 nghìn (+24%) nhưng tính trên lợi nhuận đỉnh.'), 'E': ('−25%', 'nếu cước về bình thường', 'Rủi ro: cước giảm', 'Giá có thể giảm ~25%.'), 'F': ('Không mua', 'khuyến nghị hiện tại', 'Không mua ở đỉnh cước', 'Xem lại khi cước đã hạ nhiệt.')},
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
