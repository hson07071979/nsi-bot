# -*- coding: utf-8 -*-
"""TRẠNG THÁI 4 CHIỀU + ĐỐI CHIẾU MÂU THUẪN GIỮA CÁC SỔ (NSI V4, 22/11/2026).

Vấn đề cũ (audit 22/11): câu hỏi "port đang cầm mã nào?" có 4 câu trả lời — luận điểm ghi 'trong_port' {FPT, MWG, VCB},
danh_muc.json (pitch 28/10) còn FPT 12,5%, sổ giả lập cầm 10 mã (đã cắt FPT 16/11, có ACV/VBB/HHV/VNM/IDC), danh sách
giải ngân chỉ MWG. Một trường `trang_thai` của luận điểm gánh 3 nghĩa (nghiên cứu, quyết định, vị thế) mà không ai cập nhật.

Quy tắc từ nay — MỖI CHIỀU MỘT NGUỒN SỰ THẬT, không chiều nào suy ra từ chiều khác bằng tay:
  nghien_cuu  ← phễu V4 (pheu.py) nếu đã chạy; trước đó: Watchlist intel + luận điểm. Giá trị:
                NGOAI_RO / THEO_DOI / TOP20 / PITCH8 / TAM_SOAT5 / LOAI
  bang_chung  ← kho BCTC (facts) đối chiếu chéo với bảng 12 quý của trang + QA hồ sơ v2. Giá trị:
                VERIFIED / PARTIAL / CONFLICT / MISSING / STALE
  dau_tu      ← Tầm soát (tam_soat.py): READY CHỈ khi CONFIRMED có hiệu lực; READY/danh sách giải ngân cũ của V3 → CONDITIONAL.
                Giá trị: NOT_READY / CONDITIONAL / READY / REJECTED
  vi_the      ← CHỈ sổ giả lập (state/so_gia_lap.json — sổ lệnh có NAV, phí, luật). Giá trị:
                NO_POSITION / HOLDING / CLOSED (đã đóng trong 30 ngày)
`luan_diem.trang_thai` = 'trong_port' KHÔNG còn được hiểu là vị thế; danh_muc.json là văn bản pitch lịch sử 28/10.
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


def tinh(ro: dict, luan: dict[str, dict], so_gl: dict, intel_rows: list[dict], danh_sach: dict, danh_muc: dict | None,
         funda: dict, qa_v2: dict[str, dict], hom_nay: date, pheu: dict | None = None, tam_soat: dict | None = None) -> dict:
    ro_set = set(ro.get('ma') or [])
    vt = so_gl.get('vi_the') or {}
    dong = {d['ma']: d for d in so_gl.get('da_dong') or [] if d.get('dong', '') >= (hom_nay - timedelta(days=DONG_GAN_DAY)).isoformat()}
    ngay_i = max((r.get('ngay') or '' for r in intel_rows), default='')
    wl = {r['ma']: r for r in intel_rows if r.get('ngay') == ngay_i}
    def _ma(xs):        # danh_sach_du.json lưu mã; gói build lưu dict {'ma': ...}
        return {(x.get('ma') if isinstance(x, dict) else x) for x in (xs or [])} - {None}
    gn = _ma(danh_sach.get('giai_ngan'))
    can_them = _ma(danh_sach.get('can_them'))
    pheu_tang = (pheu or {}).get('tang') or {}
    ds = sorted(ro_set | set(luan) | set(vt) | set(wl) | set(dong))
    out, mt = {}, []
    for ma in ds:
        t = luan.get(ma) or {}
        # --- nghiên cứu
        if ma in pheu_tang:
            nc = pheu_tang[ma]
        elif ma not in ro_set:
            nc = 'NGOAI_RO'
        elif t.get('trang_thai') == 'loai':
            nc = 'LOAI'             # = V3 đã loại; phễu V4 vẫn chấm lại mọi mã trong rổ (pheu_tang ghi đè ở trên)
        else:
            nc = 'THEO_DOI'
        # --- bằng chứng
        bc = doi_chieu_trang(ma, funda.get(ma))
        q2 = qa_v2.get(ma) or {}
        if q2.get('qa') == 'QA_PASS' and bc['trang_thai'] == 'PARTIAL':
            bc = dict(trang_thai='VERIFIED', chi_tiet=[f"hồ sơ v2 QA_PASS — {q2.get('so_verified')} số đối chiếu BCTC gốc có trang"] + bc['chi_tiet'])
        if not t:
            bc['chi_tiet'] = bc['chi_tiet'] + ['chưa có luận điểm']
        # --- đầu tư (V4: READY CHỈ khi Tầm soát CONFIRMED có hiệu lực; READY cũ của V3 hạ thành CONDITIONAL)
        r = wl.get(ma)
        ts = (tam_soat or {}).get(ma) or {}
        kl = ts.get('ket_luan')
        if kl == 'CONFIRMED':
            dt = 'READY'
        elif kl == 'REJECTED':
            dt = 'REJECTED'
        elif kl == 'CONDITIONAL' or (r and r.get('ready') and ma in gn) or ma in can_them or (r and r.get('review') not in (None, 'WEAKENED', 'BROKEN')):
            dt = 'CONDITIONAL'
        else:
            dt = 'NOT_READY'        # V3 'loai' / review WEAKENED không còn là REJECTED — REJECTED chỉ đến từ Tầm soát V4
        if r and r.get('ready') and ma in gn and kl != 'CONFIRMED':
            mt.append(dict(ma=ma, muc='P2', loai='v3_ready_chua_tam_soat',
                           mo_ta='V3 xếp READY + danh sách giải ngân, nhưng V4 chưa có Tầm soát CONFIRMED → đầu tư CONDITIONAL'))
        if kl == 'REJECTED':
            mt.append(dict(ma=ma, muc='P1', loai='tam_soat_bac_bo', mo_ta='Tầm soát REJECTED — luận điểm/hồ sơ cần review: '
                           + '; '.join(map(str, ts.get('phan_hoi_ho_so') or []))[:200]))
        if dt == 'READY' and bc['trang_thai'] in ('MISSING', 'CONFLICT', 'STALE'):
            dt = 'CONDITIONAL'
            mt.append(dict(ma=ma, muc='P0', loai='ready_thieu_bang_chung', mo_ta=f"READY nhưng bằng chứng {bc['trang_thai']} — hạ CONDITIONAL"))
        # --- vị thế (CHỈ sổ giả lập)
        if ma in vt:
            v = vt[ma]
            vi = dict(trang_thai='HOLDING', ngay_mo=v.get('ngay_mo'), cp=v.get('cp'), von=v.get('von'),
                      ty_trong_muc_tieu=v.get('ty_trong_muc_tieu'))
        elif ma in dong:
            vi = dict(trang_thai='CLOSED', ngay_dong=dong[ma].get('dong'), ly_do=dong[ma].get('ly_do'))
        else:
            vi = dict(trang_thai='NO_POSITION')
        out[ma] = dict(nghien_cuu=nc, bang_chung=bc['trang_thai'], bang_chung_chi_tiet=bc['chi_tiet'], doi_chieu=bc.get('doi_chieu'), dau_tu=dt, vi_the=vi,
                       trong_ro=ma in ro_set, luan_diem_cu=t.get('trang_thai'), tam_soat=kl,
                       v3=dict(watchlist=bool(r), ready=bool(r and r.get('ready')), giai_ngan=ma in gn))
        # --- mâu thuẫn giữa các sổ
        if t.get('trang_thai') == 'trong_port' and ma not in vt:
            mt.append(dict(ma=ma, muc='P1', loai='luan_diem_ghi_trong_port_nhung_so_khong_cam',
                           mo_ta='luận điểm ghi trong_port nhưng sổ giả lập không cầm' + (f" (đã đóng {dong[ma]['dong']}: {dong[ma]['ly_do']})" if ma in dong else '')))
        if ma in vt and ma not in ro_set:
            mt.append(dict(ma=ma, muc='P1', loai='cam_ngoai_ro', mo_ta=f"sổ giả lập cầm từ {vt[ma].get('ngay_mo')} nhưng mã KHÔNG thuộc rổ 120"))
        if ma in vt and bc['trang_thai'] == 'MISSING':
            mt.append(dict(ma=ma, muc='P1', loai='cam_khong_co_bctc', mo_ta='sổ giả lập cầm nhưng kho BCTC không có số'))
        if ma in vt and t.get('trang_thai') in ('theo_doi', 'nghien_cuu', None) and dt not in ('READY',):
            ld = next((l.get('ly_do') for l in reversed(so_gl.get('lenh') or []) if l.get('ma') == ma and l.get('loai') == 'MUA'), None)
            mt.append(dict(ma=ma, muc='P2', loai='cam_khi_chua_ready',
                           mo_ta=f"sổ giả lập cầm (luật 24–28/10: '{ld or '?'}') trong khi luận điểm '{t.get('trang_thai')}', đầu tư {dt}"))
    if isinstance(danh_muc, dict):
        for v in danh_muc.get('vi_tri') or []:
            m = (v or {}).get('ma')
            if m and m not in vt:
                mt.append(dict(ma=m, muc='P2', loai='danh_muc_pitch_cu', mo_ta=f"danh_muc.json (pitch {danh_muc.get('ngay')}) còn {m} {v.get('ty_trong')}% — sổ giả lập không cầm; danh_muc.json là văn bản lịch sử, không phải vị thế"))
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
    return dict(ngay=hom_nay.isoformat(), nguon=dict(vi_the='state/so_gia_lap.json', dau_tu=f'so_intel {ngay_i} + danh_sach_du',
                bang_chung='state/v4/facts + DATA.funda trang + ho_so_v2 QA', ro=f"ro_120 phiên bản {ro.get('phien_ban')}"),
                thong_ke=tk, mau_thuan=mt, ma=out)


def chay(**kw) -> dict:
    d = tinh(**kw)
    IO.wj(IO.STATE / 'trang_thai.json', d)
    return d
