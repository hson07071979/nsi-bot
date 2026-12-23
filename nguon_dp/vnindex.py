# -*- coding: utf-8 -*-
"""VN-INDEX: DNSE (chính) -> VNDIRECT -> VPS -> SSI -> CafeF.
Khối lượng mỗi nguồn định nghĩa khác nhau (DNSE lớn hơn VNDIRECT/VPS ~1,4 lần), mà đèn đếm "ngày phân phối" bằng cách
so khối lượng hôm nay với hôm qua. Nên nguồn dự phòng chỉ được NỐI THÊM phiên thiếu, khối lượng quy về thang DNSE
bằng tỷ lệ trung vị ở 20 phiên trùng nhau; giá đóng cửa ở các phiên trùng phải khớp, lệch là bỏ nguồn đó."""
import datetime as dt, statistics, time
from .chung import goi

ngay = lambda t: dt.datetime.utcfromtimestamp(t).date().isoformat()


def _udf(url, **k):
    j = goi(url, lan=3, **k)
    if isinstance(j, dict) and isinstance(j.get('data'), dict):
        j = j['data']
    if not isinstance(j, dict) or not j.get('t'):
        return None
    return {ngay(t): (float(o), float(h), float(l), float(c), float(v)) for t, o, h, l, c, v in zip(j['t'], j['o'], j['h'], j['l'], j['c'], j['v']) if c}


def _cafef():
    j = goi('https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx', ref='https://cafef.vn/',
            params=dict(Symbol='VNINDEX', StartDate='', EndDate='', PageIndex=1, PageSize=60))
    out = {}
    try:
        for r in j['Data']['Data']:
            c = float(r['GiaDongCua'])
            g = lambda k: float(r.get(k) or 0) or c
            out[dt.datetime.strptime(r['Ngay'], '%d/%m/%Y').date().isoformat()] = (g('GiaMoCua'), max(c, g('GiaCaoNhat')), min(c, g('GiaThapNhat')), c, float(r['KhoiLuongKhopLenh']))
    except Exception:
        return None
    return out or None


def nguon_phu():
    to = int(time.time()); fr = to - 120 * 86400
    duoi = f'symbol=VNINDEX&from={fr}&to={to}'
    return [('VNDIRECT', lambda: _udf('https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&' + duoi)),
            ('VPS', lambda: _udf('https://histdatafeed.vps.com.vn/tradingview/history?resolution=1D&' + duoi)),
            ('SSI', lambda: _udf('https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&' + duoi)),
            ('CafeF', _cafef)]


def noi(cu, moi, khong_sau=None):
    """cu: {t,o,h,l,c,v} thang DNSE; moi: {ngày: (o,h,l,c,v)}. -> (bản nối, các ngày thêm) hoặc (None, lý do)."""
    cn = [ngay(t) for t in cu['t']]
    vi = {d: i for i, d in enumerate(cn)}
    # phiên cuối của bản cũ có thể là nến đang chạy dở -> không dùng để đối chiếu
    chung = [d for d in sorted(moi) if d in vi and d != cn[-1]][-20:]
    if len(chung) < 10:
        return None, f'chỉ {len(chung)} phiên trùng'
    lech = [d for d in chung if abs(moi[d][3] / cu['c'][vi[d]] - 1) > 5e-4]
    if len(lech) > 1:
        return None, f'giá đóng cửa lệch ở {len(lech)}/{len(chung)} phiên trùng'
    ty = statistics.median(cu['v'][vi[d]] / moi[d][4] for d in chung if moi[d][4])
    them = [d for d in sorted(moi) if d > cn[-1] and (not khong_sau or d <= khong_sau)]
    out = {k: list(cu[k]) for k in ('t', 'o', 'h', 'l', 'c', 'v')}
    for d in them:
        y = dt.date.fromisoformat(d)
        o, h, l, c, v = moi[d]
        for k, x in zip(('t', 'o', 'h', 'l', 'c', 'v'), (int(dt.datetime(y.year, y.month, y.day, 2, tzinfo=dt.timezone.utc).timestamp()), o, h, l, c, round(v * ty))):
            out[k].append(x)
    return out, them


def bu(cu):
    """Nối phiên mới vào bản cũ bằng nguồn phụ đầu tiên dùng được. -> (bản mới, tên nguồn, các ngày thêm) hoặc None."""
    for ten, fn in nguon_phu():
        try:
            moi = fn()
        except Exception as e:
            print(f'  {ten} lỗi: {type(e).__name__}'); continue
        if not moi:
            print(f'  {ten} không trả dữ liệu'); continue
        ra, them = noi(cu, moi)
        if ra is None:
            print(f'  {ten} bị loại: {them}'); continue
        return ra, ten, them
    return None
