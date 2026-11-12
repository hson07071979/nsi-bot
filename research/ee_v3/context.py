# -*- coding: utf-8 -*-
"""EE-V3 — dựng bối cảnh dữ liệu point-in-time từ đúng nguồn của PROD (engine2.load() -> data/fa.npz).

CHỈ ĐỌC. Không ghi data/, site/, không đổi engine2.CFG / produce2.PROD.
Vũ trụ giao dịch theo từng phiên (giống PROD): TOP-N GTGD TB20 tại phiên t (vn300.build_topn),
vốn hoá phiên t-1 > 1.000 tỷ (engine2.mc_hieu_luc), >= 250 phiên lịch sử.
Dữ liệu FireAnt gồm cả mã đã huỷ niêm yết / xuống UPCOM (bootstrap: "ma da chet") -> không lọc sống sót.
"""
import numpy as np
from . import features as FT
from . import regime as RG

HIGH_BETA_SECTORS = ('Bất động sản',)          # + nhóm chứng khoán (engine.BROKERS)


def groups(sym, sect):
    from engine import BROKERS
    out = []
    for s in sym:
        s = str(s)
        if s in BROKERS:
            out.append('CHUNG_KHOAN')
        elif any(k in str(sect.get(s, '')) for k in HIGH_BETA_SECTORS):
            out.append('BDS')
        else:
            out.append('KHAC')
    return np.array(out)


def from_arrays(d, I=None, sect=None, top_n=110, min_mktcap=1000e9, min_history=250, vni=None):
    """d: dict mảng kiểu fa.npz. I: engine indicators (tuỳ chọn — để tái dùng tvma20/nbars đúng PROD)."""
    px = FT.px_from(d)
    cal = d['cal']; sym = d['sym']
    if vni is None:
        vni = RG.vni_series(cal)
    reg = RG.classify(vni)
    F = FT.build(px, mret=RG.market_ret(vni))
    N, K = px['c'].shape
    if I is not None:
        from vn300 import build_topn
        import engine2 as E
        TOP = build_topn(I, int(top_n))
        MC = E.mc_hieu_luc(d)
        with np.errstate(invalid='ignore'):
            U = TOP & (MC > min_mktcap) & (I['nbars'] >= min_history)
    else:   # dữ liệu tổng hợp (test): vũ trụ = có giá + đủ lịch sử
        nb = np.cumsum(~np.isnan(px['c']), axis=0)
        U = (nb >= min(min_history, 60)) & ~np.isnan(px['c'])
    ctx = dict(px=px, F=F, U=U, regime=reg, sym=sym, cal=cal, group=groups(sym, sect or {}),
               raw=dict(o=d['PriceOpen'], h=d['PriceHigh'], l=d['PriceLow'], c=d['PriceClose'],
                        ref=d.get('PriceBasic'), tv=d['TotalValue']),
               exch=np.asarray(d.get('exch', np.array(['HOSE'] * K))),
               lo5=FT.rmin(px['l'], 5), c5min=FT.rmin(px['c'], 5),
               tv20=FT.lag(FT.rmean(d['TotalValue'].astype(np.float32), 20), 1))
    return ctx


def load(top_n=110):
    import engine2 as E
    d, I, tls, sect = E.load()
    return from_arrays(d, I, sect, top_n=top_n)
