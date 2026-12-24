# -*- coding: utf-8 -*-
"""Gọi HTTP có thử lại + giãn nhịp theo từng máy chủ, và gửi chuông khi nguồn đổi."""
import json, os, threading, time, urllib.request
from collections import Counter
import requests

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
      'Accept': 'application/json, text/plain, */*', 'Accept-Language': 'vi-VN,vi;q=0.9,en;q=0.7'}
LOI = Counter()
_khoa = threading.Lock()
_ke = {}
_tls = threading.local()
# CẦU DAO (24/12/2026): máy chủ treo thì mỗi lần hỏi mất 3 × 30 giây, nhân 700 mã là hết giờ của bước dự phòng. NGAT lần hỏng liên tiếp
# (không tính 400/404: máy chủ còn sống, chỉ thiếu mã) thì ngừng hỏi máy chủ đó NGHI giây, trả None ngay cho nguồn kế tiếp chạy.
NGAT, NGHI = 6, 300
_hong = {}
_mo = {}


def _phien():
    s = getattr(_tls, 's', None)
    if s is None:
        s = _tls.s = requests.Session()
        s.headers.update(UA)
    return s


def goi(url, params=None, ref=None, nhip=0.15, lan=3, timeout=30, ten=None, **k):
    """-> JSON, hoặc None sau `lan` lần hỏng. Giãn tối thiểu `nhip` giây giữa hai lượt gọi cùng máy chủ."""
    may = url.split('/')[2]
    ten = ten or may
    h = {'Referer': ref} if ref else {}
    h.update(k.pop('headers', {}))
    loi, chet = None, True
    for a in range(lan):
        if _mo.get(may, 0) > time.monotonic():
            LOI[f'{ten}: cầu dao ngắt'] += 1
            return None
        with _khoa:
            now = time.monotonic()
            cho = max(0.0, _ke.get(may, 0) - now)
            _ke[may] = max(now, _ke.get(may, 0)) + nhip
        if cho:
            time.sleep(cho)
        try:
            r = _phien().request(k.get('method', 'GET'), url, params=params, headers=h, timeout=timeout,
                                 json=k.get('json'), data=k.get('data'))
            if r.status_code == 200:
                j = r.json()
                _hong[may] = 0
                return j
            loi = f'HTTP {r.status_code}'
            if r.status_code in (400, 404):
                chet = False
                break
            ra = r.headers.get('Retry-After')
            time.sleep(float(ra) if ra and ra.isdigit() and int(ra) < 60 else 1.2 * (a + 1))
        except Exception as e:
            loi = type(e).__name__
            time.sleep(1.2 * (a + 1))
    LOI[f'{ten}: {loi}'] += 1
    with _khoa:
        _hong[may] = _hong.get(may, 0) + 1 if chet else 0
        if _hong[may] >= NGAT:
            _mo[may] = time.monotonic() + NGHI
            _hong[may] = NGAT - 1           # hết giờ nghỉ mà vẫn hỏng một lần nữa thì ngắt tiếp
            print(f'  {may}: hỏng {NGAT} lần liên tiếp ({loi}) — ngừng hỏi {NGHI // 60} phút', flush=True)
    return None


def bao(tieu_de, noi_dung):
    """Chuông ntfy + dòng cảnh báo trên GitHub. Chưa cài NTFY_TOPIC thì chỉ in ra."""
    print(f'::warning title={tieu_de}::{noi_dung}'.replace('\n', ' '), flush=True)
    topic = os.environ.get('NTFY_TOPIC', '').strip()
    if not topic:
        return False
    try:
        body = json.dumps({'topic': topic, 'title': tieu_de[:200], 'message': noi_dung[:3900], 'priority': 4, 'tags': ['warning']}).encode()
        urllib.request.urlopen(urllib.request.Request(os.environ.get('NTFY_URL', 'https://ntfy.sh').rstrip('/'), data=body,
                                                      headers={'Content-Type': 'application/json'}), timeout=20)
        return True
    except Exception as e:
        print('ntfy lỗi:', type(e).__name__)
        return False
