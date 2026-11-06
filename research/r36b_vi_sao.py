# -*- coding: utf-8 -*-
"""R36b (07/11/2026) — VI SAO ban cho 10 ngay (B) thua ban dang dung (C = PROD, san 45 ngay)?

R36 (09/10) do: lenh CHI co o mot ben gan nhu hoa (+0,10 ty vs +0,22 ty), nhung tong B
+813% vs +1.057%, lech gan het o 2025 (+28,8% vs +66,4%). Vay phan hut nam o CUNG mot lenh
(cung ma, cung ngay mua) ma khac co lenh / cach thoat, hoac o hieu ung lai kep.
CHI NGHIEN CUU — khong doi PROD, khong dang web.

Do:
  1. Ghep lenh theo (ma, ngay mua). Voi cap trung: so co lenh (% NAV luc mua), diem CANSLIM,
     he so rui ro rmul, quy BCTC dang dung luc mua, % lai, ly do ban.
  2. Tach chenh lech lai tung nam ra: (a) lenh chi o 1 ben, (b) cap trung khac % lai,
     (c) cap trung khac co lenh, (d) phan con lai = lai kep do NAV khac nhau.
     Don vi: diem % NAV luc mua (pnl_vnd / NAV ngay mua) -> khong bi lai kep lam nhieu.
  3. In 20 cap trung lech nhieu nhat + ly do (quy BCTC A vs B, diem, rmul).
"""
import os, sys, json, warnings; warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from collections import defaultdict
import prep
import engine2 as E
from engine import as_of, funda_timeline
from research import common as C

OUT = 'evidence/r36b_vi_sao.json'
if not os.path.exists(prep.NGAY_FILE):
    import subprocess
    subprocess.run([sys.executable, 'fetch_ngay_cong_bo.py'], check=True)


def chay(ten, bat, san):
    prep.NGAY_DA_NGUON = bat; prep.SAN_NGAY = san; prep._ngay_cache.clear(); E._CACHE.clear(); E.load()
    s, r = C.run({}, name=ten, keep=True)
    tls = {k: funda_timeline(v) for k, v in prep.parse_funda('data/funda_raw2.json').items() if v}
    nav = {d: v for d, v, *_ in r['eq']}
    sig = {}
    for g in r['signals']:
        sig.setdefault((g['sym'], g['date']), g)
    deal = {}
    for t in r['trades']:
        k = (t['sym'], t['entry'])
        x = deal.setdefault(k, dict(sym=t['sym'], entry=t['entry'], exit=t['exit'], pnl_vnd=0.0, cost=0.0,
                                    reasons=[], nav0=nav.get(t['entry'])))
        x['pnl_vnd'] += t['pnl_vnd']; x['cost'] += t['sh'] * t['entry_px']
        x['exit'] = max(x['exit'], t['exit']); x['reasons'].append(t['reason'])
    for k, x in deal.items():
        g = sig.get(k) or {}
        f = as_of(tls.get(x['sym']), __import__('datetime').date.fromisoformat(x['entry'])) if tls.get(x['sym']) else None
        x.update(size_pct=g.get('size_pct'), score=g.get('score'), rmul=g.get('rmul'),
                 quy=(f or {}).get('label'), npat_yoy=(f or {}).get('npat_yoy'),
                 pnl_pct=round(x['pnl_vnd'] / x['cost'] * 100, 2) if x['cost'] else None,
                 dong_nav=round(x['pnl_vnd'] / x['nav0'] * 100, 3) if x['nav0'] else None)  # diem % NAV
    print(C.line(s), flush=True)
    return s, deal


sA, A = chay('C_PROD_san45', True, 45)
sB, B = chay('B_san10', True, 10)

nam = sorted({k[1][:4] for k in list(A) + list(B)})
bang = {}
for y in nam:
    ka = {k for k in A if k[1][:4] == y}; kb = {k for k in B if k[1][:4] == y}
    chi_a = sum(A[k]['dong_nav'] or 0 for k in ka - kb)
    chi_b = sum(B[k]['dong_nav'] or 0 for k in kb - ka)
    trung = ka & kb
    lai = co = 0.0
    for k in trung:
        a, b = A[k], B[k]
        if a['size_pct'] and b['size_pct'] and a['pnl_pct'] is not None and b['pnl_pct'] is not None:
            # tach: khac % lai (giu co lenh A) + khac co lenh (giu % lai B)
            lai += a['size_pct'] / 100 * (b['pnl_pct'] - a['pnl_pct'])
            co += (b['size_pct'] - a['size_pct']) / 100 * b['pnl_pct']
        else:
            lai += (b['dong_nav'] or 0) - (a['dong_nav'] or 0)
    bang[y] = dict(ret_A=sA['yearly'].get(y), ret_B=sB['yearly'].get(y), n_chi_A=len(ka - kb), n_chi_B=len(kb - ka),
                   n_trung=len(trung), chi_A_diem=round(chi_a, 2), chi_B_diem=round(chi_b, 2),
                   trung_khac_lai_diem=round(lai, 2), trung_khac_co_diem=round(co, 2))
    print(y, bang[y], flush=True)

cap = []
for k in set(A) & set(B):
    a, b = A[k], B[k]
    d = (b['dong_nav'] or 0) - (a['dong_nav'] or 0)
    if abs(d) < 0.05: continue
    cap.append(dict(sym=k[0], entry=k[1], lech_diem=round(d, 2),
                    A=dict((x, a[x]) for x in ('exit', 'size_pct', 'pnl_pct', 'score', 'rmul', 'quy', 'npat_yoy', 'reasons')),
                    B=dict((x, b[x]) for x in ('exit', 'size_pct', 'pnl_pct', 'score', 'rmul', 'quy', 'npat_yoy', 'reasons'))))
cap.sort(key=lambda x: x['lech_diem'])
print('\nCAP TRUNG LECH NHIEU NHAT (diem % NAV, B - A):')
for x in cap[:15] + cap[-5:]:
    print(' ', x['sym'], x['entry'], x['lech_diem'], '| A', x['A'], '| B', x['B'], flush=True)

chi = dict(
    chi_A=sorted([A[k] for k in set(A) - set(B)], key=lambda x: -abs(x['dong_nav'] or 0))[:20],
    chi_B=sorted([B[k] for k in set(B) - set(A)], key=lambda x: -abs(x['dong_nav'] or 0))[:20])
print('\nCHI A lon nhat:', [(x['sym'], x['entry'], x['dong_nav'], x['quy']) for x in chi['chi_A'][:10]])
print('CHI B lon nhat:', [(x['sym'], x['entry'], x['dong_nav'], x['quy']) for x in chi['chi_B'][:10]])

os.makedirs('evidence', exist_ok=True)
json.dump(dict(meta=C.meta(dict(script='r36b_vi_sao')), A=sA, B=sB, theo_nam=bang, cap_lech=cap, **chi),
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, default=str, indent=1)
prep.NGAY_DA_NGUON = True; prep.SAN_NGAY = 45
print('ghi', OUT)
