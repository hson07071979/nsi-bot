# -*- coding: utf-8 -*-
"""TÍN HIỆU GIÁ CHO MÁY SÀNG V4 (22/11/2026 — thay pool tuần của V3, anh Sơn chốt "bộ máy cũ cook đi").

Chỉ tính đúng những gì máy sàng cần, cho đúng rổ 120:
  tu_dinh      giá / đỉnh 250 phiên − 1
  vi_tri_52w   (giá − đáy 250 phiên) / (đỉnh − đáy)  — thấp = nền dưới
  nen30        đỉnh / đáy 30 phiên − 1                 — nền chặt
  vol_ratio    khối lượng TB 20 phiên / TB 120 phiên  — < 1 = khối lượng co, ≤ 0,7 = cạn (xiết nền)
  nganh_tu_dinh trung vị tu_dinh của các mã cùng ngành trong rổ (≥ 3 mã)
Nguồn giá: data/port_gia.npz (giá ĐIỀU CHỈNH từ 2019 + khối lượng, dây chuyền hằng ngày cắt sẵn); không có thì
nến 240 phiên của trang (giá thô — ghi rõ ở `nguon_gia`). Không cào thêm gì.
"""
from __future__ import annotations

import os
from pathlib import Path
from statistics import median

REPO = Path(__file__).resolve().parents[2]


def dac_trung(closes, vols=None) -> dict:
    c = [float(x) for x in (closes or []) if isinstance(x, (int, float)) and x == x and x > 0]
    out = dict(tu_dinh=None, vi_tri_52w=None, nen30=None, vol_ratio=None, so_phien=len(c))
    if len(c) >= 120:
        w = c[-250:]
        hi, lo = max(w), min(w)
        out['tu_dinh'] = round(c[-1] / hi - 1, 4)
        out['vi_tri_52w'] = round((c[-1] - lo) / (hi - lo), 3) if hi > lo else None
    if len(c) >= 30:
        n = c[-30:]
        out['nen30'] = round(max(n) / min(n) - 1, 4)
    v = [float(x) for x in (vols or []) if isinstance(x, (int, float)) and x == x]
    if len(v) >= 120:
        a, b = sum(v[-20:]) / 20, sum(v[-120:]) / 120
        out['vol_ratio'] = round(a / b, 3) if b > 0 else None
    return out


def _npz():
    f = Path(os.environ.get('PORT_GIA') or REPO / 'data' / 'port_gia.npz')
    if not f.exists():
        return None
    import numpy as np
    z = np.load(f, allow_pickle=True)
    return dict(sym=[str(x) for x in z['sym']], adj=z['adj'], vol=z['vol'] if 'vol' in z.files else None)


def bang(ro: list[str], D: dict) -> list[dict]:
    """→ [{ma, f, nganh_tu_dinh, nguon_gia}] cho từng mã trong rổ."""
    pg = _npz()
    idx = {s: j for j, s in enumerate(pg['sym'])} if pg else {}
    candles = D.get('candles') or {}
    lk = D.get('lookup') or {}
    rows = []
    for m in ro:
        c = v = None
        nguon = 'thiếu giá'
        if m in idx:
            import numpy as np
            a = pg['adj'][:, idx[m]].astype(float)
            ok = np.isfinite(a)
            if ok.sum() >= 120:
                c = list(a[ok][-260:])
                v = list(pg['vol'][:, idx[m]].astype(float)[ok][-260:]) if pg.get('vol') is not None else None
                nguon = 'giá điều chỉnh (port_gia.npz)'
        if c is None:
            bars = (candles.get(m) or {}).get('bars') or []
            if bars:
                c = [b[4] for b in bars if len(b) >= 5]
                v = [b[5] for b in bars if len(b) >= 6] or None
                nguon = 'nến 240 phiên của trang (giá thô)'
        if v is None:   # npz cũ chưa có cột khối lượng → lấy khối lượng từ nến trang
            bars = (candles.get(m) or {}).get('bars') or []
            v = [b[5] for b in bars if len(b) >= 6] or None
        rows.append(dict(ma=m, nganh=(lk.get(m) or {}).get('sector') or '', f=dac_trung(c, v), nguon_gia=nguon))
    theo: dict[str, list[float]] = {}
    for r in rows:
        if r['f']['tu_dinh'] is not None and r['nganh']:
            theo.setdefault(r['nganh'], []).append(r['f']['tu_dinh'])
    tv = {k: median(x) for k, x in theo.items() if len(x) >= 3}
    for r in rows:
        nt = tv.get(r['nganh'])
        r['nganh_tu_dinh'] = round(nt, 4) if nt is not None else None
        r['vi_sao'] = []
    return rows
