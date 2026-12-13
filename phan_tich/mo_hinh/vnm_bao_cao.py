# -*- coding: utf-8 -*-
"""Báo cáo phân tích VNM (bản làm thử, Claude viết 10/12/2026) -> phan_tich/bao_cao/VNM.json.
Khung: c Quyên (luận điểm từ trên xuống -> kiểm chứng từ dưới lên -> định giá theo kỳ vọng -> kỹ thuật -> rủi ro trước)
+ kỷ luật IES (mỗi mũi tên có điều kiện, P/E thấp chỉ là bối cảnh, cơ chế thay câu chuyện, một phản biện cùng trục)
+ lớp port NSI (khâu 5, 4 điều kiện, bẫy đỉnh chu kỳ, điều kiện sai). Số dẫn xuất lấy từ vnm.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vnm as M

K = M.KB; B = K['co_so']; E = M.E26; A = M.A25
f0 = lambda x: f'{int(round(x)):,}'.replace(',', '.')
f1 = lambda x: f'{x:,.1f}'.replace(',', '#').replace('.', ',').replace('#', '.')
pc = lambda x, n=1: (('+' if x >= 0 else '−') + f'{abs(x) * 100:.{n}f}'.replace('.', ',') + '%')
ngh = lambda x: f'{x / 1000:,.1f}'.replace('.', ',')          # đồng -> nghìn đồng

# cầu nối LN cổ đông 2026E -> 2027E (sau thuế, kịch bản cơ sở)
t = 1 - 0.198
cau = [
    ['Doanh thu tăng (giữ biên 2026E)', round((B['dt'] - E['dt']) * E['bien'] * t)],
    ['Biên gộp giảm (giá sữa bột)', round(B['dt'] * (B['bien'] - E['bien']) * t)],
    ['Chi phí bán hàng, quản lý', round(-((B['bh'] + B['ql']) - (E['bh'] + E['ql'])) * t)],
    ['Tài chính, liên kết, khác', round((B['khac'] - E['khac']) * t)],
]
cau.append(['Thuế, cổ đông thiểu số', round(B['lnm'] - E['lnm'] - sum(x[1] for x in cau))])

PE_LS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vnm_pe.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vnm_pe.json')) else []

R = dict(
    ma='VNM', ten='Công ty Cổ phần Sữa Việt Nam (Vinamilk)', nganh='Thực phẩm & đồ uống', san='HOSE',
    cap_nhat='2026-12-10', ky_so_lieu='BCTC Q3/2026', lam_lai='Sau BCTC Q4/2026 (khoảng cuối 1/2027)',
    nguoi_viet='Claude (Opus 5.5) · khung NSI', ban='chinh_thuc',
    gia_tham_chieu=M.GIA, ngay_gia=M.NGAY_GIA,
    dinh_gia=dict(
        phuong_phap='P/E × LN cổ đông 2027E · P/E neo vào lãi suất, không neo vào lịch sử',
        xau=dict(gia=M.GT['xau'], eps=M.EPS['xau'], pe=M.PE['xau']),
        co_so=dict(gia=M.GT['co_so'], eps=M.EPS['co_so'], pe=M.PE['co_so']),
        tot=dict(gia=M.GT['tot'], eps=M.EPS['tot'], pe=M.PE['tot']),
        ctck=dict(thap=60500, cao=74700, so=6, ghi='HSC, Vietcap, MBS, VCBS, BVSC, ACBS — 11/2026 (tham khảo)'),
    ),
    tieu_de='Rẻ nhất từ 2019 vì lãi suất, không vì doanh nghiệp yếu — nhưng năm 2027 gần như đi ngang',
    tom_tat=(f'LN cổ đông 9 tháng 8.560 tỷ (+30,6%), nội địa quay lại tăng 3 quý liên tiếp. P/E 4 quý {f1(M.GIA * M.CP / 1e3 / 11400)} lần — '
             f'thấp nhất từ 2019 — nhưng chủ yếu vì lãi tiết kiệm đã lên 8,3% và giá sữa bột tăng khiến lợi nhuận 2027 gần như đứng yên. '
             f'Định giá theo lãi suất cho giá trị cơ sở {ngh(M.GT["co_so"])} nghìn đ/cp ({pc(M.TL["co_so"])}); cổ tức 4.350 đ (~8%) là phần lợi nhuận chắc hơn.'),
    luan_diem=[
        dict(so='10,0', nhan='P/E 4 quý, thấp nhất từ 2019', tieu_de='Rẻ vì lãi suất: P/E đi theo lãi tiết kiệm, không theo lịch sử',
             noi_dung=('Trung vị P/E của VNM từ 2019 là 16,4 lần, mức thấp 10% là 13,4 lần; nay 10,0 lần. Cơ chế: VNM chia ~80% lợi nhuận làm cổ tức nên được định giá '
                       'như một tài sản sinh lợi suất. Lãi tiết kiệm 6–12 tháng đã lên 8,3% (từ ~5,5% giữa 2025). Lợi suất lợi nhuận 10% và cổ tức 8% của VNM giờ chỉ nhỉnh hơn gửi tiết kiệm '
                       'một chút. Vì vậy dùng P/E trung vị cũ (16 lần) là bẫy: con số đó hình thành khi lãi suất ~5%. Với chi phí vốn ~11,5% và tăng trưởng dài hạn ~4%, P/E hợp lý ~11,5 lần.'),
             nguon='NSI tính từ BCTC + giá · lãi suất NHNN 10/2026 · mô hình'),
        dict(so='+11,1%', nhan='doanh thu nội địa 9T/2026', tieu_de='Nội địa phục hồi thật, đã 3 quý — không phải nhờ nền thấp',
             noi_dung=('Doanh thu trong nước Q3 14.718 tỷ (+8,8%), 9T 41.313 tỷ (+11,1%); nước ngoài 9T 12.148 tỷ (+27,9%) nhưng Q3 chỉ +8,3% — đang chậm lại. '
                       'Hệ thống ~1.000 cửa hàng mục tiêu 2026 và dòng cao cấp (Green Farm) kéo nội địa. Điều kiện để mũi tên "phục hồi → lợi nhuận" còn đúng năm 2027: '
                       'nội địa giữ ≥ +4% sau khi thuế GTGT 8% hết hạn 31/12/2026 (giá niêm yết dự kiến +1,9%).'),
             nguon='Vinamilk 30/10 · baovanhoa, TTTC · HSC qua elibook 06/12'),
        dict(so=pc(B['lnm'] / E['lnm'] - 1), nhan='LN cổ đông 2027E (cơ sở)', tieu_de='Giá sữa bột ăn hết phần tăng doanh thu 2027',
             noi_dung=(f'Sữa bột gầy trên sàn GDT tăng 57–77% từ đầu năm; VNM chốt giá nguyên liệu 3–6 tháng nên giá cao đi vào nửa đầu 2027. '
                       f'Mô hình cơ sở: doanh thu 2027 {f0(B["dt"])} tỷ ({pc(B["dt"] / E["dt"] - 1)}), biên gộp {f1(B["bien"] * 100)}% (2026E {f1(E["bien"] * 100)}%) → '
                       f'LN cổ đông {f0(B["lnm"])} tỷ, gần như bằng 2026E {f0(E["lnm"])} tỷ. Sáu CTCK dự báo 11.338–12.370 tỷ; mô hình nằm ở đầu thấp.'),
             nguon='MBS, VCBS, Vietcap, HSC qua elibook 27/11 · mô hình'),
        dict(so=ngh(M.GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'Định giá theo lãi suất: {pc(M.TL["co_so"])} so với giá, cộng ~8% cổ tức',
             noi_dung=(f'EPS 2027E cơ sở {f0(M.EPS["co_so"])} đ × P/E {f1(M.PE["co_so"])} = {ngh(M.GT["co_so"])} nghìn đ. Xấu {ngh(M.GT["xau"])} (biên 40,0%, lãi suất lên thêm, P/E 9,5); '
                       f'tốt {ngh(M.GT["tot"])} (biên 42,5%, lãi suất hạ, P/E 13,5). Giá mục tiêu 6 CTCK 60,5–74,7 nghìn cao hơn vì họ neo P/E lịch sử hoặc DCF với WACC 10–12,7%.'),
             nguon='mô hình · CTCK qua elibook'),
    ],
    thong_tin=dict(cp_luu_hanh_trieu=round(M.CP, 1), lnst_ttm_ty=11400, von_csh_ty=38264, co_tuc_d=4350, so_huu_nn='49,95%', tien_rong_ty=18458,
                   ghi='Tiền ròng 30/9/2026 (Vietcap qua elibook). Sở hữu nước ngoài theo elibook 06/12.'),
    du_phong=dict(cot=['2025A', '2026E', '2027E'], dong=[
        dict(ten='Doanh thu (tỷ)', gt=[A['dt'], round(E['dt']), round(B['dt'])]),
        dict(ten='Biên gộp (%)', gt=[round(A['lg'] / A['dt'] * 100, 1), round(E['bien'] * 100, 1), round(B['bien'] * 100, 1)], dv='%'),
        dict(ten='LN cổ đông (tỷ)', gt=[A['lnm'], round(E['lnm']), round(B['lnm'])], dam=True),
        dict(ten='Tăng trưởng', gt=[None, round((E['lnm'] / A['lnm'] - 1) * 100, 1), round((B['lnm'] / E['lnm'] - 1) * 100, 1)], dv='pct'),
        dict(ten='EPS (đ)', gt=[round(A['lnm'] * (1 - M.QUY_KTPL) / M.CP * 1000), round(E['lnm'] * (1 - M.QUY_KTPL) / M.CP * 1000), M.EPS['co_so']]),
        dict(ten='P/E tại giá hiện tại', gt=[round(M.GIA / (A['lnm'] * (1 - M.QUY_KTPL) / M.CP * 1000), 1), round(M.GIA / (E['lnm'] * (1 - M.QUY_KTPL) / M.CP * 1000), 1), round(M.GIA / M.EPS['co_so'], 1)], dv='x', may_tinh=True),
    ], ghi='2025A: BCTC. 2026E = 9 tháng BCTC + Q4 ước tính. EPS theo 2.090 triệu cổ phiếu, sau trích quỹ khen thưởng phúc lợi ~10% LN (như EPS công bố).'),
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[
        dict(ma='MCH', pe=22.4), dict(ma='KDC', pe=19.1), dict(ma='SAB', pe=12.1), dict(ma='MSN', pe=10.4)],
        ghi='So với doanh nghiệp tiêu dùng niêm yết trong nước. MCH, KDC có tăng trưởng hoặc biên khác hẳn; SAB, MSN có nợ hoặc chu kỳ riêng — chỉ để định vị, không dùng làm giá mục tiêu.'),
    ln_theo_phan=dict(tieu_de='Doanh thu theo thị trường (tỷ đồng)', nhom=['Trong nước', 'Nước ngoài'],
                      cot=['2025A', '2026E', '2027E'],
                      gt=[[M.TN_25, round(E['tn']), round(B['tn'])], [M.NN_25, round(E['nn']), round(B['nn'])]],
                      ghi='Nước ngoài 2025 ước từ tăng trưởng công bố; quý 4/2025 giả định bằng quý 3.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: quý đầu tiên chịu giá sữa bột mới?',
             noi_dung='Mô hình cần LN cổ đông Q4 khoảng 2.950 tỷ (cùng kỳ 2.840). VCBS cho rằng nguyên liệu đã chốt giá tới hết 2026; Vietcap cho rằng khung chốt chỉ 3–6 tháng. Biên gộp Q4 cho biết ai đúng.',
             tac_dong=f'±{ngh(dn_b := M.dn["bien"])} nghìn đ/cp', tac_dong_ghi='mỗi 1 điểm % biên gộp 2027', theo_doi='biên gộp Q4, LN Q4'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Lãi suất huy động tiếp tục tăng',
             noi_dung='Lãi tiết kiệm 6–12 tháng 8,3% (NHNN, 10/2026), tăng đều từ giữa 2025. Đây là biến lớn nhất với định giá VNM vì cổ phiếu được trả như tài sản sinh lợi suất. Phản biện cùng trục: lãi suất cao cũng làm VNM có thêm thu nhập từ 18.458 tỷ tiền ròng.',
             tac_dong=f'∓{ngh(M.dn["lai_suat"])} nghìn đ/cp', tac_dong_ghi='mỗi 1 điểm % chi phí vốn', theo_doi='lãi tiết kiệm 6–12T'),
        dict(thoi_diem='Nửa đầu 2027', loai='rui_ro', muc=3, tieu_de='Giá sữa bột ở mức cao lâu hơn dự kiến',
             noi_dung='Sữa bột gầy +57–77% từ đầu năm, sữa bột 11/2026 khoảng 4.081 USD/tấn (+21%). VNM nhập ~70% nguyên liệu. Theo VNDirect, sữa bột gầy +10% làm biên gộp giảm ~0,6 điểm.',
             tac_dong=f'−{ngh(M.dn["bien"] * 0.6)} nghìn đ/cp', tac_dong_ghi='mỗi +10% giá sữa bột gầy', theo_doi='GDT 2 lần/tháng'),
        dict(thoi_diem='1/1/2027', loai='hai_chieu', tieu_de='Thuế GTGT 8% hết hạn',
             noi_dung='HSC ước giá niêm yết ngành sữa tăng ~1,9%. Doanh thu thuần của VNM không đổi nếu chuyển hết sang người mua; rủi ro là sản lượng nội địa chậm lại.',
             tac_dong=f'±{ngh(M.dn["tn"])} nghìn đ/cp', tac_dong_ghi='mỗi 5% doanh thu nội địa 2027', theo_doi='DT nội địa Q1/27'),
        dict(thoi_diem='4/2027', loai='hai_chieu', tieu_de='ĐHĐCĐ: kế hoạch 2027 và cổ tức',
             noi_dung='Cổ tức 4.350 đ (~8%) là lý do chính để giữ VNM khi lãi suất cao. HSC lưu ý năm 2025 cổ tức 11.264 tỷ vượt FCF 6.906 tỷ. Kế hoạch cổ tức thấp hơn sẽ đánh vào đúng lý do đó.',
             tac_dong='—', tac_dong_ghi='dưới 3.500 đ: xem lại luận điểm', theo_doi='nghị quyết ĐHĐCĐ'),
        dict(thoi_diem='22/3, 21/6, 20/9/2027', loai='catalyst', tieu_de='Các đợt còn lại vào rổ FTSE thị trường mới nổi',
             noi_dung='VNM vào rổ FTSE Russell từ 21/9/2026; ba đợt còn lại 20% / 35% / 35%. Khối ngoại mua ròng ~303 tỷ trong 10 phiên 20/11–4/12 sau khi bán ròng ~708 tỷ trong 250 phiên.',
             tac_dong='—', tac_dong_ghi='dòng tiền, không đổi giá trị', theo_doi='khối ngoại ròng'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Jardine (Platinum Victory) còn 52,55 triệu cổ phiếu',
             noi_dung='Khoảng 2.860 tỷ, tương đương ~23 phiên thanh khoản; quỹ này đã đăng ký bán hết hồi 3–4/2026. Nếu bán sẽ hút phần lớn lực mua của khối ngoại.',
             tac_dong='—', tac_dong_ghi='áp lực cung ngắn hạn', theo_doi='giao dịch cổ đông lớn'),
        dict(thoi_diem='2027–2028', loai='catalyst', tieu_de='Tự chủ sữa tươi: nhà máy Mega 800 triệu lít, Green Farm nhân đôi đàn',
             noi_dung='Nhà máy Mega chạy dưới công suất; Green Farm Tây Ninh dự kiến từ 8.000 lên 16.000 con. VCBS kỳ vọng tự chủ sữa tươi năm 2028 — giảm phụ thuộc sữa bột nhập. Chưa có số vốn và mốc rõ nên chưa tính vào cơ sở.',
             tac_dong='—', tac_dong_ghi='chưa định lượng', theo_doi='đàn bò, công suất'),
    ],
    lop_nsi=dict(
        khau5=dict(
            ky_vong_ngam='Ở 54,5 nghìn, P/E 10 lần và cổ tức ~8%: thị trường đang trả cho VNM như một trái phiếu không tăng trưởng, trong khi lãi tiết kiệm 8,3%.',
            nguoi_ban='Khối ngoại bán ròng ~708 tỷ trong 250 phiên, nay quay lại mua ròng; Jardine còn 2,51% là người bán cận biên tiềm năng.',
            tin_xau_ke_tiep='KQKD Q4/2026 cuối tháng 1/2027 — biên gộp có thể xuống ~41%.',
            phep_thu='Nếu biên Q4 ≤ 41% mà giá không thủng đáy 52,5 nghìn (25/11) trên khối lượng lớn → tin xấu đã vào giá.',
            ket_luan='Tin xấu 2027 đi ngang đã được CTCK hạ dự báo và giá phản ánh phần lớn (−28% từ đỉnh 75,5). Phần chưa chắc là lãi suất.'),
        bon_dk=[
            dict(dk='LN lõi tăng thật, CFO xác nhận', kq='dat', gt='CFO 4 quý / LN = 0,83; FCF 7.828 tỷ.'),
            dict(dk='Tăng trưởng không chậm lại', kq='truot', gt='2026 +22% nhờ sữa bột rẻ 2025; 2027 cơ sở gần 0%.'),
            dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Lãi suất và giá nguyên liệu thế giới — nhưng nguyên liệu tác động thẳng vào lợi nhuận.'),
            dict(dk='Giá đã ổn định', kq='dat', gt='Nền 30 phiên ~9%, khối lượng ~74% bình thường (máy NSI).'),
        ],
        bay_dinh='Lợi nhuận 2026 hưởng lợi giá sữa bột rẻ năm 2025 — một đỉnh nhỏ của chu kỳ nguyên liệu. Định giá dùng LN 2027 (đã trừ phần này) nên không dính bẫy. Biên gộp 42,3% vẫn thấp hơn 2018–2020 (46–47%).',
        sai_khi=['Biên gộp dưới 40% hai quý liên tiếp.', 'Doanh thu nội địa Q4/26 hoặc Q1/27 tăng dưới 2%.',
                 'Cổ tức 2027 dưới 3.500 đ/cp.', 'Lãi tiết kiệm 6–12 tháng vượt 9%.'],
    ),
    trang2=dict(
        du_phong_mang=dict(cot=['2025A', '2026E', '2027E'], nhom=[
            dict(ten='Trong nước', dong=[dict(ten='Doanh thu (tỷ)', gt=[M.TN_25, round(E['tn']), round(B['tn'])], tang=True)]),
            dict(ten='Nước ngoài', dong=[dict(ten='Doanh thu (tỷ)', gt=[M.NN_25, round(E['nn']), round(B['nn'])], tang=True)]),
            dict(ten='Hợp nhất', dong=[
                dict(ten='Doanh thu (tỷ)', gt=[A['dt'], round(E['dt']), round(B['dt'])], tang=True),
                dict(ten='Lãi gộp (tỷ)', gt=[A['lg'], round(E['lg']), round(B['lg'])]),
                dict(ten='Biên gộp (%)', gt=[round(A['lg'] / A['dt'] * 100, 1), round(E['bien'] * 100, 1), round(B['bien'] * 100, 1)]),
                dict(ten='Bán hàng + quản lý (tỷ)', gt=[A['bh'] + A['ql'], round(E['bh'] + E['ql']), round(B['bh'] + B['ql'])]),
                dict(ten='Lãi từ bán hàng (tỷ)', gt=[A['lg'] - A['bh'] - A['ql'], round(E['cot_loi']), round(B['cot_loi'])], tang=True),
                dict(ten='Tài chính, liên kết, khác (tỷ)', gt=[A['khac'], round(E['khac']), round(B['khac'])]),
                dict(ten='LNTT (tỷ)', gt=[A['lntt'], round(E['lntt']), round(B['lntt'])]),
                dict(ten='LN cổ đông (tỷ)', gt=[A['lnm'], round(E['lnm']), round(B['lnm'])], tang=True, dam=True)]),
        ], ghi='Trong nước/nước ngoài 2025 suy từ % tăng công bố 9T/2026; quý 4/2025 nước ngoài giả định bằng quý 3. Q4/2026E: DT 17.879 tỷ, biên 41,5%, LN 2.947 tỷ.'),
        dinh_gia_phan=dict(cot=['Xấu', 'Cơ sở', 'Tốt'], dong=[
            dict(ten='LN cổ đông 2027E (tỷ)', gt=[round(K[k]['lnm']) for k in ('xau', 'co_so', 'tot')]),
            dict(ten='EPS 2027E (đ)', gt=[M.EPS[k] for k in ('xau', 'co_so', 'tot')]),
            dict(ten='P/E', gt=[M.PE[k] for k in ('xau', 'co_so', 'tot')]),
            dict(ten='Giá trị mỗi cổ phiếu (đ)', gt=[M.GT[k] for k in ('xau', 'co_so', 'tot')], dam=True)],
            ghi='Không cộng riêng tiền ròng vì lãi tiền gửi đã nằm trong lợi nhuận.'),
        gia_dinh=[
            dict(bien='Doanh thu trong nước 2027', xau='+2%', co_so='+5%', tot='+7%', can_cu='9T/2026 +11,1%, Q3 +8,8%; GTGT về 10% từ 1/2027'),
            dict(bien='Doanh thu nước ngoài 2027', xau='+3%', co_so='+8%', tot='+12%', can_cu='9T +27,9% nhưng Q3 chỉ +8,3%; Angkormilk Q3 +42,4%'),
            dict(bien='Biên gộp 2027', xau='40,0%', co_so='41,3%', tot='42,5%', can_cu='2026E 42,3%; sữa bột gầy +57–77%; CTCK 40,4–42,2%'),
            dict(bien='Bán hàng + quản lý / DT', xau='24,5%', co_so='23,9%', tot='23,6%', can_cu='2025 24,4%; 2026E 24,2%'),
            dict(bien='Tài chính, liên kết, khác', xau='1.150 tỷ', co_so='1.300 tỷ', tot='1.400 tỷ', can_cu='2026E ~1.430; VCBS: lãi tài chính 2027 −5–6%'),
            dict(bien='P/E', xau='9,5', co_so='11,5', tot='13,5', can_cu='Gordon: chia 80%, chi phí vốn 12%/11,5%/10,5%, tăng trưởng dài hạn 3,5–4,5%'),
        ],
        cau_noi=dict(dau=['2026E', round(E['lnm'])], cuoi=['2027E', round(B['lnm'])], buoc=cau),
        do_nhay=[dict(bien='P/E ±1 lần', gt=M.dn['pe']), dict(bien='Chi phí vốn ±1 điểm %', gt=M.dn['lai_suat']),
                 dict(bien='Biên gộp 2027 ±1 điểm %', gt=M.dn['bien']), dict(bien='DT nội địa 2027 ±5%', gt=M.dn['tn'])],
        theo_doi_quy=[dict(ky='Q3/2026', cung_ky=2527, xau=None, co_so=None, tot=None, thuc_te=2964, ghi='trước khi có mô hình'),
                      dict(ky='Q4/2026', cung_ky=2840, xau=2750, co_so=2950, tot=3150, thuc_te=None),
                      dict(ky='Cả năm 2026', cung_ky=9410, xau=11310, co_so=11510, tot=11710, thuc_te=None)],
        van_hanh=[
            dict(loai='cot', tieu_de='Doanh thu theo thị trường, 9 tháng (tỷ)', nhan=['9T/2025', '9T/2026'],
                 chuoi=[dict(ten='Trong nước', gt=[round(41313 / 1.111), 41313]), dict(ten='Nước ngoài', gt=[round(12148 / 1.279), 12148])],
                 nguon='Vinamilk 30/10/2026 (9T/2025 suy từ % tăng)'),
            dict(loai='duong', tieu_de='Biên gộp theo quý (%)', nhan=M.Q, chuoi=[dict(ten='Biên gộp', gt=[round(g / d * 100, 1) for g, d in zip(M.LG, M.DT)])],
                 nguon='BCTC'),
            dict(loai='cot', tieu_de='LN cổ đông theo quý (tỷ)', nhan=M.Q, chuoi=[dict(ten='LN cổ đông', gt=M.LNM)], nguon='BCTC'),
        ],
        pe_lich_su=dict(diem=PE_LS, p10=13.4, trung_vi=16.4, ghi='P/E 4 quý cuối mỗi tháng từ 4/2019 (2019–2022 dùng LN năm). NSI tính từ BCTC và vốn hóa.'),
        ke_hoach=[dict(ten='Doanh thu', dat=53461, ke_hoach=66477), dict(ten='LN sau thuế', dat=8605, ke_hoach=9828)],
        ke_hoach_ghi='9 tháng = 75% thời gian. Kế hoạch 2026 thận trọng: LN chỉ +4% so với 2025.',
        nguon=[
            dict(ten='Vinamilk KQKD Q3/2026 (TTTC)', url='https://thitruongtaichinhtiente.vn/vinamilk-tiep-tuc-tang-truong-doanh-thu-va-dat-nhieu-vinh-danh-trong-nuoc-lan-quoc-te-86898.html'),
            dict(ten='Báo Pháp Luật 31/10/2026', url='https://doanhnhan.baophapluat.vn/sua-viet-nam-vinamilk-lai-rong-quy-iii-tang-17-hoan-thanh-gan-88-ke-hoach-loi-nhuan-nam.html'),
            dict(ten='Báo Văn Hóa — doanh thu theo thị trường', url='https://baovanhoa.vn/vinamilk-dat-doanh-thu-18-465-ti-dong-quy-3-cung-cac-vinh-danh-trong-va-ngoai-nuoc.html'),
            dict(ten='Elibook 27/11 — tổng hợp 6 CTCK sau Q3', url='https://elibook.vn/?p=124626'),
            dict(ten='Elibook 06/12 — khối ngoại, nhà máy, sữa bột', url='https://elibook.vn/2026/12/06/vnm-khoi-ngoai-mua-9-10-phien-trong-luc-nha-may-800-trieu-lit-con-cho-sua/'),
            dict(ten='Nhà Đầu Tư — ĐHĐCĐ 2026, kế hoạch', url='https://nhadautu.vn/tang-truong-quy-i-khoi-sac-vinamilk-van-giu-ke-hoach-2026-than-trong-d104512.html'),
            dict(ten='Lãi suất bình quân NHNN 10/2026 (qua khoanguyeninvest.vn)', url='https://khoanguyeninvest.vn/#toan-canh'),
        ],
    ),
)

os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.makedirs('phan_tich/bao_cao', exist_ok=True)
json.dump(R, open('phan_tich/bao_cao/VNM.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ghi phan_tich/bao_cao/VNM.json', M.GT, {k: round(v, 3) for k, v in M.TL.items()})
