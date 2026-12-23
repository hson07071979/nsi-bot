# -*- coding: utf-8 -*-
"""GIÁ NGÀY từ nguồn dự phòng, quy về ĐÚNG khuôn FireAnt (đồng, cổ phiếu; Volume và TotalValue gồm cả thoả thuận).

  vndirect(ngay)      cả thị trường một phiên trong một lượt gọi (giá, tham chiếu, khớp lệnh, thoả thuận, khối ngoại)
  vietstock(sym, n)   từng mã, đủ cả số lệnh đặt mua/bán, vốn hoá
  cafef(sym, n)       từng mã
  dong_cua(sym)       chuỗi giá đóng cửa để ĐỐI CHỨNG: VPS -> KBS -> DNSE
"""
import datetime as dt, re, time
from .chung import goi

VND = 'https://api-finfo.vndirect.com.vn/v4/'
CF = 'https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/'
SAN = {'HOSE': 'HOSE', 'HNX': 'HNX', 'UPCOM': 'UPCOM'}


def _trang(duong, q, sort, size=1000):
    out, p = [], 1
    while p <= 10:
        j = goi(VND + duong, params=dict(q=q, sort=sort, size=size, page=p), ten='vndirect')
        if not isinstance(j, dict) or not isinstance(j.get('data'), list):
            return None if p == 1 else out
        out += j['data']
        if p >= int(j.get('totalPages') or 1) or not j['data']:
            return out
        p += 1
    return out


def _so(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def vndirect(ngay):
    """{mã: dòng khuôn FireAnt} của phiên `ngay`; {} nếu nguồn chưa có phiên đó; None nếu hỏng."""
    rows = _trang('stock_prices', f'type:STOCK~date:{ngay}', 'code')
    if rows is None:
        return None
    ngoai = {x.get('code'): x for x in (_trang('foreigns', f'type:STOCK~tradingDate:{ngay}', 'code') or [])}
    out = {}
    for x in rows:
        s, c, b = x.get('code'), _so(x.get('close')), _so(x.get('basicPrice'))
        if not s or not c or not b or str(x.get('date'))[:10] != ngay:
            continue
        nv, pv = _so(x.get('nmVolume')) or 0.0, _so(x.get('ptVolume')) or 0.0
        k = lambda f, mac=None: round((_so(x.get(f)) or mac or c) * 1000, 4)
        f = ngoai.get(s) or {}
        out[s] = dict(Date=ngay, PriceOpen=k('open'), PriceHigh=k('high'), PriceLow=k('low'), PriceClose=round(c * 1000, 4),
                      PriceBasic=round(b * 1000, 4), PriceAverage=k('average'), Volume=nv + pv,
                      TotalValue=(_so(x.get('nmValue')) or 0.0) + (_so(x.get('ptValue')) or 0.0), PutthroughVolume=pv,
                      BuyForeignQuantity=_so(f.get('buyVol')), SellForeignQuantity=_so(f.get('sellVol')),
                      _san=x.get('floor'), _khop=nv, _he_so=(_so(x.get('adClose')) or c) / c, nguon='vndirect')
    return out


def vietstock(sym, n=15):
    """{ngày: dòng} cho một mã. Lưới 'Thống kê giao dịch' công khai (cùng phiên CSRF với sources/vietstock.py)."""
    from sources import vietstock as V
    out = {}
    for r in V.fetch_rows(sym, n):
        ms = int(re.search(r'\d+', r['TradingDate']).group())
        d = (dt.datetime.utcfromtimestamp(ms / 1000) + dt.timedelta(hours=7)).date().isoformat()
        c, b = _so(r.get('ClosePrice')), _so(r.get('PriorClosePrice'))
        if not c or not b:
            continue
        g = lambda k: _so(r.get(k))
        out[d] = dict(Date=d, PriceOpen=g('OpenPrice') or c, PriceHigh=g('HighestPrice') or c, PriceLow=g('LowestPrice') or c, PriceClose=c,
                      PriceBasic=b, PriceAverage=g('AvrPrice') or c, Volume=(g('MT_TotalVol') or 0) + (g('PT_TotalVol') or 0),
                      TotalValue=(g('MT_TotalVal') or 0) + (g('PT_TotalVal') or 0), PutthroughVolume=g('PT_TotalVol') or 0,
                      BuyForeignQuantity=g('TotalForeignBuyVol'), SellForeignQuantity=g('TotalForeignSellVol'),
                      BuyCount=g('TotalBuyTrade'), SellCount=g('TotalSellTrade'), BuyQuantity=g('TotalBuyVol'), SellQuantity=g('TotalSellVol'),
                      Shares=g('KLCPLH'), MarketCap=g('MarketCapital'), _san=r.get('Exchange'), _khop=g('MT_TotalVol') or 0,
                      _he_so=(g('AdjustPrice') or c) / c, nguon='vietstock')
    return out


def cafef(sym, n=15):
    j = goi(CF + 'PriceHistory.ashx', params=dict(Symbol=sym, StartDate='', EndDate='', PageIndex=1, PageSize=n), ref='https://cafef.vn/', ten='cafef')
    out = {}
    try:
        rows = j['Data']['Data'] or []
    except Exception:
        return out
    for r in rows:
        c, b = _so(r.get('GiaDongCua')), _so(r.get('GiaThamChieu'))
        if not c or not b:
            continue
        d = dt.datetime.strptime(r['Ngay'], '%d/%m/%Y').date().isoformat()
        kl, tt = _so(r.get('KhoiLuongKhopLenh')) or 0, _so(r.get('KLThoaThuan')) or 0
        gt = (_so(r.get('GiaTriKhopLenh')) or 0) * 1e9
        k = lambda f: round((_so(r.get(f)) or c) * 1000, 4)
        out[d] = dict(Date=d, PriceOpen=k('GiaMoCua'), PriceHigh=k('GiaCaoNhat'), PriceLow=k('GiaThapNhat'), PriceClose=round(c * 1000, 4),
                      PriceBasic=round(b * 1000, 4), PriceAverage=round(gt / kl, 4) if kl and gt else round(c * 1000, 4), Volume=kl + tt,
                      TotalValue=gt + (_so(r.get('GtThoaThuan')) or 0) * 1e9, PutthroughVolume=tt, _khop=kl, _san=None,
                      _he_so=(_so(r.get('GiaDieuChinh')) or c) / c, nguon='cafef')
    return out


def dong_cua(sym, ngay):
    """(giá đóng cửa đồng, KL khớp, tên nguồn) của phiên `ngay` từ nguồn thứ ba, để đối chứng. None nếu không nguồn nào có."""
    d0 = dt.date.fromisoformat(ngay)
    t0 = int(dt.datetime(d0.year, d0.month, d0.day, tzinfo=dt.timezone.utc).timestamp())
    for ten, url in (('vps', f'https://histdatafeed.vps.com.vn/tradingview/history?symbol={sym}&resolution=1D&from={t0 - 5 * 86400}&to={t0 + 86400}'),
                     ('dnse', f'https://api.dnse.com.vn/chart-api/v2/ohlcs/stock?symbol={sym}&resolution=1D&from={t0 - 5 * 86400}&to={t0 + 86400}')):
        j = goi(url, lan=2, timeout=15, ten=ten)
        for t, c, v in zip((j or {}).get('t') or [], (j or {}).get('c') or [], (j or {}).get('v') or []):
            if dt.datetime.utcfromtimestamp(t).date().isoformat() == ngay:
                return float(c) * 1000, float(v), ten
    j = goi(f'https://kbbuddywts.kbsec.com.vn/iis-server/investment/stocks/{sym}/data_day?sdate={d0 - dt.timedelta(days=5):%d-%m-%Y}&edate={d0 + dt.timedelta(days=1):%d-%m-%Y}', lan=1, timeout=15, ten='kbs')
    for x in (j or {}).get('data_day') or []:
        if str(x.get('t'))[:10] == ngay:
            return float(x['c']), float(x['v']), 'kbs'
    return None


def so_lenh(sym, san, ngay_can):
    """{ngày: 4 trường số lệnh / KL đặt} cho các ngày cần — đúng định nghĩa Điều kiện 9:
    HNX/UPCoM chỉ lấy hnx.vn; HOSE lấy Vietstock rồi CafeF (xem orderflow_fill.py)."""
    F = ('BuyCount', 'BuyQuantity', 'SellCount', 'SellQuantity')
    can, out = set(ngay_can), {}
    lay = lambda d, r: out.setdefault(d, {k: float(r[k]) for k in F}) if d in can and all((r.get(k) or 0) > 0 for k in F) else None
    n = max(8, len(can) + 6)
    try:
        if san in ('HNX', 'UPCOM'):
            from sources import hnx
            for r in hnx.cungcau(sym, 'NY' if san == 'HNX' else 'UC', n=n)[1]:
                lay(r['date'], r)
            return out
        for d, r in vietstock(sym, n).items():
            lay(d, r)
    except Exception:
        time.sleep(1)
    if san == 'HOSE' and can - set(out):
        try:
            from sources import cafef as C
            for r in C.probe(sym, days=n):
                if r.get('available'):
                    lay(r['date'], r)
        except Exception:
            pass
    return out
