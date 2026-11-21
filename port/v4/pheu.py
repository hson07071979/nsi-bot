# -*- coding: utf-8 -*-
"""PHỄU NGHIÊN CỨU 120 → TOP 20 → PITCH 8 → TẦM SOÁT 5 (NSI V4, 22/11/2026).

Đây là PHÂN BỔ NGUỒN LỰC NGHIÊN CỨU, không phải danh sách mua:
  · không ép đủ số: thiếu mã qua cổng thì Top 20 có thể < 20, Top 5 có thể < 5 (kể cả 0);
  · Top 20 / 8 / 5 KHÔNG bao giờ tự thành READY. READY chỉ đến từ Tầm soát CONFIRMED (người/Claude lập hồ sơ sâu);
  · điểm số KHÔNG vượt cổng rủi ro cứng (CONG_CUNG) — mã vướng cổng ở ngoài phễu, bất kể điểm.

Nhịp (anh Sơn chọn 21/11/2026): CHỐT danh sách theo QUÝ (mùa BCTC) — lần chốt đầu tiên khi chưa có kỳ chốt của quý hiện
tại, sau đó giữ nguyên tới quý sau; mỗi ngày vẫn tính "xếp hạng hôm nay" để thấy thứ hạng đổi vì đâu (không đổi danh sách).
Tự động cả 3 nấc (anh Sơn chọn), anh xem và ghi đè tay được (state/v4/pheu_ghi_de.json).

ĐIỂM ƯU TIÊN NGHIÊN CỨU — trọng số GIẢ THUYẾT v0 của master prompt V4, CHƯA KIỂM ĐỊNH:
  catalyst 30 · bằng chứng 25 · định giá 20 · chất lượng/rủi ro 15 · thời điểm 10.
Vì chưa có lịch sử (catalyst có cấu trúc mới bắt đầu), không thể chạy lùi trung thực. Thay vào đó mọi lần chốt ghi vào
sổ `pheu_so.json` (điểm từng thành phần, phiên bản dữ liệu, giá lúc chốt) để KIỂM ĐỊNH NGOÀI MẪU về sau (learning ledger).
Mọi thành phần chấm theo THỨ HẠNG TRONG NHÓM NGÀNH (percentile) — so ngân hàng với ngân hàng, không so P/B ngân hàng với
P/E thép; định giá máy có thiên lệch giữa nhóm (BĐS/CK thấp hệ thống) nên chỉ dùng thứ hạng trong nhóm.
"Rẻ so với chính nó" KHÔNG nằm trong điểm (backtest TOP110 cũ cho thấy yếu tố này đóng góp âm — chưa kiểm định lại).
"""
from __future__ import annotations

import hashlib
import json
from datetime import date

from . import luu as IO

TRONG_SO = dict(phien_ban='v0.1-gia-thuyet-2026-11-22', catalyst=30, bang_chung=25, dinh_gia=20, chat_luong=15, thoi_diem=10)
SO_TOI_DA = dict(top20=20, pitch8=8, tam_soat5=5)
DIEM_SAN_TOP20 = 50.0          # dưới mức này không vào Top 20 dù còn chỗ (không ép đủ)
TOI_DA_MOT_NHOM = dict(pitch8=3, tam_soat5=2)    # đa dạng hoá nguồn lực nghiên cứu
BC_DIEM = dict(VERIFIED=1.0, PARTIAL=0.6, STALE=0.25, CONFLICT=0.0, MISSING=0.0)
BC_DIEM_CHUA_DOI_CHIEU = 0.35
PCT_DINH_GIA_TIN_CAY_THAP = 0.7     # định giá máy tin cậy thấp (BĐS/lỗ): vào Pitch nếu thuộc 30% hấp dẫn nhất nhóm


def _pct(vals: dict[str, float | None], cao_tot: bool = True) -> dict[str, float]:
    """Thứ hạng phần trăm (0..1) trong một nhóm; None → 0.5 (trung tính, không thưởng không phạt)."""
    co = {k: v for k, v in vals.items() if v is not None}
    xs = sorted(co.values())
    out = {}
    for k, v in vals.items():
        if v is None or len(xs) < 2:
            out[k] = 0.5
            continue
        duoi = sum(1 for x in xs if x < v) + 0.5 * (sum(1 for x in xs if x == v) - 1)
        p = duoi / (len(xs) - 1)
        out[k] = p if cao_tot else 1 - p
    return out


def _v(ct: dict, k: str):
    return ((ct.get('chi_tieu') or {}).get(k) or {}).get('v')


def cong_cung(ma: str, ct: dict, dg: dict, tt: dict) -> list[str]:
    """Cổng rủi ro CỨNG — vướng một cái là ngoài phễu, điểm cao cũng không bù."""
    ly = []
    bc = tt.get('bang_chung')
    if bc in ('MISSING', 'CONFLICT'):
        ly.append(f'bằng chứng {bc}: ' + '; '.join(tt.get('bang_chung_chi_tiet') or [])[:160])
    if bc == 'STALE':
        ly.append('kho BCTC cũ hơn trang — chờ cập nhật kỳ mới')
    if not dg.get('co'):
        ly.append('không định giá được: ' + str(dg.get('ly_do')))
    eq = _v(ct, 'von_chu_so_huu')
    if eq is not None and eq <= 0:
        ly.append('vốn chủ sở hữu âm')
    if ct.get('loai_bctc') == 'thuong':
        nd = _v(ct, 'no_vay_rong_tren_ebitda')
        lv = _v(ct, 'bao_phu_lai_vay')
        if nd is not None and nd > 6:
            ly.append(f'nợ vay ròng/EBITDA {nd:.1f} > 6')
        if lv is not None and lv < 1.5 and (_v(ct, 'no_vay') or 0) > 0:
            ly.append(f'bao phủ lãi vay {lv:.1f} < 1,5')
    if ct.get('loai_bctc') == 'ngan_hang':
        nx, bp = _v(ct, 'no_xau'), _v(ct, 'bao_phu_no_xau')
        if nx is not None and bp is not None and nx > 0.03 and bp < 0.5:
            ly.append(f'nợ xấu {nx:.1%} > 3% và bao phủ {bp:.0%} < 50%')
    if tt.get('nghien_cuu') == 'NGOAI_RO':
        ly.append('ngoài rổ 120')
    return ly


def _kiem_chung(kc: list[dict] | None) -> float | None:
    """Tỷ lệ mốc kiểm chứng ĐÃ CHẤM (trang_thai 'dong', build.py chấm theo BCTC/giá) ra ĐÚNG/ĐẠT. None = chưa mốc nào đóng."""
    dong = [k for k in (kc or []) if isinstance(k, dict) and k.get('trang_thai') == 'dong' and k.get('ket_qua')]
    if not dong:
        return None
    return sum(1 for k in dong if k.get('ket_qua') in ('ĐÚNG', 'ĐẠT')) / len(dong)


def cham(ro: list[str], CT: dict[str, dict], DG: dict[str, dict], TT: dict[str, dict], LUAN: dict[str, dict],
         lk: dict[str, dict], KC: dict[str, list] | None = None) -> dict[str, dict]:
    """→ {mã: {diem, thanh_phan, cong, nhom}} cho mọi mã trong rổ."""
    nhom: dict[str, list[str]] = {}
    for m in ro:
        nhom.setdefault((CT.get(m) or {}).get('nhom') or '?', []).append(m)
    p: dict[str, dict[str, float]] = {m: {} for m in ro}
    pct_dg: dict[str, float] = {}
    for ng, ds in nhom.items():
        tai_chinh = ng in ('ngan_hang', 'chung_khoan', 'bao_hiem')
        # A. catalyst / thay đổi kinh tế đã xảy ra
        a1 = _pct({m: _v(CT[m], 'tang_lnst_quy_yoy') for m in ds})
        a2 = _pct({m: _v(CT[m], 'tang_lnst_ttm') for m in ds})
        if ng == 'ngan_hang':
            a3 = _pct({m: _v(CT[m], 'tang_cho_vay_yoy') for m in ds})
            a4 = _pct({m: _v(CT[m], 'no_xau_thay_doi_yoy') for m in ds}, cao_tot=False)
        elif tai_chinh:
            a3 = a4 = {m: 0.5 for m in ds}
        else:
            a3 = _pct({m: _v(CT[m], 'tang_doanh_thu_quy_yoy') for m in ds})
            a4 = _pct({m: _v(CT[m], 'bien_gop_quy_thay_doi_yoy') for m in ds})
        # C. định giá: thứ hạng base upside trong nhóm, phạt độ tin cậy thấp
        c1 = _pct({m: ((DG[m].get('kich_ban') or {}).get('base') or {}).get('so_voi_gia') if DG[m].get('co') else None for m in ds})
        c2 = _pct({m: ((DG[m].get('kich_ban') or {}).get('bear') or {}).get('so_voi_gia') if DG[m].get('co') else None for m in ds})
        # D. chất lượng / rủi ro
        d1 = _pct({m: _v(CT[m], 'roe_ttm') for m in ds})
        if ng == 'ngan_hang':
            d2 = _pct({m: _v(CT[m], 'bao_phu_no_xau') for m in ds})
            d3 = _pct({m: _v(CT[m], 'no_xau') for m in ds}, cao_tot=False)
        elif tai_chinh:
            d2 = _pct({m: _v(CT[m], 'don_bay_tai_san_von') for m in ds}, cao_tot=False)
            d3 = {m: 0.5 for m in ds}
        else:
            d2 = _pct({m: _v(CT[m], 'cfo_tren_lnst') for m in ds})
            d3 = _pct({m: _v(CT[m], 'no_vay_rong_tren_ebitda') for m in ds}, cao_tot=False)
        # E. thời điểm: sức mạnh giá tương đối (RS của bot) — chỉ hỗ trợ, không thay luận điểm
        e1 = _pct({m: (lk.get(m) or {}).get('rs') for m in ds})
        for m in ds:
            t = LUAN.get(m) or {}
            kc = _kiem_chung((KC or {}).get(m))
            co_the = 1.0 if isinstance(t.get('the_catalyst'), dict) and t['the_catalyst'].get('catalyst') else 0.0
            bc = BC_DIEM.get((TT.get(m) or {}).get('bang_chung'), 0.0)
            if (TT.get(m) or {}).get('bang_chung') == 'PARTIAL' and (TT.get(m) or {}).get('doi_chieu') == 0:
                bc = BC_DIEM_CHUA_DOI_CHIEU         # số API chưa đối chiếu chéo được với nguồn thứ hai
            tc = 0.7 if (DG[m].get('tin_cay') == 'thap') else 1.0
            pct_dg[m] = c1[m]
            p[m] = dict(
                catalyst=(a1[m] + a2[m] + a3[m] + a4[m]) / 4,
                bang_chung=0.6 * bc + 0.25 * co_the + 0.15 * (kc if kc is not None else 0.5),
                dinh_gia=tc * (0.7 * c1[m] + 0.3 * c2[m]),
                chat_luong=(d1[m] + d2[m] + d3[m]) / 3,
                thoi_diem=e1[m])
    out = {}
    for m in ro:
        tp = p[m]
        diem = sum(TRONG_SO[k] * tp[k] for k in ('catalyst', 'bang_chung', 'dinh_gia', 'chat_luong', 'thoi_diem'))
        cg = cong_cung(m, CT.get(m) or {}, DG.get(m) or {}, TT.get(m) or {})
        out[m] = dict(diem=round(diem, 2), thanh_phan={k: round(TRONG_SO[k] * v, 2) for k, v in tp.items()}, cong=cg,
                      nhom=(CT.get(m) or {}).get('nhom'), pct_dinh_gia_nhom=round(pct_dg.get(m, 0.5), 3))
    return out


def chon(D: dict[str, dict], DG: dict[str, dict], ghi_de: dict | None = None) -> dict:
    """Từ điểm → Top 20 → Pitch 8 → Tầm soát 5. Không ép đủ. Ghi đè tay: {'them': {tang: [mã]}, 'bo': [mã], 'ly_do': ...}."""
    ghi_de = ghi_de or {}
    bo = set(ghi_de.get('bo') or [])
    qua = sorted((m for m, v in D.items() if not v['cong'] and m not in bo), key=lambda m: (-D[m]['diem'], m))
    top20 = [m for m in qua if D[m]['diem'] >= DIEM_SAN_TOP20][:SO_TOI_DA['top20']]

    def _loc(ds, so, toi_da_nhom, dieu_kien):
        out, dem = [], {}
        for m in ds:
            if len(out) >= so:
                break
            ng = D[m]['nhom']
            if dem.get(ng, 0) >= toi_da_nhom or not dieu_kien(m):
                continue
            out.append(m)
            dem[ng] = dem.get(ng, 0) + 1
        return out

    def base_up(m):
        return ((DG[m].get('kich_ban') or {}).get('base') or {}).get('so_voi_gia') or -1

    def rr(m):
        return DG[m].get('ty_le_len_xuong')

    def qua_dinh_gia(m):
        if base_up(m) > 0:
            return True
        # định giá máy tin cậy thấp (BĐS cần RNAV, DN lỗ…) lệch âm cả nhóm → so trong nhóm thay vì so với 0
        return DG[m].get('tin_cay') == 'thap' and D[m].get('pct_dinh_gia_nhom', 0) >= PCT_DINH_GIA_TIN_CAY_THAP

    pitch8 = _loc(top20, SO_TOI_DA['pitch8'], TOI_DA_MOT_NHOM['pitch8'], qua_dinh_gia)
    ts = sorted(pitch8, key=lambda m: (-(rr(m) or 0), -D[m]['diem']))
    tam_soat5 = _loc(ts, SO_TOI_DA['tam_soat5'], TOI_DA_MOT_NHOM['tam_soat5'], lambda m: base_up(m) > 0.10 and (rr(m) or 0) >= 1.0)
    for tang, ds in ((ghi_de.get('them') or {}).items()):
        tgt = dict(top20=top20, pitch8=pitch8, tam_soat5=tam_soat5).get(tang)
        if tgt is not None:
            for m in ds:
                if m not in tgt and m in D:
                    tgt.append(m)
    ly_do_loai = {}
    for m in top20:
        if m not in pitch8:
            ly_do_loai[m] = ('định giá base ≤ 0' if not qua_dinh_gia(m) else 'đã đủ chỗ / giới hạn nhóm ngành') + ' — dừng ở Top 20'
    for m in pitch8:
        if m not in tam_soat5:
            ly_do_loai[m] = ('base ≤ +10%' if base_up(m) <= 0.10 else ('tỷ lệ lên/xuống < 1' if (rr(m) or 0) < 1 else 'đã đủ chỗ / giới hạn nhóm')) + ' — dừng ở Pitch 8'
    return dict(top20=top20, pitch8=pitch8, tam_soat5=tam_soat5, ly_do_dung=ly_do_loai,
                vuong_cong={m: v['cong'] for m, v in D.items() if v['cong']},
                duoi_san=[m for m in qua if D[m]['diem'] < DIEM_SAN_TOP20])


def tang(sel: dict) -> dict[str, str]:
    out = {}
    for m in sel['top20']:
        out[m] = 'TOP20'
    for m in sel['pitch8']:
        out[m] = 'PITCH8'
    for m in sel['tam_soat5']:
        out[m] = 'TAM_SOAT5'
    return out


def _ky(d: date) -> str:
    return f'{d.year}Q{(d.month - 1) // 3 + 1}'


def chay(ro: list[str], CT, DG, TT, LUAN, lk, hom_nay: date, gia: dict[str, float], phien_ban_du_lieu: dict,
         KC: dict[str, list] | None = None) -> dict:
    """Tính điểm hôm nay; CHỐT danh sách nếu quý này chưa chốt. Ghi pheu.json (hiện hành) + pheu_so.json (sổ chốt, chỉ nối thêm)."""
    D = cham(ro, CT, DG, TT, LUAN, lk, KC)
    ghi_de = IO.rj(IO.STATE / 'pheu_ghi_de.json', {}) or {}
    sel_nay = chon(D, DG, ghi_de)
    so = IO.rj(IO.STATE / 'pheu_so.json', []) or []
    ky = _ky(hom_nay)
    # chốt một lần mỗi quý CHO MỖI phiên bản logic phễu: đổi logic (sửa lỗi) giữa quý → chốt lại, ghi lý do, không xoá lần cũ
    chot = next((x for x in reversed(so) if x.get('ky') == ky and (x.get('trong_so') or {}).get('phien_ban') == TRONG_SO['phien_ban']), None)
    truoc = next((x for x in reversed(so) if x.get('ky') == ky), None)
    if chot is None:
        chot = dict(ky=ky, ngay=hom_nay.isoformat(), trong_so=TRONG_SO, top20=sel_nay['top20'], pitch8=sel_nay['pitch8'],
                    tam_soat5=sel_nay['tam_soat5'], ly_do_dung=sel_nay['ly_do_dung'], ghi_de=ghi_de,
                    diem={m: D[m] for m in set(sel_nay['top20'])}, gia_luc_chot={m: gia.get(m) for m in sel_nay['top20']},
                    phien_ban_du_lieu=phien_ban_du_lieu,
                    ly_do_chot=('chốt lại giữa quý: đổi phiên bản logic phễu ' + str((truoc.get('trong_so') or {}).get('phien_ban'))
                                + ' → ' + TRONG_SO['phien_ban'] + ' (lần chốt cũ giữ nguyên trong sổ)') if truoc else 'chốt đầu quý')
        chot['id'] = hashlib.sha1(json.dumps({k: chot[k] for k in ('ky', 'top20', 'pitch8', 'tam_soat5')}, sort_keys=True).encode()).hexdigest()[:10]
        so.append(chot)
        IO.wj(IO.STATE / 'pheu_so.json', so)
    # thứ hạng hôm nay so với danh sách đã chốt — không đổi danh sách, chỉ báo
    xep = sorted((m for m in D if not D[m]['cong']), key=lambda m: -D[m]['diem'])
    hang = {m: i + 1 for i, m in enumerate(xep)}
    bien_dong = dict(vao_top20_hom_nay=[m for m in sel_nay['top20'] if m not in chot['top20']],
                     roi_top20_hom_nay=[m for m in chot['top20'] if m not in sel_nay['top20']])
    out = dict(ngay=hom_nay.isoformat(), ky_chot=chot['ky'], ngay_chot=chot['ngay'], id_chot=chot.get('id'), trong_so=TRONG_SO,
               top20=chot['top20'], pitch8=chot['pitch8'], tam_soat5=chot['tam_soat5'], ly_do_dung=chot.get('ly_do_dung') or {},
               diem=D, hang_hom_nay=hang, bien_dong_hom_nay=bien_dong, vuong_cong=sel_nay['vuong_cong'],
               duoi_san=sel_nay['duoi_san'], tang=tang(chot),
               luu_y='Top 20/8/5 là ưu tiên NGHIÊN CỨU, không phải lệnh mua; READY chỉ đến từ Tầm soát CONFIRMED.')
    IO.wj(IO.STATE / 'pheu.json', out)
    return out
