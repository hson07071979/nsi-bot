# -*- coding: utf-8 -*-
"""Đợt 10 (Claude, 11/12/2026): PC1, ACV, OIL, MZG, BSI, VTP, OCB, NAF, DXS, PHP, VEA, FTS."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

CK_TT = ('Liên tục', 'rui_ro', 'Thanh khoản thị trường thấp', 'Lãi tiết kiệm cao hút tiền khỏi cổ phiếu; môi giới và tự doanh nhạy nhất.', 'GTGD HOSE', 3)
BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
SPECS = [
 dict(ma='PC1', ten='Công ty Cổ phần Tập đoàn PC1', nganh='Xây lắp điện, năng lượng, niken', loai='dn', pe=(7, 9, 11), g=(-0.05, 0.1, 0.2), db=(-2, 0, 1),
      tieu_de='Xây lắp giảm, điện và niken gánh ~70% lãi gộp — biến cố lãnh đạo làm chậm hợp đồng mới',
      ld=[('569', 'tỷ LN cổ đông 9 tháng (+14%)', 'Cơ cấu lợi nhuận đã dịch sang điện và niken',
           'Q3 doanh thu 2.619 tỷ (−20%), LNST 416 tỷ (+6%), LN cổ đông 258 tỷ (−14%); 9 tháng LN cổ đông 569 tỷ (+14%). Bán điện Q3 562 tỷ (+17,5%), ~47% lãi gộp; '
           'niken biên gộp >53%. Q3 có 120 tỷ lãi thanh lý công ty con, liên kết. Chủ tịch cũ bị khởi tố đầu năm; tiến độ ký hợp đồng xây lắp chậm. Phải thu xếp vốn mua lại lô trái phiếu 900 tỷ.',
           'CafeF · VietnamFinance · Người Quan Sát · SHS')],
      cat=[('Liên tục', 'hai_chieu', 'Giá niken và hạn ngạch Indonesia', 'Indonesia chiếm ~65% sản lượng niken; chính sách hạn ngạch quyết định giá.', 'giá niken LME'),
           ('2027', 'catalyst', 'Lưới điện, KCN', 'Đầu tư lưới truyền tải cần nhiều xây lắp; KCN mới cho thuê đất.', 'giá trị ký mới'),
           ('Liên tục', 'rui_ro', 'Pháp lý và quản trị', 'Ban lãnh đạo mới; vụ án liên quan kế toán và tài sản tại doanh nghiệp.', 'thông tin vụ án', 2)],
      sai=['LN cổ đông quý dưới 120 tỷ.'],
      nguon=[('VietnamFinance — Q3', 'https://vietnamfinance.vn/doanh-thu-quy-iii-boc-hoi-gan-660-ty-dong-pc1-van-bao-lai-tang-d152923.html'),
             ('Người Quan Sát — biến số 2027', 'https://nguoiquansat.vn/nhung-bien-so-truoc-them-nam-2027-cua-pc1-330958.html')]),
 dict(ma='ACV', ten='Tổng Công ty Cảng hàng không Việt Nam', nganh='Hạ tầng hàng không', loai='dn', pe=(14, 17, 20), g=(0.05, 0.1, 0.15), db=(-14, -10, -6),
      tieu_de='Quý 3 lãi thấp nhất 11 quý (−35%), biên gộp 62% → 47% — Long Thành bắt đầu khấu hao từ 12/2026',
      ld=[('−35%', 'LNST Q3', 'Lợi nhuận đi xuống ngay trước khi Long Thành chạy',
           'Q3 doanh thu 6.066 tỷ (−6%), LNST ~2.079 tỷ (−35%), biên gộp từ ~62% xuống 47%; 9 tháng LNST 8.741 tỷ, vượt kế hoạch năm. Hành khách Q3 33,1 triệu (+12,7%). '
           'Đã rót >44.100 tỷ vào Long Thành giai đoạn 1; khai thác từ 12/2026 với 6–10% công suất — khấu hao và lãi vay vào chi phí trước khi doanh thu đủ lớn. '
           'Hai lãnh đạo bị điều tra về đấu thầu.', 'Viettimes · 24hmoney · Báo Pháp Luật')],
      cat=[('12/2026', 'hai_chieu', 'Long Thành vào khai thác', 'Doanh thu tăng dần qua ba giai đoạn; khấu hao vào ngay — biên giảm trong 2027.', 'sản lượng Long Thành', 2),
           ('Liên tục', 'catalyst', 'Khách quốc tế', 'Khách qua cảng +8,6% trong 9 tháng; quốc tế là động lực.', 'lượt khách')],
      bay='Không phải đỉnh chu kỳ, nhưng là đỉnh biên trước khấu hao Long Thành — mô hình hạ biên gộp 10 điểm (khấu hao Long Thành).', sai=['Biên gộp quý dưới 40%.'],
      nguon=[('Viettimes — lãi thấp nhất 11 quý', 'https://viettimes.vn/acv-lai-thap-nhat-11-quy-rot-hon-44000-ty-dong-vao-san-bay-long-thanh-post207787.html'),
             ('24hmoney — hàng không Q3', 'https://24hmoney.vn/news/hang-khong-quy-3-2026-hang-bay-lai-mong-doanh-nghiep-dich-vu-phan-hoa-manh-c1a2860211.html')]),
 dict(ma='OIL', ten='Tổng Công ty Dầu Việt Nam (PV OIL)', nganh='Phân phối xăng dầu', loai='dn', pe=(11, 14, 17), g=(-0.3, -0.15, 0.0), db=(-0.2, -0.1, 0),
      tieu_de='Doanh thu gấp đôi theo giá dầu, lãi lúc lỗ lúc lãi — biên ~0,5% đi theo dự phòng tồn kho',
      cat=[('Liên tục', 'hai_chieu', 'Giá dầu và dự phòng tồn kho', 'Q2 lỗ, Q3 lãi 716 tỷ theo biến động giá — không đều.', 'Brent', 2)],
      bay='Lợi nhuận 2026 có quý hoàn nhập dự phòng; dùng P/E 14 dưới trung vị 22.', sai=['Lỗ quý.'], nguon=[]),
 dict(ma='MZG', ten='Công ty Cổ phần Miza', nganh='Giấy, bao bì', loai='dn', pe=(6, 7.5, 9), g=(0.0, 0.08, 0.15), db=(-1, 0, 1),
      tieu_de='Lãi quý 3 tăng lên 75 tỷ, P/E 7,8 — ngành giấy biên mỏng', cat=[], sai=['LN quý dưới 30 tỷ.'], nguon=[]),
 dict(ma='BSI', ten='Công ty Cổ phần Chứng khoán BIDV', nganh='Chứng khoán', loai='dn', dg='pb', pb=(0.9, 1.15, 1.4), chia=0.3, g=(-0.1, 0.08, 0.2), db=(-5, 0, 3),
      tieu_de='ROE ~8%, P/B 1,2 — giá ngang sổ sách là hợp lý', cat=[CK_TT], sai=['ROE 4 quý dưới 7%.'], nguon=[]),
 dict(ma='VTP', ten='Tổng Công ty Cổ phần Bưu chính Viettel', nganh='Chuyển phát, logistics', loai='dn', pe=(17, 21, 25), g=(0.0, 0.08, 0.15), db=(-0.5, 0, 0.5),
      tieu_de='P/E ~24 cho lợi nhuận ~100 tỷ/quý không tăng — giá trả cho câu chuyện logistics',
      cat=[('Liên tục', 'rui_ro', 'Cạnh tranh giá thương mại điện tử', 'Các hãng chuyển phát nội của sàn TMĐT ép giá.', 'sản lượng, giá cước', 2)], sai=['LN quý dưới 70 tỷ.'], nguon=[]),
 dict(ma='OCB', ten='Ngân hàng TMCP Phương Đông', nganh='Ngân hàng', loai='nh', g=(0.05, 0.12, 0.16), dp=(1.5, 1.1, 0.9), coe=(0.195, 0.18, 0.165),
      tieu_de='LNTT Q3 +7,5%, 9 tháng +20% — P/B 0,85 với ROE 13%',
      ld=[('4.123', 'tỷ LNTT 9 tháng (+20%)', 'Tăng đều, chưa bứt phá',
           'LNTT Q3 ~1.653 tỷ (+7,5%), 9 tháng 4.123 tỷ (+20%).', 'VietnamPlus')],
      cat=[], sai=['Nợ xấu vượt 3%.'], nguon=[('VietnamPlus — ABBank, OCB, Sacombank Q3', 'https://www.vietnamplus.vn/them-3-ngan-hang-bao-lai-hon-14300-ty-dong-nhieu-chi-tieu-tang-truong-tich-cuc-post1144792.vnp')]),
 dict(ma='NAF', ten='Công ty Cổ phần Nafoods Group', nganh='Nông sản, nước ép', loai='dn', pe=(10, 12, 14), g=(0.05, 0.12, 0.2), db=(-1, 0, 1),
      tieu_de='P/E 18 trên trung vị 10 — lợi nhuận ~50 tỷ/quý chưa đủ đỡ P/B 4', cat=[('Liên tục', 'hai_chieu', 'Giá chanh leo, trái cây xuất khẩu', 'Biên phụ thuộc mùa vụ và giá xuất khẩu.', 'xuất khẩu')],
      sai=['LN quý dưới 25 tỷ.'], nguon=[]),
 dict(ma='DXS', ten='Công ty Cổ phần Dịch vụ Bất động sản Đất Xanh', nganh='Môi giới bất động sản', loai='dn', dg='pb', pb=(0.2, 0.3, 0.4), chia=0.0, g=(-0.3, 0.1, 0.5), db=(-3, 0, 3),
      tieu_de='Hai quý lỗ liên tiếp, ROE ~1,5% — P/B 0,26 phản ánh rủi ro', cat=[BDS_LS], sai=['Lỗ thêm quý.'], nguon=[]),
 dict(ma='PHP', ten='Công ty Cổ phần Cảng Hải Phòng', nganh='Cảng biển', loai='dn', pe=(8, 10, 12), g=(0.0, 0.07, 0.12), db=(-2, 0, 1),
      tieu_de='Lãi ~400 tỷ/quý, gần gấp đôi cùng kỳ — ROE 19% với P/E 10', cat=[('Liên tục', 'catalyst', 'Sản lượng cảng phía Bắc', 'Dòng hàng FDI miền Bắc tăng.', 'sản lượng TEU')],
      sai=['LN quý dưới 250 tỷ.'], nguon=[]),
 dict(ma='VEA', ten='Tổng Công ty Máy động lực và Máy nông nghiệp Việt Nam', nganh='Cơ khí, liên doanh ô tô xe máy', loai='dn', pe=(5, 6, 7), g=(0.0, 0.04, 0.08), db=(-1, 0, 1), kk=(0.9, 1.0, 1.05),
      tieu_de='Lợi nhuận ~2.000 tỷ/quý đến từ liên doanh Honda, Toyota, Ford — cổ tức là phần giá trị chính',
      cat=[('Liên tục', 'hai_chieu', 'Thị trường xe máy, ô tô', 'Lợi nhuận liên doanh đi theo sản lượng Honda, Toyota, Ford tại Việt Nam.', 'doanh số xe')],
      sai=['LN quý dưới 1.500 tỷ.'], nguon=[]),
 dict(ma='FTS', ten='Công ty Cổ phần Chứng khoán FPT', nganh='Chứng khoán', loai='dn', dg='pb', pb=(1.0, 1.25, 1.5), chia=0.3, g=(-0.15, 0.05, 0.2), db=(-5, 0, 3),
      tieu_de='LN quý 3 chỉ 36 tỷ, ROE ~9% — P/B 1,5 vẫn đắt', cat=[CK_TT], sai=['LN quý âm.'], nguon=[]),
]

if __name__ == '__main__':
    chay(SPECS)
