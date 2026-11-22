# -*- coding: utf-8 -*-
"""ĐỊNH GIÁ 3 KỊCH BẢN THEO NGÀNH + ĐỘ NHẠY (NSI V4, 22/11/2026).

Thay cho trường `dinh_gia` dạng văn bản (111/111 luận điểm) có suy luận bị cấm "P/E thấp hơn trung vị → thị trường đang
ngầm định lợi nhuận giảm ~một nửa". Ở đây KHÔNG suy kỳ vọng thị trường từ bội số. Chỉ: giả định ghi rõ → giá trị theo
kịch bản → so với giá hiện tại. Đây là ĐỊNH GIÁ MÁY (giả định chuẩn hoá cho cả rổ, để so sánh được giữa 120 mã), không
phải định giá chuyên sâu — Tầm soát (Top 5) phải lập lại bằng mô hình riêng (DCF/SOTP/RNAV) và có quyền bác bỏ.

Phương pháp theo nhóm (nganh.py):
  ngan_hang, chung_khoan, bao_hiem → P/B hợp lý theo ROE: P/B = (ROE − g) / (COE − g); giá trị = P/B × BVPS
  bat_dong_san                    → P/B theo ROE như trên, độ tin cậy THẤP (cần RNAV từng dự án ở Tầm soát)
  DN thường có lãi                 → P/E kỳ vọng: EPS 12 tháng tới = EPS TTM × (1 + g); bội số = trung vị P/E nhóm trong rổ
  DN lỗ / EPS ≤ 0                  → P/B theo ROE (sàn ROE 0) + cờ 'lo'
Giả định gốc (đổi ở GIA_DINH, có phiên bản) — COE Việt Nam ~13–15%/năm. Tăng trưởng TTM bị chặn [−20%, +30%] để không
ngoại suy một năm đột biến. Không có giá/không có số → không định giá (không bịa).
Độ nhạy: lưới 3×3 trên hai biến tác động lớn nhất của từng phương pháp.
"""
from __future__ import annotations

from statistics import median

from . import nganh as N

GIA_DINH = dict(
    phien_ban='2026-11-22.1',
    coe=dict(ngan_hang=(0.16, 0.15, 0.14), chung_khoan=(0.16, 0.15, 0.14), bao_hiem=(0.15, 0.14, 0.13),
             bat_dong_san=(0.17, 0.155, 0.145), thuong=(0.15, 0.14, 0.13)),       # (bear, base, bull)
    g_dai_han=dict(ngan_hang=(0.05, 0.06, 0.07), chung_khoan=(0.04, 0.06, 0.08), bao_hiem=(0.04, 0.06, 0.07),
                   bat_dong_san=(0.03, 0.05, 0.07), thuong=(0.04, 0.06, 0.08)),
    roe_lech=(-0.03, 0.0, 0.02),          # ROE duy trì = ROE TTM + lệch (bear, base, bull)
    g_eps_chan=(-0.20, 0.30),
    g_eps_lech=(-0.15, 0.0, 0.08),        # tăng EPS 12 tháng tới = clamp(tăng TTM) + lệch
    pe_he_so=(0.75, 1.0, 1.2),            # bội số = trung vị P/E nhóm × hệ số
    pe_chan=(4.0, 25.0),
    pb_san_tai_chinh=0.4,
)
KB = ('bear', 'base', 'bull')


def _pb_roe(roe: float, coe: float, g: float) -> float:
    """P/B hợp lý Gordon. ROE ≤ COE: tăng trưởng không tạo giá trị → g = 0 (P/B = ROE/COE), tránh công thức về 0 khi ROE ≈ g."""
    if roe <= coe:
        g = 0.0
    g = min(g, coe - 0.02)
    return max(0.0, (roe - g) / (coe - g))


def co_phieu(lk: dict) -> float | None:
    """Số cổ phiếu ≈ vốn hoá (tỷ đồng) / giá (nghìn đồng). → cổ phiếu."""
    mc, px = (lk or {}).get('mktcap'), (lk or {}).get('price')
    return mc * 1e9 / (px * 1e3) if mc and px else None


def pe_nhom(ds: dict[str, dict]) -> dict[str, float]:
    """Trung vị P/E TTM hiện tại theo nhóm, chỉ mã có lãi, cắt [4, 40]. ds: {mã: {'nhom', 'pe'}}."""
    by: dict[str, list] = {}
    for v in ds.values():
        if v.get('pe') and 4 <= v['pe'] <= 40:
            by.setdefault(v['nhom'], []).append(v['pe'])
    tat_ca = [x for xs in by.values() for x in xs]
    out = {k: median(v) for k, v in by.items() if len(v) >= 3}
    out['_ro'] = median(tat_ca) if tat_ca else 12.0
    return out


def dinh_gia(ma: str, lk: dict, ct: dict, pe_ng: dict[str, float]) -> dict:
    """lk = lookup trang (giá nghìn đồng, vốn hoá tỷ đồng); ct = nganh.chi_tieu(ma)."""
    px = (lk or {}).get('price')
    cp = co_phieu(lk)
    if not ct.get('co') or not px or not cp:
        return dict(ma=ma, co=False, ly_do='thiếu ' + ('kho BCTC' if not ct.get('co') else 'giá/vốn hoá'))
    c = ct['chi_tieu']
    g = lambda k: (c.get(k) or {}).get('v')  # noqa: E731
    nhom, loai = ct['nhom'], ct['loai_bctc']
    np_ttm, eq, roe = g('lnst_me_ttm'), g('von_chu_so_huu'), g('roe_ttm')
    bvps = eq / cp / 1e3 if eq else None          # nghìn đồng/cp
    eps = np_ttm / cp / 1e3 if np_ttm is not None else None
    canh_bao, tin_cay = [], 'trung_binh'
    # chuẩn hoá: năm gần nhất lệch xa trung vị 3 năm → kịch bản base dùng mức chuẩn hoá (không ngoại suy đột biến)
    roe_ds = [x for x in (roe, g('roe_ttm_lui4'), g('roe_ttm_lui8')) if x is not None]
    roe_cn = median(roe_ds) if len(roe_ds) >= 2 else roe
    np_ds = [x for x in (np_ttm, g('lnst_me_ttm_lui4'), g('lnst_me_ttm_lui8')) if x is not None]
    np_cn = median(np_ds) if len(np_ds) >= 2 else np_ttm
    eps_cn = np_cn / cp / 1e3 if np_cn is not None else None
    roe_dot_bien = roe is not None and roe_cn is not None and abs(roe - roe_cn) > 0.05
    eps_dot_bien = (eps is not None and eps_cn not in (None, 0) and eps_cn > 0 and abs(eps / eps_cn - 1) > 0.5)
    if loai in ('ngan_hang', 'chung_khoan', 'bao_hiem') or nhom == 'bat_dong_san' or (eps is not None and eps <= 0):
        khoa = loai if loai != 'thuong' else ('bat_dong_san' if nhom == 'bat_dong_san' else 'thuong')
        if roe is None or bvps is None:
            return dict(ma=ma, co=False, ly_do='thiếu ROE/BVPS')
        if nhom == 'bat_dong_san':
            tin_cay = 'thap'
            canh_bao.append('BĐS: P/B theo ROE chỉ là thay thế tạm — cần RNAV từng dự án ở Tầm soát')
        if eps is not None and eps <= 0:
            canh_bao.append('đang lỗ TTM — không dùng P/E')
        if roe is None:
            return dict(ma=ma, co=False, ly_do='thiếu ROE')
            tin_cay = 'thap'
        coe, gg = GIA_DINH['coe'][khoa], GIA_DINH['g_dai_han'][khoa]
        roe_goc = ((roe + roe_cn) / 2 if roe_dot_bien else roe)
        if roe_dot_bien:
            canh_bao.append(f'ROE TTM {roe:.1%} lệch trung vị 3 năm {roe_cn:.1%} > 5 điểm % — base dùng trung bình hai mức')
        kb = {}
        for i, k in enumerate(KB):
            r0 = min(roe, roe_cn) if (k == 'bear' and roe_cn is not None) else (max(roe, roe_cn) if (k == 'bull' and roe_cn is not None) else roe_goc)
            r = max(0.0, r0 + GIA_DINH['roe_lech'][i])
            pb = _pb_roe(r, coe[i], gg[i])
            if loai != 'thuong' and pb < GIA_DINH['pb_san_tai_chinh']:
                pb = GIA_DINH['pb_san_tai_chinh']       # sàn kịch bản xấu: tổ chức tài chính không về 0 khi còn vốn chủ
            kb[k] = dict(gia_tri=round(pb * bvps, 2), gia_dinh=dict(roe=round(r, 4), coe=coe[i], g=gg[i], pb=round(pb, 3), bvps=round(bvps, 2)))
        luoi = dict(bien=['ROE', 'COE'], hang=[round(roe_goc + d, 4) for d in (-0.02, 0, 0.02)], cot=[round(coe[1] + d, 4) for d in (-0.01, 0, 0.01)],
                    gia_tri=[[round(_pb_roe(max(0.0, roe_goc + dr), coe[1] + dc, gg[1]) * bvps, 2) for dc in (-0.01, 0, 0.01)] for dr in (-0.02, 0, 0.02)])
        pp = 'P/B theo ROE: (ROE − g)/(COE − g) × BVPS'
    else:
        if eps is None:
            return dict(ma=ma, co=False, ly_do='thiếu EPS')
        g_ttm = g('tang_lnst_ttm')
        lo, hi = GIA_DINH['g_eps_chan']
        g0 = min(hi, max(lo, g_ttm if g_ttm is not None else 0.0))
        if g_ttm is not None and (g_ttm > hi or g_ttm < lo):
            canh_bao.append(f'tăng LNST TTM {g_ttm:+.0%} bị chặn về {g0:+.0%} — không ngoại suy năm đột biến')
        pe0 = pe_ng.get(nhom) or pe_ng['_ro']
        e_base = (eps + eps_cn) / 2 if eps_dot_bien else eps
        if eps_dot_bien:
            g0 = 0.0
            canh_bao.append(f'EPS TTM {eps:.2f} lệch trung vị 3 năm {eps_cn:.2f} > 50% — base dùng trung bình hai mức, tăng trưởng 0')
        kb = {}
        for i, k in enumerate(KB):
            e0 = (min(eps, eps_cn) if k == 'bear' else (max(eps, eps_cn) if k == 'bull' else e_base)) if eps_dot_bien else eps
            gi = g0 + GIA_DINH['g_eps_lech'][i]
            if eps_dot_bien and k == 'bull':
                gi = 0.0            # lợi nhuận đột biến: kịch bản tốt = giữ được mức đỉnh, KHÔNG cộng tăng trưởng lên đỉnh (lỗi BSR 22/11)
            pe = min(GIA_DINH['pe_chan'][1], max(GIA_DINH['pe_chan'][0], pe0 * GIA_DINH['pe_he_so'][i]))
            kb[k] = dict(gia_tri=round(e0 * (1 + gi) * pe, 2), gia_dinh=dict(eps_goc=round(e0, 3), eps_ttm=round(eps, 3), g_eps=round(gi, 4),
                                                                       pe=round(pe, 2), pe_trung_vi_nhom=round(pe0, 2)))
        luoi = dict(bien=['tăng EPS', 'P/E'], hang=[round(g0 + d, 4) for d in (-0.05, 0, 0.05)], cot=[round(pe0 * h, 2) for h in (0.8, 1.0, 1.2)],
                    gia_tri=[[round(e_base * (1 + g0 + dg) * pe0 * h, 2) for h in (0.8, 1.0, 1.2)] for dg in (-0.05, 0, 0.05)])
        pp = 'P/E kỳ vọng: EPS TTM × (1 + g) × P/E trung vị nhóm'
        cfo_np = g('cfo_tren_lnst')
        if cfo_np is not None and cfo_np < 0.5:
            canh_bao.append(f'CFO/LNST TTM {cfo_np:.2f} — lợi nhuận chưa thành tiền, P/E dễ đánh giá cao')
            tin_cay = 'thap'
    for k in KB:
        kb[k]['so_voi_gia'] = round(kb[k]['gia_tri'] / px - 1, 4)
    up, down = kb['bull']['so_voi_gia'], kb['bear']['so_voi_gia']
    return dict(ma=ma, co=True, gia=px, don_vi='nghin_dong', ky_bctc=ct['ky'], phuong_phap=pp, nhom=nhom, kich_ban=kb, do_nhay=luoi,
                ty_le_len_xuong=(round(up / -down, 2) if down < 0 else None), tin_cay=tin_cay, canh_bao=canh_bao,
                gia_dinh_phien_ban=GIA_DINH['phien_ban'],
                luu_y='định giá máy với giả định chuẩn hoá — không suy kỳ vọng thị trường từ bội số; Tầm soát phải lập lại')
