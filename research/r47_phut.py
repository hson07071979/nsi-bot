# -*- coding: utf-8 -*-
"""R47 — tai nen 1 phut (Vietcap OHLCChart/gap-chart, khong can khoa) va rut gon thanh trang thai
trong phien 14:00-14:30 cho tung ma, tung phien.

Ra: data/phut_1430.json = {sym: {date: [[hhmm, close, hi_luyke, lo_luyke, open_phien, kl_luyke, gt_luyke], ...]}}
  moi dong la trang thai TINH TOI HET phut do (luy ke tu dau phien), phut 14:00..14:30 (31 dong).
Chay: python3 research/r47_phut.py SYMS_JSON
"""
import os, sys, json, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import requests

URL = 'https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart'
H = {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0',
     'Referer': 'https://trading.vietcap.com.vn/', 'Origin': 'https://trading.vietcap.com.vn'}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'phut_1430.json')
TZ = dt.timezone(dt.timedelta(hours=7))
TU = '2024-12-20'


def tai(sym):
    for a in range(4):
        try:
            r = requests.post(URL, json=dict(timeFrame='ONE_MINUTE', symbols=[sym], to=int(time.time()),
                                             countBack=130000), headers=H, timeout=120)
            if r.status_code == 200:
                x = r.json()
                return x[0] if x else None
            time.sleep(2 * (a + 1))
        except Exception:
            time.sleep(2 * (a + 1))
    return None


def rut_gon(r):
    t, o, h, l, c, v = r['t'], r['o'], r['h'], r['l'], r['c'], r['v']
    acv = r.get('accumulatedValue') or []
    by = {}
    for k in range(len(t)):
        ts = dt.datetime.fromtimestamp(int(t[k]), TZ)
        dd = ts.date().isoformat()
        if dd < TU:
            continue
        by.setdefault(dd, []).append((ts.hour * 100 + ts.minute, float(o[k]), float(h[k]), float(l[k]), float(c[k]),
                                      float(v[k]), (float(acv[k]) if k < len(acv) and acv[k] is not None else None)))
    out = {}
    for dd, rows in by.items():
        rows.sort()
        op = rows[0][1]; hi = -1e18; lo = 1e18; kl = 0.0; gt = 0.0; ok_gt = True
        st = []
        for hm, o_, h_, l_, c_, v_, a_ in rows:
            if hm > 1430:
                break
            hi = max(hi, h_); lo = min(lo, l_); kl += v_
            gt += v_ * c_            # uoc GTGD = sum(KL phut x gia dong phut) — don vi gia Vietcap (nghin dong?)
            if hm >= 1400:
                st.append([hm, c_, hi, lo, op, kl, gt])
        if st:
            out[dd] = st
    return out


def main():
    syms = json.load(open(sys.argv[1]))
    res, bad = {}, []

    def job(s):
        r = tai(s)
        return s, (rut_gon(r) if r and r.get('t') else None)
    with ThreadPoolExecutor(4) as ex:
        for n, (s, v) in enumerate(ex.map(job, syms), 1):
            if v:
                res[s] = v
            else:
                bad.append(s)
            if n % 20 == 0:
                print(n, '/', len(syms), 'loi', len(bad), flush=True)
    json.dump(res, open(OUT, 'w'))
    print('xong', len(res), 'ma, loi', bad, 'MB', round(os.path.getsize(OUT) / 1e6, 1))


if __name__ == '__main__':
    main()
