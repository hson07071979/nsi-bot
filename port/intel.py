# -*- coding: utf-8 -*-
"""NSI Port Intelligence V3 — lớp nghiên cứu Universe → Candidate → Watchlist → Ready (12/11/2026).

NGUYÊN TẮC (đọc trước khi sửa):
  · Lớp này CHỈ ĐỌC kết quả các bước đã có (pool.py, danh_sach.py, luận điểm, hồ sơ, sổ học) rồi xếp lại thành
    một đường ống có giải thích. Nó KHÔNG đổi luật giải ngân (danh_sach.py, giai_ngan.py, sim.py), không đổi
    trọng số pool/nhận định, không ghi gì vào PROD hay nguyensoninvest.
  · READY ⊆ WATCHLIST ⊆ CANDIDATE. READY còn CHẶT HƠN danh sách GIẢI NGÂN cũ: mã phải nằm trong danh sách giải
    ngân cũ (được mua) VÀ không có issue P0 VÀ dữ liệu đủ tin cậy VÀ luận điểm không bị suy yếu/bác bỏ. 0 READY hợp lệ.
  · WATCHLIST tối đa 10 mã. Không ép đủ số.
  · Điểm chất lượng doanh nghiệp (chat_luong) là EXPERIMENTAL: chưa có mẫu ngoài mẫu đủ dài để chứng minh dự báo.
    Định giá "rẻ so với chính nó" KHÔNG cộng điểm vì chạy lùi của chính hệ (state/loc_quy_lui.json) cho IC âm ở
    60/120/250 phiên — chỉ hiện làm bối cảnh "giá đang ngầm trả cho kịch bản nào".
  · Mỗi mã có WHY_IN, WHY_NOT_READY, INVALIDATION, NEXT_CHECKPOINT, EVIDENCE_LEVEL, THESIS_VERSION, ASOF, nguồn.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

MO_HINH = 'intel-v0.1 (12/11/2026, EXPERIMENTAL)'
TOI_DA_WATCHLIST = 10
NGAY_DU_LIEU_CU = 4            # asof cũ hơn số ngày lịch này so với ngày chạy → dữ liệu STALE (chặn READY)
# Kết quả R52 (CI, nhánh @00eb282, 12/11/2026 — NSI_PORT_INTELLIGENCE_V3/evidence/r52_intel_wf.json). Cổng ghi trước khi chạy:
# kỳ 120 phiên, IC dương ≥ 2/3 năm ∧ IC TB > 0 ∧ t không chồng ≥ 2. Kết quả: 6/7 năm, IC 0,051, t 0,84 → TRƯỢT.
R52 = dict(ket_luan='TRƯỢT', ky='120 phiên', ic_tb=0.0511, nam_ic_duong='6/7', t_khong_chong=0.84,
           ghi_chu='phần tăng trưởng (LN 4 quý, doanh thu) IC ≤ 0; top 10 thua cả rổ 2025 (−5,2) và 2026 (−6,3 điểm %); '
                   'R52b (CI #19 @4040a9e, 12/11): riêng phi tài chính cổng trượt rõ hơn (IC dương 4/7 năm, IC 0,026, t 0,33); '
                   'phần tiền/lãi phi tài chính chỉ còn t 1,47 (60p) / 0,91 (120p) / −0,09 (250p) → tín hiệu cũ chủ yếu là hiệu ứng nhóm tài chính',
           hanh_dong='chỉ mô tả; 12/11 anh Sơn chọn tạm dùng công thức B (không dùng điểm chất lượng để xếp hạng); R52b củng cố B — đổi chính thức cần anh Sơn quyết')
# Công thức ưu tiên WATCHLIST đang dùng. 12/11/2026 17h: anh Sơn chọn TẠM DÙNG B (bỏ điểm chất lượng đã trượt R52) trong lúc
# chờ R52b. Quay về công thức cũ: đổi 'B' → 'A' (một dòng). Không ảnh hưởng luật giải ngân / READY / PROD.
CONG_THUC_UU_TIEN = 'B'
# 14/11/2026: mã có sổ bằng chứng v2 thì QA hồ sơ lấy từ đó (port/ho_so_v2.py — máy chỉ hạ, không nâng). False = quay về rubric cũ.
DUNG_HO_SO_V2 = True
PHIEN_BAN_XEP_HANG = dict(A='uu_tien-A (0,6 chất lượng + 0,4 pitch − 10 P0)', B='uu_tien-B (pitch − 10 P0, từ 12/11/2026)',
                          C='uu_tien-C (chất lượng rút gọn)')


def phien_ban_xep_hang(k: str | None = None) -> str:
    return PHIEN_BAN_XEP_HANG[k or CONG_THUC_UU_TIEN]


def cong_thuc_cua_dong(r: dict) -> str:
    """Sổ intel ghi trước 12/11/2026 17h không có trường công thức: khi đó chỉ có công thức A → coi là A (không sửa dòng cũ)."""
    return r.get('cong_thuc_uu_tien') or 'A'
PHI_KHU_HOI = 0.40             # % phí mua 0,15 + bán 0,25 (đúng sim.py) — trừ khi chấm hiệu quả

NHOM = (('ngan_hang', ('Ngân hàng',)), ('chung_khoan', ('Dịch vụ tài chính',)), ('bao_hiem', ('Bảo hiểm',)),
        ('bds', ('Bất động sản',)))
TEN_NHOM = dict(ngan_hang='Ngân hàng', chung_khoan='Chứng khoán', bao_hiem='Bảo hiểm', bds='Bất động sản',
                san_xuat='Sản xuất / dịch vụ')
# Chỉ tiêu bắt buộc theo bản chất kinh tế ngành. 'co' = dữ liệu hệ đang có; 'thieu' = phải đọc BCTC gốc / thuyết minh.
CHI_TIEU_NGANH = dict(
    ngan_hang=dict(co=['LNST 4 quý', 'tổng thu nhập hoạt động 4 quý', 'ROE', 'P/B so với chính nó'],
                   thieu=['NIM', 'CASA', 'chi phí vốn (COF)', 'nợ xấu nhóm 3–5 + nhóm 2', 'bao phủ nợ xấu (LLR)',
                          'tăng trưởng tín dụng vs hạn mức', 'CAR', 'trái phiếu DN nắm giữ']),
    chung_khoan=dict(co=['LNST 4 quý', 'doanh thu hoạt động', 'ROE'],
                     thieu=['dư nợ ký quỹ / vốn chủ', 'lãi FVTPL đã thực hiện vs đánh giá lại', 'chi phí vốn vay',
                            'thị phần môi giới', 'danh mục tự doanh theo loại']),
    bao_hiem=dict(co=['LNST 4 quý', 'doanh thu', 'ROE'],
                  thieu=['phí bảo hiểm gốc', 'tỷ lệ bồi thường', 'tỷ lệ kết hợp', 'lợi suất đầu tư']),
    bds=dict(co=['LNST 4 quý (lổn nhổn theo bàn giao)', 'tiền từ kinh doanh 12 tháng', 'ROE', 'P/B'],
             thieu=['doanh số bán (presales)', 'người mua trả tiền trước', 'tồn kho theo dự án', 'tiến độ pháp lý',
                    'lịch đáo hạn trái phiếu', 'quỹ đất sạch']),
    san_xuat=dict(co=['doanh thu & LNST 4 quý', 'ROE', 'tiền từ kinh doanh 12 tháng', 'cờ lãi bất thường'],
                  thieu=['biên gộp theo mảng', 'capex & tiến độ công suất mới', 'CFO − capex (FCF)', 'nợ vay ròng/EBITDA',
                         'vòng quay vốn lưu động']),
)


def nhom_nganh(sector: str | None) -> str:
    s = (sector or '').lower()
    for k, ks in NHOM:
        if any(x.lower() in s for x in ks):
            return k
    return 'san_xuat'


def _num(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and x == x else None


def _qk(q):
    try:
        qq, yy = str(q)[1:].split('/')
        y = int(yy)
        return (y + 2000 if y < 100 else y, int(qq))
    except (ValueError, AttributeError, TypeError):
        return None


def _s4(a, off=0):
    a = list(a or [])
    v = a[len(a) - 4 - off:len(a) - off] if len(a) >= 4 + off else []
    return sum(v) if len(v) == 4 and all(_num(x) is not None for x in v) else None


def _yoy4(a):
    a1, a0 = _s4(a, 0), _s4(a, 4)
    if a1 is None or a0 is None:
        return None
    if a0 <= 0:
        return None
    return round((a1 / a0 - 1) * 100, 1)


def _med(a, lo, hi):
    v = sorted(x for x in (a or []) if _num(x) is not None and lo < x < hi)
    return v[len(v) // 2] if len(v) >= 4 else None


# ---------------------------------------------------------------- 1. cơ bản theo ngành
def co_ban(f: dict | None, lk: dict | None, nhom: str) -> dict:
    """Số cơ bản từ chuỗi 12 quý (trang NSI hoặc luồng cơ bản) + bảng tra cứu bot. Không bịa số: thiếu thì None."""
    f, lk = f or {}, lk or {}
    q = f.get('q') or []
    np_, rev, roe, ny = f.get('np') or [], f.get('rev') or [], f.get('roe') or [], f.get('ny') or []
    tim = [x for x in (f.get('tim') or [])[-4:] if x is not None]
    n4, n4_truoc = _s4(np_), _s4(np_, 4)
    cfo = _num(lk.get('cfo_ty'))
    roe_l = next((x for x in reversed(roe) if _num(x) is not None), None)
    roe_4 = roe[-5] if len(roe) >= 5 and _num(roe[-5]) is not None else None
    ny4 = [x for x in ny[-4:] if _num(x) is not None]
    pe, pb = next((x for x in reversed(f.get('pe') or []) if _num(x) is not None), None), \
        next((x for x in reversed(f.get('pb') or []) if _num(x) is not None), None)
    pe_tv, pb_tv = _med(f.get('pe'), 0, 200), _med(f.get('pb'), 0, 50)
    out = dict(quy=q[-1] if q else None, so_quy=len(q), np4=None if n4 is None else round(n4, 1),
               np4_truoc=None if n4_truoc is None else round(n4_truoc, 1), np4_yoy=_yoy4(np_), rev4_yoy=_yoy4(rev),
               quy_tang=sum(1 for x in ny4 if x > 0), quy_co_so=len(ny4), roe=roe_l,
               roe_doi=None if roe_l is None or roe_4 is None else round(roe_l - roe_4, 1),
               lai_bat_thuong_4q=sum(1 for x in tim if x), cfo_12t=cfo,
               # ngân hàng/CK/bảo hiểm: tiền từ kinh doanh phản ánh huy động/cho vay, không đo chất lượng lãi → bỏ
               cfo_tren_ln=(round(cfo / n4, 2) if (cfo is not None and n4 and n4 > 0) else None)
               if nhom == 'san_xuat' or nhom == 'bds' else None,
               chan_bot=lk.get('block'), pe=pe, pb=pb,
               pe_rel=round(pe / pe_tv, 2) if pe and pe_tv and pe > 0 else None,
               pb_rel=round(pb / pb_tv, 2) if pb and pb_tv else None)
    out['loai_tang_truong'] = loai_tang_truong(out, nhom)
    return out


def loai_tang_truong(c: dict, nhom: str) -> dict:
    """Phân biệt tăng trưởng thật / phục hồi chu kỳ / lãi bất thường / suy giảm. Câu nào cũng chỉ ra số dùng."""
    g, r, np4, tr = c.get('np4_yoy'), c.get('rev4_yoy'), c.get('np4'), c.get('np4_truoc')
    tc = nhom in ('ngan_hang', 'chung_khoan', 'bao_hiem')
    if np4 is None or tr is None:
        return dict(nhan='THIẾU DỮ LIỆU', cau=f"chưa đủ 8 quý lợi nhuận ({c.get('so_quy')} quý)")
    if c.get('lai_bat_thuong_4q'):
        return dict(nhan='LÃI BẤT THƯỜNG', cau=f"{c['lai_bat_thuong_4q']}/4 quý gần nhất có cờ lãi bất thường của bot — "
                                                 'phải tách lõi bằng BCTC trước khi tin tăng trưởng')
    if tr <= 0 < np4:
        return dict(nhan='PHỤC HỒI CHU KỲ', cau=f'LN 4 quý từ {tr:,.0f} → {np4:,.0f} tỷ (từ lỗ/0 sang lãi) — phục hồi, '
                                                 'chưa phải tăng trưởng bền'.replace(',', '.'))
    if g is None:
        return dict(nhan='THIẾU DỮ LIỆU', cau='không tính được tăng trưởng 4 quý')
    if g < 0:
        return dict(nhan='SUY GIẢM', cau=f'LN 4 quý {g:+.1f}% so 4 quý trước')
    cfo_ok = tc or (c.get('cfo_tren_ln') is not None and c['cfo_tren_ln'] >= 0.5)
    doanh_thu_ok = tc or (r is not None and r > 0)
    if g >= 10 and doanh_thu_ok and cfo_ok and c.get('quy_tang', 0) >= 3:
        return dict(nhan='TĂNG TRƯỞNG THỰC', cau=f'LN 4 quý {g:+.1f}%, doanh thu {r if r is not None else "—"}%, '
                                                    f"{c['quy_tang']}/4 quý tăng cùng kỳ"
                                                    + ('' if tc else f", tiền KD/LN {c.get('cfo_tren_ln')}"))
    ly = []
    if not doanh_thu_ok:
        ly.append('doanh thu 4 quý không tăng — lợi nhuận đến từ biên/chi phí/khoản khác')
    if not cfo_ok:
        ly.append(f"tiền từ kinh doanh chưa theo kịp lãi (tiền KD/LN {c.get('cfo_tren_ln')})")
    if c.get('quy_tang', 0) < 3:
        ly.append(f"chỉ {c.get('quy_tang')}/4 quý tăng cùng kỳ")
    return dict(nhan='TĂNG CHƯA CHẮC', cau=f'LN 4 quý {g:+.1f}%; ' + '; '.join(ly or ['tăng < 10%']))


def chat_luong(c: dict, nhom: str) -> dict:
    """Điểm chất lượng 0–100 theo ngành (EXPERIMENTAL). Tăng trưởng 40 · chất lượng lợi nhuận 40 · an toàn 20.
    Không cộng điểm cho 'rẻ so với chính nó' (IC âm trong chạy lùi của hệ)."""
    p = {}
    g, r = c.get('np4_yoy'), c.get('rev4_yoy')
    tc = nhom in ('ngan_hang', 'chung_khoan', 'bao_hiem')
    # tăng trưởng (40): LN 4 quý 20 + đều đặn 10 + doanh thu 10 (BĐS: lợi nhuận theo bàn giao → đều đặn ít ý nghĩa)
    p['ln_4q'] = 0 if g is None else (20 if g >= 25 else 15 if g >= 15 else 10 if g >= 5 else 4 if g >= 0 else 0)
    if c.get('loai_tang_truong', {}).get('nhan') == 'PHỤC HỒI CHU KỲ':
        p['ln_4q'] = 8
    p['deu_dan'] = 0 if not c.get('quy_co_so') else round(10 * c.get('quy_tang', 0) / 4) if nhom != 'bds' else 5
    p['doanh_thu'] = 0 if r is None else (10 if r >= 15 else 7 if r >= 5 else 3 if r >= 0 else 0)
    # chất lượng lợi nhuận (40): ROE 20 + xu hướng ROE 5 + tiền/lãi 15 (tài chính: thay bằng không có lãi bất thường)
    roe = c.get('roe')
    nguong_roe = (18, 14, 10) if nhom == 'ngan_hang' else (15, 12, 8)
    p['roe'] = 0 if roe is None else (20 if roe >= nguong_roe[0] else 14 if roe >= nguong_roe[1] else 7 if roe >= nguong_roe[2] else 0)
    p['roe_xu_huong'] = 0 if c.get('roe_doi') is None else (5 if c['roe_doi'] >= 0 else 2 if c['roe_doi'] >= -2 else 0)
    if tc:
        p['tien_hoac_sach'] = 0 if c.get('lai_bat_thuong_4q') else 15
    else:
        k = c.get('cfo_tren_ln')
        p['tien_hoac_sach'] = 0 if k is None else (15 if k >= 1.0 else 10 if k >= 0.7 else 5 if k >= 0.3 else 0)
        if c.get('lai_bat_thuong_4q'):
            p['tien_hoac_sach'] = max(0, p['tien_hoac_sach'] - 8)
    # an toàn (20): cổng rủi ro CFO/ICR của bot + tiền KD 12 tháng (không áp cho tài chính)
    chan = str(c.get('chan_bot') or '')
    p['an_toan'] = 0 if chan.startswith(('CFO', 'ICR')) else (20 if tc or (c.get('cfo_12t') or 0) > 0 else 8)
    tong = int(sum(p.values()))
    du = sum(1 for k in ('np4_yoy', 'rev4_yoy', 'roe') if c.get(k) is not None) + (1 if (tc or c.get('cfo_12t') is not None) else 0)
    return dict(tong=tong, phan=p, do_phu=f'{du}/4 chỉ tiêu có số',
                trang_thai=f"EXPERIMENTAL — R52 {R52['ket_luan']} cổng ngoài mẫu (t {R52['t_khong_chong']}): chỉ để mô tả")


# ---------------------------------------------------------------- 2. luận điểm: phiên bản, review, issue
def phien_ban_luan(t: dict) -> str:
    s = json.dumps(t, ensure_ascii=False, sort_keys=True)
    return f"{t.get('cap_nhat') or t.get('ngay_mo') or '?'}#{hashlib.sha1(s.encode('utf-8')).hexdigest()[:8]}"


def review_quy(x: dict, quy_moi: str | None, c: dict, gia: float | None, nhom: str = 'san_xuat') -> dict:
    """Trạng thái luận điểm theo bằng chứng code chấm được. Không tự đổi thành VERIFIED, không mở khóa mua."""
    t = x.get('luan') or {}
    kc = x.get('kiem_chung') or []
    dong = [k for k in kc if k.get('trang_thai') == 'dong']
    sai = [k for k in dong if k.get('ket_qua') == 'SAI']
    dung = [k for k in dong if k.get('ket_qua') in ('ĐÚNG', 'ĐẠT')]
    stop = _num(t.get('vo_hieu_gia'))
    ly, cau_hoi = [], []
    if stop and gia and gia <= stop:
        st = 'INVALIDATED'
        ly.append(f'giá {gia} ≤ giá vô hiệu {stop}')
    elif len(sai) >= 2:
        st = 'INVALIDATED'
        ly.append('≥ 2 mốc kiểm chứng SAI: ' + ', '.join(f"{k.get('id')} ({k.get('gia_tri')})" for k in sai))
    elif sai:
        st = 'WEAKENED'
        ly.append('mốc SAI: ' + ', '.join(f"{k.get('id')} {k.get('noi_dung', '')[:80]} → {k.get('gia_tri')}" for k in sai))
    elif dung and not sai:
        st = 'STRENGTHENED'
        ly.append('mốc ĐÚNG: ' + ', '.join(str(k.get('id')) for k in dung))
    else:
        st = 'THESIS_INTACT'
    a, b = _qk(t.get('quy_bctc')), _qk(quy_moi)
    tu_gia_han = (x.get('quy_tu_dong') or {}).get('trang_thai') == 'tu_gia_han'
    if tu_gia_han:
        ly.append(f"máy tự gia hạn sang {quy_moi} (quy_tu_dong: không mốc nào đổi) — chưa phải người review")
    if b and (not a or a < b) and st in ('THESIS_INTACT', 'STRENGTHENED') and not tu_gia_han:
        st = 'NEEDS_EVIDENCE'
        ly.append(f"luận điểm đọc tới {t.get('quy_bctc') or '?'}, đã có BCTC {quy_moi} — chưa đối chiếu")
    lt = (c.get('loai_tang_truong') or {}).get('nhan')
    if t.get('chieu') == 'tang' and lt in ('SUY GIẢM', 'LÃI BẤT THƯỜNG'):
        cau_hoi.append(f'Luận điểm tăng nhưng số 4 quý cho thấy {lt}: {(c.get("loai_tang_truong") or {}).get("cau")}. '
                       'Đâu là bằng chứng lợi nhuận lõi sẽ quay lại?')
        if st in ('THESIS_INTACT', 'STRENGTHENED'):
            st = 'WEAKENED'
    if c.get('cfo_tren_ln') is not None and c['cfo_tren_ln'] < 0.3 and nhom == 'san_xuat':
        cau_hoi.append('Lãi chưa thành tiền (tiền KD/LN < 0,3): phải thu, tồn kho hay người mua trả trước đổi thế nào?')
    for k in kc:
        if k.get('trang_thai') == 'mo' and k.get('loai') == 'funda':
            cau_hoi.append(f"Mốc {k.get('id')} ({k.get('quy')}): {k.get('noi_dung', '')[:120]}")
    # 12/11/2026 phiên 2 (P1-T4): máy tự gia hạn mà luận điểm vẫn ghi quý cũ = CHƯA ai đọc BCTC quý mới
    return dict(trang_thai=st, ly_do=ly, cau_hoi=cau_hoi[:6], so_moc_dong=len(dong), so_moc_sai=len(sai),
                so_moc_dung=len(dung), tu_gia_han_chua_doc=bool(tu_gia_han and b and (not a or a < b)))


TU_SU_KIEN = ('trái phiếu', 'phát hành', 'pha loãng', 'thoái vốn', 'khởi tố', 'thanh tra', 'điều tra', 'chậm tiến độ',
              'đình chỉ', 'thu hồi', 'sáp nhập', 'chuyển nhượng', 'cổ đông lớn', 'kiểm toán', 'ngoại trừ', 'vi phạm')


def su_kien_trong_yeu(hs: dict) -> list[str]:
    """Chủ đề NSI Tin nhắc TRỰC TIẾP mã (10 ngày gần nhất) có từ khóa sự kiện trọng yếu → trigger review sớm.
    Chỉ tạo issue để người review, không đổi kết luận."""
    out = []
    for b in (((hs or {}).get('may') or {}).get('tin') or {}).get('bang_chung') or []:
        if not isinstance(b, dict) or b.get('muc') != 'mã':
            continue
        td = str(b.get('tieu_de') or '')
        if any(k in td.lower() for k in TU_SU_KIEN):
            out.append(f"{b.get('ngay')}: {td[:90]}" + (' (nội bộ)' if b.get('noi_bo') else ''))
    return out


def issues_ma(x: dict, c: dict, rv: dict, du_lieu: dict, ho_so_co: bool, qa: str | None, bc: dict | None = None) -> list[dict]:
    """Issue P0 (chặn READY) / P1 / P2 cho từng mã. Mỗi issue có bằng chứng và phép thử đóng."""
    t, hs = x.get('luan') or {}, x.get('ho_so') or {}
    out = []

    def add(muc, ma_loi, cau, dong):
        out.append(dict(muc=muc, id=ma_loi, cau=cau, dong_khi=dong))
    if not du_lieu.get('ok'):
        add('P0', 'DATA', 'dữ liệu không đủ tin cậy: ' + '; '.join(du_lieu.get('ly_do') or []),
            'lượt chạy có funda_raw2.json + port_gia.npz và asof mới')
    if rv['trang_thai'] == 'INVALIDATED':
        add('P0', 'THESIS_INVALIDATED', '; '.join(rv['ly_do']), 'viết lại luận điểm hoặc chuyển trạng thái loai')
    if (x.get('quy_tu_dong') or {}).get('trang_thai') == 'can_review':
        add('P0', 'QUARTER_REVIEW', 'quý mới làm đổi câu chuyện, chưa review', 'review quý xong, cập nhật quy_bctc')
    if rv['trang_thai'] == 'WEAKENED':
        add('P1', 'THESIS_WEAKENED', '; '.join(rv['ly_do']) or 'số 4 quý ngược chiều luận điểm', 'trả lời câu hỏi phản biện')
    if rv['trang_thai'] == 'NEEDS_EVIDENCE':
        add('P1', 'STALE_THESIS', '; '.join(rv['ly_do']), 'cập nhật quy_bctc sau khi đọc BCTC quý mới')
    if rv.get('tu_gia_han_chua_doc'):
        # Tự gia hạn không được thay cho người review: giữ trạng thái luận điểm nhưng trần bằng chứng ở mức C (không READY).
        add('P1', 'AUTO_EXTENDED', 'máy tự gia hạn sang quý mới, luận điểm vẫn ghi quý cũ — chưa ai đối chiếu BCTC quý mới',
            'người review đọc BCTC quý mới rồi cập nhật quy_bctc')
    if hs.get('chua_tra_loi'):
        add('P1', 'MACHINE_DISSENT', 'máy nói ngược chưa được trả lời: ' + ', '.join(hs['chua_tra_loi']),
            'ghi phan_bien_may.<máy> trong luận điểm')
    if not ho_so_co:
        add('P1', 'NO_PROFILE', 'chưa có hồ sơ doanh nghiệp', 'có port/ho_so/<mã>.json')
    elif qa and qa != 'QA_PASS':
        ly = '; '.join((bc or {}).get('ly_do') or [])
        add('P1', 'PROFILE_QA', f'hồ sơ chưa đạt QA ({qa})' + (f' — {ly}' if ly else ''),
            'đủ số VERIFIED từ BCTC gốc + người duyệt đặt QA_PASS' if bc else 'hồ sơ qua rubric AUDIT_HO_SO')
    su_kien = su_kien_trong_yeu(hs)
    if su_kien:
        add('P1', 'EVENT_REVIEW', 'sự kiện trọng yếu trong tin theo mã: ' + ' | '.join(su_kien[:3]),
            'review luận điểm theo sự kiện, ghi phan_bien_may.tin hoặc cập nhật vo_hieu')
    if not str(t.get('vo_hieu') or '').strip():
        add('P1', 'NO_INVALIDATION', 'thiếu điều kiện vô hiệu bằng sự kiện', 'ghi vo_hieu')
    if not any(k.get('loai') == 'funda' for k in t.get('kiem_chung') or []):
        add('P1', 'NO_FUNDA_CHECKPOINT', 'không có mốc BCTC để code chấm', 'thêm kiem_chung loai funda')
    if (c.get('loai_tang_truong') or {}).get('nhan') == 'THIẾU DỮ LIỆU':
        add('P2', 'FUNDA_GAP', (c.get('loai_tang_truong') or {}).get('cau'), 'đủ 8 quý số liệu')
    return out


def muc_bang_chung(x: dict, issues: list[dict], du_lieu_ok: bool, qa: str | None) -> str:
    """A: dữ liệu đủ + hồ sơ QA_PASS + có mốc ĐÚNG + không P0/P1 · B: dữ liệu đủ, luận điểm đủ khung, không P0 ·
    C: thiếu bằng chứng một phần · D: dữ liệu lỗi / bác bỏ."""
    p0 = any(i['muc'] == 'P0' for i in issues)
    p1 = any(i['muc'] == 'P1' for i in issues)
    if p0 or not du_lieu_ok:
        return 'D'
    if not p1 and qa == 'QA_PASS' and any(k.get('ket_qua') in ('ĐÚNG', 'ĐẠT') for k in x.get('kiem_chung') or []):
        return 'A'
    if not (x.get('thieu') or []) and not p1:
        return 'B'
    return 'C'


def moc_tiep(x: dict, quy_moi: str | None) -> str:
    kc = [k for k in x.get('kiem_chung') or [] if k.get('trang_thai') == 'mo']
    kc.sort(key=lambda k: _qk(k.get('quy')) or (9999, 9))
    if kc:
        k = kc[0]
        return f"{k.get('id')} · {k.get('quy') or str(k.get('han_phien', '')) + ' phiên'}: {str(k.get('noi_dung') or '')[:110]}"
    b = _qk(quy_moi)
    if b:
        y, q = (b[0] + (b[1] == 4), b[1] % 4 + 1)
        return f'BCTC Q{q}/{str(y)[2:]} (chưa có mốc chấm được — cần thêm kiem_chung)'
    return 'chưa có mốc'


# ---------------------------------------------------------------- 3. đường ống
def kiem_du_lieu(bundle: dict, hom_nay: str) -> dict:
    """Dữ liệu có đủ tin cậy để READY không. Thiếu cache BCTC/giá dài → hệ tự lùi về dữ liệu trang (vẫn chạy được
    nhưng 4 điều kiện + chạy lùi không đo được) → chặn READY, không chặn WATCHLIST."""
    ly = []
    nm = bundle.get('nguon_moi') or {}
    if 'funda_raw2' not in str(nm.get('bctc') or ''):
        ly.append('không có BCTC từng dòng (funda_raw2.json) — đang dùng 12 quý của trang')
    if 'port_gia.npz' not in str(nm.get('gia_nhan_dinh') or ''):
        ly.append('không có giá dài (port_gia.npz) — 4 điều kiện b/d và chạy lùi không đo được')
    asof = str(bundle.get('asof') or '')
    try:
        from datetime import date
        tre = (date.fromisoformat(hom_nay[:10]) - date.fromisoformat(asof[:10])).days
    except ValueError:
        tre = None
    if tre is None or tre > NGAY_DU_LIEU_CU:
        ly.append(f'dữ liệu PROD asof {asof or "?"} cũ {tre} ngày so với {hom_nay[:10]}')
    return dict(ok=not ly, ly_do=ly, asof=asof, tre_ngay=tre)


def chay(bundle: dict, D: dict, root: Path, hom_nay: str, qa_ho_so: dict | None = None, ho_so_v2: dict | None = None) -> dict:
    lk, fu = D.get('lookup') or {}, D.get('funda') or {}
    qa_ho_so = qa_ho_so or {}
    du_lieu = kiem_du_lieu(bundle, hom_nay)
    ds = bundle.get('danh_sach') or {}
    pool = bundle.get('pool') or {}
    pool_by = {r['ma']: r for r in pool.get('bang') or []}
    qx = {}
    for k in ('giai_ngan', 'can_them', 'giu_khong_mua', 'loai'):
        for r in ds.get(k) or []:
            qx[r['ma']] = dict(nhom_ds=k, duoc_mua=r.get('duoc_mua'), vi_sao=r.get('vi_sao'),
                               quy_tu_dong=r.get('quy_tu_dong'), bon_dk=r.get('bon_dk'))
    giai_ngan_cu = {r['ma'] for r in ds.get('giai_ngan') or [] if r.get('duoc_mua')}
    ho_so_co = set()
    for p in (root / 'ho_so').glob('*.json'):
        ho_so_co.add(p.stem.upper())
    quy_moi = None
    for s in fu.values():
        q = _qk((s.get('q') or [None])[-1])
        if q and (quy_moi is None or q > quy_moi):
            quy_moi = q
    quy_moi_s = f'Q{quy_moi[1]}/{str(quy_moi[0])[2:]}' if quy_moi else None

    uni = [s for s, x in lk.items() if x.get('inuni')]
    ung = []
    for x in bundle.get('luan_diem') or []:
        t = x['luan']
        sym = t['ma']
        tt = t.get('trang_thai')
        if tt in ('loai', 'dong'):
            continue
        nh = nhom_nganh((lk.get(sym) or {}).get('sector'))
        c = co_ban(fu.get(sym), lk.get(sym), nh)
        cl = chat_luong(c, nh)
        x2 = dict(x, quy_tu_dong=(qx.get(sym) or {}).get('quy_tu_dong'))
        rv = review_quy(x2, quy_moi_s, c, x.get('gia'), nh)
        qa = qa_ho_so.get(sym)
        bc = None
        if DUNG_HO_SO_V2 and ho_so_v2 and sym in ho_so_v2:
            try:
                import ho_so_v2 as HV
                bc = HV.danh_gia(ho_so_v2[sym], quy_moi_s)
                bc['qa_rubric_cu'] = qa
                qa = bc['qa']
            except Exception as e:  # noqa: BLE001 — sổ v2 hỏng thì giữ rubric cũ, không chặn
                bc = dict(loi=repr(e)[:200])
        iss = issues_ma(x2, c, rv, du_lieu, sym in ho_so_co, qa, bc)
        ev = muc_bang_chung(x, iss, du_lieu['ok'], qa)
        pd = t.get('pitch_diem') or {}
        diem_pitch = _num(pd.get('tong'))
        n_p0 = sum(1 for i in iss if i['muc'] == 'P0')
        uu_tien_a = round(0.6 * cl['tong'] + 0.4 * (diem_pitch or 0) - 10 * n_p0, 1)
        uu_tien = round((diem_pitch or 0) - 10 * n_p0, 1) if CONG_THUC_UU_TIEN == 'B' else uu_tien_a
        ly_vao = []
        if tt == 'trong_port':
            ly_vao.append('đang trong danh mục port')
        lt = c['loai_tang_truong']
        ly_vao.append(f"{lt['nhan']}: {lt['cau']}")
        ly_vao.append(f"chất lượng {cl['tong']}/100 — chỉ mô tả, R52 trượt, không dùng xếp hạng ({TEN_NHOM[nh]}, {cl['do_phu']})")
        if diem_pitch is not None:
            ly_vao.append(f"pitch 70/30: {diem_pitch:g} — {pd.get('ket_luan') or 'chưa kết luận'}")
        if sym in pool_by and pool_by[sym].get('dat'):
            ly_vao.append('qua lọc nền thấp/nền chặt của pool tuần')
        ung.append(dict(
            ma=sym, ten=(lk.get(sym) or {}).get('name'), nganh=(lk.get(sym) or {}).get('sector'), nhom=nh,
            trang_thai_luan=tt, chieu=t.get('chieu'), gia=x.get('gia'), co_ban=c, chat_luong=cl,
            dinh_gia_nguoc=dict(pe=c.get('pe'), pb=c.get('pb'), pe_rel=c.get('pe_rel'), pb_rel=c.get('pb_rel'),
                                gia_ngam=str(((pd.get('gia_sai') or {}).get('ky_vong_ngam')) or '') or None,
                                ghi_chu='bối cảnh, không cộng điểm (IC âm trong chạy lùi loc_quy_lui)'),
            chi_tieu_nganh=CHI_TIEU_NGANH[nh], review=rv, issues=iss, evidence_level=ev,
            thesis_version=phien_ban_luan(t), asof=bundle.get('asof'), uu_tien=uu_tien, uu_tien_a=uu_tien_a, qa_ho_so=qa, bang_chung_ho_so=bc, diem_pitch=diem_pitch,
            WHY_IN=ly_vao, INVALIDATION=str(t.get('vo_hieu') or '') or None,
            NEXT_CHECKPOINT=moc_tiep(x, quy_moi_s),
            thesis_1_cau=str(t.get('pitch') or '')[:260] or None,
            bull=[str(b)[:200] for b in (t.get('bull') or [])[:3]], bear=[str(b)[:200] for b in (t.get('bear') or [])[:3]],
            chuoi={k: (fu.get(sym) or {}).get(k) for k in ('q', 'rev', 'np', 'ry', 'ny', 'roe', 'pe', 'pb', 'tim')},
            catalyst=t.get('the_catalyst') or None, kiem_chung=x.get('kiem_chung') or [],
            danh_sach_cu=qx.get(sym), nguon=dict(
                luan_diem=f'port-data:port/luan_diem/{sym}.json', ho_so=f'port-data:port/ho_so/{sym}.json' if sym in ho_so_co else None,
                so_lieu=f"nguyensoninvest index.html DATA.funda[{sym}] (12 quý, asof {bundle.get('asof')})",
                tra_cuu=f'DATA.lookup[{sym}] (cfo_ty, block, tim)')))
    ung.sort(key=lambda r: (-r['uu_tien'], r['ma']))
    # WATCHLIST: luận điểm đang chạy (trong_port/nghien_cuu) được ưu tiên giữ chỗ, rồi theo điểm ưu tiên. ≤ 10.
    giu = [r for r in ung if r['trang_thai_luan'] in ('trong_port', 'nghien_cuu')]
    con = [r for r in ung if r not in giu]
    wl = (giu + con)[:TOI_DA_WATCHLIST]
    wl_set = {r['ma'] for r in wl}
    # Đồng hạng (12/11): điểm bằng nhau trong cùng nhóm (giữ chỗ / không) là ĐỒNG HẠNG — thứ tự A–Z chỉ để máy ổn định,
    # không phải lợi thế. Mã vào WATCHLIST chỉ nhờ A–Z (có mã đồng hạng bị đẩy ra) → không được READY.
    nhom_giu = {r['ma'] for r in giu}
    for r in ung:
        cung = [x['ma'] for x in ung if x is not r and x['uu_tien'] == r['uu_tien'] and ((x['ma'] in nhom_giu) == (r['ma'] in nhom_giu))]
        r['dong_hang_voi'] = cung
        r['vao_nho_hoa_diem'] = r['ma'] in wl_set and any(m not in wl_set for m in cung)
        r['ra_do_hoa_diem'] = r['ma'] not in wl_set and any(m in wl_set for m in cung)
    # Điều kiện READY tính cho MỌI ứng viên (không chỉ WATCHLIST) để thấy mã đủ điều kiện bị công thức đẩy khỏi top 10.
    for r in ung:
        chan = []
        if r['ma'] not in giai_ngan_cu:
            chan.append('chưa nằm trong danh sách GIẢI NGÂN của luật hiện hành (danh_sach.py): '
                        + str(((r.get('danh_sach_cu') or {}).get('vi_sao')) or 'không có trong danh sách')[:220])
        p0 = [i for i in r['issues'] if i['muc'] == 'P0']
        if p0:
            chan.append('còn P0: ' + '; '.join(i['id'] for i in p0))
        if r['review']['trang_thai'] in ('WEAKENED', 'INVALIDATED'):
            chan.append(f"luận điểm {r['review']['trang_thai']}")
        if r['evidence_level'] not in ('A', 'B'):
            chan.append(f"bằng chứng mức {r['evidence_level']} (cần A/B)")
        r['dk_ready_ngoai_thu_hang'] = list(chan)          # mọi điều kiện trừ "có trong WATCHLIST"
        if r['vao_nho_hoa_diem']:
            chan.append('vào WATCHLIST chỉ nhờ thứ tự A–Z khi đồng hạng với ' + ', '.join(m for m in r['dong_hang_voi'] if m not in wl_set)
                        + ' — chưa có tiêu chí phụ đã kiểm chứng')
        r['WHY_NOT_READY'] = chan
    ready = []
    for k, r in enumerate(wl, 1):
        r['thu_tu'] = k
        r['ready'] = not r['WHY_NOT_READY']
        if r['ready']:
            ready.append(r['ma'])
    du_dk_ngoai_wl = [dict(ma=r['ma'], uu_tien=r['uu_tien'], uu_tien_a=r['uu_tien_a'], dong_hang_voi=r['dong_hang_voi'],
                           canh_bao='đủ mọi điều kiện READY nhưng nằm ngoài top 10 theo công thức ' + CONG_THUC_UU_TIEN)
                      for r in ung if r['ma'] not in wl_set and not r['dk_ready_ngoai_thu_hang']]
    for r in ung:
        if r['ma'] not in wl_set:
            r.pop('WHY_NOT_READY', None)
    pa = phuong_an_xep_hang(ung)
    ngoai = [dict(ma=r['ma'], uu_tien=r['uu_tien'], dong_hang_voi=r['dong_hang_voi'], ra_do_hoa_diem=r['ra_do_hoa_diem'],
                  ly_do='ngoài top 10 theo điểm ưu tiên' + (' (đồng hạng, bị đẩy ra chỉ do thứ tự A–Z)' if r['ra_do_hoa_diem'] else ''))
             for r in ung if r['ma'] not in wl_set]
    ung_vien_khong_luan = [dict(ma=u['ma'], nganh=u.get('nganh'), vi_sao=u.get('vi_sao'))
                           for u in (ds.get('ung_vien') or [])[:15]]
    kq = dict(mo_hinh=MO_HINH, asof=bundle.get('asof'), chay_luc=hom_nay, du_lieu=du_lieu, quy_moi=quy_moi_s,
              pheu=dict(universe=len(uni), tra_cuu=len(lk), candidate=len(ung), qua_loc_pool=sum(1 for r in pool_by.values() if r.get('dat')),
                        watchlist=len(wl), ready=len(ready)),
              watchlist=wl, ready=ready, ngoai_watchlist=ngoai[:40], can_viet_luan_diem=ung_vien_khong_luan,
              r52=R52, phuong_an_xep_hang=pa, phien_ban_xep_hang=phien_ban_xep_hang(), du_dieu_kien_ready_ngoai_watchlist=du_dk_ngoai_wl,
              luat=dict(toi_da_watchlist=TOI_DA_WATCHLIST, ready='⊆ watchlist ∧ ∈ GIẢI NGÂN (luật cũ) ∧ không P0 ∧ dữ liệu OK '
                        '∧ luận điểm không WEAKENED/INVALIDATED ∧ bằng chứng A/B',
                        uu_tien=(('TẠM DÙNG B (12/11, chờ R52b): pitch 70/30 − 10 × số P0 — điểm chất lượng chỉ mô tả vì trượt R52'
                                  if CONG_THUC_UU_TIEN == 'B' else '0,6 × chất lượng (R52 TRƯỢT) + 0,4 × pitch 70/30 − 10 × số P0')
                                 + '; luận điểm trong_port/nghien_cuu giữ chỗ trước'),
                        cong_thuc_uu_tien=CONG_THUC_UU_TIEN, phi_khu_hoi_pct=PHI_KHU_HOI))
    kiem_bat_bien(kq)
    return kq


def _chon_wl(ds: list[dict], khoa) -> list[str]:
    """Cùng luật chọn với WATCHLIST thật: luận điểm trong_port/nghien_cuu giữ chỗ trước, rồi theo điểm. ≤ 10."""
    o = sorted(ds, key=lambda r: (-khoa(r), r['ma']))
    giu = [r for r in o if r['trang_thai_luan'] in ('trong_port', 'nghien_cuu')]
    return [r['ma'] for r in (giu + [r for r in o if r not in giu])][:TOI_DA_WATCHLIST]


def phuong_an_xep_hang(ung: list[dict]) -> dict:
    """CHỈ ĐỂ ANH SƠN SO SÁNH — không dùng chọn WATCHLIST/READY. Sau R52 TRƯỢT:
    A = công thức cũ; B = bỏ hẳn điểm chất lượng (đang dùng tạm từ 12/11); C = chỉ giữ ROE + tiền/lãi + an toàn (55 điểm quy về 100) — R52b cho thấy không có cơ sở ở phi tài chính
    vì IC hai phần sau có thể chỉ là hiệu ứng tài chính vs phi tài chính."""
    def p0(r):
        return 10 * sum(1 for i in r['issues'] if i['muc'] == 'P0')

    def gon(r):
        ph = r['chat_luong']['phan']
        return (ph.get('roe', 0) + ph.get('tien_hoac_sach', 0) + ph.get('an_toan', 0)) / 55 * 100
    cong_thuc = dict(
        A=('công thức cũ: 0,6 × chất lượng + 0,4 × pitch − 10 × P0', lambda r: r['uu_tien_a']),
        B=('bỏ chất lượng: pitch − 10 × P0', lambda r: (r.get('diem_pitch') or 0) - p0(r)),
        C=('chất lượng rút gọn (ROE + tiền/lãi + an toàn) — R52b: không có cơ sở ở nhóm phi tài chính', lambda r: 0.6 * gon(r) + 0.4 * (r.get('diem_pitch') or 0) - p0(r)))
    goc = _chon_wl(ung, cong_thuc[CONG_THUC_UU_TIEN][1])
    out = {}
    for k, (ct, f) in cong_thuc.items():
        wl = _chon_wl(ung, f)
        du = [r['ma'] for r in ung if not r.get('dk_ready_ngoai_thu_hang') and r['ma'] in wl]
        out[k] = dict(cong_thuc=ct, phien_ban=PHIEN_BAN_XEP_HANG[k], watchlist=wl, vao=[m for m in wl if m not in goc],
                      ra=[m for m in goc if m not in wl], du_dk_ready_trong_wl=du,
                      dang_dung=k == CONG_THUC_UU_TIEN)
    out['ghi_chu'] = ('Luận điểm trong_port/nghien_cuu luôn giữ chỗ trước nên phương án chỉ đổi thứ tự trong nhóm đó và các ô '
                      'còn trống. Không phương án nào được áp khi chưa có duyệt.')
    return out


def kiem_bat_bien(kq: dict) -> None:
    """Assertions bắt buộc (task V3): WATCHLIST ≤ 10, READY ⊆ WATCHLIST, P0 → không READY, dữ liệu lỗi → 0 READY."""
    wl = {r['ma']: r for r in kq['watchlist']}
    assert len(wl) <= TOI_DA_WATCHLIST, 'WATCHLIST > 10'
    assert set(kq['ready']) <= set(wl), 'READY không phải tập con WATCHLIST'
    for m in kq['ready']:
        assert not any(i['muc'] == 'P0' for i in wl[m]['issues']), f'{m} READY nhưng còn P0'
    if not kq['du_lieu']['ok']:
        assert not kq['ready'], 'dữ liệu lỗi mà vẫn có READY'


# ---------------------------------------------------------------- 4. sổ intel (bất biến, idempotent) + lịch sử review
def ghi_so(state: Path, kq: dict, gia: dict) -> dict:
    """Mỗi (asof, mã, mô hình) một dòng — chạy lại cùng dữ liệu không ghi thêm. Không sửa dòng cũ trừ phần kết quả."""
    f = state / 'so_intel.json'
    try:
        so = json.loads(f.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        so = []
    co = {r['id'] for r in so}
    moi = 0
    asof = kq.get('asof')
    v0 = (gia.get('VNINDEX') or {}).get(asof)
    for r in kq['watchlist']:
        ct = (kq.get('luat') or {}).get('cong_thuc_uu_tien') or 'A'
        # Dòng của công thức A giữ đúng khóa cũ (không đụng lịch sử); công thức khác thêm hậu tố → cùng ngày, cùng mã vẫn ghi riêng.
        rid = f"{asof}|{r['ma']}|{kq['mo_hinh']}" + ('' if ct == 'A' else f'|uu_tien-{ct}')
        if rid in co or not asof:
            continue
        so.append(dict(id=rid, ngay=asof, ma=r['ma'], mo_hinh=kq['mo_hinh'], cong_thuc_uu_tien=ct, phien_ban_xep_hang=PHIEN_BAN_XEP_HANG[ct],
                       thu_tu=r['thu_tu'], ready=r['ready'], vao_nho_hoa_diem=r.get('vao_nho_hoa_diem'),
                       uu_tien=r['uu_tien'], chat_luong=r['chat_luong']['tong'], loai_tt=r['co_ban']['loai_tang_truong']['nhan'],
                       review=r['review']['trang_thai'], ev=r['evidence_level'], thesis_version=r['thesis_version'],
                       gia0=(gia.get(r['ma']) or {}).get(asof), vni0=v0, du_lieu_ok=kq['du_lieu']['ok'],
                       dac_trung={k: r['co_ban'].get(k) for k in ('np4_yoy', 'rev4_yoy', 'roe', 'cfo_tren_ln', 'pe_rel', 'pb_rel')}))
        moi += 1
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(so, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    # lịch sử review: chỉ ghi khi (mã, trạng thái, phiên bản luận điểm) đổi — không sửa dòng cũ
    fr = state / 'lich_su_review.json'
    try:
        ls = json.loads(fr.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        ls = []
    cuoi = {}
    for x in ls:
        cuoi[x['ma']] = x
    them = 0
    for r in kq['watchlist']:
        k = (r['review']['trang_thai'], r['thesis_version'])
        c = cuoi.get(r['ma'])
        if c and (c['trang_thai'], c['thesis_version']) == k:
            continue
        ls.append(dict(ngay=asof, ma=r['ma'], trang_thai=k[0], thesis_version=k[1], ly_do=r['review']['ly_do'],
                       quy=kq.get('quy_moi'), truoc=(c or {}).get('trang_thai')))
        them += 1
    fr.write_text(json.dumps(ls, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return dict(so_dong=len(so), dong_moi=moi, review_moi=them, lich_su_review=ls[-200:])


def cham_so(so: list[dict], gia: dict, moc=(20, 60, 120, 250), bang=None) -> list[dict]:
    """Kết quả sau n phiên: hơn VN-Index (%), trừ phí khứ hồi. Không có đủ phiên → không ghi (không đoán).

    12/11/2026 (audit phiên 2, P1-L7): sổ giá `state/gia.json` là ảnh chụp giá đóng cửa THÔ mỗi lượt chạy — qua ngày
    chia cổ tức/tách/thưởng giá thô tụt mà không phải lỗ, và ngày nào workflow không chạy thì thiếu ảnh nên "n phiên"
    bị đếm thiếu. Với kỳ 60–250 phiên sai số này đủ làm lệch kết luận. Vì vậy khi lượt chạy có bảng giá ĐIỀU CHỈNH
    (`bang` = nhan_dinh.Bang dựng từ port_gia.npz, lịch giao dịch thật) thì chấm bằng tỷ số giá điều chỉnh trên lịch
    thật; chỉ khi không có mới lùi về ảnh chụp và ghi rõ nguồn để người đọc biết mức tin cậy."""
    v = gia.get('VNINDEX') or {}
    out = []
    for r in so:
        o = dict(r)
        a = None if bang is None else bang.c.get(r['ma'])
        i = None if bang is None else bang.pos.get(r['ngay'])
        if a is not None and i is not None and a[i] > 0 and bang.vni[i] > 0:
            o['nguon_cham'] = 'giá điều chỉnh, lịch giao dịch thật (port_gia.npz)'
            for n in moc:
                if i + n < len(bang.lich) and a[i + n] > 0 and bang.vni[i + n] > 0:
                    o[f'vuot_{n}'] = round(float((a[i + n] / a[i]) / (bang.vni[i + n] / bang.vni[i]) - 1) * 100 - PHI_KHU_HOI, 2)
        else:
            o['nguon_cham'] = 'ảnh chụp giá thô (chưa điều chỉnh quyền, có thể thiếu phiên) — độ tin cậy thấp'
            s = gia.get(r['ma']) or {}
            ps = [(d, p) for d, p in sorted(s.items()) if d > r['ngay'] and d in v]
            for n in moc:
                if r.get('gia0') and r.get('vni0') and len(ps) >= n:
                    d, p = ps[n - 1]
                    o[f'vuot_{n}'] = round(((p / r['gia0']) / (v[d] / r['vni0']) - 1) * 100 - PHI_KHU_HOI, 2)
        out.append(o)
    return out
