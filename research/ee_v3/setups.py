# -*- coding: utf-8 -*-
"""EE-V3 — BA SETUP ĐỘC LẬP: Pivot Retest (PR), Capitulation V-Reversal (CV), Trend Continuation (TC).

Mọi ngưỡng ở HYP là GIẢ THUYẾT BAN ĐẦU hoặc ràng buộc giao dịch của anh Sơn — KHÔNG phải giá trị đã tối ưu.
Tín hiệu sinh ra ở ĐÓNG CỬA phiên t, chỉ dùng dữ liệu <= t; lệnh (nếu có) đặt ở phiên t+1 (backtest.py).
Mỗi tín hiệu mang danh sách điều kiện (tên, giá trị, ngưỡng, đạt?) để giải thích vì sao mua.
"""
import copy
import numpy as np
from .regime import UP, SIDE, DOWN

HYP = dict(
    # ---- Pivot Retest
    pr_bo_rv=1.5,          # KL phiên phá kháng cự >= 1,5× TB20
    pr_pivot_max_age=120,  # pivot đỉnh không quá 120 phiên tuổi
    pr_win=20,             # retest phải xảy ra trong 20 phiên sau breakout
    pr_touch=0.03,         # giá thấp nhất chạm lại trong +3% quanh mức pivot
    pr_hold=0.03,          # đóng cửa không thủng quá 3% dưới mức pivot
    pr_fail=0.05,          # đóng cửa < pivot −5% trước khi retest = breakout giả (bull trap) -> huỷ
    pr_dist_max=0.07,      # khoảng cách pivot 7% (ràng buộc người dùng): không mua khi đã cách pivot > 7%
    pr_rsi=50,             # RSI 50 (ràng buộc người dùng)
    pr_rv={UP: 1.0, SIDE: 1.0, DOWN: 1.5},
    # ---- Capitulation V-Reversal
    cv_depth={UP: 0.15, SIDE: 0.15, DOWN: 0.20},   # độ sâu 15–20% (ràng buộc người dùng)
    cv_rsi=30,             # RSI 30 (ràng buộc người dùng): RSI thấp nhất 10 phiên <= 30
    cv_cap_ret=-0.03, cv_cap_rv=1.8,               # ngày capitulation: giảm >= 3% với KL >= 1,8×
    cv_rev_rv=1.3, cv_rev_clv=0.6,                 # phiên đảo chiều: KL >= 1,3×, đóng cửa ở 40% trên của nến
    cv_max_rebound=0.15,   # chưa hồi quá 15% từ đáy (sau đó là vùng của cửa V PROD)
    cv_confirm2={UP: False, SIDE: False, DOWN: True},  # downtrend: xác nhận 2 phiên
    cv_cooldown=20,
    # ---- Trend Continuation
    tc_hi250=0.85,         # cách đỉnh 52 tuần <= 15%
    tc_touch_ma20=0.02,    # nhịp chỉnh chạm vùng MA20 (+2%) trong 5 phiên
    tc_rsi_floor=40,       # RSI không thủng 40 trong nhịp chỉnh
    tc_rsi=50,             # phiên tiếp diễn RSI >= 50
    tc_rv={UP: 1.0, SIDE: 1.3, DOWN: None},          # DOWN: tắt (biến thể nghiên cứu tc_in_down bật lại)
    tc_cooldown=10,
)


def hyp(over=None):
    h = copy.deepcopy(HYP)
    for k, v in (over or {}).items():
        h[k] = v
    return h


def _c(name, val, thr, ok, op='>='):
    v = None if val is None or (isinstance(val, float) and np.isnan(val)) else round(float(val), 4)
    t = None if thr is None else (round(float(thr), 4) if isinstance(thr, (int, float, np.floating)) else thr)
    return dict(dk=name, gia_tri=v, nguong=t, phep=op, dat=bool(ok))


def scan(ctx, setups=('PR', 'CV', 'TC'), H=None, t0=None, t1=None):
    """-> list tín hiệu (dict). ctx: context.build(...). t0/t1: khoảng phiên quét (chỉ số)."""
    H = H or hyp()
    px, F, U, reg, sym, cal = ctx['px'], ctx['F'], ctx['U'], ctx['regime']['label'], ctx['sym'], ctx['cal']
    o, h, l, c = px['o'], px['h'], px['l'], px['c']
    N, K = c.shape
    t0 = 1 if t0 is None else max(1, t0); t1 = N if t1 is None else t1
    out = []
    # trạng thái PR theo mã
    bo_t = np.full(K, -1); bo_lv = np.full(K, np.nan)
    last_cv = np.full(K, -10 ** 6); last_tc = np.full(K, -10 ** 6)
    # CV điều kiện thô (vector) để xác nhận 2 phiên
    with np.errstate(invalid='ignore'):
        capd = ((F['ret1'] <= H['cv_cap_ret']) & (F['relvol'] >= H['cv_cap_rv'])).astype(np.float32)
    from .features import rmax, lag
    cap10 = lag(rmax(capd, 10), 1)                 # có ngày capitulation trong 10 phiên trước t
    cv_raw_prev = np.zeros(K, dtype=bool)
    for t in range(t0, t1):
        g = reg[t]
        u = U[t]
        ct, ht, lt, ot = c[t], h[t], l[t], o[t]
        hp = h[t - 1]
        with np.errstate(invalid='ignore'):
            # ================= Pivot Retest =================
            if 'PR' in setups:
                # hết hạn / thất bại
                act = bo_t >= 0
                exp_ = act & ((t - bo_t) > H['pr_win'])
                fail = act & (ct < bo_lv * (1 - H['pr_fail']))
                bo_t[exp_ | fail] = -1
                act = bo_t >= 0
                lv = bo_lv
                rv_thr = H['pr_rv'][g]
                conf = (ct > hp) | ((F['clv'][t] >= 0.67) & (ct > ot))
                retest = (act & (t - bo_t >= 2) & (lt <= lv * (1 + H['pr_touch'])) & (ct >= lv * (1 - H['pr_hold']))
                          & (ct <= lv * (1 + H['pr_dist_max'])) & conf & (F['rsi'][t] >= H['pr_rsi'])
                          & (F['relvol'][t] >= rv_thr) & u)
                for j in np.where(retest)[0]:
                    L = float(lv[j])
                    out.append(_sig('PR', t, j, ctx, g, inval=L * (1 - H['pr_hold']) * 0.99, level=L, conds=[
                        _c('Phá pivot đỉnh (phiên)', float(bo_t[j]), None, True, 'idx'),
                        _c('Mức pivot (giá ĐC)', L, None, True, '='),
                        _c('Giá thấp chạm lại pivot', lt[j] / L - 1, H['pr_touch'], True, '<='),
                        _c('Đóng cửa giữ trên pivot', ct[j] / L - 1, -H['pr_hold'], True, '>='),
                        _c('Khoảng cách tới pivot', ct[j] / L - 1, H['pr_dist_max'], True, '<='),
                        _c('Nến xác nhận (vượt đỉnh hôm qua / đóng 1/3 trên)', F['clv'][t, j], 0.67, True, 'or'),
                        _c('RSI(14)', F['rsi'][t, j], H['pr_rsi'], True),
                        _c('KL / TB20', F['relvol'][t, j], rv_thr, True)]))
                bo_t[retest] = -1
                # breakout mới (chỉ khi chưa có trạng thái)
                php = F['pv_ph'][t - 1]
                bo = ((bo_t < 0) & (ct > php) & (c[t - 1] <= php) & (F['relvol'][t] >= H['pr_bo_rv'])
                      & (F['clv'][t] >= 0.5) & (F['pv_ph_age'][t - 1] <= H['pr_pivot_max_age']))
                bo_t[bo] = t; bo_lv[bo] = php[bo]
            # ================= Capitulation V-Reversal =================
            if 'CV' in setups:
                dep = H['cv_depth'][g]
                lo10 = F['lo10'][t]
                raw = ((1 - lo10 / F['hi60'][t] >= dep) & (F['rsi_min10'][t] <= H['cv_rsi']) & (cap10[t] > 0)
                       & (lt > lo10) & (ct > F['hi3_prev'][t]) & (F['clv'][t] >= H['cv_rev_clv'])
                       & (F['relvol'][t] >= H['cv_rev_rv']) & (F['ret1'][t] > 0) & (ct / lo10 - 1 <= H['cv_max_rebound']))
                if H['cv_confirm2'][g]:
                    sig = cv_raw_prev & (ct > hp) & (ct > c[t - 1]) & (ct / F['lo10'][t] - 1 <= H['cv_max_rebound'])
                else:
                    sig = raw
                sig = sig & u & ((t - last_cv) > H['cv_cooldown'])
                for j in np.where(sig)[0]:
                    V = float(F['lo10'][t, j])
                    out.append(_sig('CV', t, j, ctx, g, inval=V * 0.99, level=V, vlow=V, conds=[
                        _c('Độ sâu điều chỉnh từ đỉnh 60 phiên', 1 - V / F['hi60'][t, j], dep, True),
                        _c('RSI thấp nhất 10 phiên', F['rsi_min10'][t, j], H['cv_rsi'], True, '<='),
                        _c('Có ngày capitulation (giảm>=3%, KL>=1,8×) trong 10 phiên', float(cap10[t, j]), 1, True),
                        _c('Đóng cửa > đỉnh 3 phiên trước', ct[j] / F['hi3_prev'][t, j] - 1, 0, True, '>'),
                        _c('Vị trí đóng cửa trong nến', F['clv'][t, j], H['cv_rev_clv'], True),
                        _c('KL / TB20 phiên đảo chiều', F['relvol'][t, j], H['cv_rev_rv'], True),
                        _c('Đã hồi từ đáy', ct[j] / V - 1, H['cv_max_rebound'], True, '<='),
                        _c('Xác nhận 2 phiên (downtrend)', 1.0 if H['cv_confirm2'][g] else 0.0, None, True, 'info')]))
                    last_cv[j] = t
                cv_raw_prev = raw & u
            # ================= Trend Continuation =================
            if 'TC' in setups:
                rv_thr = H['tc_rv'][g]
                if rv_thr is not None:
                    trend = ((ct > F['ma50'][t]) & (F['ma20'][t] > F['ma50'][t]) & (F['ma50_slope10'][t] > 0)
                             & (ct >= H['tc_hi250'] * F['hi250'][t]) & F['higher_low'][t])
                    lo5p = ctx['lo5'][t - 1]; c5 = ctx['c5min'][t]
                    pull = ((lo5p <= F['ma20'][t - 1] * (1 + H['tc_touch_ma20'])) & (c5 >= F['ma50'][t] * 0.98)
                            & (F['rsi_min5'][t] >= H['tc_rsi_floor']))
                    res = ((ct > hp) & (F['rsi'][t] >= H['tc_rsi']) & (F['relvol'][t] >= rv_thr) & (F['clv'][t] >= 0.5))
                    sig = trend & pull & res & u & ((t - last_tc) > H['tc_cooldown'])
                    for j in np.where(sig)[0]:
                        inv = float(min(ctx['lo5'][t, j], F['ma50'][t, j]))
                        out.append(_sig('TC', t, j, ctx, g, inval=inv * 0.99, level=float(F['ma20'][t, j]), conds=[
                            _c('Đóng cửa > MA50, MA20 > MA50, MA50 dốc lên', float(F['ma50_slope10'][t, j]), 0, True, '>'),
                            _c('Cách đỉnh 52 tuần', ct[j] / F['hi250'][t, j], H['tc_hi250'], True),
                            _c('Đáy 20 phiên cao hơn 20 phiên trước (cấu trúc nền)', 1.0, 1, True),
                            _c('Nhịp chỉnh chạm vùng MA20', lo5p[j] / F['ma20'][t - 1, j] - 1, H['tc_touch_ma20'], True, '<='),
                            _c('RSI thấp nhất 5 phiên', F['rsi_min5'][t, j], H['tc_rsi_floor'], True),
                            _c('Đóng cửa > đỉnh hôm qua', ct[j] / hp[j] - 1, 0, True, '>'),
                            _c('RSI(14)', F['rsi'][t, j], H['tc_rsi'], True),
                            _c('KL / TB20', F['relvol'][t, j], rv_thr, True)]))
                        last_tc[j] = t
    return out


def _sig(setup, t, j, ctx, g, inval, level, conds, vlow=None):
    F = ctx['F']
    return dict(setup=setup, t=int(t), j=int(j), sym=str(ctx['sym'][j]), date=str(ctx['cal'][t]), regime=str(g),
                inval=float(inval), level=float(level), vlow=(None if vlow is None else float(vlow)),
                close=float(ctx['px']['c'][t, j]), rsi=float(F['rsi'][t, j]), relvol=float(F['relvol'][t, j]),
                beta=(float(F['beta120'][t, j]) if 'beta120' in F and F['beta120'][t, j] == F['beta120'][t, j] else None),
                group=ctx['group'][j], conds=conds,
                ly_do=_explain(setup, conds, g))


def _explain(setup, conds, g):
    name = dict(PR='Retest pivot', CV='Đảo chiều chữ V sau capitulation', TC='Tiếp diễn xu hướng')[setup]
    key = ', '.join(f"{c['dk']} {c['gia_tri']}" for c in conds if c['phep'] not in ('idx', 'info'))[:400]
    return f"{name} — thị trường {g}: {key}"
