# -*- coding: utf-8 -*-
"""EE-V3 — chạy nghiên cứu đầy đủ (CHẾ ĐỘ PREVIEW, KHÔNG đụng PROD).

  python -m research.ee_v3.run            # toàn bộ: backtest, regime, beta cao, WF, baseline, trước/sau, preview
  python -m research.ee_v3.run quick      # chỉ backtest + preview

Ghi DUY NHẤT vào evidence/ee_v3/. Không ghi data/, site/, out/; không gọi publish/alerts.
"""
import os, sys, json, time, hashlib, subprocess, datetime as dt, warnings
warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import numpy as np
from research.ee_v3 import context as CX, setups as ST, backtest as BT, metrics as MX, exits as EX

OUT = os.path.join('evidence', 'ee_v3')
SETUPS = ('PR', 'CV', 'TC')
START = '2019-01-02'


def _dump(name, obj):
    os.makedirs(OUT, exist_ok=True)
    dflt = lambda x: x.item() if hasattr(x, 'item') else str(x)
    if name.endswith('.gz'):                 # danh sách lớn (tín hiệu, lệnh): nén, mỗi phần tử một dòng
        import gzip
        with gzip.open(os.path.join(OUT, name), 'wt', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, default=dflt)
        return
    with open(os.path.join(OUT, name), 'w') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=dflt)


def prod_fingerprint():
    """Dấu vân tay PROD: hash cấu hình + kết quả backtest PROD (engine2.run(PROD))."""
    import engine2 as E
    from produce2 import PROD
    full = dict(E.CFG); full.update(PROD)
    h = hashlib.sha256(json.dumps(full, sort_keys=True, default=str).encode()).hexdigest()[:12]
    r = E.run(PROD, log=False)
    m = E.metrics(r)
    th = hashlib.sha256(json.dumps([(t['sym'], t['entry'], t['exit'], t['pnl_vnd']) for t in r['trades']],
                                   default=str).encode()).hexdigest()[:16]
    return dict(cfg_hash=h, trades_hash=th, n_trades=len(r['trades']),
                total_return=m['total_return'], maxdd=m['maxdd'], pf=m['pf'],
                v_door_trades=[t for t in r['trades'] if t.get('door') == 'V'])


def git_sha():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
    except Exception:
        return None


def per_setup(trades):
    return {s: dict(tong=MX.stats([x for x in trades if x['setup'] == s]),
                    theo_regime=MX.by([x for x in trades if x['setup'] == s], 'regime'),
                    theo_nhom=MX.by([x for x in trades if x['setup'] == s], 'group'),
                    theo_luat_thoat=MX.exits_breakdown([x for x in trades if x['setup'] == s]))
            for s in SETUPS}


def year_of(x): return x['entry'][:4]


def walk_forward(ctx, H, grid, years):
    """Neo (anchored): IS = mọi năm < Y, OOS = năm Y. Fixed = giả thuyết ban đầu (không chọn gì).
    Selected = biến thể có expectancy IS tốt nhất (n IS >= 30) trong lưới nhỏ, rồi đo ở OOS."""
    res = {}
    cache = {}
    for setup, knobs in grid.items():
        combos = [dict()] + knobs
        tr = {}
        for k, over in enumerate(combos):
            key = (setup, json.dumps(over, sort_keys=True, default=str))
            if key not in cache:
                sig = ST.scan(ctx, (setup,), ST.hyp(over), t0=int(np.searchsorted(ctx['cal'], START)))
                cache[key] = BT.run(ctx, sig, 'trades')['trades']
            tr[k] = [x for x in cache[key] if not x['open_end']]
        folds = []
        for Y in years:
            isr = {k: [x for x in v if year_of(x) < Y] for k, v in tr.items()}
            oos = {k: [x for x in v if year_of(x) == Y] for k, v in tr.items()}
            elig = [k for k in tr if len(isr[k]) >= 30]
            best = max(elig, key=lambda k: np.mean([x['pnl'] for x in isr[k]])) if elig else 0
            folds.append(dict(oos_year=Y, chon=combos[best], n_is=len(isr[best]),
                              fixed=MX.stats(oos[0]), selected=MX.stats(oos[best])))
        all_fixed = [x for x in tr[0] if year_of(x) in years]
        all_sel = []
        for f, Y in zip(folds, years):
            b = combos.index(f['chon'])
            all_sel += [x for x in tr[b] if year_of(x) == Y]
        plateau = {json.dumps(combos[k], default=str): MX.stats(tr[k]).get('expectancy') for k in tr}
        pos_folds = sum(1 for f in folds if (f['fixed'].get('expectancy') or -1) > 0 and f['fixed']['n'] > 0)
        res[setup] = dict(folds=folds, oos_fixed=MX.stats(all_fixed), oos_selected=MX.stats(all_sel),
                          plateau_expectancy_toan_ky=plateau, so_fold_duong=pos_folds,
                          so_fold_co_lenh=sum(1 for f in folds if f['fixed']['n'] > 0))
    return res


def random_baseline(ctx, trades, draws=100, seed=7):
    """Cùng NGÀY tín hiệu, cùng họ luật thoát, nhưng MÃ ngẫu nhiên trong vũ trụ ngày đó; mức vô hiệu chung −7%.
    -> phân phối expectancy; p = tỷ lệ lần ngẫu nhiên >= setup thật."""
    rng = np.random.default_rng(seed)
    c = ctx['px']['c']; U = ctx['U']
    out = {}
    for s in SETUPS:
        T = [x for x in trades if x['setup'] == s and not x['open_end']]
        if len(T) < 5:
            out[s] = dict(n=len(T), ghi_chu='quá ít lệnh để so ngẫu nhiên'); continue
        cal_idx = {str(d): i for i, d in enumerate(ctx['cal'])}
        days = [cal_idx[x['sig_date']] for x in T]
        real = float(np.mean([x['pnl'] for x in T]))
        ex = []
        for k in range(draws):
            sig = []
            for t in days:
                js = np.where(U[t])[0]
                if not len(js): continue
                j = int(rng.choice(js))
                sig.append(dict(setup=s, t=t, j=j, sym=str(ctx['sym'][j]), date=str(ctx['cal'][t]),
                                regime=str(ctx['regime']['label'][t]), inval=float(c[t, j]) * 0.93,
                                level=float(c[t, j]), relvol=0.0, group=ctx['group'][j], beta=None, ly_do='ngẫu nhiên'))
            rt = [x['pnl'] for x in BT.run(ctx, sig, 'trades')['trades'] if not x['open_end']]
            if rt: ex.append(float(np.mean(rt)))
        ex = np.array(ex)
        out[s] = dict(n=len(T), expectancy_that=round(real, 5), ngau_nhien_tb=round(float(ex.mean()), 5),
                      ngau_nhien_p50=round(float(np.median(ex)), 5), ngau_nhien_p95=round(float(np.percentile(ex, 95)), 5),
                      p_value=round(float((ex >= real).mean()), 3), draws=len(ex))
    return out


def regime_variants(ctx):
    """Kiểm định 'điều kiện phụ thuộc regime': so giả thuyết vs biến thể nới lỏng ở DOWN."""
    from research.ee_v3.regime import UP, SIDE, DOWN
    V = {
        'goc': {},
        'TC_bat_o_DOWN': dict(tc_rv={UP: 1.0, SIDE: 1.3, DOWN: 1.3}),
        'CV_khong_xac_nhan_2_phien_o_DOWN': dict(cv_confirm2={UP: False, SIDE: False, DOWN: False},
                                                 cv_depth={UP: 0.15, SIDE: 0.15, DOWN: 0.15}),
        'PR_KL_thuong_o_DOWN': dict(pr_rv={UP: 1.0, SIDE: 1.0, DOWN: 1.0}),
    }
    out = {}
    for k, over in V.items():
        tr = BT.run(ctx, ST.scan(ctx, SETUPS, ST.hyp(over), t0=int(np.searchsorted(ctx['cal'], START))), 'trades')['trades']
        dn = [x for x in tr if x['regime'] == DOWN]
        out[k] = dict(DOWN={s: MX.stats([x for x in dn if x['setup'] == s]) for s in SETUPS},
                      toan_ky={s: MX.stats([x for x in tr if x['setup'] == s]) for s in SETUPS})
    return out


def exit_ablation(ctx, sig):
    """Cô lập từng cơ chế thoát (giữ nguyên tín hiệu vào): tắt MỘT cơ chế mỗi lần.
    Khi tắt V_REBOUND_EXIT, lệnh CV rơi về cửa ra xu hướng (MA20 2 phiên) + trần thời gian như PR/TC.
    'chi_PROD_like' = chỉ vô hiệu setup + MA20 2 phiên + trần thời gian (đối chứng không có 3 cơ chế mới)."""
    V = {'tat_ca_bat': {}, 'tat_MOMENTUM_FAILURE': dict(use_mf=False, use_mf_rsi=False),
         'tat_MF_RSI40': dict(use_mf_rsi=False), 'tat_DISTRIBUTION': dict(use_dist=False),
         'tat_V_REBOUND_EXIT': dict(use_vr=False),
         'chi_PROD_like': dict(use_mf=False, use_mf_rsi=False, use_dist=False, use_vr=False)}
    out = {}
    for k, over in V.items():
        tr = BT.run(ctx, sig, 'trades', X=dict(EX.XH, **over))['trades']
        out[k] = {s: dict(MX.stats([x for x in tr if x['setup'] == s]),
                          theo_nam={y: v.get('expectancy') for y, v in MX.by([dict(x, nam=x['entry'][:4]) for x in tr
                                                                               if x['setup'] == s], 'nam').items()})
                  for s in SETUPS}
    return out


def high_beta_down(trades):
    from research.ee_v3.regime import DOWN
    dn = [x for x in trades if x['regime'] == DOWN]
    o = {}
    for s in SETUPS:
        D = [x for x in dn if x['setup'] == s]
        o[s] = dict(chung_khoan=MX.stats([x for x in D if x['group'] == 'CHUNG_KHOAN']),
                    bat_dong_san=MX.stats([x for x in D if x['group'] == 'BDS']),
                    nhom_khac=MX.stats([x for x in D if x['group'] == 'KHAC']),
                    beta_cao_ge_1_2=MX.stats([x for x in D if (x['beta'] or 0) >= 1.2]),
                    beta_thap_lt_1_2=MX.stats([x for x in D if x['beta'] is not None and x['beta'] < 1.2]))
    return o


def preview(ctx, sig, trades_open):
    t = len(ctx['cal']) - 1
    return dict(che_do='PREVIEW — nghiên cứu, KHÔNG phải khuyến nghị, KHÔNG vào Watchlist PROD',
                phien=str(ctx['cal'][t]), thi_truong=str(ctx['regime']['label'][t]),
                tin_hieu_phien_cuoi=[s for s in sig if s['t'] == t],
                vi_the_nghien_cuu_dang_mo=trades_open)


GRID = {
    'PR': [dict(pr_dist_max=0.05), dict(pr_dist_max=0.10), dict(pr_rsi=45), dict(pr_rsi=55)],
    'CV': [dict(cv_depth={'UP': 0.20, 'SIDE': 0.20, 'DOWN': 0.20}), dict(cv_depth={'UP': 0.12, 'SIDE': 0.12, 'DOWN': 0.20}),
           dict(cv_rsi=25), dict(cv_rsi=35)],
    'TC': [dict(tc_rsi=45), dict(tc_rsi=55), dict(tc_hi250=0.80), dict(tc_hi250=0.90)],
}


def main(which='full'):
    t0 = time.time()
    rep = dict(meta=dict(git_sha=git_sha(), chay_luc=dt.datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                         hyp={k: (v if not isinstance(v, dict) else {str(a): b for a, b in v.items()}) for k, v in ST.HYP.items()},
                         exit=EX.XH, exec=BT.EXEC, che_do='PREVIEW'))
    before = prod_fingerprint() if which == 'full' else None
    ctx = CX.load()
    rep['meta']['data'] = dict(phien_dau=str(ctx['cal'][0]), phien_cuoi=str(ctx['cal'][-1]), so_ma=len(ctx['sym']),
                               so_phien=len(ctx['cal']))
    rep['regime_phan_bo'] = {k: int((ctx['regime']['label'] == k).sum()) for k in ('UP', 'SIDE', 'DOWN')}
    T0 = int(np.searchsorted(ctx['cal'], START))          # cùng mốc PROD; 2017–2018 chỉ để khởi động chỉ báo
    rep['meta']['giao_dich_tu'] = str(ctx['cal'][T0])
    sig = ST.scan(ctx, SETUPS, t0=T0)
    BT_tr = BT.run(ctx, sig, 'trades')
    rep['so_tin_hieu'] = {s: sum(1 for x in sig if x['setup'] == s) for s in SETUPS}
    rep['bo_qua_khi_khop'] = {}
    for x in BT_tr['skipped']:
        k = f"{x['setup']}: {x['bo_qua']}"; rep['bo_qua_khi_khop'][k] = rep['bo_qua_khi_khop'].get(k, 0) + 1
    rep['theo_setup'] = per_setup(BT_tr['trades'])
    PF = {}
    for s in SETUPS:
        r = BT.run(ctx, [x for x in sig if x['setup'] == s], 'portfolio')
        PF[s] = dict(equity=MX.equity(r['eq']), lenh=MX.stats(r['trades']))
    r = BT.run(ctx, sig, 'portfolio')
    PF['GOP_3_SETUP'] = dict(equity=MX.equity(r['eq']), lenh=MX.stats(r['trades']))
    rep['danh_muc'] = PF
    _dump('trades.json.gz', BT_tr['trades'])
    _dump('signals.json.gz', sig)
    years = [str(y) for y in range(2021, int(str(ctx['cal'][-1])[:4]) + 1)]
    if which == 'full':
        rep['walk_forward'] = walk_forward(ctx, ST.HYP, GRID, years)
        rep['baseline_ngau_nhien'] = random_baseline(ctx, BT_tr['trades'], draws=int(os.environ.get('EE_DRAWS', 100)))
        rep['regime_bien_the'] = regime_variants(ctx)
        rep['thoat_co_lap'] = exit_ablation(ctx, sig)
        rep['beta_cao_trong_downtrend'] = high_beta_down(BT_tr['trades'])
        V = before.pop('v_door_trades')
        import numpy as _np
        rep['baseline_cua_v_prod'] = dict(n=len(V), tb_pct=round(float(_np.mean([t['pnl_pct'] for t in V])), 3) if V else None,
                                          thang=round(float(_np.mean([t['pnl_pct'] > 0 for t in V])), 3) if V else None,
                                          ghi_chu='Cửa V PROD (R50) — vào sau khi đã hồi +20%; CV vào sớm ở phiên đảo chiều. Đơn vị pnl_pct (%).')
        after = prod_fingerprint(); after.pop('v_door_trades')
        rep['truoc_sau'] = dict(truoc=before, sau=after, giong_het=(before == after))
        vni = ctx['regime']['vni']
        i0 = T0
        rep['baseline_vnindex'] = dict(tu=str(ctx['cal'][i0]), toi=str(ctx['cal'][-1]),
                                       loi_nhuan=round(float(vni[-1] / vni[i0] - 1), 4))
    rep['preview'] = preview(ctx, sig, [x for x in BT_tr['trades'] if x['open_end']])
    rep['meta']['giay'] = round(time.time() - t0, 1)
    _dump('report.json', rep)
    _dump('preview_latest.json', rep['preview'])
    return rep


if __name__ == '__main__':
    r = main(sys.argv[1] if len(sys.argv) > 1 else 'full')
    print(json.dumps({k: r[k] for k in ('so_tin_hieu', 'regime_phan_bo')}, ensure_ascii=False))
    for s, v in r['theo_setup'].items():
        print(s, json.dumps(v['tong'], ensure_ascii=False))
    for s, v in r['danh_muc'].items():
        print('PF', s, json.dumps(v['equity'], ensure_ascii=False))
    if 'truoc_sau' in r:
        print('PROD truoc==sau:', r['truoc_sau']['giong_het'])
