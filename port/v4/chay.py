# -*- coding: utf-8 -*-
"""Điều phối Lọc Port V4 trong một lượt port/build.py (22/11/2026 — bộ máy V3 đã gỡ, V4 tự đủ).

Thứ tự: rổ 150 (trang Phân tích) → kho BCTC (tăng dần) → chỉ tiêu ngành → định giá → tín hiệu giá → máy sàng (cổng + cờ + 4 điều kiện +
thế nền) → phễu (phiếu chấm của Claude) → khung Tầm soát → trạng thái 4 chiều → sổ giả lập V4 → trạng thái lần cuối.
Không đọc sổ nào của V3 (đã lưu trữ ở state/luu_tru_v3/).
"""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

from . import dinh_gia as V
from . import facts as F
from . import cham as CH
from . import luu as IO
from . import nganh as N
from . import pheu as P
from . import pt as PTI
from . import sang as SG
from . import so as SO
from . import ro as R
from . import tam_soat as TS
from . import tin_hieu as TH
from . import trang_thai as T

GOC_V1 = Path(__file__).resolve().parents[2] / 'NSI_RESEARCH_V4' / 'evidence' / 'ro_120_2026-11-20.json'


def chay(D: dict, hom_nay: date, lay_bctc: bool = True) -> dict:
    lk = D.get('lookup') or {}
    goc = (IO.rj(GOC_V1) or {}).get('ro_120')
    # 11/12/2026: rổ = 150 mã trang Phân tích (đọc không được → giữ rổ cũ, không đối chiếu)
    idx = PTI.doc_index()
    ro, bc_ro = R.chay(D, hom_nay, goc, PTI.ro150(idx))
    PT = PTI.tom(idx, ro['ma']) if idx else None
    if PT is not None:
        IO.wj(IO.STATE / 'phan_tich.json', dict(ngay=idx.get('ngay'), ma=PT), gon=True)
    so_cu = IO.rj(IO.STATE / SO.FILE, {}) or {}
    ds_bctc = sorted(set(ro['ma']) | set(so_cu.get('vi_the') or {}))
    # 1. kho BCTC tăng dần — chỉ gọi Vietcap khi port.yml bật PORT_V4_MANG=1 (test/chạy tay mặc định offline)
    bc_f = None
    bien = os.environ.get('PORT_V4_MANG')
    # bật khi PORT_V4_MANG=1; =0 là tắt hẳn (chạy thử port_thu.yml); không đặt → nhận lượt thật theo tên workflow "Lọc port V4"
    mang = bien == '1' or (bien is None and os.environ.get('GITHUB_WORKFLOW', '').startswith('Lọc port V4'))
    if lay_bctc and mang:
        ky_trang = {m: (((D.get('funda') or {}).get(m) or {}).get('q') or [None])[-1] for m in ds_bctc}
        bc_f = F.chay(ds_bctc, hom_nay, ky_trang, toi_da=int(os.environ.get('PORT_V4_TOI_DA', '30')), het_gio=240)
        print(f"v4 kho BCTC: cần {bc_f['can_lay']}, đã lấy {bc_f['da_lay']}, sửa {bc_f['so_sua']}, lỗi {len(bc_f['loi'])}, còn {bc_f['con_lai']}")
    # 2. chỉ tiêu ngành + định giá
    CT = {m: N.chi_tieu(m, (lk.get(m) or {}).get('sector')) for m in ds_bctc}
    pe_ng = V.pe_nhom({m: dict(nhom=CT[m].get('nhom'), pe=(((D.get('funda') or {}).get(m) or {}).get('pe') or [None])[-1])
                       for m in ro['ma']})
    DG = {m: V.dinh_gia(m, lk.get(m), CT[m], pe_ng) for m in ds_bctc}
    # 3. trạng thái lần 1 (để máy sàng biết bằng chứng)
    fu = D.get('funda') or {}
    TT = T.tinh(ro=ro, so=so_cu, funda=fu, hom_nay=hom_nay, tam_soat=TS.tat_ca(hom_nay))
    # 4. tín hiệu giá → máy sàng → phễu
    bang = TH.bang(ro['ma'], D)
    S = SG.sang(ro['ma'], CT, TT['ma'], bang, lk, PT)
    IO.wj(IO.STATE / 'sang.json', S, gon=True)
    gia = {m: (lk.get(m) or {}).get('price') for m in ro['ma']}
    pb = dict(ro=ro['phien_ban'], gia_dinh_dinh_gia=V.GIA_DINH['phien_ban'], trong_so=P.TRONG_SO['phien_ban'], site_asof=D.get('asof'),
              facts={m: (F.doc_kho(m) or {}).get('phien_ban') for m in ro['ma']})
    ph = P.chay(ro['ma'], S, TT['ma'], DG, hom_nay, gia, pb, PT)
    # 5. Tầm soát: mã mới vào Top 5 có khung checklist (không ghi đè hồ sơ đã lập)
    TS.dam_bao_khung(ph['tam_soat5'], hom_nay)
    ts = TS.tat_ca(hom_nay)
    TT = T.tinh(ro=ro, so=so_cu, funda=fu, hom_nay=hom_nay, pheu=ph, tam_soat=ts)
    # 6. sổ giả lập V4 (chỉ mua READY) → trạng thái lần cuối với vị thế sau phiên
    nganh = {m: (x or {}).get('sector', '') for m, x in lk.items()}
    so_tk = SO.chay(D, TT['ma'], ph.get('cham') or {}, nganh, hom_nay.isoformat())
    TT = T.chay(ro=ro, so=IO.rj(IO.STATE / SO.FILE, {}) or {}, funda=fu, hom_nay=hom_nay, pheu=ph, tam_soat=ts)
    IO.wj(IO.STATE / 'chi_tieu.json', CT, gon=True)
    IO.wj(IO.STATE / 'dinh_gia.json', dict(gia_dinh=V.GIA_DINH, pe_nhom=pe_ng, ma=DG), gon=True)
    phu = F.do_phu(ro['ma'])
    tom = dict(
        ngay=hom_nay.isoformat(), site_asof=D.get('asof'),
        ro=dict(phien_ban=ro['phien_ban'], so_ma=ro['so_ma'], hieu_luc_tu=ro['hieu_luc_tu'], bao_cao=bc_ro),
        kho_bctc=dict(bao_cao=bc_f, co=sum(1 for v in phu.values() if v.get('co')), du_12_quy=sum(1 for v in phu.values() if (v.get('so_quy') or 0) >= 12),
                      co_cdkt=sum(1 for v in phu.values() if v.get('co_cd')), co_thuyet_minh=sum(1 for v in phu.values() if v.get('co_tm')),
                      tong=len(phu)),
        tin_hieu_gia=dict(nguon={k: sum(1 for r in bang if r['nguon_gia'] == k) for k in {r['nguon_gia'] for r in bang}}),
        dinh_gia=dict(dinh_gia_duoc=sum(1 for m in ro['ma'] if DG[m].get('co')), tin_cay_thap=sum(1 for m in ro['ma'] if DG[m].get('tin_cay') == 'thap')),
        trang_thai=TT['thong_ke'], mau_thuan=TT['mau_thuan'], so_v4=so_tk,
        pheu=dict(ky_chot=ph['ky_chot'], ngay_chot=ph['ngay_chot'], top20=ph['top20'], pitch8=ph['pitch8'], tam_soat5=ph['tam_soat5'],
                  so_vuong_cong=len(ph['vuong_cong']), hang_cho=len(ph['hang_cho']), da_cham=len(ph['da_cham']),
                  doi_chieu_pt=len(ph.get('doi_chieu_pt') or {})),
        phan_tich=None if PT is None else dict(ngay=idx.get('ngay'), co_bao_cao=sum(1 for v in PT.values() if v.get('co_bao_cao')),
                                               nhan={k: sum(1 for v in PT.values() if v.get('nhan') == k)
                                                     for k in ('TICH_CUC', 'QUAN_SAT', 'TIEU_CUC', 'KHONG_DG', 'XEM_LAI')}))
    IO.wj(IO.STATE / 'tom_tat.json', tom)
    return tom


def goi_trang(ro_ma: list[str] | None = None) -> dict:
    """Gói cho trang /port V4: đọc lại các file đã ghi (một nguồn), cắt gọn."""
    S = IO.STATE
    tt = IO.rj(S / 'trang_thai.json', {}) or {}
    ph = IO.rj(S / 'pheu.json', {}) or {}
    dg = (IO.rj(S / 'dinh_gia.json', {}) or {}).get('ma') or {}
    ct = IO.rj(S / 'chi_tieu.json', {}) or {}
    ro = IO.rj(S / 'ro_120.json', {}) or {}
    sg = IO.rj(S / 'sang.json', {}) or {}
    ptm = (IO.rj(S / 'phan_tich.json', {}) or {}).get('ma') or {}
    ma = sorted(set(ro_ma or ro.get('ma') or []) | set((tt.get('ma') or {}).keys()))
    ho = {}
    for m in ma:
        f = F.doc_kho(m) or {}
        ky = f.get('ky') or []
        ho[m] = dict(tt=(tt.get('ma') or {}).get(m), dg=dg.get(m), ct=ct.get(m), cham=(ph.get('cham') or {}).get(m),
                     phieu=CH.doc(m), sang=(sg.get('ma') or {}).get(m), pt=ptm.get(m),
                     doi_chieu=(ph.get('doi_chieu_pt') or {}).get(m),
                     bctc=dict(so_quy=len(ky), ky_cuoi=(ky[-1] if ky else {}), so_sua=len(f.get('sua') or []), lay_luc=f.get('lay_luc'),
                               sua_gan=(f.get('sua') or [])[-5:]))
    ts = {m: {k: v for k, v in x.items()} for m, x in TS.tat_ca(date.fromisoformat(IO.hom_nay())).items()}
    so4 = IO.rj(S / SO.FILE, {}) or {}
    return dict(so_v4=dict(luat=SO.LUAT, mo_ngay=so4.get('mo_ngay'), lenh=(so4.get('lenh') or [])[-60:], nav=(so4.get('nav') or [])[-250:]),
                luu_tru_v3=IO.rj(S.parent / 'luu_tru_v3' / 'chot_so_v3.json', None),
                tam_soat=ts, tom_tat=IO.rj(S / 'tom_tat.json', {}), pheu={k: v for k, v in ph.items() if k not in ('cham',)}, hang_cho=sg.get('hang_cho') or [],
                ro=dict({k: v for k, v in ro.items() if k != 'ma'}, ma=ro.get('ma')), ma=ho, mau_thuan=tt.get('mau_thuan') or [],
                pheu_so=[{k: v for k, v in x.items() if k not in ('diem',)} for x in (IO.rj(S / 'pheu_so.json', []) or [])[-8:]])


if __name__ == '__main__':      # chạy tay: SITE_HTML=... python -m v4.chay  (từ thư mục port/)
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import build as B
    print(json.dumps(chay(B.load_site(), date.fromisoformat(IO.hom_nay()), lay_bctc=False), ensure_ascii=False, indent=1)[:3000])
