# -*- coding: utf-8 -*-
"""Lọc Port V4 — một lượt chạy (22/11/2026: bộ máy V3 đã gỡ — anh Sơn "bộ máy mới thay bộ máy cũ, cook đi").

Phễu nghiên cứu: Hồ sơ DN (rổ 150 mã trang Phân tích, từ 11/12/2026) → Lọc Port Top 20 → Pitching 8 → Tầm soát 5 → READY (có thể 0) → sổ giả lập V4.
Máy chỉ SÀNG và KIỂM TRA; Claude CHẤM (state/v4/cham/<MÃ>.json) và lập Tầm soát (state/v4/tam_soat/<MÃ>.json).
Toàn bộ logic ở port/v4/ (xem port/v4/chay.py). File này chỉ: đọc trang đã công bố → chạy V4 → đẩy trang + dữ liệu lên KV.

Riêng tư: dữ liệu nằm trong nsi-bot (private) + KV `port/page/v4/data` (trang quản trị có đăng nhập). Không ghi gì
sang nsi-tin hay site khách. Không đụng bộ máy giao dịch (daily.yml, publish.py, luật PROD).

Chạy: python port/build.py   (env: SITE_HTML để chạy offline/test; CF_* để đẩy KV; PORT_V4_MANG=1 để gọi Vietcap)
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent
STATE = ROOT / 'state'
OUT = ROOT / 'out'
VN = timezone(timedelta(hours=7))
SITE_URL = 'https://raw.githubusercontent.com/hson07071979/nguyensoninvest/main/index.html'
TRANG_V4 = ROOT / 'trang_v4.html'
# khoá KV của các trang V3 đã gỡ — xoá ở lượt chạy (idempotent: khoá không còn thì bỏ qua)
KV_CU = ('port/bundle', 'port/page/cu', 'port/page/ho-so', 'port/page/ho-so/data', 'port/page/tam-soat',
         'port/page/tam-soat/data', 'port/page/mission', 'port/page/mission/data', 'port/page/hanh-trinh',
         'port/page/hanh-trinh/data')


def _get(url: str) -> str | None:
    import requests
    try:
        r = requests.get(url, timeout=60)
        return r.text if r.status_code == 200 else None
    except requests.RequestException:
        return None


def load_site() -> dict:
    p = os.environ.get('SITE_HTML')
    s = Path(p).read_text(encoding='utf-8') if p else _get(SITE_URL)
    if not s:
        raise RuntimeError('không đọc được DATA trang web')
    m = re.search(r'<script id="DATA"[^>]*>(.*?)</script>', s, re.S)
    return json.loads(m.group(1))


def _funda_co_ban(D: dict) -> None:
    """HAI LUỒNG (anh Sơn chốt 07/11/2026): Lọc Port dùng chuỗi LUỒNG CƠ BẢN — quý mới dùng từ phiên sau ngày công bố,
    không chờ sàn của bot. Không có data/funda_raw2.json (cache của dây chuyền hằng ngày) thì giữ chuỗi của trang."""
    f = ROOT.parent / 'data' / 'funda_raw2.json'
    if not f.exists() or not D.get('asof'):
        print('luồng cơ bản: không có funda_raw2.json — dùng chuỗi 12 quý của trang')
        return
    sys.path.insert(0, str(ROOT.parent))
    cwd = os.getcwd()
    try:
        os.chdir(ROOT.parent)
        import funda_series
        moi = funda_series.build(asof=date.fromisoformat(str(D['asof'])[:10]), luong='co_ban', path=str(f))
    except Exception as e:  # noqa: BLE001
        print(f'luồng cơ bản: lỗi {e!r} — dùng chuỗi 12 quý của trang')
        return
    finally:
        os.chdir(cwd)
    D['funda'] = {**(D.get('funda') or {}), **moi}
    D['funda_luong'] = 'co_ban'


def build(now: datetime | None = None) -> dict:
    now = now or datetime.now(VN)
    D = load_site()
    _funda_co_ban(D)
    from v4 import chay as V4
    tom = V4.chay(D, now.date())
    b = dict(cap_nhat=now.isoformat(timespec='minutes'), asof=D.get('asof'), v4=tom)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'bundle.json').write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding='utf-8')
    return b


def tham_khao_150() -> dict | None:
    """Tầm soát máy rổ 150 + list sẵn sàng giải ngân (phan_tich/giai_ngan, 13/12/2026) — CHỈ HIỂN THỊ, tham khảo,
    review theo quý. Không đi vào phễu, phiếu chấm hay sổ giả lập (luật vào lệnh giữ nguyên)."""
    d = ROOT.parent / 'phan_tich' / 'giai_ngan'
    try:
        t = json.loads((d / 'tam_soat_150.json').read_text(encoding='utf-8'))
    except Exception as e:  # noqa: BLE001
        print(f'tham khảo 150: không đọc được ({e!r}) — bỏ tab')
        return None
    hs = {}
    for x in t.get('ma') or []:
        f = d / 'tam_soat' / f"{x['ma']}.json"
        if f.exists():
            h = json.loads(f.read_text(encoding='utf-8'))
            hs[x['ma']] = {k: v.get('noi_dung') for k, v in (h.get('muc') or {}).items()}
    return dict(ngay=t.get('ngay'), ghi=t.get('ghi'), review_tiep='2027-02-15', ma=t.get('ma'), ho_so=hs)


def kv_put(b: dict) -> bool:
    """Đẩy trang /port (port/html) + dữ liệu (port/page/v4/data); xoá khoá KV của trang V3 đã gỡ."""
    acc, ns, tok = (os.environ.get(k) for k in ('CF_ACCOUNT_ID', 'CF_KV_NAMESPACE_ID', 'CF_API_TOKEN'))
    if not (acc and ns and tok):
        print('KV: thiếu secret CF_* → bỏ qua đẩy KV (gói vẫn ở port/out/bundle.json)')
        return False
    import requests
    from v4 import chay as V4
    goc = f'https://api.cloudflare.com/client/v4/accounts/{acc}/storage/kv/namespaces/{ns}/values/'
    h = {'Authorization': f'Bearer {tok}'}
    for khoa, du_lieu, loai in (
            ('port/html', TRANG_V4.read_bytes(), 'text/html'),
            ('port/page/v4/data', json.dumps(dict(V4.goi_trang(), cap_nhat=b.get('cap_nhat'), asof=b.get('asof'), tham_khao_150=tham_khao_150()),
                                             ensure_ascii=False).encode('utf-8'), 'application/json')):
        r = requests.put(goc + khoa, headers={**h, 'Content-Type': loai}, data=du_lieu, timeout=60)
        if not r.ok:
            raise RuntimeError(f'KV ghi {khoa} lỗi {r.status_code}: {r.text[:200]}')
        print(f'KV: đã đẩy {khoa} ({len(du_lieu):,} byte)')
    for khoa in KV_CU:
        r = requests.delete(goc + khoa, headers=h, timeout=60)
        print(f"KV: xoá khoá V3 {khoa} → {r.status_code}")
    return True


def main() -> int:
    b = build()
    t = b['v4']
    ph, so = t['pheu'], t.get('so_v4') or {}
    print(f"asof {b['asof']} · rổ {t['ro']['so_ma']} mã · hàng chờ {ph['hang_cho']} · đã chấm {ph['da_cham']} · "
          f"Top 20 {len(ph['top20'])} · Pitch {len(ph['pitch8'])} · Tầm soát {len(ph['tam_soat5'])}")
    print(f"sổ V4: mở {so.get('mo_ngay')} · NAV {so.get('nav')} · {len(so.get('vi_the') or [])} mã · {so.get('so_lenh')} lệnh")
    kv_put(b)
    return 0


if __name__ == '__main__':
    sys.exit(main())
