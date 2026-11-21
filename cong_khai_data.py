# -*- coding: utf-8 -*-
"""TÁCH DỮ LIỆU TRANG KHÁCH / TRANG QUẢN TRỊ (NSI V4, 22/11/2026 — anh Sơn chọn phương án (a), mức 1).

Vì sao: repo nguyensoninvest là PUBLIC. Trước đây index.html ở đó nhúng TOÀN BỘ khối DATA (tín hiệu từ 2019,
backtest, sổ tay, lệnh Hard…). Trang khách chỉ GIẤU bằng JS (khungHieuSuat, heSoKH) nhưng ai tải file thô từ GitHub
vẫn thấy đủ. Từ nay:

  · index.html trên repo public chỉ còn đúng phần TRANG KHÁCH dùng, đã quy về "tài khoản mẫu 1 tỷ đầu 2023"
    NGAY TRÊN MÁY CHỦ (không còn số tuyệt đối của tài khoản từ 2019) và cắt mọi chuỗi trước 2023.
  · Bản ĐẦY ĐỦ (y hệt trước) lên KV `site/data` — Worker nsi-quantri (sau đăng nhập quản trị) chèn lại vào trang.

Trang khách phải hiện Y HỆT trước khi tách: tests/test_cong_khai.py + NSI_RESEARCH_V4/tools/so_trang_khach.js
vẽ từng trang khách bằng DATA cũ và DATA mới rồi so từng chữ.

Quy đổi: k = 1 / curve[ngày cuối trước 2023] (curve là bội số vốn 1 tỷ từ 02/01/2019). Mọi đại lượng tiền/số cổ
của sổ chính (HE_THONG) nhân k — đúng phép JS heSoKH() đang làm ở trình duyệt. Tỷ lệ % không đổi.
Cờ `kh_goc` trong DATA công khai báo cho JS: số đã quy đổi sẵn, đừng nhân lần nữa.
"""
from __future__ import annotations

import copy
import json
import math

CONG_KHAI_TU = '2023-01-01'

# Khối chỉ trang QUẢN TRỊ đọc (trang ẩn: Tổng quan, Backtest, Dòng tiền, Hệ thống 9 lớp, Bằng chứng, Kiểm định,
# Chẩn đoán, Sổ tay, Hard) hoặc không trang nào đọc (đo bằng NSI_RESEARCH_V4/tools/trace_data.js, 22/11/2026).
CHI_QUAN_TRI = (
    'presets', 'sweeps', 'strict', 'peer', 'v1', 'm2026', 'robust', 'congb', 'data_health', 'audit', 'spec', 'spec_u',
    'missed_audit', 'blocked', 'bench_yearly', 'signals', 'monthly', 'top6m', 'hard', 'ma_gia', 'ke_hoach_so_tay',
    'regime_live', 'light_by_date', 'signals_recent', 'oi_cover', 'cua_v', 'prod_config_hash', 'v1',
)
# Trong prod, trang khách chỉ đọc curve, trades, metrics.final_nav (+ deal_metrics/metrics cho ảnh og).
PROD_GIU = ('name', 'curve', 'trades')


def sach_nan(o):
    """NaN/Infinity → None (JSON.parse của trình duyệt không nhận NaN)."""
    if isinstance(o, float):
        return None if (math.isnan(o) or math.isinf(o)) else o
    if isinstance(o, dict):
        return {k: sach_nan(v) for k, v in o.items()}
    if isinstance(o, list):
        return [sach_nan(v) for v in o]
    return o


def he_so(D: dict) -> tuple[float, int]:
    """→ (k, i_moc): k = 1 / giá trị curve ở phiên cuối trước CONG_KHAI_TU; i_moc = chỉ số phiên đó."""
    cur = (D.get('prod') or {}).get('curve') or []
    i_moc = -1
    for i, c in enumerate(cur):
        if c[0] < CONG_KHAI_TU:
            i_moc = i
        else:
            break
    if i_moc < 0 or not cur[i_moc][1]:
        raise ValueError('không có phiên nào trước %s trong prod.curve — không quy đổi được' % CONG_KHAI_TU)
    return 1.0 / float(cur[i_moc][1]), i_moc


def _nhan(x, k):
    return None if x is None else x * k


def tach(D: dict) -> tuple[dict, dict]:
    """→ (DATA công khai, thông tin). Không sửa D."""
    if D.get('kh_goc'):
        raise ValueError('DATA đã là bản công khai (kh_goc) — không tách lần hai')
    k, i0 = he_so(D)
    P = copy.deepcopy(D)
    for key in CHI_QUAN_TRI:
        P.pop(key, None)

    # --- chuỗi ngày: curve, bench, regime cùng độ dài, cùng thứ tự ngày → cắt cùng một chỉ số (giữ phiên mốc cuối 2022
    # để khungHieuSuat tính lợi suất từ đầu 2023 y như trước).
    pr = D['prod']
    n = len(pr['curve'])
    for name, arr in (('bench', D.get('bench')), ('regime', D.get('regime'))):
        if not isinstance(arr, list) or len(arr) != n:
            raise ValueError(f'{name} lệch độ dài với prod.curve ({len(arr) if isinstance(arr, list) else "?"} ≠ {n})')
    P['bench'] = copy.deepcopy(D['bench'][i0:])
    P['regime'] = copy.deepcopy(D['regime'][i0:])
    cong = [[c[0], c[1] * k] + list(c[2:]) for c in pr['curve'][i0:]]

    trades = []
    for t in pr.get('trades') or []:
        if (t.get('entry') or '') < CONG_KHAI_TU:
            continue
        t = dict(t)
        t['pnl_vnd'] = _nhan(t.get('pnl_vnd'), k)
        t['sh'] = _nhan(t.get('sh'), k)
        trades.append(t)

    m = pr.get('metrics') or {}
    ck = D.get('cong_khai') or {}
    P['prod'] = {key: pr[key] for key in PROD_GIU if key in pr}
    P['prod']['curve'] = cong
    P['prod']['trades'] = trades
    # metrics công khai = số TỪ 2023 (cong_khai, bộ máy tự tính) — không còn tổng từ 2019
    P['prod']['metrics'] = dict(final_nav=_nhan(m.get('final_nav'), k), total_return=ck.get('total_return'),
                                cagr=ck.get('cagr'), maxdd=ck.get('maxdd'), pf=ck.get('pf'), trades=ck.get('deals'),
                                winrate=ck.get('winrate'))
    P['prod']['deal_metrics'] = dict(deals=ck.get('deals'), winrate=ck.get('winrate'), pf=ck.get('pf'))
    P['bench_metrics'] = dict(total=ck.get('bench_total'), cagr=ck.get('bench_cagr'), mdd=ck.get('bench_mdd'))

    # --- sổ chính (HE_THONG): tiền + số cổ quy về tài khoản mẫu
    for p in P.get('open_positions') or []:
        p['shares'] = _nhan(p.get('shares'), k)
        for s in p.get('sold_parts') or []:
            s['sh'] = _nhan(s.get('sh'), k)
    b = P.get('book')
    if isinstance(b, dict):
        b['nav'] = _nhan(b.get('nav'), k)
        b['cash'] = _nhan(b.get('cash'), k)
        for q in b.get('positions') or []:
            q['shares'] = _nhan(q.get('shares'), k)
            q['value'] = _nhan(q.get('value'), k)
            q['adds'] = [[a[0], _nhan(a[1], k)] + list(a[2:]) if isinstance(a, list) and len(a) > 1 else a
                         for a in (q.get('adds') or [])]
    for v in (P.get('nhoi') or {}).get('he_thong') or []:
        v['sh'] = _nhan(v.get('sh'), k)

    # --- dấu mua/bán trên biểu đồ: chỉ từ 2023
    mk = P.get('marks')
    if isinstance(mk, dict):
        P['marks'] = {s: [x for x in (v or []) if (x.get('d') or '') >= CONG_KHAI_TU] for s, v in mk.items()}
        P['marks'] = {s: v for s, v in P['marks'].items() if v}
    for c in (P.get('candles') or {}).values():
        if isinstance(c, dict) and isinstance(c.get('marks'), list):
            c['marks'] = [x for x in c['marks'] if not isinstance(x, dict) or (x.get('d') or '') >= CONG_KHAI_TU]
        bars = c.get('bars') if isinstance(c, dict) else None
        if bars and bars[0][0] < CONG_KHAI_TU:
            raise ValueError('candles có nến trước 2023 — cần cắt cùng ma20/ma50')

    P['kh_goc'] = dict(tu=CONG_KHAI_TU, ghi_chu='số tiền/số cổ sổ chính đã quy về tài khoản mẫu 1 tỷ đầu 2023')
    info = dict(k=k, moc=pr['curve'][i0][0], bo_khoi=[x for x in CHI_QUAN_TRI if x in D],
                lenh_cong_khai=len(trades), lenh_tong=len(pr.get('trades') or []))
    return sach_nan(P), info


def kiem(P: dict) -> list[str]:
    """Bản công khai KHÔNG được chứa: ngày trước 2022-12-30 ở chuỗi chính, khối quản trị, số tuyệt đối từ 2019."""
    loi = []
    for key in CHI_QUAN_TRI:
        if key in P:
            loi.append('còn khối quản trị: ' + key)
    if not P.get('kh_goc'):
        loi.append('thiếu cờ kh_goc')
    cur = (P.get('prod') or {}).get('curve') or []
    if cur and cur[0][0] < '2022-12-01':
        loi.append('curve còn phiên trước 2022-12: ' + cur[0][0])
    if any((t.get('entry') or '') < CONG_KHAI_TU for t in (P.get('prod') or {}).get('trades') or []):
        loi.append('còn lệnh trước 2023')
    for s, v in (P.get('marks') or {}).items():
        if any((x.get('d') or '') < CONG_KHAI_TU for x in v):
            loi.append('marks trước 2023: ' + s)
            break
    m = (P.get('prod') or {}).get('metrics') or {}
    if set(m) - {'final_nav', 'total_return', 'cagr', 'maxdd', 'pf', 'trades', 'winrate'}:
        loi.append('prod.metrics còn trường từ 2019')
    return loi


def dumps(D: dict) -> str:
    """JSON an toàn để nhúng trong <script type=application/json> (không có '</')."""
    return json.dumps(sach_nan(D), ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('</', '<\\/')
