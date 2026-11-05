# -*- coding: utf-8 -*-
"""R45 (04/11/2026) — dieu kien von hoa >= 1.000 ty: bo han, hay sua cach lay so?

Boi canh: phien 04/11 TCH bi cham 'thieu von hoa' luc 20:03 vi FireAnt chua dien
MarketCap cho dong phien (ve sau = 12.792 ty). Von hoa la dieu kien 'tinh' nen ma
bi loai khoi danh sach ('tu xoa').

Bien the (moi bien the chi doi DUY NHAT lop von hoa, giu nguyen moi thu khac):
  PROD      MarketCap phien t > 1.000 ty (nhu hien tai)
  BO        bo han dieu kien von hoa, chi con TOP110 thanh khoan + GTGD + 250 phien
  T1        von hoa phien t-1 (so da chot, khong bi tre du lieu)
  FFILL     von hoa phien t; trong/0 -> lay so gan nhat truoc do (bang PROD khi du lieu du)
  MIN500    nguong 500 ty (doi chieu)
Ghi: evidence/r45_von_hoa.json
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import engine2 as E
import research.common as R

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'evidence', 'r45_von_hoa.json')


def _ffill_cu(mc):
    x = mc.astype(np.float64).copy()
    x[~(x > 0)] = np.nan
    for i in range(1, x.shape[0]):
        m = np.isnan(x[i])
        x[i, m] = x[i - 1, m]
    return x.astype(np.float32)


def main():
    """Chi doi CONG von hoa cua lenh mua (thay engine2.mc_hieu_luc). Den thi truong (regime2) giu nguyen.
    (Ban dau 04/11 doi thang d['MarketCap'] -> regime2 cung doi theo -> so T-1 +1.232% bi LAN lop den; da sua.)"""
    d, I, *_ = E.load()
    MC0 = d['MarketCap']
    ff = E.mc_gan_nhat(d)
    t1 = np.full_like(MC0, np.nan); t1[1:] = MC0[:-1]
    t1f = np.full_like(ff, np.nan); t1f[1:] = ff[:-1]
    goc = E.mc_hieu_luc
    variants = [
        ('PROD cu (von hoa phien t > 1.000 ty)', MC0, {}),
        ('BO von hoa (chi TOP110 thanh khoan)', np.full_like(MC0, np.inf), {}),
        ('Von hoa phien t, trong/0 -> so gan nhat', ff, {}),
        ('Von hoa phien t-1 (so tho)', t1, {}),
        ('PROD MOI: von hoa phien t-1, trong -> gan nhat', t1f, {}),
        ('Nguong 500 ty, phien t (doi chieu)', MC0, dict(min_mktcap=500e9)),
    ]
    out, keep = [], {}
    try:
        for name, mc, over in variants:
            E.mc_hieu_luc = (lambda _d, _m=mc: _m)
            s, r = R.run(over, name, keep=True)
            out.append(s); keep[name] = r
            print(R.line(s), flush=True)
    finally:
        E.mc_hieu_luc = goc
    b0 = keep[variants[0][0]]['trades']
    base = {(t['sym'], t['entry']) for t in b0}
    diff = {}
    for name, _, _ in variants[1:]:
        tr = keep[name]['trades']
        k = {(t['sym'], t['entry']) for t in tr}
        pn = {}
        for t in tr:
            pn[(t['sym'], t['entry'])] = pn.get((t['sym'], t['entry']), 0) + t.get('pnl_vnd', 0)
        for t in b0:
            if (t['sym'], t['entry']) not in k:
                pn[(t['sym'], t['entry'])] = pn.get((t['sym'], t['entry']), 0) + t.get('pnl_vnd', 0)
        diff[name] = dict(them=[(a, b, round(pn[(a, b)] / 1e6)) for a, b in sorted(k - base)],
                          mat=[(a, b, round(pn[(a, b)] / 1e6)) for a, b in sorted(base - k)])
        print(name, '| them', diff[name]['them'], '| mat', diff[name]['mat'])
    from vn300 import build_topn
    T = build_topn(I, 110)
    v = (MC0 > 0)
    n_top = int(T.sum()); n_gap = int((T & ~v).sum()); small = int((T & v & (MC0 <= 1000e9)).sum())
    print('TOP110 phien-ma', n_top, 'MarketCap trong/0', n_gap, '<=1000 ty', small)
    json.dump(dict(meta=R.meta(dict(run='R45 von hoa (chi cong mua, den giu nguyen)')), rows=out, diff=diff,
                   top110=dict(phien_ma=n_top, mc_trong=n_gap, mc_duoi_1000=small)),
              open(OUT, 'w'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
