# -*- coding: utf-8 -*-
"""BSR dựng lại 29/12/2026 sau khi công ty công bố ước 2026 và kế hoạch 2027. Chạy: python phan_tich/mo_hinh/bsr_2912.py
Nguồn: Vietstock, FILI, Người Quan Sát 28/12/2026 (ước 2026: DT 215.000, LNTT ~28.500; kế hoạch 2027: DT 180.000, LNTT 5.012, dừng 32 ngày);
BCTC các năm: biên gộp 2018–2025 4,5 · 3,9 · âm · 7,6 · 9,6 · 6,6 · 0,4 · 4,3 (%)."""
import json, os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP, GIA, NGAY = 5007.81, 17800, '2026-12-28'
TL = 24899 / 27998                       # phần còn lại cho cổ đông mẹ sau thuế, 9T/2026
lntt26, dt26 = 28500, 215000
ln26 = round(lntt26 * TL); q4 = round(ln26 - 24899)
KB = dict(xau=dict(dt=180000, gop=None, lntt=5012, bh=1800, tc=1600, pe=7),        # đúng kế hoạch công ty
          co_so=dict(dt=180000, gop=.066, bh=1800, tc=1600, pe=7),                  # biên gộp bằng năm 2023
          tot=dict(dt=205000, gop=.09, bh=1900, tc=2000, pe=8))                    # gần đỉnh trước đây 2022 (9,6%)
for k in KB.values():
    if k['gop'] is None: k['gop'] = (k['lntt'] + k['bh'] - k['tc']) / k['dt']
    k['lg'] = k['dt'] * k['gop']; k['lntt'] = k['lg'] - k['bh'] + k['tc']
    k['ln'] = round(k['lntt'] * TL); k['eps'] = round(k['ln'] / CP * 1000); k['gia'] = int(round(k['ln'] / CP * 1000 * k['pe'] / 100) * 100)
X, C, T = KB['xau'], KB['co_so'], KB['tot']
if __name__ == '__main__':
    print(dict(ln26=ln26, q4=q4, eps26=round(ln26 / CP * 1000)))
    for n, k in KB.items(): print(n, {a: round(b, 4) for a, b in k.items()}, f"{k['gia'] / GIA - 1:+.1%}", 'P/B', round(k['gia'] / (83525 / CP * 1000), 2))
    d = lambda **z: ((lambda k: (k['dt'] * k['gop'] - k['bh'] + k['tc']) * TL / CP * k['pe'])({**C, **z}) - C['ln'] / CP * C['pe'])
    print('nhạy: pe', C['eps'] / 1000, 'biên +1', round(d(gop=C['gop'] + .01), 2), 'dt +5%', round(d(dt=C['dt'] * 1.05), 2), 'bh +5%', round(d(bh=C['bh'] * 1.05), 2))
    ln24 = 631
    print('stress pe hôm nay', GIA / (ln26 / CP * 1000), 'DSC', 13300 / GIA - 1, 'pe nay TTM', GIA / (27961 / CP * 1000), '2024-like P/B .3', .3 * 83525 / CP)
