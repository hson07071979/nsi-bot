# -*- coding: utf-8 -*-
"""R58 (10/12/2026) — "Chuông 14:28 trễ quá, kéo lên 14:10–14:15" (anh Sơn, sau ca CMG cửa V 10/12).
Luật chốt lệnh dò (R48, PROD 05/11): xếp ứng viên bằng trạng thái LŨY KẾ nến 1 phút TRƯỚC 14:25; chuông mua dò
và chuông cửa V chỉ kêu từ giờ chốt. Hỏi: dời giờ chốt lên 14:10 / 14:15 thì bộ máy (và vì thế chuông) đổi ra sao?
  PROD  : chot 14:25 (data/phut_chot.json), dp_frac 0,903
  C1415 : trạng thái trước 14:15 (data/phut_1415.json), dp_frac 0,86 (đường KL lũy kế VOL_CURVE)
  C1410 : trạng thái trước 14:10 (data/phut_1410.json), dp_frac 0,837
Cùng tập (mã, phiên) với file 14:25 (phiên có giá cao nhất >= tham chiếu + 4%). Nến phút chỉ có từ 12/2024
-> khác biệt nằm ở 2025-2026. Cửa V mua ở giá đóng cửa trong bộ máy nên giờ chốt KHÔNG đổi backtest cửa V
(chỉ đổi giờ chuông). Bài ép: trượt giá 0,2%.
Chạy: python research/r58_chot_som.py [--chuan-bi]  -> evidence/r58_chot_som.json"""
import sys, json, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E, produce2 as P

TU = '2025-01-01'
MOC = {1415: ('data/phut_1415.json', 0.86), 1410: ('data/phut_1410.json', 0.837)}


def doan(eq, tu):
    k = next((n for n, e in enumerate(eq) if e[0] >= tu), None)
    if k is None or k == 0: return None
    return round((eq[-1][1] / eq[k - 1][1] - 1) * 100, 2)


def dd_tu(eq, tu):
    v = np.array([float(e[1]) for e in eq if e[0] >= tu])
    return round(float((1 - v / np.maximum.accumulate(v)).max()) * 100, 2) if len(v) else None


def pf(tr):
    w = sum(t['pnl_vnd'] for t in tr if t['pnl_vnd'] > 0); l = -sum(t['pnl_vnd'] for t in tr if t['pnl_vnd'] < 0)
    return round(w / l, 2) if l > 0 else None


def chay(ten, file, frac, cfg=None):
    E._PHUT_F = file; E._CACHE.pop('_phut', None)
    C = dict(P.PROD, dp_frac=frac, **(cfg or {}))
    r = E.run(C, log=True); m = E.metrics(r)
    sig = {(s['sym'], s['date']): s for s in r['signals']}
    tr = [t for t in r['trades'] if t['entry'] >= TU]
    mode = lambda t: (sig.get((t['sym'], t['entry'])) or {}).get('mode')
    x = dict(ten=ten, ca_ky=round(m['total_return'] * 100, 1), dd=round(m['maxdd'] * 100, 2), pf=m['pf'], n=m['trades'],
             tu_2025=doan(r['eq'], TU), dd_2025=dd_tu(r['eq'], TU), pf_2025=pf(tr), n_2025=len(tr),
             win_2025=round(100 * np.mean([t['pnl_pct'] > 0 for t in tr]), 1) if tr else None,
             sau_6t=doan(r['eq'], '2026-06-10'),
             n_chot=sum(1 for t in tr if mode(t) == 'chot'), n_dp=sum(1 for t in tr if mode(t) == 'du_phong'),
             tr_chot=round(sum(t['pnl_vnd'] for t in tr if mode(t) == 'chot') / 1e6, 1))
    x['_keys'] = {(t['sym'], t['entry']): dict(lai=round(t['pnl_pct'], 2), tr=round(t['pnl_vnd'] / 1e6, 1), mode=mode(t),
                                               gia=t.get('entry_raw'), ban=t['exit']) for t in tr}
    print(f"{ten:26s} cả kỳ {x['ca_ky']:8.1f}% DD {x['dd']:5.2f} PF {x['pf']} n {x['n']:3d} | từ 2025 {x['tu_2025']}% "
          f"DD {x['dd_2025']} PF {x['pf_2025']} n {x['n_2025']} thắng {x['win_2025']}% | 6T {x['sau_6t']}% | "
          f"chốt {x['n_chot']} ({x['tr_chot']} tr) · dự phòng {x['n_dp']}", flush=True)
    return x


def chuan_bi():
    """Gộp nến phút 14:25 (repo + bản public) rồi dựng trạng thái trước 14:10 / 14:15 cho đúng tập (mã, phiên)."""
    import requests, datetime as dt
    from concurrent.futures import ThreadPoolExecutor
    import signal_spec as SP, phut_chot as PCm
    Pm = json.load(open('data/phut_chot.json')) if os.path.exists('data/phut_chot.json') else {}
    try:
        r = requests.get('https://raw.githubusercontent.com/hson07071979/nguyensoninvest/main/phut_chot.json', timeout=60)
        if r.status_code == 200:
            for s_, by in r.json().items(): Pm.setdefault(s_, {}).update(by)
    except Exception as e:
        print('không lấy được bản public:', e, flush=True)
    json.dump(Pm, open('data/phut_chot.json', 'w'), separators=(',', ':'), sort_keys=True)
    print('phut 14:25: %d mã, %d (mã, phiên)' % (len(Pm), sum(len(v) for v in Pm.values())), flush=True)
    d, I, *_ = E.load()
    cal = {str(x): k for k, x in enumerate(d['cal'])}; sj = {str(x): k for k, x in enumerate(d['sym'])}
    tz = dt.timezone(dt.timedelta(hours=SP.CHOT_TZ_GIO))

    def job(sym):
        if sym not in sj: return sym, {}
        m1 = PCm._goi(sym, 'ONE_MINUTE', 130000); dd = PCm._goi(sym, 'ONE_DAY', 800)
        if not m1 or not dd or not m1.get('t') or not dd.get('t'): return sym, None
        vc = {dt.datetime.fromtimestamp(int(t), tz).date().isoformat(): float(c) for t, c in zip(dd['t'], dd['c'])}
        out = {hm: {} for hm in MOC}
        # vector hoa (cung dinh nghia signal_spec.trang_thai_phut): gio VN = epoch + 7h
        T = np.asarray(m1['t'], dtype=np.int64) + SP.CHOT_TZ_GIO * 3600
        ngay = (T // 86400).astype(np.int64); hmv = ((T % 86400) // 3600) * 100 + ((T % 3600) // 60)
        Hh = np.asarray(m1['h'], float); Ll = np.asarray(m1['l'], float); Cc = np.asarray(m1['c'], float)
        Vv = np.nan_to_num(np.asarray([x or 0.0 for x in m1['v']], float))
        e0 = dt.date(1970, 1, 1)
        for ng in Pm[sym]:
            i = cal.get(ng); j = sj[sym]
            if i is None or not vc.get(ng): continue
            pc = float(d['PriceClose'][i, j])
            if not (pc > 0): continue
            k = pc / vc[ng]; k = 1.0 if abs(k - 1.0) < 1e-6 else k
            dn = (dt.date.fromisoformat(ng) - e0).days
            for hm in MOC:
                m = (ngay == dn) & (hmv < hm)
                if not m.any(): continue
                idx = np.where(m)[0]; last = idx[np.argmax(hmv[idx])]
                px = Cc[last] * k
                if not (px > 0): continue
                kl = float(Vv[idx].sum()); gt = float((Vv[idx] * Cc[idx] * k).sum())
                out[hm][ng] = [int(hmv[last]), round(px, 2), round(float(Hh[idx].max() * k), 2),
                               round(float(Ll[idx].min() * k), 2), round(kl), round(gt)]
        return sym, out
    Q = {hm: {} for hm in MOC}; loi = 0
    with ThreadPoolExecutor(6) as ex:
        for s_, v in ex.map(job, sorted(Pm)):
            if v is None: loi += 1; continue
            for hm in MOC:
                if v.get(hm): Q[hm][s_] = v[hm]
    for hm, (f, _) in MOC.items():
        json.dump(Q[hm], open(f, 'w'), separators=(',', ':'), sort_keys=True)
        sai = sum(1 for s_, by in Q[hm].items() for ng, st in by.items()
                  if ng in Pm.get(s_, {}) and st[4] > Pm[s_][ng][4] + 1)
        print('phut %d: %d mã, %d (mã, phiên), lỗi tải %d mã, KL > KL 14:25: %d' %
              (hm, len(Q[hm]), sum(len(v) for v in Q[hm].values()), loi, sai), flush=True)


if __name__ == '__main__':
    if '--chuan-bi' in sys.argv:
        chuan_bi(); sys.exit(0)
    R = [chay('PROD · chốt 14:25', 'data/phut_chot.json', 0.903),
         chay('chốt 14:15', *MOC[1415]),
         chay('chốt 14:10', *MOC[1410]),
         chay('PROD · trượt 0,2%', 'data/phut_chot.json', 0.903, dict(slip=0.002)),
         chay('chốt 14:15 · trượt 0,2%', *MOC[1415], dict(slip=0.002)),
         chay('chốt 14:10 · trượt 0,2%', *MOC[1410], dict(slip=0.002))]
    base = R[0]['_keys']
    for x in R[1:3]:
        k = x['_keys']
        x['mat'] = sorted([[s, e, v['lai'], v['tr']] for (s, e), v in base.items() if (s, e) not in k], key=lambda z: z[1])
        x['moi'] = sorted([[s, e, v['lai'], v['tr'], v['mode']] for (s, e), v in k.items() if (s, e) not in base], key=lambda z: z[1])
        x['doi_gia'] = sorted([[s, e, base[(s, e)]['lai'], v['lai']] for (s, e), v in k.items()
                               if (s, e) in base and abs(v['lai'] - base[(s, e)]['lai']) > 0.05], key=lambda z: z[1])
        print(f"\n{x['ten']}: mất {len(x['mat'])} lệnh PROD, thêm {len(x['moi'])} lệnh, đổi giá {len(x['doi_gia'])} lệnh")
        for z in x['mat']: print('   mất ', z)
        for z in x['moi']: print('   thêm', z)
        for z in x['doi_gia']: print('   giá ', z)
    for x in R: x.pop('_keys', None)
    os.makedirs('evidence', exist_ok=True)
    json.dump(R, open('evidence/r58_chot_som.json', 'w'), ensure_ascii=False, indent=1, default=str)
