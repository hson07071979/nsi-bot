# -*- coding: utf-8 -*-
"""TRANG PHÂN TÍCH 150 MÃ — lớp máy (anh Sơn chốt 10/12/2026, SPEC trong Project).

Rổ 150 = 150 mã HOSE + HNX có giá trị giao dịch bình quân THÁNG TRƯỚC lớn nhất, chốt theo tháng.
Máy chỉ làm phần số: giá, thay đổi, GTGD, vốn hóa, cao/thấp 52 tuần, ngành; và tính lại NHÃN của báo cáo
(TÍCH CỰC / QUAN SÁT / TIÊU CỰC) theo giá hôm nay so với giá trị cơ sở 12 tháng trong báo cáo:
  tiềm năng >= +15% -> TÍCH CỰC · < −5% -> TIÊU CỰC · còn lại QUAN SÁT (cùng ngưỡng mẫu anh Khoa).
Phần lập luận do Claude viết theo đợt: phan_tich/bao_cao/<MÃ>.json (khung c Quyên + IES + lớp port NSI).
Mã chưa có báo cáo vẫn nằm trong rổ với nhãn "chưa có luận điểm".

Ghi: out/phan_tich/index.json + out/phan_tich/<MÃ>.json (publish.py gọi; daily.yml chép sang repo public).
Chạy riêng: python phan_tich.py  -> in tóm tắt."""
import json, os, glob, datetime as dt
import numpy as np, warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)

SO_MA = 150
TICH_CUC, TIEU_CUC = 0.15, -0.05
OUT = 'out/phan_tich'

try:   # bản brief cho KH (khung Tầm soát A–F, lời dễ hiểu) — lỗi thì giữ bản gốc, không làm hỏng build
    import sys as _sys
    _sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phan_tich', 'mo_hinh'))
    from tam_soat_gon import ban_kh as _ban_kh
except Exception as _e:
    print('!! không nạp được tam_soat_gon:', _e)
    _ban_kh = None


def ban_kh(r):
    if _ban_kh is None:
        return r
    try:
        return _ban_kh(r)
    except Exception as e:
        print('!! ban_kh', r.get('ma'), e)
        return r


def ro_150(d, ngay_chot=None):
    """150 mã HOSE/HNX GTGD bình quân lớn nhất của THÁNG TRƯỚC tháng của phiên cuối (tháng chưa đủ thì vẫn lấy tháng trước)."""
    cal = [str(x) for x in d['cal']]
    cuoi = ngay_chot or cal[-1]
    thang_nay = cuoi[:7]
    y, m = int(thang_nay[:4]), int(thang_nay[5:7])
    truoc = f'{y - 1}-12' if m == 1 else f'{y}-{m - 1:02d}'
    idx = [i for i, c in enumerate(cal) if c[:7] == truoc]
    exch = [str(x).upper() for x in d['exch']] if 'exch' in d else ['HOSE'] * len(d['sym'])
    tv = np.nanmean(np.where(np.isfinite(d['TotalValue'][idx]), d['TotalValue'][idx], np.nan), axis=0)
    hop = np.array([e in ('HOSE', 'HSX', 'HNX') for e in exch]) & np.isfinite(tv)
    tv = np.where(hop, tv, -1)
    order = np.argsort(-tv)[:SO_MA]
    return [int(j) for j in order if tv[j] > 0], truoc


def nhan(tiem_nang):
    if tiem_nang is None: return None
    return 'TICH_CUC' if tiem_nang >= TICH_CUC else ('TIEU_CUC' if tiem_nang < TIEU_CUC else 'QUAN_SAT')


def cao_thap52(ph, pl, pc, mc):
    """Cao/thấp 52 tuần đã điều chỉnh chia tách / cổ tức cổ phiếu.
    Giá trong fa.npz là giá chưa điều chỉnh; số cổ phiếu ngày t = vốn hóa / giá đóng cửa.
    Giá quá khứ × (số CP ngày t / số CP hôm nay) đưa về cùng gốc với giá hiện tại."""
    with np.errstate(invalid='ignore', divide='ignore'):
        sh = mc / pc
        sh = np.where(np.isfinite(sh) & (sh > 0), sh, np.nan)
        hs = sh / sh[np.isfinite(sh)][-1] if np.isfinite(sh).any() else np.ones_like(pc)
        hs = np.where(np.isfinite(hs), hs, 1.0)
        return dict(cao52=round(float(np.nanmax(ph * hs)), -1), thap52=round(float(np.nanmin(pl * hs)), -1))


def chay(ghi=True):
    d = dict(np.load('data/fa.npz', allow_pickle=True))
    cal = [str(x) for x in d['cal']]; S = [str(x) for x in d['sym']]
    try:
        nganh = json.load(open('data/sector2.json', encoding='utf-8'))
    except Exception:
        nganh = {}
    ro, thang = ro_150(d)
    bc = {}
    for f in sorted(glob.glob('phan_tich/bao_cao/*.json')):
        try:
            r = json.load(open(f, encoding='utf-8')); bc[r['ma']] = r
        except Exception as e:
            print('!! báo cáo hỏng', f, e)
    PC, TV, MC = d['PriceClose'], d['TotalValue'], d['MarketCap']
    PH, PL = d['PriceHigh'], d['PriceLow']
    ds = []
    for hang, j in enumerate(ro, 1):
        s = S[j]
        gia = float(PC[-1, j]); truoc = float(PC[-2, j]) if len(cal) > 1 else gia
        x = dict(ma=s, hang=hang, nganh=nganh.get(s), gia=gia, thay_doi=round(gia / truoc - 1, 4) if truoc > 0 else None,
                 gtgd20_ty=round(float(np.nanmean(TV[-20:, j])) / 1e9, 1), von_hoa_ty=round(float(MC[-1, j]) / 1e9),
                 **cao_thap52(PH[-250:, j], PL[-250:, j], PC[-250:, j], MC[-250:, j]))
        r = bc.get(s)
        if r:
            # chia tách / cổ tức cổ phiếu sau ngày viết: giá trị/cp phải chia theo số CP mới
            hs = 1.0
            try:
                cp_bc = float(r['thong_tin']['cp_luu_hanh_trieu']); cp_nay = float(MC[-1, j]) / gia / 1e6
                if cp_bc > 0 and cp_nay > 0 and abs(cp_bc / cp_nay - 1) > 0.02:
                    hs = round(cp_bc / cp_nay, 4)
            except Exception:
                pass
            cs = round(r['dinh_gia']['co_so']['gia'] * hs, -2)
            tn = cs / gia - 1 if gia > 0 else None
            x.update(co_bao_cao=True, co_so=cs, xau=round(r['dinh_gia']['xau']['gia'] * hs, -2), tot=round(r['dinh_gia']['tot']['gia'] * hs, -2), he_so_cp=hs,
                     tiem_nang=round(tn, 4) if tn is not None else None, nhan='KHONG_DG' if r['dinh_gia'].get('khong_dinh_gia') else nhan(tn),
                     khong_dg=bool(r['dinh_gia'].get('khong_dinh_gia')), tieu_de=r.get('tieu_de'),
                     cap_nhat=r.get('cap_nhat'), ban=r.get('ban'))
        else:
            x.update(co_bao_cao=False, nhan=None)
        ds.append(x)
    ngoai_ro = sorted(set(bc) - {S[j] for j in ro})
    idx = dict(ngay=cal[-1], thang_chot=thang, so_ma=len(ds), so_bao_cao=sum(1 for x in ds if x['co_bao_cao']),
               nguong=dict(tich_cuc=TICH_CUC, tieu_cuc=TIEU_CUC), ds=ds, bao_cao_ngoai_ro=ngoai_ro)
    if ghi:
        os.makedirs(OUT, exist_ok=True)
        json.dump(idx, open(f'{OUT}/index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        for s, r in bc.items():
            r = ban_kh(r)   # trang KH: luận điểm bản brief dễ hiểu; bản chi tiết ở lại phan_tich/bao_cao (nội bộ)
            json.dump(r, open(f'{OUT}/{s}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'PHÂN TÍCH: rổ {len(ds)} mã (GTGD tháng {thang}) · {idx["so_bao_cao"]} mã có báo cáo'
          + (f' · báo cáo ngoài rổ: {", ".join(ngoai_ro)}' if ngoai_ro else ''), flush=True)
    return idx


if __name__ == '__main__':
    i = chay(ghi='--khong-ghi' not in __import__('sys').argv)
    for x in i['ds'][:5] + [x for x in i['ds'] if x['co_bao_cao']]:
        print(x['hang'], x['ma'], x['nganh'], x['gia'], x['gtgd20_ty'], x.get('nhan'), x.get('tiem_nang'))
