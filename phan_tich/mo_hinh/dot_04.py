# -*- coding: utf-8 -*-
"""Đợt 4 (Claude, 11/12/2026): VND, ACB, POW, HCM, BSR, NVL, VCI, SSB, VJC, SHS, TPB, CII."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

CK_TT = ('Liên tục', 'rui_ro', 'Thanh khoản thị trường thấp', 'Lãi tiết kiệm 8,3% hút tiền khỏi cổ phiếu; môi giới và tự doanh nhạy nhất. Dư nợ margin toàn ngành ~457.500 tỷ cuối 9/2026 (FiinTrade).', 'GTGD HOSE', 3)
SPECS = [
 dict(ma='VND', ten='Công ty Cổ phần Chứng khoán VNDIRECT', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.7, 0.95, 1.2), chia=0.3,
      g=(-0.2, 0.0, 0.2), db=(-5, 0, 3),
      tieu_de='LNTT quý 3 giảm 65% — tự doanh là nguồn thu lớn nhất nên lợi nhuận đi theo danh mục',
      ld=[('−65%', 'LNTT Q3 so cùng kỳ', 'Tự doanh và margin là hai trụ, cả hai nhạy với thị trường',
           'LNTT Q3 ~412 tỷ (cùng kỳ 1.165 tỷ), LNST ~329 tỷ; doanh thu hoạt động Q3 1.715 tỷ, tự doanh là nguồn thu lớn nhất. Quý 2 từng lãi 883 tỷ nhờ tự doanh +27% và hoàn nhập dự phòng Trung Nam. '
           'Danh mục có khoản tạm lỗ ở HSG, REE. Kế hoạch LNST 2026 2.414 tỷ.', 'Vietbao · VietnamFinance · Báo Pháp Luật · TCBS')],
      cat=[CK_TT, ('Liên tục', 'hai_chieu', 'Trái phiếu Trung Nam', 'Phải thu khó đòi Trung Nam giảm mạnh, đã hoàn nhập dự phòng. Thu hồi tiếp là phần cộng thêm.', 'thuyết minh dự phòng')],
      bay='Quý 2/2026 có hoàn nhập dự phòng Trung Nam — không lặp lại. Dùng P/B quanh sổ sách.', sai=['Lỗ tự doanh quý.', 'Dư nợ margin giảm hai quý liên tiếp.'],
      nguon=[('VietnamFinance — Q3', 'https://vietnamfinance.vn/vndirect-loi-nhuan-giam-65-ganh-nang-tram-ty-vi-om-co-phieu-hsg-d152460.html'),
             ('Báo Pháp Luật — Q2', 'https://doanhnhan.baophapluat.vn/loi-nhuan-chung-khoan-vndirect-vnd-tang-139-trong-quy-ii-2026.html')]),
 dict(ma='ACB', ten='Ngân hàng TMCP Á Châu', nganh='Ngân hàng', loai='nh', g=(0.06, 0.12, 0.15), dp=(1.4, 1.1, 0.9),
      tieu_de='Ngân hàng thận trọng nhất nhóm, Fitch nâng hạng — ROE 16% với P/B ~1,2 vẫn còn dư địa',
      ld=[('3,08%', 'NIM Q3', 'Chất lượng tốt, tăng trưởng chậm',
           'LNTT 9 tháng >16.600 tỷ (+3,4%), Q3 ~5.900 tỷ (+9%), đạt 74% kế hoạch. NIM Q3 3,08%, CASA ~22%, CIR 31%. Nợ xấu riêng 1,04% (gồm CIC 1,18%), bao phủ 104% (gồm CIC 91%). '
           'Tín dụng 9 tháng +11,5%. Fitch nâng xếp hạng lên BB. Phản biện cùng trục: nợ xấu CIC tăng >40% trong Q3 và ngân hàng giảm trích lập quý này.', 'VNBA · VnEconomy · 24hmoney')],
      cat=[('Liên tục', 'rui_ro', 'Nợ xấu CIC tăng', 'Nợ xấu theo CIC tăng hơn 40% trong Q3; ACB nói sẽ thận trọng trong Q4.', 'nợ xấu, dự phòng Q4', 2)],
      sai=['Nợ xấu (gồm CIC) vượt 1,5%.', 'NIM quý dưới 2,9%.'],
      nguon=[('VNBA — 9 tháng, Fitch', 'https://vnba.org.vn/vi/acb-dat-hon-16-600-ty-dong-loi-nhuan-truoc-thue-sau-9-thang--fitch-ratings-nang-xep-hang-len-bb-24042.htm'),
             ('VnEconomy — 74% kế hoạch', 'https://vneconomy.vn/9-thang-acb-lai-bao-16600-ty-bang-74-ke-hoach-nam.htm')]),
 dict(ma='POW', ten='Tổng Công ty Điện lực Dầu khí Việt Nam (PV Power)', nganh='Điện', loai='dn', g=(-0.1, 0.05, 0.15), db=(-5, -3, -1), kk=(0.4, 0.5, 0.7), pe=(6, 8, 10),
      tieu_de='Nhơn Trạch 3&4 đổi quy mô lợi nhuận — nhưng 2026 có khoản hồi tố, biên quý 3 đã giảm',
      ld=[('614%', 'kế hoạch LNST 2026 đã đạt', 'Nhà máy mới chạy tốt, cộng khoản một lần',
           'LNST 9 tháng ~6.900 tỷ (×3), vượt 6 lần kế hoạch; LNTT Q3 2.414 tỷ. Nhơn Trạch 3&4 phát 3,9 tỷ kWh (×7,9), doanh thu Q3 ~4.456 tỷ; Qc tối thiểu 65% (~6 tỷ kWh/năm) theo Nghị định 100. '
           'Phần lợi nhuận nửa đầu năm có hồi tố và xử lý công nợ tồn đọng. Biên gộp Q3 13,8% (Q2 22,6%), chi phí lãi vay gấp 4.', 'CafeF · Báo Đầu tư · Nhà Đầu tư · 24hmoney')],
      cat=[('2027', 'catalyst', 'Nhơn Trạch 3&4 năm đầu đủ', 'Cơ chế Qc 65% giữ sản lượng tối thiểu; giá khí LNG quyết định biên.', 'sản lượng, giá khí'),
           ('Liên tục', 'rui_ro', 'Giá LNG và lãi vay', 'Chi phí lãi vay tăng gấp 4 khi Nhơn Trạch 3&4 vào vận hành; LNG đắt khi dầu cao.', 'chi phí tài chính', 2)],
      bay='Năm 2026 có hồi tố và thu hồi công nợ; mô hình giảm phần tài chính, khác 2027 còn một nửa và hạ biên gộp 3 điểm.', sai=['Biên gộp quý dưới 10%.', 'Sản lượng Nhơn Trạch 3&4 dưới Qc.'],
      nguon=[('CafeF — 9 tháng vượt 6 lần kế hoạch', 'https://cafef.vn/pv-power-pow-bao-lai-vuot-6-lan-ke-hoach-nam-chi-sau-9-thang-nho-dau-188261108101433278.chn'),
             ('Báo Đầu tư — SHS phân tích', 'https://baodautu.vn/pv-power-9-thang-loi-nhuan-sau-thue-tang-hon-3-lan-d736366.html'),
             ('Nhà Đầu tư — hồi tố, công nợ', 'https://nhadautu.vn/phia-sau-khoan-lai-ky-luc-cua-pv-power-d106788.html')]),
 dict(ma='HCM', ten='Công ty Cổ phần Chứng khoán TP.HCM (HSC)', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.9, 1.2, 1.5), chia=0.5,
      g=(-0.2, 0.0, 0.2), db=(-5, 0, 3),
      tieu_de='P/B 2,1 với ROE ~9% — giá đã trả cho một chu kỳ thị trường tốt hơn nhiều', cat=[CK_TT],
      sai=['ROE 4 quý dưới 8%.'], nguon=[]),
 dict(ma='BSR', ten='Công ty Cổ phần Lọc hóa dầu Bình Sơn', nganh='Lọc dầu', loai='dn', g=(-0.2, -0.08, 0.03), db=(-11, -8, -5), pe=(5, 7, 9),
      tieu_de='Lãi 9 tháng gần 25.000 tỷ — đỉnh crack spread; năm 2027 còn bảo dưỡng tổng thể',
      ld=[('×11,5', 'kế hoạch LNST đã đạt', 'Crack spread và giá dầu tạo lợi nhuận kỷ lục',
           'LNST Q3 8.969 tỷ (gần ×10), 9 tháng gần 25.000 tỷ — vượt 11,5 lần kế hoạch 2.162 tỷ. Biên gộp 9 tháng ~17% (cùng kỳ ~3%) vì crack spread +192%; Brent Q2 bình quân 104,5 USD. '
           'DSC cho rằng 2026 là đỉnh lợi nhuận: crack spread và giá sản phẩm bình thường hóa trong 2027; bảo dưỡng tổng thể lần 6 (TA6) dự kiến 2027 làm giảm sản lượng.',
           'Znews · Vietnam News · DSC · Tạp chí Công Thương')],
      cat=[('2027', 'rui_ro', 'Bảo dưỡng tổng thể TA6', 'Nhà máy dừng một thời gian để bảo dưỡng — sản lượng năm 2027 thấp hơn.', 'lịch TA6', 3),
           ('Liên tục', 'rui_ro', 'Crack spread về mức thường', 'Biên lọc dầu thế giới giảm khi nguồn cung phục hồi.', 'crack spread Singapore', 3),
           ('Trung hạn', 'catalyst', 'Nâng cấp mở rộng Dung Quất', 'Dự án đã vào thi công — động lực dài hạn, cần vốn lớn.', 'tiến độ dự án')],
      bay='Đúng bẫy đỉnh chu kỳ: P/E 4 lần trên lợi nhuận đỉnh. Mô hình hạ biên gộp 2027 ~8 điểm và P/E 7.', sai=['Biên gộp quý dưới 5%.'],
      nguon=[('Znews — Q3 kỷ lục', 'https://znews.vn/znews-post1693352.html'), ('DSC — khó duy trì', 'https://dsc.com.vn/bao-cao-phan-tich/bsr-capnhat26q3')]),
 dict(ma='NVL', ten='Công ty Cổ phần Tập đoàn Đầu tư Địa ốc No Va (Novaland)', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.2, 0.35, 0.55), chia=0.0,
      g=(-0.3, 0.3, 0.8), db=(-3, 0, 3),
      tieu_de='Có lãi trở lại, Aqua City mở bán — nhưng còn ~15.000 tỷ nợ quá hạn và dòng tiền kinh doanh âm',
      ld=[('14.975', 'tỷ nợ gốc quá hạn', 'Phục hồi có thật nhưng bảng cân đối còn nặng',
           'Q3 doanh thu ~5.000 tỷ (×3), LNST 1.102 tỷ (cùng kỳ lỗ). Aqua City mở bán lại từ 31/10/2026, bàn giao lũy kế ~1.300 căn, mục tiêu >9.000 căn vào 2028. '
           'Nhưng nợ gốc vay và trái phiếu quá hạn 14.975 tỷ, lãi quá hạn 5.241 tỷ; dòng tiền kinh doanh 9 tháng âm 5.364 tỷ. Dự kiến chào bán ~800 triệu cổ phiếu giá 10.000 đ.', '24hmoney · BBW · Diễn đàn DN')],
      cat=[('2027', 'hai_chieu', 'Chào bán ~800 triệu cổ phiếu giá 10.000 đ', 'Huy động ~8.007 tỷ để xử lý nợ — pha loãng ~25%.', 'ngày chốt quyền'),
           ('2027', 'catalyst', 'Bàn giao Aqua City, The Grand Manhattan', 'Doanh thu bàn giao lớn nếu đúng tiến độ.', 'số căn bàn giao quý')],
      bay='Lợi nhuận 2026 có phần tài chính và chênh lệch tỷ giá. Định giá P/B dưới 0,5 vì rủi ro nợ.', sai=['Nợ quá hạn tăng.', 'Đợt chào bán không thành công.'],
      nguon=[('24hmoney — nợ quá hạn', 'https://24hmoney.vn/news/novaland-nvl-dang-xoay-xo-the-nao-voi-gan-15-000-ty-dong-no-qua-han-c1a2857014.html'),
             ('BBW — dòng tiền âm', 'https://bbw.vn/novaland-lai-tro-lai-dong-tien-kinh-doanh-chin-thang-van-am-hon-5300-ti-dong-61286.html')]),
 dict(ma='VCI', ten='Công ty Cổ phần Chứng khoán Vietcap', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.8, 1.05, 1.3), chia=0.3, g=(-0.2, 0.0, 0.2), db=(-5, 0, 3),
      tieu_de='ROE ~9% với P/B 1,2 — giá trị nằm ở mảng khách hàng tổ chức khi dòng vốn ngoại quay lại', cat=[CK_TT], sai=['ROE 4 quý dưới 8%.'], nguon=[]),
 dict(ma='SSB', khong_dinh_gia='Không định giá: lãi trên vốn 4 quý chỉ ~7,8%/năm, thấp hơn chi phí vốn — công thức định giá theo lãi trên vốn rơi xuống mức sàn (P/B 0,4) nên con số không có nghĩa. Giá hiện tại phản ánh kỳ vọng lợi nhuận phục hồi; NSI định giá lại khi lãi trên vốn ổn định trên 10%.', ten='Ngân hàng TMCP Đông Nam Á (SeABank)', nganh='Ngân hàng', loai='nh', g=(0.05, 0.10, 0.15), dp=(1.4, 1.1, 0.9),
      tieu_de='ROE ~8% thấp hơn nhiều chi phí vốn — P/B 1,2 khó giữ', cat=[], sai=['ROE dưới 8%.'], nguon=[]),
 dict(ma='VJC', ten='Công ty Cổ phần Hàng không Vietjet', nganh='Hàng không', loai='dn', g=(0.0, 0.07, 0.12), db=(-1, 1.5, 3), pe=(10, 14, 18), q4=dict(dt=25000, bien=0.085),
      tieu_de='Doanh thu +41% nhưng nhiên liệu ăn hết biên — lợi nhuận 2027 phụ thuộc giá dầu hạ',
      ld=[('+41%', 'doanh thu 9 tháng', 'Bay nhiều hơn, lãi mỏng hơn',
           'Doanh thu 9 tháng 74.385 tỷ (+41%), Q3 22.849 tỷ (+35%), LNST Q3 348 tỷ; 9 tháng 1.720 tỷ. 223 đường bay (176 quốc tế). Nợ ròng/vốn chủ 2,4 lần. '
           'Nhiên liệu ~38% chi phí; giá nhiên liệu bay +50% vì chiến sự Trung Đông. Có dự phóng LNST 2027 phục hồi lên ~2.556 tỷ khi nhiên liệu hạ.', 'Báo Pháp Luật · Vietnam News · Vietstock')],
      cat=[('2027', 'hai_chieu', 'Giá nhiên liệu bay', 'Brent về ~77 USD (EIA) là biến tốt nhất cho biên 2027.', 'giá Jet A1', 3),
           ('Liên tục', 'rui_ro', 'Đòn bẩy cao', 'Nợ ròng/vốn chủ 2,4 lần; lãi suất tăng làm chi phí thuê, vay đắt.', 'chi phí tài chính', 2)],
      sai=['Biên gộp quý âm.'],
      nguon=[('Báo Pháp Luật — 9 tháng', 'https://baophapluat.vn/vietjet-doanh-thu-9-thang-tang-41-mo-rong-ket-noi-quoc-te-dau-tu-cong-nghe-va-doi-tau-bay.html'),
             ('Vietnam News — nợ ròng/vốn chủ', 'https://vietnamnews.vn/economy/1803424/vietjet-posts-nine-month-revenue-of-2-88-billion-profit-rises.html'),
             ('Vietstock — định giá 6/2026', 'https://static1.vietstock.vn/edocs/20941/20260623VJCValuation_Updated_ReportKhoaDDFinal_c02a9399.pdf')]),
 dict(ma='SHS', ten='Công ty Cổ phần Chứng khoán Sài Gòn – Hà Nội', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.6, 0.85, 1.1), chia=0.2, g=(-0.2, 0.0, 0.2), db=(-5, 0, 3),
      tieu_de='Công ty chứng khoán thiên về tự doanh, ROE ~6% — định giá quanh sổ sách', cat=[CK_TT], sai=['Lỗ tự doanh quý.'], nguon=[]),
 dict(ma='TPB', ten='Ngân hàng TMCP Tiên Phong (TPBank)', nganh='Ngân hàng', loai='nh', g=(0.06, 0.12, 0.16), dp=(1.4, 1.1, 0.9),
      tieu_de='P/B 0,76 với ROE ~18% — rẻ, nhưng CIR cao và nợ xấu được dự báo xấu đi',
      ld=[('+23%', 'LNTT 9 tháng', 'Lợi nhuận tăng hai chữ số',
           'LNTT 9 tháng 7.464 tỷ (+23,4%), đạt 72% kế hoạch 10.300 tỷ; tổng tài sản tiến sát 600.000 tỷ. Quý 1 CIR ~45,9% vì chi phí hoạt động +19%. '
           'MBS xếp TPB vào nhóm có chất lượng tài sản suy giảm trong Q3.', 'Viettimes · Báo Pháp Luật · The Leader · MBS')],
      cat=[('Liên tục', 'rui_ro', 'Chất lượng tài sản', 'MBS dự báo nợ xấu TPB tăng trong Q3/2026.', 'nợ xấu', 2)], sai=['Nợ xấu vượt 2%.'],
      nguon=[('Viettimes — 9 tháng', 'https://viettimes.vn/tpbank-lai-truoc-thue-gan-7500-ty-dong-sau-9-thang-post207595.html'),
             ('The Leader — CIR Q1', 'https://theleader.vn/interactive-tpbank-bai-kiem-tra-do-sau-cua-mot-ngan-hang-so-noi-d46738.html')]),
 dict(ma='CII', ten='Công ty Cổ phần Đầu tư Hạ tầng Kỹ thuật TP.HCM', nganh='Hạ tầng BOT', loai='dn', dg='pb', pb=(0.4, 0.6, 0.8), chia=0.0, g=(-0.1, 0.05, 0.15), db=(-2, 0, 2),
      tieu_de='BOT thu đều, quỹ đất Thủ Thiêm chờ — lợi nhuận về cổ đông mẹ gần như bằng 0 vì lãi vay',
      ld=[('~12', 'tỷ LN cổ đông mẹ Q2', 'Biên gộp BOT 62% nhưng lãi vay ăn hết',
           'Q2/2026 doanh thu 752 tỷ, biên gộp 61,8%, nhưng LN cổ đông mẹ chỉ ~12 tỷ (−58%); trả ~4 tỷ lãi vay mỗi ngày. Kế hoạch 2026 LN ròng 225 tỷ. '
           'Được chọn làm BOT Quốc lộ 13 (6.276 tỷ) và cao tốc 36.000 tỷ; dự án BT Thủ Thiêm 2.600 tỷ dự kiến xong Q2/2027.', 'Stockbiz · Nhà Đầu tư · Người Quan sát')],
      cat=[('Q2/2027', 'catalyst', 'Hoàn thành BT Thủ Thiêm', 'Đổi lại quỹ đất — nguồn lợi nhuận lớn khi được giao đất và mở bán.', 'tiến độ BT'),
           ('Liên tục', 'rui_ro', 'Nợ vay và lãi suất', 'Dự án BOT mới cần vốn lớn; lãi suất tăng ăn vào lợi nhuận.', 'chi phí lãi', 3)],
      bay='Không có đỉnh chu kỳ; vấn đề là lợi nhuận thấp kéo dài. Định giá dưới sổ sách.', sai=['LN cổ đông mẹ âm hai quý.'],
      nguon=[('Stockbiz — 4 tỷ lãi vay mỗi ngày', 'https://stockbiz.vn/tin-tuc/cii-bao-lai-boc-hoi-gan-mot-nua-chi-4-ty-dong-lai-vay-moi-ngay/41216577'),
             ('Nhà Đầu tư — BOT QL13', 'https://nhadautu.vn/sau-cao-toc-36000-ty-dong-cii-tiep-tuc-don-du-an-bot-6300-ty-d107255.html')]),
]

if __name__ == '__main__':
    chay(SPECS)
