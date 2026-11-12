# -*- coding: utf-8 -*-
"""H1 — CAU TRUC XU HUONG O CUA CHINH (R53, PROD tu 12/11/2026).
Khoa lai: (1) mot dinh nghia engine2.xu_huong, khong nhin truoc; (2) bo may chi mua cua chinh khi phien truoc dat,
cua V khong bi ap; (3) dac ta live / chot 14:25 / tra cuu / watchlist dung CUNG mang; (4) tat H1 = PROD cu y het;
(5) trang /he-thong co dong dieu kien. Phan can du lieu tu bo qua khi khong co data/fa.npz (CI)."""
import os, sys, warnings
warnings.filterwarnings('ignore')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import numpy as np
HAVE = os.path.exists(os.path.join(ROOT, 'data', 'fa.npz'))
from produce2 import PROD
import signal_spec as SP


def test_prod_bat_h1_dung_cau_hinh():
    assert PROD.get('h1_trend') is True
    assert PROD['h1_ma'] == 50 and PROD['h1_win'] == 20 and PROD['h1_mode'] == 'or'
    src = open(os.path.join(ROOT, 'produce2.py'), encoding='utf-8').read()
    assert "'h1_trend', 'h1_ma', 'h1_win', 'h1_mode'" in src          # xuat sang thresholds.json -> live
    assert "'khong_h1'" in src
    import engine2 as E
    assert 'h1_trend' not in E.CFG                                       # nut mac dinh tat nam ngoai CFG


def _synth(n=120, k=3, seed=1):
    rng = np.random.default_rng(seed)
    C = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, (n, k)), axis=0)).astype(np.float32)
    C[:, 0] = np.linspace(80, 40, n)                      # giam deu: duoi MA50, day thap dan
    C[:, 1] = np.linspace(40, 80, n)                      # tang deu: tren MA50, day cao dan
    d = dict(AdjClose=C, AdjLow=(C * 0.99).astype(np.float32))
    from fa_ind import sma
    I = dict(ma50=sma(C, 50))
    return d, I


def test_xu_huong_dinh_nghia_va_khong_nhin_truoc():
    import engine2 as E
    d, I = _synth()
    x = E.xu_huong(d, I, PROD)
    assert not x[100, 0] and x[100, 1]
    assert not x[:39, 1].any() and x[39, 1]                # chua du 2 cua so day 20 phien -> False (NaN khong qua)
    for t in (60, 90, 119):
        dt_ = {k: v[:t + 1] for k, v in d.items()}
        It = {k: v[:t + 1] for k, v in I.items()}
        xt = E.xu_huong(dt_, It, PROD)
        assert (xt[t] == x[t]).all(), t
    a = E.xu_huong(d, I, dict(PROD, h1_mode='and')); o = E.xu_huong(d, I, PROD)
    assert (a <= o).all()


def test_signal_spec_dieu_kien_trend():
    assert SP.SPEC_VERSION == 4
    on = dict(PROD); off = dict(PROD, h1_trend=False)
    assert 'trend' in SP.required_conditions(on) and 'trend' not in SP.required_conditions(off)
    assert 'MA50' in SP.labels(on)['trend']
    base = dict(thr=0.056, in_topn_prev=True, vol_s19=19e6, vol_c19=19, tv_s19=19 * 30e9, tv_c19=19,
                rng_s19=19 * 0.03, rng_c19=19, mc_last=5e12, nbars_prev=400, base=0.1, blocked=False,
                npat_yoy=0.5, funda=True, pts_static=dict(C1=15, C2=15, C3=5, A1=10, A2=10), hi52_249=11000,
                rs_prev=80, mom_prev=0.8)
    cfg = dict(on, vol_floor=2.0, gtgd_min=15e9, volat_min=0.015, min_mktcap=1000e9, min_history=250,
               base_range=0.24, score_floor=45, use_cond8=True)
    st = [1425, 10650, 10700, 10050, 5e6, 60e9]
    ok = SP.chot_du(dict(base, xu_huong=True), st, 10000, cfg)
    assert 'trend' not in ok['missing'], ok
    assert 'trend' in SP.chot_du(dict(base, xu_huong=False), st, 10000, cfg)['missing']
    assert 'trend' in SP.chot_du(dict(base), st, 10000, cfg)['missing']           # dac ta cu thieu truong -> khong chot
    assert 'trend' not in SP.chot_du(dict(base, xu_huong=False), st, 10000, dict(cfg, h1_trend=False))['missing']


def test_trang_he_thong_co_dong_dieu_kien():
    js = open(os.path.join(ROOT, 'site', 'part6.js'), encoding='utf-8').read()
    assert "cpBat('h1_trend',false)" in js and 'Xu hướng phiên trước' in js


def test_missed_co_nhom_trend():
    import missed as M
    assert 'trend' in M.GROUP_VI


# ------------------------------------------------------------------ can du lieu
def test_bo_may_khong_mua_cua_chinh_khi_xu_huong_truot():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    import engine2 as E
    r = E.run(PROD, log=True)
    d, I = r['d'], r['I']; XH = E.xu_huong(d, I, PROD)
    cal = [str(x) for x in d['cal']]; ci = {c: i for i, c in enumerate(cal)}; sj = {str(s): j for j, s in enumerate(d['sym'])}
    vk = {(t['sym'], t['entry']) for t in r['trades'] if t.get('door') == 'V'}
    bad = [(t['sym'], t['entry']) for t in r['trades'] if t.get('door') != 'V' and not t.get('hard')
           and (t['sym'], t['entry']) not in vk and not XH[ci[t['entry']] - 1, sj[t['sym']]]]
    assert not bad, bad[:5]
    assert r['blocked'].get('xu_huong', 0) > 50
    # cua V KHONG bi ap: phai co it nhat mot lenh V ma phien truoc khong dat xu huong
    vbad = [k for k in vk if not XH[ci[k[1]] - 1, sj[k[0]]]]
    assert len(vk) >= 20 and len(vbad) >= 1, (len(vk), len(vbad))


def test_tat_h1_bang_prod_cu():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    import engine2 as E
    P0 = {k: v for k, v in PROD.items() if not k.startswith('h1_')}
    a = E.run(dict(PROD, h1_trend=False), log=False); b = E.run(P0, log=False)
    ka = [(t['sym'], t['entry'], t['exit'], t['pnl_vnd']) for t in a['trades']]
    kb = [(t['sym'], t['entry'], t['exit'], t['pnl_vnd']) for t in b['trades']]
    assert ka == kb


def test_dac_ta_live_tra_cuu_watchlist_dung_cung_mang():
    if not HAVE:
        print('   SKIP khong co du lieu'); return
    import engine2 as E
    from spec_export import export
    from lookup import build as LK
    from vn300 import build_topn
    import screener as SC
    d, I, tls, sect = E.load(); C = dict(E.CFG); C.update(PROD)
    i = len(d['cal']) - 1; XH = E.xu_huong(d, I, C); sj = {str(s): j for j, s in enumerate(d['sym'])}
    spec, U = export(d, I, tls, sect, C, i)
    assert spec and all(sp['xu_huong'] == bool(XH[i, sj[s]]) for s, sp in spec.items())
    lk = LK(d, I, tls, sect, C, build_topn(I, C['top_n']))
    cho = [s for s, v in lk.items() if v['state'] == 'cho']
    assert all(XH[i, sj[s]] for s in cho), [s for s in cho if not XH[i, sj[s]]]
    wl = [r['sym'] for r in SC.screen()['watchlist']]
    assert all(XH[i, sj[s]] for s in wl)
    assert set(wl) <= set(cho) | {s for s, v in lk.items() if v.get('label') == 'ĐANG CẦM'}


if __name__ == '__main__':
    fs = [(k, v) for k, v in list(globals().items()) if k.startswith('test_') and callable(v)]
    bad = 0
    for k, f in fs:
        try:
            f(); print('PASS', k)
        except Exception as e:
            bad += 1; print('FAIL', k, repr(e)[:300])
    print(f'{len(fs) - bad}/{len(fs)} passed')
    sys.exit(1 if bad else 0)
