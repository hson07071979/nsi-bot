# -*- coding: utf-8 -*-
"""NHẬN ĐỊNH HẰNG NGÀY cho trang Toàn cảnh (anh Sơn yêu cầu 13/12/2026).

Số liệu Toàn cảnh do máy tính (toan_canh.py). Phần NHẬN ĐỊNH do Claude viết mỗi ngày bằng một tác vụ hẹn giờ,
theo khung cố định trong toan_canh_khung.md, lưu ở nhánh port-data: port/state/toan_canh/luan_diem.json
(lịch sử: port/state/toan_canh/lich_su/<ngày>.json). daily.yml và workflow đăng dự phòng chép file về
data/toan_canh_luan_diem.json; toan_canh.py gọi gan() để gắn vào toan_canh.json.

Luật an toàn (máy kiểm, không đạt thì trang chỉ hiện số + "Đọc nhanh" như cũ):
  · nhận định phải viết cho ĐÚNG ngày số liệu đang đăng (ngay_so_lieu == ngày của toan_canh.json) —
    không bao giờ để nhận định hôm qua nằm cạnh số hôm nay;
  · đủ mục của khung, độ dài trong giới hạn;
  · không có lời hô hào mua/bán (trang khách — chỉ nhận định có điều kiện).

Tự viết trong lượt cập nhật (như watchlist): tu_viet() gọi Claude API qua toan_canh_viet.py khi có
ANTHROPIC_API_KEY và chưa có nhận định đúng ngày; daily.yml lưu bản mới về port-data.

Dùng tay:
  python toan_canh_ld.py dau_vao [toan_canh.json] [index.html]   → in gói số liệu gọn cho người viết
  python toan_canh_ld.py kiem <file.json> [toan_canh.json]       → kiểm khung; lỗi thì thoát mã 1
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, 'data', 'toan_canh_luan_diem.json')

MUC = ['nhiet_do', 'dinh_gia', 'vi_mo', 'khoi_ngoai', 'nganh']
TEN_MUC = dict(nhiet_do='Nhiệt độ thị trường', dinh_gia='Định giá', vi_mo='Lãi suất và vĩ mô',
               khoi_ngoai='Dòng tiền khối ngoại', nganh='Ngành và hàng hóa')
GIOI_HAN = dict(tieu_de=140, tom_tat=260, nhan_dinh=520, doi_khi=260, ket_luan=600, sai_khi=220)
# lời hô hào mua/bán — trang khách chỉ được nhận định có điều kiện
CAM = [r'\bmua ngay\b', r'\bbán ngay\b', r'\bkhuyến nghị (mua|bán)\b', r'\bnên mua\b', r'\bnên bán\b',
       r'\ball[- ]?in\b', r'\bchắc chắn (tăng|giảm|lãi)\b', r'\bcam kết\b', r'\bbắt đáy ngay\b',
       r'\bhãy (mua|bán|gom|chốt|cắt|giải ngân|bắt đáy|xuống tiền)\b', r'\bnên (gom|chốt lời|cắt lỗ|giải ngân|xuống tiền|bắt đáy|tất tay)\b',
       r'\b(mua|bán) vào ngay\b', r'\bgiải ngân ngay\b', r'\btất tay\b', r'\bđừng bỏ lỡ\b', r'\bcơ hội vàng\b']


def _chuoi(x, toi_da, ten, loi):
    if not isinstance(x, str) or not x.strip():
        loi.append(f'{ten}: trống')
        return
    if len(x) > toi_da:
        loi.append(f'{ten}: dài {len(x)} ký tự (tối đa {toi_da})')
    for p in CAM:
        if re.search(p, x, re.I):
            loi.append(f'{ten}: có lời hô hào "{re.search(p, x, re.I).group(0)}"')


def kiem(L, ngay=None):
    """→ danh sách lỗi (rỗng = đạt)."""
    loi = []
    if not isinstance(L, dict):
        return ['không phải object JSON']
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(L.get('ngay_so_lieu') or '')):
        loi.append('ngay_so_lieu thiếu hoặc sai dạng YYYY-MM-DD')
    elif ngay and L['ngay_so_lieu'] != ngay:
        loi.append(f'viết cho số liệu ngày {L["ngay_so_lieu"]}, trang đang đăng số liệu ngày {ngay}')
    _chuoi(L.get('tieu_de'), GIOI_HAN['tieu_de'], 'tieu_de', loi)
    tt = L.get('tom_tat')
    if not isinstance(tt, list) or not 2 <= len(tt) <= 4:
        loi.append('tom_tat phải có 2–4 câu')
    else:
        for i, x in enumerate(tt):
            _chuoi(x, GIOI_HAN['tom_tat'], f'tom_tat[{i}]', loi)
    mm = L.get('muc') or {}
    for k in MUC:
        m = mm.get(k)
        if not isinstance(m, dict):
            loi.append(f'muc.{k}: thiếu')
            continue
        _chuoi(m.get('nhan_dinh'), GIOI_HAN['nhan_dinh'], f'muc.{k}.nhan_dinh', loi)
        _chuoi(m.get('doi_khi'), GIOI_HAN['doi_khi'], f'muc.{k}.doi_khi', loi)
    _chuoi(L.get('ket_luan'), GIOI_HAN['ket_luan'], 'ket_luan', loi)
    sk = L.get('sai_khi')
    if not isinstance(sk, list) or not 1 <= len(sk) <= 3:
        loi.append('sai_khi phải có 1–3 điều kiện')
    else:
        for i, x in enumerate(sk):
            _chuoi(x, GIOI_HAN['sai_khi'], f'sai_khi[{i}]', loi)
    return loi


def gan(R, path=FILE):
    """Gắn nhận định vào toan_canh.json nếu đúng ngày và đạt khung; không thì ghi lý do bỏ qua."""
    try:
        L = json.load(open(path, encoding='utf-8'))
    except FileNotFoundError:
        R['luan_diem'] = None
        R['luan_diem_bo_qua'] = 'chưa có nhận định'
        return R
    except Exception as e:
        R['luan_diem'] = None
        R['luan_diem_bo_qua'] = f'file hỏng: {type(e).__name__}'
        return R
    loi = kiem(L, R.get('ngay'))
    if loi:
        R['luan_diem'] = None
        R['luan_diem_bo_qua'] = '; '.join(loi[:3])
        print('TOÀN CẢNH: bỏ nhận định —', R['luan_diem_bo_qua'])
        return R
    giu = ['ngay_so_lieu', 'viet_luc', 'tieu_de', 'tom_tat', 'muc', 'ket_luan', 'sai_khi', 'nguon', 'tac_gia']
    R['luan_diem'] = {k: L.get(k) for k in giu if k in L}
    R['luan_diem']['muc'] = {k: {'nhan_dinh': L['muc'][k]['nhan_dinh'], 'doi_khi': L['muc'][k]['doi_khi']} for k in MUC}
    R.pop('luan_diem_bo_qua', None)
    return R


def goi(R, f_html=None):
    """Gói số liệu gọn cho người viết: toàn bộ số trên trang (bỏ nhận định cũ) + đèn NSI 20 phiên gần nhất."""
    T = {k: v for k, v in R.items() if k not in ('luan_diem', 'luan_diem_bo_qua')}
    den = lien = None
    if f_html and os.path.exists(f_html):
        h = open(f_html, encoding='utf-8').read()
        m = re.search(r'<script id="DATA" type="application/json">(.*?)</script>', h, re.S)
        if m:
            D = json.loads(m.group(1))
            rg = D.get('regime') or []
            lien = next((i for i, x in enumerate(reversed(rg)) if x.get('light') != rg[-1].get('light')), len(rg)) if rg else None
            den = [{k: x.get(k) for k in ('date', 'light', 'vni', 'vma50', 'g1', 'g1ma', 'dd', 'br50', 'ftd') if k in x}
                   for x in (D.get('regime') or [])[-20:]]
    return dict(ngay=T.get('ngay'), den_20_phien=den, den_lien_tiep=lien, toan_canh=T)


def dau_vao(f_tc, f_html=None):
    return goi(json.load(open(f_tc, encoding='utf-8')), f_html)


# trang đã dựng có khối DATA (đèn NSI): lượt hằng ngày → site/index.html; đăng dự phòng → public/index.html
HTML = [os.path.join(HERE, 'site', 'index.html'), os.path.join(HERE, 'public', 'index.html')]


def tu_viet(R, path=FILE, viet=None):
    """Như watchlist: mỗi lượt cập nhật, nếu chưa có nhận định ĐẠT cho đúng ngày số liệu thì gọi Claude API viết
    (1 lần/phiên — đã có thì không gọi lại, không tốn token). Không có ANTHROPIC_API_KEY → bỏ qua im lặng."""
    ngay = R.get('ngay')
    if not ngay or not os.environ.get('ANTHROPIC_API_KEY'):
        return False
    try:
        cu = json.load(open(path, encoding='utf-8'))
    except Exception:
        cu = None
    if isinstance(cu, dict) and cu.get('ngay_so_lieu') == ngay and not kiem(cu, ngay):
        return False
    try:
        if viet is None:
            from toan_canh_viet import viet
        L = viet(R, next((f for f in HTML if os.path.exists(f)), None), cu)
    except Exception as e:  # mạng/API/thiếu thư viện → trang vẫn dựng như cũ
        print('::warning::TOÀN CẢNH: không viết được nhận định —', type(e).__name__, str(e)[:200])
        return False
    if not L:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(L, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return True


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'dau_vao':
        print(json.dumps(dau_vao(a[1] if len(a) > 1 else 'out/phan_tich/toan_canh.json', a[2] if len(a) > 2 else None),
                         ensure_ascii=False, indent=1))
    elif a and a[0] == 'kiem':
        L = json.load(open(a[1], encoding='utf-8'))
        ngay = json.load(open(a[2], encoding='utf-8')).get('ngay') if len(a) > 2 else None
        loi = kiem(L, ngay)
        print('ĐẠT' if not loi else 'KHÔNG ĐẠT:\n - ' + '\n - '.join(loi))
        sys.exit(1 if loi else 0)
    else:
        print(__doc__)
