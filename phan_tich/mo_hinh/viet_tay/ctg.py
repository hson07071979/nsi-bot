# -*- coding: utf-8 -*-
"""CTG (VietinBank) — mô hình + báo cáo cho trang Phân tích (Claude viết 11/12/2026, đợt 1).
Chạy: python phan_tich/mo_hinh/ctg.py -> phan_tich/bao_cao/CTG.json
Phương pháp ngân hàng: P/B mục tiêu × giá trị sổ sách cuối 2027E; P/B neo vào ROE và chi phí vốn
(Gordon trên vốn chủ: P/B = (ROE − g) / (COE − g)), không neo vào trung vị lịch sử.
Khung: c Quyên (trên xuống → dưới lên → định giá theo kỳ vọng → kỹ thuật → rủi ro trước)
+ kỷ luật IES (điều kiện trên mỗi mũi tên, P/B thấp chỉ là bối cảnh, một phản biện cùng trục)
+ lớp port NSI (khâu 5, 4 điều kiện, bẫy đỉnh chu kỳ, điều kiện sai).
Số quá khứ: BCTC hợp nhất quý (kho facts V4, Vietcap). Đơn vị: tỷ đồng."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CP = 7767.1            # triệu cổ phiếu (sau cổ tức cổ phiếu 44,64%, vốn điều lệ 77.671 tỷ)
GIA = 29700            # đóng cửa 10/12/2026
NGAY_GIA = '2026-12-10'
VCSH = 207466          # vốn chủ cổ đông mẹ 30/9/2026
THUE_LN = 0.796        # LN cổ đông / LNTT, 9T/2026

# ---------- quá khứ: Q1/25 .. Q3/26 ----------
Q = ['Q1/25', 'Q2/25', 'Q3/25', 'Q4/25', 'Q1/26', 'Q2/26', 'Q3/26']
NII = [15475, 15843, 17176, 17960, 19385, 20730, 21816]
PHI = [1611, 1434, 1587, 1697, 1847, 2269, 2487]
TOI = [20453, 20917, 22500, 23425, 25102, 26385, 28654]
CP_HD = [5519, 5847, 6022, 9165, 6261, 6356, 7185]
DP = [8111, 2973, 5863, 351, 7701, 5300, 7780]
LNTT = [6823, 12097, 10614, 13909, 11139, 14729, 13689]
LNM = [5419, 9670, 8449, 11067, 8917, 11740, 10835]

def tong(x, a, b): return sum(x[a:b])
A25 = dict(nii=tong(NII, 0, 4), phi=tong(PHI, 0, 4), toi=tong(TOI, 0, 4), cp=tong(CP_HD, 0, 4), dp=tong(DP, 0, 4),
           lntt=tong(LNTT, 0, 4), lnm=tong(LNM, 0, 4))
A25['khac'] = A25['toi'] - A25['nii'] - A25['phi']

# 2026E = 9T thực tế + Q4E (Q4 mùa vụ: chi phí hoạt động cao; trích lập thấp vì 9T đã gần đủ kế hoạch — MAS: 96,4%)
Q4 = dict(nii=22300, phi=2500, toi=29300, cp=9500, dp=5000)
Q4['lntt'] = Q4['toi'] - Q4['cp'] - Q4['dp']; Q4['lnm'] = round(Q4['lntt'] * THUE_LN)
E26 = dict(nii=tong(NII, 4, 7) + Q4['nii'], phi=tong(PHI, 4, 7) + Q4['phi'], toi=tong(TOI, 4, 7) + Q4['toi'],
           cp=tong(CP_HD, 4, 7) + Q4['cp'], dp=tong(DP, 4, 7) + Q4['dp'], lntt=tong(LNTT, 4, 7) + Q4['lntt'],
           lnm=tong(LNM, 4, 7) + Q4['lnm'])
E26['khac'] = E26['toi'] - E26['nii'] - E26['phi']
VCSH_26 = VCSH + Q4['lnm']          # CTG trả cổ tức bằng cổ phiếu nên LN giữ lại gần trọn

def nam(g_nii, g_phi, khac, g_cp, dp):
    nii = E26['nii'] * (1 + g_nii); phi = E26['phi'] * (1 + g_phi); toi = nii + phi + khac
    cp = E26['cp'] * (1 + g_cp); ppop = toi - cp; lntt = ppop - dp; lnm = lntt * THUE_LN
    v_cuoi = VCSH_26 + lnm
    return dict(nii=nii, phi=phi, khac=khac, toi=toi, cp=cp, ppop=ppop, dp=dp, lntt=lntt, lnm=lnm,
                cir=cp / toi, v_cuoi=v_cuoi, roe=lnm / ((VCSH_26 + v_cuoi) / 2), bvps=v_cuoi / CP * 1000)

KB = {   # 2027E: thu nhập lãi · phí · thu nhập khác · chi phí hoạt động · trích lập
    'xau': nam(0.05, 0.05, 13000, 0.09, 34000),
    'co_so': nam(0.09, 0.12, 15500, 0.08, 27000),
    'tot': nam(0.12, 0.15, 17500, 0.07, 23000),
}
PB = {'xau': 0.95, 'co_so': 1.20, 'tot': 1.45}
GT = {k: round(KB[k]['bvps'] * PB[k] / 100) * 100 for k in KB}
TL = {k: GT[k] / GIA - 1 for k in KB}
b = KB['co_so']
PE_NGAM = GT['co_so'] * CP / 1000 / b['lnm']          # P/E ngầm của giá trị cơ sở (~6,8 lần)
ln_d = lambda ty: round(ty * THUE_LN * PE_NGAM / CP * 1000)   # đ/cp cho mỗi `ty` tỷ LNTT thay đổi bền vững
dn = dict(pb=round(b['bvps'] * 0.1),                     # ±0,1 lần P/B
          dp=ln_d(5000),                                 # ±5.000 tỷ trích lập (≈ ±0,25 điểm % chi phí tín dụng)
          nim=ln_d(E26['nii'] * 0.034),                  # ±0,1 điểm % NIM ≈ ±3,4% thu nhập lãi
          coe=round(b['bvps'] * 0.13),                   # ±1 điểm % chi phí vốn ≈ ±0,13 lần P/B (Gordon, ROE 19%, g 8%)
          td=ln_d(E26['nii'] * 0.03), thu_hoi=ln_d(2000))

f0 = lambda x: f'{int(round(x)):,}'.replace(',', '.')
f1 = lambda x, n=1: f'{x:,.{n}f}'.replace(',', '#').replace('.', ',').replace('#', '.')
pc = lambda x, n=1: (('+' if x >= 0 else '−') + f'{abs(x) * 100:.{n}f}'.replace('.', ',') + '%')
ngh = lambda x: f'{x / 1000:,.1f}'.replace('.', ',')
R5 = lambda d: {k: round(d[k]) for k in ('nii', 'phi', 'khac', 'toi', 'cp', 'dp', 'lntt', 'lnm')}

LN_TTM = 42559
PB_LS = json.load(open(os.path.join(HERE, 'ctg_pb.json'))) if os.path.exists(os.path.join(HERE, 'ctg_pb.json')) else []

# cầu nối LN cổ đông 2026E -> 2027E (sau thuế)
cau = [['Thu nhập lãi thuần', round((b['nii'] - E26['nii']) * THUE_LN)],
       ['Phí dịch vụ', round((b['phi'] - E26['phi']) * THUE_LN)],
       ['Thu nhập khác (thu hồi nợ, ngoại hối…)', round((b['khac'] - E26['khac']) * THUE_LN)],
       ['Chi phí hoạt động', round(-(b['cp'] - E26['cp']) * THUE_LN)],
       ['Chi phí dự phòng', round(-(b['dp'] - E26['dp']) * THUE_LN)]]
cau.append(['Làm tròn', round(b['lnm'] - E26['lnm'] - sum(x[1] for x in cau))])
if abs(cau[-1][1]) < 50: cau[-2][1] += cau[-1][1]; cau.pop()

R = dict(
    ma='CTG', ten='Ngân hàng TMCP Công Thương Việt Nam (VietinBank)', nganh='Ngân hàng', san='HOSE',
    cap_nhat='2026-12-11', ky_so_lieu='BCTC Q3/2026', lam_lai='Sau BCTC Q4/2026 (khoảng cuối 1/2027)',
    nguoi_viet='Claude (Opus 5.5) · khung NSI', ban='chinh_thuc',
    gia_tham_chieu=GIA, ngay_gia=NGAY_GIA,
    dinh_gia=dict(
        phuong_phap='P/B × giá trị sổ sách cuối 2027E · P/B neo vào ROE và chi phí vốn',
        xau=dict(gia=GT['xau'], eps=round(KB['xau']['bvps']), pe=PB['xau']),
        co_so=dict(gia=GT['co_so'], eps=round(b['bvps']), pe=PB['co_so']),
        tot=dict(gia=GT['tot'], eps=round(KB['tot']['bvps']), pe=PB['tot']),
        ctck=dict(thap=38800, cao=50200, so=7, ghi='ACBS, MBS, Vietcap, HSC, VDSC, MAS, SSI — 8–11/2026 (tham khảo)'),
    ),
    tieu_de='ROE cao nhất nhóm quốc doanh, P/B gần đáy 2022 — thị trường đang định giá một chu kỳ nợ xấu chưa xảy ra',
    tom_tat=(f'LN cổ đông 9 tháng 31.492 tỷ (+34%), ROE 4 quý 22,6% — cao nhất trong 4 ngân hàng quốc doanh. P/B {f1(GIA * CP / 1e3 / VCSH, 2)} lần, '
             f'gần đáy 2022 (1,08), trong khi cả ngành giảm 35–40% từ đỉnh vì lãi suất huy động tăng. Cơ sở: LN 2027 {f0(b["lnm"])} tỷ '
             f'({pc(b["lnm"] / E26["lnm"] - 1)}), P/B {f1(PB["co_so"], 2)} lần → {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). '
             'Điều kiện: nợ nhóm 2 không chuyển thành nợ xấu và NIM không giảm quá 0,15 điểm.'),
    luan_diem=[
        dict(so=f1(GIA * CP / 1e3 / VCSH, 2), nhan='P/B hiện tại (lần)', tieu_de='Rẻ vì lãi suất và chu kỳ nợ xấu, không vì CTG kém đi',
             noi_dung=('P/B của CTG từ 2022 có trung vị 1,34 lần, mức thấp 10% là 1,13 lần; nay 1,11 lần. Cả nhóm ngân hàng cùng rơi: VCB, BID, MBB, TCB giảm 35–40% '
                       'từ đỉnh. Cơ chế: lãi tiết kiệm 6–12 tháng lên 8,3% (NHNN 10/2026) làm chi phí vốn của ngân hàng tăng, và lần gần nhất lãi suất tăng mạnh (2022–23) '
                       'nợ xấu toàn ngành tăng theo sau 2–3 quý. P/B thấp là bối cảnh; câu hỏi đúng là ROE 2027 giữ được bao nhiêu khi nợ xấu tăng.'),
             nguon='NSI tính từ BCTC + vốn hóa · lãi suất NHNN 10/2026'),
        dict(so='+29%', nhan='LNTT Q3/2026', tieu_de='Lợi nhuận đến từ lõi: thu nhập lãi +27%, không phải từ cắt dự phòng',
             noi_dung=('Q3: thu nhập lãi thuần 21.816 tỷ (+27%), phí 2.487 tỷ (+57%), chi phí hoạt động 7.185 tỷ (CIR 25%). Trích lập 7.780 tỷ (+33%) vẫn cao — '
                       'CTG dùng lợi nhuận để nâng tỷ lệ bao phủ nợ xấu từ 134% lên 160%. NIM quý ~3,06%, cao nhất 10 quý (ACBS). '
                       'Điều kiện để mũi tên "thu nhập lãi tăng → lợi nhuận tăng" còn đúng năm 2027: tín dụng tăng ≥ 12% trong khi LDR đã ~83%, sát trần 85%.'),
             nguon='BCTC Q3/2026 · ACBS, MAS qua elibook 06/11'),
        dict(so='+17,9%', nhan='nợ nhóm 2 trong Q3', tieu_de='Điểm yếu: nợ nhóm 2 tăng nhanh hơn nợ xấu — phải theo dõi quý tới',
             noi_dung=('Nợ nhóm 2 lên 23.063 tỷ (1,08% dư nợ, +17,9% so với quý 2); nợ xấu 25.781 tỷ (+2,8%). Bộ đệm 160% bao phủ đủ hấp thụ khoảng 15.000 tỷ '
                       'nợ nhóm 2 chuyển xấu mà không phải trích thêm. Phản biện cùng trục: nếu lãi suất tiếp tục lên, nợ nhóm 2 chuyển xấu nhanh hơn và bộ đệm chỉ '
                       'mua thời gian. Kịch bản xấu đặt trích lập 2027 34.000 tỷ (+32% so với 2026E).'),
             nguon='elibook 06/11 (tổng hợp 7 CTCK)'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'P/B {f1(PB["co_so"], 2)} trên sổ sách cuối 2027: {pc(TL["co_so"])}',
             noi_dung=(f'Sổ sách/cp cuối 2027E {f0(b["bvps"])} đ (CTG chia cổ tức bằng cổ phiếu nên giữ lại gần hết lợi nhuận). ROE 2027E {f1(b["roe"] * 100)}%. '
                       f'P/B {f1(PB["co_so"], 2)} tương ứng chi phí vốn ~17% — cao hơn nhiều mức 13–14% thường dùng, để trừ hao lãi suất cao. '
                       f'Xấu {ngh(GT["xau"])} (trích lập 34.000 tỷ, P/B 0,95 — dưới đáy 2022); tốt {ngh(GT["tot"])} (P/B 1,45 — về trung vị). '
                       'Bảy CTCK cho 38,8–50,2 nghìn.'),
             nguon='mô hình · CTCK qua elibook'),
    ],
    thong_tin=dict(cp_luu_hanh_trieu=CP, lnst_ttm_ty=LN_TTM, von_csh_ty=VCSH, so_huu_nn='room còn ~5,6%',
                   ghi='Vốn chủ cổ đông mẹ 30/9/2026. Cổ tức trả bằng cổ phiếu; kế hoạch chia thêm ~16.200 tỷ để vốn điều lệ vượt 100.000 tỷ.'),
    du_phong=dict(cot=['2025A', '2026E', '2027E'], dong=[
        dict(ten='Tổng thu nhập HĐ (tỷ)', gt=[A25['toi'], E26['toi'], round(b['toi'])]),
        dict(ten='Chi phí dự phòng (tỷ)', gt=[A25['dp'], E26['dp'], b['dp']]),
        dict(ten='LN cổ đông (tỷ)', gt=[A25['lnm'], E26['lnm'], round(b['lnm'])], dam=True),
        dict(ten='Tăng trưởng', gt=[None, round((E26['lnm'] / A25['lnm'] - 1) * 100, 1), round((b['lnm'] / E26['lnm'] - 1) * 100, 1)], dv='pct'),
        dict(ten='ROE (%)', gt=[None, 22.6, round(b['roe'] * 100, 1)], dv='%'),
        dict(ten='Sổ sách/cp cuối kỳ (đ)', gt=[None, round(VCSH_26 / CP * 1000), round(b['bvps'])]),
        dict(ten='P/B tại giá hiện tại', gt=[None, None, None], dv='x', may_tinh=True, goc='Sổ sách'),
    ], ghi='2026E = 9 tháng BCTC + Q4 ước tính. ROE 2026E = 4 quý tới Q3/2026. Số cổ phiếu 7.767 triệu (sau cổ tức cổ phiếu).'),
    so_nganh=dict(chi_so='P/B', tieu_chi='P/B tại 10/12/2026 (vốn chủ 30/9) · ROE 4 quý trong ghi chú', ma=[
        dict(ma='VCB', pe=1.60), dict(ma='MBB', pe=1.15), dict(ma='TCB', pe=1.13), dict(ma='BID', pe=1.12), dict(ma='ACB', pe=1.11), dict(ma='VPB', pe=1.00)],
        ghi='ROE: CTG 22,6% · MBB 21,9% · BID 18,7% · VCB 17,5% · VPB 17,3% · ACB 16,5% · TCB 15,2%. CTG có ROE cao nhất nhưng P/B ngang nhóm — thị trường chưa trả thêm cho ROE.'),
    ln_theo_phan=dict(tieu_de='Tổng thu nhập hoạt động theo nguồn (tỷ đồng)', nhom=['Thu nhập lãi thuần', 'Phí dịch vụ', 'Khác'],
                      cot=['2025A', '2026E', '2027E'],
                      gt=[[A25['nii'], E26['nii'], round(b['nii'])], [A25['phi'], E26['phi'], round(b['phi'])], [A25['khac'], E26['khac'], round(b['khac'])]],
                      ghi='"Khác" gồm ngoại hối, chứng khoán, thu hồi nợ đã xử lý. 2027E kịch bản cơ sở.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: nợ nhóm 2 có chuyển xấu không',
             noi_dung=f'Mô hình cần LN cổ đông Q4 khoảng {f0(Q4["lnm"])} tỷ (cùng kỳ 11.067). Con số quan trọng hơn lợi nhuận là nợ nhóm 2 (23.063 tỷ) và tỷ lệ bao phủ (160%).',
             tac_dong=f'±{ngh(dn["dp"])} nghìn đ/cp', tac_dong_ghi='mỗi 5.000 tỷ trích lập 2027', theo_doi='nợ nhóm 2, bao phủ'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=3, tieu_de='Lãi suất huy động tiếp tục tăng',
             noi_dung='Lãi tiết kiệm 6–12 tháng 8,3%, tăng đều từ giữa 2025. Tác động hai lần: NIM bị ép (ACBS dự báo NIM 2027 2,90% từ 2,98%) và người vay yếu trả nợ khó hơn. Phản biện cùng trục: CTG có CASA 22,7% và nguồn vốn quốc doanh rẻ hơn nhóm tư nhân.',
             tac_dong=f'∓{ngh(dn["nim"])} nghìn đ/cp', tac_dong_ghi='mỗi 0,1 điểm % NIM', theo_doi='lãi tiết kiệm 6–12T, NIM quý'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='LDR ~83%, sát trần 85%',
             noi_dung='Tín dụng 9T chỉ +7,5% so với hệ thống +11,6% vì LDR gần trần. Muốn tăng 13–15% năm 2027 phải huy động nhanh hơn — tức trả lãi cao hơn.',
             tac_dong='—', tac_dong_ghi='giới hạn tăng trưởng tín dụng', theo_doi='tín dụng, huy động quý'),
        dict(thoi_diem='Đầu 2027', loai='catalyst', tieu_de='Hạn mức tín dụng 2027 của NHNN',
             noi_dung='CTCK giả định tín dụng CTG 2027 +15% (ACBS). Hạn mức thấp hơn 12% làm thu nhập lãi tăng chậm hơn kịch bản cơ sở.',
             tac_dong=f'±{ngh(dn["td"])} nghìn đ/cp', tac_dong_ghi='mỗi 3 điểm % tín dụng', theo_doi='thông báo NHNN'),
        dict(thoi_diem='2027', loai='hai_chieu', tieu_de='Chia cổ tức cổ phiếu ~16.200 tỷ, vốn điều lệ vượt 100.000 tỷ',
             noi_dung='Không đổi giá trị (P/B và sổ sách/cp cùng điều chỉnh) nhưng nâng hệ số an toàn vốn để tăng tín dụng. Giá mục tiêu CTCK sẽ điều chỉnh theo — đừng nhầm là bị hạ.',
             tac_dong='—', tac_dong_ghi='trung tính giá trị', theo_doi='ngày GDKHQ'),
        dict(thoi_diem='Liên tục', loai='catalyst', tieu_de='Thu hồi nợ đã xử lý: mục tiêu 10.000 tỷ',
             noi_dung='Thu hồi nợ ngoại bảng đi thẳng vào thu nhập khác. HSC xem đây là nguồn lợi nhuận bổ sung; mô hình cơ sở chỉ tính 15.500 tỷ thu nhập khác (2026E ~16.100).',
             tac_dong=f'+{ngh(dn["thu_hoi"])} nghìn đ/cp', tac_dong_ghi='mỗi 2.000 tỷ thu hồi thêm', theo_doi='thu nhập khác quý'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=1, tieu_de='Khối ngoại bán ròng, room còn ~5,6%',
             noi_dung='Khối ngoại bán ròng ~3.080 tỷ trong 12 tháng. Room hẹp nên quỹ ngoại khó mua thêm dù định giá rẻ — hạn chế dòng tiền, không đổi giá trị.',
             tac_dong='—', tac_dong_ghi='dòng tiền', theo_doi='khối ngoại ròng'),
    ],
    lop_nsi=dict(
        khau5=dict(
            ky_vong_ngam=f'Ở 29,7 nghìn, P/B 1,11 và P/E 5,4 lần với ROE 22,6%: giá này chỉ hợp lý nếu chi phí vốn ~18% hoặc ROE sắp rơi về ~15%.',
            nguoi_ban='Khối ngoại bán ròng ~3.080 tỷ/12 tháng; dòng tiền rút khỏi cả nhóm ngân hàng khi lãi suất huy động tăng.',
            tin_xau_ke_tiep='BCTC Q4/2026 (cuối 1/2027): nợ nhóm 2 và nợ xấu của quý đầu tiên sau đợt tăng lãi suất mạnh nhất.',
            phep_thu='Nếu nợ xấu Q4 tăng mà giá không thủng đáy 28,4 nghìn trên khối lượng lớn → tin xấu đã vào giá.',
            ket_luan='Giá đã phản ánh một kịch bản ROE giảm mạnh. Phần chưa biết là tốc độ nợ nhóm 2 chuyển xấu — chưa có quý nào xác nhận.'),
        bon_dk=[
            dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan', gt='LN trước dự phòng +43% (Q3) là thật; CFO ngân hàng không dùng được làm phép thử.'),
            dict(dk='Tăng trưởng không chậm lại', kq='mot_phan', gt='2026E +25%; 2027E cơ sở +9% — chậm lại nhưng vẫn dương.'),
            dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Lãi suất toàn hệ thống; cả nhóm ngân hàng giảm 35–40%.'),
            dict(dk='Giá đã ổn định', kq='truot', gt='Vẫn tạo đáy mới trong 52 tuần (28,4 nghìn); chưa có nền.'),
        ],
        bay_dinh='Q4/2025 trích lập chỉ 351 tỷ làm lợi nhuận 2025 đẹp hơn thực. Năm 2026 trích lập ~25.800 tỷ (+49%) để nâng bao phủ — tức lợi nhuận 2026 đã "sạch" hơn. Bẫy thật là NIM 3,06% Q3 ở đỉnh 10 quý: mô hình cơ sở cho NIM giảm.',
        sai_khi=['Nợ nhóm 2 + nợ xấu vượt 2,8% dư nợ.', 'Tỷ lệ bao phủ nợ xấu dưới 120%.',
                 'NIM quý dưới 2,7%.', 'Tín dụng 2027 tăng dưới 10%.'],
    ),
    trang2=dict(
        du_phong_mang=dict(cot=['2025A', '2026E', '2027E'], nhom=[
            dict(ten='Thu nhập', dong=[
                dict(ten='Thu nhập lãi thuần (tỷ)', gt=[A25['nii'], E26['nii'], round(b['nii'])], tang=True),
                dict(ten='Phí dịch vụ (tỷ)', gt=[A25['phi'], E26['phi'], round(b['phi'])], tang=True),
                dict(ten='Thu nhập khác (tỷ)', gt=[A25['khac'], E26['khac'], round(b['khac'])]),
                dict(ten='Tổng thu nhập HĐ (tỷ)', gt=[A25['toi'], E26['toi'], round(b['toi'])], tang=True, dam=True)]),
            dict(ten='Chi phí', dong=[
                dict(ten='Chi phí hoạt động (tỷ)', gt=[A25['cp'], E26['cp'], round(b['cp'])]),
                dict(ten='CIR (%)', gt=[round(A25['cp'] / A25['toi'] * 100, 1), round(E26['cp'] / E26['toi'] * 100, 1), round(b['cir'] * 100, 1)]),
                dict(ten='Chi phí dự phòng (tỷ)', gt=[A25['dp'], E26['dp'], b['dp']])]),
            dict(ten='Lợi nhuận', dong=[
                dict(ten='LNTT (tỷ)', gt=[A25['lntt'], E26['lntt'], round(b['lntt'])], tang=True),
                dict(ten='LN cổ đông (tỷ)', gt=[A25['lnm'], E26['lnm'], round(b['lnm'])], tang=True, dam=True)]),
        ], ghi=f'Q4/2026E: thu nhập HĐ 29.300 tỷ, chi phí HĐ 9.500 (mùa vụ quý 4), trích lập 5.000 → LN cổ đông {f0(Q4["lnm"])} tỷ.'),
        dinh_gia_phan=dict(cot=['Xấu', 'Cơ sở', 'Tốt'], dong=[
            dict(ten='LN cổ đông 2027E (tỷ)', gt=[round(KB[k]['lnm']) for k in ('xau', 'co_so', 'tot')]),
            dict(ten='ROE 2027E (%)', gt=[round(KB[k]['roe'] * 100, 1) for k in ('xau', 'co_so', 'tot')]),
            dict(ten='Sổ sách/cp cuối 2027E (đ)', gt=[round(KB[k]['bvps']) for k in ('xau', 'co_so', 'tot')]),
            dict(ten='P/B', gt=[PB[k] for k in ('xau', 'co_so', 'tot')]),
            dict(ten='Giá trị mỗi cổ phiếu (đ)', gt=[GT[k] for k in ('xau', 'co_so', 'tot')], dam=True)],
            ghi=f'Giá trị cơ sở tương đương P/E {f1(PE_NGAM)} lần LN 2027E — độ nhạy lợi nhuận tính theo hệ số này. Sổ sách/cp tính trên 7.767 triệu cổ phiếu hiện tại; đợt chia cổ phiếu 2027 làm giảm cả sổ sách/cp lẫn giá theo cùng tỷ lệ.'),
        gia_dinh=[
            dict(bien='Thu nhập lãi thuần 2027', xau='+5%', co_so='+9%', tot='+12%', can_cu='Tín dụng 10% / 13% / 15%; NIM 2,80% / 2,88% / 2,95% (2026E ~2,98%)'),
            dict(bien='Phí dịch vụ 2027', xau='+5%', co_so='+12%', tot='+15%', can_cu='9T/2026 +42% từ nền thấp; bảo hiểm, thanh toán'),
            dict(bien='Thu nhập khác', xau='13.000 tỷ', co_so='15.500 tỷ', tot='17.500 tỷ', can_cu='2026E ~16.100; thu hồi nợ mục tiêu 10.000 tỷ'),
            dict(bien='Chi phí hoạt động', xau='+9%', co_so='+8%', tot='+7%', can_cu='CIR 2026E ~27%'),
            dict(bien='Chi phí dự phòng', xau='34.000 tỷ', co_so='27.000 tỷ', tot='23.000 tỷ', can_cu='2025 17.300; 2026E ~25.800; nhóm 2 +17,9% trong Q3'),
            dict(bien='P/B', xau='0,95', co_so='1,20', tot='1,45', can_cu='Đáy 2022 1,08 · trung vị 1,34 · Gordon: chi phí vốn ~17% với ROE 19–20%'),
        ],
        cau_noi=dict(dau=['2026E', E26['lnm']], cuoi=['2027E', round(b['lnm'])], buoc=cau),
        do_nhay=[dict(bien='P/B ±0,1 lần', gt=dn['pb']), dict(bien='Chi phí vốn ±1 điểm %', gt=dn['coe']),
                 dict(bien='NIM ±0,1 điểm %', gt=dn['nim']), dict(bien='Trích lập ±5.000 tỷ', gt=dn['dp'])],
        theo_doi_quy=[dict(ky='Q3/2026', cung_ky=8449, xau=None, co_so=None, tot=None, thuc_te=10835, ghi='trước khi có mô hình'),
                      dict(ky='Q4/2026', cung_ky=11067, xau=10100, co_so=Q4['lnm'], tot=12900, thuc_te=None),
                      dict(ky='Cả năm 2026', cung_ky=A25['lnm'], xau=31492 + 10100, co_so=E26['lnm'], tot=31492 + 12900, thuc_te=None)],
        van_hanh=[
            dict(loai='cot', tieu_de='Thu nhập lãi thuần và phí theo quý (tỷ)', nhan=Q,
                 chuoi=[dict(ten='Thu nhập lãi thuần', gt=NII), dict(ten='Phí dịch vụ', gt=PHI)], nguon='BCTC'),
            dict(loai='cot', tieu_de='Chi phí dự phòng theo quý (tỷ)', nhan=Q, chuoi=[dict(ten='Dự phòng', gt=DP)],
                 nguon='BCTC — Q4/2025 trích lập thấp bất thường'),
            dict(loai='cot', tieu_de='LN cổ đông theo quý (tỷ)', nhan=Q, chuoi=[dict(ten='LN cổ đông', gt=LNM)], nguon='BCTC'),
        ],
        pe_lich_su=dict(ten='P/B', diem=PB_LS, p10=1.13, trung_vi=1.34,
                        ghi='P/B cuối mỗi tháng từ 2/2022, vốn chủ quý gần nhất đã công bố. NSI tính từ BCTC và vốn hóa.'),
        nguon=[
            dict(ten='Elibook 06/11 — tổng hợp 7 CTCK về CTG sau Q3', url='https://elibook.vn/?p=124398'),
            dict(ten='BCTC hợp nhất CTG Q3/2026 (qua Vietcap)', url='https://www.vietinbank.vn/vn/nha-dau-tu/'),
            dict(ten='Lãi suất bình quân NHNN 10/2026 (qua khoanguyeninvest.vn)', url='https://khoanguyeninvest.vn/#toan-canh'),
        ],
    ),
)

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(HERE)))
    os.makedirs('phan_tich/bao_cao', exist_ok=True)
    json.dump(R, open('phan_tich/bao_cao/CTG.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('E26', R5(E26), 'Q4', Q4['lnm'])
    for k in KB: print(k, R5(KB[k]), 'roe', round(KB[k]['roe'], 4), 'bvps', round(KB[k]['bvps']), 'gt', GT[k], round(TL[k], 3))
    print('dn', dn, 'cau', cau)
