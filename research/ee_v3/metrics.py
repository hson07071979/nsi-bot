# -*- coding: utf-8 -*-
"""EE-V3 — số đo theo setup (sau phí), theo regime, theo nhóm; cảnh báo mẫu nhỏ."""
import numpy as np

SMALL, WARN = 30, 100


def sample_flag(n):
    if n < SMALL:
        return 'MẪU NHỎ (<30) — không kết luận'
    if n < WARN:
        return 'mẫu vừa (<100) — kết luận dè dặt'
    return 'đủ mẫu'


def stats(trades, include_open=False):
    T = [x for x in trades if include_open or not x.get('open_end')]
    n = len(T)
    if n == 0:
        return dict(n=0, canh_bao=sample_flag(0))
    r = np.array([x['pnl'] for x in T])
    w = r[r > 0]; ls = r[r <= 0]
    gp = w.sum(); gl = -ls.sum()
    mae = np.array([x['mae'] for x in T]); mfe = np.array([x['mfe'] for x in T])
    # MDD của chuỗi lệnh (mỗi lệnh 10% vốn, cộng dồn theo ngày bán) — xem thêm MDD danh mục ở chế độ portfolio
    order = np.argsort([x['exit'] for x in T])
    curve = np.cumprod(1 + 0.10 * r[order])
    mdd_seq = float((1 - curve / np.maximum.accumulate(curve)).max())
    return dict(n=n, win_rate=round(float((r > 0).mean()), 4), expectancy=round(float(r.mean()), 5),
                median=round(float(np.median(r)), 5), avg_win=round(float(w.mean()), 4) if len(w) else None,
                avg_loss=round(float(ls.mean()), 4) if len(ls) else None,
                profit_factor=(round(float(gp / gl), 3) if gl > 0 else None),
                mdd_seq_10pct=round(mdd_seq, 4),
                mae_mean=round(float(mae.mean()), 4), mae_p10=round(float(np.percentile(mae, 10)), 4),
                mfe_mean=round(float(mfe.mean()), 4), mfe_p90=round(float(np.percentile(mfe, 90)), 4),
                held_median=float(np.median([x['held'] for x in T])),
                t_stat=(round(float(r.mean() / (r.std(ddof=1) / np.sqrt(n))), 2) if n > 2 and r.std() > 0 else None),
                canh_bao=sample_flag(n))


def by(trades, key):
    g = {}
    for x in trades:
        g.setdefault(str(x.get(key)), []).append(x)
    return {k: stats(v) for k, v in sorted(g.items())}


def equity(eq):
    if not eq:
        return {}
    v = np.array([x[1] for x in eq], dtype=float)
    dd = 1 - v / np.maximum.accumulate(v)
    r = np.diff(v) / v[:-1]
    yrs = len(v) / 250
    return dict(total_return=round(float(v[-1] / v[0] - 1), 4), cagr=round(float((v[-1] / v[0]) ** (1 / yrs) - 1), 4) if yrs > 0 else None,
                maxdd=round(float(dd.max()), 4), sharpe=round(float(r.mean() / r.std() * np.sqrt(250)), 2) if r.std() > 0 else None,
                exposure_avg_n=round(float(np.mean([x[2] for x in eq])), 2), start=eq[0][0], end=eq[-1][0])


def exits_breakdown(trades):
    g = {}
    for x in trades:
        g.setdefault(x['rule'], []).append(x['pnl'])
    return {k: dict(n=len(v), tb=round(float(np.mean(v)), 4), thang=round(float(np.mean(np.array(v) > 0)), 3)) for k, v in g.items()}
