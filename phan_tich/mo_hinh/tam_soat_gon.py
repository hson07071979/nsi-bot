# -*- coding: utf-8 -*-
"""Bản BRIEF cho khách hàng theo khung Tầm soát A–F (Claude, 13/12/2026, anh Sơn duyệt khung CTG).

Anh Sơn: "cái này [bản Tầm soát đầy đủ] lưu vào code thôi, còn cái hiển thị trên trang KH thì brief nhưng
vẫn đầy đủ các ý chính, coi nhà đầu tư như người không biết nhiều về tài chính".

Nên:
  * phan_tich/bao_cao/<MÃ>.json  giữ NGUYÊN luận điểm chi tiết (nội bộ, trong code).
  * phan_tich/giai_ngan/<MÃ>.md  bản Tầm soát đầy đủ của mã được chọn giải ngân (nội bộ).
  * Lúc build trang (phan_tich.py), ban_kh(R) thay luan_diem bằng 6 câu hỏi dễ hiểu:
      A  Số liệu có đáng tin không?        — máy: đối chiếu BCTC, tiền thật về, lợi nhuận có "đỡ" không
      B  Công ty kiếm tiền thế nào?         — máy (từ bảng dự phóng) hoặc viết tay
      C  Điều gì có thể đẩy giá lên, khi nào? — máy (từ bảng catalyst) hoặc viết tay
      D  Giá đang đắt hay rẻ?               — máy: so với chính nó trong quá khứ, ba kịch bản
      E  Nếu mọi chuyện xấu đi?             — máy (kịch bản xấu + rủi ro) hoặc viết tay
      F  Tóm lại                             — máy hoặc viết tay; luôn kèm mốc xem lại
    Mỗi ý 2–4 câu, thuật ngữ nào dùng thì giải nghĩa ngay trong câu. Không bịa số: mọi con số lấy từ báo cáo
    hoặc kho BCTC (so_lieu). Phần viết tay ở phan_tich/mo_hinh/tam_soat/ts_*.py:
      TS[mã] = dict(B=(so, nhan, tieu_de, noi_dung), C=(...), E=(...), F=(...))   — mục nào thiếu thì máy viết.

Chạy thử: python phan_tich/mo_hinh/tam_soat_gon.py CTG MWG   (in bản brief, không ghi file)"""
import json, os, glob, importlib, sys, re, copy

HERE = os.path.dirname(os.path.abspath(__file__))
HOI = dict(A='Số liệu có đáng tin không?', B='Công ty kiếm tiền thế nào?', C='Điều gì có thể đẩy giá lên, khi nào?',
           D='Giá đang đắt hay rẻ?', E='Nếu mọi chuyện xấu đi?', F='Tóm lại')
_TS = None


def f0(x):
    return '—' if x is None else f'{x:,.0f}'.replace(',', '.')


def f1(x, n=1):
    if x is None: return '—'
    s = f'{x:,.{n}f}'
    return s.replace(',', '#').replace('.', ',').replace('#', '.')


def pc(x, n=0):
    if x is None: return '—'
    return ('+' if x >= 0 else '−') + f1(abs(x) * 100, n) + '%'


def ngh(v):
    return f1(v / 1000, 1)


def TS():
    global _TS
    if _TS is None:
        _TS = {}
        d = os.path.join(HERE, 'tam_soat')
        if os.path.isdir(d):
            if HERE not in sys.path: sys.path.insert(0, HERE)
            for f in sorted(glob.glob(os.path.join(d, 'ts_*.py'))):
                _TS.update(getattr(importlib.import_module('tam_soat.' + os.path.basename(f)[:-3]), 'TS', {}))
    return _TS


def _g(a, c):
    return None if a is None or c is None or c <= 0 else a / c - 1


def _sl(ma):
    p = os.path.join(HERE, 'so_lieu', f'{ma}.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def _dong(R, *ten):
    for d in R.get('du_phong', {}).get('dong', []):
        if any(d['ten'].startswith(t) for t in ten):
            return d['gt']
    return None


def _cot(R, nam):
    c = R.get('du_phong', {}).get('cot', [])
    for i, x in enumerate(c):
        if x.startswith(nam): return i
    return None


def _nh(R):
    return 'nii' in _sl(R['ma']) or 'P/B' in R['dinh_gia'].get('phuong_phap', '') and _dong(R, 'Chi phí dự phòng') is not None


def _tang(x):
    if x is None: return ''
    if x >= 0.005: return f'tăng {pc(x)[1:]}'
    if x <= -0.005: return f'giảm {pc(x)[1:]}'
    return 'đi ngang'


def _lai(v):
    return f'lãi {f0(v)} tỷ' if v >= 0 else f'lỗ {f0(-v)} tỷ'


def _bd(a, c):
    """Mô tả thay đổi a so với c (cả khi âm)."""
    if a is None or c is None: return ''
    if a < 0 <= c: return 'chuyển sang lỗ'
    if c < 0 <= a: return 'từ lỗ sang lãi'
    if a < 0 and c < 0: return 'lỗ ít hơn' if a > c else 'lỗ nhiều hơn'
    return _tang(_g(a, c))


def _quy(R):
    """(9T, 9T cùng kỳ, Q3, Q3 cùng kỳ, Q4/2025) từ kho BCTC; None nếu thiếu."""
    lnm = _sl(R['ma']).get('lnm') or []
    if len(lnm) == 8 and None not in lnm:
        return sum(lnm[5:]), sum(lnm[1:4]), lnm[7], lnm[3], lnm[4]
    return None


# ---------------------------------------------------------------- A
def muc_A(R):
    S, q = _sl(R['ma']), _quy(R)
    nh = _nh(R)
    ck = 'chứng khoán' in R.get('nganh', '').lower()
    ln26 = _dong(R, 'LN cổ đông')
    i26 = _cot(R, '2026')
    co, cau = [], []
    if q:
        t9, t9c, q3, q3c, q4c = q
        g9 = _g(t9, t9c)
        b9, b3 = _bd(t9, t9c), _bd(q3, q3c)
        cau.append(f'Theo báo cáo tài chính đến quý 3/2026, 9 tháng {_lai(t9)}' + (f' ({b9} so với cùng kỳ)' if b9 else '') +
                   f'; riêng quý 3 {_lai(q3)}' + (f' ({b3})' if b3 else '') + '.')
        so, nhan = (pc(g9), 'lãi 9 tháng so cùng kỳ') if g9 is not None and t9 >= 0 else (('−' if t9 < 0 else '') + f0(abs(t9)), 'tỷ lỗ 9 tháng' if t9 < 0 else 'tỷ lãi 9 tháng')
        if ln26 and i26 is not None and ln26[i26] is not None:
            q4 = ln26[i26] - t9
            tb = t9 / 3
            if tb > 0 and q4 > 1.5 * tb:
                co.append(f'kịch bản cần quý 4 lãi ~{f0(q4)} tỷ, cao hơn hẳn nhịp 3 quý đầu (~{f0(tb)} tỷ/quý)')
    else:
        so, nhan = '—', 'lãi 9 tháng'
        cau.append('Kho số liệu thiếu chuỗi lợi nhuận theo quý — dùng số trong báo cáo.')
    if nh:
        dp = S.get('dp') or []
        if len(dp) == 8 and None not in dp and sum(dp[1:4]) > 0:
            g = _g(sum(dp[5:]), sum(dp[1:4]))
            cau.append(f'Tiền ngân hàng để riêng phòng nợ khó đòi 9 tháng {f0(sum(dp[5:]))} tỷ ({_tang(g)}).')
            if g is not None and g < -0.2:
                co.append('lãi được đỡ một phần nhờ để riêng ít tiền phòng nợ xấu hơn')
        if S.get('roe_ttm') is not None:
            cau.append(f'Mỗi 100 đồng vốn cổ đông đang lãi ~{f1(S["roe_ttm"] * 100, 0)} đồng/năm.')
    elif ck:
        cau.append('Với công ty chứng khoán, dòng tiền chạy theo dư nợ cho vay ký quỹ nên không dùng để kiểm lợi nhuận.')
    else:
        cfo = [v for v in (S.get('cfo') or [])[-4:] if v is not None]
        if len(cfo) == 4 and S.get('ln_ttm') and S['ln_ttm'] > 0:
            r = sum(cfo) / S['ln_ttm']
            if r >= 0.8:
                cau.append(f'Tiền thật thu về từ kinh doanh 4 quý gần nhất bằng {f1(r, 1)} lần lợi nhuận — lãi trên sổ đã về thành tiền.')
            elif r >= 0.3:
                cau.append(f'Tiền thật thu về từ kinh doanh mới bằng {f1(r, 1)} lần lợi nhuận — một phần lãi còn nằm ở hàng tồn kho, khoản phải thu.')
            else:
                cau.append(f'Tiền thật thu về từ kinh doanh chỉ bằng {f1(max(r, 0), 1)} lần lợi nhuận — lãi trên sổ chưa thành tiền.')
                co.append('tiền thu về yếu so với lợi nhuận')
        kh, lntt = _dong(R, 'Tài chính, liên kết, khác'), _dong(R, 'LNTT')
        if kh and lntt and i26 is not None and lntt[i26] and lntt[i26] > 0 and kh[i26] is not None and kh[i26] / lntt[i26] > 0.4:
            co.append(f'khoảng {f0(kh[i26] / lntt[i26] * 100)}% lợi nhuận 2026 đến từ tiền gửi, công ty liên kết, khoản khác — không phải việc kinh doanh chính')
    if ln26 and i26 is not None and ln26[i26] is not None and ln26[i26] <= 0:
        co.append('dự kiến cả năm 2026 lỗ')
    if co:
        cau.append('Cần lưu ý: ' + '; '.join(co) + '.')
        td = 'Số khớp báo cáo, nhưng có điểm cần lưu ý'
    else:
        cau.append('Không thấy dấu hiệu bất thường trong số liệu.')
        td = 'Số khớp báo cáo tài chính, chưa thấy điểm bất thường'
    return dict(muc='A', hoi=HOI['A'], so=so, nhan=nhan, tieu_de=td, noi_dung=' '.join(cau), nguon='BCTC hợp nhất · NSI đối chiếu')


# ---------------------------------------------------------------- B
def muc_B(R):
    nh = _nh(R)
    ln = _dong(R, 'LN cổ đông')
    cot = R['du_phong']['cot']
    i5, i6, i7 = _cot(R, '2025'), _cot(R, '2026'), _cot(R, '2027')
    cau = []
    dt = _dong(R, 'Tổng thu nhập HĐ') if nh else _dong(R, 'Doanh thu')
    bg = None if nh else _dong(R, 'Biên gộp')
    if dt and i6 is not None and i5 is not None and dt[i5] and dt[i6]:
        cau.append(('Tổng thu nhập từ cho vay và dịch vụ' if nh else 'Doanh thu') + f' năm 2026 ước {f0(dt[i6])} tỷ ({_tang(_g(dt[i6], dt[i5]))} so với 2025).')
    if bg and i6 is not None and i5 is not None and bg[i5] is not None and bg[i6] is not None:
        d = bg[i6] - bg[i5]
        cau.append(f'Cứ 100 đồng bán hàng giữ lại ~{f1(bg[i6], 0)} đồng sau giá vốn' + (f' (năm 2025: {f1(bg[i5], 0)})' if abs(d) >= 0.5 else '') + '.')
    if ln and i6 is not None and ln[i6] is not None:
        s = f'Năm 2026 công ty ước {_lai(ln[i6])} (phần của cổ đông)'
        if i5 is not None and ln[i5] is not None and _bd(ln[i6], ln[i5]): s += f' ({_bd(ln[i6], ln[i5])} so với 2025)'
        if i7 is not None and ln[i7] is not None:
            s += f'; kịch bản cơ sở năm 2027 {_lai(ln[i7])}' + (f' ({_bd(ln[i7], ln[i6])})' if _bd(ln[i7], ln[i6]) else '')
        cau.append(s + '.')
    g7 = _g(ln[i7], ln[i6]) if ln and i6 is not None and i7 is not None else None
    if ln and i7 is not None and ln[i7] is not None and ln[i7] <= 0:
        td = 'Vẫn dự kiến lỗ năm 2027'
    elif ln and i6 is not None and i7 is not None and ln[i6] is not None and ln[i6] <= 0 < (ln[i7] or 0):
        td = 'Dự kiến có lãi trở lại năm 2027'
    elif g7 is None:
        td = 'Lợi nhuận chưa ổn định'
    elif g7 >= 0.15:
        td = 'Lợi nhuận dự kiến còn tăng mạnh năm 2027'
    elif g7 >= 0.03:
        td = 'Lợi nhuận dự kiến tăng vừa phải năm 2027'
    elif g7 > -0.03:
        td = 'Lợi nhuận dự kiến đi ngang năm 2027'
    else:
        td = 'Lợi nhuận dự kiến giảm năm 2027'
    bay = (R.get('lop_nsi') or {}).get('bay_dinh') or ''
    if re.match(r'(Đúng bẫy đỉnh|Có yếu tố đỉnh|Lợi nhuận 2026 có quý đỉnh)', bay):
        cau.append('Năm 2026 có phần lãi từ đỉnh chu kỳ, không lặp lại đều đặn.')
    v7 = ln[i7] if ln and i7 is not None else None
    so, nhan = (pc(g7), 'lãi 2027 so 2026 (cơ sở)') if g7 is not None and v7 > 0 else \
        ((('−' if v7 < 0 else '') + f0(abs(v7)), 'tỷ lợi nhuận 2027 (cơ sở)') if v7 is not None else ('—', 'lợi nhuận 2027'))
    return dict(muc='B', hoi=HOI['B'], so=so, nhan=nhan, tieu_de=td,
                noi_dung=' '.join(cau), nguon='BCTC · dự phóng NSI')


# ---------------------------------------------------------------- C
_RAC = re.compile(r'mô hình|làm lại|NSI', re.I)


def _thuong(s):
    """Hạ chữ đầu, trừ viết tắt (BHX, LDR, CTCK)."""
    return s[0].lower() + s[1:] if len(s) > 1 and not s[1].isupper() else s


def _gon(s, n=2):
    cau = [c for c in re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-ỸĐ])', (s or '').strip()) if c and not _RAC.search(c)]
    return ' '.join(cau[:n]).strip()


def muc_C(R):
    cats = R.get('catalyst') or []
    q = _quy(R)
    ln = _dong(R, 'LN cổ đông'); i6 = _cot(R, '2026')
    cau = []
    tot = [c for c in cats if c.get('loai') == 'catalyst']
    if tot:
        for c in tot[:2]:
            nd = _gon(c.get('noi_dung'), 1)
            cau.append(f'{c["thoi_diem"]}: {c["tieu_de"]}' + (f' — {_thuong(nd)}' if nd else '') + ('' if (nd or c['tieu_de']).endswith('.') else '.'))
        so, nhan, td = tot[0]['thoi_diem'], 'mốc gần nhất', 'Có động lực cụ thể, có mốc thời gian'
    else:
        so, nhan, td = '1/2027', 'mốc gần nhất', 'Chưa có động lực riêng — chờ kết quả kinh doanh'
    if q and ln and i6 is not None and ln[i6] is not None:
        q4 = ln[i6] - q[0]
        cau.append(f'Mốc kiểm chứng gần nhất: kết quả quý 4 (cuối 1/2027) — để kịch bản cơ sở đúng, quý 4 cần lãi khoảng {f0(q4)} tỷ (quý 4/2025: {f0(q[4])} tỷ).')
    if tot:
        cau.append('Nếu các động lực này đến chậm 6–12 tháng, giá trị hợp lý chưa mất nhưng thời gian chờ dài ra.')
    return dict(muc='C', hoi=HOI['C'], so=so, nhan=nhan, tieu_de=td, noi_dung=' '.join(cau), nguon='NSI tổng hợp')


# ---------------------------------------------------------------- D
def muc_D(R):
    dg, p = R['dinh_gia'], R['gia_tham_chieu']
    if dg.get('khong_dinh_gia'):
        return dict(muc='D', hoi=HOI['D'], so='—', nhan='chưa định giá', tieu_de='Chưa định giá được', noi_dung=dg['khong_dinh_gia'], nguon='NSI')
    S = _sl(R['ma'])
    laPB = 'P/B' in dg.get('phuong_phap', '')
    x, c, t = dg['xau'], dg['co_so'], dg['tot']
    up = c['gia'] / p - 1
    cau = []
    if laPB:
        nay, p10, tv = S.get('pb_nay'), S.get('pb_p10'), S.get('pb_tv')
        if nay and tv:
            cau.append(f'Giá hiện bằng {f1(nay, 2)} lần giá trị sổ sách (tài sản ròng) mỗi cổ phiếu; vài năm qua thường là {f1(tv, 2)} lần, lúc rẻ nhất ~{f1(p10, 2)} lần.')
    else:
        nay, p10, tv = S.get('pe_nay'), S.get('pe_p10'), S.get('pe_tv')
        if nay and tv:
            cau.append(f'Giá hiện bằng ~{f1(nay, 0)} năm lợi nhuận; vài năm qua thường là {f1(tv, 0)} năm, lúc rẻ nhất ~{f1(p10, 0)} năm.')
    if nay and tv and up < -0.05 and nay < 0.8 * tv:
        td = 'Rẻ so với quá khứ, nhưng lợi nhuận hiện tại không đỡ được giá'
    elif nay and tv:
        td = 'Đang ở vùng rẻ nhất vài năm qua' if p10 and nay <= 1.05 * p10 else 'Rẻ hơn hẳn mức thường thấy' if nay < 0.8 * tv else ('Đắt hơn mức thường thấy' if nay > 1.2 * tv else 'Gần mức thường thấy')
    else:
        td = 'Định giá theo lợi nhuận dự kiến'
    cau.append(f'NSI tính giá trị hợp lý 12 tháng ~{ngh(c["gia"])} nghìn đ ({pc(up)} so với giá {ngh(p)}); '
               f'nếu xấu {ngh(x["gia"])} nghìn ({pc(x["gia"] / p - 1)}), nếu tốt {ngh(t["gia"])} nghìn ({pc(t["gia"] / p - 1)}).')
    if p > x['gia'] and t['gia'] > p:
        r = (t['gia'] - p) / (p - x['gia'])
        cau.append(f'Phần có thể lời gấp ~{f1(r, 1)} lần phần có thể lỗ.' if r >= 1 else f'Phần có thể lỗ lớn hơn phần có thể lời (tỉ lệ lời/lỗ {f1(r, 1)}).')
    if dg.get('ctck'):
        k = dg['ctck']
        cau.append(f'{k["so"]} công ty chứng khoán khác định giá {ngh(k["thap"])}–{ngh(k["cao"])} nghìn.')
    if laPB and S.get('pb_p10') and c['pe'] < 0.6 * S['pb_p10']:
        cau.append('Kết quả nhạy với lãi suất kỳ vọng — xem như tham khảo.')
    return dict(muc='D', hoi=HOI['D'], so=pc(up), nhan=f'giá trị hợp lý {ngh(c["gia"])} nghìn', tieu_de=td, noi_dung=' '.join(cau), nguon='NSI định giá')


# ---------------------------------------------------------------- E
def muc_E(R):
    dg, p = R['dinh_gia'], R['gia_tham_chieu']
    L = R.get('lop_nsi') or {}
    rr = [c for c in (R.get('catalyst') or []) if c.get('loai') in ('rui_ro', 'hai_chieu') and not c['tieu_de'].startswith('KQKD')]
    cau = []
    if rr:
        cau.append('Rủi ro chính: ' + '; '.join(_thuong(c['tieu_de']) for c in rr[:3]) + '.')
        nd = _gon(rr[0].get('noi_dung'), 1)
        if nd: cau.append(nd)
    if not dg.get('khong_dinh_gia'):
        x = dg['xau']['gia']
        cau.append(f'Khi đó giá trị còn ~{ngh(x)} nghìn ({pc(x / p - 1)} so với giá hiện tại).' if x < p else
                   f'Ngay cả kịch bản xấu (~{ngh(x)} nghìn) vẫn cao hơn giá hiện tại — nhưng giá cổ phiếu vẫn có thể giảm ngắn hạn theo thị trường.')
        so, nhan = pc(x / p - 1), f'kịch bản xấu {ngh(x)} nghìn'
    else:
        so, nhan = '—', 'kịch bản xấu'
    sai = L.get('sai_khi') or []
    if sai:
        cau.append('Dấu hiệu nhận biết sớm: ' + _thuong(sai[0]).rstrip('.') + '.')
    td = 'Rủi ro nằm ở đâu và mất bao nhiêu'
    return dict(muc='E', hoi=HOI['E'], so=so, nhan=nhan, tieu_de=td, noi_dung=' '.join(cau) or 'Chưa xác định rủi ro riêng ngoài thị trường chung.', nguon='NSI')


# ---------------------------------------------------------------- F
def muc_F(R, co=''):
    dg, p = R['dinh_gia'], R['gia_tham_chieu']
    if dg.get('khong_dinh_gia'):
        return dict(muc='F', hoi=HOI['F'], so='—', nhan='chưa định giá', tieu_de='Chờ thêm số liệu', noi_dung='Chưa đủ cơ sở định giá. NSI xem lại sau báo cáo quý 4 (cuối 1/2027).', nguon='NSI')
    up = dg['co_so']['gia'] / p - 1
    xu = dg['xau']['gia'] / p - 1
    if up >= 0.15:
        td, s = 'Tích cực', f'Giá hiện tại thấp hơn giá trị hợp lý khoảng {pc(up)[1:]}.'
    elif up < -0.05:
        td, s = 'Tiêu cực', f'Giá hiện tại đã cao hơn giá trị hợp lý khoảng {pc(-up)[1:]}.'
    else:
        td, s = 'Quan sát', 'Giá hiện tại gần giá trị hợp lý — chưa có khoảng an toàn rõ để mua.'
    if xu <= -0.3:
        s += f' Biến động mạnh: kịch bản xấu có thể mất {pc(xu)[1:]}, chỉ hợp tỷ trọng nhỏ.'
    if co:
        s += ' Điểm cần theo dõi: ' + co + '.'
    s += ' NSI xem lại sau báo cáo quý 4 (cuối 1/2027).'
    return dict(muc='F', hoi=HOI['F'], so=pc(up), nhan='so với giá trị hợp lý', tieu_de=td, noi_dung=s, nguon='NSI')


def _tay(muc, t, may):
    """Ghép phần viết tay (so, nhan, tieu_de, noi_dung[, nguon]) đè lên bản máy."""
    d = dict(may)
    d.update(so=t[0], nhan=t[1], tieu_de=t[2], noi_dung=t[3])
    if len(t) > 4: d['nguon'] = t[4]
    return d


def ban_kh(R):
    """Bản cho trang KH: luan_diem = 6 câu hỏi dễ hiểu. Không sửa R gốc."""
    R = copy.deepcopy(R)
    h = TS().get(R['ma'], {})
    may = dict(A=muc_A, B=muc_B, C=muc_C, D=muc_D, E=muc_E, F=muc_F)
    ld, co = [], ''
    for k in 'ABCDEF':
        try:
            m = may[k](R, co) if k == 'F' else may[k](R)
        except Exception as e:  # thiếu trường: bỏ mục, không làm hỏng trang
            print('!! ban_kh', R['ma'], k, e)
            continue
        if k == 'A' and 'Cần lưu ý: ' in m['noi_dung']:
            co = m['noi_dung'].split('Cần lưu ý: ')[1].rstrip('.').split('; ')[0]
        if k in h:
            m = _tay(k, h[k], m)
        if k == 'E' and 'ước tính' not in m.get('noi_dung', ''):  # giá kịch bản xấu là ước lượng, nói rõ cho KH
            m['noi_dung'] = m['noi_dung'].rstrip() + ' (Các con số ở mục này là ước tính.)'
        ld.append(m)
    R['luan_diem'] = ld
    R['luan_diem_khung'] = 'ban_kh_v1'
    R['nguoi_viet'] = 'Bộ phận Phân tích – Nguyễn Sơn Invest'   # trang KH: không ghi tên công cụ/người nội bộ
    return R


if __name__ == '__main__':
    goc = os.path.dirname(os.path.dirname(HERE))
    for ma in sys.argv[1:] or ['CTG']:
        R = ban_kh(json.load(open(os.path.join(goc, 'phan_tich', 'bao_cao', f'{ma}.json'), encoding='utf-8')))
        print('=' * 20, ma, R['tieu_de'])
        for x in R['luan_diem']:
            print(f'[{x["muc"]}] {x["hoi"]}  |  {x["so"]} {x["nhan"]}\n  ** {x["tieu_de"]}\n  {x["noi_dung"]}')
