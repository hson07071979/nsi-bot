# -*- coding: utf-8 -*-
"""TRẠNG THÁI 4 CHIỀU + ĐỐI CHIẾU MÂU THUẪN GIỮA CÁC SỔ (NSI V4, 22/11/2026).

Vấn đề cũ (audit 22/11): "port đang cầm mã nào?" có 4 câu trả lời (luận điểm, danh mục pitch, sổ giả lập, danh sách
giải ngân). 22/11/2026 bộ máy V3 đã gỡ (anh Sơn: "bộ máy cũ cook đi") — sổ V3 lưu trữ chỉ đọc ở state/luu_tru_v3/.

MỖI CHIỀU MỘT NGUỒN SỰ THẬT, không chiều nào suy ra từ chiều khác bằng tay:
  nghien_cuu  ← phễu V4 (pheu.py): NGOAI_RO / THEO_DOI / TOP20 / PITCH8 / TAM_SOAT5
  bang_chung  ← kho BCTC (facts) đối chiếu chéo với bảng 12 quý của trang: VERIFIED / PARTIAL / CONFLICT / MISSING / STALE
                (VERIFIED chỉ khi đối chiếu BCTC gốc — do Tầm soát đọc thuyết minh, chưa tự động)
  dau_tu      ← CHỈ Tầm soát (tam_soat.py): READY khi CONFIRMED có hiệu lực; REJECTED khi bác bỏ;
                CONDITIONAL khi Tầm soát kết luận có điều kiện; còn lại NOT_READY
  vi_the      ← CHỈ sổ giả lập V4 (state/v4/so_gia_lap_v4.json): NO_POSITION / HOLDING / CLOSED (đóng trong 30 ngày)
Không chiều nào tự sinh lệnh mua. File: state/v4/trang_thai.json
"""
from __future__ import annotations

from datetime import date, timedelta

from . import facts as F
from . import luu as IO

NGUONG_LECH = 0.02          # lệch > 2% giữa kho BCTC và bảng 12 quý của trang = CONFLICT
DONG_GAN_DAY = 30


def _ky_so(ky: str) -> int:
    try:
        return F._thu_tu(ky)
    except Exception:  # noqa: BLE001
        return -1


def _truong_kq(td: dict, mau: tuple[str, ...]) -> str | None:
    """Tìm mã dòng KQKD theo tên tiếng Việt (ngân hàng/CK/thường khác mã dòng)."""
    for m in mau:
        for f, v in td.items():
            if v and v[0] == 'kq' and v[1] and m in v[1].lower():
                return f
    return None


def doi_chieu_trang(ma: str, fu: dict | None) -> dict:
    """So kho BCTC với bảng 12 quý mà trang (bot) đang hiển thị: doanh thu, LNST cổ đông mẹ. → {trang_thai, chi_tiet}"""
    w = F.mo(ma)
    if not w or not w.get('ky'):
        return dict(trang_thai='MISSING', chi_tiet=['chưa có trong kho BCTC'])
    td = F.tu_dien(ma)
    ky_kho = w['ky'][-1]['ky']
    q = (fu or {}).get('q') or []
    if q and _ky_so(q[-1]) > _ky_so(ky_kho):
        return dict(trang_thai='STALE', chi_tiet=[f'trang đã có {q[-1]}, kho mới tới {ky_kho}'])
    if not q:
        return dict(trang_thai='PARTIAL', doi_chieu=0, chi_tiet=['trang không có bảng 12 quý để đối chiếu chéo'])
    # mã dòng chuẩn Vietcap trước (isa22 = LNST cổ đông công ty mẹ — đúng dòng bảng 12 quý của trang dùng), tên dòng sau
    co22 = any('isa22' in (h or {}) for h in w['q']['kq'].values())
    f_np = 'isa22' if co22 else _truong_kq(td, ('cổ đông của công ty mẹ', 'chủ sở hữu', 'lợi nhuận sau thuế'))
    lech, so = [], 0
    for i, ky in enumerate(q[-4:]):
        j = len(q) - 4 + i
        if j < 0:
            continue
        nam, quy = 2000 + int(ky.split('/')[1]), int(ky[1])
        hang = w['q']['kq'].get((nam, quy)) or {}
        nps = fu.get('np') or []
        np_t = nps[j] if j < len(nps) else None
        if f_np and np_t is not None and hang.get(f_np) is not None:
            so += 1
            a, b = hang[f_np] / 1e9, float(np_t)
            if abs(a - b) > max(1.0, NGUONG_LECH * max(abs(a), abs(b))):
                lech.append(f'{ky} LNST: kho {a:,.1f} tỷ ≠ trang {b:,.1f} tỷ')
    if lech:
        return dict(trang_thai='CONFLICT', chi_tiet=lech)
    if not so:
        return dict(trang_thai='PARTIAL', doi_chieu=0, chi_tiet=['không ghép được dòng LNST để đối chiếu chéo'])
    return dict(trang_thai='PARTIAL', doi_chieu=so, chi_tiet=[f'khớp bảng của trang {so}/4 quý gần nhất (nguồn thứ cấp — chưa đối chiếu BCTC gốc)'])


def tinh(ro: dict, so: dict, funda: dict, hom_nay: date, pheu: dict | None = None, tam_soat: dict | None = None) -> dict:
    ro_set = set(ro.get('ma') or [])
    vt = (so or {}).get('vi_the') or {}
    dong = {d['ma']: d for d in (so or {}).get('da_dong') or [] if d.get('dong', '') >= (hom_nay - timedelta(days=DONG_GAN_DAY)).isoformat()}
    pheu_tang = (pheu or {}).get('tang') or {}
    ts_all = tam_soat or {}
    ds = sorted(ro_set | set(vt) | set(dong) | set(ts_all))
    out, mt = {}, []
    for ma in ds:
        nc = pheu_tang.get(ma) or ('THEO_DOI' if ma in ro_set else 'NGOAI_RO')
        bc = doi_chieu_trang(ma, funda.get(ma))
        ts = ts_all.get(ma) or {}
        kl = ts.get('ket_luan')
        dt = {'CONFIRMED': 'READY', 'REJECTED': 'REJECTED', 'CONDITIONAL': 'CONDITIONAL'}.get(kl, 'NOT_READY')
        if kl == 'REJECTED':
            mt.append(dict(ma=ma, muc='P1', loai='tam_soat_bac_bo', mo_ta='Tầm soát REJECTED — luận điểm/hồ sơ cần review: '
                           + '; '.join(map(str, ts.get('phan_hoi_ho_so') or []))[:200]))
        if dt == 'READY' and bc['trang_thai'] in ('MISSING', 'CONFLICT', 'STALE'):
            dt = 'CONDITIONAL'
            mt.append(dict(ma=ma, muc='P0', loai='ready_thieu_bang_chung', mo_ta=f"READY nhưng bằng chứng {bc['trang_thai']} — hạ CONDITIONAL"))
        if ma in vt:
            v = vt[ma]
            vi = dict(trang_thai='HOLDING', ngay_mo=v.get('ngay_mo'), cp=v.get('cp'), von=v.get('von'),
                      ty_trong_muc_tieu=v.get('ty_trong_muc_tieu'))
        elif ma in dong:
            vi = dict(trang_thai='CLOSED', ngay_dong=dong[ma].get('dong'), ly_do=dong[ma].get('ly_do'))
        else:
            vi = dict(trang_thai='NO_POSITION')
        out[ma] = dict(nghien_cuu=nc, bang_chung=bc['trang_thai'], bang_chung_chi_tiet=bc['chi_tiet'], doi_chieu=bc.get('doi_chieu'),
                       dau_tu=dt, vi_the=vi, trong_ro=ma in ro_set, tam_soat=kl,
                       tam_soat_ngay=((ts.get('ho_so') or {}).get('ngay') or ''))
        if ma in vt and ma not in ro_set:
            mt.append(dict(ma=ma, muc='P1', loai='cam_ngoai_ro', mo_ta=f"sổ V4 cầm từ {vt[ma].get('ngay_mo')} nhưng mã KHÔNG thuộc rổ nghiên cứu"))
        if ma in vt and bc['trang_thai'] == 'MISSING':
            mt.append(dict(ma=ma, muc='P1', loai='cam_khong_co_bctc', mo_ta='sổ V4 cầm nhưng kho BCTC không có số'))
        if ma in vt and dt != 'READY':
            mt.append(dict(ma=ma, muc='P2', loai='cam_khi_het_ready', mo_ta=f"sổ V4 cầm nhưng đầu tư nay {dt} — giữ, ngừng mua thêm (luật 28/10)"))
    tk = {}
    for k in ('nghien_cuu', 'bang_chung', 'dau_tu'):
        c: dict[str, int] = {}
        for v in out.values():
            c[v[k]] = c.get(v[k], 0) + 1
        tk[k] = c
    c = {}
    for v in out.values():
        c[v['vi_the']['trang_thai']] = c.get(v['vi_the']['trang_thai'], 0) + 1
    tk['vi_the'] = c
    return dict(ngay=hom_nay.isoformat(), nguon=dict(vi_the='state/v4/so_gia_lap_v4.json', dau_tu='state/v4/tam_soat (Tầm soát V4)',
                bang_chung='state/v4/facts + DATA.funda trang', ro=f"ro_120 phiên bản {ro.get('phien_ban')}"),
                thong_ke=tk, mau_thuan=mt, ma=out)


def chay(**kw) -> dict:
    d = tinh(**kw)
    IO.wj(IO.STATE / 'trang_thai.json', d)
    return d
