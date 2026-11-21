# -*- coding: utf-8 -*-
"""Điều phối lớp V4 trong một lượt port/build.py (NSI V4, 22/11/2026).

Thứ tự phụ thuộc: rổ 120 → kho BCTC (tăng dần) → chỉ tiêu ngành → định giá → trạng thái 4 chiều → phễu.
CHỈ ĐỌC các sổ cũ (so_gia_lap, so_intel, luận điểm, danh_muc.json) — không sửa sổ nào của V3/luật giải ngân/PROD.
Lỗi ở đây không được làm hỏng lượt chạy cũ (build.py bắt lỗi và ghi `v4_loi`).
"""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

from . import dinh_gia as V
from . import facts as F
from . import luu as IO
from . import nganh as N
from . import pheu as P
from . import ro as R
from . import tam_soat as TS
from . import trang_thai as T

GOC_V1 = Path(__file__).resolve().parents[2] / 'NSI_RESEARCH_V4' / 'evidence' / 'ro_120_2026-11-20.json'


def _qa_v2(root: Path) -> dict[str, dict]:
    try:
        import ho_so_v2 as HV
        v2 = HV.doc(root.parent / 'NSI_PORT_INTELLIGENCE_V3' / 'data' / 'ho_so_v2')
        return {m: HV.danh_gia(h, None) for m, h in v2.items()}
    except Exception as e:  # noqa: BLE001
        print('v4: không đọc được hồ sơ v2:', repr(e))
        return {}


def chay(bundle: dict, D: dict, state: Path, root: Path, hom_nay: date, lay_bctc: bool = True) -> dict:
    lk = D.get('lookup') or {}
    goc = (IO.rj(GOC_V1) or {}).get('ro_120')
    ro, bc_ro = R.chay(D, hom_nay, goc)
    luan = {x['luan']['ma']: x['luan'] for x in bundle.get('luan_diem') or [] if (x.get('luan') or {}).get('ma')}
    kc = {x['luan']['ma']: x.get('kiem_chung') or [] for x in bundle.get('luan_diem') or [] if (x.get('luan') or {}).get('ma')}
    so_gl = IO.rj(state / 'so_gia_lap.json', {}) or {}
    ds_bctc = sorted(set(ro['ma']) | set(luan) | set(so_gl.get('vi_the') or {}))
    # 1. kho BCTC tăng dần
    bc_f = None
    # chỉ gọi Vietcap khi port.yml bật PORT_V4_MANG=1 — test/chạy tay mặc định offline (không làm CI phụ thuộc mạng)
    # (lượt port kích bằng push port-data chạy file workflow của nhánh port-data — không có biến env mới → nhận theo tên workflow)
    mang = os.environ.get('PORT_V4_MANG') == '1' or os.environ.get('GITHUB_WORKFLOW', '').startswith('Lọc port')
    if lay_bctc and mang:
        ky_trang = {m: (((D.get('funda') or {}).get(m) or {}).get('q') or [None])[-1] for m in ds_bctc}
        bc_f = F.chay(ds_bctc, hom_nay, ky_trang, toi_da=int(os.environ.get('PORT_V4_TOI_DA', '30')), het_gio=240)
        print(f"v4 kho BCTC: cần {bc_f['can_lay']}, đã lấy {bc_f['da_lay']}, sửa {bc_f['so_sua']}, lỗi {len(bc_f['loi'])}, còn {bc_f['con_lai']}")
    # 2. chỉ tiêu ngành + định giá
    CT = {m: N.chi_tieu(m, (lk.get(m) or {}).get('sector')) for m in ds_bctc}
    pe_ng = V.pe_nhom({m: dict(nhom=CT[m].get('nhom'), pe=(((D.get('funda') or {}).get(m) or {}).get('pe') or [None])[-1])
                       for m in ro['ma']})
    DG = {m: V.dinh_gia(m, lk.get(m), CT[m], pe_ng) for m in ds_bctc}
    # 3. trạng thái (lần 1 — để phễu biết bằng chứng)
    intel_rows = IO.rj(state / 'so_intel.json', []) or []
    tt_kw = dict(ro=ro, luan=luan, so_gl=so_gl, intel_rows=intel_rows, danh_sach=bundle.get('danh_sach') or {},
                 danh_muc=bundle.get('danh_muc'), funda=D.get('funda') or {}, qa_v2=_qa_v2(root), hom_nay=hom_nay)
    tt_kw['tam_soat'] = TS.tat_ca(hom_nay)
    TT = T.tinh(**tt_kw)
    # 4. phễu
    gia = {m: (lk.get(m) or {}).get('price') for m in ro['ma']}
    pb = dict(ro=ro['phien_ban'], gia_dinh_dinh_gia=V.GIA_DINH['phien_ban'], trong_so=P.TRONG_SO['phien_ban'], site_asof=D.get('asof'),
              facts={m: (F.doc_kho(m) or {}).get('phien_ban') for m in ro['ma']})
    ph = P.chay(ro['ma'], CT, DG, TT['ma'], luan, lk, hom_nay, gia, pb, kc)
    # 5. Tầm soát: mã mới vào Top 5 có khung checklist (không ghi đè hồ sơ đã lập) → trạng thái lần 2 (có tầng phễu) → ghi
    TS.dam_bao_khung(ph['tam_soat5'], hom_nay)
    tt_kw['tam_soat'] = TS.tat_ca(hom_nay)
    TT = T.chay(**tt_kw, pheu=ph)
    IO.wj(IO.STATE / 'chi_tieu.json', CT, gon=True)
    IO.wj(IO.STATE / 'dinh_gia.json', dict(gia_dinh=V.GIA_DINH, pe_nhom=pe_ng, ma=DG), gon=True)
    phu = F.do_phu(ro['ma'])
    tom = dict(
        ngay=hom_nay.isoformat(), ro=dict(phien_ban=ro['phien_ban'], so_ma=ro['so_ma'], hieu_luc_tu=ro['hieu_luc_tu'], bao_cao=bc_ro),
        kho_bctc=dict(bao_cao=bc_f, co=sum(1 for v in phu.values() if v.get('co')), du_12_quy=sum(1 for v in phu.values() if (v.get('so_quy') or 0) >= 12),
                      co_cdkt=sum(1 for v in phu.values() if v.get('co_cd')), co_thuyet_minh=sum(1 for v in phu.values() if v.get('co_tm')),
                      tong=len(phu)),
        dinh_gia=dict(dinh_gia_duoc=sum(1 for m in ro['ma'] if DG[m].get('co')), tin_cay_thap=sum(1 for m in ro['ma'] if DG[m].get('tin_cay') == 'thap')),
        trang_thai=TT['thong_ke'], mau_thuan=TT['mau_thuan'],
        pheu=dict(ky_chot=ph['ky_chot'], ngay_chot=ph['ngay_chot'], top20=ph['top20'], pitch8=ph['pitch8'], tam_soat5=ph['tam_soat5'],
                  so_vuong_cong=len(ph['vuong_cong']), bien_dong_hom_nay=ph['bien_dong_hom_nay']))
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
    ma = sorted(set(ro_ma or ro.get('ma') or []) | set((tt.get('ma') or {}).keys()))
    ho = {}
    for m in ma:
        f = F.doc_kho(m) or {}
        ky = f.get('ky') or []
        ho[m] = dict(tt=(tt.get('ma') or {}).get(m), dg=dg.get(m), ct=ct.get(m), diem=(ph.get('diem') or {}).get(m),
                     hang=(ph.get('hang_hom_nay') or {}).get(m),
                     bctc=dict(so_quy=len(ky), ky_cuoi=(ky[-1] if ky else {}), so_sua=len(f.get('sua') or []), lay_luc=f.get('lay_luc'),
                               sua_gan=(f.get('sua') or [])[-5:]))
    ts = {m: {k: v for k, v in x.items()} for m, x in TS.tat_ca(date.fromisoformat(IO.hom_nay())).items()}
    return dict(tam_soat=ts, tom_tat=IO.rj(S / 'tom_tat.json', {}), pheu={k: v for k, v in ph.items() if k not in ('diem', 'hang_hom_nay')},
                ro=dict({k: v for k, v in ro.items() if k != 'ma'}, ma=ro.get('ma')), ma=ho, mau_thuan=tt.get('mau_thuan') or [],
                pheu_so=[{k: v for k, v in x.items() if k not in ('diem',)} for x in (IO.rj(S / 'pheu_so.json', []) or [])[-8:]])


if __name__ == '__main__':      # chạy tay: python -m port.v4.chay  (đọc gói cũ port/out/bundle.json + SITE_HTML)
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import build as B
    b = json.loads((B.OUT / 'bundle.json').read_text(encoding='utf-8'))
    print(json.dumps(chay(b, B.load_site(), B.STATE, B.ROOT, date.fromisoformat(IO.hom_nay())), ensure_ascii=False, indent=1)[:3000])
