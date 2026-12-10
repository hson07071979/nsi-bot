# -*- coding: utf-8 -*-
"""MWG — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/mwg.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import dn, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = dn('MWG', q4=dict(dt=55000, bien=0.21, bh=7200, ql=1200, khac=550),
       kb={'xau': dict(dt=220000, bien=0.208, bh=28160, ql=5500, khac=1800),
           'co_so': dict(dt=233000, bien=0.215, bh=29358, ql=5592, khac=2200),
           'tot': dict(dt=245000, bien=0.220, bh=30380, ql=5635, khac=2500)},
       pe={'xau': 9, 'co_so': 11, 'tot': 14}, tl_ln=0.74, tl_ln_q4=0.73)
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']

R = ghep(M, ten='Công ty Cổ phần Đầu tư Thế Giới Di Động', nganh='Bán lẻ', san='HOSE',
    tieu_de='Lợi nhuận +75% nhưng lần đầu phải chia cho cổ đông thiểu số — Bách Hóa Xanh là phần tăng trưởng còn lại',
    tom_tat=(f'LN cổ đông 9 tháng 9.111 tỷ, đạt 99% kế hoạch năm; quý 3 +75%. Từ quý 3 MWG chia ~14% lợi nhuận Điện Máy Xanh cho cổ đông IPO. '
             f'Bách Hóa Xanh mở 713 cửa hàng trong quý mà vẫn lãi ~563 tỷ. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ ({pc(b["lnm"] / E["lnm"] - 1)}), '
             f'P/E 11 → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Điều kiện: cửa hàng BHX mới có lãi trong 3–6 tháng như hiện nay.'),
    luan_diem=[
        dict(so=f1(S['pe_nay']), nhan='P/E 4 quý (lần)', tieu_de='Rẻ vì thị trường sợ tăng trưởng tiêu dùng chậm lại',
             noi_dung=(f'P/E 4 quý {f1(S["pe_nay"])} lần, thấp hơn mức thấp 10% lịch sử ({f1(S["pe_p10"])}) và xa trung vị {f1(S["pe_tv"])}. '
                       'Elibook tính MWG giao dịch ~9,4 lần LN 2026 dự phóng, so với bình quân 13,5 lần từ 9/2023. P/E thấp là bối cảnh: câu hỏi là năm 2027 còn tăng bao nhiêu sau năm 2026 tăng ~68%.'),
             nguon='NSI tính từ BCTC · Elibook 29/10'),
        dict(so='563', nhan='tỷ lãi BHX quý 3', tieu_de='Bách Hóa Xanh mở rộng nhanh mà vẫn có lãi',
             noi_dung=('Doanh thu BHX quý 3 ~17.600 tỷ (+49%), mở ròng 713 cửa hàng, vẫn lãi ~563 tỷ; 9 tháng lãi ~1.470 tỷ nhưng còn lỗ lũy kế >3.500 tỷ. '
                       'Cuối 10/2026 có 4.318 cửa hàng, dự báo ~7.300 vào cuối 2027. Điều kiện cho mũi tên "mở rộng → lợi nhuận": cửa hàng mới có EBIT dương sau 3–6 tháng.'),
             nguon='Elibook · Mekong ASEAN · 24hmoney'),
        dict(so='14%', nhan='lợi ích thiểu số tại ĐMX', tieu_de='IPO Điện Máy Xanh: thêm tiền mặt, bớt phần lợi nhuận',
             noi_dung=(f'Sau IPO tháng 5/2026, MWG chia ~14% lợi nhuận Điện Máy Xanh cho cổ đông thiểu số từ quý 3 — tỷ lệ LN cổ đông/LNTT giảm từ ~0,81 xuống ~0,73. '
                       f'Vốn chủ tăng từ {f0(S["vcsh"][-2])} lên {f0(S["vcsh"][-1])} tỷ. ĐMX quý 3 lãi ~2.825 tỷ (+105%), biên gộp toàn công ty 21,7% cao nhất mọi quý 3.'),
             nguon='Elibook 29/10 · Vietstock'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/E 11 cho tăng trưởng ~10%: {pc(TL["co_so"])}',
             noi_dung=(f'EPS 2027E {f0(M["EPS"]["co_so"])} đ × P/E 11 = {ngh(GT["co_so"])} nghìn. Xấu {ngh(GT["xau"])} (doanh thu +8%, chi phí mở BHX ăn biên, P/E 9); '
                       f'tốt {ngh(GT["tot"])} (BHX lãi nhanh hơn, P/E 14). Bảy CTCK bình quân 103,1 nghìn; HSC 119,8 nghìn.'),
             nguon='mô hình · Elibook 25/11'),
    ],
    ctck=dict(thap=103100, cao=121000, so=7, ghi='thấp = bình quân, cao = KBSV 3/2026; HSC 119,8 — tham khảo'),
    thong_tin=dict(ghi='Vốn chủ tăng mạnh Q3/2026 sau IPO Điện Máy Xanh.'),
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[dict(ma='FRT', pe=20.3), dict(ma='DGW', pe=9.1), dict(ma='MSN', pe=10.4), dict(ma='MCH', pe=22.4)],
                  ghi='FRT có Long Châu tăng nhanh; DGW phân phối thiết bị. MSN có WinCommerce cạnh tranh trực tiếp với BHX.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: quý đầu tiên chia lợi nhuận ĐMX trọn quý',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ (cùng kỳ 2.069). Biên gộp và chi phí bán hàng/doanh thu cho biết chi phí mở BHX có đang ăn biên.',
             tac_dong=td(M['dn']['bien']), tac_dong_ghi='mỗi 1 điểm % biên gộp 2027', theo_doi='biên gộp, CPBH/DT'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='BHX lên ~7.300 cửa hàng, ra Bắc',
             noi_dung='Nếu cửa hàng mới tiếp tục có lãi sau 3–6 tháng, lợi nhuận BHX 2027 có thể gấp đôi. Đây là phần lớn nhất của chênh lệch giữa kịch bản cơ sở và tốt.',
             tac_dong=td(M['dn']['dt']), tac_dong_ghi='mỗi 5% doanh thu', theo_doi='số cửa hàng, DT/cửa hàng'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Mở rộng quá nhanh làm giảm hiệu quả',
             noi_dung='24hmoney coi đây là rủi ro lớn nhất. Phản biện cùng trục: các nhóm cửa hàng hiện đều có lợi nhuận hoạt động dương sau chi phí logistics.',
             tac_dong=td(M['dn']['cp'], '−'), tac_dong_ghi='mỗi +5% chi phí bán hàng + QL', theo_doi='EBIT cửa hàng mới'),
        dict(thoi_diem='2028', loai='catalyst', tieu_de='IPO Bách Hóa Xanh',
             noi_dung='Mục tiêu xóa lỗ lũy kế rồi IPO năm 2028. Định giá riêng BHX có thể làm lộ giá trị — nhưng cũng chia thêm lợi nhuận.',
             tac_dong='—', tac_dong_ghi='hai chiều, chưa trong cơ sở', theo_doi='lỗ lũy kế BHX'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Sức mua điện thoại, điện máy bão hòa',
             noi_dung='ĐMX tăng nhờ chu kỳ thay máy và thị phần. Khi chu kỳ thay máy qua, mảng này có thể đi ngang.',
             tac_dong='—', tac_dong_ghi='trong doanh thu', theo_doi='DT ĐMX tháng'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 70,7 nghìn, P/E {f1(70700 / M["EPS"]["co_so"])} lần LN 2027E: giá đang hàm ý tăng trưởng gần 0 sau 2026.',
                   nguoi_ban='Nhà đầu tư lo lợi ích thiểu số sau IPO ĐMX và chi phí mở rộng BHX.',
                   tin_xau_ke_tiep='Q4/2026 so cùng kỳ chịu đủ phần chia lợi nhuận ĐMX.',
                   phep_thu='Nếu LN Q4 tăng chậm (<20%) mà giá giữ trên đáy 52 tuần → tin xấu đã vào giá.',
                   ket_luan='Phần lớn lo ngại đã vào giá; điều chưa biết là BHX giữ được biên khi lên 7.000 cửa hàng.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan', gt='LN +75% Q3 nhưng CFO 4 quý ~2.430 tỷ vì tồn kho tăng mạnh (Tết, mở cửa hàng).'),
                dict(dk='Tăng trưởng không chậm lại', kq='mot_phan', gt=f'2027E cơ sở {pc(b["lnm"] / E["lnm"] - 1, 0)} sau 2026 +68%.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='mot_phan', gt='Tâm lý thị trường chung + yếu tố riêng (chia lợi nhuận ĐMX).'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Chưa có nền rõ.')],
        bay_dinh='Không phải đỉnh chu kỳ hàng hóa. Bẫy là ngoại suy quý 3: một phần do chu kỳ thay máy và biên gộp kỷ lục.',
        sai_khi=['BHX lỗ một quý.', 'Biên gộp dưới 20% hai quý liên tiếp.', 'Chi phí bán hàng/doanh thu vượt 13,5%.']),
    gia_dinh=[dict(bien='Doanh thu 2027', xau='220.000 tỷ', co_so='233.000 tỷ', tot='245.000 tỷ', can_cu=f'2026E ~{f0(E["dt"])}; BHX +30–40%'),
              dict(bien='Biên gộp', xau='20,8%', co_so='21,5%', tot='22,0%', can_cu='9T/2026 21,6%'),
              dict(bien='Bán hàng / DT', xau='12,8%', co_so='12,6%', tot='12,4%', can_cu='9T/2026 12,3%; mở BHX tốn chi phí'),
              dict(bien='LN cổ đông / LNTT', xau='0,74', co_so='0,74', tot='0,74', can_cu='Q3/2026 0,73 sau IPO ĐMX'),
              dict(bien='P/E', xau='9', co_so='11', tot='14', can_cu=f'Hiện {f1(S["pe_nay"])}; thấp 10% lịch sử {f1(S["pe_p10"])}')],
    ke_hoach=[dict(ten='LN sau thuế', dat=9111, ke_hoach=9200)], ke_hoach_ghi='9 tháng đạt 99% kế hoạch lợi nhuận năm.',
    nguon=[dict(ten='Elibook 29/10 — MWG lãi tăng 75% nhưng lần đầu chia bánh', url='https://elibook.vn/2026/10/29/mwg-lai-tang-75-nhung-lan-dau-phai-chia-banh-dong-co-tang-truong-dang-do-nhien-lieu-dat/'),
           dict(ten='Elibook 25/11 — BHX vs WinCommerce, giá mục tiêu', url='https://elibook.vn/?p=124619'),
           dict(ten='Mekong ASEAN — BHX lãi 9 tháng, lỗ lũy kế', url='https://mekongasean.vn/mwg-va-cong-thuc-tang-truong-moi-61342.html'),
           dict(ten='24hmoney — triển vọng 2027', url='https://24hmoney.vn/posts/-c55a2865048.html'),
           dict(ten='Vietstock — chia 14% lợi ích sau IPO ĐMX', url='https://finance.vietstock.vn/downloadedoc/22146')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
