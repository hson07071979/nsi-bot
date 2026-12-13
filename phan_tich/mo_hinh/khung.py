# -*- coding: utf-8 -*-
"""Khung dựng báo cáo Phân tích dùng chung (từ đợt 2, 11/12/2026).
Mỗi mã chỉ khai báo: giả định Q4/2026E, ba kịch bản 2027E, hệ số định giá, và phần chữ
(luận điểm, catalyst, lớp NSI). Khung tự tính bảng dự phóng, định giá, cầu nối, độ nhạy,
theo dõi quý, biểu đồ vận hành, lịch sử P/E–P/B từ ảnh chụp so_lieu/<MÃ>.json.

Hai mô hình:
  dn(...)  doanh nghiệp thường/chứng khoán: DT × biên gộp − bán hàng − quản lý + tài chính&khác → LNTT × tỷ lệ LN cổ đông.
           Định giá P/E × EPS 2027E.
  nh(...)  ngân hàng: thu nhập lãi + phí + khác − chi phí HĐ − dự phòng → LNTT × tỷ lệ; định giá P/B × sổ sách cuối 2027E,
           P/B = (ROE 2027E − g) / (chi phí vốn − g) (Gordon trên vốn chủ), làm tròn 0,05.
Mọi số chữ trong báo cáo nên lấy từ kết quả mô hình (M[...]) để không lệch bảng."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
KS = ('xau', 'co_so', 'tot')

f0 = lambda x: f'{int(round(x)):,}'.replace(',', '.')
f1 = lambda x, n=1: f'{x:,.{n}f}'.replace(',', '#').replace('.', ',').replace('#', '.')
pc = lambda x, n=1: (('+' if x >= 0 else '−') + f'{abs(x) * 100:.{n}f}'.replace('.', ',') + '%')
ngh = lambda x: f'{x / 1000:,.1f}'.replace('.', ',')
r100 = lambda x: int(round(x / 100) * 100)


def _tt(a, c):
    """Tăng trưởng % — None khi gốc ≤ 0 (lỗ hoặc bằng 0)."""
    return round((a / c - 1) * 100, 1) if c and c > 0 else None


def so_lieu(ma):
    return json.load(open(os.path.join(HERE, 'so_lieu', f'{ma}.json'), encoding='utf-8'))


def _q(S, k, n=7):
    v = S.get(k)
    return v[-n:] if v else None


# ---------------------------------------------------------------- doanh nghiệp
def dn(ma, q4, kb, pe, tl_ln, tl_ln_q4=None, a25=None, gia=None, dg='pe', pb=None, chia=0.3, quy=0.0):
    """q4: dict(dt, bien, bh, ql, khac). kb: {k: dict(dt, bien, bh, ql, khac)} (tỷ). pe: {k: P/E}.
    a25: ghi đè số 2025A (khi BCTC 2025 không so sánh được, vd FPT tách FPT Telecom).
    quy: tỷ lệ LN cổ đông trích quỹ khen thưởng phúc lợi trước khi tới cổ đông (EPS công bố đã trừ) — audit 13/12/2026."""
    S = so_lieu(ma); cp = S['cp_trieu']; gia = gia or S['gia']
    Q = S['ky'][-7:]
    D = {k: _q(S, k) for k in ('dt', 'lg', 'bh', 'ql', 'lntt', 'lnm', 'cfo')}
    D['bh'] = D['bh'] or [0] * 7
    A = a25 or dict(dt=sum(D['dt'][:4]), lg=sum(D['lg'][:4]), bh=sum(D['bh'][:4]), ql=sum(D['ql'][:4]),
                    lntt=sum(D['lntt'][:4]), lnm=sum(D['lnm'][:4]))
    A.setdefault('khac', A['lntt'] - (A['lg'] - A['bh'] - A['ql']))
    tq4 = tl_ln_q4 or tl_ln
    q = dict(q4); q['lg'] = q['dt'] * q['bien']; q['lntt'] = q['lg'] - q['bh'] - q['ql'] + q['khac']; q['lnm'] = round(q['lntt'] * tq4)
    E = dict(dt=sum(D['dt'][4:]) + q['dt'], lg=sum(D['lg'][4:]) + q['lg'], bh=sum(D['bh'][4:]) + q['bh'],
             ql=sum(D['ql'][4:]) + q['ql'], lntt=sum(D['lntt'][4:]) + q['lntt'], lnm=sum(D['lnm'][4:]) + q['lnm'])
    E['bien'] = E['lg'] / E['dt']; E['khac'] = E['lntt'] - (E['lg'] - E['bh'] - E['ql'])
    K = {}
    for k in KS:
        x = dict(kb[k]); x['lg'] = x['dt'] * x['bien']; x['lntt'] = x['lg'] - x['bh'] - x['ql'] + x['khac']; x['lnm'] = x['lntt'] * tl_ln
        K[k] = x
    EPS = {k: K[k]['lnm'] * (1 - quy) / cp * 1000 for k in KS}
    v26 = (S['vcsh'][-1] if S.get('vcsh') else 0) + S.get('von_them', 0) + q['lnm']
    for k in KS:
        K[k]['bvps'] = (v26 + K[k]['lnm'] * (1 - quy) * (1 - chia)) / cp * 1000
        K[k]['roe'] = K[k]['lnm'] / ((v26 + v26 + K[k]['lnm'] * (1 - chia)) / 2) if v26 > 0 else None
    if dg == 'pb':
        GT = {k: r100(K[k]['bvps'] * pb[k]) for k in KS}
    else:
        GT = {k: r100(EPS[k] * pe[k]) for k in KS}
    TL = {k: GT[k] / gia - 1 for k in KS}
    b = K['co_so']
    pe_ngam = GT['co_so'] / EPS['co_so'] if EPS['co_so'] > 0 else (pe or {}).get('co_so', 10)
    hs = pe_ngam / cp * 1000 * tl_ln            # đ/cp cho mỗi tỷ LNTT
    dnh = dict(pe=round(abs(EPS['co_so'])) if dg == 'pe' else round(K['co_so']['bvps'] * 0.1), bien=round(abs(b['dt'] * 0.01 * hs)),
               dt=round(abs(b['dt'] * 0.05 * b['bien'] * hs)), cp=round(abs((b['bh'] + b['ql']) * 0.05 * hs)))
    cau = [['Doanh thu (giữ biên 2026E)', round((b['dt'] - E['dt']) * E['bien'] * tl_ln)],
           ['Biên gộp', round(b['dt'] * (b['bien'] - E['bien']) * tl_ln)],
           ['Bán hàng, quản lý', round(-((b['bh'] + b['ql']) - (E['bh'] + E['ql'])) * tl_ln)],
           ['Tài chính, liên kết, khác', round((b['khac'] - E['khac']) * tl_ln)]]
    du = round(b['lnm'] - E['lnm'] - sum(x[1] for x in cau))
    cau.append(['Thuế, cổ đông thiểu số', du])
    if abs(cau[-1][1]) < 50: cau[-2][1] += cau[-1][1]; cau.pop()
    return dict(loai='dn', ma=ma, S=S, cp=cp, gia=gia, Q=Q, D=D, A=A, q4=q, E=E, K=K, pe=pe, EPS=EPS, GT=GT, TL=TL,
                dn=dnh, cau=cau, tl_ln=tl_ln, b=b, dg=dg, pb=pb, v26=v26, chia=chia, pe_ngam=pe_ngam, quy=quy)


# ---------------------------------------------------------------- ngân hàng
def nh(ma, q4, kb, coe, tl_ln, g=0.08, co_tuc_tien=(0, 0), gia=None, pb_tay=None, san_pb=0.5):
    """q4: dict(nii, phi, toi, cp, dp). kb: {k: dict(g_nii, g_phi, khac, g_cp, dp)}. coe: {k: chi phí vốn}.
    co_tuc_tien: cổ tức tiền mặt (tỷ) chi trong Q4/2026 và trong 2027."""
    S = so_lieu(ma); cp = S['cp_trieu']; gia = gia or S['gia']
    Q = S['ky'][-7:]
    D = {k: _q(S, k) for k in ('nii', 'phi', 'toi', 'cp', 'dp', 'lntt', 'lnm')}
    A = {k: sum(D[k][:4]) for k in D}; A['khac'] = A['toi'] - A['nii'] - A['phi']
    q = dict(q4); q['lntt'] = q['toi'] - q['cp'] - q['dp']; q['lnm'] = round(q['lntt'] * tl_ln)
    E = {k: sum(D[k][4:]) + q[k] for k in ('nii', 'phi', 'toi', 'cp', 'dp', 'lntt', 'lnm')}
    E['khac'] = E['toi'] - E['nii'] - E['phi']
    v26 = S['vcsh'][-1] + S.get('von_them', 0) + q['lnm'] - co_tuc_tien[0]
    K = {}
    for k in KS:
        p = kb[k]; x = dict(nii=E['nii'] * (1 + p['g_nii']), phi=E['phi'] * (1 + p['g_phi']), khac=p['khac'],
                            cp=E['cp'] * (1 + p['g_cp']), dp=p['dp'])
        x['toi'] = x['nii'] + x['phi'] + x['khac']; x['lntt'] = x['toi'] - x['cp'] - x['dp']; x['lnm'] = x['lntt'] * tl_ln
        x['v_cuoi'] = v26 + x['lnm'] - co_tuc_tien[1]; x['roe'] = x['lnm'] / ((v26 + x['v_cuoi']) / 2)
        x['bvps'] = x['v_cuoi'] / cp * 1000; x['cir'] = x['cp'] / x['toi']
        K[k] = x
    PB = {k: round(max(san_pb, (K[k]['roe'] - g) / (coe[k] - g)) * 20) / 20 for k in KS}
    PB.update(pb_tay or {})          # xấu/tốt có thể đặt tay trong biên lịch sử; cơ sở giữ Gordon
    GT = {k: r100(K[k]['bvps'] * PB[k]) for k in KS}
    TL = {k: GT[k] / gia - 1 for k in KS}
    b = K['co_so']
    pe_ngam = GT['co_so'] * cp / 1000 / b['lnm']
    ld = lambda ty: round(ty * tl_ln * pe_ngam / cp * 1000)
    dnh = dict(pb=round(b['bvps'] * 0.1), coe=round(b['bvps'] * PB['co_so'] / (coe['co_so'] - g) * 0.01),
               nim=ld(E['nii'] * 0.034), dp=ld(E['dp'] * 0.2))
    cau = [['Thu nhập lãi thuần', round((b['nii'] - E['nii']) * tl_ln)], ['Phí dịch vụ', round((b['phi'] - E['phi']) * tl_ln)],
           ['Thu nhập khác', round((b['khac'] - E['khac']) * tl_ln)], ['Chi phí hoạt động', round(-(b['cp'] - E['cp']) * tl_ln)],
           ['Chi phí dự phòng', round(-(b['dp'] - E['dp']) * tl_ln)]]
    du = round(b['lnm'] - E['lnm'] - sum(x[1] for x in cau)); cau[-1][1] += du
    return dict(loai='nh', ma=ma, S=S, cp=cp, gia=gia, Q=Q, D=D, A=A, q4=q, E=E, K=K, PB=PB, GT=GT, TL=TL, dn=dnh,
                cau=cau, tl_ln=tl_ln, b=b, v26=v26, coe=coe, g=g, pe_ngam=pe_ngam, pb_tay=bool(pb_tay))


# ---------------------------------------------------------------- ghép báo cáo
def ghep(M, ten, nganh, san, tieu_de, tom_tat, luan_diem, catalyst, lop_nsi, gia_dinh, nguon, so_nganh,
         thong_tin=None, ctck=None, ke_hoach=None, ke_hoach_ghi='', ln_theo_phan=None, van_hanh=None, ghi_dp='',
         ghi_mang='', ghi_dinh_gia='', cap_nhat='2026-12-11', phuong_phap=None):
    S, A, E, K, b, Q4 = M['S'], M['A'], M['E'], M['K'], M['b'], M['q4']
    nam = ['2025A', '2026E', '2027E']
    R = dict(ma=M['ma'], ten=ten, nganh=nganh, san=san, cap_nhat=cap_nhat, ky_so_lieu='BCTC ' + S['ky'][-1].replace('/', '/20'),
             lam_lai='Sau BCTC Q4/2026 (khoảng cuối 1/2027)', nguoi_viet='Claude (Opus 5.5) · khung NSI', ban='chinh_thuc',
             gia_tham_chieu=M['gia'], ngay_gia=S['ngay_gia'], tieu_de=tieu_de, tom_tat=tom_tat, luan_diem=luan_diem,
             catalyst=catalyst, lop_nsi=lop_nsi)
    T = dict(cp_luu_hanh_trieu=M['cp'], lnst_ttm_ty=S['ln_ttm'], von_csh_ty=S['vcsh'][-1])
    T.update(thong_tin or {})
    R['thong_tin'] = T
    if M['loai'] == 'dn':
        laPB = M.get('dg') == 'pb'
        if laPB:
            R['dinh_gia'] = dict(phuong_phap=phuong_phap or 'P/B × giá trị sổ sách cuối 2027E · lợi nhuận chưa đủ ổn định để dùng P/E',
                                 **{k: dict(gia=M['GT'][k], eps=round(K[k]['bvps']), pe=M['pb'][k]) for k in KS})
        else:
            R['dinh_gia'] = dict(phuong_phap=phuong_phap or 'P/E × LN cổ đông 2027E · P/E neo vào lãi suất',
                                 **{k: dict(gia=M['GT'][k], eps=round(M['EPS'][k]), pe=M['pe'][k]) for k in KS})
        eps = lambda x: round(x * (1 - M.get('quy', 0)) / M['cp'] * 1000)
        R['du_phong'] = dict(cot=nam, dong=[
            dict(ten='Doanh thu (tỷ)', gt=[round(A['dt']), round(E['dt']), round(b['dt'])]),
            dict(ten='Biên gộp (%)', gt=[round(A['lg'] / A['dt'] * 100, 1), round(E['bien'] * 100, 1), round(b['bien'] * 100, 1)], dv='%'),
            dict(ten='LN cổ đông (tỷ)', gt=[round(A['lnm']), round(E['lnm']), round(b['lnm'])], dam=True),
            dict(ten='Tăng trưởng', gt=[None, _tt(E['lnm'], A['lnm']), _tt(b['lnm'], E['lnm'])], dv='pct'),
            dict(ten='EPS (đ)', gt=[eps(A['lnm']), eps(E['lnm']), round(M['EPS']['co_so'])]),
            dict(ten='Sổ sách/cp cuối kỳ (đ)', gt=[None, round(M['v26'] / M['cp'] * 1000), round(b['bvps'])]) if laPB else
            dict(ten='P/E tại giá hiện tại', gt=[None, None, None], dv='x', may_tinh=True),
            *([dict(ten='P/B tại giá hiện tại', gt=[None, None, None], dv='x', may_tinh=True, goc='Sổ sách')] if laPB else [])],
            ghi=ghi_dp or (f'2026E = 9 tháng BCTC + Q4 ước tính. EPS theo {f1(M["cp"])} triệu cổ phiếu'
                         + (f', sau trích quỹ khen thưởng phúc lợi ~{f0(M["quy"] * 100)}% LN (như EPS công bố).' if M.get('quy') else '.')))
        dong = lambda t, f, **kw: dict(ten=t, gt=[round(f(A)), round(f(E)), round(f(b))], **kw)
        R['trang2'] = dict(
            du_phong_mang=dict(cot=nam, nhom=[dict(ten='Hợp nhất', dong=[
                dong('Doanh thu (tỷ)', lambda x: x['dt'], tang=True), dong('Lãi gộp (tỷ)', lambda x: x['lg'], tang=True),
                dict(ten='Biên gộp (%)', gt=[round(A['lg'] / A['dt'] * 100, 1), round(E['bien'] * 100, 1), round(b['bien'] * 100, 1)]),
                dong('Bán hàng + quản lý (tỷ)', lambda x: x['bh'] + x['ql']), dong('Tài chính, liên kết, khác (tỷ)', lambda x: x['khac']),
                dong('LNTT (tỷ)', lambda x: x['lntt'], tang=True), dong('LN cổ đông (tỷ)', lambda x: x['lnm'], tang=True, dam=True)])],
                ghi=ghi_mang or f'Q4/2026E: DT {f0(Q4["dt"])} tỷ, biên gộp {f1(Q4["bien"] * 100)}% → LN cổ đông {f0(Q4["lnm"])} tỷ.'),
            dinh_gia_phan=dict(cot=['Xấu', 'Cơ sở', 'Tốt'], dong=([
                dict(ten='LN cổ đông 2027E (tỷ)', gt=[round(K[k]['lnm']) for k in KS]),
                dict(ten='Sổ sách/cp cuối 2027E (đ)', gt=[round(K[k]['bvps']) for k in KS]),
                dict(ten='P/B', gt=[M['pb'][k] for k in KS])] if laPB else [
                dict(ten='LN cổ đông 2027E (tỷ)', gt=[round(K[k]['lnm']) for k in KS]),
                dict(ten='EPS 2027E (đ)', gt=[round(M['EPS'][k]) for k in KS]),
                dict(ten='P/E', gt=[M['pe'][k] for k in KS])]) + [
                dict(ten='Giá trị mỗi cổ phiếu (đ)', gt=[M['GT'][k] for k in KS], dam=True)], ghi=ghi_dinh_gia),
            do_nhay=[dict(bien='P/B ±0,1 lần' if laPB else 'P/E ±1 lần', gt=M['dn']['pe']), dict(bien='Biên gộp 2027 ±1 điểm %', gt=M['dn']['bien']),
                     dict(bien='Doanh thu 2027 ±5%', gt=M['dn']['dt']), dict(bien='Chi phí bán hàng + QL ±5%', gt=M['dn']['cp'])])
        D = M['D']
        vh = van_hanh or [
            dict(loai='cot', tieu_de='Doanh thu theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='Doanh thu', gt=D['dt'])], nguon='BCTC'),
            dict(loai='duong', tieu_de='Biên gộp theo quý (%)', nhan=M['Q'], chuoi=[dict(ten='Biên gộp', gt=[round(g / d * 100, 1) for g, d in zip(D['lg'], D['dt'])])], nguon='BCTC'),
            dict(loai='cot', tieu_de='LN cổ đông theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='LN cổ đông', gt=D['lnm'])], nguon='BCTC')]
        ph = dict(ten='P/E 4 quý', diem=S['pe_ls'], p10=S.get('pe_p10'), trung_vi=S.get('pe_tv'),
                  ghi=f'P/E 4 quý cuối mỗi tháng từ {S["pe_ls"][0][0][5:]}/{S["pe_ls"][0][0][:4]}. NSI tính từ BCTC và vốn hóa.') if S.get('pe_ls') else None
    else:
        PB = M['PB']
        R['dinh_gia'] = dict(phuong_phap=phuong_phap or 'P/B × giá trị sổ sách cuối 2027E · P/B neo vào ROE và chi phí vốn',
                             **{k: dict(gia=M['GT'][k], eps=round(K[k]['bvps']), pe=PB[k]) for k in KS})
        R['du_phong'] = dict(cot=nam, dong=[
            dict(ten='Tổng thu nhập HĐ (tỷ)', gt=[A['toi'], E['toi'], round(b['toi'])]),
            dict(ten='Chi phí dự phòng (tỷ)', gt=[A['dp'], E['dp'], round(b['dp'])]),
            dict(ten='LN cổ đông (tỷ)', gt=[A['lnm'], E['lnm'], round(b['lnm'])], dam=True),
            dict(ten='Tăng trưởng', gt=[None, _tt(E['lnm'], A['lnm']), _tt(b['lnm'], E['lnm'])], dv='pct'),
            dict(ten='ROE (%)', gt=[None, round(S['roe_ttm'] * 100, 1), round(b['roe'] * 100, 1)], dv='%'),
            dict(ten='Sổ sách/cp cuối kỳ (đ)', gt=[None, round(M['v26'] / M['cp'] * 1000), round(b['bvps'])]),
            dict(ten='P/B tại giá hiện tại', gt=[None, None, None], dv='x', may_tinh=True, goc='Sổ sách')],
            ghi=ghi_dp or f'2026E = 9 tháng BCTC + Q4 ước tính. ROE 2026E = 4 quý tới {S["ky"][-1]}. Số cổ phiếu {f0(M["cp"])} triệu.')
        dong = lambda t, k, **kw: dict(ten=t, gt=[round(A[k]), round(E[k]), round(b[k])], **kw)
        R['trang2'] = dict(
            du_phong_mang=dict(cot=nam, nhom=[
                dict(ten='Thu nhập', dong=[dong('Thu nhập lãi thuần (tỷ)', 'nii', tang=True), dong('Phí dịch vụ (tỷ)', 'phi', tang=True),
                                          dong('Thu nhập khác (tỷ)', 'khac'), dong('Tổng thu nhập HĐ (tỷ)', 'toi', tang=True, dam=True)]),
                dict(ten='Chi phí', dong=[dong('Chi phí hoạt động (tỷ)', 'cp'),
                                         dict(ten='CIR (%)', gt=[round(A['cp'] / A['toi'] * 100, 1), round(E['cp'] / E['toi'] * 100, 1), round(b['cir'] * 100, 1)]),
                                         dong('Chi phí dự phòng (tỷ)', 'dp')]),
                dict(ten='Lợi nhuận', dong=[dong('LNTT (tỷ)', 'lntt', tang=True), dong('LN cổ đông (tỷ)', 'lnm', tang=True, dam=True)])],
                ghi=ghi_mang or f'Q4/2026E: thu nhập HĐ {f0(Q4["toi"])} tỷ, chi phí HĐ {f0(Q4["cp"])}, dự phòng {f0(Q4["dp"])} → LN cổ đông {f0(Q4["lnm"])} tỷ.'),
            dinh_gia_phan=dict(cot=['Xấu', 'Cơ sở', 'Tốt'], dong=[
                dict(ten='LN cổ đông 2027E (tỷ)', gt=[round(K[k]['lnm']) for k in KS]),
                dict(ten='ROE 2027E (%)', gt=[round(K[k]['roe'] * 100, 1) for k in KS]),
                dict(ten='Chi phí vốn (%)', gt=[round(M['coe'][k] * 100, 1) for k in KS]),
                dict(ten='Sổ sách/cp cuối 2027E (đ)', gt=[round(K[k]['bvps']) for k in KS]),
                dict(ten='P/B', gt=[PB[k] for k in KS]),
                dict(ten='Giá trị mỗi cổ phiếu (đ)', gt=[M['GT'][k] for k in KS], dam=True)],
                ghi=ghi_dinh_gia or (f'P/B cơ sở = (ROE − {f0(M["g"] * 100)}%) / (chi phí vốn − {f0(M["g"] * 100)}%), làm tròn 0,05'
                                     + ('; xấu và tốt đặt trong biên P/B lịch sử thay vì công thức (công thức cho biên quá rộng). ' if M.get('pb_tay') else '. ')
                                     + 
                                     f'Giá trị cơ sở tương đương P/E {f1(M["pe_ngam"])} lần LN 2027E — độ nhạy lợi nhuận tính theo hệ số này.')),
            do_nhay=[dict(bien='P/B ±0,1 lần', gt=M['dn']['pb']), dict(bien='Chi phí vốn ±1 điểm %', gt=M['dn']['coe']),
                     dict(bien='NIM ±0,1 điểm %', gt=M['dn']['nim']), dict(bien='Dự phòng 2026E ±20%', gt=M['dn']['dp'])])
        D = M['D']
        vh = van_hanh or [
            dict(loai='cot', tieu_de='Thu nhập lãi thuần và phí theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='Thu nhập lãi thuần', gt=D['nii']), dict(ten='Phí dịch vụ', gt=D['phi'])], nguon='BCTC'),
            dict(loai='cot', tieu_de='Chi phí dự phòng theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='Dự phòng', gt=D['dp'])], nguon='BCTC'),
            dict(loai='cot', tieu_de='LN cổ đông theo quý (tỷ)', nhan=M['Q'], chuoi=[dict(ten='LN cổ đông', gt=D['lnm'])], nguon='BCTC')]
        ph = dict(ten='P/B', diem=S['pb_ls'], p10=S.get('pb_p10'), trung_vi=S.get('pb_tv'),
                  ghi=f'P/B cuối mỗi tháng từ {S["pb_ls"][0][0][5:]}/{S["pb_ls"][0][0][:4]}, vốn chủ quý gần nhất đã công bố. NSI tính từ BCTC và vốn hóa.') if S.get('pb_ls') else None
    if ctck: R['dinh_gia']['ctck'] = ctck
    R['so_nganh'] = so_nganh
    R['ln_theo_phan'] = ln_theo_phan or dict(tieu_de='LN cổ đông theo kịch bản 2027E (tỷ đồng)', nhom=['LN cổ đông'],
                                             cot=['2025A', '2026E', 'Xấu', 'Cơ sở', 'Tốt'],
                                             gt=[[round(A['lnm']), round(E['lnm'])] + [round(K[k]['lnm']) for k in KS]],
                                             ghi='Ba cột cuối là ba kịch bản năm 2027.')
    T2 = R['trang2']
    T2['gia_dinh'] = gia_dinh
    T2['cau_noi'] = dict(dau=['2026E', round(E['lnm'])], cuoi=['2027E', round(b['lnm'])], buoc=M['cau'])
    lq = M['D']['lnm']
    T2['theo_doi_quy'] = [dict(ky=M['Q'][-1], cung_ky=lq[-5], xau=None, co_so=None, tot=None, thuc_te=lq[-1], ghi='trước khi có mô hình'),
                          dict(ky='Q4/2026', cung_ky=lq[3], xau=round(Q4['lnm'] - abs(Q4['lnm']) * 0.15), co_so=Q4['lnm'], tot=round(Q4['lnm'] + abs(Q4['lnm']) * 0.15), thuc_te=None),
                          dict(ky='Cả năm 2026', cung_ky=round(A['lnm']), xau=round(E['lnm'] - abs(Q4['lnm']) * 0.15), co_so=round(E['lnm']),
                               tot=round(E['lnm'] + abs(Q4['lnm']) * 0.15), thuc_te=None)]
    T2['van_hanh'] = vh
    if ph: T2['pe_lich_su'] = ph
    if ke_hoach: T2['ke_hoach'] = ke_hoach; T2['ke_hoach_ghi'] = ke_hoach_ghi
    T2['nguon'] = nguon
    return R


td = lambda v, dau='±': f'{dau}{ngh(v)} nghìn đ/cp'


def ghi(R):
    goc = os.path.dirname(os.path.dirname(HERE))
    os.makedirs(os.path.join(goc, 'phan_tich', 'bao_cao'), exist_ok=True)
    json.dump(R, open(os.path.join(goc, 'phan_tich', 'bao_cao', f'{R["ma"]}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def in_kq(M):
    E, K = M['E'], M['K']
    print(M['ma'], 'gia', M['gia'], 'A lnm', round(M['A']['lnm']), 'E lnm', round(E['lnm']), 'q4', M['q4']['lnm'])
    for k in KS:
        extra = f"roe {K[k]['roe']:.3f} bvps {K[k]['bvps']:.0f} pb {M['PB'][k]}" if M['loai'] == 'nh' else f"eps {M['EPS'][k]:.0f}"
        print(' ', k, 'lnm', round(K[k]['lnm']), f'{K[k]["lnm"] / E["lnm"] - 1:+.3f}', extra, 'gt', M['GT'][k], f'{M["TL"][k]:+.3f}')
    print('  dn', M['dn'], 'cau', M['cau'])
