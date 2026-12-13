# -*- coding: utf-8 -*-
"""TẦM SOÁT MÁY cho cả rổ 150 — bản THAM KHẢO (Claude, 13/12/2026, anh Sơn: "tự chạy hết cho pool 150 mã").

KHÔNG phải phiếu chấm V4, KHÔNG ghi port-data, KHÔNG đổi luật vào lệnh. Chỉ:
  1. Kiểm toán số liệu từng báo cáo (11 phép thử, cờ đỏ/vàng).
  2. Điểm máy theo thang V4 30/25/20/15/10 bằng công thức cố định (để xếp hạng, không thay phiếu Claude/anh Sơn).
  3. Xếp loại: ỨNG VIÊN (đáng làm Tầm soát tay) / THEO DÕI / LOẠI, kèm lý do.
Ra: phan_tich/giai_ngan/tam_soat_150.json + TAM_SOAT_150.md

Chạy: python phan_tich/mo_hinh/tam_soat_150.py [đường dẫn sang.json] [thư mục facts V4]
  (sang.json và facts lấy từ nhánh port-data; thiếu thì bỏ phép thử tương ứng)."""
import json, os, glob, sys, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from tam_soat_gon import _sl, _dong, _cot, _quy, f0, f1, pc, ngh  # noqa: E402

DIEM_TAY = {'CTG': 60}           # phiếu Claude đã chấm sau Tầm soát tay (port-data), ưu tiên hơn điểm máy


def _bc():
    return {json.load(open(f, encoding='utf-8'))['ma']: json.load(open(f, encoding='utf-8'))
            for f in sorted(glob.glob(os.path.join(GOC, 'phan_tich', 'bao_cao', '*.json')))}


def ty_le_eps(ma, facts):
    """EPS công bố × số CP / LN cổ đông: trung vị 4 quý gần nhất + năm gần nhất. None nếu thiếu."""
    if not facts: return None
    p = os.path.join(facts, f'{ma}.json')
    if not os.path.exists(p): return None
    x = json.load(open(p, encoding='utf-8'))
    kq = (x.get('bang_q') or {}).get('kq') or {}
    cp = _sl(ma).get('cp_trieu')
    if not cp or not kq.get('isa23'): return None
    q = [e * cp * 1e6 / l for e, l in zip(kq['isa23'][-8:], kq['isa22'][-8:]) if e and l and e > 0 and l > 0]
    y = ((x.get('bang_y') or {}).get('kq') or {})
    ya = [e * cp * 1e6 / l for e, l in zip((y.get('isa23') or [])[-2:], (y.get('isa22') or [])[-2:]) if e and l and e > 0 and l > 0]
    if not q: return None
    return dict(quy=round(st.median(q[-4:]), 3), nam=[round(v, 3) for v in ya])


def kiem(R, sg, facts):
    ma, dg, p = R['ma'], R['dinh_gia'], R['gia_tham_chieu']
    S = _sl(ma)
    nh = 'nii' in S
    co = []                                  # (mức 'do'|'vang', nội dung)
    ln = _dong(R, 'LN cổ đông'); i6, i7 = _cot(R, '2026'), _cot(R, '2027')
    q = _quy(R)
    # 1. EPS công bố vs mô hình (quỹ KTPL)
    r = ty_le_eps(ma, facts)
    eps_ghi = (R.get('du_phong') or {}).get('ghi') or ''
    if r and r['quy'] < 0.93 and (not r['nam'] or r['nam'][-1] < 0.95) and 'quỹ khen thưởng' not in eps_ghi:
        co.append(('do', f"EPS công bố chỉ bằng {f1(r['quy'], 2)} lần LN/cp (năm {', '.join(f1(v, 2) for v in r['nam'])}) — mô hình chưa trừ phần không về cổ đông"))
    # 2. CFO / LN
    cfo_ln = None
    if not nh and 'chứng khoán' not in R.get('nganh', '').lower():
        cfo = [v for v in (S.get('cfo') or [])[-4:] if v is not None]
        if len(cfo) == 4 and S.get('ln_ttm') and S['ln_ttm'] > 0:
            cfo_ln = sum(cfo) / S['ln_ttm']
            if cfo_ln < 0.3: co.append(('do', f'tiền từ kinh doanh 4 quý chỉ {f1(cfo_ln, 2)} lần LN'))
            elif cfo_ln < 0.6: co.append(('vang', f'tiền từ kinh doanh 4 quý {f1(cfo_ln, 2)} lần LN'))
    # 3. Q4E cần đạt
    if q and ln and i6 is not None and ln[i6] is not None:
        q4, tb = ln[i6] - q[0], q[0] / 3
        if tb > 0 and q4 > 1.5 * tb:
            co.append(('vang', f'2026E cần Q4 ~{f0(q4)} tỷ = {f1(q4 / tb, 1)} lần bình quân 3 quý'))
    # 4. lợi nhuận ngoài lõi
    kh, lntt = _dong(R, 'Tài chính, liên kết, khác'), _dong(R, 'LNTT')
    if kh and lntt and i6 is not None and lntt[i6] and lntt[i6] > 0 and kh[i6] is not None and kh[i6] / lntt[i6] > 0.4:
        co.append(('vang', f'{f0(kh[i6] / lntt[i6] * 100)}% LNTT 2026E ngoài hoạt động lõi'))
    # 5. ngân hàng: dự phòng giảm đỡ lợi nhuận
    if nh:
        dp = S.get('dp') or []
        if len(dp) == 8 and None not in dp and sum(dp[1:4]) > 0 and sum(dp[5:]) < 0.8 * sum(dp[1:4]):
            co.append(('vang', f'dự phòng 9T giảm {pc(sum(dp[5:]) / sum(dp[1:4]) - 1)} — lợi nhuận được đỡ'))
    # 6–10. định giá
    up = xu = None
    if dg.get('khong_dinh_gia'):
        co.append(('vang', 'không định giá'))
    else:
        up, xu = dg['co_so']['gia'] / p - 1, dg['xau']['gia'] / p - 1
        laPB = 'P/B' in dg.get('phuong_phap', '')
        p10 = S.get('pb_p10') if laPB else S.get('pe_p10')
        if laPB and p10 and dg['co_so']['pe'] < 0.6 * p10:
            co.append(('vang', f"P/B cơ sở {f1(dg['co_so']['pe'], 2)} thấp hơn nhiều mọi mức lịch sử (p10 {f1(p10, 2)}) — nhạy chi phí vốn"))
        k = dg.get('ctck')
        if k and k.get('thap') and k.get('cao'):
            if dg['co_so']['gia'] > 1.2 * k['cao']: co.append(('vang', f"cơ sở {ngh(dg['co_so']['gia'])} cao hơn hẳn trần CTCK {ngh(k['cao'])}"))
            if dg['co_so']['gia'] < 0.8 * k['thap']: co.append(('vang', f"cơ sở {ngh(dg['co_so']['gia'])} thấp hơn hẳn sàn CTCK {ngh(k['thap'])}"))
        if xu < -0.4: co.append(('vang', f'kịch bản xấu {pc(xu)}'))
    if ln and i6 is not None and i7 is not None and ln[i6] and ln[i7] is not None and ln[i6] > 0:
        g7 = ln[i7] / ln[i6] - 1
        if g7 > 0.6: co.append(('vang', f'LN 2027 cơ sở {pc(g7)} — giả định tăng trưởng rất cao'))
        if g7 < -0.4: co.append(('vang', f'LN 2027 cơ sở {pc(g7)}'))
    if ln and i6 is not None and ln[i6] is not None and ln[i6] <= 0:
        co.append(('do', '2026E lỗ'))
    # 11. máy sàng V4
    if sg:
        if sg.get('cong'): co.append(('do', 'vướng cổng cứng máy sàng: ' + '; '.join(sg['cong'])))
        if (sg.get('chu_ky') or {}).get('vi_tri') == 'dinh': co.append(('vang', 'máy cờ đỉnh chu kỳ lợi nhuận'))
    return dict(co=co, up=up, xu=xu, cfo_ln=cfo_ln, eps=r, nh=nh)


def diem_may(R, k, sg):
    """Thang V4 30/25/20/15/10 bằng công thức cố định — chỉ để xếp hạng."""
    S = _sl(R['ma'])
    cats = [c for c in R.get('catalyst') or [] if c.get('loai') == 'catalyst']
    cat = 4 + 4 * min(len(cats), 2) - (3 if sg and (sg.get('chu_ky') or {}).get('vi_tri') == 'dinh' else 0)
    if sg and ((sg.get('the_nen') or {}).get('do_dong') or {}).get('muc') == 'dong': cat = min(cat, 12)
    do = sum(1 for m, _ in k['co'] if m == 'do')
    bc = (12 if _quy(R) else 6) - 3 * do
    if k['up'] is None:
        dgd = 0
    else:
        dgd = max(0.0, min(20.0, 20 * (k['up'] + 0.05) / 0.65))
        if k['xu'] < -0.3: dgd = min(dgd, 10)
        elif k['xu'] < -0.15: dgd = min(dgd, 14)
    roe = S.get('roe_ttm')
    cl = 2 if roe is None else (9 if roe >= 0.2 else 7 if roe >= 0.15 else 5 if roe >= 0.1 else 2)
    cl += 3 if k['nh'] else (4 if (k['cfo_ln'] or 0) >= 0.8 else 2 if (k['cfo_ln'] or 0) >= 0.3 else 0)
    td = ((sg or {}).get('the_nen') or {}).get('tran', 3)
    tp = dict(catalyst=max(cat, 0), bang_chung=max(bc, 0), dinh_gia=round(dgd), chat_luong=min(cl, 15), thoi_diem=td)
    return round(sum(tp.values())), tp


# Kết luận Tầm soát TAY (giai_ngan/<MÃ>.md) — ghi đè xếp loại máy
KET_TAY = {'MBB': ('THEO DÕI', 'Chưa đạt mức 2 — nợ xấu 1,67% (+53% YTD), bao phủ 85%'), 'SHB': ('THEO DÕI', 'Chưa đạt mức 2 — NPL 2,22%, bear −20%'), 'TPB': ('LOẠI', 'Loại'),
           'CTR': ('THEO DÕI', 'Chưa đạt mức 2 — số sạch, thiếu catalyst'), 'FPT': ('THEO DÕI', 'Chưa đạt mức 2 — tiền thu về ~12% LN, bear −21%'), 'IDC': ('LOẠI', 'Loại'),
           'VGC': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +2%, bear −16%'), 'VPB': ('THEO DÕI', 'Chưa đạt mức 2 — nhóm 2 hợp nhất 3,6%, tăng 2 quý'),
           'ACB': ('THEO DÕI', 'Chưa đạt mức 2 — nhóm 2 +48% QoQ, bao phủ 91%'), 'DHC': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +11%, bear −22%'), 'GEE': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +5%, CFO/LN 0,33'),
           'HAH': ('LOẠI', 'Loại — đỉnh chu kỳ'), 'VCP': ('LOẠI', 'Loại — đỉnh thủy văn'),
           'ACV': ('LOẠI', 'Loại — LN giảm 2 năm'), 'VCB': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +13%, nợ xấu +32% YTD'), 'VVS': ('LOẠI', 'Loại — đỉnh chu kỳ'),
           'NAB': ('THEO DÕI', 'Chưa đạt mức 2 — bear −18%, chưa có số nhóm 2'), 'PVT': ('LOẠI', 'Loại — đỉnh cước'),
           'VIB': ('THEO DÕI', 'Chưa đạt mức 2 — nợ xấu +1.550 tỷ Q3, bao phủ giảm'),
           'ANV': ('LOẠI', 'Loại — LN giảm'),
           'HPG': ('LOẠI', 'Loại — động cơ 2026 đã chạy hết'),
           'TNG': ('THEO DÕI', 'Chưa đạt mức 2 — CFO/LN 0,14, bear −25%'),
           'VRE': ('LOẠI', 'Loại — CFO âm'),
           'BMP': ('LOẠI', 'Loại — không tăng trưởng'),
           'CSV': ('LOẠI', 'Loại — đỉnh'),
           'DPG': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +2%'),
           'MSN': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng (bỏ vonfram) −19%'),
           'PVP': ('LOẠI', 'Loại — đỉnh cước'),
           'HHV': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +1%, bear −16%'),
           'PAN': ('LOẠI', 'Loại — lãi 2026 phồng do thoái vốn'),
           'REE': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +13%, Q3 có lãi thoái vốn'),
           'POW': ('LOẠI', 'Loại — lãi 2026 có khoản một lần'),
           'DPR': ('LOẠI', 'Loại — đỉnh giá cao su'),
           'VGS': ('LOẠI', 'Loại — tiền về âm, LN 2027 giảm'),
           'VHC': ('LOẠI', 'Loại — LN giảm, tiền về yếu'),
           'CTD': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng −6%'),
           'MZG': ('THEO DÕI', 'Chưa đạt mức 2 — phát hành thêm 300 tỷ, bear −29%'),
           'TCM': ('LOẠI', 'Loại — LN giảm'),
           'VCG': ('LOẠI', 'Loại — LN giảm, tiền âm'),
           'BVH': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +6%, bear −7%'),
           'HDG': ('LOẠI', 'Loại — LN giảm, upside mỏng'),
           'KSB': ('LOẠI', 'Loại — đỉnh, tiền âm'),
           'NLG': ('LOẠI', 'Loại — LN sụp, tiền âm'),
           'DXS': ('LOẠI', 'Loại — lỗ 2 quý, tiền âm'),
           'OIL': ('LOẠI', 'Loại — LN 2027 giảm, tiền âm'),
           'GAS': ('LOẠI', 'Loại — lãi đang nhờ giá dầu và hoàn nhập'),
           'SAB': ('LOẠI', 'Loại — tiềm năng thấp'),
           'HVN': ('LOẠI', 'Loại — lãi bất thường, tiềm năng thấp'),
           'PHP': ('LOẠI', 'Loại — tiềm năng thấp, tiền về yếu'),
           'TCB': ('LOẠI', 'Loại — tiềm năng thấp'),
           'PC1': ('LOẠI', 'Loại — tiềm năng thấp'),
           'DCM': ('LOẠI', 'Loại — đỉnh giá phân bón'),
           'DGW': ('LOẠI', 'Loại — đỉnh, tiền về rất yếu'),
           'DRI': ('LOẠI', 'Loại — lãi 2027 giảm'),
           'HAG': ('LOẠI', 'Loại — đỉnh, lãi 2027 giảm mạnh'),
           'MBS': ('LOẠI', 'Loại — tiềm năng thấp'),
           'TV2': ('LOẠI', 'Loại — giá đã hợp lý'),
           'GVR': ('LOẠI', 'Loại — đỉnh, giá đã phản ánh'),
           'PHR': ('LOẠI', 'Loại — đỉnh, giá đã phản ánh'),
           'TCX': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'VEA': ('LOẠI', 'Loại — tiềm năng thấp'),
           'VHM': ('LOẠI', 'Loại — lãi 2027 giảm mạnh'),
           'MCH': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'NT2': ('LOẠI', 'Loại — lãi 2027 giảm'),
           'PVS': ('LOẠI', 'Loại — tiềm năng thấp'),
           'BSR': ('LOẠI', 'Loại — đỉnh lọc dầu, giá đã phản ánh'),
           'DBC': ('LOẠI', 'Loại — lãi giảm 2 năm'),
           'DGC': ('LOẠI', 'Loại — lãi giảm, giá đã phản ánh'),
           'OCB': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'VIC': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'GMD': ('LOẠI', 'Loại — lãi 2027 giảm, tiềm năng thấp'),
           'KLB': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'VSC': ('LOẠI', 'Loại — lãi giảm, tiềm năng thấp'),
           'KDC': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'ABB': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'LPB': ('LOẠI', 'Loại — giá đã phản ánh'),
           'NVL': ('LOẠI', 'Loại — tiền âm, tiềm năng thấp'),
           'SSI': ('LOẠI', 'Loại — giá đã phản ánh'),
           'VC3': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'DIG': ('LOẠI', 'Loại — lãi giảm 2 năm'),
           'DPM': ('LOẠI', 'Loại — đỉnh giá phân bón'),
           'FRT': ('LOẠI', 'Loại — giá đã phản ánh, tiền âm'),
           'MVN': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'PLX': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'PVD': ('LOẠI', 'Loại — lãi giảm, giá đã phản ánh'),
           'BID': ('LOẠI', 'Loại — giá đã phản ánh'),
           'CDC': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'DXG': ('LOẠI', 'Loại — tiền âm, giá đã phản ánh'),
           'EIB': ('LOẠI', 'Loại — lãi trên vốn quá thấp'),
           'HSG': ('LOẠI', 'Loại — tiềm năng thấp, tiền về yếu'),
           'KDH': ('LOẠI', 'Loại — lãi 2027 giảm mạnh'),
           'MSR': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'NKG': ('LOẠI', 'Loại — tiềm năng thấp'),
           'SHS': ('LOẠI', 'Loại — lãi giảm, tiền âm'),
           'SZC': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'VND': ('LOẠI', 'Loại — tiềm năng thấp'),
           'GEX': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'HDB': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'KBC': ('LOẠI', 'Loại — tiền âm, tiềm năng thấp'),
           'OPC': ('LOẠI', 'Loại — giá đã phản ánh'),
           'BVS': ('LOẠI', 'Loại — lãi giảm, giá đã phản ánh'),
           'LGC': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'SHI': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'TIG': ('LOẠI', 'Loại — lãi sụp'),
           'VFS': ('LOẠI', 'Loại — tiềm năng thấp'),
           'VJC': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'VTZ': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'EVF': ('LOẠI', 'Loại — lãi trên vốn thấp'),
           'IJC': ('LOẠI', 'Loại — lãi giảm, tiền âm'),
           'MSB': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'SJS': ('LOẠI', 'Loại — lãi phồng, giá cao'),
           'HHS': ('LOẠI', 'Loại — lãi sụp, tiền âm'),
           'NAF': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'ORS': ('LOẠI', 'Loại — tiền âm, giá cao'),
           'SAM': ('LOẠI', 'Loại — tiềm năng thấp, tiền âm'),
           'TAL': ('LOẠI', 'Loại — giá đã phản ánh'),
           'FTS': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'KHG': ('LOẠI', 'Loại — tiền âm, giá đã phản ánh'),
           'PET': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'SSB': ('LOẠI', 'Loại — lãi trên vốn thấp'),
           'STB': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'BAF': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'BCM': ('LOẠI', 'Loại — tiền âm, giá đã phản ánh'),
           'BSI': ('LOẠI', 'Loại — tiền âm, tiềm năng thấp'),
           'DSE': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'HCM': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'HUT': ('LOẠI', 'Loại — lãi giảm, tiền âm'),
           'VTP': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'VCI': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'KOS': ('LOẠI', 'Loại — lãi rất nhỏ, giá cao'),
           'SBT': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'TCH': ('LOẠI', 'Loại — lãi 2027 giảm, tiền âm'),
           'CII': ('LOẠI', 'Loại — lãi giảm, tiền âm nhiều'),
           'CTS': ('LOẠI', 'Loại — giá cao hơn giá trị'),
           'HDC': ('LOẠI', 'Loại — lãi giảm, tiền âm'),
           'HNG': ('LOẠI', 'Loại — thua lỗ'),
           'MST': ('LOẠI', 'Loại — giá đã phản ánh'),
           'NVB': ('LOẠI', 'Loại — lãi trên vốn thấp'),
           'PDR': ('LOẠI', 'Loại — lãi giảm mạnh'),
           'PNJ': ('LOẠI', 'Loại — lỗ lớn năm 2026'),
           'VDS': ('LOẠI', 'Loại — thua lỗ'),
           'VIX': ('LOẠI', 'Loại — lãi giảm mạnh, tiền âm'),
           'VPL': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều'),
           'MWG': ('THEO DÕI', 'Chưa đạt mức 2 — thận trọng +11%, CFO/LN 0,22'),
           'VNM': ('THEO DÕI', 'Chưa đạt mức 2 — base +5%, bear −25%'),
           'CEO': ('LOẠI', 'Loại — giá cao hơn giá trị, tiền âm'),
           'DCL': ('LOẠI', 'Loại — thua lỗ'),
           'HHP': ('LOẠI', 'Loại — tiềm năng thấp'),
           'VPI': ('LOẠI', 'Loại — giá cao hơn giá trị nhiều')}


def xep(R, k, d):
    if R['ma'] in KET_TAY:
        return KET_TAY[R['ma']][0]
    if R['ma'] in DIEM_TAY and DIEM_TAY[R['ma']] >= 60:
        return 'SẴN SÀNG (Tầm soát tay)'
    if k['up'] is None or k['up'] < 0.15:
        return 'LOẠI'
    if any(m == 'do' for m, _ in k['co']) or k['xu'] < -0.3:
        return 'THEO DÕI'
    return 'ỨNG VIÊN' if d >= 50 else 'THEO DÕI'


def chay(sang_p=None, facts=None):
    SG = (json.load(open(sang_p, encoding='utf-8')).get('ma') or {}) if sang_p and os.path.exists(sang_p) else {}
    out = []
    for ma, R in _bc().items():
        sg = SG.get(ma)
        k = kiem(R, sg, facts)
        d, tp = diem_may(R, k, sg)
        out.append(dict(ma=ma, ten=R['ten'], nganh=R['nganh'], gia=R['gia_tham_chieu'],
                        co_so=None if k['up'] is None else R['dinh_gia']['co_so']['gia'], tiem_nang=k['up'], xau=k['xu'],
                        diem_may=d, thanh_phan=tp, diem_tay=DIEM_TAY.get(ma), xep_loai=xep(R, k, d), ket_tay=(KET_TAY.get(ma) or (None, None))[1],
                        co_do=[t for m, t in k['co'] if m == 'do'], co_vang=[t for m, t in k['co'] if m == 'vang'],
                        trong_sang=bool(sg), tay=os.path.exists(os.path.join(GOC, 'phan_tich', 'giai_ngan', ma + '.md'))))
    thu = {'SẴN SÀNG': 0, 'ỨNG VIÊN': 1, 'THEO DÕI': 2, 'LOẠI': 3}
    out.sort(key=lambda x: (thu[x['xep_loai'].split(' (')[0]], -(x['diem_tay'] or x['diem_may']), x['ma']))
    gd = os.path.join(GOC, 'phan_tich', 'giai_ngan')
    json.dump(dict(ngay='2026-12-13', ghi='Tham khảo — không phải phiếu chấm V4, không đổi luật vào lệnh.', ma=out),
              open(os.path.join(gd, 'tam_soat_150.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def md(out):
    from collections import Counter
    n = Counter(x['xep_loai'] for x in out)
    L = ['# Sàng lọc máy — rổ 150 mã (tham khảo, 13/12/2026; chưa đọc BCTC gốc — mã TAY đã Tầm soát tay)', '',
         '**Bản tham khảo nội bộ.** Không phải phiếu chấm V4, không ghi port-data, không đổi luật vào lệnh.',
         'Điểm máy dùng thang V4 (30/25/20/15/10) với công thức cố định trong `mo_hinh/tam_soat_150.py`, chỉ để xếp hạng.',
         'Chỉ Tầm soát tay mới đưa một mã thành READY.', '',
         '| Xếp loại | Số mã | Nghĩa |', '|---|---|---|',
         f"| SẴN SÀNG (Tầm soát tay) | {n['SẴN SÀNG (Tầm soát tay)']} | Đã Tầm soát tay, CONFIRMED |",
         f"| ỨNG VIÊN | {n['ỨNG VIÊN']} | Tiềm năng ≥ +15%, kịch bản xấu ≥ −30%, không cờ đỏ, điểm máy ≥ 50: đáng làm Tầm soát tay tiếp |",
         f"| THEO DÕI | {n['THEO DÕI']} | Tiềm năng ≥ +15% nhưng có cờ đỏ, kịch bản xấu sâu hoặc điểm thấp |",
         f"| LOẠI | {n['LOẠI']} | Tiềm năng dưới +15% hoặc không định giá |", '',
         '## Ứng viên và theo dõi', '',
         '| # | Mã | Ngành | Tiềm năng | Xấu | Điểm máy | Xếp loại | Cờ |', '|---|---|---|---|---|---|---|---|']
    i = 0
    for x in out:
        if x['xep_loai'] == 'LOẠI': continue
        i += 1
        co = '; '.join(['🔴 ' + c for c in x['co_do']] + x['co_vang'][:2]) or '—'
        dm = f"{x['diem_tay']} (tay)" if x['diem_tay'] else str(x['diem_may'])
        L.append(f"| {i} | **{x['ma']}** | {x['nganh']} | {pc(x['tiem_nang'])} | {pc(x['xau'])} | {dm} | {x['xep_loai']} | {co} |")
    do = [x for x in out if x['co_do']]
    L += ['', f'## Cờ đỏ số liệu ({len(do)} mã)', '']
    L += [f"- **{x['ma']}** ({x['xep_loai']}): " + '; '.join(x['co_do']) for x in do]
    L += ['', '## Loại (tiềm năng < +15% hoặc không định giá)', '',
          ', '.join(f"{x['ma']} ({pc(x['tiem_nang']) if x['tiem_nang'] is not None else 'KĐG'})" for x in out if x['xep_loai'] == 'LOẠI')]
    L += ['', '## Công thức điểm máy', '',
          '- **Catalyst (30):** 4 + 4 × số catalyst có mốc (tối đa 2); −3 nếu máy cờ đỉnh chu kỳ; mã đông người chặn 12.',
          '- **Bằng chứng (25):** 12 nếu có đủ 8 quý BCTC trong kho, 6 nếu thiếu; −3 mỗi cờ đỏ. Chưa đọc BCTC gốc nên không vượt PARTIAL.',
          '- **Định giá (20):** 20 × (tiềm năng + 5%) / 65%; chặn 14 nếu kịch bản xấu < −15%, chặn 10 nếu < −30%.',
          '- **Chất lượng (15):** ROE ≥20% được 9, 15–20% được 7, 10–15% được 5, còn lại 2. Cộng tiền về/LN: ≥0,8 được +4, ≥0,3 được +2. Ngân hàng cộng +3.',
          '- **Thời điểm (10):** trần thế nền máy sàng V4; mã ngoài rổ 120 của máy sàng tính 3.']
    open(os.path.join(GOC, 'phan_tich', 'giai_ngan', 'TAM_SOAT_150.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')




# ============================================================ HỒ SƠ A–F TỪNG MÃ (nội bộ, tham khảo)
REVIEW_QUY = '2027-02-15'       # review theo quý: sau BCTC Q4/2026; quý sau làm lại toàn bộ
KL = {'SẴN SÀNG (Tầm soát tay)': 'CONFIRMED', 'ỨNG VIÊN': 'CONDITIONAL', 'THEO DÕI': 'INSUFFICIENT_EVIDENCE', 'LOẠI': 'REJECTED'}


def _mang(R):
    T = R.get('trang2') or {}
    out = []
    for blk in ((T.get('du_phong_mang') or {}).get('nhom') or []):
        for d in blk.get('dong', []):
            out.append(f"{d['ten']} {' / '.join('—' if v is None else f1(v, 1) if isinstance(v, float) and abs(v) < 100 else f0(v) for v in d['gt'])}")
    return out


def ho_so(R, x, k):
    ma, dg, p = R['ma'], R['dinh_gia'], R['gia_tham_chieu']
    S = _sl(ma)
    L = R.get('lop_nsi') or {}
    # A — audit
    a = [f"Kỳ số liệu {R.get('ky_so_lieu')} (kho facts NSI, nguồn Vietcap — thứ cấp, chưa đọc BCTC gốc → PARTIAL)."]
    q = _quy(R)
    if q:
        a.append(f'LN cổ đông 9T {f0(q[0])} tỷ (cùng kỳ {f0(q[1])}), Q3 {f0(q[2])} (cùng kỳ {f0(q[3])}), Q4/2025 {f0(q[4])}.')
    if k['eps']:
        a.append(f"EPS công bố / (LN/cp): 4 quý {f1(k['eps']['quy'], 2)}, năm {', '.join(f1(v, 2) for v in k['eps']['nam']) or '—'}.")
    if k['cfo_ln'] is not None:
        a.append(f"CFO 4 quý / LN 4 quý = {f1(k['cfo_ln'], 2)}.")
    if S.get('roe_ttm') is not None:
        a.append(f"ROE 4 quý {f1(S['roe_ttm'] * 100)}%.")
    a.append('Cờ: ' + ('; '.join(('ĐỎ: ' if m == 'do' else '') + t for m, t in k['co']) if k['co'] else 'không có') + '.')
    # B — động cơ lợi nhuận
    b = []
    for d in (R.get('du_phong') or {}).get('dong', []):
        if d['ten'] in ('Doanh thu (tỷ)', 'Biên gộp (%)', 'LN cổ đông (tỷ)', 'Tổng thu nhập HĐ (tỷ)', 'Chi phí dự phòng (tỷ)', 'ROE (%)'):
            b.append(f"{d['ten']} {' / '.join('—' if v is None else f1(v) if d.get('dv') == '%' else f0(v) for v in d['gt'])} ({'/'.join(R['du_phong']['cot'])})")
    b += _mang(R)[:6]
    b += [f"{ld['tieu_de']}: {ld['noi_dung']} [{ld.get('nguon', '')}]" for ld in (R.get('luan_diem') or [])[:3]]
    if L.get('bay_dinh'): b.append('Bẫy đỉnh: ' + L['bay_dinh'])
    # C — catalyst stress
    c = []
    for ct in R.get('catalyst') or []:
        c.append(f"[{ct['loai']}] {ct['thoi_diem']} — {ct['tieu_de']}: {ct.get('noi_dung', '')} Tác động {ct.get('tac_dong', '—')} {ct.get('tac_dong_ghi', '')}. Theo dõi: {ct.get('theo_doi', '—')}.")
    c.append('Nếu trễ 6–12 tháng: giá trị dựa trên LN 2027E nên catalyst trễ làm dời thời điểm, không đổi giá trị cơ sở, trừ catalyst đã tính vào LN 2027E.')
    # D — định giá
    if dg.get('khong_dinh_gia'):
        d_ = [dg['khong_dinh_gia']]
    else:
        d_ = [dg.get('phuong_phap', ''),
              ' / '.join(f"{t} {ngh(dg[kk]['gia'])} ({pc(dg[kk]['gia'] / p - 1)}, hệ số {f1(dg[kk]['pe'], 2)})" for t, kk in (('xấu', 'xau'), ('cơ sở', 'co_so'), ('tốt', 'tot')))]
        laPB = 'P/B' in dg.get('phuong_phap', '')
        h = ('pb' if laPB else 'pe')
        if S.get(h + '_nay'): d_.append(f"{'P/B' if laPB else 'P/E'} hiện {f1(S[h + '_nay'], 2)}, p10 {f1(S.get(h + '_p10'), 2)}, trung vị {f1(S.get(h + '_tv'), 2)}.")
        for dn in ((R.get('trang2') or {}).get('do_nhay') or []):
            d_.append(f"Độ nhạy: {dn['bien']} ↔ ±{ngh(dn['gt'])} nghìn/cp.")
        if dg.get('ctck'): d_.append(f"CTCK ({dg['ctck']['so']}): {ngh(dg['ctck']['thap'])}–{ngh(dg['ctck']['cao'])} nghìn — {dg['ctck'].get('ghi', '')}.")
    # E — bear case
    e = [f"Kịch bản xấu: {ngh(dg['xau']['gia'])} nghìn ({pc(dg['xau']['gia'] / p - 1)})." if not dg.get('khong_dinh_gia') else 'Không định giá.']
    K5 = L.get('khau5') or {}
    for t, kk in (('Kỳ vọng ngầm', 'ky_vong_ngam'), ('Ai đang bán', 'nguoi_ban'), ('Tin xấu kế tiếp', 'tin_xau_ke_tiep'), ('Phép thử', 'phep_thu')):
        if K5.get(kk): e.append(f'{t}: {K5[kk]}')
    rr = [ct for ct in R.get('catalyst') or [] if ct['loai'] in ('rui_ro', 'hai_chieu')]
    e += [f"Rủi ro: {ct['tieu_de']} — {ct.get('noi_dung', '')}" for ct in rr]
    e.append('Xác nhận bear (làm lại / loại): ' + ' | '.join(L.get('sai_khi') or ['—']))
    for dk in L.get('bon_dk') or []:
        e.append(f"4ĐK — {dk['dk']}: {dk['kq']} ({dk['gt']})")
    # F — kết luận
    kl = KL[x['xep_loai']]
    f = [f"{x['xep_loai']} → {kl} (tham khảo). Điểm máy {x['diem_may']}/100 ({', '.join(f'{kk} {v}' for kk, v in x['thanh_phan'].items())})"
         + (f"; điểm tay {x['diem_tay']}" if x['diem_tay'] else '') + '.']
    if kl == 'CONDITIONAL':
        f.append('Đủ điều kiện làm Tầm soát tay: đọc BCTC gốc + thuyết minh, viết phiếu chấm V4. Chưa giải ngân trước khi có Tầm soát tay CONFIRMED.')
    elif kl == 'INSUFFICIENT_EVIDENCE':
        f.append('Tiềm năng đủ nhưng chưa đủ sạch để Tầm soát tay: ' + ('; '.join(x['co_do'] + x['co_vang'][:2]) or f"điểm máy {x['diem_may']} < 50") + '.')
    elif kl == 'REJECTED':
        f.append('Không giải ngân: ' + ('không định giá' if x['tiem_nang'] is None else f"tiềm năng cơ sở {pc(x['tiem_nang'])} < +15%") + '.')
    f.append(f'Review quý: sau BCTC Q4/2026, chậm nhất {REVIEW_QUY}. Làm lại sớm nếu: ' + ((L.get('sai_khi') or ['—'])[0]))
    MU = (('A', 'audit_du_lieu', a), ('B', 'kinh_doanh_tai_chinh', b), ('C', 'catalyst_stress', c), ('D', 'dinh_gia', d_), ('E', 'bear_case', e), ('F', 'ket_luan', f))
    return dict(ma=ma, ten=R['ten'], nganh=R['nganh'], ngay='2026-12-13', loai='may_tham_khao', ket_luan=kl, xep_loai=x['xep_loai'],
                diem_may=x['diem_may'], thanh_phan=x['thanh_phan'], diem_tay=x['diem_tay'], review_tiep=REVIEW_QUY,
                gia=p, co_so=x['co_so'], tiem_nang=x['tiem_nang'], xau=x['xau'],
                muc={kk: dict(ma_muc=m, noi_dung=v) for m, kk, v in MU},
                ghi='Hồ sơ máy dựng từ báo cáo Phân tích + kho BCTC + máy sàng V4. Tham khảo — không ghi port-data, không đổi luật vào lệnh.'
                    + (' Bản Tầm soát tay: phan_tich/giai_ngan/' + ma + '.md' if os.path.exists(os.path.join(GOC, 'phan_tich', 'giai_ngan', ma + '.md')) else ''))


def ghi_ho_so(out, sang_p=None, facts=None):
    SG = (json.load(open(sang_p, encoding='utf-8')).get('ma') or {}) if sang_p and os.path.exists(sang_p) else {}
    d = os.path.join(GOC, 'phan_tich', 'giai_ngan', 'tam_soat')
    os.makedirs(d, exist_ok=True)
    B = _bc()
    for x in out:
        R = B[x['ma']]
        h = ho_so(R, x, kiem(R, SG.get(x['ma']), facts))
        json.dump(h, open(os.path.join(d, f"{x['ma']}.json"), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return len(out)


if __name__ == '__main__':
    sp, fa = (sys.argv[1] if len(sys.argv) > 1 else None), (sys.argv[2] if len(sys.argv) > 2 else None)
    out = chay(sp, fa)
    md(out)
    print('hồ sơ:', ghi_ho_so(out, sp, fa))
    from collections import Counter
    print(Counter(x['xep_loai'] for x in out))
