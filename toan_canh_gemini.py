# -*- coding: utf-8 -*-
"""NHẬN ĐỊNH TOÀN CẢNH DO GEMINI VIẾT VÀ TỰ ĐĂNG MỖI TỐI (anh Sơn chốt 21/12/2026); anh Sơn sửa đè lúc nào cũng được.

  · Số do code lấy thẳng từ toan_canh.json + đèn NSI (so_lieu); Gemini chỉ viết lời theo khung toan_canh_ld.
  · Máy soát từng câu (soat): số lạ, sai chiều, chuyện không có số liệu chứng minh, lời khuyên → trả lại cho Gemini sửa 2 lần,
    còn sót thì cắt đúng câu đó (va). Vẫn không đạt khung thì không đăng, trang giữ "Đọc nhanh".
  · Google quá tải (503): đổi qua 6 model, nghỉ 3 phút rồi đi lại, tối đa 3 vòng; sáng hôm sau còn 4 lượt thử nữa.
  · Bản có tac_gia = "nguyen-son" thì không bao giờ bị ghi đè.

Dùng:  GEMINI_API_KEY=… python toan_canh_gemini.py <toan_canh.json> <index.html> <thư mục port/state/toan_canh>
"""
import datetime as dt
import json
import os
import re
import sys
import time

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
        S['nhiet_do'].append(f'Đèn {DEN.get(a["light"], a["light"])}, đã {goi.get("den_lien_tiep") or n} phiên liên tiếp')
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
        tn = g.get('ls_tu_nhan')
        S['dinh_gia'].append(f'Lợi suất lợi nhuận (E/P) {so(g["ep"] * 100, 1)}%, lãi tiết kiệm 12 tháng '
                             + (f'{so(g["ls_tiet_kiem"], 1)}% ở ngân hàng quốc doanh, {so(tn, 1)}% ở tư nhân' if tn else f'{so(g["ls_tiet_kiem"], 1)}%')
                             + f'; cổ phiếu hơn gửi tiết kiệm {so(g["ep"] * 100 - max(g["ls_tiet_kiem"], tn or 0), 1)} điểm')
    v = T.get('vi_mo') or {}
    for x in (v.get('vn') or []) + (v.get('quoc_te') or []):
        # số chỉ có ở tiêu đề báo (GDP, cho vay, đầu tư công, vốn ngoại tuần) quá yếu để viết nhận định → không đưa cho Gemini
        if x.get('gt') is None or (x['k'] in ('gdp_vn', 'ls_cho_vay_vn', 'dau_tu_cong_vn', 'von_ngoai_vn') and 'tin RSS' in str(x.get('nguon'))):
            continue
        t = f'{x["ten"]}: đang ở mức {gon(x["gt"])} {x.get("dv") or ""}'.replace(' %', '%').strip()
        if x.get('xu') in XU:
            t += f', xu hướng {XU[x["xu"]]}'
        if x.get('ngay'):
            t += f' (nguồn {ngay_vn(x["ngay"])})'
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
# chuyện hay bị suy diễn mà trang không có số liệu chứng minh
KHONG_CO = [r'quá bán', r'quá mua', r'\bRSI\b', r'\bMACD\b', r'thanh khoản', r'khối lượng', r'kháng cự', r'hỗ trợ mạnh', r'dẫn dắt', r'\bETF\b', r'đu đỉnh',
            r'kỹ thuật cơ cấu', r'\bGDP\b', r'nợ xấu', r'\bAI\b', r'\bGemini\b', r'nhà đầu tư (nên|cần|hãy)']


def _cac_so(t):
    return set(_SO.findall(t))


def _muc_so(S):
    """Các con số là MỨC (không phải mức thay đổi) ở phần vĩ mô: 'VIX giảm 20,38' là sai, 'VIX giảm về 20,38' là đúng."""
    return {m.group(1) for x in S['vi_mo'] for m in [re.search(r'đang ở mức (\d[\d.,]*\d|\d)', x)] if m}


def loi_cau(c, ok, muc, S, dieu_kien=False):
    """Lỗi của MỘT câu. dieu_kien: câu nêu ngưỡng tương lai (doi_khi, sai_khi) nên được có số mới."""
    la = set() if dieu_kien else _cac_so(c) - ok
    if la:
        return 'số không có trong số liệu: ' + ', '.join(sorted(la))
    for p in KHONG_CO + L.CAM:
        m = re.search(p, c, re.I)
        if m:
            return f'"{m.group(0)}" không có số liệu chứng minh hoặc là lời khuyên'
    m = re.search(r'(?:tăng|giảm)(?: thêm| mạnh| nhẹ)? (\d[\d.,]*\d|\d)', c)
    if m and m.group(1) in muc:
        return f'"{m.group(0)}": đây là mức hiện tại, không phải mức thay đổi'
    pe = [re.search(p, ' '.join(S['dinh_gia'])) for p in (r'P/E cả rổ ([\d,]+)', r'lịch sử\) ([\d,]+)', r'trung vị lịch sử ([\d,]+)')]
    if all(pe) and not dieu_kien:
        ro, nay, ls = (m.group(1) for m in pe)
        co = _cac_so(c)
        if ls in co and ro in co and nay not in co:
            return f'so P/E cả rổ {ro} với trung vị lịch sử {ls} là lệch thước, phải dùng P/E trung vị {nay}'
    return None


_CAU = re.compile(r'(?<=[.!?])\s+(?=[A-ZĐÀ-Ỹ"])')


def _di(x):
    """Duyệt mọi đoạn chữ của bản nhận định: (đường dẫn, object cha, khóa, giới hạn, là câu điều kiện)."""
    yield 'tieu_de', x, 'tieu_de', L.GIOI_HAN['tieu_de'], False
    for k, dk in (('tom_tat', False), ('sai_khi', True)):
        if isinstance(x.get(k), list):
            for i in range(len(x[k])):
                yield f'{k}[{i}]', x[k], i, L.GIOI_HAN[k], dk
    for k in L.MUC:
        m = (x.get('muc') or {}).get(k) if isinstance(x.get('muc'), dict) else None
        if isinstance(m, dict):
            yield f'muc.{k}.nhan_dinh', m, 'nhan_dinh', L.GIOI_HAN['nhan_dinh'], False
            yield f'muc.{k}.doi_khi', m, 'doi_khi', L.GIOI_HAN['doi_khi'], True
    yield 'ket_luan', x, 'ket_luan', L.GIOI_HAN['ket_luan'], False


def _lay(o, k):
    v = o.get(k) if isinstance(o, dict) else o[k]
    return v if isinstance(v, str) else ''


def soat(x, S, ngay):
    ok, muc = _duoc_phep(S, ngay), _muc_so(S)
    loi = L.kiem(x, ngay)
    for ten, o, k, _, dk in _di(x):
        for c in _CAU.split(_lay(o, k)):
            e = loi_cau(c, ok, muc, S, dk)
            if e:
                loi.append(f'{ten}: {e} — câu: {c[:120]}')
    return loi


def _duoc_phep(S, ngay):
    return _cac_so(' '.join(c for k in L.MUC for c in S[k]) + ' ' + ngay_vn(ngay)) | {'1', '2', '3', '12', '150'}


def va(x, S, ngay):
    """Sửa bằng dao: bỏ đúng câu lỗi, câu thừa độ dài. Đoạn nào rỗng thì để nguyên cho L.kiem chặn."""
    ok, muc = _duoc_phep(S, ngay), _muc_so(S)
    for _, o, k, dai, dk in list(_di(x)):
        cau = [c for c in _CAU.split(_lay(o, k)) if not loi_cau(c, ok, muc, S, dk)]
        while len(cau) > 1 and len(' '.join(cau)) > dai:
            cau.pop()
        o[k] = ' '.join(cau)
    for k in ('tom_tat', 'sai_khi'):
        if isinstance(x.get(k), list):
            x[k] = [c for c in x[k] if c]
    return x


HE_THONG = ('Bạn viết phần nhận định cho trang Toàn cảnh thị trường của Nguyễn Sơn Invest. Người đọc là khách hàng phổ thông: câu ngắn, tiếng Việt thường ngày. '
            'Chỉ dùng số trong tin nhắn, chép NGUYÊN VĂN, không tự tính số mới. Không khuyên mua bán. Không nhắc AI. Chỉ trả về một object JSON.')
MAU = os.path.join(HERE, 'tests', 'du_lieu', 'toan_canh_luan_diem_mau.json')


def prompt(ngay, S, truoc=None):
    khoi = lambda s: '\n'.join(f'[{k}] {L.TEN_MUC[k]}\n- ' + '\n- '.join(s.get(k) or ['(không có số)']) for k in L.MUC)
    mau = {k: v for k, v in json.load(open(MAU, encoding='utf-8')).items() if k not in ('viet_luc', 'nguon', 'tac_gia')}
    return f"""SỐ LIỆU PHIÊN {ngay_vn(ngay)}
{khoi(S)}

SỐ LIỆU PHIÊN TRƯỚC (để nói hôm nay đổi gì; không chép số ở đây)
{khoi(truoc) if truoc else '(chưa có)'}

QUY TẮC
- tieu_de: 1 câu nói điều quan trọng nhất HÔM NAY, nối hai mục với nhau, tối đa 1 con số.
- Mỗi nhan_dinh 2–3 câu: con số → vì sao (cơ chế) → hệ quả có điều kiện, có một vế ngược lại. Tối đa 4 con số. Không chép lại cả bảng số.
- doi_khi và sai_khi: mốc kiểm được bằng số liệu trên trang này (đèn, đường trung bình 50 phiên, khối ngoại, lãi suất, tỷ giá).
- So với lịch sử chỉ dùng P/E trung vị. "Đang ở mức X" là mức hiện tại, không phải mức thay đổi.
- Chỉ nói điều số liệu trên chứng minh được. Trang KHÔNG có số về thanh khoản, khối lượng, nợ xấu, chỉ báo kỹ thuật, dòng tiền theo ngành.
- "Tiềm năng" của ngành là chênh giữa giá và giá trị ước tính, không phải ngành đang tăng hay dẫn đầu.
- Đèn Đỏ: hệ thống NSI giữ tiền mặt là chính. Ít nhất một câu nói hôm nay khác phiên trước ở đâu, hoặc nói rõ là không đổi.
- Giới hạn ký tự: {json.dumps(L.GIOI_HAN)}. tom_tat 2–4 câu, sai_khi 1–3 điều.

BÀI MẪU về giọng và khung (ngày khác, KHÔNG dùng lại số hay câu):
{json.dumps(mau, ensure_ascii=False)}

Trả JSON đúng khung bài mẫu, ngay_so_lieu = "{ngay}"."""


def viet(goi, truoc=None, hoi=None, nghi=time.sleep):
    """→ (bản nhận định đạt khung | None, ghi chú). hoi(prompt) → (json|None, meta)."""
    S, ngay = so_lieu(goi)[0], goi['ngay']
    goc = p = prompt(ngay, S, truoc)
    ghi, sua, vong, tot = [], 0, 0, None
    while True:
        x, meta = hoi(p)
        if not isinstance(x, dict):
            ghi.append('không gọi được: ' + json.dumps(meta.get('loi'), ensure_ascii=False)[:300])
            vong += 1
            if tot or vong >= 3:
                break
            nghi(180)                       # quá tải thường qua sau vài phút
            continue
        x = json.loads(json.dumps(x, ensure_ascii=False).replace('mua rồng', 'mua ròng').replace('bán rồng', 'bán ròng'))
        x['ngay_so_lieu'] = ngay
        loi = soat(x, S, ngay)
        tot = (x, meta.get('model'))
        if not loi or sua >= 2:
            break
        ghi.append(f'lần {sua + 1}: ' + ' | '.join(loi[:4]))
        sua += 1
        p = goc + '\n\nBẢN TRƯỚC CỦA BẠN\n' + json.dumps(x, ensure_ascii=False) + '\n\nSỬA ĐÚNG CÁC LỖI SAU, trả lại TOÀN BỘ JSON:\n- ' + '\n- '.join(loi[:15])
    if not tot:
        return None, ghi
    x, model = tot
    con = soat(x, S, ngay)
    if con:
        ghi.append('máy cắt câu lỗi: ' + ' | '.join(con[:4]))
        x = va(x, S, ngay)
        con = soat(x, S, ngay)
        if con:
            return None, ghi + ['vẫn không đạt: ' + ' | '.join(con[:4])]
    x = {k: x[k] for k in ('ngay_so_lieu', 'tieu_de', 'tom_tat', 'muc', 'ket_luan', 'sai_khi')}
    x['viet_luc'] = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y-%m-%dT%H:%M+07:00')
    x['tac_gia'] = f'gemini:{model}'
    return x, ghi


def _doc(f):
    try:
        return json.load(open(f, encoding='utf-8'))
    except Exception:
        return None


def main(a):
    goi = L.dau_vao(a[0], a[1])
    ngay, d = goi['ngay'], a[2]
    f = os.path.join(d, 'luan_diem.json')
    cu = _doc(f)
    if cu and cu.get('ngay_so_lieu') == ngay and (cu.get('tac_gia') == 'nguyen-son' or (not L.kiem(cu, ngay) and os.environ.get('LAM_LAI') != 'co')):
        print('đã có nhận định phiên', ngay, '—', cu.get('tac_gia'))
        return 0
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        print('::warning::Toàn cảnh: thiếu GEMINI_API_KEY')
        return 0
    import vn_ai as V
    ds = V._models(key)
    lite = [m for m in ds if 'lite' in m]
    ds = lite + [m for m in ds if m not in lite][::-1]      # flash bản cao nhất để cuối: chừa lượt cho Daily Market và bản tin sáng
    so_cu = _doc(os.path.join(d, 'so_lieu.json')) or {}
    truoc = so_cu.get('so_lieu') if so_cu.get('ngay') and so_cu['ngay'] < ngay else so_cu.get('truoc')
    x, ghi = viet(goi, truoc, lambda p: V.hoi(key, p, tim=False, he_thong=HE_THONG, models=ds))
    for g in ghi:
        print('  ·', g)
    os.makedirs(os.path.join(d, 'lich_su'), exist_ok=True)
    json.dump(dict(ngay=ngay, so_lieu=so_lieu(goi)[0], truoc=truoc), open(os.path.join(d, 'so_lieu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not x:
        print('::warning::Toàn cảnh: chưa viết được nhận định phiên', ngay, '— lượt sau thử lại')
        return 0
    for t in (f, os.path.join(d, 'lich_su', f'{ngay}.json')):
        json.dump(x, open(t, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if os.environ.get('GITHUB_OUTPUT'):
        open(os.environ['GITHUB_OUTPUT'], 'a').write('da_viet=1\n')
    print('ĐÃ VIẾT', ngay, x['tac_gia'])
    print(json.dumps(x, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
