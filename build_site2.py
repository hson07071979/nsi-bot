# -*- coding: utf-8 -*-
"""DUNG TRANG WEB — gop du lieu + khuon + ma JavaScript thanh mot file index.html.

Ngoai du lieu backtest, trang con NHUNG SAN mot anh chup cua ba file song:
  data/portfolio.json  so lenh may chu tu ghi
  data/manual.json     so tay anh Son da dang
  data/config.json     dia chi cau noi real-time
Nho vay mo file bang duong dan file:// tren may van thay danh muc, thay vi mot
trang trong khong. Khi chay tren web that thi lop truc tiep tai lai ban moi hon
va de len anh chup nay.
"""
import json

data = json.load(open('data/site_data2.json'))

try:
    data['live'] = json.load(open('data/live_scan.json'))
except Exception:
    data['live'] = {'hits': [], 'asof': '', 'scanned': 0, 'universe': 0}

# --- cac khoi du lieu roi, nhung san lam anh chup du phong ---
# funda_series.json = chuoi 12 quy cua tung ma, cho trang Chi tiet ma. 0,5 MB —
# nhung thang vao trang thay vi tai rieng thi mo bang file tren may van xem duoc.
for khoa, duong in (('portfolio', 'data/portfolio.json'),
                    ('manual',    'data/manual.json'),
                    ('config',    'data/config.json'),
                    ('funda',     'data/funda_series.json'),
                    ('robust',    'data/robust.json'),
                    ('congb',     'data/cong_b.json'),
                    ('data_health', 'data/data_health.json'),
                    ('audit',     'evidence/audit_summary.json')):
    try:
        data[khoa] = json.load(open(duong, encoding='utf-8'))
    except Exception:
        data[khoa] = None

# Nut vuot cong dong tien (vuot.py, 11/10/2026): san nao dang duoc anh Son vuot cho dung phien
# nay -> trang hien canh bao "khong co tin hieu MUA". Rong = binh thuong.
import vuot
data['vuot_dong_tien'] = vuot.dang_vuot(data.get('asof'))

import site_ghep
html = site_ghep.ghep(data)
open('site/index.html', 'w', encoding='utf-8').write(html)
print('bytes', len(html))
