# -*- coding: utf-8 -*-
"""Đợt 8 (Claude, 11/12/2026): HDC, MCH, EVF, NAB, ORS, BVH, DGW, IDC, HDG, HSG, HAG, DPM.
BVH: BCTC bảo hiểm không có doanh thu chuẩn — snapshot thêm dt/lg = LNTT + CPBH + QL (xem so_lieu/BVH.json 'ghi')."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

CK_TT = ('Liên tục', 'rui_ro', 'Thanh khoản thị trường thấp', 'Lãi tiết kiệm cao hút tiền khỏi cổ phiếu; môi giới và tự doanh nhạy nhất.', 'GTGD HOSE', 3)
BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
THEP = ('Liên tục', 'hai_chieu', 'Giá thép, HRC và phòng vệ thương mại', 'Tôn mạ chịu thuế chống bán phá giá ở thị trường xuất khẩu; giá HRC quyết định biên.', 'giá HRC, xuất khẩu', 2)
SPECS = [
 dict(ma='HDC', ten='Công ty Cổ phần Phát triển nhà Bà Rịa – Vũng Tàu', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.55, 0.75, 0.95), chia=0.0, g=(-0.3, 0.2, 0.6), db=(-3, 0, 3),
      tieu_de='Lợi nhuận dồn theo đợt bàn giao, ROE ~6% — định giá quanh 0,75 lần sổ sách', cat=[BDS_LS],
      bay='Q4/2025 có đợt ghi nhận lớn (~540 tỷ) — không ngoại suy.', sai=['Không có dự án bàn giao năm 2027.'], nguon=[]),
 dict(ma='MCH', ten='Công ty Cổ phần Hàng tiêu dùng Masan (Masan Consumer)', nganh='Hàng tiêu dùng', loai='dn', pe=(16, 19, 22), g=(0.06, 0.12, 0.16), db=(-1, 0, 0.5),
      tieu_de='Doanh thu quý 3 +16%, nhanh nhất ba năm — ROE ~40% nhưng P/B gần 9 lần đã trả cho tăng trưởng',
      ld=[('+16,3%', 'doanh thu Q3', 'Tăng tốc lại sau tái cấu trúc',
           'Q3 doanh thu 8.743 tỷ (+16,3%, cao nhất 3 năm, Q2 +14,2%), LNST trước thiểu số 1.938 tỷ (+14,1%); 9 tháng LN >5.200 tỷ. '
           'Masan Group dự kiến nâng sở hữu từ 69,4% lên 74,9%. Cổ tức tiền mặt 20% (~2.600 tỷ). Mô hình ít cần vốn nên ROE cao.', 'Báo Pháp Luật · Vietbao')],
      cat=[('Liên tục', 'catalyst', 'Cao cấp hóa và kênh WinCommerce', 'WinCommerce mở ròng 345 điểm trong Q3 — kênh phân phối nội bộ cho MCH.', 'doanh thu quý'),
           ('Liên tục', 'rui_ro', 'Sức mua tiêu dùng', 'Hàng tiêu dùng thiết yếu ít nhạy, nhưng mảng cao cấp phụ thuộc thu nhập.', 'doanh thu theo ngành hàng', 1)],
      sai=['Doanh thu quý tăng dưới 8%.'], nguon=[('Báo Pháp Luật — MCH Q3', 'https://doanhnhan.baophapluat.vn/masan-consumer-mch-dat-tang-truong-doanh-thu-quy-3-cao-nhat-3-nam-loi-nhuan-9-thang-vuot-5-200-ty-dong.html'),
                                                  ('Báo Pháp Luật — MSN nâng sở hữu MCH', 'https://doanhnhan.baophapluat.vn/tap-doan-masan-msn-bao-lai-9-thang-vuot-moc-10-300-ty-dong-hoan-thanh-som-ke-hoach-nam.html')]),
 dict(ma='EVF', khong_dinh_gia='Không định giá: lãi trên vốn 4 quý chỉ ~9,7%/năm, thấp hơn chi phí vốn — công thức định giá theo lãi trên vốn rơi xuống mức sàn (P/B 0,4) nên con số không có nghĩa. Giá hiện tại phản ánh kỳ vọng lợi nhuận phục hồi; NSI định giá lại khi lãi trên vốn ổn định trên 10%.', ten='Công ty Tài chính Cổ phần Điện lực (EVNFinance)', nganh='Công ty tài chính', loai='nh', g=(0.0, 0.1, 0.15), dp=(1.6, 1.15, 0.9), coe=(0.20, 0.185, 0.17),
      tieu_de='ROE ~10% dưới chi phí vốn — P/B 0,77 là hợp lý, chưa rẻ', cat=[], sai=['Nợ xấu tăng hai quý liên tiếp.'], nguon=[]),
 dict(ma='NAB', ten='Ngân hàng TMCP Nam Á', nganh='Ngân hàng', loai='nh', g=(0.05, 0.12, 0.16), dp=(1.5, 1.1, 0.9), coe=(0.195, 0.18, 0.165),
      tieu_de='ROE ~19% với P/B dưới 1 — rẻ nếu chất lượng tài sản giữ được', cat=[], sai=['Nợ xấu vượt 3%.'], nguon=[]),
 dict(ma='ORS', ten='Công ty Cổ phần Chứng khoán Tiên Phong', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.75, 0.95, 1.15), chia=0.0, g=(-0.2, 0.05, 0.2), db=(-5, 0, 3),
      tieu_de='Lợi nhuận phụ thuộc tự doanh trái phiếu, ROE ~6% — P/B 1,1 chưa rẻ', cat=[CK_TT], sai=['LN quý âm.'], nguon=[]),
 dict(ma='BVH', ten='Tập đoàn Bảo Việt', nganh='Bảo hiểm', loai='dn', pe=(11, 14, 17), g=(0.03, 0.08, 0.12), db=(0, 0, 0), kk=(0.9, 1.0, 1.05), q4=dict(bien=1.0), bien27=1.0, bo_dong=['Biên gộp', 'Lãi gộp'],
      doi_chu=[('mỗi 5% doanh thu 2027', 'mỗi 5% lãi hoạt động 2027'), ('Doanh thu', 'Lãi HĐ trước CPBH, QL'), ('Biên gộp 2027', 'Tỷ lệ lãi HĐ (mặc định 100%)')],
      tieu_de='Lãi 9 tháng +24% nhờ bảo hiểm và lãi tiền gửi trên 9% — lợi nhuận đi theo lãi suất',
      ld=[('2.698', 'tỷ LNST hợp nhất 9 tháng (+24%)', 'Hai mảng bảo hiểm cùng tăng, đầu tư là bệ đỡ',
           'Tổng doanh thu hợp nhất 9 tháng 47.928 tỷ (+9,1%), LNST 2.698 tỷ (+23,9%), Q3 835 tỷ. Bảo Việt Nhân thọ tổng doanh thu ~35.600 tỷ (+7%), LNST ~2.100 tỷ; '
           'Bảo hiểm Bảo Việt LNST 245 tỷ (+23%). Tiền gửi kỳ hạn tại tổ chức tín dụng hưởng lãi trên 9%/năm — lãi tiền gửi là nguồn thu lớn. '
           'Mô hình dùng "lãi hoạt động trước chi phí bán hàng, quản lý" thay cho doanh thu vì BCTC bảo hiểm không có doanh thu chuẩn.',
           'VietnamFinance · An ninh Thủ đô · LSVN')],
      cat=[('Liên tục', 'hai_chieu', 'Lãi suất tiền gửi', 'Lãi suất cao giúp danh mục đầu tư; hạ lãi suất sẽ giảm thu nhập đầu tư.', 'lợi suất danh mục'),
           ('Liên tục', 'rui_ro', 'Phí bảo hiểm nhân thọ tăng chậm', 'Toàn thị trường phí bảo hiểm 9 tháng chỉ +2,4%.', 'phí khai thác mới', 2)],
      sai=['LNST quý giảm so cùng kỳ hai quý liên tiếp.'],
      nguon=[('VietnamFinance — lãi tiền gửi', 'https://vietnamfinance.vn/bao-viet-loi-nhuan-tang-24-tien-gui-ngan-hang-mang-ve-2600-ty-dong-d153010.html'),
             ('An ninh Thủ đô — 9 tháng', 'https://anninhthudo.vn/tap-doan-bao-viet-bvh-dat-gan-48000-ty-dong-doanh-thu-9-thang-dau-nam-post674054.antd')]),
 dict(ma='DGW', ten='Công ty Cổ phần Thế Giới Số (Digiworld)', nganh='Phân phối công nghệ', loai='dn', pe=(9, 11, 13), g=(0.05, 0.12, 0.2), db=(-2, -1, 0),
      tieu_de='LNST 9 tháng ×2, vượt kế hoạch — nhưng biên quý 2 là nhờ giá chip, quý 3 đã co về ~8%',
      ld=[('789', 'tỷ LNST 9 tháng (+101%)', 'Lợi nhuận tăng vọt nhờ chu kỳ giá linh kiện',
           'Q3 doanh thu 11.022 tỷ (+49%, kỷ lục), LNST ~276 tỷ (+66%); 9 tháng 789 tỷ, vượt 19% kế hoạch 660 tỷ. Biên gộp Q2 ~13% nhờ giá RAM, chip; Q3 ~8,2%. '
           'Chi phí tài chính Q3 gần gấp đôi; phải thu tăng, dòng tiền kinh doanh Q3 âm. Đã bán gần hết danh mục tự doanh chứng khoán.', '24hmoney · TCBS · Vietbao')],
      cat=[('Liên tục', 'rui_ro', 'Giá linh kiện bình thường hóa', 'Biên gộp sẽ co khi giá chip, RAM ngừng tăng (TCBS).', 'biên gộp', 2),
           ('Quý 4/2026', 'catalyst', 'Mùa mua sắm cuối năm', 'iPhone mới và nhu cầu nâng cấp thiết bị.', 'doanh thu tháng')],
      bay='Có yếu tố đỉnh chu kỳ giá linh kiện ở Q2/2026 — mô hình hạ biên 1 điểm.', sai=['Biên gộp quý dưới 7%.'],
      nguon=[('24hmoney — Q3 nhanh', 'https://24hmoney.vn/news/bao-cao-nhanh-ket-qua-kinh-doanh-q3-va-9t-2026-cua-ctcp-the-gioi-so-digiworld-ma-dgw-c30a2851028.html'),
             ('Vietbao — rút khỏi chứng khoán', 'https://vietbao.vn/dai-gia-phan-phoi-hang-cong-nghe-manh-tay-rut-570-ty-dong-khoi-danh-muc-chung-khoan-613882.html')]),
 dict(ma='IDC', ten='Tổng Công ty IDICO', nganh='Bất động sản khu công nghiệp', loai='dn', pe=(8, 10, 12), g=(-0.1, 0.05, 0.15), db=(-2, 0, 1),
      tieu_de='KCN và điện cho lợi nhuận đều, ROE ~20% với P/E 8', cat=[('Liên tục', 'catalyst', 'FDI vào KCN', 'Nhu cầu thuê đất KCN phía Nam và Bắc.', 'diện tích cho thuê mới')],
      sai=['LN cổ đông quý dưới 250 tỷ.'], nguon=[]),
 dict(ma='HDG', ten='Công ty Cổ phần Tập đoàn Hà Đô', nganh='Năng lượng, bất động sản', loai='dn', dg='pb', pb=(0.6, 0.8, 1.0), chia=0.0, g=(-0.15, 0.05, 0.2), db=(-3, 0, 2),
      tieu_de='Thủy điện và điện mặt trời cho nền lãi, bất động sản theo đợt — ROE ~10%', cat=[('Liên tục', 'hai_chieu', 'Thủy văn', 'Năm nước tốt hay xấu đổi lợi nhuận thủy điện.', 'sản lượng điện')],
      sai=['LN cổ đông quý âm.'], nguon=[]),
 dict(ma='HSG', ten='Công ty Cổ phần Tập đoàn Hoa Sen', nganh='Thép (tôn mạ)', loai='dn', dg='pb', pb=(0.5, 0.7, 0.9), chia=0.2, g=(-0.1, 0.03, 0.12), db=(-1.5, 0, 1.5),
      tieu_de='Lãi quý 3 chỉ 55 tỷ, ROE ~5% — tôn mạ là ngành biên mỏng', cat=[THEP], sai=['LN cổ đông quý âm.'],
      nguon=[('VietnamFinance — VND ôm HSG', 'https://vietnamfinance.vn/vndirect-loi-nhuan-giam-65-ganh-nang-tram-ty-vi-om-co-phieu-hsg-d152460.html')]),
 dict(ma='HAG', ten='Công ty Cổ phần Hoàng Anh Gia Lai', nganh='Nông nghiệp', loai='dn', pe=(8, 10, 12), g=(-0.05, 0.08, 0.2), db=(-3, 0, 2), khac27=(-700, -500, -350),
      tieu_de='LN 9 tháng >2.400 tỷ nhưng phần lớn là lãi trái phiếu được miễn giảm — LN lõi chỉ ~400 tỷ/quý',
      ld=[('406', 'tỷ LN ròng Q3 (−2%)', 'Lợi nhuận 2026 phình nhờ xóa nợ lãi',
           'Q3 doanh thu ~1.900 tỷ (đi ngang), LN ròng 406 tỷ (−2%). 9 tháng doanh thu ~4.950 tỷ (−12%), LNST >2.400 tỷ (gần ×2) — chủ yếu từ khoản lãi trái phiếu được miễn giảm (BIDV, Bộ Tài chính). '
           'Sầu riêng 9 tháng thu hoạch 7.500 tấn (×2 cả năm 2025); chi phí phát triển vườn cà phê và nợ vay dài hạn tăng. Kế hoạch niêm yết hai công ty con.', 'Báo Pháp Luật · VNBusiness · Người Quan Sát')],
      cat=[('Liên tục', 'hai_chieu', 'Giá sầu riêng, chuối xuất khẩu Trung Quốc', 'Doanh thu trái cây đi theo giá và hạn ngạch nhập khẩu Trung Quốc.', 'giá xuất khẩu'),
           ('2027', 'rui_ro', 'Không còn khoản miễn giảm lãi', 'Mô hình đặt thu nhập tài chính ròng 2027 âm ~500 tỷ thay vì dương như 2026.', 'chi phí tài chính', 2)],
      bay='Lợi nhuận 2026 có khoản miễn giảm lãi một lần — P/E 5 là ảo. Mô hình bỏ khoản này khỏi 2027.', sai=['LN lõi quý dưới 250 tỷ.'],
      nguon=[('Báo Pháp Luật — 9 tháng', 'https://doanhnhan.baophapluat.vn/hoang-anh-gia-lai-hag-lai-9-thang-vuot-2-400-ty-dong-chi-phi-phat-trien-vuon-ca-phe-phinh-to.html'),
             ('VNBusiness — miễn giảm lãi trái phiếu', 'https://vnbusiness.vn/hagl-lai-nghin-ty-bau-duc-bat-day-co-phieu-van-tam-lo.html')]),
 dict(ma='DPM', quy_ktpl=0.1,  # quỹ KTPL: EPS công bố 2025 ≈ 0,90 LN/cp
      ten='Tổng Công ty Phân bón và Hóa chất Dầu khí (Đạm Phú Mỹ)', nganh='Phân bón', loai='dn', pe=(9, 11, 13), g=(-0.2, -0.08, 0.05), db=(-5, -2.5, 0),
      tieu_de='Quý 2 lãi 906 tỷ, quý 3 chỉ 45 tỷ (−81%) — chu kỳ urê đang quay đầu',
      ld=[('−81%', 'LNST Q3', 'Biên co nhanh khi giá urê giảm',
           'Q3 doanh thu 4.128 tỷ nhưng LNST chỉ ~45 tỷ (−81%), bằng 1/10 Đạm Cà Mau. Q2 từng lãi 906 tỷ nhờ giá urê đỉnh (căng thẳng Mỹ – Iran tháng 3). '
           'Trung Quốc mở lại xuất khẩu, giá khí đầu vào cao là sức ép biên.', '24hmoney · Stockbiz')],
      cat=[('Liên tục', 'rui_ro', 'Giá urê và khí đầu vào', 'Biên phụ thuộc chênh lệch giá urê – giá khí.', 'giá urê', 3)],
      bay='Lợi nhuận 2026 có quý đỉnh chu kỳ (Q2). Mô hình hạ biên 2,5 điểm.', sai=['LN quý âm.'],
      nguon=[('24hmoney — phân hóa nhóm phân bón', 'https://24hmoney.vn/news/phan-hoa-cuc-lon-tai-nhom-phan-bon-quy-iii-ong-lon-lai-hang-tram-ty-doanh-nghiep-giam-soc-gan-96-c2a2857717.html')]),
]

if __name__ == '__main__':
    chay(SPECS)
