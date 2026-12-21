# -*- coding: utf-8 -*-
"""BẢN NHÁP TOÀN CẢNH (anh Sơn chốt 21/12/2026): máy lọc số liệu, Gemini Flash-Lite miễn phí nêu ý chính,
anh Sơn viết lại thành lời rồi mới đăng. Bản nháp KHÔNG hiện cho khách.

  · SỐ LIỆU do code lấy thẳng từ toan_canh.json + đèn NSI — Gemini không được đụng vào.
  · Ý CHÍNH do Gemini viết; ý nào chứa con số không có trong số liệu thì bị bỏ (chống bịa).
  · Gemini hỏng / hết lượt → vẫn ra bản nháp chỉ có số, không báo đỏ; lượt sau tự thử lại phần ý chính.

Dùng:  GEMINI_API_KEY=… python toan_canh_nhap.py <toan_canh.json> <index.html> <thư mục ghi>
       → nhap.json + nhap.md (port-data: port/state/toan_canh/)
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'vimo'))
import toan_canh_ld as L  # noqa: E402

DEN = dict(XANH='Xanh', VANG='Vàng', CAM='Cam', DO='Đỏ')
XU = dict(tang='tăng', giam='giảm', ngang='đi ngang')


def so(x, le=0, dau=False):
    """1234.5 → '1.234,5' (kiểu Việt)."""
    s = f'{x:+,.{le}f}' if dau else f'{x:,.{le}f}'
    return s.replace(',', '_').replace('.', ',').replace('_', '.').replace('-', '−')


def gon(x):
    """Số vĩ mô: bỏ số 0 thừa phần thập phân, tối đa 2 chữ số lẻ."""
    s = so(x, 2)
    return s.rstrip('0').rstrip(',') if ',' in s else s


def ngay_vn(s):
    return '/'.join(reversed(str(s or '')[:10].split('-')))


def so_lieu(goi):
    """→ {mục: [câu số liệu]}, [lưu ý về chất lượng số]. Toàn bộ do code tính."""
    T, den = goi['toan_canh'], goi.get('den_20_phien') or []
    S, luu_y = {k: [] for k in L.MUC}, []
    if den:
        a = den[-1]
        n = 0
        for x in reversed(den):
            if x['light'] != a['light']:
                break
            n += 1
        S['nhiet_do'].append(f'Đèn {DEN.get(a["light"], a["light"])}, đã {"ít nhất " if n == len(den) else ""}{n} phiên liên tiếp')
        if a.get('vni') and len(den) > 1:
            b, c = den[-2]['vni'], den[-6]['vni'] if len(den) > 5 else None
            t = f'VN-Index {so(a["vni"], 2)} ({so((a["vni"] / b - 1) * 100, 2, True)}% so phiên trước'
            S['nhiet_do'].append(t + (f'; {so((a["vni"] / c - 1) * 100, 2, True)}% so 5 phiên trước)' if c else ')'))
        if a.get('vma50'):
            S['nhiet_do'].append(f'So đường trung bình 50 phiên ({so(a["vma50"], 1)}): {so((a["vni"] / a["vma50"] - 1) * 100, 1, True)}%')
        if a.get('g1ma'):
            S['nhiet_do'].append(f'Chỉ số đều trọng số {so(a["g1"])} so đường 200 phiên {so(a["g1ma"])}: {so((a["g1"] / a["g1ma"] - 1) * 100, 1, True)}%')
        if a.get('dd') is not None and a.get('br50') is not None:
            S['nhiet_do'].append(f'{a["dd"]} phiên bán tháo trong 25 phiên; {so(a["br50"] * 100)}% số mã nằm trên đường 50 phiên')
        if a.get('date') != T.get('ngay'):
            luu_y.append(f'Đèn là của phiên {ngay_vn(a.get("date"))}, còn số liệu là phiên {ngay_vn(T.get("ngay"))}')
    g = T.get('dinh_gia') or {}
    if g.get('pe'):
        S['dinh_gia'].append(f'P/E cả rổ {so(g["pe"], 1)} lần; P/B {so(g["pb"], 2)} lần; ROE {so(g["roe"] * 100, 1)}%')
    if g.get('pe_trung_vi_nay') and g.get('pe_trung_vi_ls'):
        S['dinh_gia'].append(f'P/E trung vị (số để so với lịch sử) {so(g["pe_trung_vi_nay"], 1)} lần, trung vị lịch sử {so(g["pe_trung_vi_ls"], 1)} lần')
    if g.get('ep') and g.get('ls_tiet_kiem'):
        S['dinh_gia'].append(f'Lợi suất lợi nhuận (E/P) {so(g["ep"] * 100, 1)}%, lãi tiết kiệm 12 tháng {so(g["ls_tiet_kiem"], 1)}%, '
                             f'chênh {so(g["ep"] * 100 - g["ls_tiet_kiem"], 1, True)} điểm')
    v = T.get('vi_mo') or {}
    for x in (v.get('vn') or []) + (v.get('quoc_te') or []):
        if x.get('gt') is None:
            continue
        t = f'{x["ten"]}: đang ở mức {gon(x["gt"])} {x.get("dv") or ""}'.replace(' %', '%').strip()
        if x.get('xu') in XU:
            t += f', xu hướng {XU[x["xu"]]}'
        if x.get('ngay'):
            t += f' (nguồn {ngay_vn(x["ngay"])})'
            if 'tin RSS' in str(x.get('nguon')):
                luu_y.append(f'{x["ten"]} {gon(x["gt"])} {x.get("dv") or ""} lấy từ tiêu đề báo: {str(x.get("ly_do") or "").split(" — tin:")[0]}')
        S['vi_mo'].append(t)
    k = T.get('khoi_ngoai') or {}
    if k.get('rong20') is not None:
        c = k.get('chuoi') or []
        if c:
            S['khoi_ngoai'].append(f'Phiên {ngay_vn(c[-1][0])}: {"mua" if c[-1][1] >= 0 else "bán"} ròng {so(abs(c[-1][1]))} tỷ')
        for n in (20, 60):
            r = k.get(f'rong{n}')
            if r is not None:
                S['khoi_ngoai'].append(f'{n} phiên: {"mua" if r >= 0 else "bán"} ròng {so(abs(r))} tỷ')
        for kk, ten in (('mua_rong', 'Mua ròng nhiều nhất'), ('ban_rong', 'Bán ròng nhiều nhất')):
            if k.get(kk):
                S['khoi_ngoai'].append(f'{ten} 20 phiên: ' + ', '.join(f'{m["ma"]} {so(abs(m["ty"]))} tỷ' for m in k[kk][:5]))
    b = T.get('buc_tranh') or {}
    if b.get('dem'):
        d = b['dem']
        S['nganh'].append(f'{b["so_bao_cao"]} báo cáo: {d.get("TICH_CUC", 0)} tích cực, {d.get("QUAN_SAT", 0)} quan sát, {d.get("TIEU_CUC", 0)} tiêu cực')
        ng = sorted((x for x in b.get('theo_nganh') or [] if x['so_ma'] >= 5 and x.get('tiem_nang_tv') is not None),
                    key=lambda x: -x['tiem_nang_tv'])
        f = lambda xs: ', '.join(f'{x["nganh"]} {so(x["tiem_nang_tv"] * 100, 0, True)}% ({x["so_ma"]} mã)' for x in xs)
        if len(ng) >= 4:
            S['nganh'].append('Ngành còn nhiều tiềm năng nhất (trung vị, từ 5 mã): ' + f(ng[:3]))
            S['nganh'].append('Ngành ít tiềm năng nhất: ' + f(ng[-3:][::-1]))
    hh = sorted((x for x in v.get('hang_hoa') or [] if x.get('thay_doi') is not None), key=lambda x: -abs(x['thay_doi']))
    if hh:
        S['nganh'].append('Hàng hóa dưới đây: (+) = mã hưởng lợi khi giá TĂNG, (−) = mã bị thiệt khi giá TĂNG; giá giảm thì ngược lại')
    for x in hh[:5]:
        ma = ', '.join(f'{m["ma"]} ({m["chieu"]})' for m in (x.get('ma') or [])[:5])
        S['nganh'].append(f'{x["ten"]}: {gon(x["gt"])} {x.get("dv") or ""}, 20 phiên {so(x["thay_doi"], 1, True)}%' + (f' → {ma}' if ma else ''))
    return S, luu_y


_SO = re.compile(r'\d+(?:[.,]\d+)*')


def _cac_so(t):
    return {x for x in _SO.findall(t)}


def loc(ds, cho_phep, bo):
    """Giữ ý là chuỗi, không hô hào, và mọi con số đều có nguyên văn trong số liệu."""
    ra = []
    for x in ds if isinstance(ds, list) else [ds]:
        if not isinstance(x, str) or not x.strip():
            continue
        la = _cac_so(x) - cho_phep
        ho = 'khuyên' if re.search(r'nhà đầu tư (nên|cần|hãy)', x, re.I) else next((p for p in L.CAM if re.search(p, x, re.I)), None)
        nhieu = len(_SO.findall(re.sub(r'\d{1,2}/\d{1,2}/\d{4}|\b\d+ (?:phiên|tháng|năm|mã)\b', '', x))) > 4
        if la or ho or nhieu:
            bo.append(f'{x.strip()[:160]} [{"số lạ: " + ", ".join(sorted(la)) if la else "hô hào" if ho else "chỉ liệt kê số"}]')
        else:
            ra.append(x.strip())
    return ra


HE_THONG = ('Bạn giúp một chuyên viên tư vấn chứng khoán Việt Nam chuẩn bị ý để anh ấy TỰ VIẾT nhận định thị trường cho khách. '
            'Chỉ dùng số liệu trong tin nhắn; chép con số NGUYÊN VĂN, không làm tròn, không tự tính số mới, không thêm số năm hay mốc nào khác. '
            'Không dự báo điểm số, không khuyên mua bán. Tiếng Việt thường ngày, câu ngắn. Chỉ trả về một object JSON.')


def prompt(ngay, S, luu_y, truoc):
    khoi = '\n'.join(f'[{k}] {L.TEN_MUC[k]}\n- ' + '\n- '.join(S[k] or ['(không có số)']) for k in L.MUC)
    cu = '\n'.join(f'[{k}] ' + '; '.join((truoc.get('so_lieu') or {}).get(k) or []) for k in L.MUC) if truoc else '(chưa có)'
    return f"""SỐ LIỆU PHIÊN {ngay_vn(ngay)}
{khoi}

LƯU Ý CHẤT LƯỢNG SỐ
- {chr(10).join('- ' + x for x in luu_y)[2:] or '(không)'}

SỐ LIỆU PHIÊN TRƯỚC (chỉ để biết hướng thay đổi)
{cu}

Trả về JSON đúng dạng:
{{"dieu_chinh": ["2–3 ý quan trọng nhất hôm nay, nối ít nhất hai mục với nhau"],
 "muc": {{"nhiet_do": {{"y_chinh": ["2–3 ý: con số nói lên điều gì, qua cơ chế nào"], "mat_trai": "1 ý ngược lại đáng cân nhắc", "theo_doi": "1 sự kiện sẽ làm đổi ý"}},
         "dinh_gia": {{...}}, "vi_mo": {{...}}, "khoi_ngoai": {{...}}, "nganh": {{...}}}},
 "hinh": ["2–3 gợi ý hình: vẽ số nào, để khách thấy điều gì"]}}
Luật viết ý (bắt buộc):
- Anh ấy ĐÃ thấy bảng số liệu ở trên, nên ý chỉ liệt kê lại số là vô dụng. Mỗi ý tối đa 35 chữ và tối đa 2 con số.
- Mỗi ý phải có đủ: dấu hiệu → vì sao (cơ chế) → hệ quả cho nhà đầu tư, và có điều kiện ("nếu… thì…", "chừng nào…").
- Ví dụ DỞ: "P/E 9 lần, thấp hơn lịch sử 14 lần." Ví dụ TỐT (chỉ là mẫu, không dùng số này): "Định giá thấp là lớp đệm chứ không phải lý do tăng: chừng nào khối ngoại còn bán ròng thì P/E khó giãn ra."
- Không viết "nhà đầu tư nên/cần…", không khuyên tránh hay chọn mã; chỉ nói điều gì sẽ xảy ra trong điều kiện nào.
- So với lịch sử chỉ dùng P/E trung vị, không dùng P/E cả rổ. "Đang ở mức X" là mức hiện tại, không phải mức tăng hay giảm X.
- mat_trai phải NGƯỢC chiều với y_chinh của chính mục đó. theo_doi phải là mốc kiểm được, không phải "theo dõi diễn biến".
- Số trong phần LƯU Ý CHẤT LƯỢNG SỐ là số yếu (chỉ của một ngân hàng hoặc từ tiêu đề báo): không dựng ý chính chỉ trên các số đó."""


def dung(goi, truoc=None, hoi=None):
    """→ bản nháp. hoi(prompt) → (json|None, meta)."""
    S, luu_y = so_lieu(goi)
    ngay = goi['ngay']
    N = dict(ngay=ngay, so_lieu=S, luu_y=luu_y, y=None, model=None, bo=[],
             lap_luc=dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y-%m-%dT%H:%M+07:00'))
    if not hoi:
        N['loi_ai'] = 'chưa có GEMINI_API_KEY'
        return N
    p = prompt(ngay, S, luu_y, truoc)
    out, meta = hoi(p)
    if not isinstance(out, dict):
        N['loi_ai'] = json.dumps(meta.get('loi'), ensure_ascii=False)[:600]
        return N
    # chỉ số của PHIÊN NÀY là hợp lệ: câu số liệu + lưu ý + ngày phiên
    ok = _cac_so(' '.join(x for k in L.MUC for x in S[k]) + ' ' + ' '.join(luu_y) + ' ' + ngay_vn(ngay))
    mm = out.get('muc') if isinstance(out.get('muc'), dict) else {}
    y = dict(dieu_chinh=loc(out.get('dieu_chinh'), ok, N['bo']), hinh=loc(out.get('hinh'), ok, N['bo']), muc={})
    for k in L.MUC:
        m = mm.get(k) if isinstance(mm.get(k), dict) else {}
        y['muc'][k] = {f: loc(m.get(f), ok, N['bo']) for f in ('y_chinh', 'mat_trai', 'theo_doi')}
    if not any(y['muc'][k]['y_chinh'] for k in L.MUC):
        N['loi_ai'] = 'Gemini trả về nhưng không ý nào qua được bước lọc'
        return N
    N.update(y=y, model=meta.get('model'))
    return N


def md(N):
    y, o = N.get('y') or {}, [f'# Nháp Toàn cảnh — phiên {ngay_vn(N["ngay"])}', '']
    gach = lambda ten, ds: ([f'**{ten}**'] + [f'- {x}' for x in ds] + ['']) if ds else []
    o += gach('Điều chính hôm nay', y.get('dieu_chinh') or [])
    if N.get('loi_ai'):
        o += [f'_Chưa có phần ý chính: {N["loi_ai"]}_', '']
    for i, k in enumerate(L.MUC, 1):
        m = (y.get('muc') or {}).get(k) or {}
        o += [f'## {i}. {L.TEN_MUC[k]}', '']
        o += gach('Số liệu', N['so_lieu'][k]) + gach('Ý chính', m.get('y_chinh')) + gach('Mặt trái', m.get('mat_trai')) + gach('Theo dõi', m.get('theo_doi'))
    o += gach('Gợi ý hình', y.get('hinh') or []) + gach('Số cần kiểm lại trước khi dùng', N['luu_y'])
    return '\n'.join(o).rstrip() + '\n'


def xong(N, ngay):
    return isinstance(N, dict) and N.get('ngay') == ngay and bool(N.get('y'))


def main(a):
    goi = L.dau_vao(a[0], a[1])
    f = os.path.join(a[2], 'nhap.json')
    try:
        cu = json.load(open(f, encoding='utf-8'))
    except Exception:
        cu = None
    if xong(cu, goi['ngay']) and os.environ.get('LAM_LAI') != 'co':
        print('đã có bản nháp phiên', goi['ngay'])
        return 0
    truoc = cu if cu and cu.get('ngay') != goi['ngay'] else (cu or {}).get('truoc')
    key, hoi = os.environ.get('GEMINI_API_KEY'), None
    if key:
        import vn_ai as V
        hoi = lambda p: V.hoi(key, p, tim=False, he_thong=HE_THONG)
    N = dung(goi, truoc, hoi)
    if truoc:
        N['truoc'] = {k: truoc.get(k) for k in ('ngay', 'so_lieu')}
    os.makedirs(a[2], exist_ok=True)
    json.dump(N, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(a[2], 'nhap.md'), 'w', encoding='utf-8').write(md(N))
    print(f'nháp {N["ngay"]}: model={N["model"]}, bỏ {len(N["bo"])} ý')
    for x in N['bo']:
        print('  bỏ:', x)
    if N.get('loi_ai'):
        print('::warning::Toàn cảnh: nháp chỉ có số liệu —', N['loi_ai'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
