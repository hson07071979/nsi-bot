# -*- coding: utf-8 -*-
"""Luận điểm theo khung Tầm soát, bản gọn cho khách hàng (Claude, 12/12/2026, anh Sơn yêu cầu).

Thay phần "Luận điểm đầu tư" của 150 báo cáo bằng 6 mục A–F theo khung Tầm soát V4, độ dài vừa phải:
  A  Số liệu đã kiểm   — MÁY: đối chiếu BCTC (kho facts), LN 9T, quý 3, CFO/LN, Q4E cần đạt, phần lãi ngoài lõi
  B  Động cơ lợi nhuận — Claude viết: lợi nhuận đến từ đâu, dòng tiền, nợ, thực thi
  C  Catalyst & nếu trễ — Claude viết: điều kiện, thời điểm, tác động; trễ 6–12 tháng thì sao
  D  Định giá & độ nhạy — MÁY: phương pháp, so với lịch sử, ba kịch bản, độ nhạy, CTCK
  E  Bear case          — Claude viết: giả định – bằng chứng – tác động – điều kiện xác nhận/bác bỏ
  F  Kết luận & review  — Claude viết kết luận; máy thêm lịch review và điều kiện làm lại

Phần viết tay ở phan_tich/mo_hinh/tam_soat/ts_*.py (dict TS[mã] = dict(B=..., C=..., E=..., F=...)).
Mục nào chưa viết tay thì giữ luận điểm cũ của mục đó (không bịa chữ).
Giữ schema cũ của luan_diem (so, nhan, tieu_de, noi_dung, nguon) + thêm 'muc' (A–F) để trang hiển thị nhãn mục.

Chạy: python phan_tich/mo_hinh/tam_soat_gon.py [MÃ ...]   -> ghi lại phan_tich/bao_cao/<MÃ>.json
khung.ghi() cũng gọi ap() nên dựng lại báo cáo từ dot_XX.py không làm mất phần này."""
import json, os, glob, importlib, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(os.path.dirname(HERE))
TEN_MUC = dict(A='Số liệu đã kiểm', B='Động cơ lợi nhuận', C='Catalyst & nếu trễ', D='Định giá & độ nhạy', E='Bear case', F='Kết luận & review')
_TS = None


def f0(x):
    return '—' if x is None else f'{x:,.0f}'.replace(',', '.')


def f1(x, n=1):
    if x is None: return '—'
    s = f'{x:,.{n}f}'
    return s.replace(',', '#').replace('.', ',').replace('#', '.')


def pc(x, n=0):
    if x is None: return '—'
    s = f1(abs(x) * 100, n)
    return ('+' if x >= 0 else '−') + s + '%'


def ngh(v):
    return f1(v / 1000, 1)


def TS():
    global _TS
    if _TS is None:
        _TS = {}
        d = os.path.join(HERE, 'tam_soat')
        if os.path.isdir(d):
            sys.path.insert(0, HERE)
            for f in sorted(glob.glob(os.path.join(d, 'ts_*.py'))):
                mod = importlib.import_module('tam_soat.' + os.path.basename(f)[:-3])
                _TS.update(getattr(mod, 'TS', {}))
    return _TS


def _yy(a, c):
    if a is None or c is None: return None
    if c <= 0: return None
    return a / c - 1


def _sl(ma):
    p = os.path.join(HERE, 'so_lieu', f'{ma}.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def _dong(R, *ten):
    for blk in [R.get('du_phong', {})] + [n for n in (R.get('trang2', {}).get('du_phong_mang') or {}).get('nhom', [])]:
        for d in blk.get('dong', []):
            if any(d['ten'].startswith(t) for t in ten):
                return d['gt']
    return None


def muc_A(R):
    """Đối chiếu số: chỉ dùng ảnh chụp BCTC (so_lieu) và bảng dự phóng trong báo cáo."""
    S = _sl(R['ma'])
    lnm = S.get('lnm') or []
    nh = 'nii' in S
    ck = 'chứng khoán' in R.get('nganh', '').lower()
    ln26 = _dong(R, 'LN cổ đông')
    co = []
    if len(lnm) == 8 and None not in lnm:
        t9, t9c = sum(lnm[5:]), sum(lnm[1:4])
        g9, g3 = _yy(t9, t9c), _yy(lnm[7], lnm[3])
        so = pc(g9) if g9 is not None else f0(t9)
        nhan = 'LN cổ đông 9T/2026 so cùng kỳ' if g9 is not None else 'tỷ LN cổ đông 9T/2026'
        s = (f'BCTC hợp nhất đến Q3/2026: LN cổ đông 9 tháng {f0(t9)} tỷ' + (f' ({pc(g9)})' if g9 is not None else f' (cùng kỳ {f0(t9c)} tỷ)') +
             f', riêng Q3 {f0(lnm[7])} tỷ' + (f' ({pc(g3)})' if g3 is not None else f' (cùng kỳ {f0(lnm[3])} tỷ)') + '.')
        if ln26 and ln26[1] is not None:
            q4 = ln26[1] - t9
            tb = t9 / 3
            s += f' Dự phóng 2026E cần Q4 ~{f0(q4)} tỷ (Q4/2025: {f0(lnm[4])} tỷ'
            s += (f'; bằng {f1(q4 / tb, 1)} lần bình quân 3 quý đầu năm).' if tb > 0 and q4 > 0 else ').')
            if tb > 0 and q4 > 1.5 * tb and q4 > 0:
                co.append('Q4E cao hơn nhiều nhịp 3 quý đầu — rủi ro hụt')
    else:
        so, nhan, s = '—', 'LN 9T/2026', 'Thiếu chuỗi lợi nhuận 8 quý trong kho BCTC — dùng số trong báo cáo.'
    if nh:
        dp = S.get('dp') or []
        if len(dp) == 8 and None not in dp and sum(dp[1:4]) > 0:
            s += f' Dự phòng 9T {f0(sum(dp[5:]))} tỷ ({pc(_yy(sum(dp[5:]), sum(dp[1:4])))}).'
            if sum(dp[5:]) < 0.8 * sum(dp[1:4]):
                co.append('lợi nhuận được đỡ một phần bởi trích lập giảm')
        if S.get('roe_ttm') is not None:
            s += f' ROE 4 quý {f1(S["roe_ttm"] * 100)}%.'
    elif ck:
        s += ' Công ty chứng khoán: dòng tiền kinh doanh đi theo dư nợ margin, không dùng làm phép thử.'
    else:
        cfo = [v for v in (S.get('cfo') or [])[-4:] if v is not None]
        if len(cfo) == 4 and S.get('ln_ttm'):
            r = sum(cfo) / S['ln_ttm'] if S['ln_ttm'] > 0 else None
            if r is not None:
                s += f' Tiền từ kinh doanh 4 quý = {f1(r, 2)} lần LN 4 quý'
                s += ' — lợi nhuận có tiền về.' if r >= 0.8 else (' — lợi nhuận chưa thành tiền.' if r < 0.3 else ' — chuyển hóa tiền một phần.')
                if r < 0.3: co.append('dòng tiền kinh doanh yếu so với lợi nhuận')
        kh, lntt = _dong(R, 'Tài chính, liên kết, khác'), _dong(R, 'LNTT')
        if kh and lntt and lntt[1] and lntt[1] > 0 and kh[1] is not None and kh[1] / lntt[1] > 0.4:
            s += f' {f0(kh[1] / lntt[1] * 100)}% LNTT 2026E đến từ tài chính, liên kết, khác — không phải lõi.'
            co.append('phần lớn lợi nhuận ngoài hoạt động lõi')
    if ln26 and ln26[1] is not None and ln26[1] <= 0:
        co.append('2026E lỗ')
    s += (' Cờ: ' + '; '.join(co) + '.') if co else ' Không thấy cờ đỏ về số liệu.'
    return dict(muc='A', so=so, nhan=nhan, tieu_de=TEN_MUC['A'] + (': có cờ cần theo dõi' if co else ': khớp BCTC'), noi_dung=s,
                nguon='BCTC hợp nhất (kho facts NSI) · NSI kiểm')


def muc_D(R):
    dg, p = R['dinh_gia'], R['gia_tham_chieu']
    S = _sl(R['ma'])
    if dg.get('khong_dinh_gia'):
        return dict(muc='D', so='—', nhan='không định giá', tieu_de=TEN_MUC['D'] + ': chưa định giá được', noi_dung=dg['khong_dinh_gia'], nguon='mô hình NSI')
    laPB = 'P/B' in dg.get('phuong_phap', '')
    hs = 'P/B' if laPB else 'P/E'
    nd = 2 if laPB else 1
    x, c, t = dg['xau'], dg['co_so'], dg['tot']
    up = c['gia'] / p - 1
    nay, p10, tv = (S.get('pb_nay'), S.get('pb_p10'), S.get('pb_tv')) if laPB else (S.get('pe_nay'), S.get('pe_p10'), S.get('pe_tv'))
    s = dg['phuong_phap'].split('·')[0].strip() + '. '
    if nay and tv:
        s += f'{hs} hiện tại {f1(nay, nd)} (thấp 10% lịch sử {f1(p10, nd)}, trung vị {f1(tv, nd)}). '
    s += (f'Cơ sở {hs} {f1(c["pe"], nd)} → {ngh(c["gia"])} nghìn ({pc(up)}); xấu {f1(x["pe"], nd)} → {ngh(x["gia"])} ({pc(x["gia"] / p - 1)}); '
          f'tốt {f1(t["pe"], nd)} → {ngh(t["gia"])} ({pc(t["gia"] / p - 1)}). ')
    dn = (R.get('trang2') or {}).get('do_nhay') or []
    if dn:
        s += 'Độ nhạy giá trị: ' + '; '.join(f'{d["bien"]} ↔ ±{ngh(d["gt"])} nghìn/cp' for d in dn[:2]) + '. '
    if p > x['gia'] and t['gia'] > p:
        s += f'Cán cân lên/xuống {f1((t["gia"] - p) / (p - x["gia"]), 1)} lần.'
    elif x['gia'] >= p:
        s += 'Kịch bản xấu vẫn trên giá — kiểm lại giả định hệ số trước khi tin.'
    else:
        s += 'Kịch bản tốt vẫn dưới giá — giá đang chứa kỳ vọng ngoài mô hình.'
    if dg.get('ctck'):
        k = dg['ctck']
        s += f' Tham khảo {k["so"]} CTCK: {ngh(k["thap"])}–{ngh(k["cao"])} nghìn.'
    if laPB and nay and p10 and c['pe'] < 0.6 * p10:
        s += f' Lưu ý: {hs} cơ sở thấp hơn nhiều mọi mức lịch sử — kết quả nhạy với chi phí vốn.'
    return dict(muc='D', so=pc(up), nhan=f'cơ sở {ngh(c["gia"])} nghìn đ', tieu_de=TEN_MUC['D'], noi_dung=s.strip(), nguon='mô hình NSI')


def ap(R):
    """Trả về R với luan_diem = A–F. Mục viết tay thiếu thì giữ R nguyên (không ghép nửa vời)."""
    h = TS().get(R['ma'])
    if not h:
        return R
    dg, p = R['dinh_gia'], R['gia_tham_chieu']
    nguon_cu = ' · '.join(dict.fromkeys(x.get('nguon', '') for x in R.get('luan_diem', []) if x.get('nguon') not in (None, '', 'mô hình', 'NSI tính từ BCTC + vốn hóa', 'BCTC hợp nhất', 'mô hình NSI', 'BCTC hợp nhất (kho facts NSI) · NSI kiểm')))
    if R.get('luan_diem') and R['luan_diem'][0].get('muc') and R.get('_ld_nguon'):
        nguon_cu = R['_ld_nguon']
    B, C, E, F = h['B'], h['C'], h['E'], h['F']
    ld = [muc_A(R),
          dict(muc='B', so=B[0], nhan=B[1], tieu_de=B[2], noi_dung=B[3], nguon=(B[4] if len(B) > 4 else (nguon_cu or 'BCTC hợp nhất'))),
          dict(muc='C', so=C[0], nhan='mốc catalyst', tieu_de=C[1], noi_dung=C[2], nguon=(C[3] if len(C) > 3 else 'NSI')),
          muc_D(R)]
    xg = dg['xau']['gia']
    ld.append(dict(muc='E', so=pc(xg / p - 1) if not dg.get('khong_dinh_gia') else '—', nhan=f'kịch bản xấu {ngh(xg)} nghìn' if not dg.get('khong_dinh_gia') else 'kịch bản xấu',
                   tieu_de=E[0], noi_dung=E[1], nguon=(E[2] if len(E) > 2 else 'NSI')))
    sai = (R.get('lop_nsi') or {}).get('sai_khi') or []
    ld.append(dict(muc='F', so='1/2027', nhan='review sau BCTC Q4', tieu_de=F[0],
                   noi_dung=F[1] + (f' Làm lại sớm nếu: {sai[0][0].lower() + sai[0][1:].rstrip(".")}.' if sai else ''), nguon='NSI'))
    R['luan_diem'] = ld
    R['_ld_nguon'] = nguon_cu
    R['luan_diem_khung'] = 'tam_soat_gon_v1'
    return R


def chay(ds=None):
    ts = TS()
    n = 0
    for f in sorted(glob.glob(os.path.join(GOC, 'phan_tich', 'bao_cao', '*.json'))):
        R = json.load(open(f, encoding='utf-8'))
        if ds and R['ma'] not in ds: continue
        if R['ma'] not in ts: continue
        R = ap(R)
        json.dump(R, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        n += 1
    print(f'tam_soat_gon: viết lại {n} báo cáo ({len(ts)} mã có phần viết tay)')


if __name__ == '__main__':
    chay(set(sys.argv[1:]) or None)
