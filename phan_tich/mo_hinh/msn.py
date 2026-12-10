# -*- coding: utf-8 -*-
"""MSN — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/msn.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import dn, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = dn('MSN', q4=dict(dt=33000, bien=0.28, bh=4800, ql=1000, khac=100),
       kb={'xau': dict(dt=125000, bien=0.265, bh=18500, ql=4500, khac=0),
           'co_so': dict(dt=136800, bien=0.285, bh=19700, ql=4788, khac=800),
           'tot': dict(dt=145000, bien=0.295, bh=20300, ql=4930, khac=1500)},
       pe={'xau': 8, 'co_so': 11, 'tot': 14}, tl_ln=0.70)
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']

R = ghep(M, ten='Công ty Cổ phần Tập đoàn Masan', nganh='Tiêu dùng, bán lẻ, tài nguyên', san='HOSE',
    tieu_de='Lợi nhuận gấp ba nhờ vonfram — phần bền là Masan Consumer và WinCommerce, phần không chắc là giá kim loại',
    tom_tat=(f'LN cổ đông quý 3 3.671 tỷ (gấp 3 lần), 9 tháng ~{f0(sum(D["lnm"][4:]))} tỷ. Phần tăng lớn nhất đến từ Masan High-Tech Materials khi giá vonfram ở vùng kỷ lục; '
             f'Masan Consumer +16%, WinCommerce lãi +86%. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ ({pc(b["lnm"] / E["lnm"] - 1)}), '
             f'P/E 11 → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Điều kiện: vonfram không giảm quá 25%.'),
    luan_diem=[
        dict(so='×3', nhan='LN cổ đông Q3 so cùng kỳ', tieu_de='Kim loại kéo lợi nhuận 2026 — phần khó lặp lại',
             noi_dung=('Doanh thu quý 3 36.981 tỷ (+74,7%), có đóng góp lớn từ MSR nhờ giá vonfram cao. MSR giảm nợ/EBITDA còn 1,4 lần. '
                       'Đây là lợi nhuận theo giá hàng hóa: mũi tên "vonfram cao → LN MSN cao" chỉ đúng khi giá giữ. Kịch bản xấu đặt biên gộp giảm 2 điểm.'),
             nguon='Vietnam News · Diễn đàn Doanh nghiệp'),
        dict(so='+16,3%', nhan='doanh thu Masan Consumer Q3', tieu_de='Mảng tiêu dùng tăng nhanh nhất 3 năm',
             noi_dung=('MCH quý 3 doanh thu 8.743 tỷ (+16,3%) dù chi phí logistics lên 4% doanh thu. WinCommerce doanh thu 12.775 tỷ (+21,2%), lãi 325 tỷ (+86%), '
                       '5.486 điểm bán. Tập đoàn dự kiến nâng sở hữu MCH từ 69,4% lên 74,9% — tăng phần lợi nhuận về cổ đông MSN.'),
             nguon='Báo Pháp Luật · CafeF'),
        dict(so='2,0', nhan='nợ vay ròng / EBITDA', tieu_de='Đòn bẩy giảm nhưng vẫn cao',
             noi_dung=('Nợ vay ròng/EBITDA từ 2,4 lần (Q2) xuống 2,0 lần (Q3); EBITDA 9 tháng ~19.500 tỷ. Lãi suất tăng là chi phí trực tiếp vì tổng vay ~69.600 tỷ. '
                       'Phần lãi từ Techcombank (~1.240 tỷ/quý cùng kỳ 2025) gần bù chi phí lãi vay.'),
             nguon='LSVN · Vietnam News · BCTC'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/E 11 có chiết khấu tập đoàn: {pc(TL["co_so"])}',
             noi_dung=(f'EPS 2027E {f0(M["EPS"]["co_so"])} đ × P/E 11 = {ngh(GT["co_so"])} nghìn — chiết khấu so với tổng các phần vì cấu trúc holding và nợ vay. '
                       f'Xấu {ngh(GT["xau"])} (vonfram giảm, P/E 8); tốt {ngh(GT["tot"])} (P/E 14). HSC nâng mục tiêu lên 136,6 nghìn; sáu CTCK bình quân 110,1 nghìn.'),
             nguon='mô hình · LSVN · Elibook'),
    ],
    ctck=dict(thap=98900, cao=136600, so=6, ghi='98,9–118,1 nghìn trước Q3; HSC 136,6 nghìn sau Q3 — tham khảo'),
    thong_tin=dict(ghi='LN cổ đông/LNTT ~0,70 vì lợi ích thiểu số tại MCH, MSR, WCM.'),
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[dict(ma='MCH', pe=22.4), dict(ma='MSR', pe=13.7), dict(ma='SAB', pe=12.1), dict(ma='VNM', pe=10.0), dict(ma='MWG', pe=9.3)],
                  ghi='MCH, MSR là công ty con niêm yết. MSN thấp hơn MCH nhiều vì cấu trúc holding và nợ vay.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: mùa Tết và giá vonfram',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ. Quý 4 có nhu cầu Tết cho MCH, WCM; MSR phụ thuộc giá vonfram.',
             tac_dong=td(M['dn']['bien']), tac_dong_ghi='mỗi 1 điểm % biên gộp 2027', theo_doi='giá APT vonfram'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Giá vonfram quay đầu',
             noi_dung='Lợi nhuận tăng thêm 2026 phần lớn từ MSR. Giá vonfram giảm về mức 2024–2025 sẽ kéo LN MSN về kịch bản xấu.',
             tac_dong=td(M['dn']['bien'] * 2, '−'), tac_dong_ghi='biên gộp −2 điểm', theo_doi='giá APT'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='Nâng sở hữu MCH lên 74,9%',
             noi_dung='Tăng phần lợi nhuận MCH về MSN thêm ~5,5 điểm %. Cần vốn hoặc hoán đổi — theo dõi cách tài trợ.',
             tac_dong='—', tac_dong_ghi='trong tỷ lệ LN cổ đông', theo_doi='giao dịch MCH'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='WinCommerce mở rộng có lãi',
             noi_dung='Mở ròng 345 điểm bán trong quý 3, lãi tăng 86%. Cạnh tranh trực tiếp với Bách Hóa Xanh đang mở nhanh.',
             tac_dong=td(M['dn']['dt']), tac_dong_ghi='mỗi 5% doanh thu', theo_doi='lãi WCM quý'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Lãi suất và nợ vay',
             noi_dung='Tổng vay ~69.600 tỷ. Mỗi 1 điểm % lãi suất ~700 tỷ chi phí lãi/năm trước thuế.',
             tac_dong=td(round(700 * 0.7 * 11 / M['cp'] * 1000), '−'), tac_dong_ghi='mỗi +1 điểm % lãi vay', theo_doi='chi phí lãi quý'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 67,9 nghìn, P/E {f1(67900 / M["EPS"]["co_so"])} lần LN 2027E: giá đang trả như thể vonfram sẽ giảm mạnh.',
                   nguoi_ban='Nhà đầu tư lo đòn bẩy và tính chu kỳ của phần lợi nhuận kim loại.',
                   tin_xau_ke_tiep='Giá vonfram giảm khỏi vùng kỷ lục.',
                   phep_thu='Nếu vonfram giảm 15–20% mà giá không thủng đáy 52 tuần → tin xấu đã vào giá.',
                   ket_luan='Phần tiêu dùng tăng đều chưa được trả đủ; phần kim loại là rủi ro chính.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan', gt='EBITDA 9T ~19.500 tỷ; CFO hợp nhất 4 quý thấp (~1.270 tỷ) vì vốn lưu động.'),
                dict(dk='Tăng trưởng không chậm lại', kq='dat', gt=f'2027E cơ sở {pc(b["lnm"] / E["lnm"] - 1, 0)}.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='mot_phan', gt='Tâm lý chung + đòn bẩy riêng.'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Chưa có nền rõ.')],
        bay_dinh='Phần MSR có bẫy đỉnh chu kỳ (vonfram kỷ lục). Mô hình cơ sở hạ biên gộp 2027 về 28,5% từ ~29,9% năm 2026.',
        sai_khi=['Giá vonfram giảm quá 25% so với quý 3/2026.', 'Doanh thu MCH tăng dưới 8%.', 'Nợ vay ròng/EBITDA quay lại trên 2,5 lần.']),
    gia_dinh=[dict(bien='Doanh thu 2027', xau='125.000 tỷ', co_so='136.800 tỷ', tot='145.000 tỷ', can_cu=f'2026E ~{f0(E["dt"])}; MCH +15%, WCM +20%'),
              dict(bien='Biên gộp', xau='26,5%', co_so='28,5%', tot='29,5%', can_cu='2026E ~29,9%; vonfram quyết định'),
              dict(bien='Bán hàng / DT', xau='14,8%', co_so='14,4%', tot='14,0%', can_cu='9T/2026 14,6%'),
              dict(bien='LN cổ đông / LNTT', xau='0,70', co_so='0,70', tot='0,70', can_cu='9T/2026 0,70'),
              dict(bien='P/E', xau='8', co_so='11', tot='14', can_cu=f'Hiện {f1(S["pe_nay"])}; thấp 10% lịch sử {f1(S["pe_p10"])}')],
    nguon=[dict(ten='24hmoney — MSN lãi 9 tháng', url='https://24hmoney.vn/news/msn-bao-lai-khung-sau-9-thang-dieu-gi-dang-xay-ra-c1a2848184.html'),
           dict(ten='LSVN — HSC nâng mục tiêu, EBITDA, nợ/EBITDA', url='https://lsvn.vn/tu-loi-nhuan-den-dong-tien-nhung-yeu-to-cung-co-dinh-gia-masan-a181773.html'),
           dict(ten='Báo Pháp Luật — 9 tháng, nâng sở hữu MCH', url='https://doanhnhan.baophapluat.vn/tap-doan-masan-msn-bao-lai-9-thang-vuot-moc-10-300-ty-dong-hoan-thanh-som-ke-hoach-nam.html'),
           dict(ten='Viettimes — vai trò MSR 2026, MCH và TCB 2027', url='https://viettimes.vn/loi-nhuan-masan-tang-gap-ba-msr-mo-rong-co-dong-chien-luoc-post208257.html'),
           dict(ten='Elibook — giá mục tiêu MSN/MWG', url='https://elibook.vn/?p=124619')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
