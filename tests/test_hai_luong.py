# -*- coding: utf-8 -*-
"""HAI LUONG BCTC (anh Son chot 07/11/2026):
  bot     — quy moi dung tu het quy + 45 ngay; tu 10/11/2026 het quy + 10 ngay (prep.SAN_MOI)
  co_ban  — Loc port + Ho so DN: dung tu phien sau ngay cong bo lan dau, van cho du 3 phan."""
import os, sys, json, tempfile, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tests'))
import prep
from test_mua_bao_cao import _quy, _ma, LICH

D = dt.date


def _parse(raw, luong, ngay=None):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(raw, f); p = f.name
    cu = (prep.NGAY_FILE, prep.NGAY_DA_NGUON)
    pn = None
    try:
        if ngay is not None:
            with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as g:
                json.dump(ngay, g); pn = g.name
            prep.NGAY_FILE = pn
        else:
            prep.NGAY_FILE = p + '.khong-co'
        prep._ngay_cache.clear()
        return prep.parse_funda(p, luong=luong)
    finally:
        prep.NGAY_FILE, prep.NGAY_DA_NGUON = cu; prep._ngay_cache.clear(); os.remove(p)
        if pn: os.remove(pn)


RAW = {'X': _ma(*[_quy(*q) for q in LICH], _quy(2026, 3, '2026-10-24'))}


def test_bot_giu_san_45_ngay():
    m = _parse(RAW, 'bot')['X'][-1]
    assert (m['y'], m['q']) == (2026, 3) and m['avail'] == D(2026, 11, 14), m['avail']


def test_co_ban_dung_phien_sau_cong_bo():
    m = _parse(RAW, 'co_ban')['X'][-1]
    assert m['avail'] == D(2026, 10, 25), m['avail']


def test_co_ban_da_nguon():
    ngay = {'X': {'vs': {'2026Q3': '2026-10-20T21:00'}, 'cf': {'2026Q3': '2026-10-21T08:00'}}}
    b = _parse(RAW, 'bot', ngay)['X'][-1]; c = _parse(RAW, 'co_ban', ngay)['X'][-1]
    # san 10 ngay ap tu dau (anh Son 09/11/2026): Q3/26 cong bo som nhat 21/10 -> dung tu 22/10
    assert b['avail'] == D(2026, 10, 22), b['avail']
    assert D(2026, 10, 21) <= c['avail'] <= D(2026, 10, 22), c['avail']


def test_co_ban_van_cho_du_phan():
    raw = {'X': _ma(*[_quy(*q) for q in LICH], _quy(2026, 3, '2026-10-24', ratio=False))}
    m = _parse(raw, 'co_ban')['X'][-1]
    assert m['thieu_phan'] == ['ratio'] and m['avail'] == D(2026, 11, 8), (m.get('thieu_phan'), m['avail'])


def test_co_ban_khong_nhin_truoc():
    raw = {'X': _ma(*[_quy(*q) for q in LICH], _quy(2026, 3, '2026-09-15'))}   # ngay vo ly truoc het quy
    m = _parse(raw, 'co_ban')['X'][-1]
    assert m['avail'] == D(2026, 11, 14), m['avail']


def test_quy_cu_bot_va_co_ban_cung_du_lieu():
    a = {(r['y'], r['q']): r for r in _parse(RAW, 'bot')['X']}
    c = {(r['y'], r['q']): r for r in _parse(RAW, 'co_ban')['X']}
    assert a.keys() == c.keys()
    for k in a:
        assert c[k]['avail'] <= a[k]['avail']
        assert {x: v for x, v in a[k].items() if x != 'avail'} == {x: v for x, v in c[k].items() if x != 'avail'}


def test_mac_dinh_la_bot():
    import inspect
    assert inspect.signature(prep.parse_funda).parameters['luong'].default == 'bot'
    assert prep.SAN_NGAY == 45


if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('test_'): f(); print('OK', k); n += 1
    print(f'{n}/{n} passed')
