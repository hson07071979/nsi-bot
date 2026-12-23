# tìm công thức ROE và D/E của Vietcap từ bảng cân đối VNDIRECT
import json, sys, itertools
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '.')
from nguon import bctc as B
raw = json.load(open('data/funda_raw2.json'))
ma = [s for s in 'FPT HPG VHM VIC MWG GAS HAG KDH PVT CTD DGW PNJ MSN VNM SAB GMD PVS IDC NVL DXG GEX REE HAH BSR SSI VND VCI SHS DHC VCB BID TCB BVH'.split() if s in raw]
kho = dict(zip(ma, ThreadPoolExecutor(4).map(B.vndirect, ma)))
R = Counter(); MA_E = Counter(); MA_D = Counter()
for s in ma:
    x = kho[s]; 
    if not x: continue
    I = B.dong(raw[s], 'is'); ks = sorted(I)
    rt = {(int(r.get('yearReport') or 0), int(r.get('quarter') or 0)): r for r in raw[s].get('ratio') or []}
    E = {k: r['marketCap'] / r['pb'] for k, r in rt.items() if r.get('pb') and r.get('marketCap')}
    ch = [k for k in sorted(E) if k in x['ky']][-8:]
    tE = [t for t in set().union(*(x['ky'][k] for k in ch)) if sum(1 for k in ch if x['ky'][k].get(t) and abs(x['ky'][k][t] / E[k] - 1) < .01) >= max(4, .7 * len(ch))] if ch else []
    MA_E[tuple(sorted(t[1] for t in tE))] += 1
    dung = tE[0] if tE else None
    # D/E
    if dung:
        bs = sorted({t for k in ch for t in x['ky'][k] if t[1].split(':')[0] in ('1', '89', '101', '411')})
        D = {k: rt[k]['debtToEquity'] * x['ky'][k][dung] for k in ch if rt[k].get('debtToEquity') and x['ky'][k].get(dung)}
        hop = []
        if len(D) >= 4:
            for n in (1, 2):
                for tt in itertools.combinations(bs, n):
                    ok = sum(1 for k in D if D[k] and abs(sum(x['ky'][k].get(t) or 0 for t in tt) / D[k] - 1) < .01)
                    if ok >= max(4, .7 * len(D)): hop.append(tuple(t[1] for t in tt))
                if hop: break
        MA_D[tuple(hop[:3])] += 1
    EQ = {k: x['ky'][k].get(dung) for k in x['ky']} if dung else E
    lt = lambda k, n: ((k[0] * 4 + k[1] - 1 - n) // 4, (k[0] * 4 + k[1] - 1 - n) % 4 + 1)
    for k in ks[-5:]:
        r = rt.get(k); w = [I.get(lt(k, i)) for i in range(4)]
        if not r or not r.get('roe') or not all(w): continue
        for ln in ('isa22', 'isa20'):
            L = sum(a.get(ln) or 0 for a in w)
            for ten, dd in (('cuối kỳ', [0]), ('TB đầu/cuối năm', [0, 4]), ('TB 5 quý', [0, 1, 2, 3, 4]), ('TB 2 quý', [0, 1]), ('TB 4 quý', [0, 1, 2, 3])):
                e = [EQ.get(lt(k, i)) for i in dd]
                if all(e): R[(ln, ten, abs(L / (sum(e) / len(e)) / r['roe'] - 1) < .01)] += 1
print('dòng VCSH:', MA_E.most_common(8)); print('dòng nợ vay:', MA_D.most_common(12))
for a, b in sorted(R.items(), key=lambda z: -z[1]): print(a, b)
