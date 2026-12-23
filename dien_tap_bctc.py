"""DIỄN TẬP: đêm Vietcap chết giữa mùa BCTC. Giấu quý mới nhất của 90 mã (tạm), chạy đúng bctc_du_phong.py rồi so với số thật.
Ghi đè data/funda_raw2.json và data/universe.json tại chỗ → CHỈ chạy trong kiem_nguon.yml, không chạy trong dây chuyền tối."""
import json, os, sys, random, copy, subprocess
sys.path.insert(0, '.')
from nguon_dp import bctc as B
import prep
raw = json.load(open('data/funda_raw2.json')); uni = json.load(open('data/universe.json')); that = copy.deepcopy(raw)
random.seed(7); lk = 'FPT HPG VCB BID SSI VND BVH VHM VIC MWG GAS STB TCB VCI HAG KDH PVT CTD DGW PNJ MSN VNM SAB GMD SHS PVS NVL DXG'.split()
ma = lk + random.sample([s for s in uni if s not in lk and s in raw], 92)
giau = ma[:90]; giu = ma[90:]
json.dump(ma, open('data/universe.json', 'w'))
for s in giau:
    k = max(B.dong(raw[s], 'is'), default=None)
    if not k: continue
    for p in ('is', 'cf'): raw[s][p] = [r for r in raw[s][p] if (r['yearReport'], r['lengthReport']) != k]
    raw[s]['ratio'] = [r for r in raw[s]['ratio'] if (int(r.get('yearReport') or 0), int(r.get('quarter') or 0)) != k]
json.dump(raw, open('data/funda_raw2.json', 'w'))
r = subprocess.run([sys.executable, 'bctc_du_phong.py'], env=dict(os.environ, VIETCAP_KQ='failure')); print('mã thoát', r.returncode)
m = json.load(open('data/funda_raw2.json')); dung = sai = thieu = 0; xau = []
for s in giau:
    A, C = B.dong(that[s], 'is'), B.dong(m[s], 'is')
    if not A: continue
    k = max(A)
    if k not in C: thieu += 1; continue
    f = next((f for f in B.DOANH_THU if A[k].get(f)), None)
    ok = B._khop(A[k].get('isa22') or A[k].get('isa20') or 0, C[k].get('isa22') or C[k].get('isa20') or 0) and (not f or B._khop(A[k][f], C[k].get(f) or 0))
    dung += ok; sai += not ok
    if not ok: xau.append((s, A[k].get(f), C[k].get(f), A[k].get('isa22'), C[k].get('isa22')))
print(f'90 mã bị giấu quý: dựng đúng {dung}, sai {sai}, chưa dựng được {thieu}', xau[:6]); print('30 mã không giấu: đổi số', sum(1 for s in giu if m[s]['is'] != that[s]['is']))
P = prep.parse_funda('data/funda_raw2.json'); print('prep đọc được', len(P), 'mã; FPT quý cuối', {k: P['FPT'][-1].get(k) for k in ('y', 'q', 'rev', 'npat', 'cfo', 'avail', 'thieu_phan')})
sys.exit(1 if sai > 3 or dung < 75 else 0)
