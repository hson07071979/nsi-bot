# -*- coding: utf-8 -*-
"""SỐ VĨ MÔ VIỆT NAM LẤY THẲNG TỪ NGUỒN GỐC, MỖI NGÀY, KHÔNG QUA AI (24/12/2026).

Trước đây lãi suất liên ngân hàng và lợi suất trái phiếu lấy từ TIÊU ĐỀ BÁO qua Gemini, tuần một lần: ngày 23/12/2026 web ghi
liên ngân hàng qua đêm 4,00% (tin 10/12) trong khi NHNN công bố 2,79% cho ngày 22/12; lợi suất trái phiếu thì không lấy được.
  · Liên ngân hàng qua đêm: bảng của Ngân hàng Nhà nước (sbv.gov.vn), có ngày áp dụng. Dự phòng: bản tin VIRA (kỳ hạn 1 tuần, chỉ để đối chứng thô).
  · Trái phiếu Chính phủ 10 năm: VIRA (Hiệp hội Thị trường trái phiếu/Viện nghiên cứu BIDV đăng hằng ngày).
Ghi đè đúng hai biến đó trong <state>/vn_ai.json (hồ sơ doanh nghiệp và trang Toàn cảnh cùng đọc file này) + lịch sử chuoi/vn_<biến>.csv.
Không đọc được thì giữ nguyên, không bao giờ xoá số tốt.

Dùng:  python vimo/vn_ngay.py <thư mục state>
"""
import csv
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

import requests

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36', 'Accept-Language': 'vi'}
SBV = ('https://sbv.gov.vn/lãi-suất1', 'https://www.sbv.gov.vn/vi/l%C3%A3i-su%E1%BA%A5t1')
VIRA = 'https://vira.org.vn'
BIEN = {'ls_lien_nh_vn': dict(ten='Lãi suất liên ngân hàng qua đêm VN', dv='%/năm', lo=0, hi=20, nguong=0.3),
        'tpcp_10y_vn': dict(ten='Lợi suất trái phiếu Chính phủ VN 10 năm', dv='%/năm', lo=0.5, hi=12, nguong=0.05)}


def chu(h):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def doc_sbv(t):
    """→ (ngày, lãi qua đêm) từ chữ trang NHNN, None nếu trang đổi khuôn."""
    m = re.search(r'thị trường liên ngân hàng\s*Ngày áp dụng:\s*(\d{2})/(\d{2})/(\d{4}).{0,120}?Qua đêm\s+(\d{1,2}[.,]\d{1,2})', t, re.I)
    return (f'{m.group(3)}-{m.group(2)}-{m.group(1)}', float(m.group(4).replace(',', '.'))) if m else None


def doc_vira(t):
    """→ (ngày, lợi suất 10 năm)."""
    a = re.search(r'(\d{1,2}[.,]\d{1,2})\s*%\s*Avg bond yield \(10Y\)', t)
    b = re.search(r'Bản tin Kinh tế - Tài chính ngày (\d{2})/(\d{2})/(\d{4})', t)
    return (f'{b.group(3)}-{b.group(2)}-{b.group(1)}', float(a.group(1).replace(',', '.'))) if a and b else None


def tai(urls, doc):
    for u in urls:
        try:
            r = requests.get(u, headers=UA, timeout=40)
            r.raise_for_status()
            r.encoding = 'utf-8'
            x = doc(chu(r.text))
            if x:
                return x
            print(f'  {u}: đọc được trang nhưng không thấy số (trang đổi khuôn?)')
        except Exception as e:
            print(f'  {u}: {type(e).__name__}')
    return None


def cap_nhat(state, k, x, nguon, hom):
    """Ghi biến k = (ngày, số) vào vn_ai.json. → True nếu nhận."""
    b, (ngay, v) = BIEN[k], x
    if not (b['lo'] <= v <= b['hi']) or ngay > hom or (dt.date.fromisoformat(hom) - dt.date.fromisoformat(ngay)).days > 20:
        print(f'  bỏ {k}={v} ngày {ngay}: ngoài khoảng hợp lý hoặc quá cũ')
        return False
    f = state / 'vn_ai.json'
    J = json.loads(f.read_text(encoding='utf-8')) if f.exists() else dict(ngay=hom, bien={})
    cu = (J.get('bien') or {}).get(k) or {}
    # xu hướng so với số cách ~20 ngày trong lịch sử của chính nguồn này; chưa đủ lịch sử thì "ngang"
    c = state / 'chuoi' / f'ngay_{k}.csv'
    ls = {r[0]: float(r[1]) for r in csv.reader(c.open(encoding='utf-8')) if len(r) == 2 and r[0][:2] == '20'} if c.exists() else {}
    ls[ngay] = v
    c.parent.mkdir(parents=True, exist_ok=True)
    with c.open('w', encoding='utf-8', newline='') as g:
        csv.writer(g).writerows([['ngay', 'gia_tri']] + sorted(ls.items()))
    moc = (dt.date.fromisoformat(ngay) - dt.timedelta(days=18)).isoformat()
    truoc = [y for d, y in sorted(ls.items()) if d <= moc]
    xu = 'ngang' if not truoc or abs(v - truoc[-1]) < b['nguong'] else 'tang' if v > truoc[-1] else 'giam'
    J.setdefault('bien', {})[k] = dict({a: z for a, z in cu.items() if a not in ('loi',)}, ten=b['ten'], dv=b['dv'], gia_tri=v, ky=f'{ngay[8:10]}/{ngay[5:7]}/{ngay[:4]}',
                                       ngay=ngay, xu_huong=xu, nguon=nguon, ly_do=f'{nguon}, số ngày {ngay[8:10]}/{ngay[5:7]}/{ngay[:4]}.', truc_tiep=True)
    f.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding='utf-8')
    return True


def main(a):
    state = Path(a[0] if a else 'port/state/vi_mo')
    hom = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date().isoformat()
    for k, urls, doc, ng in (('ls_lien_nh_vn', SBV, doc_sbv, 'Ngân hàng Nhà nước'), ('tpcp_10y_vn', (VIRA,), doc_vira, 'VIRA, bản tin hằng ngày')):
        x = tai(urls, doc)
        if not x:
            print(f'::warning::Vĩ mô VN: không lấy được {BIEN[k]["ten"]} — giữ số cũ')
        elif cap_nhat(state, k, x, ng, hom):
            print(f'{BIEN[k]["ten"]}: {x[1]}% ngày {x[0]} ({ng})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
