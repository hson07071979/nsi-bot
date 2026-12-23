# -*- coding: utf-8 -*-
"""LÃI TIẾT KIỆM 12 THÁNG từ bảng niêm yết từng ngân hàng (anh Sơn chốt 21/12/2026: hiện cả quốc doanh lẫn tư nhân).

Trước đây lấy từ tiêu đề báo nên nhảy 10 → 9,1 → 8,6 → 5,5% tuỳ bài nói về ngân hàng nào, có cộng ưu đãi hay không.
Nay đọc bảng "tại quầy" (lãi thường, không tính bậc tiền gửi lớn) của trang so sánh, lấy TRUNG VỊ từng nhóm.
Không dùng AI. Bảng thiếu ngân hàng, số vô lý, hoặc lệch quá xa bản trước → không ghi, giữ số cũ.
24/12/2026: ba nguồn (Cake, trang dữ liệu CafeF, file dữ liệu của CafeF). Hai nguồn đầu cùng đọc được mà lệch nhau > 0,3 điểm
→ không ghi, chờ người xem. (24hMoney, Techcombank niêm yết lãi TRỰC TUYẾN, cao hơn tại quầy ~0,5 điểm: không dùng lẫn.)

Dùng:  python vimo/lai_suat.py <thư mục state>   → <state>/lai_suat.json
"""
import datetime as dt
import html
import json
import re
import statistics as st
import sys
from pathlib import Path

import requests

URL = 'https://cake.vn/tin-tuc/tai-chinh/lai-suat-gui-tiet-kiem-ngan-hang-nao-cao-nhat'
CAFEF = 'https://cafef.vn/du-lieu/lai-suat-ngan-hang.chn'
CAFEF_JSON = 'https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/Liveboard/all_banks_interest_rates.json'
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36'}
QUOC_DOANH = {'agribank': 'Agribank', 'bidv': 'BIDV', 'vietcombank': 'Vietcombank', 'vietinbank': 'VietinBank'}
# ngân hàng tư nhân lớn trong nước; không gồm ngân hàng nước ngoài, ngân hàng đang tái cơ cấu
TU_NHAN = {'acb': 'ACB', 'mbbank': 'MB', 'mb': 'MB', 'techcombank': 'Techcombank', 'vpbank': 'VPBank', 'sacombank': 'Sacombank', 'shb': 'SHB',
           'hdbank': 'HDBank', 'vib': 'VIB', 'lpbank': 'LPBank', 'msb': 'MSB', 'ocb': 'OCB', 'tpbank': 'TPBank', 'eximbank': 'Eximbank',
           'seabank': 'SeABank', 'namabank': 'Nam A Bank'}


def _chu(x):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def bang(trang):
    """Bảng đầu tiên có cột '12 tháng' và đủ 4 ngân hàng quốc doanh = bảng tại quầy → {tên chuẩn hoá: lãi}."""
    for t in re.findall(r'<table.*?</table>', trang, re.S | re.I):
        dong = [[_chu(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', d, re.S | re.I)] for d in re.findall(r'<tr.*?</tr>', t, re.S | re.I)]
        cot = None
        for d in dong[:3]:
            cot = next((i for i, c in enumerate(d) if re.fullmatch(r'12\s*(tháng)?', c, re.I)), cot)
        if cot is None:
            continue
        ra = {}
        for d in dong:
            if len(d) <= cot:
                continue
            m = re.fullmatch(r'(\d{1,2}[.,]\d{1,2}|\d{1,2})\s*%?', d[cot])
            if m and 1 <= float(m.group(1).replace(',', '.')) <= 15 and not re.fullmatch(r'12\s*(tháng)?', d[cot], re.I):
                ra[re.sub(r'[^a-z0-9]', '', d[0].lower())] = float(m.group(1).replace(',', '.'))
        if set(QUOC_DOANH) <= set(ra):
            return ra
    return {}


def bang_json(j):
    """File dữ liệu CafeF: {Data: [{name, interestRates: [{deposit: 12, value}]}]} → {tên chuẩn hoá: lãi 12 tháng}."""
    ra = {}
    for x in (j or {}).get('Data') or []:
        v = next((r.get('value') for r in x.get('interestRates') or [] if r.get('deposit') == 12), None)
        if v and 1 <= float(v) <= 15:
            ra[re.sub(r'[^a-z0-9]', '', str(x.get('name')).lower())] = float(v)
    return ra


def lay():
    """[(tên nguồn, url, bảng)] của mọi nguồn đọc được."""
    ra = []
    for ten, url, doc in (('Cake', URL, lambda r: bang(r.text)), ('CafeF', CAFEF, lambda r: bang(r.text)), ('CafeF dữ liệu', CAFEF_JSON, lambda r: bang_json(r.json()))):
        try:
            h = requests.get(url, headers=UA, timeout=40)
            h.raise_for_status()
            h.encoding = 'utf-8'
            b = doc(h)
            if tinh(b)[0]:
                ra.append((ten, url, b))
            else:
                print(f'  {ten}: {tinh(b)[1]}')
        except Exception as e:
            print(f'  {ten}: {type(e).__name__}: {str(e)[:100]}')
        if len(ra) == 2:
            break
    return ra


def chon(ds, cu=None):
    """→ (bản ghi | None, lý do). Nguồn đầu đọc được, đối chứng bằng nguồn thứ hai nếu có."""
    if not ds:
        return None, 'cả ba nguồn đều không đọc được'
    ten, url, b = ds[0]
    r, ly = tinh(b, cu)
    if not r:
        return None, ly
    if len(ds) > 1:
        r2 = tinh(ds[1][2])[0]
        if any(abs(r[k] - r2[k]) > 0.3 for k in ('quoc_doanh', 'tu_nhan')):
            return None, f'{ten} {r["quoc_doanh"]}/{r["tu_nhan"]} lệch {ds[1][0]} {r2["quoc_doanh"]}/{r2["tu_nhan"]}'
        r['doi_chung'] = ds[1][0]
    r['nguon'] = url
    return r, None


def tinh(b, cu=None):
    """→ (bản ghi | None, lý do bỏ)."""
    q = {QUOC_DOANH[k]: v for k, v in b.items() if k in QUOC_DOANH}
    t = {TU_NHAN[k]: v for k, v in b.items() if k in TU_NHAN}
    if len(q) < 4 or len(t) < 8:
        return None, f'bảng thiếu ngân hàng (quốc doanh {len(q)}/4, tư nhân {len(t)})'
    r = dict(quoc_doanh=round(st.median(q.values()), 2), tu_nhan=round(st.median(t.values()), 2),
             tu_nhan_thap=min(t.values()), tu_nhan_cao=max(t.values()), chi_tiet=dict(quoc_doanh=q, tu_nhan=t), nguon=URL)
    if cu and any(abs(r[k] - cu[k]) > 1.5 for k in ('quoc_doanh', 'tu_nhan')):
        return None, f'lệch quá 1,5 điểm so bản trước ({cu["quoc_doanh"]}/{cu["tu_nhan"]} → {r["quoc_doanh"]}/{r["tu_nhan"]}), cần người xem'
    return r, None


def main(a):
    f = Path(a[0]) / 'lai_suat.json'
    try:
        cu = json.loads(f.read_text(encoding='utf-8'))
    except Exception:
        cu = None
    try:
        r, ly = chon(lay(), cu)
    except Exception as e:
        r, ly = None, f'{type(e).__name__}: {str(e)[:120]}'
    if not r:
        print(f'::warning::Lãi tiết kiệm: giữ số cũ — {ly}')
        return 0
    r['ngay'] = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date().isoformat()
    for k in ('quoc_doanh', 'tu_nhan'):
        d = r[k] - cu[k] if cu else 0
        r[f'xu_{k}'] = 'tang' if d > 0.04 else 'giam' if d < -0.04 else (cu or {}).get(f'xu_{k}', 'ngang')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'lãi tiết kiệm 12 tháng: quốc doanh {r["quoc_doanh"]}% · tư nhân {r["tu_nhan"]}% ({r["tu_nhan_thap"]}–{r["tu_nhan_cao"]}, {len(r["chi_tiet"]["tu_nhan"])} ngân hàng)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:] or ['port/state/vi_mo']))
