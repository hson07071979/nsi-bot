# -*- coding: utf-8 -*-
"""Đẩy DATA ĐẦY ĐỦ của trang (out/data_full.json, do publish.py ghi) lên KV `site/data` (NSI V4, 22/11/2026).

Worker nsi-quantri đọc khoá này và chèn vào trang quản trị (repo public chỉ còn DATA trang khách khi bật CONG_KHAI_TACH).
Secret: CF_ACCOUNT_ID, CF_KV_NAMESPACE_ID (namespace nsi-slides — cùng binding SLIDES), CF_API_TOKEN.
Thử 3 lần. Khi ĐÃ bật tách mà không đẩy được → thoát mã 1 (không đăng bản khách lên khi trang quản trị chưa có số mới).
Chạy: python kv_site.py [đường dẫn json]
"""
import json
import os
import sys
import time

FILE = sys.argv[1] if len(sys.argv) > 1 else 'out/data_full.json'
KHOA = 'site/data'


def main():
    bat = os.path.exists('CONG_KHAI_TACH') or os.environ.get('KV_BAT_BUOC') == '1'
    acc, ns, tok = (os.environ.get(k) for k in ('CF_ACCOUNT_ID', 'CF_KV_NAMESPACE_ID', 'CF_API_TOKEN'))
    if not os.path.exists(FILE):
        print(f'::error::không có {FILE} (publish.py chưa chạy?)'); sys.exit(1 if bat else 0)
    raw = open(FILE, 'rb').read()
    try:
        asof = json.loads(raw).get('asof')
    except ValueError:
        print('::error::data_full.json hỏng JSON'); sys.exit(1)
    if not (acc and ns and tok):
        print('::warning::thiếu secret CF_* → không đẩy DATA quản trị lên KV'); sys.exit(1 if bat else 0)
    import requests
    url = f'https://api.cloudflare.com/client/v4/accounts/{acc}/storage/kv/namespaces/{ns}/values/{KHOA}'
    meta = json.dumps(dict(asof=asof, luc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), bytes=len(raw)))
    for lan in range(3):
        try:
            r = requests.put(url, headers={'Authorization': f'Bearer {tok}'}, files={'value': ('data.json', raw, 'application/json'),
                                                                                    'metadata': (None, meta)}, timeout=120)
            if r.status_code == 200 and r.json().get('success'):
                print(f'KV {KHOA}: asof {asof} · {len(raw)/1e6:.2f} MB'); return
            print(f'KV lần {lan+1}: HTTP {r.status_code} {r.text[:200]}')
        except requests.RequestException as e:
            print(f'KV lần {lan+1}: {e}')
        time.sleep(5 * (lan + 1))
    print('::error::không đẩy được DATA quản trị lên KV sau 3 lần'); sys.exit(1 if bat else 0)


if __name__ == '__main__':
    main()
