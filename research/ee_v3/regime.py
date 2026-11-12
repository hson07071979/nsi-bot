# -*- coding: utf-8 -*-
"""EE-V3 — PHÂN LOẠI THỊ TRƯỜNG 3 TRẠNG THÁI (uptrend / sideways / downtrend), point-in-time.

Giả thuyết ban đầu (CHƯA tối ưu, không chọn từ toàn bộ lịch sử):
  UP   : VNI > MA200  và MA50 > MA200  và MA50 dốc lên (20 phiên)
  DOWN : VNI < MA200  và MA50 < MA200  và MA50 dốc xuống (20 phiên)
  SIDE : còn lại
Chỉ dùng VN-Index tới hết phiên t. Đèn thị trường PROD (regime2) KHÔNG bị thay — chỉ đọc để bảng chéo.
"""
import json, datetime as dt
import numpy as np

UP, SIDE, DOWN = 'UP', 'SIDE', 'DOWN'


def _sma1(x, n):
    out = np.full(len(x), np.nan)
    for i in range(n - 1, len(x)):
        w = x[i - n + 1:i + 1]
        if np.isnan(w).sum() <= n * 0.2:
            out[i] = np.nanmean(w)
    return out


def classify(vni, slope_n=20):
    """vni: mảng giá đóng cửa VN-Index theo lịch phiên. -> list nhãn + các đường dùng để giải thích."""
    vni = np.asarray(vni, dtype=float)
    m50 = _sma1(vni, 50); m200 = _sma1(vni, 200)
    sl = np.full(len(vni), np.nan)
    sl[slope_n:] = m50[slope_n:] / m50[:-slope_n] - 1
    lab = []
    for i in range(len(vni)):
        c, a, b, s = vni[i], m50[i], m200[i], sl[i]
        if any(np.isnan(x) for x in (c, a, b, s)):
            lab.append(SIDE); continue
        if c > b and a > b and s > 0:
            lab.append(UP)
        elif c < b and a < b and s < 0:
            lab.append(DOWN)
        else:
            lab.append(SIDE)
    return dict(label=np.array(lab), vni=vni, ma50=m50, ma200=m200, slope50=sl)


def vni_series(cal, path='data/VNINDEX.json'):
    raw = json.load(open(path))
    vmap = {dt.datetime.utcfromtimestamp(t).date().isoformat(): c for t, c in zip(raw['t'], raw['c'])}
    x = np.array([vmap.get(str(d), np.nan) for d in cal], dtype=float)
    for i in range(1, len(x)):          # lấp tiến (quá khứ)
        if np.isnan(x[i]):
            x[i] = x[i - 1]
    return x


def market_ret(vni):
    r = np.full(len(vni), np.nan)
    r[1:] = vni[1:] / vni[:-1] - 1
    return r
