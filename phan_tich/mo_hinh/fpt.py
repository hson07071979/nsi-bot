# -*- coding: utf-8 -*-
"""FPT — báo cáo Phân tích đợt 2 (Claude, 11/12/2026). Chạy: python phan_tich/mo_hinh/fpt.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khung import dn, ghep, ghi, in_kq, f0, f1, pc, ngh, td

M = dn('FPT', q4=dict(dt=17000, bien=0.305, bh=1300, ql=1500, khac=1000),
       kb={'xau': dict(dt=59900, bien=0.310, bh=4900, ql=5600, khac=3300),
           'co_so': dict(dt=63900, bien=0.318, bh=5110, ql=5750, khac=3900),
           'tot': dict(dt=66500, bien=0.325, bh=5250, ql=5850, khac=4300)},
       pe={'xau': 8, 'co_so': 11, 'tot': 14}, tl_ln=0.887)
E, b, GT, TL, S = M['E'], M['b'], M['GT'], M['TL'], M['S']

R = ghep(M, ten='Công ty Cổ phần FPT', nganh='Công nghệ thông tin', san='HOSE',
    tieu_de='P/E 8,9 lần — thị trường đang định giá FPT như một công ty gia công sắp bị AI thay thế',
    tom_tat=(f'LN cổ đông 9 tháng 7.778 tỷ (+13%), quý 3 kỷ lục 2.723 tỷ. Nhưng chuyển đổi số nước ngoài quý 3 chỉ +3,7% và đơn ký mới '
             f'gần bằng doanh thu — đó là lý do P/E rơi từ trung vị {f1(S["pe_tv"])} xuống {f1(S["pe_nay"])} lần. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E["lnm"] - 1)}), P/E 11 → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Điều kiện: đơn ký mới quý 4 trở lại ≥ 1,2 lần doanh thu.'),
    luan_diem=[
        dict(so=f1(S['pe_nay']), nhan='P/E 4 quý (lần)', tieu_de='Rẻ nhất lịch sử vì nỗi sợ AI, không vì lợi nhuận giảm',
             noi_dung=(f'Trung vị P/E của FPT từ 2019 là {f1(S["pe_tv"])} lần, mức thấp 10% là {f1(S["pe_p10"])}; nay {f1(S["pe_nay"])}. Lợi nhuận vẫn tăng 13%. '
                       'Cơ chế: nhà đầu tư toàn cầu định giá lại các công ty gia công phần mềm vì AI làm giảm nhu cầu kỹ sư; FPT bị kéo theo. '
                       'P/E thấp là bối cảnh. Câu hỏi đúng: tăng trưởng 2027 còn hai chữ số không.'),
             nguon='NSI tính từ BCTC + vốn hóa · Beacon Media'),
        dict(so='+3,7%', nhan='chuyển đổi số nước ngoài Q3', tieu_de='Đầu tàu chậm lại: quý 4 là bài kiểm tra',
             noi_dung=('Chuyển đổi số nước ngoài 9 tháng 14.411 tỷ (+16,3%), nửa đầu +23,8% — quy ra quý 3 chỉ +3,7%. Tỷ lệ ký mới/doanh thu riêng quý 3 ~1,02 lần, '
                       'từ 1,39 lần nửa đầu năm. Mảng AI và dữ liệu vẫn +55–57%. Điều kiện để mũi tên "đơn hàng → doanh thu 2027" đúng: đơn ký mới phục hồi trong quý 4.'),
             nguon='Elibook 22/10 · Báo Pháp Luật'),
        dict(so='89%', nhan='công nghệ trong doanh thu', tieu_de='Đổi cấu trúc: FPT Telecom chuyển sang ghi theo tỷ lệ sở hữu',
             noi_dung=('Từ 2026 FPT không hợp nhất toàn bộ FPT Telecom mà chỉ ghi phần lãi theo tỷ lệ sở hữu, nên doanh thu và vốn chủ giảm một bậc từ quý 1/2026; '
                       'lợi nhuận cổ đông không đổi. Khối công nghệ chiếm 89% doanh thu nhưng chỉ ~58% LNTT 9 tháng. So sánh doanh thu 2025 trong bảng là số cũ.'),
             nguon='CafeF 21/10 · Elibook'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/E 11 cho tăng trưởng ~10%: {pc(TL["co_so"])}',
             noi_dung=(f'EPS 2027E {f0(M["EPS"]["co_so"])} đ × P/E 11 = {ngh(GT["co_so"])} nghìn. P/E 11 tương ứng chia ~50% lợi nhuận, tăng dài hạn 9%, chi phí vốn 13–14% — '
                       f'thấp hơn nhiều trung vị cũ. Xấu {ngh(GT["xau"])} (LN 2027 giảm nhẹ, P/E 8 như hiện nay); tốt {ngh(GT["tot"])} (đơn hàng phục hồi, P/E 14). '
                       'Vietcap tính P/E 2026 ~10,8 lần, BSC P/E 2027 ~10 lần.'),
             nguon='mô hình · CTCK qua elibook'),
    ],
    thong_tin=dict(ghi='Vốn chủ giảm từ Q1/2026 do thôi hợp nhất FPT Telecom.'),
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[dict(ma='CTR', pe=11.7), dict(ma='MWG', pe=9.3), dict(ma='VNM', pe=10.0), dict(ma='MCH', pe=22.4)],
                  ghi='Trong nước không có công ty công nghệ cùng quy mô; so với CTR (hạ tầng viễn thông) và các doanh nghiệp vốn hóa lớn có ROE cao để định vị.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026 và đơn ký mới',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(M["q4"]["lnm"])} tỷ (Mirae dự báo >3.001). Con số quan trọng hơn là đơn ký mới nước ngoài: dưới 1,1 lần doanh thu là tín hiệu tăng trưởng 2027 chậm.',
             tac_dong=td(M['dn']['dt']), tac_dong_ghi='mỗi 5% doanh thu 2027', theo_doi='đơn ký mới, DT nước ngoài'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='AI thay thế dịch vụ gia công phần mềm',
             noi_dung='Rủi ro định giá lớn nhất: khách hàng Nhật, Mỹ dùng AI thay cho thuê ngoài. Phản biện cùng trục: FPT đang bán chính dịch vụ AI (doanh thu AI/dữ liệu +55%), hai "nhà máy AI" tại Việt Nam và Nhật khai thác >90%.',
             tac_dong=td(M['dn']['pe']), tac_dong_ghi='mỗi 1 lần P/E', theo_doi='DT AI, đơn ký mới'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Yên Nhật yếu',
             noi_dung='Nhật Bản là thị trường nước ngoài lớn nhất. Yên giảm làm doanh thu quy đổi giảm dù hợp đồng không đổi.',
             tac_dong=td(M['dn']['bien']), tac_dong_ghi='mỗi 1 điểm % biên gộp', theo_doi='JPY/VND'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='Chuyển đổi số khu vực công trong nước',
             noi_dung='Dự án chuyển đổi số cho khối Chính phủ và doanh nghiệp lớn đỡ doanh thu 9 tháng. Đầu tư công cho số hóa năm 2027 là phần tăng thêm.',
             tac_dong='—', tac_dong_ghi='nằm trong kịch bản tốt', theo_doi='DT trong nước'),
        dict(thoi_diem='Liên tục', loai='hai_chieu', tieu_de='Giáo dục chững lại',
             noi_dung='Doanh thu giáo dục quý 3 giảm 5% vì cạnh tranh với đại học công lập. Mảng này đóng góp lợi nhuận ổn định nên chậm lại kéo biên chung.',
             tac_dong='—', tac_dong_ghi='nhỏ', theo_doi='tuyển sinh 2027'),
    ],
    lop_nsi=dict(
        khau5=dict(ky_vong_ngam=f'Ở 48,3 nghìn, P/E {f1(48300 / M["EPS"]["co_so"])} lần LN 2027E: giá đang hàm ý tăng trưởng gần bằng 0 kéo dài.',
                   nguoi_ban='Khối ngoại và quỹ công nghệ toàn cầu giảm tỷ trọng ngành gia công phần mềm vì AI.',
                   tin_xau_ke_tiep='Đơn ký mới Q4/2026 (cuối 1/2027) — nếu vẫn ~1 lần doanh thu, CTCK sẽ hạ dự báo 2027.',
                   phep_thu='Nếu đơn ký mới yếu mà giá không thủng đáy 52 tuần trên khối lượng lớn → tin xấu đã vào giá.',
                   ket_luan='Giá đã trả cho kịch bản tăng trưởng gần 0; mô hình cơ sở vẫn +10%. Phần chưa chắc là tốc độ đơn hàng.'),
        bon_dk=[dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan', gt='LN +13%; CFO 4 quý ~5.060 tỷ / LN ~10.300 = 0,49 — vốn lưu động tăng.'),
                dict(dk='Tăng trưởng không chậm lại', kq='truot', gt='Quý 3 chậm lại (DT nước ngoài +3,7%).'),
                dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Định giá lại toàn ngành gia công vì AI.'),
                dict(dk='Giá đã ổn định', kq='mot_phan', gt='Chưa có nền rõ.')],
        bay_dinh='Không phải đỉnh chu kỳ: biên gộp ổn định 31–32%. Bẫy ở đây là mặt bằng định giá cũ (P/E 19) — không dùng.',
        sai_khi=['Đơn ký mới nước ngoài dưới 1,1 lần doanh thu hai quý liên tiếp.', 'LN cổ đông quý tăng dưới 5% so với cùng kỳ.',
                 'Doanh thu AI/dữ liệu tăng dưới 30%.']),
    gia_dinh=[dict(bien='Doanh thu 2027', xau='59.900 tỷ', co_so='63.900 tỷ', tot='66.500 tỷ', can_cu='2026E ~57.000 (đã tách FPT Telecom); KBSV +14%'),
              dict(bien='Biên gộp', xau='31,0%', co_so='31,8%', tot='32,5%', can_cu='9T/2026 32,0%'),
              dict(bien='Bán hàng + quản lý / DT', xau='17,5%', co_so='17,0%', tot='16,7%', can_cu='9T/2026 17,2%'),
              dict(bien='Tài chính, liên kết (FPT Telecom), khác', xau='3.300 tỷ', co_so='3.900 tỷ', tot='4.300 tỷ', can_cu='9T/2026 ~2.870'),
              dict(bien='P/E', xau='8', co_so='11', tot='14', can_cu='Hiện 8,9 · thấp 10% lịch sử 12,4 · trung vị 19,2')],
    ghi_dp='2025A là số cũ còn hợp nhất FPT Telecom — doanh thu, biên không so sánh được với 2026; LN cổ đông so sánh được. 2026E = 9T + Q4 ước tính.',
    van_hanh=[dict(loai='cot', tieu_de='LN cổ đông theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='LN cổ đông', gt=M['D']['lnm'])], nguon='BCTC — so sánh được qua đợt tách FPT Telecom'),
              dict(loai='cot', tieu_de='LNTT theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='LNTT', gt=M['D']['lntt'])], nguon='BCTC')],
    nguon=[dict(ten='Elibook 22/10 — FPT quý 3 trượt dự báo', url='https://elibook.vn/2026/10/22/fpt-quy-3-truot-du-bao-2-co-may-ky-hop-dong-bat-ngo-hut-hoi/'),
           dict(ten='Báo Pháp Luật — KQKD 9 tháng', url='https://doanhnhan.baophapluat.vn/fpt-bao-lai-rong-quy-3-cao-ky-luc-mang-cong-nghe-dong-gop-89-doanh-thu.html'),
           dict(ten='CafeF — thôi hợp nhất FPT Telecom', url='https://cafef.vn/fpt-lai-hon-2700-ty-trong-quy-3-tiep-tuc-lap-ky-luc-moi-188261021093213162.chn'),
           dict(ten='Báo Pháp Luật — Mirae dự báo Q4', url='https://doanhnhan.baophapluat.vn/chung-khoan-mirae-asset-ky-vong-fpt-lai-rong-vuot-3-000-ty-dong-trong-quy-cuoi-nam.html'),
           dict(ten='Elibook — định giá CTCK', url='https://elibook.vn/?p=124192')])

if __name__ == '__main__':
    ghi(R); in_kq(M)
