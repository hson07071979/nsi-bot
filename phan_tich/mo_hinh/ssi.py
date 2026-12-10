# -*- coding: utf-8 -*-
"""SSI — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/ssi.py
Công ty chứng khoán: 'doanh thu' = doanh thu hoạt động, 'lãi gộp' = sau chi phí hoạt động; chi phí tài chính (lãi vay cho margin) nằm trong 'tài chính, khác'."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import dn, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = dn('SSI', q4=dict(dt=3100, bien=0.72, bh=0, ql=80, khac=-850),
       kb={'xau': dict(dt=11500, bien=0.68, bh=0, ql=300, khac=-3400),
           'co_so': dict(dt=13600, bien=0.72, bh=0, ql=320, khac=-3600),
           'tot': dict(dt=16000, bien=0.74, bh=0, ql=340, khac=-3900)},
       pe={'xau': 10, 'co_so': 12, 'tot': 15}, tl_ln=0.81)
E, b, GT, TL, S, D = M['E'], M['b'], M['GT'], M['TL'], M['S'], M['D']

R = ghep(M, ten='Công ty Cổ phần Chứng khoán SSI', nganh='Chứng khoán', san='HOSE',
    tieu_de='Môi giới giảm 62% nhưng margin và danh mục đỡ lợi nhuận — giá đã phản ánh đúng mức đó',
    tom_tat=(f'LNTT 9 tháng ~4.510 tỷ (+11%), đạt 77% kế hoạch; riêng quý 3 −24% vì thanh khoản thị trường giảm. Dư nợ margin 38.294 tỷ, '
             f'top 3 thị trường. P/B {f1(S["pb_nay"], 2)} lần với ROE {f1(S["roe_ttm"] * 100)}% không rẻ. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E["lnm"] - 1)}), P/E 12 → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Cần thanh khoản thị trường quay lại để có biên an toàn.'),
    luan_diem=[
        dict(so='−62%', nhan='doanh thu môi giới Q3', tieu_de='Thanh khoản thị trường là biến số lớn nhất',
             noi_dung=('Doanh thu môi giới và tư vấn quý 3 chỉ ~350 tỷ (−62%) dù SSI giữ thị phần ~11%. Thị phần không cứu được doanh thu khi cả thị trường giao dịch ít đi. '
                       'Điều kiện cho mũi tên "thị trường hồi → SSI tăng": giá trị giao dịch bình quân quay lại mức nửa đầu 2026.'),
             nguon='24hmoney'),
        dict(so='38.294', nhan='tỷ dư nợ margin', tieu_de='Margin và danh mục thu nhập cố định là hai trụ đỡ',
             noi_dung=('Doanh thu cho vay ký quỹ quý 3 1.115 tỷ (+11%). Danh mục đầu tư nghiêng về tài sản có thu nhập ổn định; lãi tự doanh quý 3 ~794 tỷ (−18%). '
                       'Phản biện cùng trục: chi phí tài chính quý 3 tăng 29% lên ~901 tỷ — lãi suất tăng ép chênh lệch cho vay.'),
             nguon='CafeF · Báo Pháp Luật'),
        dict(so=f1(S['pb_nay'], 2), nhan='P/B hiện tại (lần)', tieu_de='Không rẻ: P/B ở mức thấp lịch sử nhưng ROE cũng thấp',
             noi_dung=(f'P/B {f1(S["pb_nay"], 2)}, gần mức thấp 10% lịch sử ({f1(S["pb_p10"], 2)}), trung vị {f1(S["pb_tv"], 2)}. Nhưng ROE 4 quý chỉ {f1(S["roe_ttm"] * 100)}% '
                       '— vốn chủ tăng mạnh sau đợt phát hành 2026 chưa được dùng hết. P/E 4 quý ' + f1(S['pe_nay']) + ' lần ngang các CTCK lớn khác.'),
             nguon='NSI tính từ BCTC + vốn hóa'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/E 12: {pc(TL["co_so"])} — chưa có biên an toàn',
             noi_dung=(f'EPS 2027E {f0(M["EPS"]["co_so"])} đ × P/E 12 = {ngh(GT["co_so"])} nghìn. P/E 12 tương ứng chia ~65% lợi nhuận, tăng dài hạn 7%, chi phí vốn 13%. '
                       f'Xấu {ngh(GT["xau"])} (thanh khoản tiếp tục thấp, P/E 10); tốt {ngh(GT["tot"])} (thị trường hồi, P/E 15).'),
             nguon='mô hình'),
    ],
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[dict(ma='VND', pe=9.8), dict(ma='MBS', pe=12.3), dict(ma='VCI', pe=14.7), dict(ma='TCX', pe=14.7), dict(ma='HCM', pe=26.3)],
                  ghi='ROE 4 quý: TCX 13,8% · MBS 13,3% · SSI 12,6% · VND 9,9% · VCI 9,5% · HCM 9,4%.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026 và kế hoạch 2027',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ. Đạt kế hoạch LNTT năm cần quý 4 ~1.350 tỷ.',
             tac_dong=td(M['dn']['dt']), tac_dong_ghi='mỗi 5% doanh thu 2027', theo_doi='GTGD bình quân'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Thanh khoản thị trường thấp kéo dài',
             noi_dung='Lãi suất tiết kiệm 8,3% hút tiền khỏi cổ phiếu. Môi giới và tự doanh nhạy nhất với điều này.',
             tac_dong=td(M['dn']['bien'] * 4, '−'), tac_dong_ghi='nếu biên gộp −4 điểm như kịch bản xấu', theo_doi='GTGD HOSE'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Chi phí vốn cho margin tăng',
             noi_dung='Chi phí tài chính quý 3 +29%. Nếu lãi vay ngân hàng tiếp tục tăng mà lãi margin không tăng theo, chênh lệch cho vay thu hẹp.',
             tac_dong='—', tac_dong_ghi='trong tài chính, khác', theo_doi='lãi suất liên ngân hàng'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='Dòng vốn ngoại sau nâng hạng FTSE',
             noi_dung='Các đợt vào rổ FTSE thị trường mới nổi năm 2027 có thể kéo thanh khoản và mảng môi giới tổ chức, nơi SSI mạnh.',
             tac_dong='—', tac_dong_ghi='nằm trong kịch bản tốt', theo_doi='khối ngoại ròng'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 18,45 nghìn, P/E {f1(18450 / M["EPS"]["co_so"])} lần LN 2027E cơ sở: giá đang trả cho thị trường đi ngang.',
                   nguoi_ban='Nhà đầu tư mua theo kỳ vọng nâng hạng đã chốt; thanh khoản thị trường giảm.',
                   tin_xau_ke_tiep='Q4/2026 nếu thanh khoản tiếp tục thấp.',
                   phep_thu='Nếu GTGD thị trường giảm thêm mà giá không thủng đáy 52 tuần → tin xấu đã vào giá.',
                   ket_luan='Giá phản ánh vừa đủ kịch bản cơ sở; không có biên an toàn cho kịch bản xấu.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan', gt='CFO công ty chứng khoán biến động theo dư nợ margin — không dùng làm phép thử.'),
                dict(dk='Tăng trưởng không chậm lại', kq='truot', gt='Quý 3 LNTT −24%.'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Thanh khoản toàn thị trường.'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Chưa có nền rõ.')],
        bay_dinh='Lợi nhuận công ty chứng khoán theo chu kỳ thị trường. Quý 3/2025 là đỉnh (có lãi từ VPB); định giá dùng 2027 không có khoản đó.',
        sai_khi=['GTGD bình quân HOSE quý dưới mức quý 3/2026.', 'Dư nợ margin giảm hai quý liên tiếp.', 'Lỗ tự doanh quý.']),
    gia_dinh=[dict(bien='Doanh thu hoạt động 2027', xau='11.500 tỷ', co_so='13.600 tỷ', tot='16.000 tỷ', can_cu=f'2026E ~{f0(E["dt"])}'),
              dict(bien='Biên sau chi phí hoạt động', xau='68%', co_so='72%', tot='74%', can_cu='9T/2026 ~73%'),
              dict(bien='Chi phí tài chính ròng, khác', xau='−3.400 tỷ', co_so='−3.600 tỷ', tot='−3.900 tỷ', can_cu='9T/2026 ~−2.300; dư nợ margin tăng'),
              dict(bien='P/E', xau='10', co_so='12', tot='15', can_cu=f'Thấp 10% lịch sử {f1(S["pe_p10"])}, trung vị {f1(S["pe_tv"])}')],
    ke_hoach=[dict(ten='LNTT', dat=4510, ke_hoach=round(4510 / 0.77))], ke_hoach_ghi='9 tháng đạt 77% kế hoạch LNTT năm.',
    nguon=[dict(ten='24hmoney — môi giới giảm mạnh, vì sao lợi nhuận vẫn tăng', url='https://24hmoney.vn/news/ssi-moi-gioi-giam-manh-vi-sao-loi-nhuan-9-thang-van-tang-11-c30a2848213.html'),
           dict(ten='CafeF — lợi nhuận quý 3/2026', url='https://cafef.vn/he-lo-loi-nhuan-chung-khoan-ssi-trong-quy-3-2026-188261020181143663.chn'),
           dict(ten='Báo Pháp Luật — BCTC công ty mẹ Q3', url='https://doanhnhan.baophapluat.vn/chung-khoan-ssi-ssi-bao-lai-9-thang-dat-3-400-ty-dong-tang-manh-ty-trong-danh-muc-co-phieu.html'),
           dict(ten='Thời báo Tài chính — 77% kế hoạch', url='https://thoibaotaichinhvietnam.vn/chung-khoan-ssi-uoc-dat-4-510-ty-dong-loi-nhuan-truoc-thue-sau-9-thang-205688.html')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
