# -*- coding: utf-8 -*-
"""Đợt 9 (Claude, 11/12/2026): GVR, HVN, VC3, HHV, KOS, HHP, SAB, HAH, NT2, SJS, DPG, KHG."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
SPECS = [
 dict(ma='GVR', ten='Tập đoàn Công nghiệp Cao su Việt Nam', nganh='Cao su, khu công nghiệp', loai='dn', pe=(13, 16, 19), g=(-0.08, 0.03, 0.1), db=(-5, -2.5, 0), kk=(0.5, 0.75, 1.0),
      tieu_de='Lãi quý 3 kỷ lục >3.300 tỷ nhờ giá cao su cao nhất 13 năm và tiền đền bù đất — cả hai khó lặp lại đều',
      ld=[('+76%', 'LN ròng Q3', 'Giá mủ cao và thu nhập đền bù',
           'Q3 doanh thu ~9.500 tỷ (+2,3%), LN ròng >3.300 tỷ (+76%, kỷ lục). Giá cao su xuất khẩu tháng 9 bình quân 2.323 USD/tấn (+30%), cao nhất gần 13 năm. '
           'Đồng Nai đẩy nhanh thu hồi ~4.300 ha đất cao su làm hạ tầng — tiền đền bù vào lợi nhuận khác. MBS: lợi nhuận tốt nhưng dư địa tăng giá không cao.', '24hmoney · Vietbao · MBS · VDSC')],
      cat=[('Liên tục', 'hai_chieu', 'Giá cao su', 'Nguồn cung thiếu giữ giá cao; Trung Quốc giảm nhập cao su Việt Nam là rủi ro.', 'giá SVR10', 2),
           ('2027', 'catalyst', 'Chuyển đất cao su sang KCN', 'Hiệp Thạnh, Nam Tân Uyên 3, Rạch Bắp... cho thuê đất KCN.', 'diện tích cho thuê')],
      bay='Giá cao su đỉnh 13 năm và đền bù đất là phần không đều. Mô hình hạ biên 2,5 điểm và lấy 75% thu nhập khác 2026.', sai=['Giá cao su xuất khẩu dưới 1.900 USD/tấn.'],
      nguon=[('24hmoney — cỗ máy in tiền ngành cao su', 'https://24hmoney.vn/news/lo-dien-co-may-in-tien-cua-nganh-cao-su-c1a2857928.html'),
             ('Vietbao — giá cao su 13 năm', 'https://vietbao.vn/9-thang-boi-thu-cua-doanh-nghiep-trong-cao-su-614229.html')]),
 dict(ma='HVN', ten='Tổng Công ty Hàng không Việt Nam (Vietnam Airlines)', nganh='Hàng không', loai='dn', pe=(8, 10, 12), g=(0.04, 0.1, 0.15), db=(-1, 1.5, 3),
      tieu_de='Giá nhiên liệu làm LNST 9 tháng −42% — năm 2027 phụ thuộc giá Jet A1 hạ nhiệt',
      ld=[('−42%', 'LNST 9 tháng', 'Doanh thu +28%, nhiên liệu ăn hết biên',
           'Doanh thu 9 tháng 114.480 tỷ (+28,5%), LNST 4.172 tỷ (−42%). Q2 lỗ cổ đông mẹ 735 tỷ (biên gộp 4,4%), Q3 LNST 320 tỷ (−56%); chi phí nhiên liệu công ty mẹ Q3 +61%. '
           'Dòng tiền đầu tư âm >11.000 tỷ cho đội bay. P/B 6,5 vì vốn chủ còn mỏng sau lỗ lũy kế.', 'TTTC · VNBusiness · TCBS')],
      cat=[('Liên tục', 'hai_chieu', 'Giá Jet A1', 'Mỗi 10% giá nhiên liệu đổi hàng nghìn tỷ lợi nhuận. EIA dự báo dầu hạ dần năm 2027.', 'giá Jet A1', 3),
           ('2027', 'catalyst', 'Xử lý lỗ lũy kế, thoát diện cảnh báo', 'Lợi nhuận dương giúp tái cơ cấu vốn.', 'vốn chủ sở hữu')],
      bay='Năm 2026 là đáy biên do nhiên liệu; mô hình cho biên 2027 hồi 1,5 điểm.', sai=['Biên gộp quý dưới 6%.'],
      nguon=[('TTTC — 9 tháng', 'https://thitruongtaichinhtiente.vn/vietnam-airlines-thu-hon-114-000-ty-dong-sau-9-thang-loi-nhuan-dat-gan-4-200-ty-dong-86711.html'),
             ('VNBusiness — sức ép nhiên liệu', 'https://vnbusiness.vn/vietnam-airlines-tang-doanh-thu-loi-nhuan-van-chiu-suc-ep-lon.html')]),
 dict(ma='VC3', ten='Công ty Cổ phần Tập đoàn Nam Mê Kông', nganh='Xây dựng, bất động sản', loai='dn', dg='pb', pb=(0.9, 1.3, 1.7), chia=0.0, g=(-0.3, 0.2, 0.6), db=(-3, 0, 3),
      tieu_de='ROE ~5% với P/B 2,2 — giá đi trước lợi nhuận rất xa', cat=[BDS_LS], sai=['LN quý âm.'], nguon=[]),
 dict(ma='HHV', ten='Công ty Cổ phần Đầu tư Hạ tầng Giao thông Đèo Cả', nganh='Hạ tầng giao thông (BOT)', loai='dn', dg='pb', pb=(0.3, 0.42, 0.55), chia=0.0, g=(0.0, 0.08, 0.15), db=(-2, 0, 2),
      tieu_de='Thu phí BOT đều ~150–180 tỷ/quý nhưng ROE ~5% — P/B 0,4 phản ánh nợ lớn', cat=[('Liên tục', 'catalyst', 'Lưu lượng xe và dự án mới', 'Các dự án cao tốc mới cần vốn lớn, pha loãng.', 'phát hành thêm')],
      sai=['LN cổ đông quý dưới 100 tỷ.'], nguon=[]),
 dict(ma='KOS', ten='Công ty Cổ phần KOSY', nganh='Bất động sản, xây dựng', loai='dn', dg='pb', pb=(0.12, 0.2, 0.28), chia=0.0, g=(-0.3, 0.0, 0.3), db=(-3, 0, 3),
      tieu_de='Lãi gần như bằng 0, ROE <1% — P/B 0,22 cũng chưa phải rẻ', cat=[BDS_LS], sai=['LN quý âm.'], nguon=[]),
 dict(ma='HHP', ten='Công ty Cổ phần Giấy Hoàng Hà Hải Phòng', nganh='Giấy, bao bì', loai='dn', dg='pb', pb=(0.5, 0.7, 0.9), chia=0.0, g=(0.0, 0.05, 0.1), db=(-1, 0, 1),
      tieu_de='Giảm sàn 6 phiên liên tiếp cuối tháng 11 — doanh thu ~800 tỷ/quý nhưng lãi chỉ ~15 tỷ, ROE ~5%',
      cat=[('Liên tục', 'rui_ro', 'Bán tháo cuối tháng 11/2026', 'Cùng nhóm với DCL giảm sàn 6 phiên liên tiếp (đến 26/11), giá từ ~15.000 về ~9.000 đ.', 'thanh khoản, dư bán', 3)],
      sai=['LN quý âm.'], nguon=[('Mekong ASEAN — DCL, HHP giảm sàn 6 phiên', 'https://mekongasean.vn/tag/duoc-pham-cuu-long-125118.tag')]),
 dict(ma='SAB', ten='Tổng Công ty Cổ phần Bia – Rượu – Nước giải khát Sài Gòn (Sabeco)', nganh='Đồ uống', loai='dn', pe=(11, 13, 15), g=(-0.03, 0.02, 0.06), db=(-1, 0, 1),
      tieu_de='Lợi nhuận ~1.200 tỷ/quý ổn định, doanh thu không tăng — P/E 12 dưới trung vị 16,5 nhưng ngành đang co',
      cat=[('Liên tục', 'rui_ro', 'Thuế tiêu thụ đặc biệt và Nghị định 100', 'Lộ trình tăng thuế TTĐB với bia, cùng xử phạt nồng độ cồn, kìm sản lượng.', 'sản lượng bia', 2)],
      sai=['Doanh thu quý giảm hai quý liên tiếp.'], nguon=[]),
 dict(ma='HAH', ten='Công ty Cổ phần Vận tải và Xếp dỡ Hải An', nganh='Vận tải container', loai='dn', pe=(6, 8, 10), g=(-0.1, 0.03, 0.12), db=(-4, -2, 0),
      tieu_de='Lãi ~330 tỷ/quý, ROE 23% với P/E 6,7 — giá cước container là biến số chính',
      cat=[('Liên tục', 'rui_ro', 'Cước container nội Á', 'Cước thuê tàu và giá cước chạy theo chu kỳ; đội tàu mới tăng cung khu vực.', 'cước nội Á', 2)],
      bay='Cước 2026 có phần nhờ căng thẳng tuyến biển — mô hình hạ biên 2 điểm.', sai=['Biên gộp quý dưới 20%.'], nguon=[]),
 dict(ma='NT2', ten='Công ty Cổ phần Điện lực Dầu khí Nhơn Trạch 2', nganh='Điện khí', loai='dn', pe=(6, 7.5, 9), g=(-0.25, -0.1, 0.05), db=(-6, -3, 0),
      tieu_de='Lãi quý 3 +95% nhờ huy động cao và hết khấu hao — nhưng P/E 4,5 đang tính trên năm thủy điện yếu',
      ld=[('+95%', 'LNST Q3', 'Sản lượng và biên cùng tăng',
           'Q3 doanh thu 2.807 tỷ (+46%), LNST ~419 tỷ (+95%); sản lượng ~1,16 tỷ kWh (+47%), biên gộp 10% → 17%. Máy móc đã cơ bản khấu hao xong nên chi phí giảm hẳn. '
           'Giá thị trường điện Q3 cao vì thủy điện yếu, nhiệt điện được huy động nhiều. Kế hoạch LNST 2026 430 tỷ đã vượt xa.', '24hmoney (VDSC) · Báo Pháp Luật')],
      cat=[('Liên tục', 'hai_chieu', 'Thủy văn và huy động nhiệt điện', 'Năm nước tốt thì nhiệt điện khí bị huy động ít, giá thị trường thấp.', 'sản lượng, Qc'),
           ('Trung hạn', 'rui_ro', 'Hết hợp đồng mua bán điện dài hạn', 'Nhà máy cũ có thể chuyển sang chào giá cạnh tranh hoàn toàn.', 'PPA')],
      bay='Năm 2026 là năm thủy điện yếu — mô hình hạ doanh thu 10%, biên 3 điểm và dùng P/E 7,5 vì lợi nhuận đỉnh chưa chắc lặp lại.', sai=['Sản lượng quý dưới Qc.'],
      nguon=[('24hmoney (VDSC) — NT2 Q3', 'https://24hmoney.vn/posts/-c55a2847701.html')]),
 dict(ma='SJS', ten='Công ty Cổ phần SJ Group (Sudico)', nganh='Bất động sản', loai='dn', dg='pb', pb=(1.4, 1.9, 2.4), chia=0.0, g=(-0.5, -0.2, 0.2), db=(-5, 0, 3),
      tieu_de='Quý 3 lãi kỷ lục ~1.000 tỷ từ Nam An Khánh — lợi nhuận đã dồn ra một lần, P/B 3,5',
      ld=[('1.785', 'tỷ doanh thu Q3 (×67)', 'Ghi nhận dồn từ một dự án',
           'Q3 doanh thu 1.785 tỷ (gấp 67 lần cùng kỳ), LN cổ đông ~1.012 tỷ nhờ bàn giao Nam An Khánh; khoản khách trả trước tại dự án còn ~13 tỷ (đầu năm ~679 tỷ) — phần lớn đã ghi nhận. '
           'Hàng tồn kho 4.773 tỷ, chủ yếu Nam An Khánh (4.001 tỷ). Từng có khoản tạm ứng nhân viên lớn không thuyết minh rõ mục đích.', 'Thương hiệu & Công luận · Báo Pháp Luật · Stockbiz')],
      cat=[BDS_LS, ('Liên tục', 'rui_ro', 'Quản trị và thuyết minh', 'Khoản tạm ứng nhân viên nhiều năm không có thuyết minh mục đích.', 'thuyết minh BCTC', 2)],
      bay='Q3/2026 là đỉnh ghi nhận một lần; P/E 10 là ảo. Định giá P/B.', sai=['Không có đợt bàn giao mới năm 2027.'],
      nguon=[('Thương hiệu & Công luận — SJS Q3', 'https://thuonghieucongluan.com.vn/doanh-nghiep-bao-lai-quy-iii-tang-dot-bien-co-phieu-tang-toc-a338601.html')]),
 dict(ma='DPG', ten='Công ty Cổ phần Tập đoàn Đạt Phương', nganh='Xây dựng, thủy điện', loai='dn', pe=(7, 8.5, 10), g=(-0.05, 0.08, 0.15), db=(-1, 0, 1),
      tieu_de='Xây lắp hạ tầng và thủy điện, lãi ~110 tỷ/quý — P/E 8 dưới trung vị', cat=[('Liên tục', 'catalyst', 'Đầu tư công', 'Khối lượng cao tốc, cầu đường tăng.', 'giá trị trúng thầu')],
      sai=['LN quý dưới 60 tỷ.'], nguon=[]),
 dict(ma='KHG', ten='Công ty Cổ phần Tập đoàn Khải Hoàn Land', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.25, 0.35, 0.45), chia=0.0, g=(-0.3, 0.1, 0.5), db=(-3, 0, 3),
      tieu_de='ROE ~2%, P/B 0,35 — rẻ theo sổ sách nhưng lợi nhuận chưa có', cat=[BDS_LS], sai=['LN quý âm.'], nguon=[]),
]

if __name__ == '__main__':
    chay(SPECS)
