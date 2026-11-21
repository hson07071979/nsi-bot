# -*- coding: utf-8 -*-
"""R56 (anh Son chot 21/11/2026): cong CFO xet TONG 5 QUY gan nhat, khong con TTM 4 quy.
Run: python3 tests/test_cfo_5q.py"""
import os, sys, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
T = []
def test(fn): T.append(fn); return fn

# CFO hop nhat VPI theo quy (ty dong) — ca goc cua R56
VPI = [(2025, 2, -1496), (2025, 3, 1453), (2025, 4, -24), (2026, 1, -1095), (2026, 2, -257), (2026, 3, -182)]

def _rows(seq):
    out = []
    for k, (y, q, c) in enumerate(seq):
        out.append(dict(y=y, q=q, cfo=c * 1e9, avail=dt.date(2025, 1, 1) + dt.timedelta(days=90 * k),
                        rev=1e12, npat=1e11, ebit=1e11, intexp=1e9))
    return out


@test
def test_timeline_cfo_5q():
    import engine as EN
    tl = EN.funda_timeline(_rows(VPI))
    m = tl[4][1]                                   # sau Q2/2026: cua so Q2/25..Q2/26
    assert round(m['cfo_ttm'] / 1e9) == 77, m['cfo_ttm']
    assert round(m['cfo_5q'] / 1e9) == -1419, m['cfo_5q']
    assert m['cfo_neg_5q'] == 4
    assert tl[2][1]['cfo_5q'] is None              # moi 3 quy -> chua du 4/5 quy


@test
def test_gate_blocks_vpi_case():
    import engine as EN
    f = dict(cfo_ttm=77e9, cfo_5q=-1419e9, icr=10.0, de=0.5)
    assert EN.CFG['cfo_quy'] == 5
    assert EN.risk_gate('VPI', f)[:2] == (True, 'CFO < 0')
    old = EN.CFG['cfo_quy']
    try:
        EN.CFG['cfo_quy'] = 4                      # cach cu (TTM) -> qua cong
        assert EN.risk_gate('VPI', f)[0] is False
    finally:
        EN.CFG['cfo_quy'] = old


@test
def test_gate_opens_when_5q_positive_and_fallback():
    import engine as EN
    assert EN.risk_gate('ABC', dict(cfo_ttm=-5e9, cfo_5q=3e9, icr=10.0, de=0.5))[0] is False
    # thieu so 5 quy -> lui ve TTM 4 quy
    assert EN.risk_gate('ABC', dict(cfo_ttm=-5e9, cfo_5q=None, icr=10.0, de=0.5))[0] is True
    # CK / bao hiem van mien
    s = next(iter(EN.BROKERS)) if EN.BROKERS else None
    if s: assert EN.risk_gate(s, dict(cfo_ttm=-5e9, cfo_5q=-5e9, icr=10.0, de=0.5))[0] is False


@test
def test_prod_and_reset():
    import engine as EN, engine2 as E, produce2 as P
    assert P.PROD['cfo_quy'] == 5 and E.CFG['cfo_quy'] == 5
    assert P.PRESETS['cfo_4quy'][1] == dict(cfo_quy=4)
    EN.CFG['cfo_quy'] = 4; E.reset_research_state()
    assert EN.CFG['cfo_quy'] == 5, 'reset_research_state khong dua cfo_quy ve 5'


@test
def test_backtest_vpi_not_bought():
    if not (os.path.exists('data/fa.npz') and os.path.exists('data/funda_raw2.json')):
        print('  SKIP (khong co du lieu)'); return
    import engine2 as E, produce2 as P
    r = E.run(dict(P.PROD), log=False)
    bad = [t for t in r['trades'] if t['sym'] == 'VPI' and t['entry'] == '2026-10-23']
    if str(r['cal'][-1]) >= '2026-10-23':
        assert 'VPI' not in r['pos'] and not bad, 'VPI 23/10/2026 van duoc mua voi cong 5 quy'


if __name__ == '__main__':
    bad = 0
    for fn in T:
        try: fn(); print('PASS', fn.__name__)
        except Exception as e: bad += 1; print('FAIL', fn.__name__, repr(e))
    print(f'{len(T) - bad}/{len(T)} passed'); sys.exit(1 if bad else 0)
