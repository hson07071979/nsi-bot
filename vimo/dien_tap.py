# -*- coding: utf-8 -*-
"""DIỄN TẬP nguồn Toàn cảnh: hỏi THẲNG từng nguồn của từng biến (kể cả dự phòng), in cái nào sống, lệch bao nhiêu so với nguồn đầu.
Không ghi gì. Thoát 1 nếu có biến không còn nguồn nào sống."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cao  # noqa: E402
import lai_suat as L  # noqa: E402
import nguon as N  # noqa: E402
import vn_ngay as V  # noqa: E402

chet, mot = [], []
for k, b in cao.BIEN.items():
    kq = []
    for ng, ma in b.get('nguon') or []:
        try:
            x = N.NGUON[ng](ma)
        except Exception as e:
            x = []; print('  ', k, ng, type(e).__name__)
        kq.append((ng, x[-1] if x else None))
    song = [y for _, y in kq if y]
    if b.get('nguon'):
        print(f'{k:16s}', ' | '.join(f'{ng}: {y[0]} {y[1]:.4g}' if y else f'{ng}: CHẾT' for ng, y in kq))
        (chet if not song else mot if len(song) == 1 else []).append(k)
print('\nkhông còn nguồn nào:', chet or 'không có', '\nchỉ còn 1 nguồn sống:', mot)
ds = []
goc = L.lay
import requests  # noqa: E402
for ten, url, doc in (('Cake', L.URL, lambda r: L.bang(r.text)), ('CafeF', L.CAFEF, lambda r: L.bang(r.text)), ('CafeF dữ liệu', L.CAFEF_JSON, lambda r: L.bang_json(r.json()))):
    try:
        h = requests.get(url, headers=L.UA, timeout=40); h.encoding = 'utf-8'
        ds.append((ten, url, doc(h)))
        print('lãi tiết kiệm', ten, len(ds[-1][2]), 'ngân hàng', {a: c for a, c in (L.tinh(ds[-1][2])[0] or {}).items() if a in ('quoc_doanh', 'tu_nhan')}, L.tinh(ds[-1][2])[1] or '')
    except Exception as e:
        print('lãi tiết kiệm', ten, type(e).__name__)
print('→', L.chon(goc()))
a, b = V.tai(V.SBV, V.doc_sbv), V.tai((V.VIRA,), V.doc_vira)
print('liên ngân hàng (NHNN):', a, '· trái phiếu 10 năm (VIRA):', b)
sys.exit(1 if chet or not a or not b or not L.chon(goc())[0] else 0)
