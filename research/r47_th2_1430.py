# -*- coding: utf-8 -*-
"""R47 TH2 (05/11/2026, anh Son) — CHOT LENH DO TRUOC 14:30 bang du lieu trong phien (nen 1 phut Vietcap).

Van de: phien 04/11 chuong 14:28 bao TCH (anh Son mua), nhung HAH chi du khoi luong LUC DONG CUA ->
bo may (xep bang so dong cua) chon HAH. Bao luc dong cua thi khong vao lenh duoc.

Bien the (chi trong cac phien CO du lieu phut, tu 2025-01; truoc do = PROD):
  A  ANH CHUP 14:30: tap ma du dieu kien voi so tinh toi phut cuoi <= 14:29 -> xep -> #1 mua o gia phut do.
  B  AI #1 TRUOC: tu 14:00, phut DAU TIEN co ma du dieu kien -> xep tap do -> #1 giu luot, mua gia phut do.
Du dieu kien trong phien (anh Son chot):
  * bien do: gia phut / gia tham chieu - 1 >= nguong DK1 (HOSE 5,6% · HNX 8,8%)
  * khoi luong THAT luy ke toi phut do >= 2,0x TB20 (TB20 gom phien nay voi KL luy ke, nhu engine)
  * GTGD luy ke >= gtgd_min; bien dong TB20 (vien phien nay = cao/thap luy ke) >= volat_min
  * cong tinh (TOP110 phien truoc, von hoa t-1, 250 phien, nen gia, cong rui ro, DK5) = engine2.screen
  * diem CANSLIM: BCTC nhu engine, RS/Momentum phien TRUOC (khong nhin truoc), gan dinh 52 tuan va S/I
    voi gia/KL trong phien.
Toi (anh Son chot): ma da chot van cham DK9 nhu PROD; DONG CUA khong con du DK1-8 hoac truot DK9 ->
  lenh do truot -> ban 100% ATC T+3 (cung duong thoat engine: stage 3).
Khong ma nao du truoc 14:30 -> mua do ATC theo so dong cua nhu PROD (ung vien dong cua xep sau).
Thu tu xep: 'prod' = diem+Vol (R38) hoac 'th1' = Vol truoc, chenh <= 0,5x xet diem.

Khong sua file engine2.py: nap ban sao trong bo nho, them mot nut nghien cuu (gia khop theo dong).
Ghi: evidence/r47_th2_1430.json
"""
import os, sys, json, types, importlib.util
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

# ---- engine2 ban nghien cuu (gia khop theo dong ung vien) ----
src = open(os.path.join(ROOT, 'engine2.py'), encoding='utf-8').read()
a = "                ei=i; fill=AC[i,j]\n"
assert src.count(a) == 1
src = src.replace(a, a + "                if rw.get('fill_adj') is not None: fill=float(rw['fill_adj'])\n")
b = "                pos[sym]=Pos(sym=sym,j=int(j),ei=ei,epx=float(px),sh=sh,peak=0.0,b20=0,b10=0,\n"
assert src.count(b) == 1
src = src.replace(b, "                if rw.get('fill_raw') is not None: _raw=float(rw['fill_raw'])\n" + b)
c = "            rank_rows(rows, _rmode, {q.sector for q in pos.values()})\n"
assert src.count(c) == 1
src = src.replace(c, "            if rows and rows[0].get('_ord') is not None: rows.sort(key=lambda r: r['_ord'])\n"
                     "            else: rank_rows(rows, _rmode, {q.sector for q in pos.values()})\n")
E = types.ModuleType('engine2'); E.__file__ = os.path.join(ROOT, 'engine2.py')
sys.modules['engine2'] = E
exec(compile(src, 'engine2_r47', 'exec'), E.__dict__)

import research.common as R                       # noqa: E402  (dung engine2 ban nghien cuu)
from research.r47_th1_vol import xep_vol_diem     # noqa: E402
from engine import canslim_score, as_of, risk_gate  # noqa: E402

OUT = os.path.join(ROOT, 'evidence', 'r47_th2_1430.json')
PH = json.load(open(os.path.join(ROOT, 'data', 'phut_1430.json')))
# Gia phut Vietcap = gia DA DIEU CHINH theo quyen ve sau (MBB 11/04/2025 lech -36%). Quy ve gia tho bang
# k = gia dong cua FireAnt (tho) / gia dong cua NGAY Vietcap (cung he dieu chinh voi nen phut). KL khong dieu chinh.
VD = json.load(open(os.path.join(ROOT, 'data', 'vci_ngay.json')))
_screen_goc = E.screen
PHUT_CHOT = [1429]          # bien the A: phut chot (mac dinh 14:29 = trang thai luc 14:30)
TRACE = {}


def xep_prod(rows):
    sc = E._pr([r['sc'] for r in rows]); vr = E._pr([r['volr'] for r in rows])
    idx = sorted(range(len(rows)), key=lambda k: (-(sc[k] + vr[k]), rows[k]['sym']))
    return [rows[k] for k in idx]


def make_screen(bien, cach_xep, tu):
    XEP = xep_prod if cach_xep == 'prod' else (lambda rs: xep_vol_diem(rs, 0.5))

    def scr(i, d, I, tls, sect, C, TOPN, base_rng, base_ok, trig, day, held=(), blocked=None, ignore_ordimb=False):
        close_rows = _screen_goc(i, d, I, tls, sect, C, TOPN, base_rng, base_ok, trig, day, held=held,
                                 blocked=blocked, ignore_ordimb=ignore_ordimb)
        ds = str(d['cal'][i])
        if ds < tu or i < 1:
            return close_rows
        S = d['sym']; MC = E.mc_hieu_luc(d)
        thr = E._trig_thr(d, I['thr'], C)
        uni = TOPN[i - 1] if TOPN is not None else np.ones(len(S), dtype=bool)
        cand = np.where(uni & (MC[i] > C['min_mktcap']) & (I['nbars'][i - 1] >= C['min_history'] - 1) & base_ok[i])[0]
        # trang thai tung phut cho tung ma
        st = {}
        for j in cand:
            sym = str(S[j])
            if sym in held:
                continue
            rows_m = (PH.get(sym) or {}).get(ds)
            if not rows_m:
                continue
            ref = float(d['PriceBasic'][i, j]); ar = float(d['AdjRatio'][i, j])
            if not (ref > 0) or not (ar > 0):
                continue
            vc = (VD.get(sym) or {}).get(ds)
            pc = float(d['PriceClose'][i, j])
            if not vc or not (pc > 0):
                continue
            kq = pc / vc
            rows_m = [[x[0], x[1] * kq, x[2] * kq, x[3] * kq, x[4] * kq, x[5], x[6] * kq] for x in rows_m]
            vma = float(I['vma20'][i, j]); tvma = float(I['tvma20'][i, j]); vat = float(I['volat20'][i, j])
            Vc = float(d['Volume'][i, j]); TVc = float(d['TotalValue'][i, j])
            rc = float((d['AdjHigh'][i, j] - d['AdjLow'][i, j]) / d['AdjClose'][i, j])
            if not (vma > 0) or np.isnan(Vc):
                continue
            tl = tls.get(sym); f = as_of(tl, day) if tl else None
            if f is None:
                continue
            blk, why, rmul = risk_gate(sym, f)
            if blk:
                continue
            npg = f.get('npat_yoy')
            if npg is not None and C.get('dk5_lo', 0.0) <= npg < C.get('dk5_hi', 0.25):
                continue
            st[j] = (sym, rows_m, ref, ar, vma, tvma, vat, Vc, TVc, rc, f, rmul)

        def du_dk(j, m):
            sym, rows_m, ref, ar, vma, tvma, vat, Vc, TVc, rc, f, rmul = st[j]
            r = None
            for x in rows_m:
                if x[0] <= m:
                    r = x
            if r is None:
                return None
            hm, c, hi, lo, op, kl, gt = r
            if c / ref - 1 < float(thr[j]):
                return None
            vma_m = vma + (kl - Vc) / 20.0
            volr = kl / vma_m if vma_m > 0 else 0.0
            if volr < C['vol_floor'] or gt < C['gtgd_min']:
                return None
            ca, ha, la = c / ar, hi / ar, lo / ar
            vat_m = vat + ((ha - la) / ca - rc) / 20.0 if ca > 0 else vat
            if vat_m < C['volat_min']:
                return None
            tvma_m = tvma + (gt - TVc) / 20.0
            hi52 = max(float(I['hi52'][i - 1, j]) if I['hi52'][i - 1, j] == I['hi52'][i - 1, j] else 0.0, ha)
            nh = (ca / hi52 - 1) if hi52 > 0 else None
            rs = float(I['rs'][i - 1, j]); mo = float(I['mom3'][i - 1, j])
            sc, pts = canslim_score(f, rs, mo, nh, float(volr), float(tvma_m))
            if sc < C['score_floor']:
                return None
            return dict(sym=sym, j=int(j), sc=float(sc), volr=float(volr), c=c, hm=hm,
                        fill_adj=float(ca), fill_raw=float(c), rmul=rmul, pts=pts, pct=float(c / ref - 1))

        chot = []
        if bien == 'A':
            chot = [x for x in (du_dk(j, PHUT_CHOT[0]) for j in st) if x]
        else:
            for m in [1400 + k for k in range(30)]:
                chot = [x for x in (du_dk(j, m) for j in st) if x]
                if chot:
                    break
        if not chot:
            return close_rows
        chot = XEP(chot)
        cr = {r['sym']: r for r in close_rows}
        # ung vien dong cua cung voi DK9 (ignore_ordimb=False) de biet 'toi dat hay truot'
        _OI = E._oi_arr(d, I, C)
        out = []
        for k, x in enumerate(chot):
            j = x['j']
            base_r = cr.get(x['sym'])
            dat_dk18 = base_r is not None
            oi_ok = bool(_OI[i, j] >= C['ordimb_min']) and dat_dk18
            row = dict(sc=x['sc'], j=j, sym=x['sym'], rmul=x['rmul'], bm=(1.2 if base_rng[i, j] <= 0.10 else 1.0),
                       pts=x['pts'], base=float(base_rng[i, j]), oi=float(_OI[i, j]), oi_ok=oi_ok,
                       volr=x['volr'], rs=0.0, mom=0.0, pct=x['pct'], sector=sect.get(x['sym'], 'Khác'),
                       fund=0.0, liq=0.0, _day=ds, fill_adj=x['fill_adj'], fill_raw=x['fill_raw'], _ord=k)
            out.append(row)
        ton = [r for r in xep_prod(list(close_rows)) if r['sym'] not in {x['sym'] for x in chot}] if cach_xep == 'prod' \
            else [r for r in xep_vol_diem(list(close_rows), 0.5) if r['sym'] not in {x['sym'] for x in chot}]
        for k, r in enumerate(ton):
            r = dict(r); r['_ord'] = len(out) + k; out.append(r)
        TRACE.setdefault((bien, cach_xep), {})[ds] = [(x['sym'], x['hm'], round(x['sc'], 1), round(x['volr'], 2),
                                                       cr.get(x['sym']) is not None) for x in chot]
        return out
    return scr


def seg(eq, a, b):
    x = [(dd, v) for dd, v, *_ in eq if a <= dd <= b]
    v = np.array([q[1] for q in x]); dd = 1 - v / np.maximum.accumulate(v)
    return dict(ret=round(float(v[-1] / v[0] - 1), 4), maxdd=round(float(dd.max()), 4))


def pf(tr, a, b):
    t = [x for x in tr if a <= x['entry'] <= b]
    gp = sum(x['pnl_vnd'] for x in t if x['pnl_vnd'] > 0); gl = -sum(x['pnl_vnd'] for x in t if x['pnl_vnd'] < 0)
    return (round(gp / gl, 2) if gl > 0 else None), len({(x['sym'], x['entry']) for x in t})


def main():
    E.load()
    tu = min(min(v) for v in PH.values() if v)
    tu = max(tu, '2025-01-02')
    cal = [str(x) for x in E.load()[0]['cal']]
    het = cal[-1]
    six = '2026-05-05'
    print('khung phut', tu, '->', het, '| 6 thang', six, flush=True)
    bt = [('PROD (dong cua, diem+Vol)', None, 'prod'),
          ('PROD thu tu TH1 (dong cua, Vol truoc 0,5x)', None, 'th1'),
          ('TH2-A anh chup 14:30 · diem+Vol', 'A', 'prod'),
          ('TH2-B ai #1 truoc tu 14:00 · diem+Vol', 'B', 'prod'),
          ('TH2-A anh chup 14:30 · Vol truoc 0,5x', 'A', 'th1'),
          ('TH2-B ai #1 truoc · Vol truoc 0,5x', 'B', 'th1')]
    out = []
    for name, bien, cx in bt:
        E.screen = _screen_goc if bien is None else make_screen(bien, cx, tu)
        if bien is None and cx == 'th1':
            _rr = E.rank_rows
            def _r(rows, mode='score', hs=()):
                if mode == 'score_volr' and rows:
                    rows[:] = xep_vol_diem(rows, 0.5); return rows
                return _rr(rows, mode, hs)
            E.rank_rows = _r
        try:
            s, r = R.run({}, name, keep=True)
        finally:
            E.screen = _screen_goc
            if bien is None and cx == 'th1':
                E.rank_rows = _rr
        w = seg(r['eq'], tu, het); w6 = seg(r['eq'], six, het)
        p1, n1 = pf(r['trades'], tu, het); p6, n6 = pf(r['trades'], six, het)
        sig = [(x['sym'], x['date']) for x in r['signals'] if x['date'] >= tu]
        row = dict(name=name, toan_ky=s['metrics'], khung=dict(**w, pf=p1, deals=n1), sau_thang=dict(**w6, pf=p6, deals=n6),
                   ngay_0411=[x for x in r['signals'] if x['date'] == '2026-11-04'], n_sig=len(sig))
        out.append(row)
        print(f"{name:44s} khung {w['ret']*100:+7.1f}% DD {w['maxdd']*100:5.2f}% PF {p1} lenh {n1:3d} | "
              f"6T {w6['ret']*100:+6.1f}% DD {w6['maxdd']*100:5.2f}% PF {p6} lenh {n6:2d} | "
              f"ca ky {s['metrics']['total_return']*100:+.1f}% | 04/11 {[(x['sym'], x.get('raw_px')) for x in row['ngay_0411']]}",
              flush=True)
    tr = {f'{k[0]}|{k[1]}': v for k, v in TRACE.items()}
    n_chot = {k: len(v) for k, v in tr.items()}
    n_trot = {k: sum(1 for v in d_.values() if v and not v[0][4]) for k, d_ in tr.items()}
    print('so phien co ma du truoc 14:30:', n_chot, '| #1 roi DK1-8 luc dong cua:', n_trot)
    json.dump(dict(meta=R.meta(dict(run='R47 TH2 chot 14:30', khung=[tu, het], sau_thang=six)), rows=out, trace=tr),
              open(OUT, 'w'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
