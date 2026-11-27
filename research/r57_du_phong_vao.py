# -*- coding: utf-8 -*-
"""R57 (27/11/2026) — "Chuông đã báo thì vào luôn" (anh Sơn, sau ca GAS 27/11).
Phiên không có mã chốt 14:25 nhưng chuông báo MUA DỰ PHÒNG ATC (KL lúc 14:25 >= 1,5x, dự phóng >= 1,8x)
mà đóng cửa hụt KL (< 2x) — PROD hiện KHÔNG vào. Biến thể:
  PROD : như đang chạy (bộ máy mua theo số đóng cửa)
  A_T3 : vào lệnh ở giá đóng cửa; vì trượt ĐK1-8 lúc đóng cửa -> bán ATC T+3 (đúng tin chuông hiện tại)
  B_DK9: vào lệnh; chỉ ĐK9 tối quyết như lệnh thường (đạt thì giữ)
Anh Sơn chốt 27/11: chạy cả A và B; GIÁ VÀO = GIÁ LÚC CHUÔNG BÁO; xét cả mốc 14:25 và 14:29.
Nến phút chỉ có từ 12/2024 -> phần khác nhau nằm trong 2025-2026. Bước chuẩn bị: gộp bản nến phút 14:25 mới
nhất (repo public, có tới phiên gần nhất) + dựng trạng thái 14:29 (data/phut_1430c.json) từ nến 1 phút Vietcap.
Bài ép: trượt giá 0,2%, độ nhạy ngưỡng dự phóng (1,7x / 1,9x), chỉ mốc 14:25.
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
             dp=[dict(sym=t['sym'], vao=t['entry'], ban=t['exit'], giu=t['held'], lai=round(t['pnl_pct'], 2), gia_vao=t.get('entry_raw'), hut_kl=not (sig.get((t['sym'], t['entry'])) or {}).get('dat_dk18_dong_cua'),
                      tr=round(t['pnl_vnd'] / 1e6, 1), ly_do=t['reason']) for t in dp])
    x['dp_hut_n'] = sum(1 for z in x['dp'] if z['hut_kl'])
    x['dp_n'] = len(dp); x['dp_tr'] = round(sum(t['pnl_vnd'] for t in dp) / 1e6, 1)
    x['dp_win'] = round(100 * np.mean([t['pnl_pct'] > 0 for t in dp]), 1) if dp else None
    # lenh PROD bi mat / lenh moi (do lenh du phong chiem luot lenh do / tien)
    x['_keys'] = sorted((t['sym'], t['entry']) for t in r['trades'] if t['entry'] >= TU)
    print(f"{ten:28s} cả kỳ {x['ca_ky']:8.1f}% DD {x['dd']:5.2f} PF {x['pf']} n {x['n']:3d} | từ 2025 {x['tu_2025']}% "
          f"DD {x['dd_2025']} PF {x['pf_2025']} n {x['n_2025']} thắng {x['win_2025']}% | 6T {x['sau_6t']}% | "
          f"dự phòng: {x['dp_n']} lệnh (hụt KL {x['dp_hut_n']}), {x['dp_tr']} tr, thắng {x['dp_win']}%", flush=True)
    return x

def chuan_bi():
    """Gop nen phut 14:25 (repo + ban public moi nhat) va dung trang thai 14:29 cho cung tap (ma, phien)."""
    import requests, datetime as dt
    from concurrent.futures import ThreadPoolExecutor
    import signal_spec as SP, phut_chot as PCm
    P = json.load(open('data/phut_chot.json'))
    try:
        r = requests.get('https://raw.githubusercontent.com/hson07071979/nguyensoninvest/main/phut_chot.json', timeout=60)
        if r.status_code == 200:
            n0 = sum(len(v) for v in P.values())
            for s_, by in r.json().items(): P.setdefault(s_, {}).update(by)
            print('gop ban public: %d -> %d (ma, phien)' % (n0, sum(len(v) for v in P.values())), flush=True)
    except Exception as e:
        print('khong lay duoc ban public:', e, flush=True)
    json.dump(P, open('data/phut_chot.json', 'w'), separators=(',', ':'), sort_keys=True)
    try:
        r = requests.get('https://raw.githubusercontent.com/hson07071979/nguyensoninvest/main/du_phong.json', timeout=60)
        if r.status_code == 200: open('data/du_phong.json', 'w', encoding='utf-8').write(r.text); print('du_phong.json:', r.text[:200], flush=True)
    except Exception as e:
        print('khong lay duoc du_phong.json:', e, flush=True)
    d, I, *_ = E.load()
    cal = {str(x): k for k, x in enumerate(d['cal'])}; sj = {str(x): k for k, x in enumerate(d['sym'])}
    tz = dt.timezone(dt.timedelta(hours=SP.CHOT_TZ_GIO))
    def job(sym):
        if sym not in sj: return sym, {}
        m1 = PCm._goi(sym, 'ONE_MINUTE', 130000); dd = PCm._goi(sym, 'ONE_DAY', 800)
        if not m1 or not dd or not m1.get('t') or not dd.get('t'): return sym, None
        vc = {dt.datetime.fromtimestamp(int(t), tz).date().isoformat(): float(c) for t, c in zip(dd['t'], dd['c'])}
        out = {}
        for ng in P[sym]:
            i = cal.get(ng); j = sj[sym]
            if i is None or not vc.get(ng): continue
            pc = float(d['PriceClose'][i, j])
            if not (pc > 0): continue
            k = pc / vc[ng]; k = 1.0 if abs(k - 1.0) < 1e-6 else k
            st = SP.trang_thai_phut(m1['t'], [x * k for x in m1['h']], [x * k for x in m1['l']], [x * k for x in m1['c']],
                                    m1['v'], ng, 1430)
            if st: out[ng] = [st[0], round(st[1], 2), round(st[2], 2), round(st[3], 2), round(st[4]), round(st[5])]
        return sym, out
    Q = {}; loi = 0
    with ThreadPoolExecutor(6) as ex:
        for s_, v in ex.map(job, sorted(P)):
            if v is None: loi += 1; continue
            if v: Q[s_] = v
    json.dump(Q, open('data/phut_1430c.json', 'w'), separators=(',', ':'), sort_keys=True)
    # kiem: trang thai 14:29 phai co KL >= 14:25 cung phien
    sai = sum(1 for s_, by in Q.items() for ng, st in by.items() if ng in P.get(s_, {}) and st[4] + 1 < P[s_][ng][4])
    print('phut 14:29: %d ma, %d (ma, phien), loi tai %d ma, KL 14:29 < 14:25: %d' %
          (len(Q), sum(len(v) for v in Q.values()), loi, sai), flush=True)

if __name__ == '__main__':
    chuan_bi()
    A = dict(dp_vao='T3', dp_1429=True, dp_ghi_tu=None); B = dict(dp_vao='DK9', dp_1429=True, dp_ghi_tu=None)
    CU = dict(dp_vao=None, dp_1429=False, dp_ghi_tu=None)
    ds = [('PROD cũ (không vào dự phòng)', CU), ('PROD mới = A', {}), ('A vào, hụt KL bán T+3', A), ('B vào, ĐK9 quyết', B),
          ('A · chỉ mốc 14:25', dict(A, dp_1429=False)), ('B · chỉ mốc 14:25', dict(B, dp_1429=False)),
          ('A · dự phóng 1,7x', dict(A, dp_proj=0.85)), ('A · dự phóng 1,9x', dict(A, dp_proj=0.95)),
          ('B · dự phóng 1,7x', dict(B, dp_proj=0.85)), ('B · dự phóng 1,9x', dict(B, dp_proj=0.95)),
          ('PROD cũ · trượt giá 0,2%', dict(CU, slip=0.002)), ('A · trượt giá 0,2%', dict(A, slip=0.002)),
          ('B · trượt giá 0,2%', dict(B, slip=0.002))]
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
              open('evidence/r57_du_phong_vao.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)
    print('SAVED evidence/r57_du_phong_vao.json')
