# -*- coding: utf-8 -*-
"""Đợt 11 (Claude, 11/12/2026): SZC, BVS, OPC, DCL, KDC, SHI, NVB, TIG, CTR, VGC, MVN, BCM."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

CK_TT = ('Liên tục', 'rui_ro', 'Thanh khoản thị trường thấp', 'Lãi tiết kiệm cao hút tiền khỏi cổ phiếu; môi giới và tự doanh nhạy nhất.', 'GTGD HOSE', 3)
BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
KCN = ('Liên tục', 'catalyst', 'FDI vào khu công nghiệp', 'Nhu cầu thuê đất KCN theo dòng FDI; doanh thu ghi nhận theo đợt bàn giao.', 'diện tích cho thuê mới')
SPECS = [
 dict(ma='SZC', quy_ktpl=0.08,  # quỹ KTPL: EPS công bố 2025 ≈ 0,92 LN/cp
      ten='Công ty Cổ phần Sonadezi Châu Đức', nganh='Bất động sản khu công nghiệp', loai='dn', dg='pb', pb=(0.8, 1.0, 1.2), chia=0.2, g=(-0.2, 0.3, 0.8), db=(-3, 0, 3),
      tieu_de='Lãi 9 tháng −76% vì hụt bàn giao đất KCN — ROE 5% với P/B 1,15',
      ld=[('−76%', 'LN 9 tháng', 'Hụt thu mảng KCN',
           'Q3 doanh thu 112 tỷ (+30%), LNST 21,6 tỷ (+3,8%) — không đủ bù nửa đầu năm hụt bàn giao đất KCN; 9 tháng LN −76%.', 'Báo Pháp Luật')],
      cat=[KCN], bay='Lợi nhuận theo đợt bàn giao đất — định giá P/B.', sai=['Không có hợp đồng thuê đất lớn trong 2 quý.'],
      nguon=[('Báo Pháp Luật — SZC 9 tháng', 'https://doanhnhan.baophapluat.vn/sonadezi-chau-duc-szc-bao-lai-9-thang-giam-76-do-hut-thu-mang-khu-cong-nghiep.html')]),
 dict(ma='BVS', ten='Công ty Cổ phần Chứng khoán Bảo Việt', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.5, 0.65, 0.8), chia=0.3, g=(-0.15, 0.05, 0.2), db=(-5, 0, 3),
      tieu_de='LN quý 3 chỉ 17 tỷ, ROE ~4% — P/B 0,67 phản ánh hiệu quả thấp', cat=[CK_TT], sai=['LN quý âm.'], nguon=[]),
 dict(ma='OPC', ten='Công ty Cổ phần Dược phẩm OPC', nganh='Dược phẩm', loai='dn', pe=(10, 12, 14), g=(0.0, 0.06, 0.1), db=(-1, 0, 1),
      tieu_de='Dược Đông y ổn định ~25–35 tỷ/quý, P/E 12 sát trung vị', cat=[], sai=['LN quý dưới 18 tỷ.'], nguon=[]),
 dict(ma='DCL', ten='Công ty Cổ phần Dược phẩm Cửu Long', nganh='Dược phẩm, bao bì', loai='dn', dg='pb', pb=(0.45, 0.6, 0.75), chia=0.0, g=(-0.05, 0.05, 0.12), db=(-2, 0, 2),
      tieu_de='Giảm sàn liên tiếp từ 44.000 xuống ~14.000 đ sau khi bị cắt margin — doanh nghiệp lỗ, tiền mặt còn ~10 tỷ',
      ld=[('−68%', 'giá từ 18/11 đến 10/12', 'Giảm sàn chuỗi dài, bán giải chấp',
           'Từ phiên 18/11/2026, DCL giảm sàn liên tục từ ~44.000 đ; nhiều công ty chứng khoán cắt hoặc ngừng cho vay ký quỹ mã này, dư bán sàn hàng trăm tỷ đồng. '
           'Q3/2026 lỗ ~18,5 tỷ; 9 tháng doanh thu ~950 tỷ đi ngang, lãi gộp −16%. Nợ vay ~960 tỷ, tiền mặt chỉ ~10 tỷ; có khoản hợp tác đầu tư 458 tỷ gốc với công ty liên kết Tây Đô Cửu Long. '
           'Doanh nghiệp nói sản xuất kinh doanh vẫn bình thường.', 'Báo Pháp Luật · VNBusiness')],
      cat=[('Liên tục', 'rui_ro', 'Bán giải chấp và thanh khoản', 'Khi margin bị cắt, cung bán ép giá bất kể giá trị — chưa có điểm dừng rõ.', 'dư bán sàn', 3),
           ('Liên tục', 'rui_ro', 'Khoản cho bên liên quan vay', '458 tỷ hợp tác đầu tư với công ty liên kết — gần 1/3 vốn chủ.', 'thuyết minh BCTC', 3)],
      k5=dict(nguoi_ban='Bán giải chấp sau khi các công ty chứng khoán cắt margin.'),
      sai=['Lỗ thêm hai quý.', 'Khoản hợp tác đầu tư với bên liên quan phải trích lập.'],
      nguon=[('Báo Pháp Luật — giảm sàn 8 phiên, cắt margin', 'https://doanhnhan.baophapluat.vn/co-phieu-duoc-pham-cuu-long-dcl-giam-san-8-phien-lien-tiep-du-ban-hon-371-ty-dong-sau-khi-bi-loat-cong-ty-chung-khoan-cat-margin.html'),
             ('Báo Pháp Luật — lỗ Q3, nợ vay 960 tỷ', 'https://doanhnhan.baophapluat.vn/co-phieu-duoc-cuu-long-dcl-giam-san-4-phien-lien-tiep-doanh-nghiep-bao-lo-18-5-ty-dong-va-no-vay-len-960-ty-dong.html')]),
 dict(ma='KDC', ten='Công ty Cổ phần Tập đoàn KIDO', nganh='Thực phẩm (dầu ăn, kem)', loai='dn', pe=(15, 18, 21), g=(0.0, 0.06, 0.12), db=(-1, 0, 1),
      tieu_de='Lợi nhuận 9 tháng +151% nhờ thoái vốn mảng kem — dầu ăn lõi lãi rất mỏng, P/E 19 là trên lợi nhuận không lặp lại',
      ld=[('317', 'tỷ LNST 9 tháng (+151%)', 'Thoái vốn đẩy lợi nhuận, lõi yếu',
           'Doanh thu 9 tháng 6.916 tỷ (+5%), LNST 317 tỷ nhờ doanh thu tài chính đột biến từ thoái vốn mảng kem (KDF) trong Q3. Q2 doanh thu thấp nhất từ Q2/2024, LNTT Q2 chỉ 53 tỷ (−60%). '
           'Dầu ăn chiếm ~3/4 doanh thu, biên gộp ~19%. Bị UBCKNN xử phạt vì mua cổ phiếu quỹ không đủ khối lượng đăng ký.', 'Báo Pháp Luật · DNSE')],
      cat=[('Quý 4/2026', 'catalyst', 'Mùa Tết', 'Q4 thường là quý lớn nhất.', 'KQKD Q4'),
           ('Liên tục', 'rui_ro', 'Lợi nhuận lõi mỏng', 'Không còn khoản thoái vốn thì LN lõi chỉ vài chục tỷ/quý.', 'LN từ HĐKD', 3)],
      bay='Lợi nhuận 2026 có khoản thoái vốn — mô hình vẫn giữ phần thu nhập khác bình quân, có thể còn lạc quan.', sai=['LN từ HĐKD quý âm.'],
      nguon=[('Báo Pháp Luật — 9 tháng nhờ thoái vốn', 'https://doanhnhan.baophapluat.vn/tap-doan-kido-kdc-nhan-an-phat-tu-ubcknn-loi-nhuan-9-thang-van-but-pha-151-nho-thoai-von.html'),
             ('DNSE — Q2 lãi giảm 60%', 'https://www.dnse.com.vn/senses/tin-tuc/lai-quy-2-giam-60-kido-moi-hoan-thanh-13-ke-hoach-loi-nhuan-nam-35258588')]),
 dict(ma='SHI', ten='Công ty Cổ phần Quốc tế Sơn Hà', nganh='Gia dụng, inox', loai='dn', dg='pb', pb=(0.6, 0.8, 1.0), chia=0.0, g=(-0.05, 0.05, 0.12), db=(-0.5, 0, 0.5),
      tieu_de='Doanh thu ~3.000 tỷ/quý nhưng lãi ~10 tỷ — ROE ~2%, P/E 59', cat=[], sai=['Lỗ quý.'], nguon=[]),
 dict(ma='NVB', khong_dinh_gia='Không định giá: lãi trên vốn 4 quý chỉ ~5,8%/năm, thấp hơn chi phí vốn — công thức định giá theo lãi trên vốn rơi xuống mức sàn (P/B 0,4) nên con số không có nghĩa. Giá hiện tại phản ánh kỳ vọng tái cơ cấu và tăng vốn; NSI định giá lại khi lãi trên vốn ổn định trên 10%.', ten='Ngân hàng TMCP Quốc Dân (NCB)', nganh='Ngân hàng', loai='nh', g=(0.05, 0.15, 0.25), dp=(1.5, 1.1, 0.9), coe=(0.21, 0.195, 0.18), q4=dict(nii=1500),
      tieu_de='Đang tái cơ cấu: Q4/2024 lỗ hơn 5.000 tỷ, 2026 có lãi lại — P/B 1,8 cho ROE ~6% là đắt',
      cat=[('Liên tục', 'hai_chieu', 'Tái cơ cấu và tăng vốn', 'Đã xử lý mạnh tài sản xấu cuối 2024; lợi nhuận 2026 hồi phục từ nền thấp.', 'nợ xấu, vốn')],
      bay='Lợi nhuận đang hồi phục từ đáy — ROE 2027 vẫn thấp hơn chi phí vốn.', sai=['Thu nhập lãi quý giảm về dưới 1.000 tỷ.', 'Nợ xấu tăng lại sau tái cơ cấu.'], nguon=[]),
 dict(ma='TIG', ten='Công ty Cổ phần Tập đoàn Đầu tư Thăng Long', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.15, 0.2, 0.25), chia=0.0, g=(-0.3, 0.0, 0.3), db=(-3, 0, 3),
      tieu_de='Lãi gần bằng 0, ROE ~1,5% — P/B 0,21', cat=[BDS_LS], sai=['Lỗ quý.'], nguon=[]),
 dict(ma='CTR', ten='Tổng Công ty Cổ phần Công trình Viettel', nganh='Hạ tầng viễn thông', loai='dn', pe=(12, 14, 16), g=(0.05, 0.12, 0.18), db=(-0.5, 0, 0.5),
      tieu_de='Lợi nhuận tăng đều ~180 tỷ/quý, ROE 30% — P/E 12 dưới trung vị 18',
      cat=[('Liên tục', 'catalyst', 'Hạ tầng cho thuê (TowerCo) và 5G', 'Mảng cho thuê trạm BTS mở rộng theo 5G.', 'số trạm cho thuê')], sai=['LN quý tăng dưới 5%.'], nguon=[]),
 dict(ma='VGC', ten='Tổng Công ty Viglacera', nganh='Vật liệu xây dựng, KCN', loai='dn', pe=(10, 12, 14), g=(-0.05, 0.08, 0.15), db=(-1.5, 0, 1),
      tieu_de='KCN và vật liệu xây dựng cho lãi ~450–550 tỷ/quý — P/E 10 dưới trung vị 16', cat=[KCN], sai=['LN quý dưới 250 tỷ.'], nguon=[]),
 dict(ma='MVN', ten='Tổng Công ty Hàng hải Việt Nam (VIMC)', nganh='Cảng biển, vận tải biển', loai='dn', pe=(14, 17, 20), g=(0.0, 0.08, 0.15), db=(-3, -1.5, 0),
      tieu_de='Doanh thu Q3 +50%, LN ~700–970 tỷ/quý — P/E 22 đã trả cho chu kỳ cảng và vận tải',
      cat=[('Liên tục', 'rui_ro', 'Cước vận tải biển', 'Cước tàu bình thường hóa khi căng thẳng tuyến biển dịu.', 'cước container', 2)],
      bay='Có phần đỉnh cước 2026 — hạ biên 1,5 điểm.', sai=['LN quý dưới 450 tỷ.'], nguon=[]),
 dict(ma='BCM', ten='Tổng Công ty Đầu tư và Phát triển Công nghiệp (Becamex IDC)', nganh='Bất động sản khu công nghiệp', loai='dn', dg='pb', pb=(1.0, 1.3, 1.6), chia=0.2, g=(-0.3, 0.3, 0.8), db=(-3, 0, 3),
      tieu_de='Lợi nhuận dồn cục theo đợt bàn giao đất — Q2/2026 chỉ 13 tỷ, Q3 563 tỷ', cat=[KCN, BDS_LS],
      bay='Lợi nhuận theo đợt bàn giao, P/E 15,6 không phản ánh đúng — định giá P/B.', sai=['Không có đợt bàn giao lớn trong 2 quý.'],
      nguon=[('Báo Pháp Luật — dự phóng BCM, KBC, VGC Q3', 'https://doanhnhan.baophapluat.vn/loi-nhuan-nganh-bat-dong-san-khu-cong-nghiep-phan-hoa-manh-bcm-kbc-va-vgc-but-toc-don-song-fdi.html')]),
]

if __name__ == '__main__':
    chay(SPECS)
