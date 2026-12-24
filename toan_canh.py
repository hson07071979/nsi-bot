# -*- coding: utf-8 -*-
"""TOÀN CẢNH THỊ TRƯỜNG cho khách (11/12/2026, anh Sơn duyệt: "làm tiếp tổng quan thị trường cho khách").

Gom bốn lớp thành out/phan_tich/toan_canh.json — trang Toàn cảnh (site/p25.js) đọc file này,
còn đèn thị trường NSI (G1/G2/G3, độ rộng, VN-Index) lấy thẳng từ D.regime đã nhúng trong trang:
  1. Định giá rổ 150 mã: P/E, P/B, ROE cả rổ (tổng vốn hóa / tổng LN 4 quý), lợi suất lợi nhuận E/P so với
     lãi tiết kiệm 12 tháng, P/E trung vị theo tháng từ 2019 (dải thấp 10% – trung vị).
  2. Bức tranh 150 báo cáo phân tích: số mã theo nhãn, tiềm năng trung vị, theo ngành, mã nổi bật hai đầu.
  3. Lãi suất và vĩ mô: VN (huy động, cho vay, liên ngân hàng, tín dụng, CPI, đầu tư công — vn_ai.json)
     và quốc tế (Fed, lợi suất Mỹ, DXY, USD/VND — moi_nhat.json). Hai file chép từ nhánh port-data
     (port/state/vi_mo/) trong daily.yml; thiếu file thì mục đó trống, trang vẫn dựng.
  4. Khối ngoại: mua/bán ròng toàn sàn 60 phiên và top mã trong rổ 20 phiên (fa.npz).
  5. Hàng hóa → ngành: giá và xu hướng 20 phiên (z) kèm nhóm mã chịu tác động.
Mọi câu "đọc nhanh" sinh bằng luật từ số — không viết tay, không dự báo. Phần NHẬN ĐỊNH (13/12/2026) do Claude
viết mỗi ngày theo khung cố định — xem toan_canh_ld.py và toan_canh_khung.md.
Dùng: python toan_canh.py   (sau phan_tich.chay())."""
import json
import os
import statistics as st

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'phan_tich')
SO_LIEU = os.path.join(HERE, 'phan_tich', 'mo_hinh', 'so_lieu')

# biến vĩ mô quốc tế đưa lên trang (khóa trong moi_nhat.json) — theo thứ tự hiển thị
QUOC_TE = ['fed', 'us10y', 'us2y', 'dxy', 'usdvnd', 'vix', 'spx']
# biến VN (khóa trong vn_ai.json)
VN = ['ls_huy_dong_vn', 'ls_cho_vay_vn', 'ls_lien_nh_vn', 'tin_dung_vn', 'cpi_vn', 'dau_tu_cong_vn', 'gdp_vn', 'tpcp_10y_vn', 'von_ngoai_vn']
# hàng hóa → nhóm mã trong rổ chịu tác động trực tiếp (chiều: + giá tăng có lợi, − giá tăng bất lợi)
HANG_HOA = [
    ('brent', 'Dầu thô: thượng nguồn và lọc dầu hưởng lợi khi giá cao; hàng không chịu chi phí nhiên liệu',
     [('GAS', '+'), ('PVS', '+'), ('PVD', '+'), ('BSR', '+'), ('PLX', '±'), ('HVN', '−'), ('VJC', '−')]),
    ('khi_hh', 'Khí: đầu vào của đạm và điện khí', [('DCM', '−'), ('DPM', '−'), ('POW', '−'), ('NT2', '−')]),
    ('hrc_my', 'Thép cuộn cán nóng: giá bán của thép', [('HPG', '+'), ('HSG', '+'), ('NKG', '+')]),
    ('quang_sat_ngay', 'Quặng sắt: đầu vào luyện thép', [('HPG', '−')]),
    ('cao_su', 'Cao su: giá bán mủ', [('GVR', '+'), ('PHR', '+'), ('DPR', '+'), ('DRI', '+')]),
    ('duong', 'Đường thô: giá bán đường', [('SBT', '+')]),
    ('dong', 'Đồng: nguyên liệu dây cáp điện', [('GEE', '−'), ('SAM', '−')]),
    ('vang', 'Vàng: hàng tồn kho và giá bán trang sức', [('PNJ', '±')]),
    ('sua_bot', 'Sữa bột: đầu vào ngành sữa', [('VNM', '−')]),
    ('tom', 'Tôm và thủy sản xuất khẩu', [('ANV', '+'), ('VHC', '+')]),
    ('ca_phe', 'Cà phê Robusta', [('HAG', '+')]),
    ('kho_dau', 'Khô đậu tương: thức ăn chăn nuôi', [('DBC', '−'), ('BAF', '−')]),
]


# mỗi chỉ tiêu VN được phép cũ bao nhiêu ngày (theo nhịp công bố thật) trước khi trang ghi "số cũ"
HAN_NGAY = dict(ls_huy_dong_vn=10, ls_tu_nhan_vn=10, ls_lien_nh_vn=7, tpcp_10y_vn=7, ls_cho_vay_vn=45, tin_dung_vn=45, cpi_vn=45, dau_tu_cong_vn=45,
                gdp_vn=120, von_ngoai_vn=5)


def tuoi(ngay, hom=None):
    import datetime as dt
    try:
        return ((hom or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)).date()) - dt.date.fromisoformat(str(ngay)[:10])).days
    except Exception:
        return None


def _doc(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def _so_lieu(ma):
    return _doc(os.path.join(SO_LIEU, f'{ma}.json'))


def _r(x, n=2):
    return None if x is None else round(float(x), n)


def dinh_gia(ds, ls12, ls_tn=None):
    """P/E, P/B, ROE cả rổ theo vốn hóa hiện tại; P/E trung vị theo tháng từ lịch sử từng mã."""
    vh_pe = ln = vh_pb = vc = 0.0
    so_ma = 0
    pe_thang, pb_thang = {}, {}
    for x in ds:
        S = _so_lieu(x['ma'])
        if not S:
            continue
        so_ma += 1
        vh = float(x.get('von_hoa_ty') or S.get('von_hoa') or 0)
        l4 = S.get('ln_ttm')
        v = (S.get('vcsh') or [None])[-1]
        if l4 and l4 > 0 and vh > 0:
            vh_pe += vh; ln += l4
        if v and v > 0 and vh > 0:
            vh_pb += vh; vc += v
        for t, p in S.get('pe_ls') or []:
            if p and 0 < p < 80:
                pe_thang.setdefault(t, []).append(p)
        for t, p in S.get('pb_ls') or []:
            if p and 0 < p < 15:
                pb_thang.setdefault(t, []).append(p)
    pe = vh_pe / ln if ln else None
    pb = vh_pb / vc if vc else None
    roe = (ln / vc) if vc else None
    nguong = max(40, int(so_ma * 0.5))       # chỉ lấy tháng có đủ nửa rổ để trung vị không lệch theo số mã
    chuoi_pe = [[t, round(st.median(v), 2)] for t, v in sorted(pe_thang.items()) if len(v) >= nguong]
    chuoi_pb = [[t, round(st.median(v), 2)] for t, v in sorted(pb_thang.items()) if len(v) >= nguong]
    vals = sorted(v for _, v in chuoi_pe)
    p10 = vals[int(len(vals) * 0.1)] if vals else None
    tv = st.median(vals) if vals else None
    nay = chuoi_pe[-1][1] if chuoi_pe else None
    ep = (1 / pe) if pe else None
    return dict(so_ma=so_ma, pe=_r(pe), pb=_r(pb), roe=_r(roe, 4), ep=_r(ep, 4),
                ls_tiet_kiem=ls12, ls_tu_nhan=ls_tn,
                chenh_ep_ls=_r(ep - max(ls12, ls_tn or 0) / 100, 4) if (ep and ls12) else None,   # so với mức gửi CAO hơn (thận trọng)
                pe_trung_vi_nay=nay, pe_trung_vi_ls=_r(tv), pe_p10_ls=_r(p10),
                chuoi_pe=chuoi_pe, chuoi_pb=chuoi_pb,
                ghi='P/E, P/B cả rổ = tổng vốn hóa ÷ tổng LN 4 quý (bỏ mã lỗ) hoặc tổng vốn chủ. '
                    'Chuỗi lịch sử = P/E trung vị của các mã trong rổ cuối mỗi tháng (NSI tính từ BCTC).')


def buc_tranh(ds):
    co = [x for x in ds if x.get('co_bao_cao') and not x.get('khong_dg') and x.get('tiem_nang') is not None]
    dem = {}
    for x in ds:
        if x.get('co_bao_cao'):
            dem[x.get('nhan') or 'CHUA'] = dem.get(x.get('nhan') or 'CHUA', 0) + 1
    nganh = {}
    for x in co:
        nganh.setdefault(x.get('nganh') or 'Khác', []).append(x)
    bang = []
    for ng, L in nganh.items():
        L2 = sorted(L, key=lambda y: -y['tiem_nang'])
        bang.append(dict(nganh=ng, so_ma=len(L), tiem_nang_tv=round(st.median(y['tiem_nang'] for y in L), 4),
                         tich_cuc=sum(1 for y in L if y['nhan'] == 'TICH_CUC'), tieu_cuc=sum(1 for y in L if y['nhan'] == 'TIEU_CUC'),
                         von_hoa_ty=round(sum(y.get('von_hoa_ty') or 0 for y in L)),
                         ma=[dict(ma=y['ma'], tn=y['tiem_nang'], nhan=y['nhan']) for y in L2[:4]]))
    bang.sort(key=lambda b: -b['von_hoa_ty'])
    gon = lambda y: dict(ma=y['ma'], nganh=y.get('nganh'), gia=y['gia'], co_so=y.get('co_so'), tn=y['tiem_nang'], tieu_de=y.get('tieu_de'))
    # mã nổi bật: chỉ mã thanh khoản tốt (GTGD 20 phiên ≥ 50 tỷ) để khách giao dịch được
    long = [x for x in co if (x.get('gtgd20_ty') or 0) >= 50]
    return dict(so_bao_cao=sum(dem.values()), dem=dem, tiem_nang_tv=round(st.median(x['tiem_nang'] for x in co), 4) if co else None,
                theo_nganh=bang,
                tich_cuc_nhat=[gon(y) for y in sorted(long, key=lambda y: -y['tiem_nang'])[:6]],
                tieu_cuc_nhat=[gon(y) for y in sorted(long, key=lambda y: y['tiem_nang'])[:6]])


def vi_mo():
    Q = _doc(os.path.join(HERE, 'data', 'vi_mo_moi_nhat.json')) or {}
    V = _doc(os.path.join(HERE, 'data', 'vi_mo_vn.json')) or {}
    qt = []
    for k in QUOC_TE:
        b = (Q.get('bien') or {}).get(k)
        if b and b.get('gia_tri') is not None:
            qt.append(dict(k=k, ten=b['ten'], gt=b['gia_tri'], dv=b.get('dv'), xu=b.get('xu_huong'), z=b.get('z'),
                           thay_doi=b.get('thay_doi'), do=b.get('do') or ('diem' if b.get('dv') == '%' else 'pct'), nguon=b.get('nguon'), ngay=b.get('ngay_so'), cu=bool(b.get('giu'))))
    vn = []
    for k in VN:
        b = (V.get('bien') or {}).get(k)
        if b and b.get('gia_tri') is not None:
            vn.append(dict(k=k, ten=b['ten'], gt=b['gia_tri'], dv=b.get('dv'), ky=b.get('ky'), ngay=b.get('ngay'),
                           xu=b.get('xu_huong'), nguon=b.get('nguon'), ly_do=b.get('ly_do'),
                           cu=(tuoi(b.get('ngay')) or 0) > HAN_NGAY.get(k, 45)))      # 24/12/2026: 'cũ' = quá nhịp công bố, không phải "lần cào vừa rồi không thấy tin mới"
    LS = _doc(os.path.join(HERE, 'data', 'vi_mo_lai_suat.json'))
    if LS and LS.get('quoc_doanh') and LS.get('tu_nhan'):       # 21/12/2026: hai số từ bảng niêm yết, thay số lấy ở tiêu đề báo
        b = lambda k, ten, f, n: dict(k=k, ten=ten, gt=LS[f], dv='%/năm', ky=LS['ngay'][5:7] + '/' + LS['ngay'][:4], ngay=LS['ngay'], xu=LS.get('xu_' + f),
                                      nguon=f'Niêm yết tại quầy, trung vị {n} ngân hàng', cu=(tuoi(LS['ngay']) or 0) > HAN_NGAY[k],
                                      ly_do=', '.join(f'{t} {v:g}%'.replace('.', ',') for t, v in LS['chi_tiet'][f].items()))
        vn = [b('ls_huy_dong_vn', 'Lãi tiết kiệm 12 tháng, ngân hàng quốc doanh', 'quoc_doanh', 4),
              b('ls_tu_nhan_vn', 'Lãi tiết kiệm 12 tháng, ngân hàng tư nhân', 'tu_nhan', len(LS['chi_tiet']['tu_nhan']))] + [x for x in vn if x['k'] != 'ls_huy_dong_vn']
    hh = []
    for k, mo_ta, ma in HANG_HOA:
        b = (Q.get('bien') or {}).get(k)
        if b and b.get('gia_tri') is not None:
            hh.append(dict(k=k, ten=b['ten'], gt=b['gia_tri'], dv='US cent/lb' if k == 'sua_bot' and b['gia_tri'] > 20 else b.get('dv'), xu=b.get('xu_huong'), z=b.get('z'),
                           thay_doi=b.get('thay_doi'), mo_ta=mo_ta, ngay=b.get('ngay_so'), cu=bool(b.get('giu')), ma=[dict(ma=m, chieu=c) for m, c in ma]))
    return dict(ngay_qt=Q.get('ngay'), ngay_vn=V.get('ngay'), quoc_te=qt, vn=vn, hang_hoa=hh)


def khoi_ngoai(ro):
    try:
        d = np.load(os.path.join(HERE, 'data', 'fa.npz'), allow_pickle=True)
    except Exception:
        return None
    S = [str(s) for s in d['sym']]
    cal = [str(x)[:10] for x in d['cal']]
    tt = lambda k: d[k] if d[k].shape[1] == len(S) else d[k].T
    B, Se, P = tt('BuyForeignQuantity'), tt('SellForeignQuantity'), tt('PriceClose')
    with np.errstate(invalid='ignore'):
        rong = np.nan_to_num((B - Se) * P) / 1e9          # tỷ đồng
    n = 60
    chuoi = [[cal[-n + i], round(float(rong[-n + i].sum()), 1)] for i in range(n)]
    idx = {s: j for j, s in enumerate(S)}
    r20 = {m: float(rong[-20:, idx[m]].sum()) for m in ro if m in idx}
    top = lambda rev: [dict(ma=m, ty=round(v, 1)) for m, v in sorted(r20.items(), key=lambda kv: kv[1], reverse=rev)[:8]]
    return dict(chuoi=chuoi, rong20=round(sum(v for _, v in chuoi[-20:]), 1), rong60=round(sum(v for _, v in chuoi), 1),
                mua_rong=top(True), ban_rong=top(False),
                ghi='Giá trị ròng ≈ (khối lượng mua − bán của nhà đầu tư nước ngoài) × giá đóng cửa, toàn sàn HOSE + HNX.')


def von_ngoai(M, K):
    """Khối ngoại từ đầu tháng: cộng từ dữ liệu giao dịch của chính NSI, thay số lấy ở tiêu đề báo (24/12/2026)."""
    if not K or not K.get('chuoi'):
        return
    d = K['chuoi'][-1][0]
    thang = [v for x, v in K['chuoi'] if x[:7] == d[:7]]
    v = round(sum(thang) / 1000, 2)
    r = dict(k='von_ngoai_vn', ten='Khối ngoại mua/bán ròng từ đầu tháng', gt=v, dv='nghìn tỷ đồng', ky=f'{d[8:10]}/{d[5:7]}/{d[:4]}', ngay=d,
             xu='tang' if v > 0 else 'giam', nguon='NSI tính từ dữ liệu giao dịch', ly_do=f'Cộng {len(thang)} phiên của tháng, HOSE + HNX.', cu=False)
    M['vn'] = [x for x in M['vn'] if x['k'] != 'von_ngoai_vn'] + [r]


def doc_nhanh(D, B, M, K):
    """Câu đọc nhanh — sinh bằng luật từ số, không dự báo."""
    c = []
    if D.get('pe') and D.get('pe_trung_vi_ls') and D.get('pe_trung_vi_nay'):
        tv, nay = D['pe_trung_vi_ls'], D['pe_trung_vi_nay']
        c.append(f'Định giá: P/E trung vị rổ 150 mã {nay:.1f} lần so với trung vị lịch sử {tv:.1f} lần'.replace('.', ',')
                 + (' — đang rẻ hơn lịch sử.' if nay < tv * 0.95 else (' — đắt hơn lịch sử.' if nay > tv * 1.05 else ' — quanh mức lịch sử.')))
    if D.get('chenh_ep_ls') is not None:
        ch = D['chenh_ep_ls'] * 100
        lai = f'{D["ls_tiet_kiem"]:.1f}%' + (f' (quốc doanh) và {D["ls_tu_nhan"]:.1f}% (tư nhân)' if D.get('ls_tu_nhan') else '')
        c.append(f'Lợi suất lợi nhuận cả rổ (E/P) {D["ep"] * 100:.1f}% so với lãi tiết kiệm 12 tháng {lai}'.replace('.', ',')
                 + (f' — cổ phiếu chỉ nhỉnh hơn gửi tiết kiệm {ch:.1f} điểm, phần bù rủi ro mỏng.' if 0 <= ch < 2 else
                    (f' — cổ phiếu thua gửi tiết kiệm {abs(ch):.1f} điểm.' if ch < 0 else f' — cổ phiếu cao hơn gửi tiết kiệm ít nhất {ch:.1f} điểm.')).replace('.', ',', 1))
    if B.get('dem'):
        dm = B['dem']
        c.append(f'Trong {B["so_bao_cao"]} báo cáo: {dm.get("TICH_CUC", 0)} tích cực, {dm.get("QUAN_SAT", 0)} quan sát, {dm.get("TIEU_CUC", 0)} tiêu cực; '
                 f'tiềm năng trung vị {B["tiem_nang_tv"] * 100:+.0f}% so với giá trị cơ sở.'.replace('+', '+').replace('-', '−'))
    ls = next((x for x in M.get('vn', []) if x['k'] == 'ls_huy_dong_vn'), None)
    if ls:
        c.append(f'Lãi tiết kiệm 12 tháng của ngân hàng quốc doanh {ls["gt"]:.1f}%/năm'.replace('.', ',') + {'tang': ', đang tăng — bất lợi cho định giá cổ phiếu.',
                 'giam': ', đang giảm — hỗ trợ định giá cổ phiếu.'}.get(ls.get('xu'), ', đi ngang.'))
    if K:
        r = K['rong20']
        c.append(f'Khối ngoại {"mua" if r >= 0 else "bán"} ròng {abs(r):,.0f} tỷ trong 20 phiên'.replace(',', '.') + '.')
    return c


def chay(ghi=True):
    I = _doc(os.path.join(OUT, 'index.json'))
    if not I:
        print('TOÀN CẢNH: thiếu out/phan_tich/index.json — chạy phan_tich.chay() trước')
        return None
    ds = I['ds']
    M = vi_mo()
    ls12 = next((x['gt'] for x in M['vn'] if x['k'] == 'ls_huy_dong_vn'), None)
    D = dinh_gia(ds, ls12, next((x['gt'] for x in M['vn'] if x['k'] == 'ls_tu_nhan_vn'), None))
    B = buc_tranh(ds)
    K = khoi_ngoai([x['ma'] for x in ds])
    von_ngoai(M, K)
    cu = [x['ten'] for x in M['vn'] + M['quoc_te'] + M['hang_hoa'] if x.get('cu')]
    if cu:
        print('::warning::Toàn cảnh: số quá hạn công bố:', '; '.join(cu))
    R = dict(ngay=I.get('ngay'), cap_nhat=I.get('ngay'), dinh_gia=D, buc_tranh=B, vi_mo=M, khoi_ngoai=K,
             doc_nhanh=doc_nhanh(D, B, M, K))
    # 13/12/2026: nhận định viết mỗi ngày (toan_canh_gemini.py) — chỉ gắn khi đúng ngày số liệu và đạt khung
    import toan_canh_ld
    if ghi:
        toan_canh_ld.tu_viet(R)   # như watchlist: chưa có nhận định đúng ngày → Claude API viết (1 lần/phiên)
    toan_canh_ld.gan(R)
    if ghi:
        os.makedirs(OUT, exist_ok=True)
        json.dump(R, open(os.path.join(OUT, 'toan_canh.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('TOÀN CẢNH:', f"P/E rổ {D['pe']} · P/B {D['pb']} · E/P {D['ep']} · LS12T {ls12} ·",
          f"{B['so_bao_cao']} báo cáo · khối ngoại 20 phiên {K['rong20'] if K else '—'} tỷ · VN {len(M['vn'])} biến · QT {len(M['quoc_te'])}")
    return R


if __name__ == '__main__':
    R = chay()
    for x in (R or {}).get('doc_nhanh', []):
        print(' -', x)
