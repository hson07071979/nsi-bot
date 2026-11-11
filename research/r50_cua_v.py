# -*- coding: utf-8 -*-
"""R50 (11/11/2026) — CUA V: ma pha nen roi giat nguoc chu V (~20% / 2 tuan), giu ~8 tuan.
Cua vao THU HAI them vao PROD (cua chinh khong doi mot chu). Moi bien the = PROD + dict(v_door=True, ...).
Chay: python research/r50_cua_v.py [vong]   (vong: 1 = dinh nghia, 2 = thoat, 3 = co + loc, mc = Monte Carlo)
Ket qua: evidence/r50_cua_v_<vong>.json"""
import sys, json, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E, produce2 as P

def nam(eq):
    o = {}; p = None; d = {}
    for dd, nv, _, _ in eq: d.setdefault(dd[:4], []).append(float(nv))
    for y in sorted(d):
        s = p if p is not None else d[y][0]; o[y] = round((d[y][-1] / s - 1) * 100, 1); p = d[y][-1]
    return o

CU = {k: v for k, v in P.PROD.items() if not k.startswith('v_')}      # PROD truoc khi co cua V

def do(cfg):
    r = E.run(dict(CU, **cfg), log=False); m = E.metrics(r)
    v = [t for t in r['trades'] if t.get('door') == 'V']
    eq = r['eq']; half = next(k for k, e in enumerate(eq) if e[0] >= '2023-01-01')
    h1 = eq[half - 1][1] / eq[0][1] - 1; h2 = eq[-1][1] / eq[half - 1][1] - 1
    return dict(ret=round(m['total_return'] * 100, 1), dd=round(m['maxdd'] * 100, 2), pf=m['pf'], sharpe=m['sharpe'],
                n=m['trades'], h1=round(h1 * 100, 1), h2=round(h2 * 100, 1), nam=nam(eq),
                v_n=len(v), v_win=round(100 * np.mean([t['pnl_pct'] > 0 for t in v]), 1) if v else None,
                v_tb=round(float(np.mean([t['pnl_pct'] for t in v])), 2) if v else None,
                v_tr=round(sum(t['pnl_vnd'] for t in v) / 1e6) if v else 0,
                v_xau=round(min([t['pnl_pct'] for t in v]), 1) if v else None), r

def dong(ten, x):
    print(f"{ten:46s} {x['ret']:8.1f}% DD {x['dd']:5.2f} PF {x['pf']} Sh {x['sharpe']} n {x['n']:3d} | 19-22 {x['h1']:6.1f} 23-26 {x['h2']:6.1f} | "
          f"V: n {x['v_n']:3d} thang {x['v_win']}% TB {x['v_tb']}% lai {x['v_tr']:,} tr xau {x['v_xau']} | "
          + ' '.join(f"{y[2:]}:{v:.0f}" for y, v in x['nam'].items()), flush=True)

def quet(ten_vong, ds):
    out = {}
    for ten, cfg in ds:
        x, _ = do(cfg); out[ten] = dict(cfg=cfg, **x); dong(ten, x)
    os.makedirs('evidence', exist_ok=True)
    json.dump(out, open(f'evidence/r50_cua_v_{ten_vong}.json', 'w'), ensure_ascii=False, indent=1, default=float)
    return out

GOC = dict(v_door=True)
if __name__ == '__main__':
    vong = sys.argv[1] if len(sys.argv) > 1 else '1'
    if vong == '1':
        ds = [('PROD (khong co cua V)', {})]
        for lk in ('close', 'low'):
            for up in (0.15, 0.20, 0.25):
                ds.append((f'day={lk} up={up}', dict(GOC, v_low_kind=lk, v_up=up)))
        for w in (5, 8, 15): ds.append((f'win={w}', dict(GOC, v_win=w)))
        for lo in (10, 15, 30): ds.append((f'look={lo}', dict(GOC, v_look=lo)))
        for b in (0.15, 0.35, 9.0): ds.append((f'base={b}', dict(GOC, v_base=b)))
        for b in (0.0, 0.07, 0.12): ds.append((f'brk={b}', dict(GOC, v_brk=b)))
        quet('1', ds)
    if vong == '2':     # cua ra + den + co
        ds = [('PROD (khong co cua V)', {}), ('goc: giu 40, hard stop -10%', dict(GOC))]
        ds += [(f'giu {h} phien', dict(GOC, v_hold=h)) for h in (10, 20, 30, 60)]
        ds += [(f'cat lo {int(x*100)}%', dict(GOC, v_stop=x)) for x in (-0.05, -0.07)]
        ds += [('thung day V thi ban', dict(GOC, v_low_stop=True)),
               ('thung day V + cat -7%', dict(GOC, v_low_stop=True, v_stop=-0.07)),
               ('khoa lai S1', dict(GOC, v_lock=P.PROD['profit_lock'])),
               ('khoa lai 10->+3, 20->+10', dict(GOC, v_lock=[[0.10, 0.03], [0.20, 0.10]])),
               ('cat -7% + khoa S1', dict(GOC, v_stop=-0.07, v_lock=P.PROD['profit_lock'])),
               ('cat -7% + khoa 10/20', dict(GOC, v_stop=-0.07, v_lock=[[0.10, 0.03], [0.20, 0.10]])),
               ('trailing MA30', dict(GOC, v_trail=True)),
               ('cat -7% + trailing MA30', dict(GOC, v_stop=-0.07, v_trail=True)),
               ('thoat nhu cua chinh', dict(GOC, v_exit='main'))]
        for L in (('XANH', 'VANG'), ('XANH', 'VANG', 'CAM'), ('VANG', 'CAM', 'DO'), ('CAM', 'DO'), ('DO',), ('XANH',)):
            ds.append(('den ' + '+'.join(L), dict(GOC, v_lights=L)))
            ds.append(('den ' + '+'.join(L) + ' cat -7%', dict(GOC, v_lights=L, v_stop=-0.07)))
        quet('2', ds)
    if vong == '3':     # co lenh, so vi the, lai thoat
        S1 = P.PROD['profit_lock']
        M = dict(GOC, v_exit='main')
        ds = [('PROD (khong co cua V)', {}), ('A: thoat nhu cua chinh, co 20%', M)]
        ds += [(f'A co {int(z*100)}%', dict(M, v_size=z)) for z in (0.10, 0.15, 0.25, 0.30, 0.42)]
        ds += [(f'A toi da {n} vi the V', dict(M, v_max_n=n)) for n in (1, 2, 5)]
        ds += [('A 2 ma/phien', dict(M, v_per_day=2)), ('A co theo den', dict(M, v_use_light=True, v_size=0.42)),
               ('A xep theo do bat (up)', dict(M, v_rank='up')),
               ('A khong loc co ban', dict(M, v_fa='off')), ('A diem >= 45', dict(M, v_fa='score')),
               ('A diem >= 35', dict(M, v_fa='score', v_score_floor=35)),
               ('A vol >= 1,0x', dict(M, v_volr=1.0)), ('A vol >= 1,5x', dict(M, v_volr=1.5)),
               ('A dong tien >= 1,0', dict(M, v_oi=1.0)), ('A tren MA20', dict(M, v_ma=20)), ('A tren MA50', dict(M, v_ma=50)),
               ('B: A bo momentum T+3', dict(M, v_no_mo=True)),
               ('C: A bo momentum + van T+4', dict(M, v_no_mo=True, v_no_valve=True)),
               ('C + tran 40 phien', dict(M, v_no_mo=True, v_no_valve=True, v_hold_cap=40)),
               ('A + tran 40 phien', dict(M, v_hold_cap=40)), ('A + tran 60 phien', dict(M, v_hold_cap=60)),
               ('D: giu 40, co 10%', dict(GOC, v_size=0.10)), ('D: giu 40, co 10%, cat -7%', dict(GOC, v_size=0.10, v_stop=-0.07)),
               ('D: giu 20, co 10%', dict(GOC, v_size=0.10, v_hold=20)),
               ('D: giu 40, co 10%, cat -7%, khoa S1', dict(GOC, v_size=0.10, v_stop=-0.07, v_lock=S1)),
               ('D: giu 40, co 15%, cat -7%', dict(GOC, v_size=0.15, v_stop=-0.07))]
        for up in (0.15, 0.18, 0.22, 0.25): ds.append((f'A up={up}', dict(M, v_up=up)))
        for w in (8, 12, 15): ds.append((f'A win={w}', dict(M, v_win=w)))
        for lo in (10, 15, 25, 30): ds.append((f'A look={lo}', dict(M, v_look=lo)))
        for b in (0.15, 0.20, 0.30, 0.35): ds.append((f'A base={b}', dict(M, v_base=b)))
        for b in (0.0, 0.05, 0.07, 0.10): ds.append((f'A brk={b}', dict(M, v_brk=b)))
        ds.append(('A day=low', dict(M, v_low_kind='low'))); ds.append(('A day=low up=0.25', dict(M, v_low_kind='low', v_up=0.25)))
        quet('3', ds)
    # V1 = cau hinh DA VAO PROD 11/11/2026 (produce2.PROD). Vong 1-3 quet tren nen PROD CU (v_door tat) + tung bien the.
    V1 = dict(v_door=True, v_exit='main', v_hold_cap=40, v_brk=0.07, v_size=0.15)
    if vong == '4':     # kiem dinh cau hinh de xuat V1
        ds = [('PROD', {}), ('V1 de xuat', V1),
              ('PROD truot 0,2%', dict(slip=0.002)), ('V1 truot 0,2%', dict(V1, slip=0.002)),
              ('PROD truot 0,5%', dict(slip=0.005)), ('V1 truot 0,5%', dict(V1, slip=0.005)),
              ('V1 mua gia mo cua phien sau', dict(V1, v_entry='next_open')),
              ('V1 co 10%', dict(V1, v_size=0.10)), ('V1 co 20%', dict(V1, v_size=0.20)), ('V1 co 25%', dict(V1, v_size=0.25)),
              ('V1 brk 0,05', dict(V1, v_brk=0.05)), ('V1 brk 0,10', dict(V1, v_brk=0.10)),
              ('V1 up 0,18', dict(V1, v_up=0.18)), ('V1 up 0,22', dict(V1, v_up=0.22)),
              ('V1 win 8', dict(V1, v_win=8)), ('V1 win 12', dict(V1, v_win=12)),
              ('V1 look 15', dict(V1, v_look=15)), ('V1 look 25', dict(V1, v_look=25)),
              ('V1 base 0,20', dict(V1, v_base=0.20)), ('V1 base 0,30', dict(V1, v_base=0.30)),
              ('V1 toi da 2', dict(V1, v_max_n=2)), ('V1 toi da 5', dict(V1, v_max_n=5)),
              ('V1 khong tran 40', dict(V1, v_hold_cap=None)), ('V1 tran 30', dict(V1, v_hold_cap=30)),
              ('V1 giu cung 40 phien (hold)', dict(V1, v_exit='hold')),
              ('V1 hold + cat -7%', dict(V1, v_exit='hold', v_stop=-0.07))]
        out = quet('4', ds)
        # bo 3 / 5 deal V lai nhieu nhat (ep lo dung cac lenh do)
        _, r = do(V1)
        v = sorted([t for t in r['trades'] if t.get('door') == 'V'], key=lambda t: -t['pnl_vnd'])
        for k in (1, 3, 5):
            x, _ = do(dict(V1, force_miss=[(t['sym'], t['entry']) for t in v[:k]]))
            dong(f'V1 bo {k} deal V lon nhat ({",".join(t["sym"] for t in v[:k])})', x)
    if vong == 'mc':    # Monte Carlo: lo ngau nhien 10% lenh (ca hai cua), nseed lan
        n = int(os.environ.get('NSEED', '60'))
        res = {}
        for ten, cfg in (('PROD', {}), ('V1', V1)):
            R = []
            for sd in range(1, n + 1):
                r = E.run(dict(CU, **cfg, miss_prob=0.10, miss_seed=sd), log=False); m = E.metrics(r)
                R.append((m['total_return'] * 100, m['maxdd'] * 100, m['pf'] or 0, m['sharpe'] or 0))
            a = np.array(R)
            res[ten] = dict(ret_p10=round(float(np.percentile(a[:, 0], 10)), 1), ret_p50=round(float(np.median(a[:, 0])), 1),
                            ret_p90=round(float(np.percentile(a[:, 0], 90)), 1), dd_p50=round(float(np.median(a[:, 1])), 2),
                            dd_p90=round(float(np.percentile(a[:, 1], 90)), 2), dd_max=round(float(a[:, 1].max()), 2),
                            pf_p50=round(float(np.median(a[:, 2])), 2), sharpe_p50=round(float(np.median(a[:, 3])), 2), n=n)
            print(ten, res[ten], flush=True)
        json.dump(res, open('evidence/r50_cua_v_mc.json', 'w'), indent=1)
