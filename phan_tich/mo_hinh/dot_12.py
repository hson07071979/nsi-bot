# -*- coding: utf-8 -*-
"""Đợt 12 (Claude, 11/12/2026): DHC, PVP, PAN, VTZ, VCP, ANV, DGC, VHC, TCM, HHS, CDC, PHR."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
CA = ('Liên tục', 'hai_chieu', 'Giá cá tra xuất khẩu và thuế Mỹ', 'Xuất khẩu sang Mỹ chịu thuế chống bán phá giá; giá bán sang Trung Quốc biến động.', 'giá xuất khẩu', 2)
SPECS = [
 dict(ma='DHC', ten='Công ty Cổ phần Đông Hải Bến Tre', nganh='Giấy, bao bì', loai='dn', pe=(6, 7, 8), g=(0.0, 0.08, 0.15), db=(-1.5, 0, 1),
      tieu_de='Lãi quý tăng từ ~50 lên ~150 tỷ, ROE 25% — P/E 6 dưới trung vị 10', cat=[('Liên tục', 'hai_chieu', 'Giá giấy phế liệu và giấy bao bì', 'Biên đi theo chênh lệch giá OCC và giá bán.', 'biên gộp')],
      sai=['LN quý dưới 100 tỷ.'], nguon=[]),
 dict(ma='PVP', ten='Công ty Cổ phần Vận tải Dầu khí Thái Bình Dương', nganh='Vận tải dầu khí', loai='dn', pe=(5, 6.5, 8), g=(-0.15, -0.03, 0.08), db=(-3, -1.5, 0),
      tieu_de='Cước tàu dầu đẩy lãi quý 2 lên 135 tỷ — quý 3 đã về 68 tỷ', cat=[('Liên tục', 'rui_ro', 'Cước tàu bình thường hóa', 'Căng thẳng Trung Đông dịu đi thì cước giảm.', 'cước tàu dầu', 2)],
      bay='Có phần đỉnh cước 2026 — hạ biên 1,5 điểm, P/E 6,5.', sai=['LN quý dưới 40 tỷ.'], nguon=[]),
 dict(ma='PAN', ten='Công ty Cổ phần Tập đoàn PAN', nganh='Nông nghiệp, thực phẩm', loai='dn', pe=(6, 8, 10), g=(-0.05, 0.05, 0.12), db=(-1, 0, 1), khac27=(-100, 0, 100), tl=0.58,
      tieu_de='P/E 3,3 là ảo: quý 1 có khoản bán Bibica — lợi nhuận lõi thấp hơn nhiều',
      ld=[('~1.180', 'tỷ cổ tức + lãi chuyển nhượng Bibica (Q1, công ty mẹ)', 'Lợi nhuận 2026 phồng vì thoái vốn',
           'Q1/2026 PAN thoái toàn bộ 98,3% Bibica (~2.630 tỷ); công ty mẹ nhận ~661 tỷ cổ tức và ~522 tỷ lãi chuyển nhượng. Q3 doanh thu 4.058 tỷ (−21%, không còn hợp nhất Bibica), LNST 336 tỷ (+26%); '
           '9 tháng LNST 963 tỷ (×2,4), 77% kế hoạch 1.780 tỷ. Hàng tồn kho +36%.', 'Báo Pháp Luật · VNBusiness · Người Quan Sát')],
      cat=[('Liên tục', 'hai_chieu', 'Thời tiết và giá nông sản', 'Mảng nông nghiệp, thuốc BVTV đi theo mùa vụ.', 'doanh thu nông nghiệp')],
      bay='Lợi nhuận 2026 có khoản thoái vốn Bibica — mô hình bỏ thu nhập khác năm 2027, tỷ lệ LN cổ đông/LNTT 58% như quý 3, P/E 8.', sai=['LN cổ đông quý dưới 120 tỷ.'],
      nguon=[('VNBusiness — lãi nhờ bán Bibica', 'https://vnbusiness.vn/lai-dot-bien-nho-ban-con-cung-pan-group-doi-mat-khoang-trong-tang-truong.html'),
             ('Báo Pháp Luật — 9 tháng', 'https://doanhnhan.baophapluat.vn/pan-group-pan-bao-lai-963-ty-dong-sau-9-thang-hoan-thanh-77-ke-hoach-nam.html')]),
 dict(ma='VTZ', ten='Công ty Cổ phần Sản xuất và Thương mại Nhựa Việt Thành', nganh='Nhựa', loai='dn', pe=(12, 15, 18), g=(0.0, 0.1, 0.18), db=(-0.3, 0, 0.3),
      tieu_de='Doanh thu tăng mạnh nhưng lãi ~10–25 tỷ/quý — P/E 23', cat=[], sai=['LN quý dưới 10 tỷ.'], nguon=[]),
 dict(ma='VCP', ten='Công ty Cổ phần Xây dựng và Năng lượng VCP', nganh='Thủy điện', loai='dn', pe=(5, 6.5, 8), g=(-0.3, -0.15, 0.0), db=(-6, -3, 0),
      tieu_de='Thủy điện lãi Q3 245 tỷ, ROE 25%, P/E 4 — lợi nhuận đi theo năm nước',
      cat=[('Liên tục', 'hai_chieu', 'Thủy văn', 'Năm nhiều nước như 2026 cho sản lượng cao; năm khô hạn giảm mạnh.', 'lưu lượng nước về hồ', 2)],
      bay='Lợi nhuận 2026 có yếu tố thủy văn tốt — mô hình hạ doanh thu 15% và biên 3 điểm về gần năm 2025.', sai=['LN quý dưới 80 tỷ.'], nguon=[]),
 dict(ma='ANV', ten='Công ty Cổ phần Nam Việt', nganh='Thủy sản (cá tra)', loai='dn', pe=(6, 7.5, 9), g=(-0.05, 0.05, 0.12), db=(-2, -1, 0),
      tieu_de='Lãi quý giảm từ ~330 về ~200 tỷ — giá cá tra là biến số', cat=[CA], sai=['LN quý dưới 100 tỷ.'], nguon=[]),
 dict(ma='DGC', ten='Công ty Cổ phần Tập đoàn Hóa chất Đức Giang', nganh='Hóa chất (phốt pho)', loai='dn', pe=(6.5, 8, 9.5), g=(-0.1, 0.05, 0.2), db=(-3, -1, 1),
      tieu_de='Lãi quý 3 −37%, khai trường quặng tạm dừng vì điều tra — nhưng gần 11.000 tỷ tiền gửi và Nghi Sơn sắp chạy',
      ld=[('20,5%', 'biên gộp Q3 (cùng kỳ 31,1%)', 'Mất lợi thế tự chủ quặng',
           'Q3 doanh thu 2.469 tỷ (−12%), LNST ~507 tỷ (−37%); 9 tháng doanh thu 7.009 tỷ (−18%), LNST ~1.369 tỷ. Khai trường quặng apatit tạm dừng do điều tra; '
           'cựu chủ tịch và nhiều lãnh đạo bị khởi tố, đã thay tổng giám đốc. Kế hoạch LNST 2026 1.600 tỷ (gần −50%). Tiền gửi có kỳ hạn ~10.900 tỷ; tổ hợp Nghi Sơn (12.000 tỷ) dự kiến vận hành Q4/2026.',
           'Báo Pháp Luật · Nhà Đầu tư · Tinnhanhchungkhoan')],
      cat=[('Q4/2026', 'catalyst', 'Tổ hợp Nghi Sơn vận hành', 'Công suất mới (xút, PVC...) mở mảng tăng trưởng.', 'tiến độ chạy thử'),
           ('Liên tục', 'rui_ro', 'Nguồn quặng và pháp lý', 'Phải mua quặng thay thế, chi phí lưu huỳnh, than cốc, điện tăng.', 'biên gộp', 3)],
      bay='Biên gộp 2024–2025 (~30%+) dựa vào quặng tự khai thác — đó mới là đỉnh, không lặp lại khi khai trường còn dừng. Mô hình dùng biên 2026 hạ 1 điểm, P/E 8 dưới trung vị 8,9; tiền gửi ~10.900 tỷ là đệm.',
      k5=dict(nguoi_ban='Quỹ và nhà đầu tư rời mã sau khi lãnh đạo bị khởi tố, khai trường dừng — bán vì rủi ro pháp lý hơn là vì định giá.', tin_xau_ke_tiep='Kết luận điều tra và thời điểm khai trường hoạt động lại; KQKD Q4/2026.'),
      sai=['Biên gộp quý dưới 17%.', 'Chiều tăng: khai trường hoạt động lại và biên gộp quý vượt 25%.'],
      nguon=[('Báo Pháp Luật — Q3, khai trường tạm dừng', 'https://doanhnhan.baophapluat.vn/hoa-chat-duc-giang-dgc-bao-lai-giam-37-khai-truong-quang-tam-dung-hoat-dong-do-dieu-tra.html'),
             ('Nhà Đầu tư — kế hoạch giảm một nửa', 'https://nhadautu.vn/dgc-dat-ke-hoach-loi-nhuan-giam-gan-mot-nua-nguon-quang-tro-thanh-bien-so-d106952.html')]),
 dict(ma='VHC', quy_ktpl=0.065,  # quỹ KTPL: EPS công bố 2024–2025 ≈ 0,93 LN/cp
      ten='Công ty Cổ phần Vĩnh Hoàn', nganh='Thủy sản (cá tra)', loai='dn', pe=(8, 10, 12), g=(-0.05, 0.05, 0.12), db=(-2, -0.5, 0.5),
      tieu_de='Lãi quý dao động 210–480 tỷ theo giá cá tra — P/E 7,7, P/B dưới 1', cat=[CA], sai=['LN quý dưới 150 tỷ.'], nguon=[]),
 dict(ma='TCM', ten='Công ty Cổ phần Dệt may – Đầu tư – Thương mại Thành Công', nganh='Dệt may', loai='dn', pe=(7, 8.5, 10), g=(-0.05, 0.05, 0.1), db=(-1, 0, 1),
      tieu_de='Lãi ~50 tỷ/quý, ROE 8% — P/E 7,8 dưới trung vị', cat=[('Liên tục', 'rui_ro', 'Thuế đối ứng Mỹ', 'Đơn hàng dệt may xuất khẩu phụ thuộc chính sách thuế Mỹ.', 'đơn hàng', 2)],
      sai=['LN quý dưới 30 tỷ.'], nguon=[]),
 dict(ma='HHS', ten='Công ty Cổ phần Đầu tư Dịch vụ Hoàng Huy', nganh='Đầu tư, phân phối xe tải', loai='dn', dg='pb', pb=(0.15, 0.22, 0.3), chia=0.0, g=(-0.3, 0.0, 0.3), db=(-2, 0, 2),
      tieu_de='Q2/2025 có khoản lãi một lần >3.500 tỷ — lợi nhuận thường rất nhỏ, P/B 0,2', cat=[],
      bay='Lãi một lần năm 2025 làm ROE và P/E vô nghĩa; định giá P/B.', sai=['Lỗ quý.'], nguon=[]),
 dict(ma='CDC', ten='Công ty Cổ phần Chương Dương', nganh='Xây dựng, bất động sản', loai='dn', dg='pb', pb=(0.9, 1.3, 1.7), chia=0.0, g=(-0.3, 0.1, 0.5), db=(-3, 0, 3),
      tieu_de='ROE ~3,5% với P/B ~2 — lợi nhuận chưa đủ đỡ giá', cat=[BDS_LS], sai=['LN quý âm.'], nguon=[]),
 dict(ma='PHR', ten='Công ty Cổ phần Cao su Phước Hòa', nganh='Cao su, khu công nghiệp', loai='dn', pe=(7, 8.5, 10), g=(-0.1, 0.03, 0.1), db=(-5, -2.5, 0), kk=(0.3, 0.5, 0.7),
      tieu_de='Giá cao su và đền bù đất đẩy lãi quý lên ~430 tỷ — cả hai khó lặp lại đều',
      cat=[('Liên tục', 'hai_chieu', 'Giá cao su', 'Giá xuất khẩu tháng 9 cao nhất 13 năm.', 'giá SVR'),
           ('2027', 'catalyst', 'Đền bù đất cao su chuyển KCN', 'Thu nhập đền bù vào lợi nhuận khác theo đợt.', 'tiến độ bàn giao đất')],
      bay='Đỉnh giá cao su và đền bù không đều — hạ biên 2,5 điểm, lấy 50% thu nhập khác, P/E 8,5.', sai=['Giá cao su xuất khẩu dưới 1.900 USD/tấn.'],
      nguon=[('Vietbao — giá cao su 13 năm', 'https://vietbao.vn/9-thang-boi-thu-cua-doanh-nghiep-trong-cao-su-614229.html')]),
]

if __name__ == '__main__':
    chay(SPECS)
