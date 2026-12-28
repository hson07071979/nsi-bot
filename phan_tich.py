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

# 13/12/2026: bỏ bản brief máy (tam_soat_gon.ban_kh) khỏi trang KH — phần chữ cho khách nay lấy từ phan_tich/kh/<MÃ>.json
# (viết tay + audit theo chuẩn CTG). tam_soat_gon.py vẫn giữ trong mo_hinh/ để tham khảo nội bộ.

KH_DIR = 'phan_tich/kh'
# Trường của báo cáo máy được giữ cho trang KH (bảng dự phóng, so sánh ngành, P/E–P/B lịch sử, theo dõi quý, kịch bản).
# luan_diem / lop_nsi / catalyst / tom_tat cũ KHÔNG đưa ra ngoài: phần chữ cho khách lấy từ kh/<MÃ>.json.
GIU = ('ma', 'ten', 'nganh', 'san', 'cap_nhat', 'ky_so_lieu', 'gia_tham_chieu', 'ngay_gia', 'thong_tin', 'dinh_gia', 'du_phong', 'so_nganh')
GIU_T2 = ('du_phong_mang', 'dinh_gia_phan', 'gia_dinh', 'theo_doi_quy', 'pe_lich_su')


def doc_kh():
    """phan_tich/kh/<MÃ>.json — bản viết lại + audit (A–F + phân tích chi tiết). Hỏng file nào thì bỏ file đó, báo ra log."""
    kh = {}
    for f in sorted(glob.glob(os.path.join(KH_DIR, '*.json'))):
        try:
            x = json.load(open(f, encoding='utf-8'))
            if set('ABCDEF') - set(x.get('muc', {})):
                print('!! kh thiếu mục A–F', f); continue
            kh[x['ma']] = x
        except Exception as e:
            print('!! kh hỏng', f, e)
    return kh


def ban_khach(r, k):
    if not k:
        return dict(ma=r['ma'], ten=r.get('ten'), nganh=r.get('nganh'), dang_cap_nhat=True)
    o = {f: r[f] for f in GIU if f in r}
    o['trang2'] = {f: r['trang2'][f] for f in GIU_T2 if f in (r.get('trang2') or {})}
    o['kh'] = k
    o['luan_diem_khung'] = 'v2'
    return o


def doc_bc():
    bc = {}
    for f in sorted(glob.glob('phan_tich/bao_cao/*.json')):
        try:
            r = json.load(open(f, encoding='utf-8')); bc[r['ma']] = r
        except Exception as e:
            print('!! báo cáo hỏng', f, e)
    return bc


def ghi_ban_khach(bc=None, kh=None, out=OUT):
    """Ghi out/phan_tich/<MÃ>.json cho trang KH. 13/12/2026 (anh Sơn): chỉ mã đã viết lại + audit theo chuẩn CTG
    (phan_tich/kh/<MÃ>.json) mới có luận điểm; mã chưa viết lại chỉ ghi "đang cập nhật".
    Gọi được riêng (bản đăng dự phòng): cập nhật luôn cờ kh trong out/phan_tich/index.json nếu có."""
    bc = doc_bc() if bc is None else bc
    kh = doc_kh() if kh is None else kh
    os.makedirs(out, exist_ok=True)
    for s, r in bc.items():
        json.dump(ban_khach(r, kh.get(s)), open(f'{out}/{s}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    fi = f'{out}/index.json'
    if os.path.exists(fi):
        idx = json.load(open(fi, encoding='utf-8'))
        for x in idx.get('ds', []):
            x['kh'] = x['ma'] in kh
        json.dump(idx, open(fi, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return len([s for s in bc if s in kh])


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


BAC_NHAN = dict(TIEU_CUC=0, QUAN_SAT=1, TICH_CUC=2)
GIA_ROI = 0.20


def nhan_ngay(r, k, gia, co_so, hs=1.0):
    """Nhãn hiện trên trang hôm nay. 29/12/2026: giá trị cơ sở là số cố định lúc viết, nên giá rơi mạnh sẽ tự đẩy
    nhãn LÊN (DCL giảm sàn hơn 20 phiên mà thành TÍCH CỰC). Hai trường hợp phải dừng nhãn, ghi XEM_LAI:
      1) người viết đánh dấu kh['xem_lai'] (tin mới làm mô hình hết đúng);
      2) giá thấp hơn giá lúc viết từ 20% VÀ nhãn tốt lên so với lúc viết.
    Không đổi công thức nhãn cho các mã còn lại."""
    if r['dinh_gia'].get('khong_dinh_gia'): return 'KHONG_DG'
    if not gia or gia <= 0: return None
    n = nhan(co_so / gia - 1)
    if (k or {}).get('xem_lai'): return 'XEM_LAI'
    g0 = (r.get('gia_tham_chieu') or 0) * hs
    if g0 > 0 and gia <= g0 * (1 - GIA_ROI) and BAC_NHAN[n] > BAC_NHAN[nhan(r['dinh_gia']['co_so']['gia'] / r['gia_tham_chieu'] - 1)]:
        return 'XEM_LAI'
    return n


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
    bc = doc_bc(); kh = doc_kh()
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
                     tiem_nang=round(tn, 4) if tn is not None else None, nhan=nhan_ngay(r, kh.get(s), gia, cs, hs),
                     khong_dg=bool(r['dinh_gia'].get('khong_dinh_gia')), tieu_de=r.get('tieu_de'),
                     cap_nhat=r.get('cap_nhat'), ban=r.get('ban'))
        else:
            x.update(co_bao_cao=False, nhan=None)
        ds.append(x)
    for x in ds:
        x['kh'] = x['ma'] in kh
    ngoai_ro = sorted(set(bc) - {S[j] for j in ro})
    idx = dict(ngay=cal[-1], thang_chot=thang, so_ma=len(ds), so_bao_cao=sum(1 for x in ds if x['co_bao_cao']),
               nguong=dict(tich_cuc=TICH_CUC, tieu_cuc=TIEU_CUC), ds=ds, bao_cao_ngoai_ro=ngoai_ro)
    if ghi:
        os.makedirs(OUT, exist_ok=True)
        json.dump(idx, open(f'{OUT}/index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        ghi_ban_khach(bc, kh)
    print(f'PHÂN TÍCH: rổ {len(ds)} mã (GTGD tháng {thang}) · {idx["so_bao_cao"]} mã có báo cáo'
          + (f' · báo cáo ngoài rổ: {", ".join(ngoai_ro)}' if ngoai_ro else ''), flush=True)
    return idx


if __name__ == '__main__':
    i = chay(ghi='--khong-ghi' not in __import__('sys').argv)
    for x in i['ds'][:5] + [x for x in i['ds'] if x['co_bao_cao']]:
        print(x['hang'], x['ma'], x['nganh'], x['gia'], x['gtgd20_ty'], x.get('nhan'), x.get('tiem_nang'))
