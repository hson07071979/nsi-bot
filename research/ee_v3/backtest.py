# -*- coding: utf-8 -*-
"""EE-V3 — BACKTEST THỰC TẾ HOÁ (chỉ nghiên cứu / Preview).

Khớp lệnh:
  * Tín hiệu ở đóng cửa t -> MUA ở giá MỞ CỬA t+1 (+trượt giá +phí mua 0,15%).
  * Không khớp nếu: mã ngừng giao dịch t+1; giá mở cửa THÔ chạm trần (>= trần − 1 bước giá); nến t+1 khoá trần
    (cao = thấp = trần); giá mở cửa đã thủng mức vô hiệu của setup (gap xuống = setup hỏng trước khi vào).
  * Khối lượng: tối đa liq_cap × GTGD TB20 (các phiên TRƯỚC t+1); làm tròn lô 100 cp; < 1 lô -> bỏ.
  * BÁN: quyết định ở đóng cửa t, khớp ở MỞ CỬA t+1 nếu (t+1) − phiên mua >= sell_from (mặc định 3 =
    hàng mua phiên T về chiều T+2, bán được từ phiên T+3 khi khớp ở giá mở cửa; giống PROD sell_from=3).
    Sàn khoá (mở cửa THÔ <= sàn + 1 bước và cao = thấp) -> không bán được, thử lại phiên sau.
    Trượt giá + phí bán 0,25% (đã gồm thuế).
  * Mã mất dữ liệu >= 20 phiên khi đang cầm -> đóng ở giá đóng cửa cuối cùng có dữ liệu ('DELISTED').
Hai chế độ:
  * 'trades'    : mỗi tín hiệu là một lệnh độc lập (không giới hạn vốn) — để đo thống kê theo setup.
  * 'portfolio' : NAV 1 tỷ, mỗi vị thế slot% NAV hiện tại, tối đa max_n mã, ưu tiên KL/TB20 cao -> đo MDD.
"""
import numpy as np
from .exits import decide, XH

EXEC = dict(fee_buy=0.0015, fee_sell=0.0025, slip=0.002, sell_from=3, liq_cap=0.05,
            nav0=1_000_000_000.0, slot=0.10, max_n=10, notional=100_000_000.0, cv_fail_block=20,
            delist_gap=20)

BAND = {'HNX': 0.10, 'UPCOM': 0.15}


def _tick(px, ex):
    if str(ex).upper() not in ('HOSE', 'HSX'):
        return 100.0
    return 10.0 if px < 10000 else (50.0 if px < 50000 else 100.0)


def limits(ctx, t, j):
    """(trần, sàn, bước) THÔ của phiên t. Tham chiếu = PriceBasic, thiếu thì đóng cửa thô t−1."""
    raw = ctx['raw']; ex = ctx['exch'][j]
    ref = raw['ref'][t, j] if raw.get('ref') is not None else np.nan
    if not (ref == ref and ref > 0):
        ref = raw['c'][t - 1, j] if t > 0 else np.nan
    if not (ref == ref and ref > 0):
        return None
    b = BAND.get(str(ex).upper(), 0.07)
    hi = ref * (1 + b); lo = ref * (1 - b)
    th = _tick(hi, ex); tl = _tick(lo, ex)
    return float(np.floor(round(hi / th, 6)) * th), float(np.ceil(round(lo / tl, 6)) * tl), th


def can_buy(ctx, t, j):
    raw = ctx['raw']; o = raw['o'][t, j]
    if not (o == o and o > 0):
        return False, 'ngừng giao dịch'
    lm = limits(ctx, t, j)
    if lm is None:
        return False, 'không có giá tham chiếu'
    ceil_, _, tk = lm
    if o >= ceil_ - tk + 1e-6:
        return False, 'mở cửa ở trần — không mua đuổi'
    if raw['h'][t, j] == raw['l'][t, j] and raw['h'][t, j] >= ceil_ - 1e-6:
        return False, 'khoá trần'
    return True, ''


def can_sell(ctx, t, j):
    raw = ctx['raw']; o = raw['o'][t, j]
    if not (o == o and o > 0):
        return False, 'ngừng giao dịch'
    lm = limits(ctx, t, j)
    if lm is None:
        return True, ''
    _, floor_, tk = lm
    if o <= floor_ + tk - 1e-6 and raw['h'][t, j] == raw['l'][t, j]:
        return False, 'khoá sàn'
    return True, ''


def run(ctx, signals, mode='trades', X=None, P=None, t_end=None):
    X = X or XH; P = dict(EXEC, **(P or {}))
    c = ctx['px']['c']; o = ctx['px']['o']; h = ctx['px']['h']; l = ctx['px']['l']
    N = c.shape[0] if t_end is None else t_end
    by_t = {}
    for s in signals:
        if s['t'] + 1 < N:
            by_t.setdefault(s['t'], []).append(s)
    pos = {}; trades = []; skipped = []; eq = []
    cash = P['nav0']; block_cv = {}
    last_seen = {}
    t_first = min(by_t) if by_t else 0
    for t in range(t_first, N):
        # ---- 1) khớp lệnh bán đã quyết định hôm trước (mở cửa t)
        for key in list(pos):
            p = pos[key]; j = p['j']
            if p.get('pending') and t - p['e'] >= P['sell_from']:
                ok, why = can_sell(ctx, t, j)
                if ok:
                    _close(p, t, float(o[t, j]), p['pending'], p['pending_info'], trades, P, ctx)
                    cash += p['proceeds']; del pos[key]
                    if p['setup'] == 'CV' and p['pending'] == 'SETUP_INVALIDATION':
                        block_cv[p['j']] = t + P['cv_fail_block']
                else:
                    p['blocked'] = p.get('blocked', 0) + 1
        # ---- 2) khớp lệnh mua của tín hiệu phiên t−1 (mở cửa t)
        todays = sorted(by_t.get(t - 1, []), key=lambda s: (-s['relvol'], s['sym'], s['setup']))
        for s in todays:
            j = s['j']; key = (s['setup'], j) if mode == 'trades' else j
            if key in pos:
                skipped.append(dict(s, bo_qua='đang cầm')); continue
            if s['setup'] == 'CV' and block_cv.get(j, -1) > t:
                skipped.append(dict(s, bo_qua='chặn bắt đáy lặp lại sau lệnh CV thất bại')); continue
            ok, why = can_buy(ctx, t, j)
            if not ok:
                skipped.append(dict(s, bo_qua=why)); continue
            oa = float(o[t, j])
            if oa < s['inval']:
                skipped.append(dict(s, bo_qua='mở cửa thủng mức vô hiệu (gap xuống)')); continue
            epx = oa * (1 + P['slip']) * (1 + P['fee_buy'])
            ar = float(ctx['raw']['o'][t, j]) / oa          # quy đổi giá điều chỉnh -> thô
            liq = float(ctx['tv20'][t, j]) * P['liq_cap'] if ctx['tv20'][t, j] == ctx['tv20'][t, j] else 0.0
            if mode == 'portfolio':
                if len(pos) >= P['max_n']:
                    skipped.append(dict(s, bo_qua='đủ số mã tối đa')); continue
                nav = cash + sum(_mv(q, t - 1, c) for q in pos.values())
                want = min(nav * P['slot'], cash, liq)
            else:
                want = min(P['notional'], liq)
            sh = int(want / (epx * ar) // 100 * 100)
            if sh < 100:
                skipped.append(dict(s, bo_qua='không đủ 1 lô sau giới hạn thanh khoản / tiền')); continue
            cost = sh * epx * ar
            if mode == 'portfolio':
                cash -= cost
            pos[key] = dict(setup=s['setup'], j=j, sym=s['sym'], e=t, sig_t=s['t'], sig_date=s['date'],
                            regime=s['regime'], group=s['group'], beta=s.get('beta'), inval=s['inval'],
                            epx_adj=epx, ar=ar, sh=sh, cost=cost, peak=0.0, b20=0, mae=0.0, mfe=0.0,
                            ly_do_mua=s['ly_do'])
        # ---- 3) đánh giá thoát ở đóng cửa t
        for key in list(pos):
            p = pos[key]; j = p['j']
            if c[t, j] == c[t, j]:
                last_seen[key] = t
                lo_ = l[t, j] / p['epx_adj'] - 1; hi_ = h[t, j] / p['epx_adj'] - 1
                if lo_ == lo_: p['mae'] = min(p['mae'], float(lo_))
                if hi_ == hi_: p['mfe'] = max(p['mfe'], float(hi_))
                if not p.get('pending'):
                    r = decide(p, t, ctx, X)
                    if r:
                        p['pending'], p['pending_info'] = r; p['dec_t'] = t
            elif t - last_seen.get(key, p['e']) >= P['delist_gap']:
                tl = last_seen.get(key, p['e'])
                _close(p, tl, float(c[tl, j]), 'DELISTED', dict(phien_cuoi=str(ctx['cal'][tl])), trades, P, ctx,
                       exec_t=tl)
                cash += p['proceeds']; del pos[key]
        if mode == 'portfolio':
            eq.append((str(ctx['cal'][t]), cash + sum(_mv(q, t, c) for q in pos.values()), len(pos)))
    for key, p in list(pos.items()):        # còn mở cuối kỳ: đánh dấu theo giá đóng cửa cuối
        tl = last_seen.get(key, p['e']); j = p['j']
        _close(p, tl, float(c[tl, j]), 'END', {}, trades, P, ctx, exec_t=tl, fee=False)
    return dict(trades=trades, skipped=skipped, eq=eq, mode=mode)


def _mv(p, t, c):
    v = c[t, p['j']]
    return (v if v == v else p['epx_adj']) * p['ar'] * p['sh']


def _close(p, t, px_adj, rule, info, trades, P, ctx, exec_t=None, fee=True):
    sp = px_adj * ((1 - P['slip']) * (1 - P['fee_sell']) if fee else 1.0)
    p['proceeds'] = p['sh'] * sp * p['ar']
    pnl = sp / p['epx_adj'] - 1
    trades.append(dict(setup=p['setup'], sym=p['sym'], sig_date=p['sig_date'], entry=str(ctx['cal'][p['e']]),
                       exit=str(ctx['cal'][t if exec_t is None else exec_t]), held=int(t - p['e']),
                       entry_px=round(p['epx_adj'], 3), exit_px=round(sp, 3), pnl=round(float(pnl), 5),
                       pnl_vnd=round(float(p['proceeds'] - p['cost'])), cost=round(float(p['cost'])),
                       mae=round(p['mae'], 4), mfe=round(p['mfe'], 4), peak_close=round(p['peak'], 4),
                       regime=p['regime'], group=p['group'], beta=p['beta'], rule=rule, rule_info=info,
                       dec_date=(str(ctx['cal'][p['dec_t']]) if p.get('dec_t') is not None else None),
                       sell_blocked=int(p.get('blocked', 0)), ly_do_mua=p['ly_do_mua'], open_end=(rule == 'END')))
