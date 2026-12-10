# -*- coding: utf-8 -*-
"""NEN 1 PHUT CHO LUAT CHOT LENH DO 14:25 (R48, 05/11/2026).

data/phut_chot.json = {ma: {ngay: [hm, gia, cao, thap, kl, gtgd]}} — trang thai LUY KE cua phien tinh
tu cac nen bat dau truoc gio chot (cfg chot_phut, PROD 1425), gia THO (dong), KL khop lenh.
Chi giu cac (ma, phien) co gia cao nhat phien >= tham chieu + 4% (duoi muc do khong the du bien do DK1),
trong tap quet (TOP-N x 1,5 theo GTGD TB20 phien truoc).

Nguon: Vietcap trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart (khong can khoa, MOT ma moi lan goi).
Gia phut Vietcap DA DIEU CHINH theo quyen ve sau -> quy ve gia tho bang k = gia dong cua FireAnt (tho) /
gia dong cua NGAY Vietcap (cung he dieu chinh voi nen phut). KL khong dieu chinh.
Mot dinh nghia trang thai: signal_spec.trang_thai_phut (live_scan goi cung ham luc 14:25).

Chay:
  python phut_chot.py               # hang dem: gop file repo + ban dem truoc (cache), lam moi 10 phien gan nhat
  python phut_chot.py --tu-file F   # dung lich su tu file nghien cuu R47 (data/phut_1430.json)
Khong bao gio lam hong day chuyen: loi -> in canh bao, giu file cu, exit 0.
"""
import os, sys, json, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np

import signal_spec as SP

OUT = 'data/phut_chot.json'
URL = 'https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart'
H = {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0',
     'Referer': 'https://trading.vietcap.com.vn/', 'Origin': 'https://trading.vietcap.com.vn'}
NGUONG_CAO = 0.04
SO_PHIEN = 10


def _cfg():
    import engine2 as E
    from produce2 import PROD
    C = dict(E.CFG); C.update(PROD)
    return C


def _goi(sym, tf, cb):
    import requests
    for a in range(4):
        try:
            r = requests.post(URL, json=dict(timeFrame=tf, symbols=[sym], to=int(time.time()), countBack=int(cb)),
                              headers=H, timeout=90)
            if r.status_code == 200:
                x = r.json()
                return x[0] if x else None
        except Exception:
            pass
        time.sleep(1.5 * (a + 1))
    return None


def can_lay(d, I, C, n_phien=SO_PHIEN):
    """[(ma, ngay, j, i)] can trang thai phut: phien trong n_phien gan nhat, ma trong tap quet phien truoc,
    gia cao nhat >= tham chieu + 4%."""
    cal = [str(x) for x in d['cal']]; S = [str(x) for x in d['sym']]
    top_n = int(C.get('top_n', 120)); scan = int(top_n * 1.5)
    PH, PB = d['PriceHigh'] if 'PriceHigh' in d else None, d['PriceBasic']
    out = []
    for i in range(max(1, len(cal) - n_phien), len(cal)):
        x = np.where(np.isnan(I['tvma20'][i - 1]), -1.0, I['tvma20'][i - 1])
        m = min(scan, int((x > 0).sum()))
        cut = float(np.partition(x, -m)[-m]) if m else float('inf')
        hi = PH[i] if PH is not None else d['AdjHigh'][i] * d['AdjRatio'][i]
        cao = hi / np.where(PB[i] > 0, PB[i], np.nan) - 1
        for j in np.where((x >= cut) & (cao >= NGUONG_CAO))[0]:
            out.append((S[j], cal[i], int(j), int(i)))
    return out


def trang_thai(sym, ngays, d, idx, chot):
    """{ngay: trang thai} cho mot ma (nen phut quy ve gia tho)."""
    # du nen cho TRON phien cu nhat can lay: (SO_PHIEN + 2) phien x 260 nen (phien day ~ 240 nen 1 phut)
    m1 = _goi(sym, 'ONE_MINUTE', 260 * (SO_PHIEN + 2))
    dd = _goi(sym, 'ONE_DAY', 40)
    if not m1 or not dd or not m1.get('t') or not dd.get('t'):
        return None
    tz = dt.timezone(dt.timedelta(hours=SP.CHOT_TZ_GIO))
    vc = {dt.datetime.fromtimestamp(int(t), tz).date().isoformat(): float(c) for t, c in zip(dd['t'], dd['c'])}
    out = {}
    for ng in set(ngays):
        i, j = idx[(sym, ng)]
        pc = float(d['PriceClose'][i, j]); v = vc.get(ng)
        if not (pc > 0) or not v:
            continue
        k = pc / v
        if abs(k - 1.0) < 1e-6:
            k = 1.0
        st = SP.trang_thai_phut(m1['t'], [x * k for x in m1['h']], [x * k for x in m1['l']],
                                [x * k for x in m1['c']], m1['v'], ng, chot)
        if st:
            out[ng] = [st[0], round(st[1], 2), round(st[2], 2), round(st[3], 2), round(st[4]), round(st[5])]
    return out


OUT_DEM = 'data/phut_chot_dem.json'     # ban cua dem truoc (cache GitHub) — gop voi ban trong repo
# 13/11/2026 (audit vao lenh thuc te): ban SAO LUU tren repo public (buoc dang trang day len, buoc
# 'Lay ban sao luu nen phut' keo ve). Cache GitHub mat (het han / bi xoa) thi khong mat lich su.
OUT_PUB = 'data/phut_chot_pub.json'


def doc(chot=None):
    """Gop ba nguon. chot (HHMM): bo trang thai tinh toi moc MUON hon gio chot hien hanh (vd ban 14:25 cu con
    trong cache / ban public sau khi doi gio chot 14:25 -> 14:10, R58) — phien do se duoc lay lai neu con trong
    cua so SO_PHIEN, khong thi bo may xep bang so dong cua."""
    P = {}
    for f in (OUT, OUT_PUB, OUT_DEM):
        try:
            for s, by in json.load(open(f)).items():
                P.setdefault(s, {}).update(by)
        except Exception:
            pass
    if chot:
        bo = 0
        for s in list(P):
            for ng in [ng for ng, st in P[s].items() if not st or int(st[0]) >= int(chot)]:
                del P[s][ng]; bo += 1
            if not P[s]:
                del P[s]
        if bo:
            print(f'bo {bo} (ma, phien) nen phut tinh toi sau {chot} (ban cu)', flush=True)
    return P


def ghi(P):
    tmp = OUT + '.tmp'
    json.dump(P, open(tmp, 'w'), separators=(',', ':'), sort_keys=True)
    os.replace(tmp, OUT)


def hang_dem():
    import engine2 as E
    C = _cfg()
    chot = int(C.get('chot_phut') or 0)
    if not chot:
        print('chot_phut tat — bo qua'); return
    d, I, *_ = E.load()
    can = can_lay(d, I, C)
    idx = {(s, ng): (i, j) for s, ng, j, i in can}
    by = {}
    for s, ng, j, i in can:
        by.setdefault(s, []).append(ng)
    P = doc(chot)
    ok = loi = 0

    def job(s):
        return s, trang_thai(s, by[s], d, idx, chot)
    with ThreadPoolExecutor(6) as ex:
        for s, v in ex.map(job, sorted(by)):
            if v is None:
                loi += 1; continue
            P.setdefault(s, {}).update(v); ok += len(v)
    ghi(P)
    cuoi = str(d['cal'][-1])
    n_cuoi = sum(1 for s, ng, *_ in can if ng == cuoi)
    co_cuoi = sum(1 for s, ng, *_ in can if ng == cuoi and cuoi in (P.get(s) or {}))
    print(f'NEN PHUT {chot}: {len(by)} ma / {len(can)} (ma,phien) can · ghi {ok} · loi {loi} ma · '
          f'phien {cuoi}: {co_cuoi}/{n_cuoi}', flush=True)
    if n_cuoi and co_cuoi < n_cuoi:
        print(f'!! CANH BAO: phien {cuoi} thieu nen phut {n_cuoi - co_cuoi} ma — bo may se xep cac ma nay bang so '
              f'dong cua (co the lech chuong 14:25)', flush=True)
    do_phu(P, can, cuoi, loi)


def do_phu(P, can, cuoi, loi=0):
    """Ghi do phu nen phut cac phien gan nhat vao data_health ('nen_phut_1425') — trang Chan doan hien,
    verify_build canh bao. Phien thieu nen phut thi bo may xep bang so dong cua -> co the LECH chuong 14:25
    (ca VND 06/11/2026). Khong lam hong day chuyen."""
    try:
        theo = {}
        for s, ng, *_ in can:
            t = theo.setdefault(ng, [0, 0, []]); t[0] += 1
            if ng in (P.get(s) or {}):
                t[1] += 1
            else:
                t[2].append(s)
        thieu = {ng: v[2] for ng, v in sorted(theo.items()) if v[2]}
        n = sum(v[0] for v in theo.values()); co = sum(v[1] for v in theo.values())
        ok = not thieu
        import data_health as DH
        DH.put('nen_phut_1425', dict(
            source='Vietcap nến 1 phút (chốt lệnh dò 14:25)',
            status='OK' if ok else 'WARN', coverage=round(co / n, 4) if n else 1.0,
            latest_session=cuoi, missing_listed=[f'{ng}: {",".join(v[:8])}' for ng, v in thieu.items()],
            last_error=('' if ok else f'{n - co}/{n} (mã, phiên) thiếu nến phút trong {len(theo)} phiên gần nhất'
                        + (f' · {loi} mã gọi API hỏng' if loi else ''))))
        if not ok:
            print('::warning::Nến phút 14:25 thiếu ' + '; '.join(f'{ng} ({len(v)} mã)' for ng, v in thieu.items())
                  + ' — bộ máy xếp các mã này bằng số đóng cửa, có thể lệch chuông 14:25', flush=True)
    except Exception as e:
        print('do_phu loi:', type(e).__name__, e, flush=True)


def tu_file(f):
    """Lich su tu file nghien cuu R47 (data/phut_1430.json: trang thai 14:00-14:29, gia Vietcap DIEU CHINH) +
    data/vci_ngay.json (dong cua ngay Vietcap) de quy ve gia tho."""
    import engine2 as E
    C = _cfg(); chot = int(C['chot_phut'])
    d, I, *_ = E.load()
    R = json.load(open(f)); VD = json.load(open('data/vci_ngay.json'))
    cal = [str(x) for x in d['cal']]; S = {str(x): n for n, x in enumerate(d['sym'])}
    ci = {c: n for n, c in enumerate(cal)}
    can = set((s, ng) for s, ng, j, i in can_lay(d, I, C, n_phien=len(cal)))
    P = doc(); n = 0
    for s, by in R.items():
        j = S.get(s)
        if j is None:
            continue
        for ng, rows in by.items():
            if (s, ng) not in can or ng not in ci:
                continue
            i = ci[ng]
            r = [x for x in rows if x[0] < chot]
            v = (VD.get(s) or {}).get(ng); pc = float(d['PriceClose'][i, j])
            if not r or not v or not (pc > 0):
                continue
            k = pc / v
            hm, c, hi, lo, op, kl, gt = r[-1]
            P.setdefault(s, {})[ng] = [int(hm), round(c * k, 2), round(hi * k, 2), round(lo * k, 2), round(kl), round(gt * k)]
            n += 1
    ghi(P)
    print('tu file:', n, '(ma,phien) ·', len(P), 'ma · MB', round(os.path.getsize(OUT) / 1e6, 2))


if __name__ == '__main__':
    try:
        if len(sys.argv) > 2 and sys.argv[1] == '--tu-file':
            tu_file(sys.argv[2])
        else:
            hang_dem()
    except Exception as e:
        print('!! phut_chot.py loi (giu file cu, day chuyen chay tiep):', type(e).__name__, e, flush=True)
