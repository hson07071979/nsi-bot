"""DIỄN TẬP bộ quét trong phiên: bảng giá dự phòng (Vietcap, VPS) so với FireAnt, từng mã. Chạy ngoài giờ giao dịch.
Dùng: python dien_tap_live.py <thư mục nguyensoninvest>. Thoát 1 nếu phủ < 95% hoặc giá lệch."""
import json
import os
import sys

os.chdir(sys.argv[1])
sys.path.insert(0, '.')
import nguon_live as NL  # noqa: E402
import live_scan as LS  # noqa: E402

T = json.load(open('thresholds.json', encoding='utf-8'))
ma = list(T['syms'])
print('FireAnt đang', 'CHẾT' if NL.fireant_chet() else 'sống')
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
import datetime as dt  # noqa: E402
fr = (dt.date.today() - dt.timedelta(days=21)).isoformat()
with ThreadPoolExecutor(8) as ex:        # đúng đường bộ quét đi: HistoricalQuotes từng mã
    fa = {s: r for s, r in zip(ma, ex.map(lambda s: LS.latest_row(s, fr, '9999-12-31'), ma)) if r}
NL._S.update(chet=True)
bang = {s: r for s in ma for r in [NL.dong(s)] if r}
hong = len(bang) < 0.95 * len(ma)
print(f'phủ {len(bang)}/{len(ma)} · {NL.mo_ta()} · thiếu {[s for s in ma if s not in bang][:15]}')
vps = {}
import requests  # noqa: E402
for k in range(0, len(ma), 100):
    for x in requests.get('https://bgapidatafeed.vps.com.vn/getliststockdata/' + ','.join(ma[k:k + 100]), headers=NL.UA, timeout=30).json():
        y = NL.dong_vps(x, 'x')
        if y:
            vps[y[0]] = y[1]
for ten, B in (('Vietcap', bang), ('VPS', vps)):
    for c, ng in (('PriceClose', .98), ('PriceBasic', .98), ('PriceHigh', .97), ('PriceLow', .97), ('Volume', .9), ('TotalValue', .9), ('MarketCap', 0)):
        e = [(abs(B[s][c] / float(fa[s][c]) - 1), s) for s in B if s in fa and (ten == 'VPS' or str(fa[s].get('Date'))[:10] == B[s]['Date'][:10]) and fa[s].get(c) and B[s].get(c)]
        if not e:
            print(f'  {ten} {c}: không so được'); continue
        ok = sum(1 for x, _ in e if x < .005)
        print(f'  {ten} {c}: {ok}/{len(e)} khớp · lệch nhất {[(s, f"{x:.2%}") for x, s in sorted(e, reverse=True)[:4] if x > .005]}')
        hong |= ok < ng * len(e)
xs = list(T['spec_u']['xs'])
vang = [s for s in xs if not NL.dong(s)]
ses = max(r['Date'][:10] for r in bang.values())
NL._S.update(chet=False)
with ThreadPoolExecutor(8) as ex:
    kq = list(zip(vang, ex.map(lambda s: LS.phien_row(s, ses), vang)))
print('mã cắt ngang không có trên bảng dự phòng:', len(vang), '/', len(xs), '· FireAnt: không dòng', sum(r is None for _, r in kq), '· không rõ', sum(r is LS.KHONG_RO for _, r in kq))
co = [(s, r) for s, r in kq if isinstance(r, dict)]
print('  FireAnt có dòng', len(co), [(s, r.get('PriceClose'), r.get('PriceBasic'), r.get('Volume'), r.get('AdjClose'), r.get('TotalValue')) for s, r in co[:12]], '· KL > 0:', [s for s, r in co if r.get('Volume')][:30])
R0 = requests.post('https://trading.vietcap.com.vn/api/price/symbols/getList', json={'symbols': vang[:50]}, headers=NL.VC, timeout=20).json()
print('  Vietcap trả', len(R0), 'trên', len(vang[:50]), [((x.get('listingInfo') or {}).get('symbol'), (x.get('listingInfo') or {}).get('tradingDate'), (x.get('listingInfo') or {}).get('refPrice'), (x.get('matchPrice') or {}).get('accumulatedVolume'), (x.get('matchPrice') or {}).get('matchPrice')) for x in R0[:8]])
R = T['regime_live']['state']
b = LS.vni_dnse()
d, c, v = b[-1]
x = NL.vni(d, b[-2][0], b[-2][2])
print('VN-Index', d, 'DNSE', c, f'{v:,.0f}', '· dự phòng', x)
hong |= not x or abs(x[0] / c - 1) > .001
sys.exit(1 if hong else 0)
