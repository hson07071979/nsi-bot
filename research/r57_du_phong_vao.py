# -*- coding: utf-8 -*-
"""R57 (27/11/2026) — "Chuông đã báo thì vào luôn" (anh Sơn, sau ca GAS 27/11).
Phiên không có mã chốt 14:25 nhưng chuông báo MUA DỰ PHÒNG ATC (KL lúc 14:25 >= 1,5x, dự phóng >= 1,8x)
mà đóng cửa hụt KL (< 2x) — PROD hiện KHÔNG vào. Biến thể:
  PROD : như đang chạy (bộ máy mua theo số đóng cửa)
  A_T3 : vào lệnh ở giá đóng cửa; vì trượt ĐK1-8 lúc đóng cửa -> bán ATC T+3 (đúng tin chuông hiện tại)
  B_DK9: vào lệnh; chỉ ĐK9 tối quyết như lệnh thường (đạt thì giữ)
Nến phút 14:25 chỉ có từ 12/2024 -> phần khác nhau nằm trong 2025-2026. Thêm 2 bài ép: trượt giá 0,2%,
và độ nhạy ngưỡng dự phóng (1,7x / 1,9x).
Chạy: python research/r57_du_phong_vao.py  -> evidence/r57_du_phong_vao.json"""
import sys, json, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E, produce2 as P

TU = '2025-01-01'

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

def chay(ten, cfg):
    r = E.run(dict(P.PROD, **cfg), log=True); m = E.metrics(r)
    sig = {(s['sym'], s['date']): s for s in r['signals']}
    tr25 = [t for t in r['trades'] if t['entry'] >= TU]
    dp = [t for t in r['trades'] if (sig.get((t['sym'], t['entry'])) or {}).get('mode') == 'du_phong']
    x = dict(ten=ten, ca_ky=round(m['total_return'] * 100, 1), dd=round(m['maxdd'] * 100, 2), pf=m['pf'], n=m['trades'],
             tu_2025=doan(r['eq'], TU), dd_2025=dd_tu(r['eq'], TU), pf_2025=pf(tr25), n_2025=len(tr25),
             win_2025=round(100 * np.mean([t['pnl_pct'] > 0 for t in tr25]), 1) if tr25 else None,
             sau_6t=doan(r['eq'], '2026-05-27'),
             dp=[dict(sym=t['sym'], vao=t['entry'], ban=t['exit'], giu=t['held'], lai=round(t['pnl_pct'], 2),
                      tr=round(t['pnl_vnd'] / 1e6, 1), ly_do=t['reason']) for t in dp])
    x['dp_n'] = len(dp); x['dp_tr'] = round(sum(t['pnl_vnd'] for t in dp) / 1e6, 1)
    x['dp_win'] = round(100 * np.mean([t['pnl_pct'] > 0 for t in dp]), 1) if dp else None
    # lenh PROD bi mat / lenh moi (do lenh du phong chiem luot lenh do / tien)
    x['_keys'] = sorted((t['sym'], t['entry']) for t in r['trades'] if t['entry'] >= TU)
    print(f"{ten:28s} cả kỳ {x['ca_ky']:8.1f}% DD {x['dd']:5.2f} PF {x['pf']} n {x['n']:3d} | từ 2025 {x['tu_2025']}% "
          f"DD {x['dd_2025']} PF {x['pf_2025']} n {x['n_2025']} thắng {x['win_2025']}% | 6T {x['sau_6t']}% | "
          f"dự phòng: {x['dp_n']} lệnh, {x['dp_tr']} tr, thắng {x['dp_win']}%", flush=True)
    return x

if __name__ == '__main__':
    ds = [('PROD', {}), ('A_T3 vào, trượt bán T+3', dict(dp_vao='T3')), ('B_DK9 vào, ĐK9 quyết', dict(dp_vao='DK9')),
          ('A_T3 · dự phóng 1,7x', dict(dp_vao='T3', dp_proj=0.85)), ('A_T3 · dự phóng 1,9x', dict(dp_vao='T3', dp_proj=0.95)),
          ('B_DK9 · dự phóng 1,7x', dict(dp_vao='DK9', dp_proj=0.85)), ('B_DK9 · dự phóng 1,9x', dict(dp_vao='DK9', dp_proj=0.95)),
          ('PROD · trượt giá 0,2%', dict(slip=0.002)), ('A_T3 · trượt giá 0,2%', dict(dp_vao='T3', slip=0.002)),
          ('B_DK9 · trượt giá 0,2%', dict(dp_vao='DK9', slip=0.002))]
    out = [chay(t, c) for t, c in ds]
    base = set(map(tuple, out[0]['_keys']))
    for x in out:
        k = set(map(tuple, x.pop('_keys')))
        x['mat_so_voi_prod'] = sorted(['%s %s' % z for z in base - k]); x['moi_so_voi_prod'] = sorted(['%s %s' % z for z in k - base])
    for x in out[:3]:
        print('\n==', x['ten']); [print('  ', d) for d in x['dp']]
        print('   mất so với PROD:', x['mat_so_voi_prod']); print('   mới so với PROD:', x['moi_so_voi_prod'])
    os.makedirs('evidence', exist_ok=True)
    json.dump(dict(cau_hoi='Chuông đã báo dự phòng ATC thì vào luôn (ca GAS 27/11/2026)', tu=TU, kq=out),
              open('evidence/r57_du_phong_vao.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SAVED evidence/r57_du_phong_vao.json')
