# -*- coding: utf-8 -*-
"""Đợt 7 (Claude, 11/12/2026): MBS, PET, CTS, FRT, ABB, VPL, DCM, DBC, PLX, NLG, REE, HUT."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

CK_TT = ('Liên tục', 'rui_ro', 'Thanh khoản thị trường thấp', 'Lãi tiết kiệm cao hút tiền khỏi cổ phiếu; môi giới và tự doanh nhạy nhất.', 'GTGD HOSE', 3)
BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
HEO = ('Liên tục', 'rui_ro', 'Giá heo hơi', 'Tháng 10/2026 heo hơi về 46–49 nghìn đ/kg, sát hòa vốn ngành; quý 3 bình quân thịt heo 56.100 đ/kg (−11% so quý 2).', 'giá heo hơi', 3)
SPECS = [
 dict(ma='MBS', ten='Công ty Cổ phần Chứng khoán MB', nganh='Chứng khoán', loai='dn', dg='pb', pb=(1.0, 1.25, 1.5), chia=0.3, g=(-0.1, 0.08, 0.2), db=(-3, 0, 2),
      tieu_de='Lợi nhuận đều ~300 tỷ/quý, vốn vay ngân hàng trong nước hưởng lợi khi lãi suất hạ', cat=[CK_TT,
      ('Liên tục', 'catalyst', 'Chi phí vốn giảm', 'Nguồn vay gần như toàn bộ từ ngân hàng trong nước — hưởng lợi trực tiếp khi lãi suất hạ.', 'chi phí lãi vay')],
      sai=['ROE 4 quý dưới 11%.'], nguon=[('Elibook — chi phí vốn CTCK', 'https://elibook.vn/2026/10/24/tcx-ban-trai-phieu-gap-2-4-lan-ma-chi-loi-them-30-ky-luc-dang-chay-bang-san-luong/')]),
 dict(ma='PET', ten='Tổng Công ty Cổ phần Dịch vụ Tổng hợp Dầu khí (Petrosetco)', nganh='Phân phối', loai='dn', pe=(11, 14, 17), g=(0.0, 0.08, 0.15), db=(-0.2, 0, 0.2),
      tieu_de='Doanh thu phân phối ~7.000 tỷ/quý nhưng lãi ~70 tỷ — P/E 26 là đắt cho biên 1%',
      cat=[('Liên tục', 'hai_chieu', 'Chu kỳ điện thoại, laptop', 'Phân phối thiết bị chiếm phần lớn doanh thu; biên rất mỏng.', 'doanh thu phân phối')], sai=['LN cổ đông quý dưới 50 tỷ.'], nguon=[]),
 dict(ma='CTS', ten='Công ty Cổ phần Chứng khoán Ngân hàng Công Thương', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.9, 1.2, 1.5), chia=0.3, g=(-0.2, 0.05, 0.2), db=(-5, 0, 3),
      tieu_de='Lợi nhuận quý 3 chỉ 5 tỷ, ROE 4% — P/B 2 không có lợi nhuận đi kèm', cat=[CK_TT], sai=['LN quý âm.'], nguon=[]),
 dict(ma='FRT', ten='Công ty Cổ phần Bán lẻ Kỹ thuật số FPT', nganh='Bán lẻ dược và thiết bị', loai='dn', pe=(14, 17, 20), g=(0.15, 0.22, 0.3), db=(-0.5, 0, 0.3),
      tieu_de='Long Châu gánh ~85% lợi nhuận, LNTT 9 tháng +114% — ở P/E 17 cho 2027, dư địa chỉ còn ~12%',
      ld=[('+114%', 'LNTT 9 tháng', 'Long Châu tăng trưởng, FPT Shop có lãi lại',
           'Q3 doanh thu 17.530 tỷ (+34%), LNST 559 tỷ (+110%), LN cổ đông 440 tỷ (+101%) — vượt dự phóng VDSC (393 tỷ). 9 tháng LNTT 1.724 tỷ (+114%). '
           'Long Châu 9 tháng 33.408 tỷ (+35%), 69% doanh thu, ~85% lợi nhuận; 2.741 nhà thuốc, 244 trung tâm tiêm chủng, ~1,3 tỷ đ/nhà thuốc/tháng. FPT Shop 622 cửa hàng, có lãi lại.',
           '24hmoney · BBW · VNReview · The Leader')],
      cat=[('Quý 4/2026', 'catalyst', 'iPhone mới và mùa tiêm chủng', 'Q4 thường mạnh với FPT Shop; tiêm chủng là mảng biên cao.', 'KQKD Q4'),
           ('Liên tục', 'rui_ro', 'Lợi nhuận chia cho cổ đông thiểu số', 'Long Châu có cổ đông thiểu số; LN cổ đông thấp hơn LNST hợp nhất ~20%.', 'LN cổ đông/LNST', 2)],
      bay='Biên Long Châu đang ở mức cao mới sau giai đoạn mở rộng; FPT Shop hồi từ đáy. Mô hình giữ biên 2026E và dùng P/E 17 dưới trung vị 34.',
      sai=['Doanh thu Long Châu quý tăng dưới 20%.'], nguon=[('BBW — Q3 nhờ biên gộp', 'https://bbw.vn/frt-quy-iii-loi-nhuan-gap-doi-nho-bien-gop-61346.html'),
                                                    ('24hmoney — Long Châu 85% LN', 'https://24hmoney.vn/posts/-c55a2862193.html')]),
 dict(ma='ABB', ten='Ngân hàng TMCP An Bình (ABBank)', nganh='Ngân hàng', loai='nh', g=(0.05, 0.15, 0.22), dp=(1.6, 1.15, 0.9), coe=(0.195, 0.18, 0.165),
      tieu_de='LNTT 9 tháng +87%, đạt 96% kế hoạch — nhưng nợ xấu tăng 92% từ đầu năm và dự phòng giảm',
      ld=[('+91,6%', 'nợ xấu từ đầu năm', 'Lợi nhuận tăng nhanh, rủi ro tăng nhanh hơn',
           'LNTT 9 tháng 4.301 tỷ (+87%), 96% kế hoạch; LNST Q3 1.028 tỷ (cùng kỳ 499 tỷ), thu nhập lãi Q3 +31%, CIR 33% → 27%. '
           'Nợ xấu 1.910 tỷ (0,80%), tăng 91,6% từ đầu năm khi tín dụng +18,2%; lợi nhuận Q3 có phần từ dự phòng giảm. Moody\'s nâng lên B1. Đang chuẩn bị chuyển sàn.',
           '24hmoney · VNBA · Tiền Phong')],
      cat=[           ('Liên tục', 'rui_ro', 'Nợ xấu tăng từ nền thấp', 'Nợ xấu gần gấp đôi trong 9 tháng; trích lập bù sẽ cắt lợi nhuận.', 'nợ xấu, dự phòng', 2)],
      sai=['Nợ xấu vượt 1,5%.', 'Lợi nhuận quý dựa chủ yếu vào hoàn nhập.'],
      nguon=[('24hmoney — nợ xấu +91,6%', 'https://24hmoney.vn/news/abbank-lai-truoc-thue-9-thang-tang-87-no-xau-chiem-0-8-c26a2853680.html'),
             ('VNBA — 9 tháng', 'https://vnba.org.vn/vi/abbank--loi-nhuan-truoc-thue-9-thang-dat-4-301-ty-dong--ty-le-no-xau-0-80-24018.htm')]),
 dict(ma='VPL', ten='Công ty Cổ phần Vinpearl', nganh='Du lịch, khách sạn', loai='dn', pe=(14, 18, 22), g=(0.05, 0.12, 0.2), db=(-2, 0, 2),
      tieu_de='LNST 9 tháng ×6,6 nhưng phần lớn từ thu nhập tài chính — P/E ~50 vẫn đắt so với lợi nhuận vận hành',
      ld=[('2.829', 'tỷ LNST 9 tháng (×6,6)', 'Lãi tăng mạnh, nguồn lãi cần xem kỹ',
           'Q3 doanh thu 3.892 tỷ (+26%), LNST 649 tỷ (+283%); 9 tháng doanh thu 10.686 tỷ (+19%), LNST 2.829 tỷ, đạt 94% kế hoạch 3.000 tỷ. '
           'Một phần đáng kể lợi nhuận đến từ lãi tiền gửi, cho vay trong hệ sinh thái. Tổng tài sản tăng >42.000 tỷ trong 9 tháng (129.009 tỷ). Vingroup dùng cổ phiếu VPL làm tài sản bảo đảm trái phiếu quốc tế.',
           'Viettimes · 24hmoney · Znews · Báo Pháp Luật')],
      cat=[('Liên tục', 'catalyst', 'Khách quốc tế tăng', 'VNDS kỳ vọng công suất phòng 70–73% và giá phòng +12–13% trong 2026–2027.', 'công suất, ADR'),
           ('Liên tục', 'rui_ro', 'Giao dịch bên liên quan', 'Thu nhập tài chính từ cho vay trong hệ sinh thái Vingroup; cổ phiếu VPL được cầm cố cho trái phiếu của công ty mẹ.', 'thuyết minh bên liên quan', 2)],
      sai=['LN vận hành (trước thu nhập tài chính) quý âm.'],
      nguon=[('Viettimes — Q3', 'https://viettimes.vn/chuoi-nghi-duong-cua-ong-pham-nhat-vuong-bo-tui-hon-10-ty-dong-moi-ngay-post207678.html'),
             ('Znews — Q3, trái phiếu Vingroup', 'https://znews.vn/vinpearl-lai-lon-post1693131.html')]),
 dict(ma='DCM', quy_ktpl=0.12,  # quỹ KTPL: EPS công bố 2024–2025 ≈ 0,87–0,89 LN/cp
      ten='Công ty Cổ phần Phân bón Dầu khí Cà Mau', nganh='Phân bón', loai='dn', pe=(7, 9, 11), g=(-0.25, -0.1, 0.05), db=(-8, -4, 0),
      tieu_de='Giá urê đưa lợi nhuận 9 tháng +50% — nhưng biên quý 3 đã thu hẹp và cổ phiếu từng giảm 31% từ đỉnh',
      ld=[('2.285', 'tỷ LNST 9 tháng (+49,6%)', 'Chu kỳ giá urê',
           'Q2 LNST 1.067 tỷ (cao nhất 10 quý), biên gộp 29,8%; Q3 doanh thu 5.742 tỷ (+92%) nhưng LNST 430 tỷ, biên gộp thu hẹp, chi phí tài chính ×5. '
           'Công ty nâng kế hoạch LNTT 2026 lên 2.419 tỷ (+83%). Xuất khẩu urê +95%. TCBS: phần lớn thành quả đến từ chu kỳ giá, Trung Quốc mở lại xuất khẩu là rủi ro cung.',
           'Báo Pháp Luật · TCBS · Stockbiz · Mekong ASEAN')],
      cat=[('Liên tục', 'rui_ro', 'Giá urê quay đầu', 'Trung Quốc mở lại xuất khẩu, giá khí đầu vào cao — biên co lại.', 'giá urê Trung Đông', 3)],
      bay='Đúng bẫy đỉnh chu kỳ: P/E 5,6 trên lợi nhuận đỉnh. Mô hình hạ biên gộp 2027 4 điểm và doanh thu −10%.', sai=['Biên gộp quý dưới 15%.'],
      nguon=[('Báo Pháp Luật — Q3, nâng kế hoạch', 'https://doanhnhan.baophapluat.vn/loi-nhuan-9-thang-vuot-xa-chi-tieu-dam-ca-mau-dcm-nang-manh-ke-hoach-tai-chinh-nam-2026.html'),
             ('TCBS — Q2, chu kỳ urê', 'https://www.tcbs.com.vn/fc/kqkd_dcm_q2_26')]),
 dict(ma='DBC', ten='Công ty Cổ phần Tập đoàn Dabaco Việt Nam', nganh='Chăn nuôi, thức ăn', loai='dn', pe=(6, 8, 10), g=(-0.05, 0.05, 0.12), db=(-3, -2, -0.5),
      tieu_de='Lợi nhuận quý 3 −42% theo giá heo — giá heo quý 4 còn thấp hơn',
      ld=[('−42%', 'LN ròng Q3', 'Doanh thu tăng, giá heo giảm',
           'Q3 doanh thu 5.138 tỷ (+6%), LN ròng ~200 tỷ (−42%); Q2 LN ~290 tỷ (−43%). Giá thịt heo Q3 bình quân 56.100 đ/kg; tháng 10 heo hơi 46–49 nghìn đ/kg.', 'CafeF · Người Quan Sát · The Leader')],
      cat=[HEO], sai=['LN quý dưới 100 tỷ.'], nguon=[('CafeF — giá heo, ông lớn chăn nuôi', 'https://cafef.vn/gia-heo-sut-giam-loat-ong-lon-chan-nuoi-bao-loi-nhuan-di-lui-18826111221560848.chn')]),
 dict(ma='PLX', quy_ktpl=0.3,  # quỹ KTPL: BCTN 2025: LN mẹ 2.675 tỷ, EPS 1.472đ
      ten='Tập đoàn Xăng dầu Việt Nam (Petrolimex)', nganh='Phân phối xăng dầu', loai='dn', pe=(10, 12, 14), g=(-0.15, -0.05, 0.05), db=(-0.4, -0.2, 0),
      tieu_de='Lãi quý 3 gấp đôi, biên hoạt động 1,2% — nhưng tồn kho và nợ vay phình to, lợi nhuận đi theo giá dầu',
      ld=[('1,2%', 'biên hoạt động Q3 (cùng kỳ 0,6%)', 'Lợi nhuận đảo chiều theo giá dầu và dự phòng tồn kho',
           'Q1 lỗ 763 tỷ, Q2 lãi 2.809 tỷ (có hoàn nhập ~6.074 tỷ dự phòng tồn kho), Q3 LN cổ đông 1.241 tỷ (+103%). Doanh thu Q3 138.482 tỷ (+66%). '
           'Tồn kho +111%, nợ vay >27.200 tỷ, dòng tiền kinh doanh âm nặng. Hưởng lợi khi chuyển sang xăng E10 từ giữa 2026.', 'VDSC · Báo Pháp Luật · VNBusiness · Stockbiz')],
      cat=[('Liên tục', 'hai_chieu', 'Giá dầu và dự phòng tồn kho', 'Dầu giảm → trích dự phòng; dầu tăng → hoàn nhập. Mô hình hạ biên gộp 2027 khi dầu về ~77 USD.', 'Brent, dự phòng tồn kho', 2)],
      bay='Lợi nhuận 2026 có hoàn nhập dự phòng — không lặp lại. Dùng P/E 12 dưới trung vị 17,6.', sai=['Lỗ quý do dự phòng tồn kho.'],
      nguon=[('Báo Pháp Luật — dòng tiền âm', 'https://doanhnhan.baophapluat.vn/petrolimex-plx-lai-rong-quy-3-gap-doi-cung-ky-dong-tien-kinh-doanh-am-nang-vi-om-hang-ton-kho.html'),
             ('24hmoney (VDSC) — biên hoạt động', 'https://24hmoney.vn/posts/-c55a2853638.html')]),
 dict(ma='NLG', ten='Công ty Cổ phần Đầu tư Nam Long', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.5, 0.75, 1.0), chia=0.0, g=(-0.2, 0.2, 0.6), db=(-3, 0, 3),
      tieu_de='Quý 3 lãi 5 tỷ, quý 4 phải gánh ~70% kế hoạch — lợi nhuận dồn theo đợt bàn giao',
      ld=[('720', 'tỷ: kế hoạch LN cổ đông 2026', 'Dồn cả vào quý 4',
           'Q3 doanh thu 328 tỷ (−83%), LN cổ đông 5 tỷ (−97%), biên gộp vẫn 46%. 9 tháng LNST 181 tỷ; khách trả trước ~3.200 tỷ. '
           'Ban lãnh đạo vẫn giữ kế hoạch LN cổ đông 720 tỷ nhờ bàn giao Southgate, Sol Garden, Mizuki Park, Cần Thơ giai đoạn 3 trong Q4.', '24hmoney · VietnamFinance · Agriseco')],
      cat=[('Quý 4/2026', 'catalyst', 'Bàn giao cao điểm', 'Agriseco kỳ vọng LN Q4 +50–65% so cùng kỳ.', 'KQKD Q4'), BDS_LS],
      bay='Lợi nhuận theo đợt bàn giao — định giá P/B.', sai=['Q4/2026 không đạt 500 tỷ LN cổ đông.'],
      nguon=[('24hmoney — Q3 5 tỷ', 'https://24hmoney.vn/posts/-c55a2854046.html'),
             ('VietnamFinance — 9 tháng', 'https://vietnamfinance.vn/nam-long-lai-sau-thue-dat-181-ty-co-gan-3200-ty-tien-nguoi-mua-tra-truoc-d153048.html')]),
 dict(ma='REE', ten='Công ty Cổ phần Cơ Điện Lạnh', nganh='Điện, hạ tầng, cơ điện', loai='dn', pe=(9, 11, 13), g=(0.0, 0.06, 0.12), db=(-1, 0, 1),
      tieu_de='Lợi nhuận đều ~700 tỷ/quý từ điện, nước, văn phòng — định giá quanh 12 lần lợi nhuận',
      cat=[('Liên tục', 'hai_chieu', 'Thủy văn', 'Thủy điện chiếm phần lớn lợi nhuận mảng điện; năm nước tốt hay xấu đổi lợi nhuận.', 'sản lượng thủy điện')], sai=['LN cổ đông quý dưới 550 tỷ.'], nguon=[]),
 dict(ma='HUT', ten='Công ty Cổ phần Tasco', nganh='Phân phối ô tô, hạ tầng', loai='dn', dg='pb', pb=(0.5, 0.7, 0.9), chia=0.0, g=(-0.1, 0.05, 0.15), db=(-0.5, 0, 0.5),
      tieu_de='Doanh thu >10.000 tỷ/quý từ phân phối ô tô nhưng lãi rất mỏng — ROE ~2%', cat=[], sai=['LN cổ đông âm.'], nguon=[]),
]

if __name__ == '__main__':
    chay(SPECS)
