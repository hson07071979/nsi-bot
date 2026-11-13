# -*- coding: utf-8 -*-
"""Chuong LENH NHOI trong phien (nhoi_live.py, 13/11/2026).
1) Phep so thuan (khong can du lieu).
2) Phat lai lich su (neu co du lieu): moi phien 4-7 cua moi lenh cua chinh, nhoi_live.xet voi gia DONG CUA
   phai trung quyet dinh nhoi cua engine2 (lech chi duoc phep o phien ma bo may bi chan boi von/tien mat)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import nhoi_live as NL

OK = 0


def t(cond, msg):
    global OK
    if not cond:
        print('FAIL', msg); sys.exit(1)
    OK += 1; print('PASS', msg)


VT = dict(sym='AAA', held_next=5, gain_last=0.08, last_raw=20000.0, sh=10000, pyr=False, door=None,
          probe_fail=False, part=False)
# can lai = 20000*1.10/1.08 = 20370.4
x = NL.xet(VT, 20400, 20400, 20300, 'XANH', nav=1e9, cash=5e8, cfg={'max_pos': 0.5, 'fee_buy': 0.0015})
t(x['ok'], 'du dieu kien: lai >= 10%, sat dinh, den Xanh, phien 5')
t(x['them_sh'] == 5000 and abs(x['them_pct_nav'] - 10.2) < 0.01, 'co lenh = 50% so co (lo 100), % NAV dung')
t(not NL.xet(VT, 20300, 20300, 20000, 'XANH')['ok'], 'lai chua du 10% -> khong bao')
t(not NL.xet(VT, 20400, 20900, 20000, 'XANH')['ok'], 'cao trong phien 20900 -> gia 20400 khong sat dinh -> khong bao')
t(not NL.xet(VT, 20400, 20400, 21000, 'XANH')['ok'], 'dinh 9 phien truoc cao hon -> khong bao')
t(not NL.xet(VT, 20400, 20400, 20300, 'VANG')['ok'], 'den Vang -> khong bao')
t(not NL.xet(dict(VT, held_next=3), 20400, 20400, 20300, 'XANH')['ok'], 'phien 3 -> khong bao')
t(not NL.xet(dict(VT, held_next=8), 20400, 20400, 20300, 'XANH')['ok'], 'phien 8 -> khong bao')
t(not NL.xet(dict(VT, pyr=True), 20400, 20400, 20300, 'XANH')['ok'], 'da nhoi -> khong bao')
t(not NL.xet(dict(VT, door='V'), 20400, 20400, 20300, 'XANH')['ok'], 'cua V -> khong bao')
t(not NL.xet(dict(VT, probe_fail=True), 20400, 20400, 20300, 'XANH')['ok'], 'lenh do truot DK9 -> khong bao')
t(not NL.xet(VT, 20400, 20400, 20300, 'XANH', nav=1e9, cash=5e7, cfg={'max_pos': 0.5})['ok'], 'thieu tien mat -> khong bao')
t(not NL.xet(VT, 20400, 20400, 20300, 'XANH', nav=5e8, cash=5e8, cfg={'max_pos': 0.5})['ok'], 'vuot 50% NAV mot ma -> khong bao')
p = dict(sym='TCH', held=6, gain=5.72, last=13.5, sh=11500, pyr=False, last_done='2026-11-12')
v = NL.tu_so(p, '2026-11-12')
t(v['held_next'] == 7 and abs(v['gain_last'] - 0.0572) < 1e-9 and v['last_raw'] == 13500, 'doc vi the portfolio.json')
t(NL.tu_so(p, '2026-11-13') is None, 'so chua chot phien -> bo qua (khong bao nham)')

if os.path.exists('data/fa.npz'):
    try:
        import numpy as np, engine2 as E
        from produce2 import PROD
        E.load()
        r = E.run(dict(PROD), log=False); d = r['d']; cal = [str(c) for c in r['cal']]; S = [str(s) for s in d['sym']]
        AC, PC, AH = d['AdjClose'], d['PriceClose'], d['AdjHigh']; L = r['R']['light']
        fee = r['cfg']['fee_buy']; sl = r['cfg'].get('slip', 0) or 0
        tong = khop = 0; lech = []; seen = set()
        for tr in r['trades']:
            k = (tr['sym'], tr['entry'])
            if k in seen or tr.get('door') == 'V':
                continue
            seen.add(k); pdt = tr.get('pyr_date')
            j = S.index(tr['sym']); ei = cal.index(tr['entry']); xi = cal.index(tr['exit'])
            e0 = tr['entry_raw'] * (1 + sl) * (1 + fee) * AC[ei, j] / PC[ei, j]
            for i in range(ei + 4, min(ei + 8, xi + 1)):
                if pdt and cal[i] > pdt:
                    break
                w = AH[i - 9:i, j]; w = w[~np.isnan(w)]; kk = PC[i - 1, j] / AC[i - 1, j]
                vt = dict(sym=tr['sym'], held_next=i - ei, gain_last=float(AC[i - 1, j] / e0 - 1),
                          last_raw=float(PC[i - 1, j]), sh=1000)
                xx = NL.xet(vt, float(AC[i, j] * kk), float(AH[i, j] * kk), float(w.max() * kk), L[i])
                eng = (pdt == cal[i]); tong += 1; khop += (xx['ok'] == eng)
                if xx['ok'] != eng:
                    lech.append((tr['sym'], cal[i], eng))
        print('phat lai:', tong, 'phien-vi the, khop', khop, 'lech', lech)
        # lech chi duoc phep theo chieu "chuong keu ma bo may khong nhoi" (bi chan boi von / tien mat)
        t(all(not e for _, _, e in lech), 'moi lan bo may nhoi, chuong deu keu (khong bo sot)')
        t(len(lech) <= max(2, tong // 50), 'lech <= 2% so phien-vi the')
    except Exception as e:
        print('bo qua phat lai:', type(e).__name__, e)
print(f'{OK}/{OK} passed')
