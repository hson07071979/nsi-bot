# -*- coding: utf-8 -*-
"""Đợt 13 — cuối (Claude, 11/12/2026): VVS, TNG, TAL, IJC, DPR, DSE, KSB, CSV, BMP, MST, LGC, TV2, DRI, SAM, VDS, HNG, KLB, VGS, VFS."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

CK_TT = ('Liên tục', 'rui_ro', 'Thanh khoản thị trường thấp', 'Lãi tiết kiệm cao hút tiền khỏi cổ phiếu; môi giới và tự doanh nhạy nhất.', 'GTGD HOSE', 3)
BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
CAOSU = ('Liên tục', 'hai_chieu', 'Giá cao su và đền bù đất', 'Giá xuất khẩu tháng 9/2026 cao nhất 13 năm; đền bù đất chuyển KCN theo đợt.', 'giá SVR, tiến độ đền bù')
SPECS = [
 dict(ma='VVS', ten='Công ty Cổ phần Đầu tư Phát triển Máy Việt Nam (VIMID)', nganh='Phân phối xe tải', loai='dn', pe=(4, 5, 6), g=(-0.1, 0.05, 0.15), db=(-2, -1, 0), khac27=(60, 100, 150),
      tieu_de='Xe tải hưởng lợi đầu tư công, lãi quý ×3–4 — P/E 3 là đỉnh chu kỳ xe thương mại, đã chào bán thêm cổ phiếu',
      ld=[('112%', 'kế hoạch LNTT năm đã đạt sau 6 tháng', 'Chu kỳ xe tải theo đầu tư công',
           'Q2 LNTT 308 tỷ (×4,45), LNST 245 tỷ; 6 tháng vượt kế hoạch LNTT 460 tỷ. Q1 doanh thu >2.750 tỷ (+142%). Phải thu, tồn kho, phải trả người bán phình nhanh. '
           'Đã chào bán 21,5 triệu cổ phiếu (tỷ lệ 1:1) giá 25.000 đ để trả nợ ngân hàng — số cổ phiếu 43 triệu đã gồm đợt này.', 'Nhà Đầu tư · Người Quan Sát · Stockbiz')],
      cat=[('Liên tục', 'rui_ro', 'Chu kỳ xe thương mại', 'Nhu cầu xe tải đi theo giải ngân đầu tư công; đỉnh chu kỳ thường ngắn.', 'doanh số xe', 2)],
      bay='Đúng dạng đỉnh chu kỳ: P/E 3 trên lợi nhuận đột biến. Mô hình dùng P/E 5 và hạ biên 1 điểm. Thu nhập khác 2026 (~336 tỷ) cao gấp 5 lần 2025 — 2027 chỉ giữ ~100 tỷ.', sai=['Doanh thu quý giảm so cùng kỳ.'],
      nguon=[('Nhà Đầu tư — VVS và đầu tư công', 'https://nhadautu.vn/co-phieu-tang-40-trong-chua-day-2-tuan-vvs-huong-loi-gi-tu-lan-song-dau-tu-cong-d106526.html')]),
 dict(ma='TNG', ten='Công ty Cổ phần Đầu tư và Thương mại TNG', nganh='Dệt may', loai='dn', pe=(5, 6, 7), g=(-0.05, 0.08, 0.15), db=(-1, 0, 0.5),
      tieu_de='Lãi quý 3 kỷ lục ~150 tỷ, ROE 24% — nhưng dòng tiền kinh doanh vẫn âm',
      cat=[('Liên tục', 'rui_ro', 'Thuế đối ứng Mỹ và dòng tiền', 'Đơn hàng phụ thuộc Mỹ; vốn lưu động tăng khiến dòng tiền âm.', 'CFO', 2)], sai=['LN quý dưới 80 tỷ.'],
      nguon=[]),
 dict(ma='TAL', ten='Công ty Cổ phần Đầu tư Bất động sản Taseco', nganh='Bất động sản', loai='dn', dg='pb', pb=(1.1, 1.5, 1.9), chia=0.0, g=(-0.3, 0.1, 0.5), db=(-3, 0, 3),
      tieu_de='Lợi nhuận theo đợt bàn giao, ROE 13% — P/B 1,7', cat=[BDS_LS], sai=['Không có đợt bàn giao lớn trong 2 quý.'], nguon=[]),
 dict(ma='IJC', ten='Công ty Cổ phần Phát triển Hạ tầng Kỹ thuật (Becamex IJC)', nganh='Bất động sản, hạ tầng', loai='dn', dg='pb', pb=(0.4, 0.55, 0.7), chia=0.2, g=(-0.3, 0.1, 0.5), db=(-3, 0, 3),
      tieu_de='Lợi nhuận đi theo đợt bán đất nền, ROE ~8% — P/B 0,5', cat=[BDS_LS], sai=['LN quý dưới 50 tỷ.'], nguon=[]),
 dict(ma='DPR', ten='Công ty Cổ phần Cao su Đồng Phú', nganh='Cao su, khu công nghiệp', loai='dn', pe=(7, 8.5, 10), g=(-0.1, 0.03, 0.1), db=(-5, -2.5, 0), kk=(0.4, 0.6, 0.8),
      tieu_de='Giá cao su đẩy lãi quý 3 lên ~200 tỷ — đỉnh giá và đền bù đất khó lặp lại', cat=[CAOSU],
      bay='Đỉnh giá cao su — hạ biên 2,5 điểm, lấy 60% thu nhập khác.', sai=['Giá cao su xuất khẩu dưới 1.900 USD/tấn.'], nguon=[]),
 dict(ma='DSE', ten='Công ty Cổ phần Chứng khoán DNSE', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.9, 1.15, 1.4), chia=0.0, g=(-0.15, 0.1, 0.25), db=(-5, 0, 3),
      tieu_de='ROE ~3%, P/E 54 — giá trả cho câu chuyện môi giới số', cat=[CK_TT], sai=['LN quý âm.'], nguon=[]),
 dict(ma='KSB', ten='Công ty Cổ phần Khoáng sản và Xây dựng Bình Dương', nganh='Đá xây dựng, KCN', loai='dn', pe=(6, 7.5, 9), g=(-0.05, 0.08, 0.15), db=(-2, 0, 1),
      tieu_de='Đá xây dựng hưởng lợi đầu tư công, P/B 0,46', cat=[('Liên tục', 'catalyst', 'Đầu tư công', 'Nhu cầu đá cho cao tốc phía Nam.', 'sản lượng đá')],
      sai=['LN quý dưới 25 tỷ.'], nguon=[]),
 dict(ma='CSV', ten='Công ty Cổ phần Hóa chất Cơ bản miền Nam', nganh='Hóa chất', loai='dn', pe=(7, 8.5, 10), g=(-0.1, 0.05, 0.12), db=(-4, -2, 0),
      tieu_de='Giá axit sulfuric tăng mạnh vì thiếu lưu huỳnh — kể cả khi biên co lại, P/E 8,5 trên 2027 vẫn dưới trung vị',
      cat=[('Liên tục', 'rui_ro', 'Giá axit sulfuric bình thường hóa', 'Thiếu lưu huỳnh đẩy giá bán năm 2026; nguồn cung trở lại sẽ kéo biên xuống.', 'giá H2SO4', 2)],
      bay='Có yếu tố đỉnh giá sản phẩm — hạ biên 2 điểm.', sai=['LN quý dưới 40 tỷ.'],
      nguon=[('Báo Pháp Luật — lợi nhuận ngành hóa chất phân hóa', 'https://doanhnhan.baophapluat.vn/loi-nhuan-nganh-hoa-chat-phan-hoa-sau-sac-gvr-dcm-but-toc-dgc-moi-mon-cho-diem-dao-chieu.html')]),
 dict(ma='BMP', ten='Công ty Cổ phần Nhựa Bình Minh', nganh='Nhựa xây dựng', loai='dn', pe=(8.5, 9.5, 10.5), g=(-0.03, 0.04, 0.1), db=(-2, -0.5, 0.5),
      tieu_de='Biên ống nhựa ở đỉnh, ROE ~40%, cổ tức lớn — P/E 8,5', bay='Biên gộp ~40% nhờ giá PVC thấp là mức đỉnh lịch sử; mô hình hạ 0,5 điểm và dùng P/E 9,5 gần trung vị 9,2.', cat=[('Liên tục', 'hai_chieu', 'Giá hạt PVC', 'Giá nguyên liệu thấp giúp biên; cạnh tranh giá với Hoa Sen, Tiền Phong.', 'giá PVC')],
      sai=['Biên gộp quý dưới 35%.'], nguon=[]),
 dict(ma='MST', ten='Công ty Cổ phần Đầu tư MST', nganh='Xây dựng', loai='dn', dg='pb', pb=(0.5, 0.7, 0.9), chia=0.0, g=(-0.1, 0.05, 0.15), db=(-0.5, 0, 0.5),
      tieu_de='Lãi ~10 tỷ/quý, ROE ~3% — P/E 27', cat=[], sai=['LN quý âm.'], nguon=[]),
 dict(ma='LGC', ten='Công ty Cổ phần Đầu tư Cầu đường CII', nganh='Hạ tầng giao thông (BOT)', loai='dn', pe=(15, 18, 21), g=(0.0, 0.06, 0.1), db=(-2, 0, 1),
      tieu_de='Thu phí BOT tăng đều nhưng LN cổ đông chỉ ~90 tỷ/quý (cổ đông thiểu số lớn) — P/E 41', cat=[('Liên tục', 'rui_ro', 'Chi phí lãi vay dự án', 'Dự án BOT mới vào khai thác: lãi vay, khấu hao tăng.', 'chi phí tài chính', 2)],
      sai=['LN quý dưới 60 tỷ.'], nguon=[]),
 dict(ma='TV2', ten='Công ty Cổ phần Tư vấn Xây dựng Điện 2', nganh='Tư vấn, EPC điện', loai='dn', pe=(7, 8.5, 10), g=(-0.05, 0.1, 0.2), db=(-1, 0, 1),
      tieu_de='Lãi quý tăng lên ~50–60 tỷ nhờ dự án điện — P/E 8 dưới trung vị', cat=[('2027', 'catalyst', 'Quy hoạch điện VIII', 'Tư vấn, EPC nguồn điện và lưới điện.', 'giá trị hợp đồng')],
      sai=['LN quý dưới 25 tỷ.'], nguon=[]),
 dict(ma='DRI', ten='Công ty Cổ phần Đầu tư Cao su Đắk Lắk', nganh='Cao su', loai='dn', pe=(4.5, 5.5, 6.5), g=(-0.1, 0.0, 0.1), db=(-5, -2.5, 0),
      tieu_de='ROE ~30% nhờ giá mủ cao — P/E 4,6 trên đỉnh giá cao su', cat=[CAOSU], bay='Đỉnh giá cao su — hạ biên 2,5 điểm.', sai=['LN quý dưới 20 tỷ.'], nguon=[]),
 dict(ma='SAM', ten='Công ty Cổ phần SAM Holdings', nganh='Cáp điện, đầu tư', loai='dn', dg='pb', pb=(0.4, 0.55, 0.7), chia=0.0, g=(-0.05, 0.08, 0.15), db=(-0.5, 0, 0.5),
      tieu_de='Doanh thu tăng mạnh, lãi mỏng — ROE ~3%, P/B 0,5', cat=[], sai=['LN quý âm.'], nguon=[]),
 dict(ma='VDS', ten='Công ty Cổ phần Chứng khoán Rồng Việt', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.6, 0.8, 1.0), chia=0.0, g=(-0.15, 0.05, 0.2), db=(-5, 0, 3),
      tieu_de='Quý 3 lỗ ~104 tỷ vì tự doanh — ROE âm, P/B 0,9', cat=[CK_TT], sai=['Lỗ thêm quý.'], nguon=[]),
 dict(ma='HNG', ten='Công ty Cổ phần Nông nghiệp Quốc tế Hoàng Anh Gia Lai', nganh='Nông nghiệp', loai='dn', dg='pb', pb=(1.0, 2.0, 3.0), chia=0.0, g=(0.0, 0.2, 0.4), db=(-3, 0, 3),
      tieu_de='Lỗ liên tục, vốn chủ chỉ còn ~650 tỷ — P/B 8,9 không có cơ sở lợi nhuận',
      cat=[('Liên tục', 'rui_ro', 'Vốn chủ mỏng, lỗ lũy kế', 'Lỗ hàng trăm tỷ mỗi quý cuối năm (trích lập); rủi ro tiếp tục bào mòn vốn.', 'vốn chủ sở hữu', 3)],
      khong_dinh_gia='Không định giá: vốn chủ ~650 tỷ và lỗ liên tục — P/B hay P/E đều không có nghĩa.',
      bay='Không định giá bằng lợi nhuận hay sổ sách được vì vốn chủ quá mỏng; giá đang phản ánh kỳ vọng hỗ trợ từ cổ đông lớn, không phải lợi nhuận.', sai=['Lỗ thêm quý mà vốn chủ về dưới 0.', 'Chiều tăng: có lãi hai quý liên tiếp hoặc tăng vốn lớn từ cổ đông chiến lược.'], nguon=[]),
 dict(ma='KLB', ten='Ngân hàng TMCP Kiên Long', nganh='Ngân hàng', loai='nh', g=(0.05, 0.12, 0.16), dp=(1.5, 1.1, 0.9), coe=(0.195, 0.18, 0.165),
      tieu_de='ROE ~23%, P/E 7 — ngân hàng nhỏ, P/B 1,45 đã phản ánh lợi nhuận tốt', cat=[], sai=['Nợ xấu vượt 2,5%.'], nguon=[]),
 dict(ma='VGS', ten='Công ty Cổ phần Ống thép Việt Đức VG PIPE', nganh='Thép (ống thép)', loai='dn', pe=(5, 6, 7), g=(-0.1, 0.03, 0.1), db=(-1, 0, 0.5),
      tieu_de='Lãi quý 3 lên ~96 tỷ, ROE 21% — P/E 4,3', cat=[('Liên tục', 'hai_chieu', 'Giá HRC và nhu cầu xây dựng', 'Biên ống thép đi theo giá HRC.', 'giá HRC', 2)], sai=['LN quý dưới 40 tỷ.'], nguon=[]),
 dict(ma='VFS', ten='Công ty Cổ phần Chứng khoán Nhất Việt', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.6, 0.75, 0.9), chia=0.0, g=(-0.15, 0.05, 0.2), db=(-5, 0, 3),
      tieu_de='LN quý ~25–30 tỷ, ROE 7% — P/B 0,77', cat=[CK_TT], sai=['LN quý âm.'], nguon=[]),
]

if __name__ == '__main__':
    chay(SPECS)
