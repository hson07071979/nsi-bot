# -*- coding: utf-8 -*-
"""GIÁ NGÀY KHÔNG ĐƯỢC PHỤ THUỘC MỘT NGUỒN (24/12/2026).

12–13/12/2026 FireAnt chết hơn 24 giờ: mọi lượt dựng dừng ở bước cào giá, web đứng ở phiên cũ. Bước này chạy NGAY SAU
fireant.py, dù bước đó thành công hay hỏng:

  · FireAnt đủ và có phiên mới nhất  -> không làm gì.
  · FireAnt chết / ra chậm một phiên -> lấy bản FireAnt lần trước (cache), NỐI THÊM các phiên thiếu từ
        VNDIRECT (cả thị trường, 1 lượt gọi) -> Vietstock (từng mã) -> CafeF (từng mã).
  · FireAnt sống nhưng vài mã thanh khoản thiếu phiên cuối -> vá riêng các mã đó.

Không bao giờ đoán: phiên nào nguồn dự phòng phủ dưới MIN_PHU, hoặc giá đóng cửa lệch nguồn đối chứng (VPS/DNSE/KBS),
thì bỏ nguồn đó và thử nguồn kế; hết nguồn thì dừng như cũ, không đăng.

Giá điều chỉnh: ngày giao dịch không hưởng quyền (tham chiếu khác giá đóng cửa phiên trước), hạ phần lịch sử theo đúng tỷ lệ
tham chiếu / đóng cửa trước — cùng cách FireAnt tính. FireAnt sống lại thì fireant.py cào đè 45 ngày gần nhất và cào lại toàn bộ
mã nào giá điều chỉnh lệch, nên dòng dự phòng tự được thay bằng số FireAnt.

  python gia_du_phong.py               chạy thật
  python gia_du_phong.py --dien-tap    cắt bỏ 2 phiên cuối của bản FireAnt, dựng lại bằng nguồn dự phòng rồi so từng ô (không ghi gì)
"""
import datetime as dt, json, os, statistics, sys
from concurrent.futures import ThreadPoolExecutor

F = 'data/fireant_daily.json'
MIN_PHU = 0.93          # tỷ lệ mã đang giao dịch có dòng phiên đó (bằng MIN_LAST_COVER của fireant.py)
THANH_KHOAN = 5e9       # mã "thanh khoản": GTGD >= 5 tỷ (bằng orderflow_fill.py)
LECH_THAM_CHIEU = 0.003
ADJ = ('AdjOpen', 'AdjHigh', 'AdjLow', 'AdjClose')
LENH = ('BuyCount', 'BuyQuantity', 'SellCount', 'SellQuantity')


def gio_vn():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=7)


def phien_thieu(cuoi, now=None):
    """Các phiên ĐÃ ĐÓNG sau `cuoi`, đọc từ lịch thật của VN-Index (không suy từ thứ trong tuần: ngày lễ sẽ sai)."""
    now = now or gio_vn()
    x = json.load(open('data/VNINDEX.json'))
    ds = sorted({dt.datetime.utcfromtimestamp(t).date().isoformat() for t in x['t']})
    het = now.date().isoformat() if now.hour * 60 + now.minute >= 15 * 60 + 15 else (now.date() - dt.timedelta(days=1)).isoformat()
    return [d for d in ds if cuoi < d <= het]


def them_dong(c, r, san):
    """Nối một phiên vào chuỗi gọn `c` (khuôn fireant.compact). -> hệ số điều chỉnh đã áp (1.0 nếu không có)."""
    if c['d'] and r['Date'] <= c['d'][-1]:
        return None
    truoc = c['PriceClose'][-1] if c['d'] else None
    g = 1.0
    if truoc and (san or 'HOSE') != 'UPCOM':
        g = r['PriceBasic'] / truoc
    elif truoc and r.get('_he_so_truoc'):
        g = r['_he_so_truoc']               # UPCoM: tham chiếu là giá bình quân phiên trước, chỉ tin hệ số của nguồn
    if abs(g - 1) <= LECH_THAM_CHIEU:
        g = 1.0
    if g != 1.0:
        for k in ADJ:
            c[k] = [None if x is None else round(x * g, 4) for x in c[k]]
        c['AdjRatio'] = [None if x is None else round(x / g, 6) for x in c['AdjRatio']]
    mc = c['MarketCap'][-1] if c['d'] else None
    dong = {k: r.get(k) for k in c if k != 'd'}
    dong.update(AdjRatio=1.0, AdjOpen=r['PriceOpen'], AdjHigh=r['PriceHigh'], AdjLow=r['PriceLow'], AdjClose=r['PriceClose'])
    if mc:      # luôn đi tiếp từ số FireAnt: số cổ phiếu của mỗi nguồn chốt khác ngày, đổi thang giữa chừng sẽ nhảy vốn hoá
        dong['MarketCap'] = mc * r['PriceClose'] / r['PriceBasic']      # vốn hoá đi theo lãi/lỗ trong phiên, đúng cả khi chia tách
    if dong.get('MarketCap'):
        dong['Shares'] = dong['MarketCap'] / r['PriceClose']
    c['d'].append(r['Date'])
    for k in c:
        if k != 'd':
            v = dong.get(k)
            c[k].append(None if v is None else round(float(v), 4))
    return g


def dang_song(data, cuoi):
    """Mã còn giao dịch: có phiên trong 10 ngày trước `cuoi`."""
    moc = (dt.date.fromisoformat(cuoi) - dt.timedelta(days=10)).isoformat()
    return {s for s, c in data.items() if c['d'] and c['d'][-1] >= moc}


def thanh_khoan(data, ma):
    return sorted((s for s in ma if data[s]['d']), key=lambda s: -(statistics.median([x or 0 for x in data[s]['TotalValue'][-5:]])))


def noi_tiep(rows, data, ly):
    """VPS, DNSE, KBS đều chết: không có nguồn thứ hai để so. Trước 24/12/2026 trường hợp này được cho qua không kiểm gì.
    Nay kiểm bằng chính lịch sử đã có: giá tham chiếu HOSE của phiên mới phải bằng giá đóng cửa phiên trước (>= 85% mã, phần còn
    lại là ngày chia quyền), giá đóng cửa nằm trong biên độ, và phải có giao dịch thật. Trượt thì bỏ nguồn."""
    ma = [s for s in thanh_khoan(data, [s for s in rows if s in data]) if data[s]['d'] and data[s]['PriceClose'][-1]][:100]
    co = [s for s in ma if rows[s].get('_khop') and rows[s].get('PriceBasic') and rows[s].get('PriceClose')]
    if len(co) < 30:
        return False, f'{ly}; chỉ {len(co)} mã lớn có giao dịch — không đủ để tự kiểm'
    khop = sum(1 for s in co if abs(rows[s]['PriceBasic'] / data[s]['PriceClose'][-1] - 1) <= LECH_THAM_CHIEU) / len(co)
    bien = sum(1 for s in co if abs(rows[s]['PriceClose'] / rows[s]['PriceBasic'] - 1) <= 0.155) / len(co)
    return khop >= 0.85 and bien >= 0.98, f'{ly}; tự kiểm: tham chiếu nối đúng {khop:.0%}, trong biên độ {bien:.0%}'


def doi_chung(rows, data, ngay, n=30):
    """So giá đóng cửa + khối lượng khớp với một nguồn KHÁC cho n mã thanh khoản nhất. -> (đạt?, mô tả)"""
    from nguon_dp import gia
    ma = [s for s in thanh_khoan(data, [s for s in rows if s in data]) if rows[s].get('_khop')][:n]
    with ThreadPoolExecutor(4) as p:
        kq = [(s, x) for s, x in zip(ma, p.map(lambda s: gia.dong_cua(s, ngay), ma)) if x]
    if len(kq) < 10:
        return noi_tiep(rows, data, f'chỉ {len(kq)} mã đối chứng được')
    sai = [s for s, (c, v, _) in kq if abs(rows[s]['PriceClose'] / c - 1) > 0.002 or abs(rows[s]['_khop'] / max(v, 1) - 1) > 0.02]
    return len(sai) <= 0.1 * len(kq), f'{len(kq) - len(sai)}/{len(kq)} mã khớp {"/".join(sorted({x[2] for _, x in kq}))}' + (f', lệch: {" ".join(sai[:8])}' if sai else '')


def lay_phien(ngay, data, song, nho):
    """Dòng của mọi mã cho phiên `ngay`: thử lần lượt từng nguồn tới khi ĐỦ PHỦ và KHỚP đối chứng. -> (rows, nguồn, mô tả) hoặc None"""
    from nguon_dp import gia
    can = sorted(song)
    tung_ma = lambda fn: (lambda: {s: r for s, r in nho_lay(fn, can, ngay, nho).items()})
    for ten, fn in (('VNDIRECT', lambda: gia.vndirect(ngay)), ('Vietstock', tung_ma(gia.vietstock)), ('CafeF', tung_ma(gia.cafef))):
        if ten in nho.get('hong', ()):
            continue
        try:
            rows = fn()
        except Exception as e:
            rows = None; print(f'  {ten}: {type(e).__name__}: {e}', flush=True)
        if not rows:
            print(f'  {ngay} {ten}: không có dữ liệu', flush=True)
            if rows is None:
                nho.setdefault('hong', set()).add(ten)
            continue
        phu = sum(1 for s in can if s in rows) / max(1, len(can))
        dat, mo = doi_chung(rows, data, ngay)
        print(f'  {ngay} {ten}: phủ {phu:.1%} · {mo}', flush=True)
        if phu >= MIN_PHU and dat:
            return rows, ten, mo
    return None


def nho_lay(fn, can, ngay, nho):
    """Nguồn hỏi từng mã trả nhiều phiên một lúc -> hỏi một lần, nhớ cho các phiên sau."""
    kho = nho.setdefault(fn.__name__, {})
    if not kho:
        thu = [s for s in ('FPT', 'HPG', 'VCB', 'SSI') if s in can][:3]
        if not any(_im(fn, s) for s in thu):        # nguồn chết thì đừng hỏi cả nghìn mã
            nho.setdefault('hong', set()).add({'vietstock': 'Vietstock', 'cafef': 'CafeF'}[fn.__name__])
            return {}
        with ThreadPoolExecutor(4) as p:
            for s, r in zip(can, p.map(lambda s: _im(fn, s), can)):
                kho[s] = r or {}
    return {s: r[ngay] for s, r in kho.items() if ngay in r}


def _im(fn, s):
    try:
        return fn(s)
    except Exception:
        return None


def san_that():
    try:
        import csv
        return {r['symbol']: {'HSX': 'HOSE'}.get(r['exchange'], r['exchange']) for r in csv.DictReader(open('data/by_exchange.csv', encoding='utf-8'))}
    except Exception:
        return {}


def bu(raw, ngay_can, san):
    """Nối các phiên `ngay_can` vào raw['data'] tại chỗ. -> báo cáo, hoặc None nếu có phiên không nguồn nào đạt."""
    data = raw['data']; nho = {}; bc = dict(phien={}, dieu_chinh=[])
    for ngay in ngay_can:
        song = dang_song(data, max(c['d'][-1] for c in data.values() if c['d']))
        kq = lay_phien(ngay, data, song, nho)
        if kq is None:
            return None
        rows, ten, mo = kq
        n = 0
        for s in song:
            if s in rows:
                g = them_dong(data[s], rows[s], san.get(s) or rows[s].get('_san'))
                n += g is not None
                if g not in (None, 1.0):
                    bc['dieu_chinh'].append((s, ngay, round(g, 4)))
        bc['phien'][ngay] = dict(nguon=ten, ma=n, song=len(song), doi_chung=mo)
    return bc


def bu_so_lenh(data, san, tu_ngay):
    """Số lệnh đặt mua/bán (Điều kiện 9) cho mã thanh khoản ở các phiên >= tu_ngay còn trống. Không có thì để trống, không điền 0."""
    from nguon_dp import gia
    viec = []
    for s in thanh_khoan(data, dang_song(data, max(c['d'][-1] for c in data.values() if c['d']))):
        c = data[s]
        thieu = [d for i, d in enumerate(c['d']) if d >= tu_ngay and (c['TotalValue'][i] or 0) >= THANH_KHOAN and not ((c['BuyCount'][i] or 0) > 0 and (c['SellCount'][i] or 0) > 0)]
        if thieu:
            viec.append((s, thieu))
    try:
        from sources import vietstock as V; V._session()
    except Exception as e:
        print('  vietstock:', type(e).__name__)
    lap = 0
    with ThreadPoolExecutor(4) as p:
        for (s, thieu), r in zip(viec, p.map(lambda x: gia.so_lenh(x[0], san.get(x[0], 'HOSE'), x[1]), viec)):
            for d, v in r.items():
                i = data[s]['d'].index(d)
                for k in LENH:
                    data[s][k][i] = v[k]
                lap += 1
    return sum(len(t) for _, t in viec), lap


def va_lo(raw, san):
    """FireAnt sống nhưng vài mã thanh khoản thiếu phiên cuối: vá riêng từng mã từ VNDIRECT (nguồn này cũng phải có giao dịch thật)."""
    from nguon_dp import gia
    data = raw['data']; cuoi = max(c['d'][-1] for c in data.values() if c['d'])
    thieu = [s for s in dang_song(data, cuoi) if data[s]['d'][-1] < cuoi and statistics.median([x or 0 for x in data[s]['TotalValue'][-20:]]) >= THANH_KHOAN]
    if not thieu or len(thieu) > 60:
        return thieu, []
    lich = sorted({d for c in data.values() for d in c['d'][-12:]})
    kho = {d: gia.vndirect(d) or {} for d in lich if d > min(data[s]['d'][-1] for s in thieu)}
    va = []
    for s in thieu:
        ds = [d for d in lich if d > data[s]['d'][-1]]
        if ds and all((kho[d].get(s) or {}).get('_khop') for d in ds):
            for d in ds:
                them_dong(data[s], kho[d][s], san.get(s))
            va.append(s)
    return thieu, va


def ghi(raw):
    json.dump(raw, open(F + '.tmp', 'w')); os.replace(F + '.tmp', F)


def suc_khoe(**k):
    import data_health as DH
    DH.put('fireant_price', k)


def main():
    if not os.path.exists(F):
        sys.exit('HỎNG: không có bản FireAnt nào trong máy (cache trống) — nguồn dự phòng chỉ nối thêm phiên, không dựng lại lịch sử từ 2017.')
    raw = json.load(open(F)); san = san_that()
    cuoi = max(c['d'][-1] for c in raw['data'].values() if c['d'])
    can = phien_thieu(cuoi)
    fa_hong = os.environ.get('FIREANT_KQ', 'success') != 'success'
    print(f'bản FireAnt tới phiên {cuoi} · FireAnt đêm nay: {"HỎNG" if fa_hong else "chạy được"} · phiên còn thiếu: {can or "không"}', flush=True)
    if not can:
        if fa_hong:     # đã có đủ phiên (lượt trước trong ngày), chỉ là FireAnt chết lúc cào lại
            suc_khoe(source=f'FireAnt (bản lượt trước, đủ tới {cuoi})', status='OK', latest_session=cuoi, freshness=cuoi, last_error='FireAnt không trả lời lượt này')
            return
        thieu, va = va_lo(raw, san)
        if va:
            ghi(raw)
        if thieu:
            print(f'mã thanh khoản thiếu phiên cuối ở FireAnt: {" ".join(thieu)} · vá được: {" ".join(va) or "không"}')
        return
    if len(can) > 15:
        sys.exit(f'HỎNG: thiếu {len(can)} phiên — quá dài để nối bằng nguồn dự phòng, cần xem lại tay.')
    bc = bu(raw, can, san)
    from nguon_dp.chung import LOI, bao
    if bc is None:
        suc_khoe(source='FireAnt + VNDIRECT + Vietstock + CafeF', status='FAIL', latest_session=cuoi, last_error='không nguồn nào đạt: ' + '; '.join(f'{k} ×{v}' for k, v in LOI.most_common(4)))
        bao('Giá ngày: cả bốn nguồn hỏng', f'Không lấy được phiên {can[0]} từ FireAnt, VNDIRECT, Vietstock, CafeF. Web giữ bản phiên {cuoi}.')
        sys.exit('HỎNG: không nguồn dự phòng nào đủ phủ và khớp đối chứng — KHÔNG ghi, KHÔNG đăng bản thiếu.')
    moc = (dt.date.fromisoformat(can[0]) - dt.timedelta(days=14)).isoformat()
    n_thieu, n_lap = bu_so_lenh(raw['data'], san, moc)
    raw['du_phong'] = dict((raw.get('du_phong') or {}), **{d: x['nguon'] for d, x in bc['phien'].items()})
    ghi(raw)
    ten = ' + '.join(sorted({x['nguon'] for x in bc['phien'].values()}))
    p = bc['phien'][can[-1]]
    suc_khoe(source=f'{ten} (DỰ PHÒNG — FireAnt {"không trả lời" if fa_hong else "chưa có phiên này"})', status='OK', latest_session=can[-1], freshness=can[-1],
             coverage=round(p['ma'] / max(1, p['song']), 4), latest_session_coverage=round(p['ma'] / max(1, p['song']), 4),
             last_error='FireAnt hỏng lượt này' if fa_hong else 'FireAnt ra chậm', du_phong=bc['phien'], dieu_chinh=bc['dieu_chinh'][:30])
    print(json.dumps(bc, ensure_ascii=False)); print(f'số lệnh đặt mua/bán: trống {n_thieu}, lấp được {n_lap}')
    bao('Giá ngày đang chạy bằng nguồn dự phòng', f'FireAnt {"không trả lời" if fa_hong else "chưa có phiên " + can[-1]}. Đã lấy {len(can)} phiên từ {ten} ({p["doi_chung"]}). Web vẫn cập nhật bình thường.')


def dien_tap(n=2):
    """Bỏ n phiên cuối rồi dựng lại bằng nguồn dự phòng, so với số FireAnt thật. In sai số từng cột. Thoát 1 nếu vượt ngưỡng."""
    import copy
    raw = json.load(open(F)); san = san_that(); data = raw['data']
    lich = sorted({d for s in ('FPT', 'HPG', 'VCB') for d in data[s]['d']})
    bo = [d for d in lich if raw.get('du_phong', {}).get(d) is None][-n:]
    print('diễn tập: bỏ các phiên', bo, '· mã', len(data))
    that = {}
    for s, c in data.items():
        k = sum(1 for d in c['d'] if d < bo[0])
        if k < len(c['d']):
            that[s] = {f: c[f][k:] for f in c}; that[s]['truoc'] = c['AdjClose'][max(0, k - 30):k]
            for f in c:
                c[f] = c[f][:k]
            # đưa phần lịch sử về đúng thang "chưa biết quyền mới" như lúc FireAnt chưa có phiên này
            r = c['AdjRatio'][-1] if c['d'] else None
            if r and abs(r - 1) > 1e-6:
                for f in ADJ: c[f] = [None if x is None else x * r for x in c[f]]
                c['AdjRatio'] = [None if x is None else x / r for x in c['AdjRatio']]
    hong = False
    for bat in (None, 'VNDIRECT', 'VNDIRECT+Vietstock'):
        thu = dict(data=copy.deepcopy(data) if bat != 'VNDIRECT+Vietstock' else data)
        import gia_du_phong as G
        goc = G.lay_phien
        if bat:
            G.lay_phien = lambda ngay, d, song, nho, _g=goc: _g(ngay, d, song, (nho.setdefault('hong', set()).update(bat.split('+')) or nho))
        bc = G.bu(thu, bo, san); G.lay_phien = goc
        print(f'\n### tắt: {bat or "chỉ FireAnt"} ->', json.dumps(bc and bc['phien'], ensure_ascii=False))
        if bc is None:
            hong = True; continue
        L = [s for s in that if (that[s]['TotalValue'][-1] or 0) >= THANH_KHOAN and thu['data'][s]['d'][-1:] == that[s]['d'][-1:]]
        for k in ('PriceClose', 'PriceBasic', 'PriceOpen', 'PriceHigh', 'PriceLow', 'Volume', 'TotalValue', 'MarketCap', 'BuyForeignQuantity', 'AdjClose'):
            e = [abs(thu['data'][s][k][-1] / that[s][k][-1] - 1) for s in L if that[s][k][-1] and thu['data'][s][k][-1]]
            tot = sum(1 for x in e if x < 0.005)
            xau = sorted(((abs(thu['data'][s][k][-1] / that[s][k][-1] - 1), s, san.get(s), that[s][k][-1], thu['data'][s][k][-1]) for s in L if that[s][k][-1] and thu['data'][s][k][-1]), reverse=True)[:7]
            if xau and xau[0][0] > 0.005: print('     lệch nhất:', [(s, x, f'{e:.2%}', a, b) for e, s, x, a, b in xau if e > 0.005])
            print(f'  {k:20s} {tot}/{len(e)} mã lệch < 0,5% · lệch lớn nhất {max(e):.2%}' if e else f'  {k}: không có')
            # thoả thuận HNX mỗi nguồn tính một kiểu nên KL/GTGD được phép lệch ở vài mã; giá thì không
            if e and tot < (0.99 if k in ('PriceClose', 'PriceBasic', 'AdjClose') else 0.94 if k in ('Volume', 'TotalValue') else 0) * len(e): hong = True
        e = [(abs(a / b - 1), s) for s in L for a, b in zip(thu['data'][s]['AdjClose'][-len(that[s]['d']) - 30:-len(that[s]['d'])], that[s]['truoc']) if a and b]
        xau = sorted({s for x, s in e if x > 0.005})
        print(f'  lịch sử điều chỉnh 30 phiên trước: {len(xau)} mã lệch > 0,5% {xau[:12]} · quyền trong kỳ {bc["dieu_chinh"][:8]}')
        if not bat:
            nt, nl = bu_so_lenh(thu['data'], san, bo[0])
            so = [(s, i) for s in L for i, d in enumerate(that[s]['d']) if (that[s]['BuyCount'][i] or 0) > 0 and (that[s]['TotalValue'][i] or 0) >= THANH_KHOAN]
            ok = sum(1 for s, i in so if all(thu['data'][s][k][i - len(that[s]['d'])] and abs(thu['data'][s][k][i - len(that[s]['d'])] / that[s][k][i] - 1) < 0.01 for k in LENH))
            print('     lệch:', [(s, san.get(s), that[s]['d'][i], [that[s][k][i] for k in LENH], [thu['data'][s][k][i - len(that[s]['d'])] for k in LENH]) for s, i in so if not all(thu['data'][s][k][i - len(that[s]['d'])] and abs(thu['data'][s][k][i - len(that[s]['d'])] / that[s][k][i] - 1) < 0.01 for k in LENH)][:8])
            print(f'  số lệnh đặt mua/bán: trống {nt}, lấp {nl} · {ok}/{len(so)} ô khớp FireAnt')
            if so and ok < 0.9 * len(so): hong = True
    sys.exit(1 if hong else 0)


if __name__ == '__main__':
    dien_tap() if '--dien-tap' in sys.argv else main()
