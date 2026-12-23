"""DIỄN TẬP bộ quét trong phiên: bảng giá dự phòng (Vietcap, VPS) so với FireAnt, từng mã. Chạy ngoài giờ giao dịch.
Dùng: python dien_tap_live.py <thư mục nguyensoninvest>. Thoát 1 nếu phủ < 95% hoặc giá lệch."""
import json
import os
import sys

os.chdir(sys.argv[1])
sys.path.insert(0, '.')
import requests  # noqa: E402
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
if hong:
    r0 = requests.post('https://trading.vietcap.com.vn/api/price/symbols/getList', json={'symbols': ['HPG', 'FPT']}, headers=NL.VC, timeout=20)
    print('Vietcap thô:', r0.status_code, r0.text[:1500])
    for u in ('https://dchart-api.vndirect.com.vn/dchart/history?resolution=D', 'https://histdatafeed.vps.com.vn/tradingview/history?resolution=1D'):
        try:
            r0 = requests.get(f'{u}&symbol=VNINDEX&from={int(__import__("time").time()) - 9 * 86400}&to={int(__import__("time").time())}', headers=NL.UA, timeout=15); print(u[:40], r0.status_code, r0.text[:300])
        except Exception as e:
            print(u[:40], type(e).__name__)
print(f'phủ {len(bang)}/{len(ma)} · {NL.mo_ta()} · thiếu {[s for s in ma if s not in bang][:15]}')
vps = {}
import requests  # noqa: E402
for k in range(0, len(ma), 100):
    for x in requests.get('https://bgapidatafeed.vps.com.vn/getliststockdata/' + ','.join(ma[k:k + 100]), headers=NL.UA, timeout=30).json():
        y = NL.dong_vps(x, 'x')
        if y:
            vps[y[0]] = y[1]
# KL/GTGD: bảng giá không gồm thoả thuận còn FireAnt có, nên chỉ in để biết (thiếu thì chỉ báo ít đi, không báo thừa)
for ten, B in (('Vietcap', bang), ('VPS', vps)):
    for c, ng in (('PriceClose', .98), ('PriceBasic', .98), ('PriceHigh', .97), ('PriceLow', .97), ('Volume', 0), ('TotalValue', 0), ('MarketCap', 0)):
        e = [(abs(B[s][c] / float(fa[s][c]) - 1), s) for s in B if s in fa and (ten == 'VPS' or str(fa[s].get('Date'))[:10] == B[s]['Date'][:10]) and fa[s].get(c) and B[s].get(c)]
        if not e:
            print(f'  {ten} {c}: không so được'); continue
        ok = sum(1 for x, _ in e if x < .005)
        print(f'  {ten} {c}: {ok}/{len(e)} khớp · lệch nhất {[(s, f"{x:.2%}") for x, s in sorted(e, reverse=True)[:4] if x > .005]}')
        hong |= ok < ng * len(e)
R = T['regime_live']['state']
b = LS.vni_dnse()
d, c, v = b[-1]
x = NL.vni(d, b[-2][0], b[-2][2])
print('VN-Index', d, 'DNSE', c, f'{v:,.0f}', '· dự phòng', x)
hong |= not x or abs(x[0] / c - 1) > .001

# ---- PHÁT LẠI cả bộ quét cho phiên gần nhất, bằng bản trang của đêm trước phiên đó: FireAnt sống vs FireAnt chết ----
import subprocess  # noqa: E402
ses = max(r['Date'][:10] for r in bang.values())
goc = os.getcwd()
for h in subprocess.run(['git', 'log', '--format=%H', '-60', '--', 'thresholds.json'], capture_output=True, text=True).stdout.split():
    if json.loads(subprocess.run(['git', 'show', h + ':thresholds.json'], capture_output=True, text=True).stdout)['asof'] < ses:
        break
print('phát lại phiên', ses, 'với bản trang', h[:8])
kq = {}
MA = "import nguon_live as N, sys\nif sys.argv[1]=='chet': N._S.update(chet=True)\nimport live_scan as L\nL.main()"
for che in ('song', 'chet'):
    d = f'/tmp/lai_{che}'
    subprocess.run(['git', 'worktree', 'add', '-f', '--detach', d, h], check=True, capture_output=True)
    for f in ('live_scan.py', 'nguon_live.py'):
        open(f'{d}/{f}', 'w').write(open(f'{goc}/{f}').read())
    r = subprocess.run([sys.executable, '-c', MA, che], cwd=d, capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k not in ('NTFY_TOPIC', 'TELEGRAM_TOKEN')})
    print(f'--- {che}: mã thoát {r.returncode}\n' + '\n'.join(r.stdout.splitlines()[-14:]) + r.stderr[-900:])
    x = kq[che] = json.load(open(f'{d}/live.json'))
    H = x['source_health']
    print(che, x['status'], x['session'], 'đèn', x.get('light'), x.get('light_live') or x.get('den'), '· phủ', H.get('coverage'), '· cắt ngang', {k: v for k, v in (H.get('xsec') or {}).items() if k != 'unknown_syms'})
    print('   ', [(y['sym'], y['level'], y.get('reason'), y.get('score')) for y in x['hits']])
A, B = ({y['sym']: y['level'] for y in kq[c]['hits']} for c in ('song', 'chet'))
lech = {s: (A.get(s), B.get(s)) for s in set(A) | set(B) if A.get(s) != B.get(s)}
print('khác mức giữa hai lượt:', lech or 'không')
hong |= kq['chet']['status'] != kq['song']['status'] or len(lech) > 3 or any(b == 'MUA' and a != 'MUA' for a, b in lech.values())
sys.exit(1 if hong else 0)
