# -*- coding: utf-8 -*-
"""KHO BCTC CỦA LỌC PORT — đọc một lần, dùng nhiều lần (NSI V4, 22/11/2026).

Vấn đề cũ: BCTC từng dòng chỉ nằm trong cache GitHub Actions (ghi đè mỗi đêm, không phiên bản), không có bảng cân đối,
không có thuyết minh, không lưu ngày công bố/ngày sửa. Bảng 12 quý trên trang chỉ có nhãn quý.

Kho này (port/state/v4/facts/<MÃ>.json, về nhánh port-data):
  · 4 bảng theo mã dòng Vietcap IQ: kq (KQKD), cd (CĐKT), lc (LCTT), tm (THUYẾT MINH dạng số) — tối đa SO_QUY quý gần nhất
    + các năm. Bot giao dịch KHÔNG lấy CĐKT/thuyết minh; Lọc Port tự lấy (cùng nguồn Vietcap, không đụng fetch_funda.py).
  · mỗi kỳ: period_end, published_at (publicDate của Vietcap), vietcap_cap_nhat (updateDate), ingested_at (lúc ghi kho).
  · đơn vị: ĐỒNG, như Vietcap trả. Giá cổ phiếu ở nơi khác là NGHÌN ĐỒNG — đừng trộn.
  · SỬA SỐ KHÔNG GHI ĐÈ LỊCH SỬ: một số đã có trong kho mà lần lấy sau khác đi → giá trị mới vào bảng, giá trị cũ vào `sua`
    (kỳ, bảng, mã dòng, cũ, mới, lúc phát hiện). Kỳ đã có mà lần sau mất (Vietcap trả thiếu) → GIỮ số cũ, ghi `thieu`.
  · chạy lại cùng đầu vào → file y hệt (idempotent; `lay_luc` chỉ đổi khi nội dung đổi).
  · trạng thái kiểm chứng: số từ API = 'thu_cap' (Partially verified). Chỉ thành 'goc' khi khớp BCTC gốc (PDF) — xem
    doi_chieu_goc() và hồ sơ v2 (NSI_PORT_INTELLIGENCE_V3/data/ho_so_v2).
Từ điển tên dòng (titleVi, cấp, dòng cha) lưu riêng theo mã: facts/_tu_dien/<MÃ>.json (ngân hàng/CK/bảo hiểm khác mã dòng).
"""
from __future__ import annotations

import hashlib
import json
import threading
import time
from datetime import date

from . import luu as IO

SO_QUY = 20                      # 5 năm quý gần nhất
BANG = (('INCOME_STATEMENT', 'kq'), ('BALANCE_SHEET', 'cd'), ('CASH_FLOW', 'lc'), ('NOTE', 'tm'))
TIEN_TO = ('is', 'bs', 'cf', 'no')
NGUON = 'Vietcap IQ /company/{ma}/financial-statement'
B = 'https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/'
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
     'Accept': 'application/json, text/plain, */*', 'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
     'Origin': 'https://iq.vietcap.com.vn', 'Referer': 'https://iq.vietcap.com.vn/'}
KHOANG = 0.25                    # giây giữa hai request (nhẹ tay hơn bot: 0.18)
_khoa = threading.Lock()
_sau = [0.0]
_ses = threading.local()


def _get(url: str, params: dict | None = None, thu: int = 4):
    import requests
    if not getattr(_ses, 's', None):
        _ses.s = requests.Session()
        _ses.s.headers.update(H)
    loi = None
    for lan in range(thu):
        with _khoa:
            cho = max(0.0, _sau[0] - time.monotonic())
            _sau[0] = max(time.monotonic(), _sau[0]) + KHOANG
        if cho:
            time.sleep(cho)
        try:
            r = _ses.s.get(url, params=params, timeout=45)
            if r.status_code == 200:
                j = r.json()
                if isinstance(j, dict) and j.get('successful') is False:
                    loi = 'successful=false'
                else:
                    return j
            elif r.status_code in (400, 404):
                return None
            else:
                loi = f'HTTP {r.status_code}'
        except Exception as e:  # noqa: BLE001 — mạng chập chờn: thử lại
            loi = type(e).__name__
        time.sleep(1.5 * (lan + 1))
    raise RuntimeError(f'Vietcap {url} {params}: {loi}')


def nhan(y: int, q: int) -> str:
    return f'Q{q}/{str(y)[2:]}'


def het_quy(y: int, q: int) -> str:
    return {1: f'{y}-03-31', 2: f'{y}-06-30', 3: f'{y}-09-30', 4: f'{y}-12-31'}[q]


def _ngay(s) -> str | None:
    return str(s)[:10] if s else None


def _so(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def lay_tho(ma: str) -> dict:
    """Gọi Vietcap: 4 bảng + từ điển. Lỗi mạng → RuntimeError (không trả nửa chừng)."""
    out = {}
    for sec, k in BANG:
        j = _get(B + ma + '/financial-statement', {'section': sec})
        d = (j or {}).get('data') if isinstance(j, dict) else None
        out[k] = d if isinstance(d, dict) else {'quarters': [], 'years': []}
    j = _get(B + ma + '/financial-statement/metrics')
    out['tu_dien'] = (j or {}).get('data') if isinstance(j, dict) else None
    return out


def chuan_hoa(ma: str, tho: dict, luc: str) -> tuple[dict, dict | None]:
    """Thô Vietcap → (bản chuẩn của lần lấy này, từ điển). Chưa gộp với kho cũ."""
    ky_q: dict[tuple, dict] = {}
    ky_y: dict[int, dict] = {}
    bang_q: dict[str, dict[tuple, dict]] = {}
    bang_y: dict[str, dict[int, dict]] = {}
    for _, k in BANG:
        d = tho.get(k) or {}
        bang_q[k], bang_y[k] = {}, {}
        for r in d.get('quarters') or []:
            y, q = r.get('yearReport'), r.get('lengthReport')
            if not (y and q in (1, 2, 3, 4)):
                continue
            key = (int(y), int(q))
            bang_q[k][key] = {f: _so(v) for f, v in r.items() if f[:2] in TIEN_TO and _so(v) is not None}
            m = ky_q.setdefault(key, dict(ky=nhan(*key), nam=key[0], quy=key[1], period_end=het_quy(*key)))
            pb, up = _ngay(r.get('publicDate')), r.get('updateDate')
            if pb and (not m.get('published_at') or pb < m['published_at']):
                m['published_at'] = pb
            if up and (not m.get('vietcap_cap_nhat') or str(up) > m['vietcap_cap_nhat']):
                m['vietcap_cap_nhat'] = str(up)[:19]
        for r in d.get('years') or []:
            y = r.get('yearReport')
            if not y:
                continue
            bang_y[k][int(y)] = {f: _so(v) for f, v in r.items() if f[:2] in TIEN_TO and _so(v) is not None}
            m = ky_y.setdefault(int(y), dict(ky=f'N{y}', nam=int(y), period_end=f'{y}-12-31'))
            pb = _ngay(r.get('publicDate'))
            if pb and (not m.get('published_at') or pb < m['published_at']):
                m['published_at'] = pb
    keys = sorted(ky_q)[-SO_QUY:]
    nams = sorted(ky_y)[-8:]
    doc = dict(ma=ma, nguon=NGUON.format(ma=ma), don_vi='dong', kiem_chung='thu_cap',
               ky=[ky_q[k] for k in keys], nam=[ky_y[y] for y in nams],
               q={k: {key: bang_q[k].get(key, {}) for key in keys} for _, k in BANG},
               y={k: {y: bang_y[k].get(y, {}) for y in nams} for _, k in BANG})
    for m in doc['ky'] + doc['nam']:
        m.setdefault('ingested_at', luc)
    return doc, tho.get('tu_dien')


def _cot(doc: dict, phan: str, k: str) -> dict:
    """{mã dòng: [giá trị theo thứ tự kỳ]} — dạng lưu gọn."""
    ky = doc['ky'] if phan == 'q' else doc['nam']
    keys = [(m['nam'], m['quy']) for m in ky] if phan == 'q' else [m['nam'] for m in ky]
    hang = doc[phan][k]
    fields = sorted({f for key in keys for f in (hang.get(key) or {})})
    return {f: [(hang.get(key) or {}).get(f) for key in keys] for f in fields
            if any((hang.get(key) or {}).get(f) not in (None, 0) for key in keys)}


def _mo(doc: dict) -> dict:
    """Dạng lưu → dạng làm việc {phan: {bang: {key: {field: v}}}}."""
    out = dict(doc)
    for phan, kys in (('q', [(m['nam'], m['quy']) for m in doc.get('ky') or []]), ('y', [m['nam'] for m in doc.get('nam') or []])):
        out[phan] = {}
        for _, k in BANG:
            cols = (doc.get('bang_' + phan) or {}).get(k) or {}
            out[phan][k] = {key: {f: v[i] for f, v in cols.items() if i < len(v) and v[i] is not None} for i, key in enumerate(kys)}
    return out


def gop(cu: dict | None, moi: dict, luc: str) -> tuple[dict, dict]:
    """Gộp lần lấy mới vào kho cũ. → (doc lưu, thống kê). Không mất kỳ cũ, không ghi đè lịch sử."""
    tk = dict(ky_moi=[], so_sua=0, thieu=[])
    sua = list((cu or {}).get('sua') or [])
    thieu = list((cu or {}).get('thieu') or [])
    if cu:
        cu = _mo(cu)
        # kỳ cũ mà lần này không có → giữ
        for phan, kname in (('q', 'ky'), ('y', 'nam')):
            moi_keys = {(m['nam'], m.get('quy')) for m in moi[kname]}
            for m in cu.get(kname) or []:
                if (m['nam'], m.get('quy')) not in moi_keys:
                    moi[kname].append(m)
                    key = (m['nam'], m['quy']) if phan == 'q' else m['nam']
                    for _, k in BANG:
                        moi[phan][k][key] = (cu[phan][k].get(key) or {})
                    thieu.append(dict(ky=m['ky'], luc=luc, ghi_chu='Vietcap không trả kỳ này — giữ số đã lưu'))
            moi[kname].sort(key=lambda m: (m['nam'], m.get('quy') or 0))
        if 'q' in moi:
            keep = [(m['nam'], m['quy']) for m in moi['ky']][-SO_QUY:]
            moi['ky'] = [m for m in moi['ky'] if (m['nam'], m['quy']) in keep]
        cu_ky = {m['ky']: m for m in (cu.get('ky') or []) + (cu.get('nam') or [])}
        for m in moi['ky'] + moi['nam']:
            c = cu_ky.get(m['ky'])
            if c:
                m['ingested_at'] = c.get('ingested_at') or m.get('ingested_at')
                if c.get('published_at') and m.get('published_at') and c['published_at'] < m['published_at']:
                    m['published_at'] = c['published_at']        # ngày công bố: giữ ngày SỚM nhất từng thấy
            else:
                tk['ky_moi'].append(m['ky'])
        for phan, kname in (('q', 'ky'), ('y', 'nam')):
            for m in moi[kname]:
                key = (m['nam'], m['quy']) if phan == 'q' else m['nam']
                for _, k in BANG:
                    a, b = cu[phan][k].get(key) or {}, moi[phan][k].get(key) or {}
                    for f in sorted(set(a) | set(b)):
                        va, vb = a.get(f), b.get(f)
                        if va is None or va == vb:
                            continue
                        if vb is None:
                            b[f] = va          # lần này thiếu dòng → giữ số cũ
                            continue
                        if abs(va - vb) <= max(1.0, 1e-9 * abs(va)):
                            continue
                        sua.append(dict(ky=m['ky'], bang=k, dong=f, cu=va, moi=vb, phat_hien=luc))
                        tk['so_sua'] += 1
                    moi[phan][k][key] = b
    else:
        tk['ky_moi'] = [m['ky'] for m in moi['ky']]
    tk['thieu'] = thieu[len((cu or {}).get('thieu') or []):]
    doc = {k: v for k, v in moi.items() if k not in ('q', 'y')}
    doc['bang_q'] = {k: _cot(moi, 'q', k) for _, k in BANG}
    doc['bang_y'] = {k: _cot(moi, 'y', k) for _, k in BANG}
    doc['sua'] = sua
    doc['thieu'] = thieu[-50:]
    noi_dung = json.dumps({k: doc[k] for k in ('ky', 'nam', 'bang_q', 'bang_y', 'sua')}, sort_keys=True, ensure_ascii=False)
    doc['phien_ban'] = hashlib.sha1(noi_dung.encode()).hexdigest()[:12]
    if cu and cu.get('phien_ban') == doc['phien_ban']:
        doc['lay_luc'] = cu.get('lay_luc')
        doc['kiem_tra_luc'] = luc
    else:
        doc['lay_luc'] = luc
        doc['kiem_tra_luc'] = luc
    return doc, tk


def tu_dien_gon(td: dict | None) -> dict | None:
    if not isinstance(td, dict):
        return None
    out = {}
    for sec, k in BANG:
        for r in td.get(sec) or []:
            f = r.get('field')
            if f:
                out[f] = [k, r.get('titleVi') or r.get('fullTitleVi'), r.get('level'), (r.get('parent') or '').lower() or None]
    return out


def doc_kho(ma: str) -> dict | None:
    return IO.rj(IO.STATE / 'facts' / f'{ma}.json')


def mo(ma: str) -> dict | None:
    """Đọc kho một mã ở dạng làm việc: {'ky': [...], 'q': {bang: {(nam, quy): {dòng: số}}}, 'y': {...}}."""
    d = doc_kho(ma)
    return _mo(d) if d else None


def tu_dien(ma: str) -> dict:
    return IO.rj(IO.STATE / 'facts' / '_tu_dien' / f'{ma}.json', {}) or {}


def cap_nhat_ma(ma: str, luc: str | None = None, tho: dict | None = None) -> dict:
    luc = luc or IO.bay_gio()
    tho = tho if tho is not None else lay_tho(ma)
    moi, td = chuan_hoa(ma, tho, luc)
    if not moi['ky']:
        return dict(ma=ma, ok=False, ly_do='Vietcap không trả quý nào')
    doc, tk = gop(doc_kho(ma), moi, luc)
    IO.wj(IO.STATE / 'facts' / f'{ma}.json', doc, gon=True)
    tdg = tu_dien_gon(td)
    if tdg:
        IO.wj(IO.STATE / 'facts' / '_tu_dien' / f'{ma}.json', tdg, gon=True)
    return dict(ma=ma, ok=True, ky_cuoi=doc['ky'][-1]['ky'], **tk)


def can_lay(ma: str, hom_nay: date, ky_trang: str | None, tuoi_toi_da: int = 14) -> str | None:
    """Lý do cần lấy lại mã này (None = chưa cần). ky_trang = quý mới nhất mà trang web (bot) đang có cho mã."""
    d = doc_kho(ma)
    if not d or not d.get('ky'):
        return 'chưa có trong kho'
    cuoi = d['ky'][-1]['ky']
    if ky_trang and _thu_tu(ky_trang) > _thu_tu(cuoi):
        return f'trang đã có {ky_trang}, kho mới tới {cuoi}'
    kt = (d.get('kiem_tra_luc') or d.get('lay_luc') or '')[:10]
    if not kt or (hom_nay - date.fromisoformat(kt)).days >= tuoi_toi_da:
        return f'kiểm tra lần cuối {kt or "?"} (≥ {tuoi_toi_da} ngày)'
    return None


def _thu_tu(ky: str) -> int:
    q, yy = ky[1:].split('/')
    return (2000 + int(yy)) * 4 + int(q)


def chay(ds: list[str], hom_nay: date, ky_trang: dict[str, str] | None = None, toi_da: int = 30,
         het_gio: float | None = None) -> dict:
    """Cập nhật tăng dần: ưu tiên mã chưa có / có quý mới / lâu chưa kiểm tra. Tối đa `toi_da` mã mỗi lượt."""
    t0 = time.monotonic()
    can = []
    for ma in ds:
        ly = can_lay(ma, hom_nay, (ky_trang or {}).get(ma))
        if ly:
            uu = 0 if 'chưa có' in ly else (1 if 'trang đã có' in ly else 2)
            can.append((uu, ma, ly))
    can.sort()
    kq, loi = [], []
    for uu, ma, ly in can[:toi_da]:
        if het_gio and time.monotonic() - t0 > het_gio:
            loi.append(dict(ma=ma, loi='hết giờ lượt này — để lượt sau'))
            continue
        try:
            r = cap_nhat_ma(ma)
            r['ly_do'] = ly
            kq.append(r)
        except Exception as e:  # noqa: BLE001 — một mã hỏng không làm hỏng cả lượt
            loi.append(dict(ma=ma, loi=str(e)[:200]))
    bc = dict(luc=IO.bay_gio(), can_lay=len(can), da_lay=len(kq), loi=loi, so_sua=sum(r.get('so_sua', 0) for r in kq),
              ky_moi={r['ma']: r['ky_moi'] for r in kq if r.get('ky_moi')}, con_lai=max(0, len(can) - toi_da))
    IO.wj(IO.STATE / 'facts_bao_cao.json', bc)
    return bc


def do_phu(ds: list[str]) -> dict:
    """Độ phủ kho cho danh sách mã: số quý, có CĐKT/thuyết minh, kỳ cuối, có ngày công bố."""
    out = {}
    for ma in ds:
        d = doc_kho(ma)
        if not d:
            out[ma] = dict(co=False)
            continue
        bq = d.get('bang_q') or {}
        out[ma] = dict(co=True, so_quy=len(d.get('ky') or []), ky_cuoi=(d.get('ky') or [{}])[-1].get('ky'),
                       co_cd=bool(bq.get('cd')), co_tm=bool(bq.get('tm')), co_lc=bool(bq.get('lc')),
                       co_ngay_cb=all(m.get('published_at') for m in (d.get('ky') or [])[-4:]), so_sua=len(d.get('sua') or []))
    return out
