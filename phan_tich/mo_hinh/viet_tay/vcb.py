# -*- coding: utf-8 -*-
"""VCB — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/vcb.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import nh, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = nh('VCB', q4=dict(nii=21000, phi=950, toi=26000, cp=9000, dp=2500),
       kb={'xau': dict(g_nii=0.06, g_phi=0.03, khac=12000, g_cp=0.09, dp=14000),
           'co_so': dict(g_nii=0.10, g_phi=0.05, khac=15000, g_cp=0.08, dp=8000),
           'tot': dict(g_nii=0.13, g_phi=0.08, khac=17000, g_cp=0.07, dp=6000)},
       coe={'xau': 0.16, 'co_so': 0.145, 'tot': 0.13}, tl_ln=0.817, pb_tay={'xau': 1.15, 'tot': 1.80})
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']

R = ghep(M, ten='Ngân hàng TMCP Ngoại thương Việt Nam (Vietcombank)', nganh='Ngân hàng', san='HOSE',
    tieu_de='Dọn sạch trái phiếu doanh nghiệp trong quý 3 — P/B thấp nhất lịch sử nhưng vẫn đắt nhất nhóm',
    tom_tat=(f'Lợi nhuận trước dự phòng quý 3 +45%, nhưng VCB trích 6.184 tỷ (gấp 8 lần cùng kỳ) nên LNTT đi ngang 11.218 tỷ. Dự phòng trái phiếu doanh nghiệp '
             f'đã ~98% dư nợ — áp lực 2027 nhẹ hơn. P/B {f1(S["pb_nay"], 2)}, dưới mức thấp 10% lịch sử ({f1(S["pb_p10"], 2)}). Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E["lnm"] - 1)}), P/B {f1(M["PB"]["co_so"], 2)} → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}).'),
    luan_diem=[
        dict(so=f1(S['pb_nay'], 2), nhan='P/B hiện tại (lần)', tieu_de='Thấp nhất lịch sử, vẫn cao nhất nhóm',
             noi_dung=(f'P/B từ 2019 có trung vị {f1(S["pb_tv"], 2)}, mức thấp 10% {f1(S["pb_p10"], 2)}; nay {f1(S["pb_nay"], 2)} — chưa từng thấp vậy. '
                       'Nhưng vẫn cao hơn mọi ngân hàng lớn khác (1,0–1,4). Thị trường trả thêm cho chất lượng tài sản và chi phí vốn thấp nhất ngành.'),
             nguon='NSI tính từ BCTC + vốn hóa'),
        dict(so='6.184', nhan='tỷ dự phòng Q3', tieu_de='Dùng lợi nhuận tăng thêm để dọn rủi ro',
             noi_dung=('Trích lập 6.184 tỷ = ~35,5% lợi nhuận trước dự phòng (cùng kỳ 6,5%). Dự phòng cho trái phiếu doanh nghiệp đã ~98% dư nợ nhóm này. '
                       'Điều kiện cho mũi tên "dọn xong → dự phòng 2027 giảm": không phát sinh rủi ro mới ngoài trái phiếu.'),
             nguon='Mekong ASEAN · 24hmoney'),
        dict(so='2,72%', nhan='NIM Q3', tieu_de='NIM hồi đầu tiên sau 3 quý — trong khi ngành giảm',
             noi_dung=('NIM quý 3 2,72%, quý đầu tiên tăng lại. Tín dụng 9 tháng chỉ +8,5% (ngành +11,6%) — VCB chọn thận trọng. '
                       'Thu nhập ngoài lãi quý 3 ~5.045 tỷ (+48,6%), lãi ngoại hối gấp đôi. Phản biện cùng trục: tín dụng chậm giới hạn thu nhập lãi 2027.'),
             nguon='24hmoney · Mekong ASEAN'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/B {f1(M["PB"]["co_so"], 2)} trên sổ sách cuối 2027: {pc(TL["co_so"])}',
             noi_dung=(f'ROE 2027E {f1(b["roe"] * 100)}%, chi phí vốn 14,5% (thấp nhất nhóm, như thị trường đang hàm ý) → P/B {f1(M["PB"]["co_so"], 2)}. '
                       f'Xấu {ngh(GT["xau"])} (P/B 1,15 như nhóm); tốt {ngh(GT["tot"])} (P/B 1,80). DSC mục tiêu 64,0 nghìn, BETA 75,7 nghìn.'),
             nguon='mô hình · DSC 04/12 · BETA 03/11'),
    ],
    ctck=dict(thap=64000, cao=75700, so=2, ghi='DSC 04/12, BETA 03/11 — tham khảo'),
    so_nganh=dict(chi_so='P/B', tieu_chi='P/B tại 10/12/2026 (vốn chủ 30/9) · ROE 4 quý trong ghi chú',
                  ma=[dict(ma='HDB', pe=1.42), dict(ma='MBB', pe=1.15), dict(ma='TCB', pe=1.13), dict(ma='BID', pe=1.12), dict(ma='CTG', pe=1.11), dict(ma='VPB', pe=1.00)],
                  ghi='ROE: HDB 23,7% · CTG 22,6% · MBB 21,9% · BID 18,7% · VCB 17,5% · VPB 17,3% · TCB 15,2%.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: dự phòng có hạ nhiệt',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ với dự phòng ~2.500 tỷ. Dự phòng Q4 lại trên 5.000 tỷ nghĩa là rủi ro chưa dọn xong.',
             tac_dong=td(M['dn']['dp']), tac_dong_ghi='mỗi 20% dự phòng', theo_doi='dự phòng, nợ xấu'),
        dict(thoi_diem='Liên tục', loai='hai_chieu', tieu_de='Có thể hoàn nhập dự phòng trái phiếu',
             noi_dung='Khi khoản đầu tư được thu hồi, phần dự phòng đã trích có thể hoàn nhập — lợi nhuận "đã giấu" ~5.000 tỷ quay lại.',
             tac_dong=td(round(5000 * 0.817 * M['pe_ngam'] / M['cp'] * 1000), '+'), tac_dong_ghi='nếu hoàn nhập 5.000 tỷ', theo_doi='thu nhập khác'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Tín dụng tăng chậm',
             noi_dung='Tín dụng 9 tháng +8,5%. Nếu 2027 vẫn thận trọng, thu nhập lãi tăng chậm hơn kịch bản cơ sở.',
             tac_dong=td(M['dn']['nim']), tac_dong_ghi='mỗi 0,1 điểm % NIM ≈ 3,4% thu nhập lãi', theo_doi='tín dụng quý'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='Tăng vốn và thoái vốn cho nhà đầu tư chiến lược',
             noi_dung='VCB là ngân hàng có chi phí vốn thấp nhất; tăng vốn giúp tăng tín dụng nhưng pha loãng ngắn hạn.',
             tac_dong='—', tac_dong_ghi='hai chiều', theo_doi='kế hoạch ĐHĐCĐ'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 48,65 nghìn, P/B 1,60 với ROE ~17,5%: giá hàm ý chi phí vốn ~14% — thị trường vẫn trả thêm cho chất lượng.',
                   nguoi_ban='Dòng tiền rút khỏi nhóm ngân hàng; VCB từ đỉnh 76,0 nghìn.',
                   tin_xau_ke_tiep='Dự phòng quý 4 có tiếp tục cao.',
                   phep_thu='Nếu dự phòng Q4 cao mà giá giữ trên đáy 52 tuần → tin xấu đã vào giá.',
                   ket_luan='Giá đã trả cho chất lượng; biên an toàn đến từ dự phòng 2027 giảm.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='dat', gt='LN trước dự phòng Q3 +45%.'),
                dict(dk='Tăng trưởng không chậm lại', kq='mot_phan', gt=f'2027E cơ sở {pc(b["lnm"] / E["lnm"] - 1, 0)}; tín dụng chậm.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Lãi suất toàn hệ thống.'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Gần đáy 52 tuần.')],
        bay_dinh='Quý 2/2026 có thu nhập khác đột biến (thu nhập HĐ 26.372 tỷ); mô hình 2027 hạ thu nhập khác về 15.000 tỷ từ ~17.000 tỷ năm 2026E.',
        sai_khi=['Dự phòng quý trên 5.000 tỷ hai quý liên tiếp sau Q3.', 'NIM quý dưới 2,5%.', 'Tín dụng 2027 dưới 8%.']),
    gia_dinh=[dict(bien='Thu nhập lãi thuần 2027', xau='+6%', co_so='+10%', tot='+13%', can_cu='Tín dụng 10–14%, NIM ~2,7%'),
              dict(bien='Thu nhập khác', xau='12.000 tỷ', co_so='15.000 tỷ', tot='17.000 tỷ', can_cu=f'2026E ~{f0(E["khac"])} (có đột biến Q2)'),
              dict(bien='Chi phí dự phòng', xau='14.000 tỷ', co_so='8.000 tỷ', tot='6.000 tỷ', can_cu=f'2025 {f0(M["A"]["dp"])}; 2026E ~{f0(E["dp"])}; trái phiếu đã dự phòng ~98%'),
              dict(bien='Chi phí vốn → P/B', xau='16% → 1,15', co_so=f'14,5% → {f1(M["PB"]["co_so"], 2)}', tot='13% → 1,80', can_cu=f'P/B thấp 10% lịch sử {f1(S["pb_p10"], 2)}, trung vị {f1(S["pb_tv"], 2)}')],
    nguon=[dict(ten='Mekong ASEAN — dự phòng Q3, ngoại hối', url='https://mekongasean.vn/lai-ngoai-hoi-gap-doi-vietcombank-day-manh-du-phong-quy-3-61301.html'),
           dict(ten='24hmoney — NIM, tín dụng, ngoài lãi', url='https://24hmoney.vn/news/vcb-co-gi-ky-vong-cho-cuoi-2026-c30a2863625.html'),
           dict(ten='24hmoney — dự phòng trái phiếu ~98%', url='https://24hmoney.vn/news/vcb-loi-nhuan-di-ngang-nhung-nen-tang-cot-loi-dang-manh-len-c30a2853651.html'),
           dict(ten='DSC 04/12 — giá mục tiêu', url='https://dsc.com.vn/bao-cao-phan-tich/vcb-capnhat26q3')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
