# -*- coding: utf-8 -*-
"""R48 CHOT 14:25 — bo may (engine2.chot_rows) va chuong live (spec tu spec_export.export phien truoc +
signal_spec.chot_du + allocator.xep_uu_tien) phai ra CUNG tap ma va CUNG thu tu cho moi phien co nen phut.
Them: phat lai 04/11/2026 -> bo may chot TCH (gia 12.750), khong mua HAH.
Run: python tests/test_chot_parity.py   (khong co data/fa.npz hoac data/phut_chot.json -> bo qua)"""
import os, sys, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)


def main():
    if not (os.path.exists('data/fa.npz') and os.path.exists('data/phut_chot.json')):
        print('test_chot_parity: bo qua (khong co du lieu)'); return
    import numpy as np
    import engine2 as E, spec_export as X, signal_spec as SP, allocator as AL
    from produce2 import PROD
    C = dict(E.CFG); C.update(PROD)
    assert C.get('chot_phut') == 1410, 'PROD phai chot 14:10 (R58)'
    d, I, tls, sect = E.load()
    cal = [str(x) for x in d['cal']]
    PH = E.phut_chot()
    ngays = sorted({ng for by in PH.values() for ng in by if ng in cal})
    MCE = E.mc_gan_nhat(d); RNG = (d['AdjHigh'] - d['AdjLow']) / np.where(d['AdjClose'] > 0, d['AdjClose'], np.nan)
    base_rng = (I['base_hi'] - I['base_lo']) / np.where(I['base_lo'] > 0, I['base_lo'], np.nan)
    S = {str(x): n for n, x in enumerate(d['sym'])}
    n_ngay = n_ma = lech = 0
    for ng in ngays:
        i = cal.index(ng)
        if i < 2:
            continue
        day = dt.date.fromisoformat(ng)
        eng = E.chot_rows(i, d, I, tls, sect, C, [], {}, day, base_rng, MCE, RNG)
        E.rank_rows(eng, C['rank_mode'])
        spec, _ = X.export(d, I, tls, sect, C, i - 1, day)
        live = []
        for s, by in PH.items():
            st = by.get(ng)
            if not st or s not in spec:
                continue
            j = S[s]
            ar = float(d['PriceClose'][i, j] / d['AdjClose'][i, j])
            r = SP.chot_du(spec[s], st, float(d['PriceBasic'][i, j]), C, ar=ar)
            if r['ok']:
                live.append(dict(sym=s, score=r['score'], volr=r['volr']))
        live = [x['sym'] for x in AL.xep_uu_tien(live, C)]
        e = [r['sym'] for r in eng]
        n_ngay += 1; n_ma += len(e)
        if e != live:
            lech += 1
            print('LECH', ng, 'engine', e, 'live', live)
    print(f'CHOT PARITY {ngays[0]}..{ngays[-1]}: {n_ngay} phien, {n_ma} ma chot, lech {lech}')
    assert lech == 0
    # phat lai 04/11/2026 — kiem CO CHE chot 14:25 bang cau hinh luc do (truoc R55). Tu R55 (cua V 30% NAV) bo
    # may dang cam VPI (cua V, cung nganh BDS) 30% NAV -> tran nganh 30% day, TCH khong con cho -> mua BSI dong cua.
    # R58 (10/12/2026): PROD chot 14:10 -> phat lai bang ban nen phut 14:25 luu rieng (data/phut_1425.json)
    from produce2 import PRESETS
    if not os.path.exists('data/phut_1425.json'):
        print('khong co data/phut_1425.json — bo qua phat lai 04/11'); print('test_chot_parity: DAT'); return
    _f0 = E._PHUT_F; E._PHUT_F = 'data/phut_1425.json'; E._CACHE.pop('_phut', None)
    try:
        r = E.run(dict(C, **PRESETS['truoc_r55'][1], chot_phut=1425, dp_frac=0.903), log=True)
    finally:
        E._PHUT_F = _f0; E._CACHE.pop('_phut', None)
    s0411 = [x for x in r['signals'] if x['date'] == '2026-11-04']
    if s0411:
        assert [(x['sym'], x['raw_px'], x['mode']) for x in s0411] == [('TCH', 12750.0, 'chot')], s0411
        print('04/11/2026: bo may chot TCH 12.750 luc 14:25 (khong mua HAH) — DAT')
    print('test_chot_parity: DAT')


if __name__ == '__main__':
    main()
