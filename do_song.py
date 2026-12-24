# -*- coding: utf-8 -*-
"""DÒ NGUỒN TRƯỚC KHI CÀO (24/12/2026): nguồn TREO (không báo lỗi, chỉ im) nguy hiểm hơn nguồn chết hẳn.

Mỗi bước cào chờ 45–90 giây × 4 lần × hàng nghìn mã. FireAnt + Vietcap + Vietstock cùng treo thì các bước ăn hết giờ của cả lượt
dựng, chưa kịp tới nguồn dự phòng. Hỏi thử 3 lần, mỗi lần tối đa 12 giây; không lần nào có số thì thoát 1 để bỏ qua bước cào.

  python do_song.py fireant && python fireant.py"""
import datetime as dt
import sys
import time
import requests

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36', 'Accept': 'application/json, text/html, */*'}


def _fireant(s):
    h = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)).date()
    r = requests.get('https://www.fireant.vn/api/Data/Companies/HistoricalQuotes', timeout=12, headers={**UA, 'Referer': 'https://fireant.vn/'},
                     params=dict(symbol=s, startDate=(h - dt.timedelta(days=21)).isoformat(), endDate=h.isoformat()))
    return r.status_code == 200 and bool(r.json())


def _vietcap(s):
    # chỉ cần máy chủ trả lời (kể cả 4xx): đúng/sai số liệu đã có fetch_funda.py kiểm
    return requests.get('https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/' + s, timeout=12,
                        headers={**UA, 'Origin': 'https://iq.vietcap.com.vn', 'Referer': 'https://iq.vietcap.com.vn/'}).status_code < 500


def _congbo(s):
    for u in (f'https://finance.vietstock.vn/{s}/thong-ke-giao-dich.htm', 'https://cafef.vn/'):
        try:
            if requests.get(u, timeout=12, headers=UA).status_code < 500:
                return True
        except Exception:
            pass
    return False


NGUON = dict(fireant=_fireant, vietcap=_vietcap, congbo=_congbo)


def song(ten, cho=3):
    for i, s in enumerate(('FPT', 'HPG', 'VCB')):
        try:
            if NGUON[ten](s):
                return True
            print(f'  {ten} {s}: không có số')
        except Exception as e:
            print(f'  {ten} {s}: {type(e).__name__}')
        if i < 2:
            time.sleep(cho)
    return False


if __name__ == '__main__':
    if not song(sys.argv[1]):
        sys.exit(f'{sys.argv[1]} KHÔNG TRẢ LỜI — bỏ qua bước cào, chuyển sang nguồn dự phòng')
    print(sys.argv[1], 'trả lời')
