# -*- coding: utf-8 -*-
"""Dựng báo cáo theo đợt lớn (từ đợt 3, 11/12/2026) — phần cho phép Claude phủ đủ rổ 150 mã.

Mỗi mã khai báo một dict gọn (SPEC) trong file dot_XX.py:
  ma, ten, nganh, loai ('dn' | 'nh'), dg ('pe' | 'pb'),
  g   = (xấu, cơ sở, tốt)  tăng trưởng doanh thu 2027 (dn) hoặc thu nhập lãi thuần (nh)
  db  = (xấu, cơ sở, tốt)  thay đổi biên gộp 2027 so với 2026E, điểm % (dn)            [mặc định (-1.5, 0, +1)]
  kk  = (xấu, cơ sở, tốt)  hệ số tài chính & khác 2027 so với 2026E (dn)               [mặc định (0.8, 1, 1.1)]
  dp  = (xấu, cơ sở, tốt)  dự phòng 2027 / 2026E (nh)                                  [mặc định (1.6, 1.1, 0.9)]
  pe  = (xấu, cơ sở, tốt)  hoặc pb = (...)  hoặc coe = (...) cho ngân hàng
  q4  = dict ghi đè Q4/2026E (tuỳ chọn)
  Phần chữ: tieu_de, ld (1–2 luận điểm nghiên cứu: so, nhan, tieu_de, noi_dung, nguon),
  cat (2–4 catalyst/rủi ro: thoi_diem, loai, tieu_de, noi_dung, theo_doi[, muc]), bay (bẫy chu kỳ), sai (điều kiện sai),
  nguon (ten, url), ctck (tuỳ chọn), k5 (ghi đè lớp khâu 5, tuỳ chọn).
Phần còn lại (Q4E, 2027E theo tỷ lệ 9T/2026, bảng, định giá, độ nhạy, luận điểm định giá, bốn điều kiện có số,
so sánh ngành theo nhóm) khung tự tính từ số liệu."""
import json, os
from khung import dn, nh, ghep, ghi, f0, f1, pc, ngh, td, so_lieu, KS

HERE = os.path.dirname(os.path.abspath(__file__))
_NG = None


def nhom_nganh():
    """P/E, P/B, ROE hiện tại của mọi mã có ảnh chụp, gom theo ngành (sector2)."""
    global _NG
    if _NG is None:
        sec = json.load(open(os.path.join(HERE, '..', '..', 'data', 'sector2.json'), encoding='utf-8'))
        _NG = {}
        for f in os.listdir(os.path.join(HERE, 'so_lieu')):
            m = f[:-5]; S = so_lieu(m)
            _NG.setdefault(sec.get(m, 'Khác'), []).append(dict(ma=m, pe=S.get('pe_nay'), pb=S.get('pb_nay'), roe=S.get('roe_ttm'), vh=S.get('von_hoa', 0)))
    return _NG


def _so_nganh(ma, nganh_sec, laPB):
    ds = [x for x in nhom_nganh().get(nganh_sec, []) if x['ma'] != ma and (x['pb'] if laPB else x['pe']) and 0 < (x['pb'] if laPB else x['pe']) < (6 if laPB else 60)]
    ds = sorted(ds, key=lambda x: -x['vh'])[:6]
    ghi_roe = ' · '.join(f'{x["ma"]} {f1(x["roe"] * 100)}%' for x in ds if x['roe'] is not None)
    return dict(chi_so='P/B' if laPB else None, tieu_chi=('P/B' if laPB else 'P/E 4 quý') + ' tại 10/12/2026 (NSI tính từ BCTC) · cùng ngành, vốn hóa lớn nhất',
                ma=[dict(ma=x['ma'], pe=x['pb'] if laPB else x['pe']) for x in ds],
                ghi=(f'ROE 4 quý: {ghi_roe}. ' if ghi_roe else '') + 'Chỉ để định vị, không dùng làm giá mục tiêu.')


CANH_BAO = []
COE_LECH = -0.015   # anh Sơn 11/12/2026: hạ chi phí vốn ngân hàng, cơ sở mặc định 17% → 15,5%


def _tl(a, b, lo, hi, md, ten=''):
    """Tỷ lệ a/b kẹp trong [lo, hi]; chỉ dùng mặc định khi mẫu số ≤ 0 (audit 11/12: trước đây thay bằng mặc định)."""
    try:
        if b is None or b <= 0 or a is None:
            return md
        x = a / b
        if x < lo or x > hi:
            CANH_BAO.append(f'{ten} {x:.2f} kẹp về [{lo}, {hi}]')
        return min(max(x, lo), hi)
    except Exception:
        return md


def _khac27(E_kh, A_kh, kk_mac):
    """Thu nhập khác 2027. Khi 2026E vượt 1,5 lần 2025 (khoản một lần: thoái vốn, đền bù, hoàn nhập)
    thì cơ sở = trung bình 2025 và 2026E, xấu = mức 2025, tốt = 2026E — thay vì mang trọn 2026E sang 2027."""
    a = max(A_kh, 0)
    if E_kh > 0 and E_kh > 1.5 * max(a, 1):
        CANH_BAO.append(f'khác 2026E {E_kh:.0f} > 1,5 × 2025 {A_kh:.0f}: dùng trung bình')
        return (a, (E_kh + a) / 2, E_kh), True
    return tuple(E_kh * k if E_kh >= 0 else E_kh * (2 - k) for k in kk_mac), False


def mo_hinh(sp):
    S = so_lieu(sp['ma'])
    S.update(sp.get('S_them', {}))   # bổ sung chuỗi thiếu (vd. bảo hiểm không có doanh thu chuẩn)
    ma = sp['ma']
    if sp['loai'] == 'nh':
        D = {k: S[k][-7:] for k in ('nii', 'phi', 'toi', 'cp', 'dp', 'lntt', 'lnm')}
        g9 = {k: _tl(sum(D[k][4:]), sum(D[k][:3]), 0.5, 1.8, 1.0, f'{ma} g9 {k}') for k in ('nii', 'phi', 'toi', 'cp')}
        # Q4E = trung bình (Q4/2025 × tăng trưởng 9T) và Q3/2026 — tránh một quý gốc bất thường (NVB, EIB, STB)
        q4 = {k: 0.5 * D[k][3] * g9[k] + 0.5 * D[k][-1] for k in ('nii', 'phi', 'cp')}
        q4['dp'] = max(sum(D['dp'][4:]) / 3, 0)
        kh = (sum(D['toi'][4:]) - sum(D['nii'][4:]) - sum(D['phi'][4:])) / 3
        q4['toi'] = q4['nii'] + q4['phi'] + kh
        q4 = {k: round(v) for k, v in q4.items()}
        kh_q4_auto = q4['toi'] - q4['nii'] - q4['phi']
        q4.update(sp.get('q4', {}))
        tl = sp.get('tl') or _tl(sum(D['lnm'][4:]), sum(D['lntt'][4:]), 0.6, 0.9, 0.8, f'{ma} LN/LNTT')
        # thu nhập khác 2027 không mang phần ghi đè Q4 một lần (SHB bán SHBFinance)
        E_kh = sum(D['toi'][4:]) - sum(D['nii'][4:]) - sum(D['phi'][4:]) + kh_q4_auto
        A_kh = sum(D['toi'][:4]) - sum(D['nii'][:4]) - sum(D['phi'][:4])
        E_dp = sum(D['dp'][4:]) + q4['dp']
        g, dpx, coe = sp['g'], sp.get('dp', (1.6, 1.1, 0.9)), sp.get('coe', (0.185, 0.17, 0.155))
        coe = tuple(round(c + COE_LECH, 4) for c in coe)   # anh Sơn 11/12: chi phí vốn cơ sở 15,5% (hạ 1,5 điểm cho mọi ngân hàng)
        khs, _ = _khac27(E_kh, A_kh, (0.85, 1.0, 1.1)) if not sp.get('kk') else (tuple(E_kh * k for k in sp['kk']), False)
        kb = {k: dict(g_nii=g[i], g_phi=g[i], khac=khs[i], g_cp=g[i] * 0.8 + 0.02, dp=max(E_dp, 500) * dpx[i]) for i, k in enumerate(KS)}
        if sp.get('kb_tay'): kb = sp['kb_tay']   # giả định 2027 viết tay (4 mã ngân hàng chuyển từ bản viết tay)
        # Gordon: g 6% (audit: 8% + sàn 0,5 dồn mọi ngân hàng ROE ≤ 12,5% về cùng P/B 0,5)
        gG = sp.get('g_gordon', 0.06)
        san = sp.get('san_pb', 0.4)   # sàn tuyệt đối thấp để ROE khác nhau ra P/B khác nhau
        pbt = sp.get('pb_tay')
        M0 = nh(ma, q4, kb, dict(zip(KS, coe)), tl, g=gG, san_pb=san)
        if M0['PB']['co_so'] <= san + 1e-9:
            CANH_BAO.append(f'{ma} P/B cơ sở chạm sàn {san}')
        if S.get('pb_p10') and M0['PB']['co_so'] < S['pb_p10']:
            CANH_BAO.append(f"{ma} P/B cơ sở {M0['PB']['co_so']} < mức thấp 10% lịch sử {S['pb_p10']}")
        if not pbt:   # xấu/tốt = cơ sở ∓ 0,25 lần (công thức Gordon cho biên quá rộng ở hai đầu)
            cs = M0['PB']['co_so']; pbt = (max(0.4, round((cs - 0.25) * 20) / 20), round((cs + 0.25) * 20) / 20)
        M = nh(ma, q4, kb, dict(zip(KS, coe)), tl, g=gG, san_pb=san, pb_tay=dict(zip(('xau', 'tot'), pbt)))
        M['A_dp'] = sum(D['dp'][:4])
        return M
    D = {k: (S.get(k) or [0] * 8)[-7:] for k in ('dt', 'lg', 'bh', 'ql', 'lntt', 'lnm')}
    dt9, dt9c = sum(D['dt'][4:]), sum(D['dt'][:3])
    gq = _tl(dt9, dt9c, 0.5, 1.8, 1.0, f'{ma} g9 dt')
    bien = _tl(sum(D['lg'][4:]), dt9, -0.5, 0.95, 0.2, f'{ma} biên')
    rbh = _tl(sum(D['bh'][4:]), dt9, 0, 0.6, 0, f'{ma} BH/DT'); rql = _tl(sum(D['ql'][4:]), dt9, -0.2, 0.6, 0, f'{ma} QL/DT')
    # chi phí bán hàng/QL vượt 60% doanh thu (BĐS ít bàn giao, PDR): giữ số tuyệt đối thay vì tỷ lệ
    bh_tuyet = (sum(D['bh'][4:]) / 3) if dt9 > 0 and sum(D['bh'][4:]) / dt9 > 0.6 else None
    ql_tuyet = (sum(D['ql'][4:]) / 3) if dt9 > 0 and sum(D['ql'][4:]) / dt9 > 0.6 else None
    kh9 = sum(D['lntt'][4:]) - (sum(D['lg'][4:]) - sum(D['bh'][4:]) - sum(D['ql'][4:]))
    A_kh = sum(D['lntt'][:4]) - (sum(D['lg'][:4]) - sum(D['bh'][:4]) - sum(D['ql'][:4]))
    # Q4E doanh thu = trung bình (Q4/2025 × tăng trưởng 9T) và Q3/2026
    q4 = dict(dt=max(0.5 * D['dt'][3] * gq + 0.5 * D['dt'][-1], 1), bien=bien, khac=kh9 / 3)
    q4['bh'] = bh_tuyet if bh_tuyet is not None else q4['dt'] * rbh
    q4['ql'] = ql_tuyet if ql_tuyet is not None else q4['dt'] * max(rql, 0)
    q4.update(sp.get('q4', {}))
    tl = sp.get('tl') or _tl(sum(D['lnm'][4:]), sum(D['lntt'][4:]), 0.1, 1.05, 0.8, f'{ma} LN/LNTT')
    E_dt = dt9 + q4['dt']; E_lg = sum(D['lg'][4:]) + q4['dt'] * q4['bien']
    if sp.get('bien27'): E_lg = E_dt * sp['bien27']      # gốc biên 2027 khi biên 2026 bất thường
    E_bien = E_lg / E_dt if E_dt else bien
    E_kh = kh9 + q4['khac']
    g, db = sp['g'], sp.get('db', (-1.5, 0, 1))
    if sp.get('khac27'):
        khs, mot_lan = sp['khac27'], False
    elif sp.get('kk'):
        khs, mot_lan = tuple(E_kh * k if E_kh >= 0 else E_kh * (2 - k) for k in sp['kk']), False
    else:
        khs, mot_lan = _khac27(E_kh, A_kh, (0.8, 1.0, 1.1))
    E_bh = sum(D['bh'][4:]) + q4['bh']; E_ql = sum(D['ql'][4:]) + q4['ql']
    kb = {}
    for i, k in enumerate(KS):
        dt = E_dt * (1 + g[i])
        kb[k] = dict(dt=dt, bien=E_bien + db[i] / 100, bh=E_bh if bh_tuyet is not None else dt * rbh,
                     ql=E_ql if ql_tuyet is not None else dt * max(rql, 0), khac=khs[i])
    if sp.get('dg') == 'pb':
        M = dn(ma, q4, kb, None, tl, dg='pb', pb=dict(zip(KS, sp['pb'])), chia=sp.get('chia', 0.3), quy=sp.get('quy_ktpl', 0.0))
    else:
        M = dn(ma, q4, kb, dict(zip(KS, sp['pe'])), tl, quy=sp.get('quy_ktpl', 0.0))
    M['khac_mot_lan'] = mot_lan; M['A_kh'] = A_kh
    return M


_SAN = None


def san_cua(ma):
    """Sàn niêm yết theo trường exch của data/fa.npz — cùng nguồn với rổ 150 (audit 11/12: by_exchange.csv đã cũ)."""
    global _SAN
    if _SAN is None:
        try:
            import numpy as np
            d = np.load(os.path.join(HERE, '..', '..', 'data', 'fa.npz'), allow_pickle=True)
            _SAN = dict(zip(map(str, d['sym']), map(str, d['exch'])))
        except Exception:
            _SAN = {}
    return _SAN.get(ma, 'HOSE')


def dung(sp, nganh_sec=None):
    M = mo_hinh(sp); S, E, b, GT, TL, K = M['S'], M['E'], M['b'], M['GT'], M['TL'], M['K']
    laNH = M['loai'] == 'nh'; laPB = laNH or M.get('dg') == 'pb'
    ma, gia = sp['ma'], M['gia']
    g26 = E['lnm'] / M['A']['lnm'] - 1 if M['A']['lnm'] > 0 else None
    g27 = b['lnm'] / E['lnm'] - 1 if E['lnm'] > 0 else None
    hs = (M['PB'] if laNH else (M['pb'] if laPB else M['pe']))
    he = lambda k: f1(hs[k], 2) if laPB else f1(hs[k], 0 if float(hs[k]).is_integer() else 1)
    ten_hs = 'P/B' if laPB else 'P/E'
    lich = S['pb_ls'] if laPB else S['pe_ls']
    p10, tv, nay = (S.get('pb_p10'), S.get('pb_tv'), S.get('pb_nay')) if laPB else (S.get('pe_p10'), S.get('pe_tv'), S.get('pe_nay'))
    pdau = f'{lich[0][0][5:]}/{lich[0][0][:4]}' if lich else '—'
    tang = lambda x: pc(x, 0) if x is not None else '—'
    if g26 is not None and E['lnm'] <= 0: g26 = None   # chuyển lỗ: không ghi % âm >100
    # luận điểm định giá lịch sử
    ld0 = dict(so=f1(nay, 2 if laPB else 1) if nay else '—', nhan=f'{ten_hs} hiện tại (lần)',
               tieu_de=(f'{ten_hs} {"dưới" if nay and p10 and nay < p10 else "trên"} mức thấp 10% lịch sử' if nay and p10 else f'{ten_hs} so với lịch sử'),
               noi_dung=(f'{ten_hs} từ {pdau} có trung vị {f1(tv, 2 if laPB else 1)}, mức thấp 10% {f1(p10, 2 if laPB else 1)}; nay {f1(nay, 2 if laPB else 1)}. '
                         if nay and tv else '') + f'LN cổ đông 4 quý {f0(S["ln_ttm"] or 0)} tỷ' + (f', ROE {f1(S["roe_ttm"] * 100)}%' if S.get('roe_ttm') is not None else '') +
                        '. Định giá thấp so với lịch sử chỉ là bối cảnh — mặt bằng cũ hình thành khi lãi tiết kiệm ~5%, nay 8,3%.',
               nguon='NSI tính từ BCTC + vốn hóa')
    if laNH:
        cach = (f'ROE 2027E {f1(b["roe"] * 100)}%, chi phí vốn {f1(M["coe"]["co_so"] * 100)}% → P/B {he("co_so")}; sổ sách/cp cuối 2027E {f0(b["bvps"])} đ. ')
    elif laPB:
        cach = f'Sổ sách/cp cuối 2027E {f0(b["bvps"])} đ × P/B {he("co_so")}. Lợi nhuận chưa đủ ổn định để định giá bằng P/E. '
    else:
        cach = f'EPS 2027E {f0(M["EPS"]["co_so"])} đ × P/E {he("co_so")} = {ngh(GT["co_so"])} nghìn. '
    ldv = dict(so=ngh(GT['co_so']), nhan='giá trị cơ sở 12 tháng (nghìn đ)',
               tieu_de=f'{ten_hs} {he("co_so")}: {pc(TL["co_so"])} so với giá',
               noi_dung=cach + f'Xấu {ngh(GT["xau"])} ({ten_hs} {he("xau")}); tốt {ngh(GT["tot"])} ({ten_hs} {he("tot")}).',
               nguon='mô hình')
    lq, dq = M['D']['lnm'], (M['D']['toi'] if laNH else M['D']['dt'])
    yy = lambda a, c: ('chuyển lỗ' if a is not None and a < 0 and c and c > 0 else (pc(a / c - 1, 0) if c and c > 0 and a is not None else ('lãi trở lại' if a and a > 0 else '—')))
    ld_so = dict(so=yy(lq[-1], lq[-5]) if lq[-5] and lq[-5] > 0 else f0(lq[-1]), nhan='LN cổ đông Q3/2026 so cùng kỳ' if lq[-5] and lq[-5] > 0 else 'tỷ LN cổ đông Q3/2026',
                 tieu_de='Quý 3 theo BCTC', nguon='BCTC hợp nhất',
                 noi_dung=(f'Q3/2026 {"thu nhập hoạt động" if laNH else "doanh thu"} {f0(dq[-1])} tỷ ({yy(dq[-1], dq[-5])}), LN cổ đông {f0(lq[-1])} tỷ ({yy(lq[-1], lq[-5])}). '
                           f'9 tháng LN cổ đông {f0(sum(lq[4:]))} tỷ ({yy(sum(lq[4:]), sum(lq[:3]))}).'))
    if sp.get('ld0'): ld0 = sp['ld0']
    luan = [ld0] + [dict(zip(('so', 'nhan', 'tieu_de', 'noi_dung', 'nguon'), x)) for x in sp.get('ld', [])] + ([ld_so] if not sp.get('ld') else []) + [ldv]
    if sp.get('khong_dinh_gia'): luan = [x for x in luan if x is not ldv]
    tom = (f'LN cổ đông 2026E ~{f0(E["lnm"])} tỷ ({tang(g26)}). Cơ sở 2027: {f0(b["lnm"])} tỷ ({tang(g27)}), {ten_hs} {he("co_so")} → '
           f'{ngh(GT["co_so"])} nghìn đ ({pc(TL["co_so"])}). ' + sp.get('tom', ''))
    if sp.get('khong_dinh_gia'): tom = f'LN cổ đông 2026E ~{f0(E["lnm"])} tỷ; cơ sở 2027 {f0(b["lnm"])} tỷ. ' + sp['khong_dinh_gia']
    q4 = M['q4']
    cat = [dict(thoi_diem='Cuối 1/2027', loai='hai_chieu', tieu_de='KQKD Q4/2026',
                noi_dung=f'Mô hình cần LN cổ đông Q4 ~{f0(q4["lnm"])} tỷ (cùng kỳ {f0(M["D"]["lnm"][3])}). Lệch quá 15% thì làm lại mô hình.',
                tac_dong=td(M['dn']['nim'] if laNH else M['dn']['dt']), tac_dong_ghi='mỗi 0,1 điểm % NIM' if laNH else 'mỗi 5% doanh thu 2027',
                theo_doi='LN Q4, ' + ('NIM, nợ xấu' if laNH else 'biên gộp'))]
    for c in sp.get('cat', []):
        x = dict(zip(('thoi_diem', 'loai', 'tieu_de', 'noi_dung', 'theo_doi', 'muc'), c))
        x.setdefault('tac_dong', '—'); x.setdefault('tac_dong_ghi', '')
        if x.get('muc') is None: x.pop('muc', None)
        cat.append(x)
    cfo = None
    if S.get('cfo') and S.get('ln_ttm'):
        c4 = sum(v for v in S['cfo'][-4:] if v is not None)
        cfo = c4 / S['ln_ttm'] if S['ln_ttm'] > 0 else None
    cao52 = None
    laCK = 'chứng khoán' in sp['nganh'].lower()
    bon = [dict(dk='LN lõi tăng thật, CFO xác nhận', kq='mot_phan' if (laNH or laCK) else ('dat' if cfo and cfo >= 0.8 and (g26 or 0) > 0 else ('truot' if cfo is not None and cfo < 0.3 else 'mot_phan')),
                gt='Ngân hàng: CFO không dùng làm phép thử.' if laNH else ('Công ty chứng khoán: CFO dao động theo dư nợ margin, không dùng làm phép thử.' if laCK else (f'CFO 4 quý / LN 4 quý = {f1(cfo, 2)}.' if cfo is not None else 'Thiếu số CFO.'))),
           dict(dk='Tăng trưởng không chậm lại', kq='dat' if (g27 or -1) >= 0.1 else ('mot_phan' if (g27 or -1) >= 0 else 'truot'),
                gt=f'2026E {tang(g26)}; 2027E cơ sở {tang(g27)}.'),
           dict(dk='Lý do giảm nằm ngoài doanh nghiệp', kq=sp.get('ngoai', 'mot_phan'), gt=sp.get('ngoai_gt', 'Lãi suất chung và dòng tiền rời thị trường; xem rủi ro riêng ở bảng catalyst.')),
           dict(dk='Giá đã ổn định', kq='mot_phan', gt='Máy NSI chưa xác nhận nền giá — xem trang Chi tiết mã.')]
    tn0 = TL['co_so'] if GT['co_so'] > 0 else None
    k5 = dict(ky_vong_ngam=(f'Ở {ngh(gia)} nghìn, {ten_hs} {f1(nay, 2 if laPB else 1) if nay else "—"} lần. Giá trị cơ sở {"cao" if tn0 >= 0 else "thấp"} hơn giá {pc(abs(tn0), 0).lstrip("+")}: '
                            + ('thị trường đang trả như thể lợi nhuận hoặc hệ số định giá sẽ thấp hơn mô hình.' if tn0 >= 0 else 'thị trường đang trả cho kỳ vọng cao hơn mô hình.')) if tn0 is not None else 'Lợi nhuận âm — chưa định giá được bằng lợi nhuận.',
              nguoi_ban=sp.get('ban', 'Dòng tiền rời thị trường khi lãi tiết kiệm lên 8,3%.'),
              tin_xau_ke_tiep=sp.get('xau', 'KQKD Q4/2026 (cuối 1/2027).'),
              phep_thu='Nếu tin xấu ra mà giá không thủng đáy 52 tuần trên khối lượng lớn → tin xấu đã vào giá.',
              ket_luan=sp.get('kl', f'Kịch bản cơ sở {pc(TL["co_so"])}; kịch bản xấu {pc(TL["xau"])}.'))
    k5.update(sp.get('k5', {}))
    bay = sp.get('bay')
    if not bay:
        if laNH and M.get('A_dp') and E['dp'] < 0.85 * M['A_dp']:
            bay = (f'Lợi nhuận 2026 có phần nhờ trích lập giảm (dự phòng 2026E {f0(E["dp"])} tỷ so với 2025 {f0(M["A_dp"])} tỷ). '
                   f'Mô hình đặt dự phòng 2027 cơ sở {f0(b["dp"])} tỷ — trích bù nhiều hơn là rủi ro chính.')
        elif M.get('khac_mot_lan'):
            bay = (f'Thu nhập tài chính, liên kết và khác 2026E ({f0(E["khac"])} tỷ) cao hơn nhiều năm 2025 ({f0(M["A_kh"])} tỷ) — có phần một lần. '
                   f'Mô hình chỉ giữ trung bình hai năm ({f0(b["khac"])} tỷ) cho 2027.')
        else:
            bay = 'Không thấy dấu hiệu đỉnh chu kỳ rõ; vẫn dùng LN 2027 thay cho 4 quý gần nhất.'
    sai = list(sp.get('sai', ['LN cổ đông hai quý liên tiếp thấp hơn kịch bản xấu.']))
    if TL['co_so'] < -0.05:   # luận điểm tiêu cực cần điều kiện bác bỏ theo chiều tăng
        sai.append(f'Chiều ngược lại: LN cổ đông hai quý liên tiếp vượt nhịp kịch bản tốt (~{f0(K["tot"]["lnm"] / 4)} tỷ/quý) thì nhãn tiêu cực sai.')
    lop = dict(khau5=k5, bon_dk=bon, bay_dinh=bay, sai_khi=sai)
    if laNH:
        gd = [dict(bien='Thu nhập lãi thuần 2027', xau=pc(sp['g'][0], 0), co_so=pc(sp['g'][1], 0), tot=pc(sp['g'][2], 0), can_cu=f'2026E {f0(E["nii"])} tỷ'),
              dict(bien='Chi phí dự phòng 2027', xau=f0(K['xau']['dp']) + ' tỷ', co_so=f0(b['dp']) + ' tỷ', tot=f0(K['tot']['dp']) + ' tỷ', can_cu=f'2025 {f0(M["A"]["dp"])}; 2026E {f0(E["dp"])}'),
              dict(bien='Chi phí vốn → P/B', xau=f'{f1(M["coe"]["xau"] * 100)}% → {he("xau")}', co_so=f'{f1(M["coe"]["co_so"] * 100)}% → {he("co_so")}',
                   tot=f'{f1(M["coe"]["tot"] * 100)}% → {he("tot")}', can_cu=f'P/B thấp 10% lịch sử {f1(S.get("pb_p10"), 2)}, trung vị {f1(S.get("pb_tv"), 2)}')]
    else:
        gd = [dict(bien='Doanh thu 2027', xau=pc(sp['g'][0], 0), co_so=pc(sp['g'][1], 0), tot=pc(sp['g'][2], 0), can_cu=f'2026E {f0(E["dt"])} tỷ'),
              dict(bien='Biên gộp 2027', xau=f1(K['xau']['bien'] * 100) + '%', co_so=f1(b['bien'] * 100) + '%', tot=f1(K['tot']['bien'] * 100) + '%', can_cu=f'2026E {f1(E["bien"] * 100)}%'),
              dict(bien='Tài chính, liên kết, khác', xau=f0(K['xau']['khac']) + ' tỷ', co_so=f0(b['khac']) + ' tỷ', tot=f0(K['tot']['khac']) + ' tỷ', can_cu=f'2026E {f0(E["khac"])} tỷ'),
              dict(bien=ten_hs, xau=he('xau'), co_so=he('co_so'), tot=he('tot'), can_cu=f'Thấp 10% lịch sử {f1(p10, 2 if laPB else 1)}, trung vị {f1(tv, 2 if laPB else 1)}' if p10 else 'Theo lãi suất')]
    for g_ in sp.get('gd', []):
        gd.append(dict(zip(('bien', 'xau', 'co_so', 'tot', 'can_cu'), g_)))
    sn = sp.get('so_nganh') or _so_nganh(ma, nganh_sec or sp.get('sec'), laPB)
    R = ghep(M, ten=sp['ten'], nganh=sp['nganh'], san=sp.get('san') or san_cua(sp['ma']), tieu_de=sp['tieu_de'], tom_tat=tom, luan_diem=luan,
             catalyst=cat, lop_nsi=lop, gia_dinh=gd, nguon=[dict(ten=a, url=u) for a, u in sp.get('nguon', [])] + [dict(ten='BCTC hợp nhất (Vietcap IQ, kho facts NSI)', url='https://iq.vietcap.com.vn/')],
             so_nganh=sn, ctck=sp.get('ctck'), thong_tin=sp.get('tt'), ghi_dp=sp.get('ghi_dp', ''))
    if sp.get('doi_chu'):   # đổi nhãn khi chuỗi 'doanh thu' là đại diện (vd. BVH) — chỉ chuỗi ngắn (nhãn), không chạm phần chữ
        def _doi(o):
            if isinstance(o, dict): return {k: _doi(v) for k, v in o.items()}
            if isinstance(o, list): return [_doi(v) for v in o]
            if isinstance(o, str) and len(o) <= 60:
                for x, y in sp['doi_chu']: o = o.replace(x, y)
            return o
        R = _doi(R)
    if sp.get('bo_dong'):
        for blk in (R.get('du_phong') or {}, ):
            blk['dong'] = [d for d in blk.get('dong', []) if not any(d['ten'].startswith(x) for x in sp['bo_dong'])]
    if sp.get('khong_dinh_gia'):
        R['dinh_gia']['khong_dinh_gia'] = sp['khong_dinh_gia']
    return R, M


def chay(SPECS, sec=None):
    import json as _j
    sec = sec or _j.load(open(os.path.join(HERE, '..', '..', 'data', 'sector2.json'), encoding='utf-8'))
    for sp in SPECS:
        CANH_BAO.clear()
        R, M = dung(sp, sec.get(sp['ma']))
        ghi(R)
        print(f'{sp["ma"]:4} gia {M["gia"]:>8.0f} xau {M["GT"]["xau"]:>8} cs {M["GT"]["co_so"]:>8} tot {M["GT"]["tot"]:>8} '
              f'TL {M["TL"]["co_so"]:+.2f}  E26 {M["E"]["lnm"]:>8.0f}  27cs {M["b"]["lnm"]:>8.0f}')
        for c in CANH_BAO: print('      ! ' + c)
