# -*- coding: utf-8 -*-
"""R46 (05/11/2026) — PHA HOA trong thu tu uu tien score_volr (R38).

Phien 04/11/2026: HAH (diem 59,1 · Vol 2,10x) va TCH (diem 55 · Vol 3,09x) cung du DK1-8 luc dong cua.
Voi 2 ung vien: hang(diem)+hang(Vol) = 1+0 = 0+1 -> HOA -> PROD xep theo MA (chu cai) -> HAH.
Bo may mua do HAH (truot DK9), luat toi da 1 lenh do -> TCH (dat DK9) khong duoc mua.

Bien the: chi doi cach PHA HOA (khoa thu hai), moi thu khac giu PROD (R45 von hoa t-1 da ap).
  ma (PROD)  | vol cao hon | diem cao hon | bien do cao hon | GTGD phien cao hon
Khong dung DK9 (oi) — luc mua do ATC chua co so.
Ghi: evidence/r46_pha_hoa.json
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import engine2 as E
import research.common as R

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'evidence', 'r46_pha_hoa.json')
_goc = E.rank_rows
DEM = {}


def _make(tb):
    def rr(rows, mode='score', held_sectors=()):
        if mode != 'score_volr' or not rows:
            return _goc(rows, mode, held_sectors)
        sc = E._pr([r['sc'] for r in rows]); vr = E._pr([r['volr'] for r in rows])
        tot = [sc[k] + vr[k] for k in range(len(rows))]
        if len(rows) > 1:
            best = max(tot)
            if sum(1 for t in tot if abs(t - best) < 1e-9) > 1:
                DEM[tb] = DEM.get(tb, 0) + 1
        if tb == 'ma':
            k2 = lambda k: 0
        elif tb == 'vol':
            k2 = lambda k: -rows[k]['volr']
        elif tb == 'diem':
            k2 = lambda k: -rows[k]['sc']
        elif tb == 'pct':
            k2 = lambda k: -rows[k]['pct']
        elif tb == 'gtgd':
            k2 = lambda k: -rows[k].get('tv', rows[k].get('liq', 0.0))
        idx = sorted(range(len(rows)), key=lambda k: (-round(tot[k], 9), k2(k), rows[k]['sym']))
        rows[:] = [rows[k] for k in idx]
        return rows
    return rr


def main():
    E.load()
    out, keep = [], {}
    names = [('ma', 'PROD: hoa -> theo ma (chu cai)'), ('vol', 'hoa -> Vol/TB20 cao hon'),
             ('diem', 'hoa -> diem cao hon'), ('pct', 'hoa -> bien do cao hon'), ('gtgd', 'hoa -> GTGD/thanh khoan cao hon')]
    try:
        for tb, name in names:
            E.rank_rows = _make(tb)
            s, r = R.run({}, name, keep=True)
            s['so_phien_hoa'] = DEM.get(tb, 0)
            out.append(s); keep[tb] = r
            print(R.line(s), '| phien hoa', DEM.get(tb, 0), flush=True)
    finally:
        E.rank_rows = _goc
    base = {(t['sym'], t['entry']) for t in keep['ma']['trades']}
    diff = {}
    for tb, name in names[1:]:
        k = {(t['sym'], t['entry']) for t in keep[tb]['trades']}
        diff[name] = dict(them=sorted(k - base), mat=sorted(base - k))
        print(name, '| them', len(k - base), sorted(k - base)[-6:], '| mat', len(base - k), sorted(base - k)[-6:])
    json.dump(dict(meta=R.meta(dict(run='R46 pha hoa uu tien')), rows=out, diff=diff),
              open(OUT, 'w'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
