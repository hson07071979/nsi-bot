# -*- coding: utf-8 -*-
"""Đợt 9 (Claude, 11/12/2026): ACV, GVR, HVN, MVN, SAB, NVB, VEA, OCB, BCM, VGC, SJS, PHP."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
KCN = ('Liên tục', 'catalyst', 'Dòng FDI vào khu công nghiệp', 'Nhu cầu thuê đất KCN phía Bắc và phía Nam vẫn cao; ghi nhận theo đợt bàn giao.', 'diện tích bàn giao mới')
CANG = ('Liên tục', 'hai_chieu', 'Sản lượng container và thuế quan Mỹ', 'Xuất nhập khẩu tăng gần 30% kéo sản lượng; thuế đối ứng của Mỹ là biến số cho 2027.', 'sản lượng TEU tháng')
SPECS = [
 dict(ma='ACV', ten='Tổng Công ty Cảng hàng không Việt Nam', nganh='Cảng hàng không', loai='dn', san='HOSE', pe=(12, 14, 17), g=(0.03, 0.08, 0.12), db=(-4, -1, 1),
      tieu_de='Khách +12,7% nhưng LNST quý 3 −35% — giá vốn tăng nhanh hơn doanh thu trước khi Long Thành vào khấu hao',
      ld=[('−35%', 'LNST quý 3 so cùng kỳ', 'Biên gộp rơi từ 62% xuống 47%',
           'Q3 phục vụ 33,1 triệu lượt khách (+12,7%), 9 tháng 94,1 triệu (+8,6%). Nhưng doanh thu thuần Q3 6.066 tỷ (−6%), giá vốn +29%, LNTT 2.537 tỷ (−36%), LNST hợp nhất ~2.083 tỷ (−35%). '
           'Lũy kế 9 tháng LNTT chỉ −2,5% nhờ nửa đầu năm. DSC hạ dự phóng LNTT 2026 xuống ~13.864 tỷ; chi phí là áp lực chính.', 'Mekong ASEAN · DSC · Thương hiệu & Công luận')],
      cat=[('2026–2027', 'hai_chieu', 'Sân bay Long Thành vào khai thác', 'Nguồn thu mới về dài hạn, nhưng khấu hao và lãi vay của dự án lớn sẽ ép lợi nhuận những năm đầu.', 'khấu hao, chi phí lãi', 2),
           ('Liên tục', 'rui_ro', 'Giá vốn tăng nhanh hơn doanh thu', 'Biên gộp Q3 47% so với 62% cùng kỳ; nếu không hồi, LN 2027 thấp hơn mô hình.', 'biên gộp quý', 2)],
      sai=['Biên gộp quý dưới 45% hai quý liên tiếp.'],
      nguon=[('Mekong ASEAN — LN Q3 −35%', 'https://mekongasean.vn/acv-giam-gan-3700-nhan-su-loi-nhuan-quy-3-giam-35-61373.html'),
             ('DSC — cập nhật Q3', 'https://www.dsc.com.vn/en/bao-cao-phan-tich/acv-capnhat26q3'),
             ('Thương hiệu & Công luận — 9 tháng', 'https://thuonghieucongluan.com.vn/acv-vuot-31-chi-tieu-loi-nhuan-nam-sau-9-thang-a338266.html')]),
 dict(ma='GVR', ten='Tập đoàn Công nghiệp Cao su Việt Nam', nganh='Cao su, khu công nghiệp', loai='dn', pe=(11, 13, 16), g=(-0.1, 0.03, 0.1), db=(-4, -1.5, 0),
      tieu_de='Lãi 9 tháng +71%, quý 3 cao nhất nhiều năm — giá mủ ở đỉnh 13 năm là đỉnh chu kỳ, không phải nền mới',
      ld=[('+71%', 'LN cổ đông 9 tháng', 'Giá cao su và đất KCN cùng góp',
           'Giá cao su xuất khẩu tháng 9/2026 bình quân 2.323 USD/tấn, cao nhất gần 13 năm; GVR ước LNTT cả năm >6.800 tỷ, vượt 52% kế hoạch, nhờ mủ cao su và cho thuê đất khu công nghiệp. '
           'Malaysia, Indonesia tăng mua mủ Việt Nam. Ngoài lợi nhuận, GVR giữ quỹ đất rất lớn có thể chuyển đổi sang KCN — phần giá trị này không nằm trong mô hình P/E.', 'Báo Pháp Luật · Vietbao · Dân Việt')],
      cat=[('Liên tục', 'rui_ro', 'Giá cao su quay đầu', 'Giá mủ đang ở đỉnh 13 năm; mỗi 10% giá bán đổi biên gộp vài điểm %.', 'giá cao su SICOM, TOCOM', 3),
           KCN, ('Dài hạn', 'catalyst', 'Chuyển đổi đất cao su sang KCN', 'Quỹ đất lớn nhất ngành — giá trị thực hiện theo từng dự án được duyệt.', 'dự án KCN mới được phê duyệt')],
      bay='Giá mủ ở đỉnh 13 năm — mô hình hạ biên 1,5 điểm cho 2027.', sai=['Giá cao su giảm hơn 20% từ đỉnh.'],
      nguon=[('Báo Pháp Luật — ước lãi cả năm', 'https://doanhnhan.baophapluat.vn/cao-su-viet-nam-gvr-uoc-lai-hon-6-800-ty-dong-loi-nhuan-ca-nam-du-bao-vuot-52-ke-hoach.html'),
             ('Vietbao — 9 tháng bội thu ngành cao su', 'https://vietbao.vn/9-thang-boi-thu-cua-doanh-nghiep-trong-cao-su-614229.html')]),
 dict(ma='HVN', ten='Tổng Công ty Hàng không Việt Nam (Vietnam Airlines)', nganh='Hàng không', loai='dn', pe=(7, 9, 11), g=(0.0, 0.08, 0.12), db=(-2, 1, 2.5),
      tieu_de='Doanh thu 9 tháng +28%, nhưng quý 2 lỗ và quý 3 lãi −56% — nhiên liệu quyết định lợi nhuận',
      ld=[('114.480', 'tỷ doanh thu 9 tháng (+28%)', 'Bay nhiều hơn nhưng lãi mỏng hơn',
           'Q3 tổng doanh thu hợp nhất ~39.168 tỷ, LNTT 470 tỷ (−46%), LNST ~320 tỷ (−56%); biên gộp ~7,3% so với 12,5% cùng kỳ. Q2 lỗ cổ đông mẹ 735 tỷ — lỗ đầu tiên sau hơn hai năm — vì giá Jet A-1 tăng. '
           '9 tháng LNST ~4.172 tỷ, chủ yếu từ quý 1. Vốn chủ mới dương trở lại sau tái cấu trúc nên P/B cao không có nhiều ý nghĩa.', 'VNBusiness · Thời báo Tài chính · TCBS')],
      cat=[('Liên tục', 'hai_chieu', 'Giá nhiên liệu bay', 'Nhiên liệu ~1/3 chi phí; giá Jet A-1 bật lại thì lợi nhuận cả năm thấp hơn đáng kể (TCBS).', 'giá Jet A-1', 3),
           ('2027', 'catalyst', 'Đề án tái cơ cấu, tăng vốn', 'Hoàn tất tăng vốn giúp giảm đòn bẩy và chi phí lãi.', 'tiến độ phát hành')],
      sai=['LN cổ đông quý âm lần nữa.'],
      nguon=[('Thời báo Tài chính — 9 tháng', 'https://thoibaotaichinhvietnam.vn/vietnam-airlines-lai-gan-4-700-ty-dong-tren-nen-doanh-thu-tram-nghin-ty-va-nhan-doi-danh-muc-dau-tu-206224.html'),
             ('VNBusiness — sức ép lợi nhuận', 'https://vnbusiness.vn/vietnam-airlines-tang-doanh-thu-loi-nhuan-van-chiu-suc-ep-lon.html')]),
 dict(ma='MVN', ten='Tổng Công ty Hàng hải Việt Nam (VIMC)', nganh='Cảng biển, vận tải biển', loai='dn', san='HOSE', pe=(14, 18, 22), g=(0.03, 0.12, 0.2), db=(-2, -0.5, 1),
      tieu_de='Doanh thu quý 3 +50%, LNST chỉ +1% — 9 tháng lãi +55% nhưng P/E ~22 đã trả cho tăng trưởng',
      ld=[('+55%', 'LNST hợp nhất 9 tháng', 'Cảng dẫn sóng, vận tải biển kéo biên',
           'Q3 doanh thu thuần ~7.940 tỷ (+50%), LNST hợp nhất ~903 tỷ (+1%); 9 tháng LNST ~2.977 tỷ (+55%). Các cảng thuộc VIMC (Cảng Hải Phòng, Cảng Sài Gòn, liên doanh Cái Mép) dẫn tăng trưởng nhờ xuất nhập khẩu tăng gần 30%.',
           'VCCI · Báo Pháp Luật')],
      cat=[CANG, ('Liên tục', 'rui_ro', 'Cước vận tải biển giảm', 'Đội tàu nhạy với cước thuê tàu; quý 3 biên đã co.', 'chỉ số cước', 2)],
      sai=['LNST quý dưới 600 tỷ.'],
      nguon=[('Báo Pháp Luật — nhóm cảng biển Q3', 'https://doanhnhan.baophapluat.vn/nhom-doanh-nghiep-cang-bien-but-pha-doanh-thu-nhung-phan-hoa-manh-ve-loi-nhuan-quy-ba.html'),
             ('VCCI — cảng biển bứt phá doanh thu', 'https://vcci.com.vn/tin-tuc/nhom-doanh-nghiep-cang-bien-but-pha-doanh-thu')]),
 dict(ma='SAB', ten='Tổng Công ty Cổ phần Bia – Rượu – Nước giải khát Sài Gòn (Sabeco)', nganh='Đồ uống', loai='dn', pe=(11, 13, 15), g=(0.0, 0.04, 0.08), db=(-1, 0, 0.5),
      tieu_de='Lãi 9 tháng +9%, cổ tức tiền 30% — tăng trưởng chậm, giá trả cho dòng tiền đều',
      ld=[('3.761', 'tỷ LNST 9 tháng (+8,9%)', 'Biên gộp tốt hơn, chi phí bán hàng ăn bớt',
           'Q3 doanh thu 6.684 tỷ (+3,8%), lãi gộp +6,7%, nhưng LN cổ đông 1.232 tỷ (−9,4%) do chi phí bán hàng +10% và nền thu nhập khác cùng kỳ cao. 9 tháng doanh thu 20.029 tỷ (+5,1%), đạt 76% kế hoạch lợi nhuận. '
           'Tạm ứng cổ tức tiền 30% (3.000 đ/cp); tiền nhàn rỗi >18.500 tỷ gửi ngân hàng.', 'BBW · Báo Quốc tế · VCCI')],
      cat=[('Quý 1/2027', 'catalyst', 'Mùa Tết', 'Quý cao điểm tiêu thụ bia.', 'sản lượng quý 1'),
           ('Liên tục', 'rui_ro', 'Thuế tiêu thụ đặc biệt và Nghị định 100', 'Lộ trình tăng thuế TTĐB với bia từ 2027 làm giá bán lẻ tăng, sản lượng giảm.', 'sản lượng, giá bán', 2)],
      sai=['Doanh thu quý giảm so cùng kỳ hai quý liên tiếp.'],
      nguon=[('BBW — LN Q3', 'https://bbw.vn/loi-nhuan-quy-iii-cua-sabeco-giam-chu-yeu-do-nen-so-sanh-cao-61245.html'),
             ('Báo Quốc tế — 9 tháng, cổ tức', 'https://baoquocte.vn/sabeco-lai-3-761-ty-dong-sau-9-thang-tam-ung-co-tuc-tien-mat-30-468065.html')]),
 dict(ma='NVB', ten='Ngân hàng TMCP Quốc Dân (NCB)', nganh='Ngân hàng', loai='nh', san='HNX', g=(0.1, 0.25, 0.35), dp=(1.6, 1.15, 0.9), q4=dict(nii=1500, phi=150, toi=1700, cp=650, dp=350),
      tieu_de='Lãi 9 tháng ×2,4, vượt kế hoạch — nhưng ROE 4 quý mới ~6% mà P/B đã 1,8',
      ld=[('+141%', 'LN 9 tháng', 'Tái cơ cấu bắt đầu ra lợi nhuận',
           '9 tháng lợi nhuận ~1.574 tỷ (+141%), kỷ lục từ khi thành lập; Q3 ~847 tỷ (+66% so Q2). Thu nhập lãi thuần 9 tháng ~3.334 tỷ (+71%). Tổng tài sản ~238.221 tỷ. '
           'Nền so sánh 2025 thấp (Q4/2025 lỗ 652 tỷ khi xử lý tồn đọng). Giá hiện trả trước cho ROE tương lai cao hơn nhiều mức hiện tại.', 'Thời báo Tài chính · VNBA · Người Quan Sát')],
      cat=[('Liên tục', 'rui_ro', 'Tồn đọng tài sản cũ', 'Xử lý nợ cũ có thể làm một quý lỗ như Q4/2025.', 'dự phòng quý', 3),
           ('2027', 'catalyst', 'Tăng vốn, đổi nhận diện', 'Tăng vốn mạnh giúp mở rộng tín dụng nhưng pha loãng.', 'phát hành mới')],
      sai=['Lỗ một quý do trích dự phòng.'],
      nguon=[('VNBA — LN 9 tháng', 'https://vnba.org.vn/vi/ncb--loi-nhuan-sau-thue-9-thang-dat-gan-1-574-ty-dong--tang-141-4-24078.htm'),
             ('Thời báo Tài chính — vượt kế hoạch', 'https://thoibaotaichinhvietnam.vn/ncb-giu-vung-da-tang-truong-vuot-ke-hoach-kinh-doanh-nam-2026-sau-9-thang-206070.html')]),
 dict(ma='VEA', ten='Tổng Công ty Máy động lực và Máy nông nghiệp Việt Nam (VEAM)', nganh='Ô tô, xe máy (liên doanh)', loai='dn', san='HOSE', pe=(5.5, 6.5, 7.5), g=(0.0, 0.05, 0.1), db=(-1, 0, 0.5), kk=(0.85, 1.0, 1.08),
      tieu_de='~88% lợi nhuận đến từ Honda, Toyota, Ford — P/E 5 vì tiền nằm ở liên doanh, cổ tức về theo năm',
      ld=[('88%', 'LNST nửa đầu năm đến từ liên doanh', 'Một công ty nắm cổ phần ba hãng xe',
           'Nửa đầu 2026 LNST 3.982 tỷ (+17%), trong đó lãi liên doanh, liên kết 3.521 tỷ. VEAM nắm 30% Honda Việt Nam, 20% Toyota Việt Nam, gián tiếp 25% Ford Việt Nam; từ 2018 đã nhận >54.000 tỷ cổ tức. '
           'Ngày 12/3/2026 bị cơ quan thuế xử phạt vì chưa kê đủ nghĩa vụ thuế trên lãi cho vay công ty con.', 'Doanh nghiệp Hội nhập · Stockbiz')],
      cat=[('Liên tục', 'hai_chieu', 'Thị trường xe máy, ô tô', 'Lợi nhuận đi theo sản lượng Honda xe máy và Toyota; xe điện là rủi ro dài hạn cho xe máy xăng.', 'sản lượng VAMM, VAMA'),
           ('Liên tục', 'rui_ro', 'Thoái vốn nhà nước, cổ đông nhỏ', 'Lịch thoái vốn chưa rõ; cổ tức tiền phụ thuộc chính sách chủ sở hữu.', 'kế hoạch thoái vốn', 1)],
      sai=['Lãi liên doanh quý giảm hơn 20% so cùng kỳ.'],
      nguon=[('Doanh nghiệp Hội nhập — cổ tức từ Honda, Toyota', 'https://doanhnghiephoinhap.vn/doanh-nghiep-ngoi-khong-cung-nhan-deu-dan-hang-nghin-ty-dong-co-tuc-tu-honda-toyota-vua-bi-truy-thu-thue-139739.html'),
             ('Stockbiz — 54.000 tỷ cổ tức', 'https://stockbiz.vn/tin-tuc/vea-doanh-nghiep-nha-nuoc-thu-hon-54000-ty-dong-co-tuc-tu-ba-lien-doanh-o-to/41306852')]),
 dict(ma='OCB', ten='Ngân hàng TMCP Phương Đông (OCB)', nganh='Ngân hàng', loai='nh', g=(0.03, 0.1, 0.15), dp=(1.6, 1.2, 0.95),
      tieu_de='LNTT 9 tháng +20% nhưng nợ xấu lên ~4% — P/B 0,85 là giá cho chất lượng tài sản',
      ld=[('3,99%', 'tỷ lệ nợ xấu cuối Q3', 'Lợi nhuận tăng, nợ xấu tăng nhanh hơn',
           'LNTT 9 tháng ~4.123 tỷ (+20%), mới 59% kế hoạch 6.960 tỷ; Q3 ~1.653 tỷ (+8%). Nợ xấu 8.769 tỷ (+38% từ đầu năm), nhóm 5 chiếm ~67%; '
           'dự phòng 9 tháng 1.888 tỷ (+41%), bao phủ nợ xấu chỉ ~58%.', 'Viettimes · Vietbao · CafeF')],
      cat=[('Liên tục', 'rui_ro', 'Nợ xấu nhóm 5 cao, bao phủ thấp', 'Nếu phải nâng bao phủ lên 80%, cần thêm ~2.000 tỷ dự phòng.', 'nợ xấu, bao phủ', 3)],
      sai=['Nợ xấu vượt 4,5%.'],
      nguon=[('Viettimes — nợ xấu tăng 38%', 'https://viettimes.vn/no-xau-ocb-tang-38-hon-5800-ty-dong-la-no-co-kha-nang-mat-von-post207520.html'),
             ('CafeF — LN 9 tháng', 'https://cafef.vn/ocb-tang-truong-loi-nhuan-hon-20-sau-9-thang-188261026153730203.chn')]),
 dict(ma='BCM', ten='Tổng Công ty Đầu tư và Phát triển Công nghiệp (Becamex IDC)', nganh='Bất động sản khu công nghiệp', loai='dn', dg='pb', pb=(1.0, 1.3, 1.6), chia=0.1, g=(-0.3, 0.2, 0.6), db=(-5, 0, 3),
      tieu_de='LN 9 tháng −62%, nợ vay >26.000 tỷ — giá trị nằm ở quỹ đất, lợi nhuận đến theo đợt',
      ld=[('26.000', 'tỷ nợ vay', 'Lợi nhuận chạm đáy nhiều quý, đòn bẩy cao',
           'Nửa đầu 2026 LNST 320 tỷ (−83%); Q3 doanh thu ~941 tỷ (+14%), LNST ~579 tỷ (+37%). 9 tháng vẫn giảm hơn 60%. Nợ vay vượt 26.000 tỷ, dòng tiền kinh doanh âm. '
           'Vừa tất toán 2.500 tỷ trái phiếu và huy động thêm. Động lực kỳ vọng: khu tái định cư Hòa Lợi, KCN mới ở Bình Dương cũ.', 'VNBusiness · Báo Pháp Luật · Người Quan Sát')],
      cat=[KCN, ('Liên tục', 'rui_ro', 'Đòn bẩy và đáo hạn trái phiếu', 'Chi phí lãi lớn; cần bán đất đều để trả nợ.', 'nợ vay, dòng tiền', 3), BDS_LS],
      sai=['LN cổ đông 2027 dưới 1.000 tỷ.'],
      nguon=[('Báo Pháp Luật — 9 tháng', 'https://doanhnhan.baophapluat.vn/becamex-idc-bcm-loi-nhuan-9-thang-giam-sau-ganh-nang-no-vay-vuot-26-000-ty-dong.html'),
             ('VNBusiness — nợ vay', 'https://vnbusiness.vn/becamex-idc-ganh-hon-26000-ty-dong-no-vay-loi-nhuan-suy-giam.html')]),
 dict(ma='VGC', ten='Tổng Công ty Viglacera', nganh='Vật liệu xây dựng, KCN', loai='dn', pe=(9, 11, 13), g=(-0.05, 0.08, 0.18), db=(-4, -1.5, 0),
      tieu_de='Lãi quý 3 gấp 5 nhờ bàn giao 45 ha KCN biên 71% — đẹp nhưng khó lặp lại mỗi quý',
      ld=[('×5', 'LN cổ đông Q3 so cùng kỳ', 'KCN gánh, kính và gương có lãi trở lại',
           'Q3 doanh thu ~3.795 tỷ (+17%), LN cổ đông 464 tỷ. Mảng KCN bàn giao ~45 ha, doanh thu 948 tỷ (+51%), biên gộp 71% (cùng kỳ 47%); biên hợp nhất 31,9% (21,3%). '
           'Mảng kính, gương chuyển từ lỗ sang lãi. Kế hoạch 2026 lãi 1.800 tỷ.', 'Báo Pháp Luật · Viettimes · Elibook')],
      cat=[KCN, ('Liên tục', 'rui_ro', 'Vật liệu xây dựng phụ thuộc BĐS', 'Gạch ốp lát, sứ, kính đi theo nhu cầu xây dựng dân dụng.', 'doanh thu VLXD', 2)],
      bay='Biên KCN 71% quý 3 là mức đặc biệt — mô hình hạ biên 1,5 điểm cho 2027.', sai=['LN cổ đông quý dưới 200 tỷ.'],
      nguon=[('Báo Pháp Luật — LN Q3 gấp 5', 'https://doanhnhan.baophapluat.vn/viglacera-vgc-lai-quy-iii-tang-gap-5-2-lan-mang-kinh-va-guong-chuyen-tu-lo-sang-lai.html'),
             ('Viettimes — động lực tăng 400%', 'https://viettimes.vn/dong-luc-nao-giup-viglacera-lai-tang-400-post207440.html')]),
 dict(ma='SJS', ten='Công ty Cổ phần SJ Group (Sudico)', nganh='Bất động sản', loai='dn', dg='pb', pb=(1.5, 2.0, 2.6), chia=0.1, g=(-0.6, -0.3, 0.1), db=(-5, 0, 3),
      tieu_de='Quý 3 lãi 1.012 tỷ, gấp hơn 300 lần — Nam An Khánh là đợt ghi nhận, không phải lợi nhuận đều',
      ld=[('1.012', 'tỷ LNST Q3', 'Một dự án quyết định cả năm',
           'Q3 doanh thu 1.785 tỷ (×67), LNST 1.012 tỷ (×327) nhờ kinh doanh dự án Nam An Khánh; 9 tháng doanh thu 2.543 tỷ (+586%), LNST 1.432 tỷ (+720%), vượt kế hoạch doanh thu năm. '
           'Nền Q3/2025 chỉ ~3 tỷ. ROE 4 quý ~40% là do một đợt ghi nhận — P/E thấp là ảo nên định giá theo P/B.', 'Báo Pháp Luật · Thương hiệu & Công luận')],
      cat=[('2027', 'rui_ro', 'Không còn đợt ghi nhận lớn', 'Lợi nhuận 2027 phụ thuộc phần còn lại của Nam An Khánh và dự án mới.', 'doanh thu chưa thực hiện', 3), BDS_LS],
      bay='Lợi nhuận 2026 là đỉnh ghi nhận dự án — mô hình cho doanh thu 2027 giảm 30%.', sai=['Không có dự án mới mở bán trong 2027.'],
      nguon=[('Báo Pháp Luật — LN Q3 kỷ lục', 'https://doanhnhan.baophapluat.vn/sj-group-sjs-bao-lai-quy-3-ky-luc-khoan-thu-nghin-ty-tu-du-an-nam-an-khanh-giup-vuot-chi-tieu-nam.html')]),
 dict(ma='PHP', ten='Công ty Cổ phần Cảng Hải Phòng', nganh='Cảng biển', loai='dn', san='HNX', pe=(8, 10, 12), g=(0.03, 0.12, 0.2), db=(-3, -1, 0.5),
      tieu_de='LNST 9 tháng +81%, quý 3 +52% — Lạch Huyện và liên doanh với MSC kéo lợi nhuận',
      ld=[('+81%', 'LNST 9 tháng', 'Doanh thu và biên cùng tăng',
           '9 tháng doanh thu ~2.625 tỷ (+35,5%), LNST ~1.287 tỷ (+80,7%); Q3 doanh thu 930 tỷ (+33%), LNST 451 tỷ (+52%). LNTT 9 tháng công ty mẹ ~1.547 tỷ, đã vượt kế hoạch năm 1.520 tỷ. '
           'Liên doanh với MSC đóng góp lớn; cảng nước sâu Lạch Huyện 3–4 là động lực sản lượng. Nắm >2.200 tỷ tiền mặt.', 'VCCI · Stockbiz · Tạp chí Công Thương')],
      cat=[CANG, ('2027', 'catalyst', 'Bến Lạch Huyện mới', 'Thêm công suất nước sâu cho tàu mẹ.', 'sản lượng Lạch Huyện')],
      sai=['LNST quý dưới 300 tỷ.'],
      nguon=[('VCCI — cảng biển Q3', 'https://vcci.com.vn/tin-tuc/nhom-doanh-nghiep-cang-bien-but-pha-doanh-thu'),
             ('FPTS — báo cáo định giá lần đầu', 'https://file.fpts.com.vn/FileStore2/File/2026/08/19/PHPBAO_CAO_DINH_GIA_LAN_DAU082026_0da06bf1.pdf')]),
]

if __name__ == '__main__':
    chay(SPECS)
