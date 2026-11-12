# -*- coding: utf-8 -*-
"""EE-V3 — ĐẶC TRƯNG CHUẨN HOÁ, POINT-IN-TIME (chỉ dùng dữ liệu <= phiên t).

Mọi mảng trả về có dạng [N phiên, K mã]. Giá trị ở hàng t CHỈ phụ thuộc hàng 0..t của đầu vào.
Bất biến này được khoá bằng tests/test_ee_v3.py (cắt cụt dữ liệu / làm nhiễu tương lai).

Quy ước giá:
  * Đặc trưng kỹ thuật dùng giá ĐIỀU CHỈNH (AdjOpen/High/Low/Close) — tỷ lệ % trong cửa sổ không bị
    méo bởi chia cổ tức/thưởng. Hệ số điều chỉnh của FireAnt là hằng số nhân trên đoạn trước sự kiện,
    nên mọi tỷ số trong cùng cửa sổ là bất biến theo thời điểm tải dữ liệu.
  * Giới hạn trần/sàn, bước giá, khả năng khớp: dùng giá THÔ (PriceOpen/High/Low/Basic) — xem backtest.py.

Không file nào trong PROD import module này.
"""
import numpy as np

F32 = np.float32


# ---------------------------------------------------------------- tiện ích nhân quả
def _roll(a, n, fn):
    """Cửa sổ trượt KẾT THÚC tại t (bao gồm t), độ dài n. NaN nếu < n hàng."""
    out = np.full(a.shape, np.nan, dtype=F32)
    if a.shape[0] < n:
        return out
    from numpy.lib.stride_tricks import sliding_window_view
    w = sliding_window_view(a, n, axis=0)
    with np.errstate(all='ignore'):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            out[n - 1:] = fn(w, axis=-1)
    return out


def rmax(a, n): return _roll(a, n, np.nanmax)
def rmin(a, n): return _roll(a, n, np.nanmin)
def rmean(a, n): return _roll(a, n, np.nanmean)


def lag(a, k=1):
    out = np.full(a.shape, np.nan, dtype=F32)
    if k < a.shape[0]:
        out[k:] = a[:-k]
    return out


def ffill(a):
    """Lấp tiến theo thời gian (chỉ dùng quá khứ)."""
    out = a.astype(F32).copy()
    for i in range(1, out.shape[0]):
        m = np.isnan(out[i])
        if m.any():
            out[i, m] = out[i - 1, m]
    return out


# ---------------------------------------------------------------- chỉ báo
def rsi_wilder(close, n=14):
    """RSI(14) Wilder. Phiên NaN (ngừng giao dịch) giữ nguyên trạng thái, không reset.
    Khởi tạo: trung bình đơn n biến động đầu tiên hợp lệ của từng mã."""
    N, K = close.shape
    out = np.full((N, K), np.nan, dtype=F32)
    ag = np.full(K, np.nan); al = np.full(K, np.nan)
    cnt = np.zeros(K, dtype=int); sg = np.zeros(K); sl = np.zeros(K)
    prev = np.full(K, np.nan)
    for t in range(N):
        c = close[t].astype(np.float64)
        ok = ~np.isnan(c) & ~np.isnan(prev)
        ch = np.where(ok, c - prev, 0.0)
        g = np.where(ch > 0, ch, 0.0); l = np.where(ch < 0, -ch, 0.0)
        init = ok & np.isnan(ag)
        sg[init] += g[init]; sl[init] += l[init]; cnt[init] += 1
        done = init & (cnt >= n)
        ag[done] = sg[done] / n; al[done] = sl[done] / n
        run = ok & ~init & ~np.isnan(ag)
        ag[run] = (ag[run] * (n - 1) + g[run]) / n
        al[run] = (al[run] * (n - 1) + l[run]) / n
        have = ~np.isnan(ag) & ~np.isnan(c)
        with np.errstate(all='ignore'):
            rs = ag / np.where(al > 0, al, np.nan)
            r = np.where(al > 0, 100 - 100 / (1 + rs), np.where(ag > 0, 100.0, 50.0))
        out[t, have] = r[have]
        prev = np.where(np.isnan(c), prev, c)
    return out


def relvol(vol, n=20):
    """Khối lượng phiên t / TB n phiên TRƯỚC t (không tính t — tránh tự pha loãng)."""
    base = lag(rmean(vol, n), 1)
    with np.errstate(all='ignore'):
        return (vol / np.where(base > 0, base, np.nan)).astype(F32)


def atr_pct(h, l, c, n=14):
    pc = lag(c, 1)
    tr = np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))
    with np.errstate(all='ignore'):
        return (rmean(tr, n) / c).astype(F32)


def pivots(h, l, k=3):
    """Pivot fractal k-k. Pivot tại p chỉ được BIẾT ở phiên p+k (khi đủ k nến bên phải).
    Trả về mức pivot đỉnh/đáy GẦN NHẤT ĐÃ XÁC NHẬN tính tới t, và tuổi (số phiên từ lúc xác nhận).
    Vì chỉ dùng cửa sổ kết thúc tại t, một pivot đã công bố không bao giờ bị vẽ lại (no repaint)."""
    N, K = h.shape
    w = 2 * k + 1
    hm = rmax(h, w); lm = rmin(l, w)
    hk = lag(h, k); lk = lag(l, k)
    with np.errstate(invalid='ignore'):
        is_ph = (hk == hm) & ~np.isnan(hk)
        is_pl = (lk == lm) & ~np.isnan(lk)
    ph = np.where(is_ph, hk, np.nan).astype(F32)
    pl = np.where(is_pl, lk, np.nan).astype(F32)
    ph_f = ffill(ph); pl_f = ffill(pl)
    age_h = np.full((N, K), np.nan, dtype=F32); age_l = np.full((N, K), np.nan, dtype=F32)
    ah = np.full(K, np.nan); al_ = np.full(K, np.nan)
    for t in range(N):
        ah = np.where(is_ph[t], 0, ah + 1); al_ = np.where(is_pl[t], 0, al_ + 1)
        age_h[t] = ah; age_l[t] = al_
    return dict(is_ph=is_ph, is_pl=is_pl, ph=ph_f, pl=pl_f, ph_age=age_h, pl_age=age_l)


def close_loc(h, l, c):
    """Vị trí đóng cửa trong biên độ phiên: 0 = đáy, 1 = đỉnh."""
    rng = h - l
    with np.errstate(all='ignore'):
        return np.where(rng > 0, (c - l) / rng, 0.5).astype(F32)


def beta(ret, mret, n=120):
    """Beta trượt n phiên so với VN-Index, chỉ dùng quá khứ (kể cả t)."""
    N, K = ret.shape
    out = np.full((N, K), np.nan, dtype=F32)
    m = mret.reshape(-1, 1).astype(np.float64)
    r = ret.astype(np.float64)
    for t in range(n - 1, N):
        R = r[t - n + 1:t + 1]; M = m[t - n + 1:t + 1]
        ok = ~np.isnan(R) & ~np.isnan(M)
        cntv = ok.sum(0)
        Mm = np.where(ok, M, 0).sum(0) / np.maximum(cntv, 1)
        Rm = np.where(ok, R, 0).sum(0) / np.maximum(cntv, 1)
        cov = np.where(ok, (R - Rm) * (M - Mm), 0).sum(0)
        var = np.where(ok, (M - Mm) ** 2, 0).sum(0)
        b = np.where((cntv >= int(n * 0.8)) & (var > 0), cov / np.where(var > 0, var, 1), np.nan)
        out[t] = b
    return out


# ---------------------------------------------------------------- bộ đặc trưng chuẩn
def build(px, mret=None, pivot_k=3):
    """px: dict mảng [N,K]: o,h,l,c (điều chỉnh), v (khối lượng). mret: lợi suất VN-Index [N] (tuỳ chọn).
    -> dict đặc trưng, tất cả point-in-time."""
    o, h, l, c, v = px['o'], px['h'], px['l'], px['c'], px['v']
    F = {}
    F['rsi'] = rsi_wilder(c, 14)
    F['rsi_min5'] = rmin(F['rsi'], 5)
    F['rsi_min10'] = rmin(F['rsi'], 10)
    F['relvol'] = relvol(v, 20)
    with np.errstate(all='ignore'):
        F['ret1'] = (c / lag(c, 1) - 1).astype(F32)
        F['ret60'] = (c / lag(c, 60) - 1).astype(F32)
    F['atr'] = atr_pct(h, l, c, 14)
    F['ma20'] = rmean(c, 20); F['ma50'] = rmean(c, 50); F['ma200'] = rmean(c, 200)
    F['ma50_slope10'] = (F['ma50'] / lag(F['ma50'], 10) - 1).astype(F32)
    F['hi60'] = rmax(h, 60); F['hi250'] = rmax(h, 250)
    with np.errstate(all='ignore'):
        F['dd60'] = (1 - c / F['hi60']).astype(F32)              # độ sâu điều chỉnh từ đỉnh 1 quý
        F['dd250'] = (1 - c / F['hi250']).astype(F32)
    F['lo10'] = rmin(l, 10); F['lo10_prev'] = lag(F['lo10'], 1)
    F['hi3_prev'] = lag(rmax(h, 3), 1)
    F['clv'] = close_loc(h, l, c)
    # cấu trúc nền: biên độ đóng cửa 60 phiên (≈ 1 quý) KẾT THÚC Ở t-1, và đáy cao dần
    hi_b = lag(rmax(c, 60), 1); lo_b = lag(rmin(c, 60), 1)
    with np.errstate(all='ignore'):
        F['base60_rng'] = ((hi_b - lo_b) / lo_b).astype(F32)
    F['base60_lo'] = lo_b; F['base60_hi'] = hi_b
    lo20 = rmin(l, 20); lo20p = lag(lo20, 20)
    with np.errstate(invalid='ignore'):
        F['higher_low'] = (lo20 > lo20p)
    P = pivots(h, l, pivot_k)
    F.update({'pv_' + k: v_ for k, v_ in P.items()})
    with np.errstate(all='ignore'):
        F['dist_ph'] = (c / P['ph'] - 1).astype(F32)             # khoảng cách tới kháng cự pivot gần nhất
        F['dist_pl'] = (c / P['pl'] - 1).astype(F32)             # khoảng cách tới hỗ trợ pivot gần nhất
    # ngày phân phối của từng mã: giảm >= 1% với KL >= 1,2× TB20 trước đó
    with np.errstate(invalid='ignore'):
        dist = ((F['ret1'] <= -0.01) & (F['relvol'] >= 1.2)).astype(F32)
    F['dist10'] = _roll(dist, 10, np.nansum)
    if mret is not None:
        F['beta120'] = beta(F['ret1'], mret, 120)
    return F


def px_from(d):
    """Lấy bộ giá điều chỉnh từ fa.npz (engine2.load()[0])."""
    return dict(o=d['AdjOpen'], h=d['AdjHigh'], l=d['AdjLow'], c=d['AdjClose'], v=d['Volume'])
