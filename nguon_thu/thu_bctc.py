# -*- coding: utf-8 -*-
"""Đo độ khớp: giấu quý mới nhất của Vietcap, dựng lại bằng FireAnt / VNDIRECT, so với số Vietcap thật."""
import json, sys, random
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '.')
from nguon import bctc as B
raw = json.load(open('data/funda_raw2.json'))
lk = ['FPT','HPG','VCB','BID','SSI','VND','BVH','BMI','VHM','VIC','MWG','GAS','STB','TCB','VCI','HAG','KDH','PVT','CTD','DGW','PNJ','MSN','VNM','SAB','GMD','SHS','PVS','IDC','MBS','CEO','NVL','DXG','PVI','HCM','EIB','LPB','GEX','REE','HAH','BSR']
random.seed(1); them = random.sample(sorted(raw), 30)
ma = [s for s in lk if s in raw] + [s for s in them if s not in lk]
def mot(s):
    d = raw[s]; I = B.dong(d, 'is'); C = B.dong(d, 'cf')
    if len(I) < 7: return s, None
    ky = sorted(I)[-1]
    giau = {'is': [r for k, r in I.items() if k != ky], 'cf': [r for k, r in C.items() if k != ky]}
    o = {}
    for ten, fn in (('fireant', B.fireant), ('vndirect', B.vndirect)):
        x = fn(s)
        if not x: o[ten] = 'không trả lời'; continue
        r, g = B.dich(giau, x, ky)
        if not r: o[ten] = g; continue
        f = next(f for f in B.DOANH_THU if r['is'].get(f)); that = I[ky]
        so = {k: (B._khop(that[k], r['is'][k]) if that.get(k) else None) for k in (f, 'isa22', 'isa20', 'isa16', 'isa14', 'isa8') if k in r['is']}
        if r['cf'] and ky in C and C[ky].get('cfa18'): so['cfa18'] = B._khop(C[ky]['cfa18'], r['cf']['cfa18'])
        o[ten] = dict(ky=ky, so=so, ghi=g, ngay=r['is']['publicDate'], vc=str(that.get('publicDate'))[:10])
    cf = B.cafef(s, ky); that = I[ky].get('isa22') or I[ky].get('isa20')
    o['cafef'] = None if cf is None else any(abs(v / that - 1) < .01 for v in cf) if that else None
    return s, o
from collections import Counter
D = {'fireant': Counter(), 'vndirect': Counter()}
with ThreadPoolExecutor(4) as p:
    for s, o in p.map(mot, ma):
        print(s, json.dumps(o, ensure_ascii=False, default=str)[:520])
        for t in D:
            v = (o or {}).get(t)
            if isinstance(v, dict):
                D[t]['dựng được'] += 1
                for k, ok in v['so'].items():
                    kk = 'doanh thu' if k in B.DOANH_THU else k
                    if ok is not None: D[t][kk + (' đúng' if ok else ' SAI')] += 1
            elif v: D[t]['không: ' + v[:40]] += 1
for t in D: print('\nTỔNG', t, len(ma), 'mã', dict(D[t]))
from nguon.chung import LOI; print('lỗi', LOI.most_common(8))
# công thức ROE / D/E / EBIT của Vietcap: thử tính lại từ KQKD để biết có dựng được phần chỉ số không
import statistics as st
E = Counter()
for s in lk[:30]:
    if s not in raw: continue
    I = B.dong(raw[s], 'is'); ks = sorted(I)
    for r in (raw[s].get('ratio') or [])[-3:]:
        k = (int(r.get('yearReport') or 0), int(r.get('quarter') or 0))
        if k not in ks or not r.get('ebit'): continue
        i = ks.index(k); w = [I[a] for a in ks[i-3:i+1]]
        if len(w) < 4: continue
        t = lambda f: sum(x.get(f) or 0 for x in w)
        for ten, v in (('LNTT+lãi vay', t('isa16') - t('isa8')), ('gộp-BH-QL', t('isa5') + t('isa9') + t('isa10')), ('LNTT+|lãi|', t('isa16') + abs(t('isa8')))):
            E[('ebit', ten, abs(v / r['ebit'] - 1) < .02)] += 1
        ln = t('isa22')
        if r.get('roe') and r.get('pb') and r.get('marketCap'):
            vcsh = r['marketCap'] / r['pb']; E[('roe', 'LN mẹ TTM / VCSH cuối kỳ', abs(ln / vcsh / r['roe'] - 1) < .03)] += 1
        E[('ebit co', bool(r.get('ebit')))] += 1
for k, v in sorted(E.items(), key=str): print(k, v)
