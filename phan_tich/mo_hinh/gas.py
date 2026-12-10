# -*- coding: utf-8 -*-
"""GAS (PV GAS) — mô hình + báo cáo cho trang Phân tích (Claude viết 11/12/2026, đợt 1).
Chạy: python phan_tich/mo_hinh/gas.py -> phan_tich/bao_cao/GAS.json
Phương pháp: P/E × LN cổ đông 2027E đã bỏ hoàn nhập dự phòng; P/E neo vào lãi suất (Gordon), không neo vào lịch sử.
Khung: c Quyên + kỷ luật IES + lớp port NSI (khâu 5, 4 điều kiện, bẫy đỉnh chu kỳ, điều kiện sai).
Số quá khứ: BCTC hợp nhất quý (kho facts V4, Vietcap). Đơn vị: tỷ đồng."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CP = 2412.9            # triệu cổ phiếu
GIA = 71400            # đóng cửa 10/12/2026
NGAY_GIA = '2026-12-10'
VCSH = 74618           # vốn chủ cổ đông mẹ 30/9/2026
TL_LN = 0.788          # LN cổ đông / LNTT, 9T/2026

Q = ['Q1/25', 'Q2/25', 'Q3/25', 'Q4/25', 'Q1/26', 'Q2/26', 'Q3/26']
DT = [25675, 30080, 35690, 43683, 38020, 43249, 39708]
LG = [4090, 4954, 4102, 3905, 4508, 7793, 6219]
BH = [600, 570, 690, 743, 624, 630, 521]
QL = [318, -1283, 526, 1763, 397, -18, 354]       # âm = hoàn nhập dự phòng nợ khó đòi
LNTT = [3429, 5982, 3206, 1743, 3755, 7453, 5773]
LNM = [2757, 4748, 2549, 1361, 2945, 5860, 4576]

def tong(x, a, b): return sum(x[a:b])
A25 = dict(dt=tong(DT, 0, 4), lg=tong(LG, 0, 4), bh=tong(BH, 0, 4), ql=tong(QL, 0, 4), lntt=tong(LNTT, 0, 4), lnm=tong(LNM, 0, 4))
A25['khac'] = A25['lntt'] - (A25['lg'] - A25['bh'] - A25['ql'])
HN25 = round(1630 * 0.79)      # hoàn nhập 2025 sau thuế (BVSC: >1.630 tỷ)
HN26 = round(2300 * 0.79)      # hoàn nhập Q2+Q3/2026 sau thuế (~2.300 tỷ, 24hmoney)

# 2026E = 9T + Q4E (Q4 thường trích lập cuối năm như Q4/2025; biên gộp thận trọng dù Brent quý 4 ~100)
Q4 = dict(dt=42000, bien=0.13, bh=600, ql=1500, khac=350)
Q4['lg'] = Q4['dt'] * Q4['bien']; Q4['lntt'] = Q4['lg'] - Q4['bh'] - Q4['ql'] + Q4['khac']; Q4['lnm'] = round(Q4['lntt'] * TL_LN)
E26 = dict(dt=tong(DT, 4, 7) + Q4['dt'], lg=tong(LG, 4, 7) + Q4['lg'], bh=tong(BH, 4, 7) + Q4['bh'], ql=tong(QL, 4, 7) + Q4['ql'],
           lntt=tong(LNTT, 4, 7) + Q4['lntt'], lnm=tong(LNM, 4, 7) + Q4['lnm'])
E26['bien'] = E26['lg'] / E26['dt']; E26['khac'] = E26['lntt'] - (E26['lg'] - E26['bh'] - E26['ql'])

def nam(dt, bien, bh, ql, khac):
    lg = dt * bien; lntt = lg - bh - ql + khac
    return dict(dt=dt, bien=bien, lg=lg, bh=bh, ql=ql, khac=khac, lntt=lntt, lnm=lntt * TL_LN)

KB = {   # 2027E: doanh thu · biên gộp · bán hàng · quản lý (không hoàn nhập) · tài chính+khác
    'xau': nam(155000, 0.123, 2400, 3300, 1100),
    'co_so': nam(168000, 0.135, 2500, 2800, 1300),
    'tot': nam(178000, 0.146, 2600, 2600, 1500),
}
PE = {'xau': 10.0, 'co_so': 12.0, 'tot': 14.0}
EPS = {k: KB[k]['lnm'] / CP * 1000 for k in KB}
GT = {k: round(EPS[k] * PE[k] / 100) * 100 for k in KB}
TL = {k: GT[k] / GIA - 1 for k in KB}
b = KB['co_so']
dn = dict(pe=round(EPS['co_so']),
          bien=round(b['dt'] * 0.01 * TL_LN / CP * 1000 * PE['co_so']),
          dt=round(b['dt'] * 0.05 * b['bien'] * TL_LN / CP * 1000 * PE['co_so']),
          coe=round(EPS['co_so'] * PE['co_so'] / 0.065 * 0.01))     # Gordon: dP/E = P/E/(COE−g) mỗi 1 điểm %

f0 = lambda x: f'{int(round(x)):,}'.replace(',', '.')
f1 = lambda x, n=1: f'{x:,.{n}f}'.replace(',', '#').replace('.', ',').replace('#', '.')
pc = lambda x, n=1: (('+' if x >= 0 else '−') + f'{abs(x) * 100:.{n}f}'.replace('.', ',') + '%')
ngh = lambda x: f'{x / 1000:,.1f}'.replace('.', ',')

LN_TTM = 14742
LOI26 = E26['lnm'] - HN26
LOI25 = A25['lnm'] - HN25
PE_LS = json.load(open(os.path.join(HERE, 'gas_pe.json'))) if os.path.exists(os.path.join(HERE, 'gas_pe.json')) else []

cau = [['Hoàn nhập dự phòng 2026 không lặp lại', -HN26],
       ['Doanh thu (giữ biên 2026E)', round((b['dt'] - E26['dt']) * E26['bien'] * TL_LN)],
       ['Biên gộp về mức thường (giá dầu hạ)', round(b['dt'] * (b['bien'] - E26['bien']) * TL_LN)],
       ['Bán hàng, quản lý (so với 2026 trước hoàn nhập)', round(-((b['bh'] + b['ql']) - (E26['bh'] + E26['ql']) - HN26 / TL_LN) * TL_LN)],
       ['Tài chính, khác', round((b['khac'] - E26['khac']) * TL_LN)]]
cau.append(['Làm tròn', round(b['lnm'] - E26['lnm'] - sum(x[1] for x in cau))])
if abs(cau[-1][1]) < 50: cau[-2][1] += cau[-1][1]; cau.pop()

R = dict(
    ma='GAS', ten='Tổng Công ty Khí Việt Nam (PV GAS)', nganh='Dầu khí', san='HOSE',
    cap_nhat='2026-12-11', ky_so_lieu='BCTC Q3/2026', lam_lai='Sau BCTC Q4/2026 (khoảng cuối 1/2027)',
    nguoi_viet='Claude (Opus 5.5) · khung NSI', ban='chinh_thuc',
    gia_tham_chieu=GIA, ngay_gia=NGAY_GIA,
    dinh_gia=dict(
        phuong_phap='P/E × LN cổ đông 2027E (đã bỏ hoàn nhập) · P/E neo vào lãi suất',
        xau=dict(gia=GT['xau'], eps=round(EPS['xau']), pe=PE['xau']),
        co_so=dict(gia=GT['co_so'], eps=round(EPS['co_so']), pe=PE['co_so']),
        tot=dict(gia=GT['tot'], eps=round(EPS['tot']), pe=PE['tot']),
        ctck=dict(thap=84900, cao=120000, so=4, ghi='BVSC, VNDirect, Vietcap, HSC — 7–11/2026 (tham khảo)'),
    ),
    tieu_de='Lợi nhuận 2026 là đỉnh của giá dầu và hoàn nhập — giá đã giảm 45%, nhưng 2027 vẫn đi xuống trước khi Lô B về',
    tom_tat=(f'LN cổ đông 9 tháng 13.381 tỷ (+32%), nhưng ~{f0(HN26)} tỷ là hoàn nhập dự phòng và biên gộp 15,3% nhờ giá dầu cao. '
             f'Bỏ hai phần đó, LN 2027 cơ sở {f0(b["lnm"])} tỷ ({pc(b["lnm"] / E26["lnm"] - 1)} so với 2026E, {pc(b["lnm"] / LOI26 - 1)} so với lõi). '
             f'P/E 12 lần cho {ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). Giá trị dài hạn nằm ở Lô B – Ô Môn (khí đầu tiên Q3/2027) '
             'nhưng sản lượng thật đến từ 2028.'),
    luan_diem=[
        dict(so='−45%', nhan='từ đỉnh 131,5 nghìn (3/2026)', tieu_de='Giá đã xả phần "ăn giá dầu" — câu hỏi là còn xả nữa không',
             noi_dung=('GAS lên đỉnh khi Brent tăng vọt đầu 2026 rồi mất 45%. P/E 4 quý từ 24,7 lần (1/2026) về 11,7 lần — thấp nhất từ 2022, dưới mức thấp 10% '
                       '(12,1). Nhưng P/E này tính trên lợi nhuận có hoàn nhập và giá dầu ~100: EIA dự báo Brent ~100 USD tới cuối 2026 rồi giảm dần về 77 USD '
                       'vào Q4/2027. P/E thấp là bối cảnh, không phải luận điểm.'),
             nguon='NSI tính từ BCTC + vốn hóa · EIA STEO 11/2026 qua vietstock'),
        dict(so=f0(HN26), nhan='tỷ hoàn nhập sau thuế trong 2026', tieu_de='Một phần tăng trưởng 2026 không lặp lại',
             noi_dung=('Q2 và Q3/2026 hoàn nhập ~2.300 tỷ dự phòng nợ khó đòi từ các công ty điện; riêng Q3 ~1.800 tỷ. LN lõi Q3 ~3.000 tỷ (+18%), '
                       f'không phải +80%. Năm 2025 cũng có ~1.630 tỷ hoàn nhập. LN lõi 2026E ~{f0(LOI26)} tỷ ({pc(LOI26 / LOI25 - 1)}) — vẫn tăng tốt nhờ sản lượng '
                       'khí và LNG +24%.'),
             nguon='24hmoney (VDSC) · BVSC qua elibook'),
        dict(so=f1(E26['bien'] * 100) + '%', nhan='biên gộp 2026E', tieu_de='Biên gộp đi theo giá dầu, có độ trễ 1–2 quý',
             noi_dung=(f'Biên gộp 2025 chỉ {f1(A25["lg"] / A25["dt"] * 100)}%, 2026E {f1(E26["bien"] * 100)}% (Q2 18,0%). LPG và condensate bán theo giá thế giới; '
                       'phí vận chuyển khí ổn định. TCBS dự báo biên 2027 về 12,9%, Elibook dự báo LN −11,6% nếu Brent 78. '
                       f'Mô hình cơ sở: biên {f1(b["bien"] * 100)}%, Brent bình quân ~85. Điều kiện để mũi tên "LNG + sản lượng tăng → lợi nhuận tăng" đúng: '
                       'tăng sản lượng phải bù được biên giảm — năm 2027 chưa đủ.'),
             nguon='BCTC · TCBS, Elibook 30/11'),
        dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)', tieu_de=f'Định giá theo lãi suất: {pc(TL["co_so"])} — chưa đủ biên an toàn',
             noi_dung=(f'EPS 2027E {f0(EPS["co_so"])} đ × P/E 12 = {ngh(GT["co_so"])} nghìn. P/E 12 tương ứng chia ~75% lợi nhuận, tăng dài hạn 5,5% (Lô B, LNG), '
                       f'chi phí vốn 12%. Xấu {ngh(GT["xau"])} (Brent ~70, biên 12,3%); tốt {ngh(GT["tot"])} (Brent ~95, El Niño). '
                       'Bốn CTCK cho 84,9–120 nghìn vì giả định giá dầu cao hơn và P/E 14–16 lần.'),
             nguon='mô hình · CTCK qua elibook'),
    ],
    thong_tin=dict(cp_luu_hanh_trieu=CP, lnst_ttm_ty=LN_TTM, von_csh_ty=VCSH, tien_rong_ty=46300,
                   ghi='PVN nắm 95,8%. Tiền ròng ước = 0,62 × vốn chủ (nợ ròng/vốn chủ −0,62, 30/9/2026). BVSC dự báo vay nợ tăng lên ~18% tổng tài sản năm 2027 cho Lô B.'),
    du_phong=dict(cot=['2025A', '2026E', '2027E'], dong=[
        dict(ten='Doanh thu (tỷ)', gt=[A25['dt'], round(E26['dt']), round(b['dt'])]),
        dict(ten='Biên gộp (%)', gt=[round(A25['lg'] / A25['dt'] * 100, 1), round(E26['bien'] * 100, 1), round(b['bien'] * 100, 1)], dv='%'),
        dict(ten='LN cổ đông (tỷ)', gt=[A25['lnm'], round(E26['lnm']), round(b['lnm'])], dam=True),
        dict(ten='LN lõi, bỏ hoàn nhập (tỷ)', gt=[LOI25, round(LOI26), round(b['lnm'])]),
        dict(ten='EPS (đ)', gt=[round(A25['lnm'] / CP * 1000), round(E26['lnm'] / CP * 1000), round(EPS['co_so'])]),
        dict(ten='P/E tại giá hiện tại', gt=[round(GIA / (A25['lnm'] / CP * 1000), 1), round(GIA / (E26['lnm'] / CP * 1000), 1), round(GIA / EPS['co_so'], 1)], dv='x', may_tinh=True),
    ], ghi='2026E = 9 tháng BCTC + Q4 ước tính. LN lõi trừ hoàn nhập dự phòng sau thuế (2025 ~1.630 tỷ, 2026 ~2.300 tỷ trước thuế).'),
    so_nganh=dict(tieu_chi='P/E 4 quý (NSI tính từ BCTC, giá 10/12/2026)', ma=[
        dict(ma='PVD', pe=17.4), dict(ma='PLX', pe=10.1), dict(ma='PVS', pe=8.0), dict(ma='POW', pe=5.6), dict(ma='BSR', pe=4.0)],
        ghi='Cùng chuỗi dầu khí nhưng mô hình khác hẳn: BSR lọc dầu đang ở đỉnh crack spread, POW có lợi nhuận 2026 bất thường. GAS có hạ tầng độc quyền nên được trả cao hơn — chỉ để định vị.'),
    ln_theo_phan=dict(tieu_de='LN cổ đông: lõi và hoàn nhập (tỷ đồng)', nhom=['LN lõi', 'Hoàn nhập dự phòng'],
                      cot=['2025A', '2026E', '2027E'],
                      gt=[[LOI25, round(LOI26), round(b['lnm'])], [HN25, HN26, 0]],
                      ghi='Hoàn nhập sau thuế, ước theo số CTCK công bố. 2027E không giả định hoàn nhập.'),
    catalyst=[
        dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026: biên gộp khi Brent ~100',
             noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(Q4["lnm"])} tỷ (cùng kỳ 1.361, quý trích lập cuối năm). Biên gộp Q4 trên 15% nghĩa là giả định 2027 đang quá thận trọng.',
             tac_dong=f'±{ngh(dn["bien"])} nghìn đ/cp', tac_dong_ghi='mỗi 1 điểm % biên gộp 2027', theo_doi='biên gộp Q4, chi phí QL'),
        dict(thoi_diem='Cả 2027', loai='rui_ro', muc=3, tieu_de='Brent giảm về 77 USD (EIA)',
             noi_dung='EIA dự báo Brent ~100 USD tháng 11–12/2026, giảm dần về 77 USD vào Q4/2027 khi tồn kho được bổ sung. Đây là biến lớn nhất với lợi nhuận 2027. Phản biện cùng trục: giá dầu thấp làm điện khí rẻ hơn, EVN huy động nhiều hơn → sản lượng khí tăng bù một phần.',
             tac_dong=f'∓{ngh(dn["bien"] * 1.5)} nghìn đ/cp', tac_dong_ghi='Brent −10 USD ≈ biên −1,5 điểm', theo_doi='Brent tuần'),
        dict(thoi_diem='Q3/2027', loai='catalyst', tieu_de='Lô B – Ô Môn: dòng khí đầu tiên',
             noi_dung='Đường ống đạt ~52% tiến độ; mục tiêu khí đầu tiên Q3/2027 (~5 tỷ m³/năm khi đủ công suất). Nhưng Ô Môn I chuyển sang khí 12/2027, Ô Môn IV vận hành 12/2028 — PVN gọi mốc 2027 là "thách thức". Sản lượng thật từ 2028, chưa tính vào 2027.',
             tac_dong='—', tac_dong_ghi='động lực lớn nhất từ 2028, chưa định lượng, chưa trong cơ sở', theo_doi='tiến độ đường ống, Ô Môn'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='LNG cho Nhơn Trạch 3 & 4: +57%',
             noi_dung='Nhu cầu LNG năm 2027 tăng mạnh nhờ hai nhà máy mới; kho Thị Vải chạy công suất cao hơn. GAS chuyển dần từ "ăn giá dầu" sang "thu phí hạ tầng".',
             tac_dong=f'±{ngh(dn["dt"])} nghìn đ/cp', tac_dong_ghi='mỗi 5% doanh thu 2027', theo_doi='sản lượng LNG quý'),
        dict(thoi_diem='1/3/2027', loai='catalyst', tieu_de='Luật Dầu khí 2026 có hiệu lực',
             noi_dung='VDSC đánh giá GAS hưởng lợi gián tiếp, trung hạn (cơ chế cho dự án khí thượng nguồn). PVD, PVS hưởng lợi trực tiếp hơn.',
             tac_dong='—', tac_dong_ghi='chưa định lượng', theo_doi='nghị định hướng dẫn'),
        dict(thoi_diem='Chưa rõ', loai='hai_chieu', tieu_de='PVN bán tối thiểu 5,76% vốn',
             noi_dung='Tăng tỷ lệ tự do chuyển nhượng (hiện ~4%), có thể nâng tỷ trọng trong các rổ chỉ số. Ngắn hạn là nguồn cung lớn: 5,76% ≈ 9.900 tỷ ở giá hiện tại.',
             tac_dong='—', tac_dong_ghi='dòng tiền, không đổi giá trị', theo_doi='thông báo PVN'),
        dict(thoi_diem='Liên tục', loai='rui_ro', muc=2, tieu_de='Phải thu EVN và khoản hoàn nhập đảo chiều',
             noi_dung='Hoàn nhập 2026 đến từ nợ khó đòi của các công ty điện. Nếu EVN chậm trả lại, GAS phải trích lập trở lại — Q4/2025 chi phí quản lý 1.763 tỷ là ví dụ.',
             tac_dong='−0,8 nghìn đ/cp', tac_dong_ghi='mỗi 200 tỷ trích lập thêm (sau thuế, P/E 12)', theo_doi='phải thu ngắn hạn'),
        dict(thoi_diem='2027', loai='catalyst', tieu_de='El Niño trở lại',
             noi_dung='Khô hạn làm thủy điện yếu, điện khí được huy động nhiều hơn. Một số chuyên gia dự báo LN 2027 +12% nhờ sản lượng khí, LPG và kho Thị Vải — đó là kịch bản tốt của mô hình.',
             tac_dong='—', tac_dong_ghi='nằm trong kịch bản tốt', theo_doi='huy động điện khí'),
    ],
    lop_nsi=dict(
        khau5=dict(
            ky_vong_ngam=f'Ở 71,4 nghìn, P/E {f1(GIA / EPS["co_so"])} lần LN 2027E cơ sở: thị trường đang trả cho lợi nhuận {pc(b["lnm"] / E26["lnm"] - 1, 0)} và chưa trả gì cho Lô B.',
            nguoi_ban='Nhà đầu tư mua theo giá dầu đầu 2026 đã thoát phần lớn (−45%). PVN là nguồn cung tiềm năng (≥5,76%).',
            tin_xau_ke_tiep='Brent giảm dần trong 2027 và KQKD các quý 2027 giảm so với cùng kỳ cao của 2026.',
            phep_thu='Nếu Brent về dưới 80 USD mà giá GAS không thủng đáy 61 nghìn → tin xấu đã vào giá.',
            ket_luan='Phần lớn tin xấu giá dầu đã vào giá; phần chưa vào là các quý 2027 so cùng kỳ cao — giá có thể đi ngang lâu.'),
        bon_dk=[
            dict(dk='LN lõi tăng thật, CFO xác nhận', kq='dat', gt='CFO 4 quý 12.562 tỷ / LN 14.742 = 0,85; FCF 8.088 tỷ.'),
            dict(dk='Tăng trưởng không chậm lại', kq='truot', gt=f'2027E cơ sở {pc(b["lnm"] / E26["lnm"] - 1, 0)} (lõi {pc(b["lnm"] / LOI26 - 1, 0)}); biên gộp đi xuống.'),
            dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq='dat', gt='Giá dầu thế giới — nhưng đi thẳng vào biên gộp.'),
            dict(dk='Giá đã ổn định', kq='mot_phan', gt='Bật +17% từ đáy 52 tuần 61,0 nghìn; chưa có nền dài.'),
        ],
        bay_dinh='Đúng bẫy đỉnh chu kỳ: LN 2026 = giá dầu cao + hoàn nhập. P/E 11,7 lần trông rẻ chỉ vì mẫu số đang ở đỉnh. Định giá dùng LN 2027 đã bỏ hoàn nhập và biên về mức thường.',
        sai_khi=['Biên gộp dưới 12% hai quý liên tiếp.', 'Sản lượng khí khô 2027 giảm so với 2026.',
                 'Lô B lùi khí đầu tiên sang sau 2028.', 'LN lõi một quý dưới 2.500 tỷ.'],
    ),
    trang2=dict(
        du_phong_mang=dict(cot=['2025A', '2026E', '2027E'], nhom=[
            dict(ten='Hợp nhất', dong=[
                dict(ten='Doanh thu (tỷ)', gt=[A25['dt'], round(E26['dt']), round(b['dt'])], tang=True),
                dict(ten='Lãi gộp (tỷ)', gt=[A25['lg'], round(E26['lg']), round(b['lg'])], tang=True),
                dict(ten='Biên gộp (%)', gt=[round(A25['lg'] / A25['dt'] * 100, 1), round(E26['bien'] * 100, 1), round(b['bien'] * 100, 1)]),
                dict(ten='Bán hàng + quản lý (tỷ)', gt=[A25['bh'] + A25['ql'], round(E26['bh'] + E26['ql']), round(b['bh'] + b['ql'])]),
                dict(ten='Tài chính, khác (tỷ)', gt=[A25['khac'], round(E26['khac']), round(b['khac'])]),
                dict(ten='LNTT (tỷ)', gt=[A25['lntt'], round(E26['lntt']), round(b['lntt'])], tang=True),
                dict(ten='LN cổ đông (tỷ)', gt=[A25['lnm'], round(E26['lnm']), round(b['lnm'])], tang=True, dam=True)]),
        ], ghi=f'Chi phí quản lý 2025, 2026 thấp vì hoàn nhập. Q4/2026E: DT 42.000 tỷ, biên 13%, trích lập cuối năm ~1.500 → LN {f0(Q4["lnm"])} tỷ.'),
        dinh_gia_phan=dict(cot=['Xấu', 'Cơ sở', 'Tốt'], dong=[
            dict(ten='LN cổ đông 2027E (tỷ)', gt=[round(KB[k]['lnm']) for k in ('xau', 'co_so', 'tot')]),
            dict(ten='EPS 2027E (đ)', gt=[round(EPS[k]) for k in ('xau', 'co_so', 'tot')]),
            dict(ten='P/E', gt=[PE[k] for k in ('xau', 'co_so', 'tot')]),
            dict(ten='Giá trị mỗi cổ phiếu (đ)', gt=[GT[k] for k in ('xau', 'co_so', 'tot')], dam=True)],
            ghi='Không cộng riêng tiền ròng vì lãi tiền gửi đã nằm trong lợi nhuận. Lô B chưa tính — là phần thưởng thêm nếu đúng tiến độ.'),
        gia_dinh=[
            dict(bien='Brent bình quân 2027', xau='~70 USD', co_so='~85 USD', tot='~95 USD', can_cu='EIA: ~100 cuối 2026, 77 vào Q4/2027'),
            dict(bien='Doanh thu 2027', xau='155.000 tỷ', co_so='168.000 tỷ', tot='178.000 tỷ', can_cu='2026E ~163.000; ACBS cho 2027 đi ngang; LNG +57%'),
            dict(bien='Biên gộp 2027', xau='12,3%', co_so='13,5%', tot='14,6%', can_cu='2025 12,6%; 2026E 14,6%; TCBS 12,9%'),
            dict(bien='Bán hàng + quản lý', xau='5.700 tỷ', co_so='5.300 tỷ', tot='5.200 tỷ', can_cu='2025 trước hoàn nhập ~5.560; không giả định hoàn nhập'),
            dict(bien='Tài chính, khác', xau='1.100 tỷ', co_so='1.300 tỷ', tot='1.500 tỷ', can_cu='Lãi tiền gửi trên ~46.000 tỷ tiền ròng, giảm khi vay cho Lô B'),
            dict(bien='P/E', xau='10', co_so='12', tot='14', can_cu='Gordon: chia ~75%, chi phí vốn 13% / 12% / 11%, tăng dài hạn 5–6%'),
        ],
        cau_noi=dict(dau=['2026E', round(E26['lnm'])], cuoi=['2027E', round(b['lnm'])], buoc=cau),
        do_nhay=[dict(bien='Chi phí vốn ±1 điểm %', gt=dn['coe']), dict(bien='Biên gộp 2027 ±1 điểm %', gt=dn['bien']),
                 dict(bien='P/E ±1 lần', gt=dn['pe']), dict(bien='Doanh thu 2027 ±5%', gt=dn['dt'])],
        theo_doi_quy=[dict(ky='Q3/2026', cung_ky=2549, xau=None, co_so=None, tot=None, thuc_te=4576, ghi='trước khi có mô hình'),
                      dict(ky='Q4/2026', cung_ky=1361, xau=2300, co_so=Q4['lnm'], tot=3700, thuc_te=None),
                      dict(ky='Cả năm 2026', cung_ky=A25['lnm'], xau=13381 + 2300, co_so=round(E26['lnm']), tot=13381 + 3700, thuc_te=None)],
        van_hanh=[
            dict(loai='cot', tieu_de='Doanh thu theo quý (tỷ)', nhan=Q, chuoi=[dict(ten='Doanh thu', gt=DT)], nguon='BCTC'),
            dict(loai='duong', tieu_de='Biên gộp theo quý (%)', nhan=Q, chuoi=[dict(ten='Biên gộp', gt=[round(g / d * 100, 1) for g, d in zip(LG, DT)])], nguon='BCTC'),
            dict(loai='cot', tieu_de='LN cổ đông theo quý (tỷ)', nhan=Q, chuoi=[dict(ten='LN cổ đông', gt=LNM)], nguon='BCTC — Q2/2025, Q2–Q3/2026 có hoàn nhập'),
        ],
        pe_lich_su=dict(ten='P/E 4 quý', diem=PE_LS, p10=12.1, trung_vi=14.8, ghi='P/E 4 quý cuối mỗi tháng từ 10/2022. NSI tính từ BCTC và vốn hóa.'),
        ke_hoach=[dict(ten='Doanh thu', dat=120977, ke_hoach=142000), dict(ten='LN sau thuế', dat=13381, ke_hoach=9000)],
        ke_hoach_ghi='9 tháng = 75% thời gian. Kế hoạch 2026 lập với giả định giá dầu thấp; LN đã vượt cả năm (LN cổ đông so với kế hoạch LNST).',
        nguon=[
            dict(ten='Elibook 30/11 — GAS, giá dầu, Petronas và cái bẫy', url='https://elibook.vn/2026/11/30/gas-co-phieu-gia-dau-thoi-nghe-loi-gia-dau-petronas-chi-duong-va-ca-cai-bay/'),
            dict(ten='Vietstock — KQKD GAS Q3/2026, tiến độ Lô B', url='https://finance.vietstock.vn/downloadedoc/23108'),
            dict(ten='Vietstock — Ngành dầu khí Q3/2026, dự báo EIA', url='https://finance.vietstock.vn/downloadedoc/23085'),
            dict(ten='24hmoney — hoàn nhập dự phòng và LN lõi', url='https://24hmoney.vn/posts/-c55a2844949.html'),
            dict(ten='Báo Pháp Luật — ACBS nâng dự báo 2026', url='https://doanhnhan.baophapluat.vn/pv-gas-gas-vuot-xa-chi-tieu-loi-nhuan-cho-luc-day-moi-tu-du-an-lo-b-o-mon.html'),
            dict(ten='Elibook — BVSC: vay nợ cho Lô B, hoàn nhập 2025', url='https://elibook.vn/?p=114870'),
        ],
    ),
)

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(HERE)))
    os.makedirs('phan_tich/bao_cao', exist_ok=True)
    json.dump(R, open('phan_tich/bao_cao/GAS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('A25', {k: round(v) for k, v in A25.items()}, 'E26', {k: round(v, 3) for k, v in E26.items()}, 'Q4', Q4['lnm'], 'loi', LOI25, round(LOI26))
    for k in KB: print(k, round(KB[k]['lnm']), round(EPS[k]), GT[k], round(TL[k], 3))
    print('dn', dn, 'cau', cau)
