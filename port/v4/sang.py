# -*- coding: utf-8 -*-
"""MÁY SÀNG 120 MÃ — KHÔNG CHẤM ĐIỂM ĐẦU TƯ (NSI V4, sửa 22/11/2026 theo anh Sơn).

Anh Sơn chốt 22/11/2026 (sau lỗi BSR lọt Pitch/Tầm soát vì máy chấm catalyst bằng LNST tăng vọt ở đỉnh chu kỳ):
  1. MÁY chỉ SÀNG và KIỂM TRA; CLAUDE chấm Top 20 theo thang có lý do trong đợt review quý (cham.py).
  2. Thang 30/25/20/15/10 (catalyst · bằng chứng · định giá · chất lượng/rủi ro · thời điểm) thay khung 70/30.
  3. Trường phái: ưu tiên PHỤC HỒI / ĐÁY CHU KỲ + 4 điều kiện cho mã bị hạ định giá (anh duyệt 28/10).

Máy làm đúng 3 việc, KHÔNG xếp hạng đầu tư:
  · cổng rủi ro cứng (dữ liệu hỏng/mâu thuẫn, vốn âm, nợ vay quá cao, ngân hàng nợ xấu cao + bao phủ thấp);
  · HÀNG CHỜ = qua cổng + giá vùng thấp (≤ −15% từ đỉnh 1 năm) + nền chặt (≤ 20%/30 phiên), nền chặt hơn đọc trước;
  · gắn CỜ "chuyện đáng hỏi" lấy từ tín hiệu đã có của pool tuần (cách đỉnh 1 năm, nền 30 phiên, khối lượng co,
    ngành cách đỉnh) + vị trí chu kỳ lợi nhuận (đỉnh/đáy so trung vị 3 năm) — đỉnh chu kỳ là CỜ CẢNH BÁO, không phải điểm cộng;
  · soi sẵn 4 ĐIỀU KIỆN mã bị hạ định giá bằng số (đạt / trượt / thiếu dữ liệu) làm bằng chứng cho Claude:
      (1) lợi nhuận lõi thật — CFO xác nhận   (2) tăng trưởng không chậm lại
      (3) lý do giảm nằm ngoài doanh nghiệp  (4) giá đã ổn định (nền chặt, khối lượng co)
Thứ tự hàng chờ chỉ để Claude đọc trước mã nào — KHÔNG phải thứ hạng đầu tư.

Anh Sơn 22/11/2026 (sau đợt chấm 1 "hơi lỏng"): mã vol to, quá nhiều người để ý (kiểu HPG) khó chạy, khó tăng —
ƯU TIÊN mã NỀN DƯỚI, nền chặt, ÍT VOL, khối lượng XIẾT nền. Máy đo "THẾ NỀN" (the_nen) bằng 4 thứ có sẵn:
  vị trí trong biên 52 tuần (thấp = nền dưới) · nền 30 phiên · khối lượng 20 phiên / 120 phiên (cạn = xiết) ·
  ĐỘ ĐÔNG = hạng giá trị giao dịch TB20 trong rổ (top 10% hoặc ≥ 300 tỷ/phiên = đông người).
  → the_nen.tran (0–10) là TRẦN điểm thời điểm của phiếu chấm; mã "đông" bị chặn catalyst ≤ 12 (cham.kiem);
  → hàng chờ đọc theo thế nền trước.
"""
from __future__ import annotations

NGUONG = dict(tu_dinh_thap=-0.15, nen_chat=0.20, nen_rat_chat=0.12, nganh_day=-0.20, vol_co=0.90,
              chu_ky_dinh=1.5, chu_ky_day=0.67, cfo_lnst=0.8, cham_lai=0.10, lech_nganh=0.10,
              nen_duoi=0.35, nen_giua=0.60, vol_can=0.70, gtgd_dong=300.0, hang_dong=0.10, hang_vua=0.30)


def do_dong(ro: list[str], lk: dict) -> dict[str, dict]:
    """Hạng giá trị giao dịch TB20 (tỷ đồng) trong rổ → dong | vua | it | thieu."""
    g = {m: (lk.get(m) or {}).get('gtgd') for m in ro}
    co = sorted((m for m in ro if isinstance(g[m], (int, float))), key=lambda m: -g[m])
    n = max(len(co), 1)
    out = {m: dict(muc='thieu', gtgd=None, hang=None) for m in ro}
    for i, m in enumerate(co, 1):
        pct = i / n
        muc = 'dong' if (pct <= NGUONG['hang_dong'] or g[m] >= NGUONG['gtgd_dong']) else ('vua' if pct <= NGUONG['hang_vua'] else 'it')
        out[m] = dict(muc=muc, gtgd=round(float(g[m]), 1), hang=i, tren=len(co))
    return out


def the_nen(f: dict, dd: dict) -> dict:
    """Thế nền 0–10 (trần điểm thời điểm). Đủ cả 4 (nền dưới, nền ≤ 8%, vol ≤ 70%, ít người) = 10."""
    tran, ly = 10, []
    vt, nen, vol = f.get('vi_tri_52w'), f.get('nen30'), f.get('vol_ratio')
    if vt is None:
        tran -= 2; ly.append('thiếu vị trí 52 tuần −2')
    elif vt > NGUONG['nen_giua']:
        tran -= 4; ly.append(f'giá ở nửa trên biên 52 tuần ({vt:.0%}) −4')
    elif vt > NGUONG['nen_duoi']:
        tran -= 2; ly.append(f'nền giữa biên 52 tuần ({vt:.0%}) −2')
    # nền chặt nặng hơn khối lượng (luật 28/10: nền chặt hơn xếp cao hơn; soát hàng chờ thật 22/11: DPM nền 19% không được
    # đứng trên VNM/HAG nền 9%)
    if nen is None or nen > NGUONG['nen_chat']:
        tran -= 6; ly.append('nền lỏng/thiếu −6')
    elif nen > 0.16:
        tran -= 5; ly.append(f'nền {nen:.0%} gần lỏng −5')
    elif nen > NGUONG['nen_rat_chat']:
        tran -= 3; ly.append(f'nền {nen:.0%} chưa chặt −3')
    elif nen > 0.08:
        tran -= 1; ly.append(f'nền {nen:.0%} −1')
    if vol is None:
        tran -= 2; ly.append('thiếu khối lượng −2')
    elif vol > 1.0:
        tran -= 4; ly.append(f'khối lượng {vol:.0%} mức thường — không xiết −4')
    elif vol > 0.9:
        tran -= 2; ly.append(f'khối lượng {vol:.0%} — gần mức thường −2')
    elif vol > NGUONG['vol_can']:
        tran -= 1; ly.append(f'khối lượng {vol:.0%} — chưa cạn hẳn −1')
    muc = (dd or {}).get('muc')
    if muc == 'dong':
        tran -= 4; ly.append(f"ĐÔNG NGƯỜI: GTGD TB20 {dd['gtgd']:.0f} tỷ, hạng {dd['hang']}/{dd['tren']} −4")
    elif muc == 'vua':
        tran -= 2; ly.append(f"thanh khoản lớn: hạng {dd['hang']}/{dd['tren']} −2")
    return dict(tran=max(tran, 0), ly_do=ly, vi_tri_52w=vt, do_dong=dd)


def _v(ct: dict, k: str):
    return ((ct.get('chi_tieu') or {}).get(k) or {}).get('v')


def cong_cung(ct: dict, tt: dict) -> list[str]:
    """Rủi ro CHẶN — không vào hàng chờ, Claude chấm cao cũng không bù."""
    ly = []
    bc = (tt or {}).get('bang_chung')
    if bc in ('MISSING', 'CONFLICT'):
        ly.append(f'bằng chứng {bc}: ' + '; '.join((tt or {}).get('bang_chung_chi_tiet') or [])[:160])
    if bc == 'STALE':
        ly.append('kho BCTC cũ hơn trang — chờ cập nhật kỳ mới')
    eq = _v(ct, 'von_chu_so_huu')
    if eq is not None and eq <= 0:
        ly.append('vốn chủ sở hữu âm')
    if ct.get('loai_bctc') == 'thuong':
        nd, lv = _v(ct, 'no_vay_rong_tren_ebitda'), _v(ct, 'bao_phu_lai_vay')
        if nd is not None and nd > 6:
            ly.append(f'nợ vay ròng/EBITDA {nd:.1f} > 6')
        if lv is not None and lv < 1.5 and (_v(ct, 'no_vay') or 0) > 0:
            ly.append(f'bao phủ lãi vay {lv:.1f} < 1,5')
    if ct.get('loai_bctc') == 'ngan_hang':
        nx, bp = _v(ct, 'no_xau'), _v(ct, 'bao_phu_no_xau')
        if nx is not None and bp is not None and nx > 0.03 and bp < 0.5:
            ly.append(f'nợ xấu {nx:.1%} > 3% và bao phủ {bp:.0%} < 50%')
    if (tt or {}).get('nghien_cuu') == 'NGOAI_RO':
        ly.append('ngoài rổ nghiên cứu')
    return ly


def chu_ky(ct: dict) -> dict:
    """Lợi nhuận 4 quý gần nhất so với trung vị 3 năm: đỉnh / đáy / bình thường / lỗ."""
    a = _v(ct, 'lnst_me_ttm')
    xs = [x for x in (a, _v(ct, 'lnst_me_ttm_lui4'), _v(ct, 'lnst_me_ttm_lui8')) if x is not None]
    if a is None or len(xs) < 2:
        return dict(vi_tri='khong_du_lieu')
    xs = sorted(xs)
    tv = xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
    if a <= 0:
        return dict(vi_tri='lo', lnst_ttm=a, trung_vi_3n=tv)
    if tv <= 0:
        return dict(vi_tri='vua_co_lai', lnst_ttm=a, trung_vi_3n=tv)
    r = a / tv
    vt = 'dinh' if r >= NGUONG['chu_ky_dinh'] else ('day' if r <= NGUONG['chu_ky_day'] else 'binh_thuong')
    return dict(vi_tri=vt, ty_le=round(r, 2), lnst_ttm=a, trung_vi_3n=tv)


def bon_dieu_kien(ct: dict, f: dict, nganh_tu_dinh) -> list[dict]:
    """4 điều kiện mã bị hạ định giá (anh Sơn duyệt 28/10/2026) — số làm bằng chứng, Claude kết luận."""
    out = []
    cfo = _v(ct, 'cfo_tren_lnst')
    if ct.get('loai_bctc') != 'thuong':
        out.append(dict(dk=1, ten='lợi nhuận lõi thật (CFO xác nhận)', ket_qua='khong_ap_dung', so='tổ chức tài chính — CFO không dùng được; xem chất lượng tài sản'))
    else:
        out.append(dict(dk=1, ten='lợi nhuận lõi thật (CFO xác nhận)',
                        ket_qua='thieu' if cfo is None else ('dat' if cfo >= NGUONG['cfo_lnst'] else 'truot'),
                        so=None if cfo is None else f'CFO/LNST 4 quý = {cfo:.2f}'))
    q, t = _v(ct, 'tang_lnst_quy_yoy'), _v(ct, 'tang_lnst_ttm')
    if q is None or t is None:
        out.append(dict(dk=2, ten='tăng trưởng không chậm lại', ket_qua='thieu', so=None))
    else:
        dat = q >= 0 and q >= t - NGUONG['cham_lai']
        out.append(dict(dk=2, ten='tăng trưởng không chậm lại', ket_qua='dat' if dat else 'truot',
                        so=f'LNST quý gần nhất {q:+.0%} so cùng kỳ; 4 quý {t:+.0%}'))
    td = (f or {}).get('tu_dinh')
    if td is None or nganh_tu_dinh is None:
        out.append(dict(dk=3, ten='lý do giảm nằm ngoài doanh nghiệp', ket_qua='thieu', so=None))
    else:
        dat = td - nganh_tu_dinh >= -NGUONG['lech_nganh']
        out.append(dict(dk=3, ten='lý do giảm nằm ngoài doanh nghiệp', ket_qua='dat' if dat else 'truot',
                        so=f'mã cách đỉnh {td:.0%}, trung vị ngành {nganh_tu_dinh:.0%}'
                        + ('' if dat else ' — giảm sâu hơn ngành: có thể là vấn đề riêng')))
    nen, vol = (f or {}).get('nen30'), (f or {}).get('vol_ratio')
    if nen is None:
        out.append(dict(dk=4, ten='giá đã ổn định', ket_qua='thieu', so=None))
    else:
        dat = nen <= NGUONG['nen_chat'] and (vol is None or vol <= 1.0)
        out.append(dict(dk=4, ten='giá đã ổn định', ket_qua='dat' if dat else 'truot',
                        so=f'nền 30 phiên {nen:.0%}' + (f', khối lượng {vol:.0%} mức thường' if vol is not None else '')))
    return out


def sang(ro: list[str], CT: dict, TT: dict, pool_bang: list[dict], lk: dict | None = None, pt: dict | None = None) -> dict:
    pb = {r.get('ma'): r for r in pool_bang or [] if r.get('ma')}
    DD = do_dong(ro, lk or {})
    out = {}
    for m in ro:
        ct, tt, p = CT.get(m) or {}, TT.get(m) or {}, pb.get(m) or {}
        f = p.get('f') or {}
        ng = p.get('nganh_tu_dinh')
        co, canh_bao = [], []
        if f.get('tu_dinh') is not None and f['tu_dinh'] <= NGUONG['tu_dinh_thap']:
            co.append(f"giá thấp: cách đỉnh 1 năm {f['tu_dinh']:.0%}")
        if f.get('nen30') is not None and f['nen30'] <= NGUONG['nen_chat']:
            co.append(f"nền {'rất ' if f['nen30'] <= NGUONG['nen_rat_chat'] else ''}chặt: 30 phiên dao động {f['nen30']:.0%}")
        if ng is not None and ng <= NGUONG['nganh_day']:
            co.append(f'ngành ở vùng đáy: trung vị ngành cách đỉnh {ng:.0%}')
        if f.get('vol_ratio') is not None and f['vol_ratio'] <= NGUONG['vol_co']:
            co.append(f"khối lượng {'cạn — xiết nền' if f['vol_ratio'] <= NGUONG['vol_can'] else 'co'}: {f['vol_ratio']:.0%} mức thường")
        if f.get('vi_tri_52w') is not None and f['vi_tri_52w'] <= NGUONG['nen_duoi']:
            co.append(f"nền dưới: giá ở {f['vi_tri_52w']:.0%} biên 52 tuần")
        tn = the_nen(f, DD.get(m))
        if (DD.get(m) or {}).get('muc') == 'dong':
            canh_bao.append(f"ĐÔNG NGƯỜI: GTGD TB20 {DD[m]['gtgd']:.0f} tỷ/phiên (hạng {DD[m]['hang']}/{DD[m]['tren']}) — "
                            'nhiều người để ý, khó chạy; catalyst bị chặn 12')
        ck = chu_ky(ct)
        if ck['vi_tri'] == 'day':
            co.append(f"lợi nhuận ở vùng đáy chu kỳ: 4 quý = {ck['ty_le']:.0%} trung vị 3 năm")
        elif ck['vi_tri'] in ('lo', 'vua_co_lai'):
            co.append('lợi nhuận đang lỗ / vừa có lãi — chuyện phục hồi cần chứng minh')
        if ck['vi_tri'] == 'dinh':
            canh_bao.append(f"LỢI NHUẬN Ở ĐỈNH CHU KỲ: 4 quý = {ck['ty_le']:.1f}× trung vị 3 năm — P/E thấp có thể là bẫy; "
                            'không coi mức tăng này là catalyst')
        if f.get('tu_dinh') is not None and f['tu_dinh'] > NGUONG['tu_dinh_thap']:
            canh_bao.append(f"giá chưa ở vùng thấp (cách đỉnh {f['tu_dinh']:.0%})")
        if f.get('nen30') is not None and f['nen30'] > NGUONG['nen_chat']:
            canh_bao.append(f"nền cao/lỏng: 30 phiên dao động {f['nen30']:.0%}")
        dk = bon_dieu_kien(ct, f, ng)
        cg = cong_cung(ct, tt)
        # luật anh Sơn 24/10 + 28/10: CHỈ mã vừa ở vùng giá thấp (cách đỉnh 1 năm ≤ −15%) VỪA nền chặt (30 phiên ≤ 20%);
        # "ngành ở đáy", "lợi nhuận đáy" là cờ bổ sung để Claude đọc, KHÔNG đủ để vào hàng chờ (thị trường giảm chung thì mã nào cũng có)
        phuc_hoi = (f.get('tu_dinh') is not None and f['tu_dinh'] <= NGUONG['tu_dinh_thap']
                    and f.get('nen30') is not None and f['nen30'] <= NGUONG['nen_chat'])
        ap = [x for x in dk if x['ket_qua'] != 'khong_ap_dung']
        out[m] = dict(cong=cg, co_hoi=co, canh_bao=canh_bao, chu_ky=ck, bon_dk=dk, so_dk_dat=sum(1 for x in dk if x['ket_qua'] == 'dat'),
                      so_dk_ap_dung=len(ap), ty_le_dk=round(sum(1 for x in ap if x['ket_qua'] == 'dat') / len(ap), 3) if ap else 0.0,
                      tin_hieu=dict(tu_dinh=f.get('tu_dinh'), nen30=f.get('nen30'), vol_ratio=f.get('vol_ratio'), nganh_tu_dinh=ng,
                                    vi_sao_pool=p.get('vi_sao') or []),
                      the_nen=tn, hang_cho=bool(not cg and phuc_hoi), nhom=ct.get('nhom'))
    cho = [m for m in ro if out[m]['hang_cho']]
    # thứ tự đọc (anh Sơn 22/11): THẾ NỀN trước (nền dưới, chặt, vol cạn, ít người); rồi tỷ lệ đạt 4 điều kiện
    # (ngân hàng/CK không áp dụng được điều kiện CFO → so theo TỶ LỆ); rồi nền chặt hơn
    # 11/12/2026: cùng thế nền thì đọc trước mã mà báo cáo Phân tích TÍCH CỰC, rồi QUAN SÁT, chưa có báo cáo, TIÊU CỰC
    BAC = dict(TICH_CUC=0, QUAN_SAT=1, TIEU_CUC=3, KHONG_DG=3, XEM_LAI=3)
    pt = pt or {}
    cho.sort(key=lambda m: (-out[m]['the_nen']['tran'], BAC.get((pt.get(m) or {}).get('nhan'), 2), -out[m]['ty_le_dk'],
                            out[m]['tin_hieu']['nen30'], m))
    return dict(ma=out, hang_cho=cho, nguong=NGUONG,
                luu_y='Máy chỉ sàng — thứ tự hàng chờ là thứ tự Claude đọc, KHÔNG phải xếp hạng đầu tư.')
