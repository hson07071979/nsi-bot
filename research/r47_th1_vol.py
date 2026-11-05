# -*- coding: utf-8 -*-
"""R47 TH1 (05/11/2026, anh Son): thu tu uu tien — Vol/TB20 cao hon duoc truoc; neu Vol chenh nhau
<= NGUONG (mac dinh 0,5x) thi xet diem CANSLIM.

Cach xep (tham lam): trong cac ma con lai, lay Vol cao nhat V; nhom 'sat nhau' = ma co Vol >= V - nguong;
trong nhom chon diem cao nhat (hoa -> Vol cao hon -> ma). Lap lai. Chi doi thu tu, moi thu khac = PROD.
Ghi: evidence/r47_th1_vol.json
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import engine2 as E
import research.common as R

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'evidence', 'r47_th1_vol.json')
_goc = E.rank_rows


def xep_vol_diem(rows, nguong):
    con = list(rows); out = []
    while con:
        V = max(r['volr'] for r in con)
        nhom = [r for r in con if r['volr'] >= V - nguong - 1e-9]
        b = sorted(nhom, key=lambda r: (-r['sc'], -r['volr'], r['sym']))[0]
        out.append(b); con.remove(b)
    return out


def make(nguong):
    def rr(rows, mode='score', held_sectors=()):
        if not rows or mode != 'score_volr':
            return _goc(rows, mode, held_sectors)
        rows[:] = xep_vol_diem(rows, nguong)
        return rows
    return rr


def run_all(tu=None):
    E.load()
    out, keep = [], {}
    bt = [('PROD (diem+Vol, hoa->ma)', None), ('TH1 Vol truoc, chenh<=0,3x xet diem', 0.3),
          ('TH1 Vol truoc, chenh<=0,5x xet diem', 0.5), ('TH1 Vol truoc, chenh<=0,7x xet diem', 0.7),
          ('TH1 chi Vol (nguong 0)', 0.0)]
    try:
        for name, ng in bt:
            E.rank_rows = _goc if ng is None else make(ng)
            s, r = R.run({}, name, keep=True)
            out.append(s); keep[name] = r
            print(R.line(s), flush=True)
    finally:
        E.rank_rows = _goc
    return bt, out, keep


def main():
    bt, out, keep = run_all()
    b0 = {(t['sym'], t['entry']) for t in keep[bt[0][0]]['trades']}
    for name, _ in bt[1:]:
        k = {(t['sym'], t['entry']) for t in keep[name]['trades']}
        print(name, '| them', len(k - b0), '| mat', len(b0 - k))
    for name, _ in bt:
        print(name, '04/11:', [(s['sym'], s.get('uu_tien')) for s in keep[name]['signals'] if str(s.get('date')) == '2026-11-04'])
    json.dump(dict(meta=R.meta(dict(run='R47 TH1 Vol truoc')), rows=out), open(OUT, 'w'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
