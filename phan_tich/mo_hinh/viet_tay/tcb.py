# -*- coding: utf-8 -*-
"""TCB — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/tcb.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import nh, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = nh('TCB', q4=dict(nii=12000, phi=3800, toi=17000, cp=5800, dp=1000),
       kb={'xau': dict(g_nii=0.06, g_phi=0.08, khac=3500, g_cp=0.11, dp=9000),
           'co_so': dict(g_nii=0.12, g_phi=0.15, khac=4200, g_cp=0.10, dp=4500),
           'tot': dict(g_nii=0.16, g_phi=0.20, khac=4800, g_cp=0.09, dp=3500)},
       coe={'xau': 0.175, 'co_so': 0.16, 'tot': 0.145}, tl_ln=0.76, pb_tay={'xau': 0.70, 'tot': 1.15})
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']

R = ghep(M, ten='Ngân hàng TMCP Kỹ thương Việt Nam (Techcombank)', nganh='Ngân hàng', san='HOSE',
    tieu_de='Lợi nhuận kỷ lục nhưng ROE 15% — P/B 1,13 đã trả đủ khi chi phí vốn cao',
    tom_tat=(f'LNTT quý 3 10.375 tỷ (+26%), 9 tháng 28.915 tỷ (+24%); phí dịch vụ +40%, dự phòng thấp (chi phí tín dụng ~0,5%). '
             f'Nhưng CASA rơi từ 42,5% xuống 35,5% trong một năm và ROE chỉ {f1(S["roe_ttm"] * 100)}%. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E["lnm"] - 1)}), ROE {f1(b["roe"] * 100)}%, P/B {f1(M["PB"]["co_so"], 2)} → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}).'),
    luan_diem=[
        dict(so='35,5%', nhan='CASA cuối Q3', tieu_de='Lợi thế vốn rẻ đang mất dần',
             noi_dung=('CASA từ 42,5% (Q3/2025) xuống 35,5% (Q3/2026). TCB huy động ~30.000 tỷ qua 15 đợt giấy tờ có giá với lãi 8,4–9% — đổi nợ ngắn lấy nợ dài, '
                       'mua sự an toàn bằng NIM. NIM quý 3 3,5% (từ 3,4% quý 2), nhưng là vùng thấp nhất 3 năm.'),
             nguon='24hmoney · Elibook'),
        dict(so='+40%', nhan='thu nhập dịch vụ 9T', tieu_de='Nguồn thu đa dạng: phí, ngoại hối, TCBS',
             noi_dung=('Phí thẻ +29%, ngoại hối và phái sinh +27%; TCBS lãi trước thuế quý 3 kỷ lục 2.152 tỷ. Phí là phần ít phụ thuộc lãi suất nhất.'),
             nguon='Đại biểu Nhân dân · Báo Pháp Luật'),
        dict(so=f1(S['roe_ttm'] * 100) + '%', nhan='ROE 4 quý', tieu_de='ROE thấp hơn chi phí vốn khi lãi suất cao',
             noi_dung=(f'Vốn chủ ~{f0(S["vcsh"][-1])} tỷ — dày nhất nhóm tư nhân — kéo ROE xuống ~15%. Khi chi phí vốn ~16%, ngân hàng có ROE ~15% đáng giá quanh '
                       f'sổ sách. P/B {f1(S["pb_nay"], 2)} hàm ý chi phí vốn ~14%. Phản biện cùng trục: cổ tức 50% bằng cổ phiếu không đổi ROE; muốn ROE tăng cần tín dụng tăng nhanh.'),
             nguon='NSI tính từ BCTC · Elibook'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/B {f1(M["PB"]["co_so"], 2)} trên sổ sách cuối 2027: {pc(TL["co_so"])}',
             noi_dung=(f'ROE 2027E {f1(b["roe"] * 100)}%, chi phí vốn 16% (thấp hơn CTG, MBB 1 điểm vì chất lượng tài sản tốt hơn) → P/B {f1(M["PB"]["co_so"], 2)}. '
                       f'Xấu {ngh(GT["xau"])} (dự phòng tăng gấp đôi, P/B 0,70); tốt {ngh(GT["tot"])} (P/B 1,15 như hiện nay).'),
             nguon='mô hình'),
    ],
    thong_tin=dict(so_huu_nn='room còn ~1,8%', ghi='Cổ tức 50% bằng cổ phiếu dự kiến quý 4/2026 — không đổi giá trị, giá và sổ sách/cp cùng điều chỉnh.'),
    so_nganh=dict(chi_so='P/B', tieu_chi='P/B tại 10/12/2026 (vốn chủ 30/9) · ROE 4 quý trong ghi chú',
                  ma=[dict(ma='VCB', pe=1.60), dict(ma='HDB', pe=1.42), dict(ma='MBB', pe=1.15), dict(ma='CTG', pe=1.11), dict(ma='ACB', pe=1.11), dict(ma='VPB', pe=1.00)],
                  ghi='ROE: HDB 23,7% · CTG 22,6% · MBB 21,9% · VCB 17,5% · VPB 17,3% · ACB 16,5% · TCB 15,2%. TCB có ROE thấp nhất nhóm nhưng P/B ngang.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: NIM và CASA',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ (cùng kỳ 6.676). CASA và NIM quý 4 cho biết áp lực vốn có giảm.',
             tac_dong=td(M['dn']['nim'], '∓'), tac_dong_ghi='mỗi 0,1 điểm % NIM', theo_doi='CASA, NIM'),
        dict(thoi_diem='Quý 4/2026', loai='hai_chieu', tieu_de='Cổ tức 50% bằng cổ phiếu',
             noi_dung='Số cổ phiếu tăng 50%; giá và sổ sách/cp điều chỉnh theo. Không đổi giá trị — đừng nhầm giá mục tiêu bị hạ.',
             tac_dong='—', tac_dong_ghi='trung tính', theo_doi='ngày GDKHQ'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Chi phí tín dụng thấp bất thường',
             noi_dung='Chi phí tín dụng ~0,5%, dự phòng 9 tháng chỉ ~2.500 tỷ. Khi lãi suất cao kéo dài, dự phòng khó giữ thấp vậy.',
             tac_dong=td(M['dn']['dp'] * 5, '−'), tac_dong_ghi='nếu dự phòng gấp đôi', theo_doi='nợ xấu, dự phòng'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='Tín dụng hạ tầng và thị trường vốn',
             noi_dung='TCB đẩy mạnh giải ngân hạ tầng; TCBS chiếm ~10% thị phần môi giới. Thanh khoản thị trường hồi là phần tăng thêm.',
             tac_dong='—', tac_dong_ghi='trong kịch bản tốt', theo_doi='tín dụng, KQ TCBS'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=1, tieu_de='Khối ngoại hết room',
             noi_dung='Room còn ~1,8%; khối ngoại bán ròng ~1.900–2.300 tỷ trong quý 3. Dòng tiền, không đổi giá trị.',
             tac_dong='—', tac_dong_ghi='dòng tiền', theo_doi='khối ngoại ròng'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam='Ở 21,05 nghìn, P/B 1,13 với ROE ~15%: giá hàm ý chi phí vốn ~14% — thấp hơn mức mô hình dùng.',
                   nguoi_ban='Khối ngoại bán ròng trong quý 3 khi room gần hết.',
                   tin_xau_ke_tiep='CASA và NIM quý 4.',
                   phep_thu='Nếu CASA tiếp tục giảm mà giá giữ trên đáy 52 tuần → thị trường chấp nhận NIM thấp hơn.',
                   ket_luan='Giá đã trả đủ cho kịch bản cơ sở; cần ROE trở lại 17–18% mới có biên an toàn.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='dat', gt='LN trước dự phòng +' + f0(((D['toi'][-1] - D['cp'][-1]) / (D['toi'][-5] - D['cp'][-5]) - 1) * 100) + '% (Q3).'),
                dict(dk='Tăng trưởng không chậm lại', kq='mot_phan', gt=f'2027E cơ sở {pc(b["lnm"] / E["lnm"] - 1, 0)}.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='mot_phan', gt='Lãi suất chung + CASA giảm riêng.'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Chưa có nền rõ.')],
        bay_dinh='Dự phòng thấp (chi phí tín dụng ~0,5%) làm lợi nhuận 2026 đẹp. Mô hình cơ sở cho dự phòng 2027 4.500 tỷ (gần gấp đôi 2026E).',
        sai_khi=['CASA dưới 33%.', 'NIM quý dưới 3,3%.', 'Nợ xấu vượt 1,5%.']),
    gia_dinh=[dict(bien='Thu nhập lãi thuần 2027', xau='+6%', co_so='+12%', tot='+16%', can_cu='Tín dụng 14–18%, NIM chịu áp lực'),
              dict(bien='Phí dịch vụ', xau='+8%', co_so='+15%', tot='+20%', can_cu='9T/2026 +40%'),
              dict(bien='Chi phí dự phòng', xau='9.000 tỷ', co_so='4.500 tỷ', tot='3.500 tỷ', can_cu=f'2025 {f0(M["A"]["dp"])}; 2026E ~{f0(E["dp"])}'),
              dict(bien='Chi phí vốn → P/B', xau='17,5% → 0,70', co_so=f'16% → {f1(M["PB"]["co_so"], 2)}', tot='14,5% → 1,15', can_cu=f'P/B thấp 10% lịch sử {f1(S["pb_p10"], 2)}, trung vị {f1(S["pb_tv"], 2)}')],
    nguon=[dict(ten='24hmoney — TCB 9 tháng, CASA', url='https://24hmoney.vn/news/tcb-bao-lai-gan-29-000-ty-sau-9-thang-lap-ky-luc-moi-c1a2847799.html'),
           dict(ten='Đại biểu Nhân dân — phí dịch vụ, ROE', url='https://daibieunhandan.vn/loi-nhuan-9-thang-tien-sat-29-000-ty-dong-techcombank-tiep-tuc-but-pha-10434999.html'),
           dict(ten='Elibook — huy động giấy tờ có giá, khối ngoại, cổ tức', url='https://elibook.vn/?p=123589'),
           dict(ten='Báo Pháp Luật — TCBS kỷ lục', url='https://doanhnhan.baophapluat.vn/techcombank-tcb-lap-ky-luc-loi-nhuan-theo-quy-giai-ngan-manh-tay-cho-cac-du-an-ha-tang.html')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
