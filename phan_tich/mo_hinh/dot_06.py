# -*- coding: utf-8 -*-
"""Đợt 6 (Claude, 11/12/2026): SBT, PVT, TCX, VRE, PVS, VCG, KBC, BAF, DIG, CTD, GEE, PDR."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
DAU = ('Liên tục', 'hai_chieu', 'Giá dầu', 'EIA dự báo Brent về ~77 USD trong Q4/2027 từ vùng cao năm 2026 — công việc thượng nguồn đi theo giá dầu với độ trễ.', 'Brent, hợp đồng mới')
SPECS = [
 dict(ma='SBT', ten='Công ty Cổ phần Thành Thành Công – Biên Hòa', nganh='Mía đường', loai='dn', pe=(12, 15, 18), g=(-0.05, 0.03, 0.08), db=(-1, 0, 1),
      tieu_de='P/E ~25 cho ROE 6,5% — lợi nhuận mía đường đi ngang, giá cổ phiếu đi trước',
      cat=[('Liên tục', 'hai_chieu', 'Giá đường thế giới và đường nhập lậu', 'Biên gộp ngành đường phụ thuộc giá đường quốc tế và hàng lậu qua biên giới.', 'giá đường ICE')],
      sai=['LN cổ đông quý dưới 120 tỷ.'], nguon=[]),
 dict(ma='PVT', ten='Tổng Công ty Cổ phần Vận tải Dầu khí (PVTrans)', nganh='Vận tải dầu khí', loai='dn', pe=(6, 7.5, 9), g=(-0.15, -0.03, 0.08), db=(-3, -1.5, 0),
      tieu_de='Lãi kỷ lục nhờ cước tàu dầu quanh eo Hormuz — năm 2027 khó giữ mức cước này',
      ld=[('678', 'tỷ LNST Q2/2026 — cao nhất từ khi niêm yết', 'Cước tăng vì địa chính trị',
           'Q2 doanh thu 5.714 tỷ (+32%), biên gộp 17% (cùng kỳ 14%), LNST 678 tỷ (+88%); 6 tháng LNST 1.066 tỷ, đạt 89% kế hoạch 1.200 tỷ. '
           'Đóng góp có phần từ cước tăng và bồi thường liên quan tàu tại eo Hormuz. Q3 LN cổ đông 375 tỷ — đã hạ nhiệt so với Q2.', 'Stockbiz · Người Quan Sát · Tinnhanhchungkhoan')],
      cat=[('Liên tục', 'rui_ro', 'Cước tàu dầu bình thường hóa', 'Cước giảm khi căng thẳng Trung Đông dịu đi; mô hình hạ biên 1,5 điểm trong cơ sở.', 'cước Aframax/MR', 2),
           ('Trung hạn', 'catalyst', 'Trẻ hóa đội tàu', 'Đội tàu mới giữ hợp đồng dài hạn; khấu hao tăng theo.', 'tiếp nhận tàu')],
      bay='Lợi nhuận 2026 có phần đỉnh chu kỳ cước — mô hình hạ biên gộp và dùng P/E 7,5 (trung vị lịch sử 8,6).', sai=['Biên gộp quý dưới 13%.'],
      nguon=[('Stockbiz — Q2 kỷ lục', 'https://stockbiz.vn/tin-tuc/van-tai-bien-quy-22026-nguoi-thang-lon-ke-hut-hoi/41387164'),
             ('Người Quan Sát — nửa năm kỷ lục', 'https://nguoiquansat.vn/pvtrans-pvt-bao-lai-ky-luc-sau-nua-nam-2026-nha-dau-tu-xep-hang-cho-mua-co-phieu-gia-tran-307273.html')]),
 dict(ma='TCX', ten='Công ty Cổ phần Chứng khoán Kỹ Thương (TCBS)', nganh='Chứng khoán', loai='dn', dg='pb', pb=(1.3, 1.6, 1.9), chia=0.2, g=(-0.05, 0.1, 0.2), db=(-3, 0, 2),
      tieu_de='Quý thứ 13 liên tiếp tăng trưởng, lãi kỷ lục — nhưng kỷ lục đến từ sản lượng, biên đang mỏng đi',
      ld=[('2.152', 'tỷ LNTT Q3 — cao nhất lịch sử', 'Tăng nhờ quy mô cho vay và phát hành trái phiếu',
           'LNTT Q3 2.152 tỷ (+6%), 9 tháng 5.708 tỷ (+13%), đạt 76% kế hoạch 7.535 tỷ. Dư nợ cho vay 54.740 tỷ (+24,8% từ đầu năm); thị phần môi giới ~10%, đứng thứ 3. '
           'Phản biện: bán 45.600 tỷ trái phiếu (×2,4) mà thu nhập chỉ +30%; phí môi giới giảm ~40%; chi phí tài chính Q3 +104%. Công ty đang giữ gần 23.000 tỷ trái phiếu.',
           'CafeF · 24hmoney · Elibook (HSC)')],
      cat=[('Liên tục', 'rui_ro', 'Kho trái phiếu doanh nghiệp', 'Gần 23.000 tỷ trái phiếu nắm giữ — rủi ro tín dụng và thanh khoản nếu thị trường trái phiếu xấu đi.', 'thuyết minh FVTPL/AFS', 2),
           ('Liên tục', 'catalyst', 'Lãi suất hạ', 'NHNN hướng lãi suất xuống giúp phía cầu: margin và bán trái phiếu dễ hơn.', 'dư nợ margin')],
      sai=['LNTT quý giảm so cùng kỳ.', 'Nợ xấu trái phiếu phát sinh.'],
      nguon=[('CafeF — Q3 cao nhất lịch sử', 'https://cafef.vn/tcbs-bao-lai-quy-3-2026-cao-nhat-lich-su-loi-nhuan-vuot-2100-ty-dong-18826101821571957.chn'),
             ('Elibook — kỷ lục chạy bằng sản lượng', 'https://elibook.vn/2026/10/24/tcx-ban-trai-phieu-gap-2-4-lan-ma-chi-loi-them-30-ky-luc-dang-chay-bang-san-luong/')]),
 dict(ma='VRE', ten='Công ty Cổ phần Vincom Retail', nganh='Bất động sản bán lẻ', loai='dn', pe=(8, 10, 12), g=(0.03, 0.08, 0.15), db=(-2, 0, 1),
      tieu_de='Cho thuê tăng đều ~8–9%/năm, 2026 không còn khoản lãi bán dự án — P/E 7 lần lợi nhuận cốt lõi',
      ld=[('2.285', 'tỷ doanh thu cho thuê Q3 (+8%)', 'Cốt lõi đều, biên quý 3 giảm',
           'Q3 doanh thu 2.374 tỷ (+5%), LN cổ đông 1.522 tỷ (+11%); 9 tháng LNST 4.737 tỷ, đạt 88% kế hoạch 5.375 tỷ. Biên gộp cho thuê Q3 53% (Q2 61,1%). '
           'Q4/2025 có ~1.900 tỷ lãi chuyển nhượng Vincom NCT không lặp lại. Shophouse ~211.000 m² dự kiến đóng góp từ 2027. Không mở TTTM mới trong Q4/2026.',
           '24hmoney · Báo Pháp Luật · VCCI')],
      cat=[('2027', 'catalyst', 'Bàn giao shophouse', 'Doanh thu bán shophouse ở ba dự án bắt đầu từ 2027 — phần cộng thêm ngoài cho thuê.', 'tiến độ bàn giao'),
           ('Liên tục', 'rui_ro', 'Giao dịch với các công ty cùng tập đoàn', 'Một phần thu nhập tài chính và dự án đến từ hệ sinh thái Vingroup.', 'thuyết minh bên liên quan', 2)],
      bay='Năm 2025 có khoản bán NCT; mô hình bỏ phần này khỏi Q4/2026E.', sai=['Doanh thu cho thuê quý tăng dưới 3%.'],
      nguon=[('24hmoney — Q3, biên cho thuê', 'https://24hmoney.vn/posts/-c55a2852013.html'),
             ('Báo Pháp Luật — 9 tháng 88% kế hoạch', 'https://doanhnhan.baophapluat.vn/vincom-retail-vre-bao-lai-9-thang-dat-4-737-ty-dong-hoan-thanh-88-chi-tieu-nam-2026.html')]),
 dict(ma='PVS', ten='Tổng Công ty Cổ phần Dịch vụ Kỹ thuật Dầu khí Việt Nam', nganh='Dịch vụ dầu khí', loai='dn', san='HNX', pe=(8, 10, 12), g=(-0.1, 0.05, 0.15), db=(-1, 0, 1),
      tieu_de='Lợi nhuận phụ thuộc dự án cơ khí và Lô B — định giá quanh 10 lần lợi nhuận 2027', cat=[DAU,
      ('2027', 'catalyst', 'Lô B – Ô Môn và điện gió ngoài khơi', 'Khối lượng EPC lớn nhất ngành dịch vụ dầu khí trong 2026–2028.', 'giá trị hợp đồng ký mới')],
      sai=['Biên gộp quý dưới 3%.'], nguon=[('Elibook — Luật Dầu khí, nhóm dầu khí', 'https://elibook.vn/?p=124696')]),
 dict(ma='VCG', ten='Tổng Công ty Cổ phần Xuất nhập khẩu và Xây dựng Việt Nam (Vinaconex)', nganh='Xây dựng', loai='dn', dg='pb', pb=(0.6, 0.8, 1.0), chia=0.2, g=(-0.1, 0.05, 0.15), db=(-1, 0, 1),
      tieu_de='Quý 4/2025 có khoản lãi thoái vốn hơn 3.000 tỷ — lợi nhuận thường chỉ ~250 tỷ/quý',
      cat=[('Liên tục', 'catalyst', 'Đầu tư công', 'Giải ngân đầu tư công đẩy khối lượng xây lắp hạ tầng.', 'giải ngân vốn đầu tư công')],
      bay='Q4/2025 có khoản lãi một lần; mô hình bỏ khỏi Q4/2026E và định giá theo sổ sách.', sai=['Biên gộp xây lắp dưới 5%.'], nguon=[]),
 dict(ma='KBC', ten='Tổng Công ty Phát triển Đô thị Kinh Bắc', nganh='Bất động sản khu công nghiệp', loai='dn', dg='pb', pb=(0.6, 0.85, 1.1), chia=0.0, g=(-0.3, 0.2, 0.6), db=(-3, 0, 3),
      tieu_de='Quý 3 lãi 911 tỷ nhờ bàn giao đất — nhưng tiền lãi vay thực trả gần gấp đôi lợi nhuận',
      ld=[('1.724', 'tỷ lãi vay thực trả Q3', 'Bàn giao được đất, nhưng nợ phình nhanh hơn',
           'Q3 doanh thu 3.187 tỷ (+137%), LN cổ đông 911 tỷ (+197%), vượt dự báo các CTCK. 9 tháng LNST ~1.200 tỷ trên kế hoạch 3.000 tỷ — Q4 phải lãi ~1.860 tỷ. '
           'Nợ vay ~32.700 tỷ cuối Q2 (×3,2 so cuối 2024), dòng tiền kinh doanh 9 tháng vẫn âm. Quỹ đất KCN >4.500 ha; Tràng Duệ 3, Tân Tập, Phú Bình bàn giao từ 2027; Tràng Cát lùi ghi nhận.',
           'Viettimes · Elibook · Thời báo Tài chính · TCBS')],
      cat=[('2027', 'catalyst', 'Quỹ đất KCN mới', 'Tràng Duệ 3 (653 ha), Tân Tập, Phú Bình bàn giao từ 2027; FDI vào miền Bắc là cầu.', 'diện tích bàn giao'),
           ('Liên tục', 'rui_ro', 'Đòn bẩy', 'Lãi vay thực trả vượt lợi nhuận; cần bàn giao đều để trả nợ.', 'nợ vay, dòng tiền', 3)],
      bay='Lợi nhuận theo đợt bàn giao — định giá P/B.', sai=['Q4/2026 lãi dưới 1.000 tỷ.', 'Nợ vay vượt 40.000 tỷ.'],
      nguon=[('Viettimes — Q3', 'https://viettimes.vn/kinh-bac-cua-ong-dang-thanh-tam-lai-dot-bien-trong-quy-iii-nho-dau-post206918.html'),
             ('Elibook — lãi vay thực trả', 'https://elibook.vn/2026/10/21/kbc-lai-911-ty-trong-quy-3-tra-1724-ty-tien-lai-cung-quy/')]),
 dict(ma='BAF', ten='Công ty Cổ phần Nông nghiệp BAF Việt Nam', nganh='Chăn nuôi', loai='dn', dg='pb', pb=(1.0, 1.4, 1.8), chia=0.0, g=(0.0, 0.15, 0.3), db=(-2, 0, 2),
      tieu_de='Doanh thu +82% nhưng giá heo về sát hòa vốn — LN quý 3 chỉ 21 tỷ',
      ld=[('21', 'tỷ LNST Q3', 'Quy mô tăng, giá heo giảm',
           'Q3 doanh thu 2.067 tỷ (+82%), LNST 21 tỷ (−6%); 9 tháng ~331 tỷ (−9%). Giá thịt heo Q3 bình quân 56.100 đ/kg (−11% so quý trước); tháng 10 heo hơi 46–49 nghìn đ/kg, sát hòa vốn ngành. '
           'Kế hoạch 2026 tham vọng (lãi ×8); dự án trại heo tầng 12.000 tỷ vận hành từ Q3/2027.', 'CafeF · Người Quan Sát · Báo Pháp Luật')],
      cat=[('Liên tục', 'rui_ro', 'Giá heo hơi', 'Biên gộp đi theo giá heo; dưới 50 nghìn đ/kg là vùng hòa vốn.', 'giá heo hơi', 3),
           ('Q3/2027', 'catalyst', 'Trại heo tầng', '64.000 nái, 1,6 triệu heo thịt/năm — cần vốn lớn, rủi ro pha loãng.', 'tiến độ dự án')],
      sai=['LNST quý âm.'], nguon=[('CafeF — BAF 9 tháng', 'https://cafef.vn/baf-bao-lai-gan-331-ty-dong-sau-9-thang-18826103020115074.chn'),
                                    ('Người Quan Sát — giá heo quý 4', 'https://nguoiquansat.vn/gia-heo-tiep-tuc-lao-doc-trong-thang-dau-quy-iv-hoa-phat-hoang-anh-gia-lai-doi-mat-ap-luc-loi-nhuan-327868.html')]),
 dict(ma='DIG', ten='Tổng Công ty Cổ phần Đầu tư Phát triển Xây dựng (DIC Corp)', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.55, 0.8, 1.05), chia=0.0, g=(-0.3, 0.2, 0.6), db=(-3, 0, 3),
      tieu_de='Lợi nhuận dồn theo dự án, ROE ~7% — định giá quanh 0,8 lần sổ sách', cat=[BDS_LS],
      bay='Q4/2025 có bàn giao lớn — không ngoại suy.', sai=['Không có dự án mới bàn giao năm 2027.'], nguon=[]),
 dict(ma='CTD', ten='Công ty Cổ phần Xây dựng Coteccons', nganh='Xây dựng', loai='dn', pe=(8, 10, 12), g=(0.0, 0.1, 0.2), db=(-0.5, 0, 0.5),
      tieu_de='Doanh thu Q3 >11.000 tỷ nhưng biên mỏng — lợi nhuận ~300 tỷ/quý', cat=[('Liên tục', 'catalyst', 'FDI công nghiệp', 'Nhà xưởng FDI là mảng hợp đồng lớn của Coteccons.', 'giá trị trúng thầu')],
      sai=['Biên gộp dưới 3%.'], nguon=[]),
 dict(ma='GEE', ten='Công ty Cổ phần Điện lực GELEX (GELEX Electric)', nganh='Thiết bị điện', loai='dn', pe=(11, 14, 17), g=(0.05, 0.15, 0.25), db=(-1, 0, 1),
      tieu_de='Thiết bị điện tăng ~50%, lợi nhuận cốt lõi +32% — ROE 30% với P/E ~15',
      ld=[('+50%', 'doanh thu Q3', 'Nhu cầu thiết bị điện, cáp điện mạnh',
           'Q3 doanh thu 9.672 tỷ (+50%), LNTT 1.013 tỷ; 9 tháng LNTT 2.718 tỷ, đạt 100,5% kế hoạch năm, lợi nhuận cốt lõi +32%. Biên gộp nửa đầu năm giảm 15,9% → 14,3% vì giá vốn tăng nhanh hơn. '
           'Q3/2025 có khoản lãi thoái vốn lớn nên so cùng kỳ LNTT không cùng nền. Phát hành thưởng 75% đã thực hiện tháng 5/2026.', 'CafeF · Tạp chí Công Thương · VCCI')],
      cat=[('Liên tục', 'catalyst', 'Đầu tư lưới điện', 'Quy hoạch điện VIII và cải tạo lưới kéo nhu cầu cáp, máy biến áp.', 'doanh thu quý'),
           ('Liên tục', 'rui_ro', 'Giá đồng, nhôm', 'Giá kim loại cao làm biên gộp giảm nếu không chuyển được vào giá bán.', 'biên gộp', 2)],
      sai=['Doanh thu quý tăng dưới 10%.', 'Biên gộp dưới 12%.'],
      nguon=[('CafeF — lợi nhuận cốt lõi +32%', 'https://cafef.vn/gelex-electric-vuot-ke-hoach-nam-loi-nhuan-cot-loi-tang-32-18826102907344609.chn'),
             ('Tạp chí Công Thương — biên gộp nửa đầu', 'https://tapchicongthuong.vn/gelex-electric--gee-lai-nua-dau-nam-tang-28-don-du-dia-tang-truong-lon-535052.htm')]),
 dict(ma='PDR', ten='Công ty Cổ phần Phát triển Bất động sản Phát Đạt', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.45, 0.65, 0.85), chia=0.0, g=(-0.3, 0.5, 2.0), db=(-3, 0, 3),
      tieu_de='Doanh thu gần như bằng 0 trong ba quý — giá phụ thuộc dự án bàn giao tiếp theo', cat=[BDS_LS],
      bay='Không có dòng doanh thu đều; P/B là thước đo duy nhất.', sai=['Thêm hai quý doanh thu dưới 100 tỷ.'], nguon=[]),
]

if __name__ == '__main__':
    chay(SPECS)
