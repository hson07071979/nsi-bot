# -*- coding: utf-8 -*-
"""PHỄU 120 → TOP 20 → PITCH 8 → TẦM SOÁT 5 (NSI V4 — làm lại 22/11/2026 theo anh Sơn).

Bản v0 (sáng 22/11) để MÁY tự chấm bằng số (LNST, ROE, biên…) → BSR lọt Pitch/Tầm soát vì lợi nhuận đỉnh chu kỳ.
Anh Sơn chốt lại: máy chỉ SÀNG (sang.py) và KIỂM TRA (cham.kiem); CLAUDE chấm thang 30/25/20/15/10 có lý do (cham.py);
trường phái phục hồi / đáy chu kỳ + 4 điều kiện mã bị hạ định giá.

  120 ─ máy sàng ─→ hàng chờ (qua cổng cứng + có cờ phục hồi) ─ Claude đọc hồ sơ, viết phiếu chấm ─→
  Top 20  = phiếu kỳ này, sau khi máy hạ điểm không khớp bằng chứng, điểm ≥ 50, không vướng cổng      (không ép đủ)
  Pitch 8 = Top 20 có đủ 7 câu pitch, định giá ≥ 10/20, catalyst ≥ 12/30, tối đa 3 mã/nhóm ngành                         (không ép đủ)
  Tầm soát 5 = Pitch 8 xếp theo điểm, không cờ ĐỈNH CHU KỲ chưa giải thích, tối đa 2 mã/nhóm           (không ép đủ)
11/12/2026 (rổ 150 + đối chiếu trang Phân tích): Tầm soát 5 chỉ nhận mã có báo cáo Phân tích KHÔNG tiêu cực (TÍCH CỰC hoặc
QUAN SÁT) — port giải ngân vào mã mà chính báo cáo của NSI thấy giá đã cao hơn giá trị cơ sở là tự mâu thuẫn. Chưa có báo cáo
(port đọc được index) cũng dừng ở Pitch 8. Không đọc được trang Phân tích (pt=None) → bỏ qua điều kiện này, chạy như cũ.
Không mã nào tự thành READY (chỉ Tầm soát CONFIRMED). Chốt theo quý; đổi logic hoặc số phiếu chấm trong quý → chốt lại,
sổ chỉ nối thêm. Chưa có phiếu chấm nào → Top 20 rỗng, trang hiện HÀNG CHỜ cho Claude — đúng thiết kế, không phải lỗi.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date

from . import cham as CH
from . import luu as IO
from . import pt as PT

TRONG_SO = dict(phien_ban='v4-ro150-doi-chieu-phan-tich-2026-12-11', **CH.THANG)
SO_TOI_DA = dict(top20=20, pitch8=8, tam_soat5=5)
CATALYST_PITCH = 12          # anh Sơn 22/11: catalyst yếu không được vào Pitch nhờ định giá
DIEM_SAN_TOP20 = 50.0
TOI_DA_MOT_NHOM = dict(pitch8=3, tam_soat5=2)


def _ky(d: date) -> str:
    return f'{d.year}Q{(d.month - 1) // 3 + 1}'


def _dinh_ck(k: dict) -> bool:
    return any('ĐỈNH CHU KỲ' in h for h in k['ha'])


def _pt_ok(pt: dict | None, m: str) -> bool:
    if pt is None:
        return True
    x = pt.get(m) or {}
    return bool(x.get('co_bao_cao')) and x.get('nhan') in ('TICH_CUC', 'QUAN_SAT')


def _pt_ly(pt: dict | None, m: str) -> str:
    x = (pt or {}).get(m) or {}
    if not x.get('co_bao_cao'):
        return 'chưa có báo cáo Phân tích'
    return f"báo cáo Phân tích {x.get('ten_nhan') or x.get('nhan')} ({(x.get('tiem_nang') or 0):+.0%})"


def chon(S: dict, K: dict[str, dict], ghi_de: dict | None = None, pt: dict | None = None) -> dict:
    """S = sang.sang(...); K = {mã: cham.kiem(...)}."""
    ghi_de = ghi_de or {}
    bo = set(ghi_de.get('bo') or [])
    ok = [m for m, k in K.items() if not k['cu'] and m in S['ma'] and not S['ma'][m]['cong'] and m not in bo]
    ok.sort(key=lambda m: (-K[m]['diem'], m))
    top20 = [m for m in ok if K[m]['diem'] >= DIEM_SAN_TOP20][:SO_TOI_DA['top20']]

    def _loc(ds, so, tdn, dk):
        out, dem = [], {}
        for m in ds:
            if len(out) >= so:
                break
            ng = S['ma'][m].get('nhom')
            if dem.get(ng, 0) >= tdn or not dk(m):
                continue
            out.append(m)
            dem[ng] = dem.get(ng, 0) + 1
        return out

    pitch8 = _loc(top20, SO_TOI_DA['pitch8'], TOI_DA_MOT_NHOM['pitch8'],
                  lambda m: K[m]['du_pitch'] and K[m]['thanh_phan']['dinh_gia'] >= 10
                  and K[m]['thanh_phan']['catalyst'] >= CATALYST_PITCH)
    tam_soat5 = _loc(pitch8, SO_TOI_DA['tam_soat5'], TOI_DA_MOT_NHOM['tam_soat5'],
                     lambda m: not _dinh_ck(K[m]) and _pt_ok(pt, m))
    for t, ds in (ghi_de.get('them') or {}).items():
        tgt = dict(top20=top20, pitch8=pitch8, tam_soat5=tam_soat5).get(t)
        if tgt is not None:
            tgt.extend(m for m in ds if m not in tgt and m in S['ma'])
    ly = {}
    for m in ok:
        if m not in top20:
            ly[m] = f"điểm {K[m]['diem']} < {DIEM_SAN_TOP20:.0f}" if K[m]['diem'] < DIEM_SAN_TOP20 else 'Top 20 đã đủ chỗ'
    for m in top20:
        if m not in pitch8:
            ly[m] = ('chưa đủ 7 câu pitch' if not K[m]['du_pitch'] else
                     ('định giá < 10/20' if K[m]['thanh_phan']['dinh_gia'] < 10 else
                      (f'catalyst < {CATALYST_PITCH}/30' if K[m]['thanh_phan']['catalyst'] < CATALYST_PITCH else
                       'Pitch đã đủ chỗ / giới hạn nhóm'))) + ' — dừng ở Top 20'
    for m in pitch8:
        if m not in tam_soat5:
            ly[m] = ('đỉnh chu kỳ chưa giải thích' if _dinh_ck(K[m]) else (_pt_ly(pt, m) if not _pt_ok(pt, m) else
                     'Tầm soát đã đủ chỗ / giới hạn nhóm')) + ' — dừng ở Pitch 8'
    return dict(top20=top20, pitch8=pitch8, tam_soat5=tam_soat5, ly_do_dung=ly)


def tang(sel: dict) -> dict[str, str]:
    out = {m: 'TOP20' for m in sel['top20']}
    out.update({m: 'PITCH8' for m in sel['pitch8']})
    out.update({m: 'TAM_SOAT5' for m in sel['tam_soat5']})
    return out


def chay(ro: list[str], S: dict, TT: dict, DG: dict, hom_nay: date, gia: dict, phien_ban_du_lieu: dict,
         pt: dict | None = None) -> dict:
    ky = _ky(hom_nay)
    phieu = CH.tat_ca()
    K = {m: CH.kiem(ph, S['ma'].get(m) or {}, (TT or {}).get(m) or {}, (DG or {}).get(m) or {}, ky, (pt or {}).get(m))
         for m, ph in phieu.items() if m in ro}
    so_phieu = len([m for m in K if not K[m]['cu']])
    ghi_de = IO.rj(IO.STATE / 'pheu_ghi_de.json', {}) or {}
    sel = chon(S, K, ghi_de, pt)
    so = IO.rj(IO.STATE / 'pheu_so.json', []) or []
    chot = next((x for x in reversed(so) if x.get('ky') == ky and (x.get('trong_so') or {}).get('phien_ban') == TRONG_SO['phien_ban']
                 and x.get('so_phieu') == so_phieu), None)
    truoc = next((x for x in reversed(so) if x.get('ky') == ky), None)
    if chot is None:
        if truoc and (truoc.get('trong_so') or {}).get('phien_ban') != TRONG_SO['phien_ban']:
            ly_do = f"chốt lại trong quý: đổi logic {(truoc.get('trong_so') or {}).get('phien_ban')} → {TRONG_SO['phien_ban']} (lần chốt cũ giữ nguyên)"
        elif truoc:
            ly_do = f"chốt lại trong quý: số phiếu chấm {truoc.get('so_phieu')} → {so_phieu} (lần chốt cũ giữ nguyên)"
        else:
            ly_do = 'chốt đầu quý'
        chot = dict(ky=ky, ngay=hom_nay.isoformat(), trong_so=TRONG_SO, top20=sel['top20'], pitch8=sel['pitch8'],
                    tam_soat5=sel['tam_soat5'], ly_do_dung=sel['ly_do_dung'], ghi_de=ghi_de, so_phieu=so_phieu,
                    diem={m: K[m] for m in K if not K[m]['cu']}, gia_luc_chot={m: gia.get(m) for m in K},
                    phien_ban_du_lieu=phien_ban_du_lieu, ly_do_chot=ly_do)
        chot['id'] = hashlib.sha1(json.dumps({k: chot[k] for k in ('ky', 'top20', 'pitch8', 'tam_soat5', 'so_phieu')},
                                             sort_keys=True).encode()).hexdigest()[:10]
        so.append(chot)
        IO.wj(IO.STATE / 'pheu_so.json', so)
    out = dict(ngay=hom_nay.isoformat(), ky_chot=chot['ky'], ngay_chot=chot['ngay'], id_chot=chot.get('id'), trong_so=TRONG_SO,
               top20=chot['top20'], pitch8=chot['pitch8'], tam_soat5=chot['tam_soat5'], ly_do_dung=chot.get('ly_do_dung') or {},
               doi_chieu_pt={m: v for m in K if (v := PT.doi_chieu(m, K[m], (pt or {}).get(m)))},
               cham=K, da_cham=sorted(m for m in K if not K[m]['cu']),
               hang_cho=[m for m in S['hang_cho'] if m not in K or K[m]['cu']],
               vuong_cong={m: v['cong'] for m, v in S['ma'].items() if v['cong']}, tang=tang(chot),
               luu_y='Máy chỉ sàng và kiểm tra; điểm là của Claude (có lý do, có bằng chứng). Top 20/8/5 là ưu tiên NGHIÊN CỨU, '
                     'không phải lệnh mua; READY chỉ đến từ Tầm soát CONFIRMED.')
    IO.wj(IO.STATE / 'pheu.json', out)
    return out
