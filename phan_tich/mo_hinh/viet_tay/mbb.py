# -*- coding: utf-8 -*-
"""MBB — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/mbb.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import nh, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = nh('MBB', q4=dict(nii=18500, phi=2000, toi=22500, cp=6700, dp=5000),
       kb={'xau': dict(g_nii=0.07, g_phi=0.05, khac=5000, g_cp=0.11, dp=26000),
           'co_so': dict(g_nii=0.12, g_phi=0.10, khac=6500, g_cp=0.10, dp=20000),
           'tot': dict(g_nii=0.15, g_phi=0.15, khac=7500, g_cp=0.09, dp=17000)},
       coe={'xau': 0.185, 'co_so': 0.17, 'tot': 0.155}, tl_ln=0.779, pb_tay={'xau': 0.90, 'tot': 1.45})
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']

R = ghep(M, ten='Ngân hàng TMCP Quân đội (MB)', nganh='Ngân hàng', san='HOSE',
    tieu_de='ROE 22% với P/B 1,15 — nhưng tín dụng bất động sản tăng nhanh và bộ đệm nợ xấu chỉ 85%',
    tom_tat=(f'LNTT quý 3 10.330 tỷ (+42%), NIM ~4% cao nhất nhóm lớn. ROE 4 quý {f1(S["roe_ttm"] * 100)}%, P/B {f1(S["pb_nay"], 2)} lần. '
             f'Đổi lại: nợ xấu 1,42% nhưng bao phủ chỉ 85%, cho vay kinh doanh bất động sản tăng ~59.000 tỷ. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E["lnm"] - 1)}), P/B {f1(M["PB"]["co_so"], 2)} → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Điều kiện: nợ xấu dưới 1,8%.'),
    luan_diem=[
        dict(so=f1(S['pb_nay'], 2), nhan='P/B hiện tại (lần)', tieu_de='ROE cao nhất nhóm tư nhân lớn, P/B ngang nhóm',
             noi_dung=(f'P/B từ 2019 có trung vị {f1(S["pb_tv"], 2)}, mức thấp 10% {f1(S["pb_p10"], 2)}; nay {f1(S["pb_nay"], 2)}. Cả nhóm ngân hàng cùng rơi khi lãi tiết kiệm lên 8,3%. '
                       f'MBB có ROE {f1(S["roe_ttm"] * 100)}% — thị trường chưa trả thêm cho ROE vì lo chất lượng tài sản.'),
             nguon='NSI tính từ BCTC + vốn hóa'),
        dict(so='+42%', nhan='LNTT Q3/2026', tieu_de='Tín dụng và NIM kéo lợi nhuận',
             noi_dung=('Thu nhập lãi thuần quý 3 17.836 tỷ (+37%) nhờ tín dụng tăng cao và NIM ~4%. Điều kiện để mũi tên còn đúng năm 2027: '
                       'huy động theo kịp — CASA đã giảm từ ~38% xuống ~34%, ngân hàng phải dùng giấy tờ có giá và liên ngân hàng.'),
             nguon='BCTC · Elibook 18/9 · 24hmoney'),
        dict(so='85%', nhan='bao phủ nợ xấu', tieu_de='Điểm yếu: bộ đệm mỏng khi nợ xấu tăng',
             noi_dung=('Nợ xấu 1,42% cuối Q3 (+0,13 điểm so với Q2); nợ nhóm 3 tăng 2,2 lần lên 7.231 tỷ, nhóm 5 +47% lên 9.465 tỷ. Bao phủ 85%, giảm 9 điểm từ đầu năm. '
                       'Cho vay kinh doanh bất động sản tăng ~59.000 tỷ. Phản biện cùng trục: nợ xấu hình thành mới quý 2 đã giảm còn 1,2%. Kịch bản xấu đặt dự phòng 2027 26.000 tỷ.'),
             nguon='24hmoney (Yuanta) · Elibook'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/B {f1(M["PB"]["co_so"], 2)} trên sổ sách cuối 2027: {pc(TL["co_so"])}',
             noi_dung=(f'ROE 2027E {f1(b["roe"] * 100)}%, chi phí vốn 17% (như CTG) → P/B {f1(M["PB"]["co_so"], 2)}; sổ sách/cp cuối 2027E {f0(b["bvps"])} đ. '
                       f'Xấu {ngh(GT["xau"])} (dự phòng 26.000 tỷ, P/B 0,90); tốt {ngh(GT["tot"])} (P/B 1,45). DSC mục tiêu 26,3 nghìn.'),
             nguon='mô hình · DSC 18/11'),
    ],
    thong_tin=dict(ghi='Giả định không trừ cổ tức tiền mặt khi tính sổ sách cuối 2027.'),
    so_nganh=dict(chi_so='P/B', tieu_chi='P/B tại 10/12/2026 (vốn chủ 30/9) · ROE 4 quý trong ghi chú',
                  ma=[dict(ma='HDB', pe=1.42), dict(ma='TCB', pe=1.13), dict(ma='BID', pe=1.12), dict(ma='CTG', pe=1.11), dict(ma='ACB', pe=1.11), dict(ma='VPB', pe=1.00)],
                  ghi='ROE: HDB 23,7% · CTG 22,6% · MBB 21,9% · BID 18,7% · VPB 17,3% · ACB 16,5% · TCB 15,2%.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: nợ xấu và bao phủ',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ (cùng kỳ 8.763). Con số quan trọng hơn: nợ nhóm 3–5 và tỷ lệ bao phủ có giữ ≥ 85%.',
             tac_dong=td(M['dn']['dp']), tac_dong_ghi='mỗi 20% dự phòng', theo_doi='nợ xấu, bao phủ'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Tín dụng bất động sản tăng nhanh',
             noi_dung='Cho vay kinh doanh bất động sản tăng gần 59.000 tỷ. Khi lãi suất cao kéo dài, đây là nơi nợ xấu dễ phát sinh nhất.',
             tac_dong=td(M['dn']['dp'] * 2, '−'), tac_dong_ghi='nếu dự phòng tăng 40%', theo_doi='dư nợ BĐS'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='CASA giảm, chi phí vốn tăng',
             noi_dung='CASA từ ~38% xuống ~34%. Lãi huy động tăng ép NIM 2027.',
             tac_dong=td(M['dn']['nim'], '∓'), tac_dong_ghi='mỗi 0,1 điểm % NIM', theo_doi='CASA, NIM quý'),
        dict(thoi_diem='Đầu 2027', loai='catalyst', tieu_de='Hạn mức tín dụng 2027',
             noi_dung='MBB thuộc nhóm được giao hạn mức cao nhờ tham gia tái cơ cấu ngân hàng yếu. Hạn mức cao là động lực thu nhập lãi.',
             tac_dong='—', tac_dong_ghi='trong thu nhập lãi', theo_doi='thông báo NHNN'),
        dict(thoi_diem='Liên tục', loai='catalyst', tieu_de='Công ty con: MBS, bảo hiểm, tài chính tiêu dùng',
             noi_dung='Thu nhập ngoài lãi từ hệ sinh thái giúp đa dạng nguồn thu.',
             tac_dong='—', tac_dong_ghi='trong thu nhập khác', theo_doi='KQ công ty con'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 18,35 nghìn, P/B 1,15 với ROE ~22%: giá hàm ý chi phí vốn ~20% hoặc ROE sắp rơi về ~18% (với chi phí vốn 17%).',
                   nguoi_ban='Dòng tiền rút khỏi nhóm ngân hàng khi lãi huy động tăng.',
                   tin_xau_ke_tiep='Nợ xấu quý 4 (cuối 1/2027) sau quý 3 tăng nhóm 3 gấp đôi.',
                   phep_thu='Nếu nợ xấu Q4 tăng mà giá không thủng đáy 52 tuần trên khối lượng lớn → tin xấu đã vào giá.',
                   ket_luan='Giá đã trả cho một chu kỳ nợ xấu; chưa biết bộ đệm 85% có đủ.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan', gt=f'LN trước dự phòng {pc((D["toi"][-1] - D["cp"][-1]) / (D["toi"][-5] - D["cp"][-5]) - 1, 0)} (Q3); CFO ngân hàng không dùng làm phép thử.'),
                dict(dk='Tăng trưởng không chậm lại', kq='mot_phan', gt=f'2027E cơ sở {pc(b["lnm"] / E["lnm"] - 1, 0)}.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='mot_phan', gt='Lãi suất toàn hệ thống, cộng rủi ro BĐS riêng.'),
                dict(dk='Giá đã ổn định', kq='truot', gt='Gần đáy 52 tuần.')],
        bay_dinh='NIM ~4% đã hồi lên mức cao; dự phòng 2026 ~18.000 tỷ trong khi bao phủ giảm — lợi nhuận 2026 có thể cao hơn mức bền vững.',
        sai_khi=['Nợ xấu vượt 1,8%.', 'Bao phủ nợ xấu dưới 75%.', 'NIM quý dưới 3,6%.']),
    gia_dinh=[dict(bien='Thu nhập lãi thuần 2027', xau='+7%', co_so='+12%', tot='+15%', can_cu='Tín dụng 13–18%, NIM giảm nhẹ từ ~4%'),
              dict(bien='Phí dịch vụ', xau='+5%', co_so='+10%', tot='+15%', can_cu='2026E ~7.200'),
              dict(bien='Thu nhập khác', xau='5.000 tỷ', co_so='6.500 tỷ', tot='7.500 tỷ', can_cu=f'2026E ~{f0(E["khac"])}'),
              dict(bien='Chi phí dự phòng', xau='26.000 tỷ', co_so='20.000 tỷ', tot='17.000 tỷ', can_cu=f'2025 {f0(M["A"]["dp"])}; 2026E ~{f0(E["dp"])}'),
              dict(bien='Chi phí vốn → P/B', xau='18,5% → 0,90', co_so=f'17% → {f1(M["PB"]["co_so"], 2)}', tot='15,5% → 1,45', can_cu=f'P/B thấp 10% lịch sử {f1(S["pb_p10"], 2)}, trung vị {f1(S["pb_tv"], 2)}')],
    nguon=[dict(ten='24hmoney (Yuanta) — chất lượng tài sản Q3', url='https://24hmoney.vn/posts/-c55a2852832.html'),
           dict(ten='24hmoney — nợ xấu 1,42%, bao phủ 85%', url='https://24hmoney.vn/posts/-c55a2858953.html'),
           dict(ten='Elibook 18/9 — CASA, nợ xấu hình thành mới', url='https://elibook.vn/2026/09/18/mbb-loi-nhuan-tang-40-ngan-sach-lap-ky-luc-nhung-bai-toan-von-moi-la-phep-thu-thuc-su/'),
           dict(ten='DSC 18/11 — giá mục tiêu', url='https://dsc.com.vn/bao-cao-phan-tich/mbb_capnhat26q3')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
