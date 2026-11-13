# -*- coding: utf-8 -*-
"""Nối hồ sơ doanh nghiệp v2 (NSI_PORT_INTELLIGENCE_V3/data/ho_so_v2/<MÃ>.json) vào lớp Port Intelligence — 14/11/2026.

Vai trò từng nguồn (không trộn):
  · port-data `port/ho_so/<MÃ>.json`  = hồ sơ ĐANG HIỂN THỊ trên /port/ho-so. File này không bị đụng tới.
  · repo `ho_so_v2/<MÃ>.json`         = sổ BẰNG CHỨNG của hồ sơ (số liệu có nguồn/trang, mâu thuẫn nguồn, trạng thái QA).
    Mã nào có file v2 thì trạng thái QA của mã đó lấy từ đây thay cho rubric quét văn xuôi cũ.

Nguyên tắc an toàn — máy chỉ được HẠ, không bao giờ được NÂNG:
  · QA_PASS chỉ có hiệu lực khi file ghi `qa.trang_thai = QA_PASS` VÀ có `qa.nguoi_duyet` là người (không phải Claude/AI/bot)
    VÀ qua hết các phép kiểm cơ học dưới đây. Trượt một phép → hạ về NEEDS_EVIDENCE kèm lý do.
  · Không có đường nào để mã này tự đặt QA_PASS; `danh_gia` không ghi file.
  · Lỗi đọc file → coi như không có v2 (quay về rubric cũ), không chặn lượt chạy.
Tắt hẳn: intel.DUNG_HO_SO_V2 = False.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

MIN_VERIFIED = 8                      # số dòng VERIFIED tối thiểu (có nguồn gốc + trang)
NGUON_GOC = ('BCTC_GOC',)             # loại nguồn được tính là gốc
_MAY = re.compile(r'claude|\bai\b|\bbot\b|gpt|gemini|máy', re.I)


def doc(thu_muc: Path) -> dict:
    out = {}
    if not thu_muc or not Path(thu_muc).is_dir():
        return out
    for p in sorted(Path(thu_muc).glob('*.json')):
        try:
            hs = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if isinstance(hs, dict) and hs.get('schema') == 2 and isinstance(hs.get('so_lieu'), list):
            out[p.stem.upper()] = hs
    return out


def _ky_khop(ky: str, quy_moi: str | None) -> bool:
    """'Q3/26' khớp 'Q3/26', '9T/26', '30/09/2026'."""
    if not quy_moi or not ky:
        return False
    m = re.match(r'Q(\d)/(\d\d)$', quy_moi)
    if not m:
        return False
    q, y = int(m.group(1)), m.group(2)
    het = {1: '31/03', 2: '30/06', 3: '30/09', 4: '31/12'}[q]
    return ky == quy_moi or ky == f'{q * 3}T/{y}' or ky == f'{het}/20{y}' or (q == 4 and ky in (f'20{y}', f'12T/{y}'))


def danh_gia(hs: dict, quy_moi: str | None) -> dict:
    """→ {qa, qa_khai_bao, ly_do[], so_verified, so_secondary, so_pending, verified_quy_moi, nguon_goc[], mau_thuan_mo}."""
    ng = {n.get('id'): n for n in hs.get('nguon_ct') or [] if isinstance(n, dict)}
    sl = [s for s in hs.get('so_lieu') or [] if isinstance(s, dict)]

    def goc_hop_le(s):
        n = ng.get(s.get('nguon')) or {}
        return (s.get('trang_thai') == 'VERIFIED' and n.get('loai') in NGUON_GOC and str(n.get('url_hoac_so_van_ban') or '').strip()
                and str(s.get('trang') or '').strip() and s.get('ngay_kiem'))
    ver = [s for s in sl if goc_hop_le(s)]
    ver_sai = [s.get('id') for s in sl if s.get('trang_thai') == 'VERIFIED' and not goc_hop_le(s)]
    ver_moi = [s for s in ver if _ky_khop(str(s.get('ky') or ''), quy_moi)]
    pending = [s for s in sl if s.get('trang_thai') == 'SOURCE_PENDING']
    mt_mo = [m for m in hs.get('mau_thuan') or [] if not (isinstance(m, dict) and m.get('da_dong'))]
    vb = hs.get('trang_thai_van_ban') or {}
    vb_cho = sorted(k for k, v in vb.items() if v == 'SOURCE_PENDING') if isinstance(vb, dict) else ['?']
    qa = hs.get('qa') or {}
    khai = qa.get('trang_thai') or 'NEEDS_EVIDENCE'
    nd = str(qa.get('nguoi_duyet') or '').strip()

    ly = []
    if ver_sai:
        ly.append(f"{len(ver_sai)} dòng ghi VERIFIED nhưng thiếu nguồn gốc/URL/trang/ngày kiểm ({', '.join(map(str, ver_sai[:4]))})")
    if len(ver) < MIN_VERIFIED:
        ly.append(f'{len(ver)}/{MIN_VERIFIED} số VERIFIED từ BCTC gốc có trang')
    if quy_moi and not ver_moi:
        ly.append(f'chưa có số VERIFIED của kỳ {quy_moi}')
    if pending:
        ly.append(f'{len(pending)} số còn SOURCE_PENDING')
    if mt_mo:
        ly.append(f'{len(mt_mo)} mâu thuẫn nguồn chưa đóng')
    if vb_cho:
        ly.append('văn xuôi chưa đối chiếu nguồn: ' + ', '.join(vb_cho))
    if not nd:
        ly.append('chưa có người duyệt (qa.nguoi_duyet)')
    elif _MAY.search(nd):
        ly.append('người duyệt phải là người, không phải máy')

    if khai == 'QA_PASS':
        hieu_luc = 'QA_PASS' if not ly else 'NEEDS_EVIDENCE'
    else:
        hieu_luc = khai if khai in ('NEEDS_REWRITE', 'NEEDS_EVIDENCE', 'STALE') else 'NEEDS_EVIDENCE'
        if not ly:
            ly.append('đủ điều kiện cơ học — chờ người duyệt đặt QA_PASS')
    return dict(qa=hieu_luc, qa_khai_bao=khai, ly_do=ly, so_verified=len(ver), so_secondary=sum(1 for s in sl if s.get('trang_thai') == 'SECONDARY'),
                so_pending=len(pending), verified_quy_moi=len(ver_moi), mau_thuan_mo=len(mt_mo),
                nguon_goc=[dict(ten=n.get('ten'), ngay=n.get('ngay'), url=n.get('url_hoac_so_van_ban'))
                           for n in ng.values() if n.get('loai') in NGUON_GOC],
                nhan_xet=list(hs.get('nhan_xet_bctc_goc') or [])[:4], con_thieu=list(hs.get('nguon_goc_con_thieu') or [])[:8])
