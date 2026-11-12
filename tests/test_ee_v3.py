# -*- coding: utf-8 -*-
"""EE-V3 (Entry/Exit Expansion, CHỈ PREVIEW) — khoá: chống nhìn trước, chống vẽ lại, chống sống sót,
khớp lệnh thực tế (phí, trần/sàn, T+, thanh khoản), giải thích tín hiệu, và CÔ LẬP PROD.
Phần dữ liệu tổng hợp chạy ở CI; phần cần data/fa.npz tự bỏ qua khi không có.
Chạy: python tests/test_ee_v3.py   hoặc   python -m pytest -q tests/test_ee_v3.py"""
import os, sys, re, glob, json, copy, warnings
warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np
HAVE = os.path.exists(os.path.join(ROOT, 'data', 'fa.npz'))
from research.ee_v3 import features as FT, regime as RG, setups as ST, backtest as BT, context as CX, exits as EX, metrics as MX


# ------------------------------------------------------------------ dữ liệu tổng hợp có mẫu hình cài sẵn
def synth(n=300, seed=3):
    rng = np.random.default_rng(seed)
    cal = np.array([str(np.datetime64('2020-01-01') + np.timedelta64(i, 'D')) for i in range(n)])
    K = 4
    C = np.zeros((n, K)); V = np.full((n, K), 1e6)
    # mã 0: PIVOT RETEST — tăng, đỉnh pivot ở 200, giảm đều, phá đỉnh ở 231, retest 233–235
    a = np.concatenate([np.linspace(50, 100, 200), [105], np.linspace(104, 95, 30)])
    a = np.concatenate([a, [108, 109, 108, 107, 108.5], np.linspace(109, 120, n - 236)])
    C[:, 0] = a[:n]; V[231, 0] = 3e6; V[235, 0] = 1.3e6
    # mã 1: CAPITULATION V — đi ngang, giảm 20% 230–239 (capitulation 237), đảo chiều 241
    b = np.concatenate([np.linspace(90, 100, 230), np.linspace(99, 81, 7), [77.5, 78.5, 79.2], [80.5, 84.0]])
    b = np.concatenate([b, np.linspace(85, 95, n - 242)])
    C[:, 1] = b[:n]; V[237, 1] = 3e6; V[241, 1] = 2e6
    # mã 2: ngẫu nhiên; mã 3: ngẫu nhiên rồi MẤT DỮ LIỆU từ phiên 270 (huỷ niêm yết)
    for k in (2, 3):
        C[:, k] = 50 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, n)))
        V[:, k] = rng.uniform(5e5, 2e6, n)
    H = C * 1.01; L = C * 0.99; O = np.vstack([C[:1], C[:-1]])
    H[200, 0] = 106.0; L[234, 0] = 106.0; H[234, 0] = 107.5; L[235, 0] = 107.4; H[235, 0] = 108.6
    L[239, 1] = 79.0; H[240, 1] = 80.8; L[240, 1] = 79.5; H[241, 1] = 84.2; L[241, 1] = 80.6
    C[237, 1] = 77.5; O[237, 1] = 81.6
    for k in (3,):
        for X in (C, H, L, O, V):
            X[270:, k] = np.nan
    d = dict(cal=cal, sym=np.array(['PRX', 'CVX', 'RND', 'DEL']), exch=np.array(['HOSE'] * K),
             AdjOpen=O, AdjHigh=H, AdjLow=L, AdjClose=C, Volume=V,
             PriceOpen=O * 1000, PriceHigh=H * 1000, PriceLow=L * 1000, PriceClose=C * 1000,
             PriceBasic=np.vstack([C[:1], C[:-1]]) * 1000, TotalValue=V * C * 1000)
    vni = np.linspace(800, 1200, n)
    return d, vni


def _ctx(d, vni):
    return CX.from_arrays(d, I=None, sect={}, vni=vni)


def _trunc(d, i):
    return {k: (v[:i + 1] if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == len(d['cal']) and k not in ('sym', 'exch') else v)
            for k, v in d.items()}


def _eq(a, b):
    a = np.asarray(a, dtype=float); b = np.asarray(b, dtype=float)
    return np.array_equal(np.isnan(a), np.isnan(b)) and np.allclose(np.nan_to_num(a), np.nan_to_num(b), rtol=1e-5, atol=1e-6)


# ------------------------------------------------------------------ 1. chống nhìn trước / vẽ lại
def test_features_khong_nhin_truoc_cat_cut():
    d, vni = synth()
    F = FT.build(FT.px_from(d), mret=RG.market_ret(vni))
    for i in (60, 150, 203, 232, 241, 299):
        dt_ = _trunc(d, i)
        Fi = FT.build(FT.px_from(dt_), mret=RG.market_ret(vni[:i + 1]))
        for k in F:
            assert _eq(F[k][i], Fi[k][i]), ('nhin truoc', k, i)


def test_tin_hieu_khong_doi_khi_lam_nhieu_tuong_lai():
    d, vni = synth()
    base = ST.scan(_ctx(d, vni))
    rng = np.random.default_rng(0)
    for cut in (232, 236, 245):
        d2 = copy.deepcopy(d); v2 = vni.copy()
        for k in ('AdjOpen', 'AdjHigh', 'AdjLow', 'AdjClose', 'Volume', 'PriceOpen', 'PriceHigh', 'PriceLow',
                  'PriceClose', 'PriceBasic', 'TotalValue'):
            d2[k][cut + 1:] = d2[k][cut + 1:] * rng.uniform(0.5, 1.5, d2[k][cut + 1:].shape)
        v2[cut + 1:] = v2[cut + 1:] * rng.uniform(0.7, 1.3, len(v2) - cut - 1)
        s2 = ST.scan(_ctx(d2, v2))
        A = [(s['setup'], s['t'], s['sym']) for s in base if s['t'] <= cut]
        B = [(s['setup'], s['t'], s['sym']) for s in s2 if s['t'] <= cut]
        assert A == B, (cut, A, B)


def test_pivot_khong_ve_lai():
    d, vni = synth()
    P = FT.pivots(d['AdjHigh'], d['AdjLow'], 3)
    for i in range(10, 299, 7):
        Pi = FT.pivots(d['AdjHigh'][:i + 1], d['AdjLow'][:i + 1], 3)
        assert _eq(P['ph'][:i + 1], Pi['ph']) and _eq(P['pl'][:i + 1], Pi['pl']), i
    # pivot đỉnh ở phiên 200 chỉ được biết từ phiên 203
    assert np.isnan(P['ph'][202, 0]) or P['ph'][202, 0] != 106.0
    assert P['ph'][203, 0] == np.float32(106.0)


def test_regime_nhan_qua():
    vni = np.concatenate([np.linspace(800, 1200, 260), np.linspace(1200, 700, 200)])
    full = RG.classify(vni)['label']
    for i in (250, 300, 400, 459):
        assert RG.classify(vni[:i + 1])['label'][i] == full[i]
    assert full[255] == RG.UP and full[459] == RG.DOWN


# ------------------------------------------------------------------ 2. chỉ báo chuẩn hoá
def test_rsi_wilder_va_relvol():
    x = np.array([[44.34], [44.09], [44.15], [43.61], [44.33], [44.83], [45.10], [45.42], [45.84], [46.08],
                  [45.89], [46.03], [45.61], [46.28], [46.28], [46.00], [46.03], [46.41], [46.22], [45.64]])
    r = FT.rsi_wilder(x, 14)
    # đối chiếu cài đặt độc lập (vòng lặp thuần Python, công thức Wilder)
    ch = np.diff(x[:, 0]); g = np.clip(ch, 0, None); l_ = np.clip(-ch, 0, None)
    ag, al = g[:14].mean(), l_[:14].mean(); ref = [100 - 100 / (1 + ag / al)]
    for k in range(14, len(ch)):
        ag = (ag * 13 + g[k]) / 14; al = (al * 13 + l_[k]) / 14; ref.append(100 - 100 / (1 + ag / al))
    assert np.isnan(r[13, 0]) and np.allclose(r[14:, 0], ref, atol=1e-3), (r[14:, 0], ref)
    assert 70 < r[14, 0] < 71                                                    # ~70,5 như ví dụ của Wilder
    up = np.arange(1, 40, dtype=float).reshape(-1, 1)
    assert FT.rsi_wilder(up)[-1, 0] == 100
    v = np.ones((30, 1)); v[25] = 3.0
    rv = FT.relvol(v, 20)
    assert abs(rv[25, 0] - 3.0) < 1e-6          # TB20 tính trên các phiên TRƯỚC, không gồm chính nó
    assert rv[26, 0] < 1.0


# ------------------------------------------------------------------ 3. setup bắt đúng mẫu hình + giải thích
def test_setup_bat_dung_mau_va_co_ly_do():
    d, vni = synth()
    sig = ST.scan(_ctx(d, vni))
    pr = [s for s in sig if s['setup'] == 'PR' and s['sym'] == 'PRX']
    cv = [s for s in sig if s['setup'] == 'CV' and s['sym'] == 'CVX']
    assert pr and 233 <= pr[0]['t'] <= 236, [(s['t'], s['ly_do']) for s in sig if s['sym'] == 'PRX']
    assert cv and cv[0]['t'] == 241, [(s['setup'], s['t']) for s in sig if s['sym'] == 'CVX']
    for s in pr + cv:
        assert s['conds'] and all(c['dat'] for c in s['conds']) and s['ly_do'] and s['regime'] in ('UP', 'SIDE', 'DOWN')
        assert s['inval'] < s['close']
    assert abs(pr[0]['level'] - 106.0) < 1e-4 and abs(cv[0]['vlow'] - 77.5 * 0.99) < 1.0


def test_gia_thuyet_khong_bi_tuyen_bo_toi_uu():
    src = open(os.path.join(ROOT, 'research', 'ee_v3', 'setups.py'), encoding='utf-8').read()
    assert 'GIẢ THUYẾT' in src and 'KHÔNG phải giá trị đã tối ưu' in src
    assert ST.HYP['pr_dist_max'] == 0.07 and ST.HYP['cv_rsi'] == 30 and ST.HYP['pr_rsi'] == 50
    assert ST.HYP['cv_depth']['UP'] == 0.15 and ST.HYP['cv_depth']['DOWN'] == 0.20 and EX.XH['vr_hold'] == 40


# ------------------------------------------------------------------ 4. khớp lệnh thực tế
def test_phi_truot_gia_va_T_cong():
    d, vni = synth()
    ctx = _ctx(d, vni)
    s = dict(setup='PR', t=100, j=2, sym='RND', date=str(ctx['cal'][100]), regime='UP', inval=0.0, level=1, relvol=1,
             group='KHAC', beta=None, ly_do='test')
    # giá phẳng: lỗ khứ hồi = phí + trượt giá
    c = ctx['px']
    for k in ('o', 'h', 'l', 'c'):
        c[k][:, 2] = 50.0
    for k in ('o', 'h', 'l', 'c'):
        ctx['raw'][k][:, 2] = 50000.0
    ctx['raw']['ref'][:, 2] = 50000.0
    X = dict(EX.XH, time_cap=3, trail_from=99)
    tr = BT.run(ctx, [s], 'trades', X=X)['trades'][0]
    exp = (1 - 0.002) * (1 - 0.0025) / ((1 + 0.002) * (1 + 0.0015)) - 1
    assert abs(tr['pnl'] - exp) < 1e-6, (tr['pnl'], exp)
    assert BT.EXEC['fee_buy'] == 0.0015 and BT.EXEC['fee_sell'] == 0.0025
    e = list(ctx['cal']).index(tr['entry']); x = list(ctx['cal']).index(tr['exit'])
    assert e == 101 and x - e >= BT.EXEC['sell_from'], (e, x)


def test_khong_mua_tran_khong_ban_san_khoa():
    d, vni = synth()
    ctx = _ctx(d, vni)
    ref = ctx['raw']['ref']
    ctx['raw']['o'][101, 2] = ref[101, 2] * 1.07       # mở cửa trần HOSE
    ok, why = BT.can_buy(ctx, 101, 2)
    assert not ok and 'trần' in why
    lo = BT.limits(ctx, 150, 2)[1]
    for k in ('o', 'h', 'l'):
        ctx['raw'][k][150, 2] = lo
    ok, why = BT.can_sell(ctx, 150, 2)
    assert not ok and why == 'khoá sàn'
    ctx['raw']['o'][151, 2] = np.nan
    assert BT.can_buy(ctx, 151, 2)[0] is False


def test_ma_huy_niem_yet_dong_vi_the_va_khong_mat_lenh():
    d, vni = synth()
    ctx = _ctx(d, vni)
    s = dict(setup='TC', t=262, j=3, sym='DEL', date=str(ctx['cal'][262]), regime='UP', inval=0.0, level=1, relvol=1,
             group='KHAC', beta=None, ly_do='test')
    X = dict(EX.XH, hard=-9, mf_n=999, mf_rsi=-1, dist_n=99, climax_peak=9, trail_from=999, time_cap=999)
    tr = BT.run(ctx, [s], 'trades', X=X)['trades']
    assert len(tr) == 1 and tr[0]['rule'] == 'DELISTED' and tr[0]['exit'] <= str(ctx['cal'][269])


def test_thanh_khoan_gioi_han_khoi_luong():
    d, vni = synth()
    ctx = _ctx(d, vni)
    ctx['tv20'][:, 2] = 1e9                          # GTGD TB20 = 1 tỷ -> tối đa 50 triệu/lệnh
    s = dict(setup='PR', t=100, j=2, sym='RND', date=str(ctx['cal'][100]), regime='UP', inval=0.0, level=1, relvol=1,
             group='KHAC', beta=None, ly_do='test')
    tr = BT.run(ctx, [s], 'trades')['trades'][0]
    assert tr['cost'] <= 0.05 * 1e9 * 1.0001


def test_moi_lenh_ban_co_ly_do_trong_4_co_che_hoac_nhan_rieng():
    d, vni = synth()
    ctx = _ctx(d, vni)
    tr = BT.run(ctx, ST.scan(ctx), 'trades')['trades']
    assert tr
    for x in tr:
        assert x['rule'] in EX.NAMES and x['ly_do_mua']
        assert x['rule'] in ('END', 'DELISTED') or x['dec_date'] is not None


def test_metrics_canh_bao_mau_nho():
    assert 'MẪU NHỎ' in MX.sample_flag(5) and MX.sample_flag(150) == 'đủ mẫu'
    s = MX.stats([dict(pnl=0.1, mae=-0.01, mfe=0.12, held=5, exit='2020-01-01'),
                  dict(pnl=-0.05, mae=-0.06, mfe=0.01, held=4, exit='2020-02-01')])
    assert s['n'] == 2 and s['profit_factor'] == 2.0 and 'MẪU NHỎ' in s['canh_bao']


# ------------------------------------------------------------------ 5. CÔ LẬP PROD
PROD_FILES = None


def test_khong_file_prod_nao_import_ee_v3():
    bad = []
    for f in glob.glob(os.path.join(ROOT, '**', '*.py'), recursive=True):
        rel = os.path.relpath(f, ROOT)
        if rel.startswith(('research', 'tests', 'archive')):
            continue
        if re.search(r'ee_v3', open(f, encoding='utf-8', errors='ignore').read()):
            bad.append(rel)
    for f in glob.glob(os.path.join(ROOT, '.github', 'workflows', '*.yml')):
        txt = open(f, encoding='utf-8').read()
        if 'ee_v3' in txt and 'test_ee_v3' not in txt:
            bad.append(f)
    assert not bad, bad


def test_prod_cfg_khong_co_khoa_ee():
    import engine2 as E
    from produce2 import PROD
    assert not [k for k in list(E.CFG) + list(PROD) if k.startswith(('ee_', 'pr_', 'cv_', 'tc_'))]


def test_chi_ghi_vao_evidence_ee_v3():
    src = open(os.path.join(ROOT, 'research', 'ee_v3', 'run.py'), encoding='utf-8').read()
    assert "OUT = os.path.join('evidence', 'ee_v3')" in src
    for pat in ("'data/", '"data/', "'site/", '"site/', 'import publish', 'from publish', 'import alerts2', 'watchlist.json'):
        assert pat not in src.replace("data/VNINDEX.json", ''), pat
    for f in glob.glob(os.path.join(ROOT, 'research', 'ee_v3', '*.py')):
        s = open(f, encoding='utf-8').read()
        assert "open(" not in s or f.endswith(('run.py', 'regime.py')), f        # regime.py: chỉ đọc VNINDEX


# ------------------------------------------------------------------ 6. dữ liệu thật (bỏ qua khi không có)
def _real():
    import engine2 as E
    return E, CX.load()


def test_that_vu_tru_co_ma_da_chet():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    E, ctx = _real()
    c = ctx['px']['c']; N = c.shape[0]
    last = np.array([np.max(np.where(~np.isnan(c[:, j]))[0]) if (~np.isnan(c[:, j])).any() else -1 for j in range(c.shape[1])])
    dead = np.where((last >= 0) & (last < N - 60))[0]
    assert len(dead) > 50, len(dead)                      # dữ liệu có mã đã ngừng giao dịch
    in_uni = [j for j in dead if ctx['U'][:last[j] + 1, j].any()]
    assert len(in_uni) >= 5, len(in_uni)                  # và chúng từng nằm trong vũ trụ giao dịch theo thời điểm
    assert not ctx['U'][N - 1, dead].any()                # không có trong vũ trụ khi đã chết


def test_that_tin_hieu_khong_nhin_truoc():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    E, ctx = _real()
    N = len(ctx['cal'])
    full = ST.scan(ctx, t0=N - 400)
    import engine2 as E2
    d, I, tls, sect = E2.load()
    cut = N - 150
    dT = {k: (v[:cut + 1] if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == N and k not in ('sym', 'exch') else v)
          for k, v in d.items()}
    IT = {k: (v[:cut + 1] if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == N else v) for k, v in I.items()}
    E2._CACHE.pop('_mc_eff', None); E2._CACHE.pop('_mc_ff', None)
    ctxT = CX.from_arrays(dT, IT, sect, vni=ctx['regime']['vni'][:cut + 1])
    E2._CACHE.pop('_mc_eff', None); E2._CACHE.pop('_mc_ff', None)
    part = ST.scan(ctxT, t0=N - 400)
    A = [(s['setup'], s['t'], s['sym']) for s in full if s['t'] <= cut]
    B = [(s['setup'], s['t'], s['sym']) for s in part]
    assert A == B, (len(A), len(B), sorted(set(A) ^ set(B))[:10])


def test_that_prod_khong_doi():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    from research.ee_v3.run import prod_fingerprint
    a = prod_fingerprint(); a.pop('v_door_trades')
    E, ctx = _real()
    sig = ST.scan(ctx, t0=len(ctx['cal']) - 300)
    BT.run(ctx, sig, 'portfolio')
    b = prod_fingerprint(); b.pop('v_door_trades')
    assert a == b, (a, b)


if __name__ == '__main__':
    fs = [(k, v) for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]
    bad = 0
    for k, f in fs:
        try:
            f(); print('PASS', k)
        except Exception as e:
            bad += 1; print('FAIL', k, repr(e)[:400])
    print(f'{len(fs) - bad}/{len(fs)} PASS')
    sys.exit(1 if bad else 0)
