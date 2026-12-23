# -*- coding: utf-8 -*-
"""Đo các nguồn dự phòng TỪ MÁY GITHUB (nơi dây chuyền thật chạy): trả lời không, nhanh chậm, có trường gì, mở CORS không."""
import requests, time, json, re, datetime as dt, sys
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36', 'Accept': 'application/json, text/plain, */*', 'Accept-Language': 'vi-VN,vi;q=0.9'}
WEB = 'https://xn--nguynsnfinance-btd1740j.com.vn'
now = int(time.time()); frm = now - 40 * 86400
D1 = (dt.date.today() - dt.timedelta(days=12)).isoformat(); D0 = dt.date.today().isoformat()
def rut(x, n=900):
    s = json.dumps(x, ensure_ascii=False) if not isinstance(x, str) else x
    return s[:n]
def do(ten, url, m='GET', ref=None, origin=None, chon=None, n=900, **k):
    h = dict(UA); 
    if ref: h['Referer'] = ref
    h['Origin'] = origin or WEB
    h.update(k.pop('headers', {}))
    t = time.time()
    try:
        r = requests.request(m, url, headers=h, timeout=30, **k)
        dtm = time.time() - t; cors = r.headers.get('Access-Control-Allow-Origin')
        print(f'\n=== {ten} | HTTP {r.status_code} | {dtm:.1f}s | {len(r.content)}B | CORS={cors}')
        try: j = r.json()
        except Exception: print('  không phải JSON:', re.sub(r'\s+', ' ', r.text[:200])); return None
        try: print('  ', rut(chon(j) if chon else j, n))
        except Exception as e: print('  chọn lỗi', e, rut(j, 400))
        return j
    except Exception as e:
        print(f'\n=== {ten} | LỖI {type(e).__name__}: {str(e)[:160]}')
q = lambda **k: k
# ---------- giá ngày ----------
FA = 'https://www.fireant.vn/api/Data'
do('fireant HistoricalQuotes HPG', FA + '/Companies/HistoricalQuotes', params=q(symbol='HPG', startDate=D1, endDate=D0), ref='https://fireant.vn/', chon=lambda j: j[0])
do('vndirect finfo stock_prices 1 mã', 'https://api-finfo.vndirect.com.vn/v4/stock_prices', params=q(sort='date', q=f'code:HPG~date:gte:{D1}', size=5, page=1), chon=lambda j: j['data'][0])
do('vndirect finfo stock_prices cả sàn 1 ngày', 'https://api-finfo.vndirect.com.vn/v4/stock_prices', params=q(sort='code', q=f'type:STOCK~date:gte:{D1}', size=3000, page=1), chon=lambda j: [len(j['data']), j.get('totalElements'), j.get('totalPages')])
do('vndirect finfo foreigns', 'https://api-finfo.vndirect.com.vn/v4/foreigns', params=q(sort='tradingDate', q=f'code:HPG~tradingDate:gte:{D1}', size=3), chon=lambda j: j['data'][:1])
do('vndirect finfo ratios latest', 'https://api-finfo.vndirect.com.vn/v4/ratios/latest', params=q(filter='itemCode:51003,51006,57066', where='code:HPG', order='reportDate', fields='itemCode,value,reportDate'))
do('cafef PriceHistory HPG', 'https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx', params=q(Symbol='HPG', StartDate='', EndDate='', PageIndex=1, PageSize=3), ref='https://cafef.vn/', chon=lambda j: j['Data']['Data'][:2])
do('cafef PriceHistory VNINDEX', 'https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx', params=q(Symbol='VNINDEX', StartDate='', EndDate='', PageIndex=1, PageSize=3), ref='https://cafef.vn/', chon=lambda j: j['Data']['Data'][:2])
do('cafef GDKhoiNgoai HPG', 'https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/GDKhoiNgoai.ashx', params=q(Symbol='HPG', StartDate='', EndDate='', PageIndex=1, PageSize=2), ref='https://cafef.vn/')
VC = {'Referer': 'https://trading.vietcap.com.vn/', 'Origin': 'https://trading.vietcap.com.vn'}
do('vietcap price getList', 'https://trading.vietcap.com.vn/api/price/symbols/getList', m='POST', json={'symbols': ['HPG', 'SHS']}, headers=VC, chon=lambda j: j[0], n=2600)
do('vietcap gap-chart ngày', 'https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart', m='POST', json={'timeFrame': 'ONE_DAY', 'symbols': ['HPG', 'VNINDEX'], 'to': now, 'countBack': 4}, headers=VC)
for ten, u in (('dnse stock', 'https://api.dnse.com.vn/chart-api/v2/ohlcs/stock?symbol=HPG&resolution=1D'), ('dnse index', 'https://api.dnse.com.vn/chart-api/v2/ohlcs/index?symbol=VNINDEX&resolution=1D'),
               ('vndirect dchart HPG', 'https://dchart-api.vndirect.com.vn/dchart/history?symbol=HPG&resolution=D'), ('vndirect dchart VNINDEX', 'https://dchart-api.vndirect.com.vn/dchart/history?symbol=VNINDEX&resolution=D'),
               ('vps hist HPG', 'https://histdatafeed.vps.com.vn/tradingview/history?symbol=HPG&resolution=1D'), ('vps hist VNINDEX', 'https://histdatafeed.vps.com.vn/tradingview/history?symbol=VNINDEX&resolution=1D'),
               ('ssi dchart VNINDEX', 'https://iboard-api.ssi.com.vn/statistics/charts/history?symbol=VNINDEX&resolution=1D')):
    do(ten, u + f'&from={now - 12 * 86400}&to={now}', n=500)
do('ssi iboard-query hose', 'https://iboard-query.ssi.com.vn/stock/exchange/hose', ref='https://iboard.ssi.com.vn/', origin='https://iboard.ssi.com.vn', chon=lambda j: [len(j['data']), j['data'][0]], n=1800)
do('kbs hist HPG', f'https://kbbuddywts.kbsec.com.vn/iis-server/investment/stocks/HPG/data_day?sdate={dt.date.today() - dt.timedelta(days=9):%d-%m-%Y}&edate={dt.date.today():%d-%m-%Y}', n=700)
# ---------- trong phiên ----------
do('vps getliststockdata', 'https://bgapidatafeed.vps.com.vn/getliststockdata/HPG,SHS', chon=lambda j: j[0], n=1500)
do('fireant Markets/Quotes', FA + '/Markets/Quotes', params=q(symbols='HPG,SHS'), ref='https://fireant.vn/', chon=lambda j: j[0], n=1500)
do('vndirect finfo intraday?', 'https://price-api.vndirect.com.vn/stocks/snapshot', params=q(code='HPG'))
# ---------- danh sách mã ----------
do('vietcap getAll', 'https://trading.vietcap.com.vn/api/price/symbols/getAll', headers=VC, chon=lambda j: [len(j), j[0]])
do('vndirect finfo stocks', 'https://api-finfo.vndirect.com.vn/v4/stocks', params=q(q='type:STOCK~status:LISTED', size=3000), chon=lambda j: [len(j['data']), j['data'][0]])
do('ssi stock-info', 'https://iboard-query.ssi.com.vn/stock/stock-info', ref='https://iboard.ssi.com.vn/', origin='https://iboard.ssi.com.vn', chon=lambda j: [len(j['data']), j['data'][0]])
# ---------- BCTC quý ----------
IQ = 'https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/'
HI = {'Referer': 'https://iq.vietcap.com.vn/', 'Origin': 'https://iq.vietcap.com.vn'}
for s in ('HPG', 'VCB', 'SSI', 'BVH'):
    do(f'vietcap iq IS {s}', IQ + s + '/financial-statement', params=q(section='INCOME_STATEMENT'), headers=HI, chon=lambda j: {k: v for k, v in j['data']['quarters'][0].items() if v not in (None, 0) and (k in ('yearReport', 'lengthReport', 'publicDate') or k[:3] in ('isa', 'isb', 'isi', 'iss'))}, n=1300)
do('vietcap iq CF HPG', IQ + 'HPG/financial-statement', params=q(section='CASH_FLOW'), headers=HI, chon=lambda j: {k: v for k, v in j['data']['quarters'][0].items() if v not in (None, 0)}, n=1300)
do('vietcap iq ratio HPG', IQ + 'HPG/statistics-financial', headers=HI, chon=lambda j: j['data'][0], n=1800)
do('vndirect finfo financial_statements HPG', 'https://api-finfo.vndirect.com.vn/v4/financial_statements', params=q(q='code:HPG~reportType:QUARTER~modelType:1,2,3,89,90,101,102,103,104,411,412,413', sort='fiscalDate', size=400), chon=lambda j: [j.get('totalElements'), j['data'][:3], sorted({(x['modelType'], x['fiscalDate']) for x in j['data']})[:12]], n=1500)
for s in ('HPG', 'VCB', 'SSI', 'BVH'):
    for ty, tn in ((2, 'KQKD'), (3, 'LCTT-tt'), (4, 'LCTT-gt'), (1, 'CDKT')) if s == 'HPG' else ((2, 'KQKD'),):
        do(f'fireant LastestFinancialReports {s} {tn}', FA + '/Finance/LastestFinancialReports', params=q(symbol=s, type=ty, year=2026, quarter=3, count=3), ref='https://fireant.vn/',
           chon=lambda j: [(x.get('Name'), [(v.get('Period') or f"{v.get('Year')}Q{v.get('Quarter')}", v.get('Value')) for v in (x.get('Values') or [])][-2:]) for x in j], n=2600)
do('fireant QuarterlyFinancialInfo', FA + '/Finance/QuarterlyFinancialInfo', params=q(symbol='HPG', fromYear=2026, fromQuarter=1, toYear=2026, toQuarter=3), ref='https://fireant.vn/', chon=lambda j: j[-1] if isinstance(j, list) else j, n=2500)
for s in ('HPG', 'VCB', 'SSI', 'BVH'):
    do(f'cafef FinanceReport KQKD {s}', 'https://cafef.vn/du-lieu/Ajax/PageNew/FinanceReport.ashx', params=q(Type=1, Symbol=s, TotalRow=4, EndDate='3-2026', ReportType='QUY', Sort='DESC'), ref='https://cafef.vn/', n=1800)
for u in ('https://api.simplize.vn/api/company/fi/is/HPG', 'https://api2.simplize.vn/api/company/fi/is/HPG'):
    do('simplize IS ' + u[8:12], u, params=q(type='Q', size=4), ref='https://simplize.vn/', origin='https://simplize.vn', n=1500)
do('24hmoney KQKD', 'https://api-finance-t19.24hmoney.vn/v1/ios/company/financial-report', params=q(device_id='web', device_name='INVALID', device_model='x', network_carrier='INVALID', connection_type='INVALID', os='Chrome', os_version='128', app_version='INVALID', access_token='INVALID', push_token='INVALID', locale='vi', browser_id='web', symbol='HPG', period=2, view=1, page=1, expanded='true'), ref='https://24hmoney.vn/', origin='https://24hmoney.vn', n=1800)
do('kbs BCTC', 'https://kbbuddywts.kbsec.com.vn/sas/kbsv-stock-data-store/stock/finance-info/HPG', params=q(page=1, pageSize=4, type='KQKD', unit=1000, termtype=2, languageid=1), n=1800)
# vietstock lưới giá + BCTC
try:
    S = requests.Session(); S.headers.update({'User-Agent': UA['User-Agent'], 'X-Requested-With': 'XMLHttpRequest', 'Referer': 'https://finance.vietstock.vn/HPG/thong-ke-giao-dich.htm'})
    h = S.get('https://finance.vietstock.vn/HPG/thong-ke-giao-dich.htm', timeout=30).text
    tok = re.search(r'__RequestVerificationToken type=hidden value=([^ >"]+)', h).group(1)
    r = S.post('https://finance.vietstock.vn/data/gettradingresult', data={'Code': 'HPG', 'OrderBy': '', 'OrderDirection': 'desc', 'PageIndex': 1, 'PageSize': 2, 'FromDate': D1, 'ToDate': D0, 'ExportType': 'default', 'Cols': 'TKLGD,TGTGD,VHTT,TGG,DC,TGPTG,KLGDKL,GTGDKL,GDC,MC,DC,CN,TN,GDC,KLGDTT,GTGDTT,LDM,LDB,KLDM,KLDB,NNM,NNB', 'ExchangeID': 1, '__RequestVerificationToken': tok}, timeout=30)
    print('\n=== vietstock lưới giá', r.status_code, rut(r.json().get('Data', [])[:1], 3000))
    r = S.post('https://finance.vietstock.vn/data/financeinfo', data={'Code': 'HPG', 'ReportType': 'KQKD', 'ReportTermType': 2, 'Unit': 1000, 'Page': 1, 'PageSize': 4, '__RequestVerificationToken': tok}, timeout=30)
    print('\n=== vietstock KQKD', r.status_code, r.text[:2500])
    r = S.post('https://finance.vietstock.vn/data/financeinfo', data={'Code': 'HPG', 'ReportType': 'LCTT', 'ReportTermType': 2, 'Unit': 1000, 'Page': 1, 'PageSize': 4, '__RequestVerificationToken': tok}, timeout=30)
    print('\n=== vietstock LCTT', r.status_code, r.text[:1500])
except Exception as e:
    print('\n=== vietstock LỖI', type(e).__name__, e)
