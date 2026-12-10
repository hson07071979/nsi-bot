# -*- coding: utf-8 -*-
"""Đợt 5 (Claude, 11/12/2026): DXG, PVD, TCH, EIB, BID, PNJ, VSC, CEO, VPI, MSR, VIB, NKG."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu_dong import chay

BDS_LS = ('Liên tục', 'rui_ro', 'Lãi suất cao làm chậm hấp thụ', 'Lãi vay mua nhà theo lãi huy động 8%+; sức mua dự án mới chậm lại.', 'doanh số bán quý', 2)
SPECS = [
 dict(ma='DXG', ten='Công ty Cổ phần BlueMarq Group (Đất Xanh)', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.4, 0.6, 0.8), chia=0.0,
      g=(-0.3, 0.3, 0.8), db=(-3, 0, 3),
      tieu_de='Lãi quý 3 gần như bằng 0, nhưng 9.100 tỷ tiền khách trả trước chờ ghi nhận từ 2027',
      ld=[('9.100', 'tỷ người mua trả tiền trước', 'Doanh thu dồn sang 2027',
           'Q3 doanh thu 683 tỷ (−36%), LN cổ đông ~15 tỷ (−84%). Tiền khách trả trước 9.100 tỷ (+47% từ đầu năm), chủ yếu từ The Privé — DSC chờ ghi nhận từ 2027. '
           'Tồn kho ~16.300 tỷ; dòng tiền thuần âm >1.800 tỷ. Kế hoạch LN 2026 268 tỷ, 9 tháng đạt 40%.', '24hmoney · Mekong ASEAN · DSC · VNBusiness')],
      cat=[('2027', 'catalyst', 'Bàn giao The Privé', 'Ghi nhận phần lớn khoản trả trước khi bàn giao.', 'tiến độ bàn giao'), BDS_LS],
      bay='Lợi nhuận 2026 thấp vì chưa bàn giao — ngược với đỉnh. Định giá P/B vì lợi nhuận dồn cục.', sai=['Tiền khách trả trước giảm.'],
      nguon=[('Mekong ASEAN — lãi giảm 98%', 'https://mekongasean.vn/dxg-bao-lai-giam-98-hon-9000-ty-dong-nguoi-mua-tra-tien-truoc-61357.html'),
             ('DSC — chờ ghi nhận 2027', 'https://dsc.com.vn/bao-cao-phan-tich/dxg-capnhat26q3')]),
 dict(ma='PVD', ten='Tổng Công ty Cổ phần Khoan và Dịch vụ Khoan Dầu khí', nganh='Dịch vụ dầu khí', loai='dn', dg='pb', pb=(0.6, 0.85, 1.1), chia=0.2, g=(-0.1, 0.05, 0.15), db=(-3, 0, 2),
      tieu_de='Giá dầu cao chưa vào lợi nhuận — ROE ~5% chỉ đáng quanh sổ sách',
      cat=[('1/3/2027', 'catalyst', 'Luật Dầu khí 2026 có hiệu lực', 'VDSC đánh giá PVD, PVS hưởng lợi rõ nhất từ cơ chế mới cho thượng nguồn.', 'nghị định hướng dẫn'),
           ('Liên tục', 'hai_chieu', 'Giá thuê giàn khoan khu vực', 'Giá dầu cao kéo nhu cầu khoan; dầu hạ về 77 USD (EIA Q4/2027) làm chậm hợp đồng mới.', 'giá thuê giàn ĐNA')],
      sai=['LN quý âm.'], nguon=[('Elibook — Luật Dầu khí, nhóm dầu khí', 'https://elibook.vn/?p=124696')]),
 dict(ma='TCH', ten='Công ty Cổ phần Đầu tư Dịch vụ Tài chính Hoàng Huy', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.5, 0.75, 1.0), chia=0.0, g=(-0.4, -0.1, 0.3), db=(-3, 0, 3),
      tieu_de='Quý 3 bàn giao lớn đẩy lợi nhuận — lợi nhuận theo đợt nên định giá theo sổ sách',
      cat=[BDS_LS], bay='Q3/2026 lãi tăng vọt nhờ bàn giao một đợt lớn; không ngoại suy.', sai=['Không có đợt bàn giao mới năm 2027.'], nguon=[]),
 dict(ma='EIB', ten='Ngân hàng TMCP Xuất Nhập khẩu Việt Nam (Eximbank)', nganh='Ngân hàng', loai='nh', g=(-0.05, 0.05, 0.12), dp=(1.4, 1.0, 0.8), coe=(0.20, 0.185, 0.17),
      tieu_de='Lợi nhuận 9 tháng −58%, cho vay thu hẹp — ROE gần 0 mà P/B vẫn ~1,1',
      ld=[('−58%', 'LNTT 9 tháng', 'Thu nhập lãi giảm, nợ xấu tăng',
           'LNTT 9 tháng 864 tỷ (−58%), Q3 186 tỷ (−67%); thu nhập lãi thuần Q3 1.090 tỷ (−25,6%) vì chi phí lãi tăng nhanh hơn thu nhập lãi. Cho vay khách hàng giảm >32.000 tỷ. '
           'Nợ xấu lần đầu vượt 3%, bao phủ ~38% (giữa năm). Kế hoạch LNTT 2026 1.515 tỷ. Viconship (VSC) trở thành cổ đông lớn.', 'An ninh Thủ đô · VietnamFinance · Báo Mới')],
      cat=[('Liên tục', 'hai_chieu', 'Thay đổi cổ đông lớn', 'Cổ đông lớn mới có thể thay đổi chiến lược và kéo theo câu chuyện M&A — chưa phản ánh trong lợi nhuận.', 'công bố cổ đông lớn'),
           ('Liên tục', 'rui_ro', 'Nợ xấu >3%, bao phủ thấp', 'Bộ đệm mỏng: thêm nợ xấu đi thẳng vào lợi nhuận.', 'nợ xấu, bao phủ', 3)],
      sai=['Thu nhập lãi tiếp tục giảm so cùng kỳ.'],
      nguon=[('An ninh Thủ đô — cho vay giảm', 'https://anninhthudo.vn/eximbank-loi-nhuan-hut-hoi-cho-vay-khach-hang-giam-hon-32000-ty-dong-post674588.antd'),
             ('VietnamFinance — vì sao giảm 59%', 'https://vietnamfinance.vn/vi-sao-loi-nhuan-eximbank-giam-sau-gan-59-d152961.html')]),
 dict(ma='BID', ten='Ngân hàng TMCP Đầu tư và Phát triển Việt Nam (BIDV)', nganh='Ngân hàng', loai='nh', g=(0.05, 0.10, 0.14), dp=(1.5, 1.15, 0.95), coe=(0.18, 0.165, 0.155),
      tieu_de='LNTT quý 3 +39% nhờ giảm trích lập — bao phủ nợ xấu rơi từ 100% xuống 73%',
      ld=[('73,4%', 'bao phủ nợ xấu', 'Lợi nhuận đẹp nhờ dự phòng giảm',
           'LNTT Q3 10.579 tỷ (+39%), 9 tháng 29.484 tỷ (+25%); thu nhập lãi Q3 +12,4% nhưng dự phòng Q3 4.641 tỷ (−25%). Nợ xấu 47.486 tỷ (1,85%), nhóm 2 +25% lên 39.505 tỷ (1,54%); '
           'bao phủ từ 99,9% xuống 73,4%. Tín dụng 9 tháng +8,1% (hệ thống +11,6%), CASA 19,9%. Vốn điều lệ lên 77.782 tỷ trong Q3.', 'CafeF · Viettimes · 24hmoney · Diễn đàn DN')],
      cat=[('Liên tục', 'rui_ro', 'Bộ đệm mỏng dần', 'Trích lập thấp để giữ lợi nhuận khi nợ nhóm 2 tăng — rủi ro phải trích bù.', 'nợ nhóm 2, bao phủ', 3)],
      sai=['Bao phủ nợ xấu dưới 65%.', 'Nợ nhóm 2 vượt 2%.'],
      nguon=[('CafeF — Q3, dự phòng giảm', 'https://cafef.vn/loi-nhuan-no-xau-tien-gui-khach-hang-cua-ngan-hang-lon-nhat-viet-nam-188261102142820871.chn'),
             ('Viettimes — bao phủ 73,4%', 'https://viettimes.vn/bidv-lai-gan-29500-ty-dong-bo-dem-mong-dan-post207824.html')]),
 dict(ma='PNJ', ten='Công ty Cổ phần Vàng bạc Đá quý Phú Nhuận', nganh='Bán lẻ trang sức', loai='dn', dg='pb', pb=(0.3, 0.5, 0.75), chia=0.0,
      q4=dict(dt=6000, bien=0.08, bh=600, ql=300, khac=-7600), tl=0.84,
      g=(-0.15, 0.05, 0.2), db=(0, 0, 0), bien27=0.14, khac27=(-400, -200, 0),
      tieu_de='Sự cố P-Lab: kế hoạch lỗ 6.300 tỷ năm 2026 vì nghĩa vụ mua lại — giá dưới sổ sách nhưng sổ sách sắp co',
      ld=[('−6.271', 'tỷ: kế hoạch LN 2026 điều chỉnh', 'Uy tín thương hiệu bị đánh vào đúng lõi',
           'Đầu 7/2026, nguyên giám đốc P-Lab (công ty giám định 100% của PNJ) bị khởi tố trong vụ buôn lậu kim cương. Q3 doanh thu 6.995 tỷ (−14%), biên gộp 8,7% (cùng kỳ 19,8%), lỗ ~258 tỷ; >1.000 nhân sự rời, đóng >30 cửa hàng. '
           'Kế hoạch năm điều chỉnh sang lỗ 6.271 tỷ (gồm dự phòng nghĩa vụ mua lại sản phẩm); trích lập >2.200 tỷ hàng tồn kho. SSI: phục hồi sẽ kéo dài vì nghĩa vụ mua lại lớn, rủi ro pha loãng.',
           'BBW · VnEconomy · Viettimes · Báo Pháp Luật')],
      cat=[('Quý 4/2026', 'rui_ro', 'Ghi nhận khoản lỗ lớn', 'Mô hình đặt Q4/2026E lỗ ~6.700 tỷ theo kế hoạch điều chỉnh — vốn chủ giảm gần một nửa.', 'BCTC Q4', 3),
           ('2027', 'hai_chieu', 'Chào bán cổ phiếu', 'Giá chào bán tối thiểu không thấp hơn giá trị sổ sách — pha loãng nhưng bù vốn.', 'nghị quyết HĐQT')],
      bay='Không áp dụng — doanh nghiệp đang ở đáy khủng hoảng. Định giá P/B dưới sổ sách sau lỗ.', sai=['Biên gộp 2027 dưới 12%.', 'Nghĩa vụ mua lại vượt mức đã dự phòng.'],
      nguon=[('BBW — lỗ Q3, SSI nhận định', 'https://bbw.vn/pnj-ghi-nhan-loi-nhuan-quy-iii-giam-152-vi-vu-viec-p-lab-61258.html'),
             ('VnEconomy — PNJ báo lỗ', 'https://vneconomy.vn/pnj-bao-lo-258-ty.htm'),
             ('TTTC — biên gộp 8,7%', 'https://thitruongtaichinhtiente.vn/pnj-lo-gan-258-ty-dong-trong-quy-iii-ton-kho-vuot-18-800-ty-dong-86712.html')]),
 dict(ma='VSC', ten='Công ty Cổ phần Container Việt Nam (Viconship)', nganh='Cảng biển', loai='dn', dg='pb', pb=(0.45, 0.65, 0.85), chia=0.2, g=(-0.05, 0.08, 0.15), db=(-2, 0, 2),
      tieu_de='Cảng Hải Phòng tăng sản lượng nhưng lãi mỏng — vốn đang chuyển sang cổ phần ngân hàng',
      ld=[('EIB', 'trở thành cổ đông lớn', 'Từ cảng sang đầu tư tài chính',
           'Viconship bất ngờ trở thành cổ đông lớn tại Eximbank (10/2026). MBS từng dự báo LN Q3 tăng mạnh nhờ sản lượng cảng phía Bắc, nhưng LN cổ đông Q3 âm nhẹ theo BCTC. ROE 4 quý ~4%.',
           'An ninh Thủ đô · Báo Pháp Luật · BCTC')],
      cat=[('Liên tục', 'rui_ro', 'Khoản đầu tư EIB', 'Giá trị khoản đầu tư ngân hàng biến động theo EIB — rủi ro ngoài ngành cảng.', 'giá EIB', 2)],
      sai=['LN cổ đông âm thêm một quý.'], nguon=[('An ninh Thủ đô — VSC thành cổ đông lớn EIB', 'https://anninhthudo.vn/eximbank-loi-nhuan-hut-hoi-cho-vay-khach-hang-giam-hon-32000-ty-dong-post674588.antd')]),
 dict(ma='CEO', ten='Công ty Cổ phần Tập đoàn C.E.O', nganh='Bất động sản', loai='dn', dg='pb', pb=(0.5, 0.75, 1.0), chia=0.0, g=(-0.3, 0.1, 0.5), db=(-3, 0, 3),
      tieu_de='Lãi đều nhưng nhỏ, ROE ~3% — định giá quanh 0,75 lần sổ sách', cat=[BDS_LS], sai=['LN cổ đông âm.'], nguon=[]),
 dict(ma='VPI', ten='Công ty Cổ phần Đầu tư Văn Phú – Invest', nganh='Bất động sản', loai='dn', dg='pb', pb=(1.0, 1.5, 2.0), chia=0.0, g=(-0.4, 0.0, 0.5), db=(-3, 0, 3),
      tieu_de='P/B 4 lần với ROE ~5% — giá đã đi rất xa so với lợi nhuận', cat=[BDS_LS],
      bay='Lợi nhuận theo đợt bàn giao; P/B 4 không có cơ sở lợi nhuận đi kèm.', sai=['ROE 2027 dưới 8%.'], nguon=[]),
 dict(ma='MSR', ten='Công ty Cổ phần Masan High-Tech Materials', nganh='Khai khoáng (vonfram)', loai='dn', q4=dict(dt=13000), g=(-0.3, 0.05, 0.2), db=(-8, -3, 0), pe=(6, 8, 10),
      tieu_de='Vonfram kỷ lục đưa lợi nhuận từ lỗ lên ~2.100 tỷ một quý — định giá trên giá kim loại bình thường hơn',
      ld=[('2.148', 'tỷ LN cổ đông Q3', 'Lợi nhuận theo giá vonfram',
           'LN cổ đông Q1–Q3/2026: 537 → 1.666 → 2.148 tỷ, từ mức lỗ năm 2025, nhờ giá vonfram ở vùng cao kỷ lục. Nợ/EBITDA giảm còn 1,4 lần. '
           'Đây là lợi nhuận hàng hóa: P/E 4 quý ~14 nhưng theo nhịp quý 3 chỉ ~7 — thị trường đang chiết khấu khả năng giá quay đầu.', 'Diễn đàn DN · Viettimes · BCTC')],
      cat=[('Liên tục', 'rui_ro', 'Giá vonfram quay đầu', 'Nguồn cung Trung Quốc và nhu cầu quốc phòng, bán dẫn quyết định giá. Mô hình hạ biên gộp 3 điểm trong cơ sở.', 'giá APT', 3)],
      bay='Đúng bẫy đỉnh chu kỳ hàng hóa. Mô hình dùng biên 2027 thấp hơn 2026 0–8 điểm, P/E 8.', sai=['Giá APT giảm >30%.'],
      nguon=[('Diễn đàn DN — vonfram, nợ/EBITDA', 'https://diendandoanhnghiep.vn/masan-ket-qua-tich-cuc-quy-iii-2026-den-tu-dau-10186639.html')]),
 dict(ma='VIB', ten='Ngân hàng TMCP Quốc tế Việt Nam', nganh='Ngân hàng', loai='nh', g=(0.05, 0.12, 0.16), dp=(1.4, 1.1, 0.9),
      tieu_de='ROE ~16% với P/B dưới 1 — rẻ vừa đủ cho rủi ro bán lẻ', cat=[], sai=['Nợ xấu vượt 3%.'], nguon=[]),
 dict(ma='NKG', ten='Công ty Cổ phần Thép Nam Kim', nganh='Thép (tôn mạ)', loai='dn', dg='pb', pb=(0.5, 0.7, 0.9), chia=0.0, g=(-0.1, 0.05, 0.15), db=(-1.5, 0, 1.5),
      tieu_de='Doanh thu tăng mạnh nhưng ROE ~3% — tôn mạ chịu thuế phòng vệ ở thị trường xuất khẩu',
      cat=[('Liên tục', 'rui_ro', 'Thuế phòng vệ thương mại tôn mạ', 'Xuất khẩu tôn mạ chịu thuế chống bán phá giá ở nhiều thị trường.', 'xuất khẩu tháng', 2)],
      sai=['LN cổ đông âm.'], nguon=[]),
]

if __name__ == '__main__':
    chay(SPECS)
