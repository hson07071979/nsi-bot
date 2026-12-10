# -*- coding: utf-8 -*-
"""HPG — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/hpg.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import dn, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = dn('HPG', q4=dict(dt=60000, bien=0.175, bh=1650, ql=450, khac=-900),
       kb={'xau': dict(dt=220000, bien=0.145, bh=6400, ql=1900, khac=-4000),
           'co_so': dict(dt=235000, bien=0.175, bh=6800, ql=1800, khac=-3600),
           'tot': dict(dt=250000, bien=0.190, bh=7100, ql=1900, khac=-3300)},
       pe={'xau': 6, 'co_so': 8, 'tot': 10}, tl_ln=0.88)
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']
khac_q1 = D['lntt'][4] - (D['lg'][4] - D['bh'][4] - D['ql'][4])

R = ghep(M, ten='Công ty Cổ phần Tập đoàn Hòa Phát', nganh='Thép', san='HOSE',
    tieu_de='Dung Quất 2 đã chạy hết công suất — năm 2027 không còn sản lượng mới để bù giá thép',
    tom_tat=(f'LN cổ đông 9 tháng {f0(sum(D["lnm"][4:]))} tỷ ({pc(sum(D["lnm"][4:]) / sum(D["lnm"][1:4]) - 1, 0)}), cả năm 2026E ~{f0(E["lnm"])} tỷ nhờ Dung Quất 2 chạy 90–95% công suất. '
             f'Nhưng ~{f0(khac_q1)} tỷ LNTT quý 1 đến từ thu nhập ngoài sản xuất, và năm 2027 không còn sản lượng mới. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E["lnm"] - 1)}), P/E 8 → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Điều kiện: biên gộp giữ ≥ 17%.'),
    luan_diem=[
        dict(so='90–95%', nhan='công suất Dung Quất 2', tieu_de='Động cơ tăng trưởng 2026 đã chạy hết',
             noi_dung=('Đến quý 3/2026 tổng sản lượng HRC ~5,5 triệu tấn, tương đương 90–95% công suất Dung Quất 2; tổng công suất thép 16 triệu tấn/năm. '
                       'Năm 2026 sản lượng tăng mạnh nhờ lò cao mới và thuế chống bán phá giá HRC Trung Quốc. Năm 2027 không còn lò mới — tăng trưởng phải đến từ giá.'),
             nguon='24hmoney · VNBusiness'),
        dict(so=f1(D['lg'][-1] / D['dt'][-1] * 100) + '%', nhan='biên gộp Q3/2026', tieu_de='Biên gộp ở vùng cao của chu kỳ',
             noi_dung=(f'Biên gộp quý 3 {f1(D["lg"][-1] / D["dt"][-1] * 100)}%, cả 2025 chỉ {f1(M["A"]["lg"] / M["A"]["dt"] * 100)}%. Giá HRC đã lùi khỏi đỉnh quý 2 trong khi than cốc tăng. '
                       'KBSV giả định biên 2027 ~16,9%. Mô hình cơ sở 17,5%; mỗi 1 điểm % biên gộp ~' + ngh(M['dn']['bien']) + ' nghìn đ/cp.'),
             nguon='VCCI 25/9 · KBSV · BCTC'),
        dict(so=f0(khac_q1), nhan='tỷ thu nhập ngoài SX quý 1', tieu_de='Một phần lợi nhuận 2026 không lặp lại',
             noi_dung=('Quý 1/2026 LNTT cao hơn lãi từ bán hàng ~' + f0(khac_q1) + ' tỷ; các quý khác phần này âm (lãi vay ~1.000 tỷ/quý). '
                       'Elibook ghi nhận lợi nhuận cốt lõi 6 tháng +52% sau khi loại khoản này. Định giá dùng LN 2027 không có khoản đó.'),
             nguon='BCTC · Elibook'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/E 8 trên lợi nhuận giữa chu kỳ: {pc(TL["co_so"])}',
             noi_dung=(f'EPS 2027E {f0(M["EPS"]["co_so"])} đ × P/E 8 = {ngh(GT["co_so"])} nghìn. P/E 8 thấp hơn trung vị {f1(S["pe_tv"])} vì thép là ngành chu kỳ và HPG giữ lại '
                       f'gần hết lợi nhuận để đầu tư. Xấu {ngh(GT["xau"])} (biên 14,5%, P/E 6); tốt {ngh(GT["tot"])} (biên 19%, P/E 10).'),
             nguon='mô hình'),
    ],
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[dict(ma='HSG', pe=13.4), dict(ma='NKG', pe=22.0)],
                  ghi='HSG, NKG là tôn mạ, ROE chỉ 3–5% — P/E cao vì lợi nhuận thấp. HPG có ROE ~20%.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: biên gộp sau khi giá HRC hạ',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ. BSC đã nâng dự báo 2026 lên ~30.000 tỷ. Biên gộp Q4 dưới 16% là dấu hiệu chu kỳ đã quay đầu.',
             tac_dong=td(M['dn']['bien']), tac_dong_ghi='mỗi 1 điểm % biên gộp 2027', theo_doi='biên gộp Q4'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Giá thép Trung Quốc và thuế chống bán phá giá',
             noi_dung='Thuế chống bán phá giá HRC Trung Quốc là lớp bảo vệ chính của biên 2026. Gỡ bỏ hoặc giảm mức thuế sẽ đánh thẳng vào giá bán nội địa.',
             tac_dong=td(M['dn']['bien'] * 2, '−'), tac_dong_ghi='nếu biên giảm 2 điểm', theo_doi='quyết định của Bộ Công Thương'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Than luyện cốc tăng giá',
             noi_dung='Than cốc tăng trong khi HRC hạ đã làm biên quý 3 chịu áp lực. Nguyên liệu mua ở giá cao còn chảy qua giá vốn 1–2 quý.',
             tac_dong='—', tac_dong_ghi='nằm trong biên gộp', theo_doi='giá than cốc Úc'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='Đầu tư công và đường sắt cao tốc Bắc – Nam',
             noi_dung='Nhu cầu thép xây dựng hưởng lợi từ đầu tư công; nhà máy thép ray tại Dung Quất 2 phục vụ đường sắt cao tốc là động lực trung hạn.',
             tac_dong=td(M['dn']['dt']), tac_dong_ghi='mỗi 5% doanh thu', theo_doi='giải ngân đầu tư công'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=1, tieu_de='Nợ vay tăng',
             noi_dung='Vay ngắn hạn tăng lên ~78.600 tỷ (Q3/2026) cùng vốn lưu động. Lãi suất tăng làm chi phí tài chính nặng hơn.',
             tac_dong='—', tac_dong_ghi='trong chi phí tài chính', theo_doi='nợ vay quý'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 20,2 nghìn, P/E 6,2 lần LN 4 quý và {f1(20200 / M["EPS"]["co_so"])} lần LN 2027E: giá đã trả cho lợi nhuận giảm ~15%.',
                   nguoi_ban='Dòng tiền rời nhóm chu kỳ khi giá HRC lùi khỏi đỉnh quý 2.',
                   tin_xau_ke_tiep='KQKD Q4/2026 và quý 1/2027 so với nền cao (quý 1/2026 có thu nhập ngoài SX).',
                   phep_thu='Nếu LN quý 1/2027 giảm mạnh so cùng kỳ mà giá không thủng đáy 52 tuần → tin xấu đã vào giá.',
                   ket_luan='Giá đã phản ánh đỉnh chu kỳ đi qua; phần chưa vào là mức biên 2027 thấp đến đâu.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='dat', gt='CFO 4 quý ~29.500 tỷ / LN ~27.400 tỷ ≈ 1,08.'),
                dict(dk='Tăng trưởng không chậm lại', kq='truot', gt=f'2027E cơ sở {pc(b["lnm"] / E["lnm"] - 1, 0)}.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Giá thép và than thế giới.'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Chưa có nền rõ.')],
        bay_dinh='Đúng bẫy đỉnh chu kỳ: lợi nhuận 2026 = sản lượng mới + biên cao + thu nhập ngoài SX. P/E 6,2 lần trông rẻ vì mẫu số ở đỉnh. Định giá dùng LN 2027 đã bỏ các phần đó.',
        sai_khi=['Biên gộp dưới 15% hai quý liên tiếp.', 'Thuế chống bán phá giá HRC bị gỡ hoặc giảm.', 'Sản lượng HRC 2027 giảm so với 2026.']),
    gia_dinh=[dict(bien='Doanh thu 2027', xau='220.000 tỷ', co_so='235.000 tỷ', tot='250.000 tỷ', can_cu=f'2026E ~{f0(E["dt"])}; sản lượng không còn tăng mạnh'),
              dict(bien='Biên gộp', xau='14,5%', co_so='17,5%', tot='19,0%', can_cu='2025 ~16%; 9T/2026 18,1%; KBSV 16,9%'),
              dict(bien='Bán hàng + quản lý', xau='8.300 tỷ', co_so='8.600 tỷ', tot='9.000 tỷ', can_cu='9T/2026 ~5.900'),
              dict(bien='Tài chính, khác', xau='−4.000 tỷ', co_so='−3.600 tỷ', tot='−3.300 tỷ', can_cu='Lãi vay ~1.000 tỷ/quý; không có thu nhập bất thường'),
              dict(bien='P/E', xau='6', co_so='8', tot='10', can_cu=f'Ngành chu kỳ; thấp 10% lịch sử {f1(S["pe_p10"])}, trung vị {f1(S["pe_tv"])}')],
    nguon=[dict(ten='24hmoney — sản lượng HRC Q3', url='https://24hmoney.vn/news/hoa-phat-hpg-loi-nhuan-tren-da-tang-truong-c30a2859427.html'),
           dict(ten='Elibook — Hòa Phát quý 3', url='https://elibook.vn/?p=123398'),
           dict(ten='VCCI 25/9 — HRC hạ, than cốc tăng', url='https://vcci.com.vn/tin-tuc/hoa-phat-tiep-tuc-tang-san-luong-loi-nhuan-co-the-giam-trong-quy-iii'),
           dict(ten='Báo Pháp Luật — BSC nâng dự báo 2026', url='https://doanhnhan.baophapluat.vn/bsc-research-nang-du-bao-loi-nhuan-nam-2026-cua-hoa-phat-hpg-len-30-000-ty-dong-sau-quy-iii-but-pha.html'),
           dict(ten='KBSV — giả định biên 2026/2027', url='https://kbsec.com.vn/pic/Service/KBSV_HPG_Baocaocapnhat_251215.pdf')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
