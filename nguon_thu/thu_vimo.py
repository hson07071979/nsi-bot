import sys, re, json, requests, time
sys.path.insert(0, 'vimo'); sys.path.insert(0, '.')
import lai_suat as L, nguon as N
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36', 'Accept-Language': 'vi'}
print('### lãi tiết kiệm')
for u in [L.URL, 'https://webgia.com/lai-suat/', 'https://topi.vn/lai-suat-ngan-hang.html', 'https://24hmoney.vn/lai-suat-gui-ngan-hang', 'https://cafef.vn/du-lieu/lai-suat-ngan-hang.chn',
          'https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/Liveboard/all_banks_interest_rates.json', 'https://techcombank.com/thong-tin/blog/lai-suat-tiet-kiem', 'https://timo.vn/blogs/lai-suat-gui-tiet-kiem-ngan-hang/',
          'https://www.vietnamplus.vn/tags/lai-suat-tiet-kiem.vnp', 'https://simplize.vn/lai-suat-ngan-hang', 'https://giavang.org/lai-suat/', 'https://laisuat.vn/lai-suat-tiet-kiem/', 'https://thebank.vn/cong-cu/tinh-lai-suat-tien-gui.html', 'https://interest.com.vn/', 'https://vietnambiz.vn/lai-suat-ngan-hang.htm']:
    try:
        r = requests.get(u, headers=UA, timeout=25); r.encoding = 'utf-8'; b = L.bang(r.text)
        print(r.status_code, len(r.text), u, '| bảng:', len(re.findall('<table', r.text)), '| đọc được', len(b), L.tinh(b)[0] and {k: v for k, v in L.tinh(b)[0].items() if k in ('quoc_doanh', 'tu_nhan')} or L.tinh(b)[1])
        if u.endswith('.json'): print('   ', r.text[:700])
        elif not b and len(r.text) > 3000:
            t = re.findall(r'<table.*?</table>', r.text, re.S | re.I)
            for x in t[:2]: print('    ', L._chu(x)[:330])
    except Exception as e: print('LỖI', u, type(e).__name__)
print('### liên ngân hàng / TPCP / tỷ giá trung tâm')
for u in ['https://www.sbv.gov.vn/webcenter/portal/vi/menu/rm/ls/lsttlnh', 'https://sbv.gov.vn/lãi-suất1', 'https://dttktt.sbv.gov.vn/TyGia/faces/TyGiaTrungTam.jspx', 'https://www.sbv.gov.vn/vi/l%C3%A3i-su%E1%BA%A5t1', 'https://vira.org.vn', 'https://www.hnx.vn/vi-vn/trai-phieu/duong-cong-loi-suat.html', 'https://tradingeconomics.com/vietnam/interbank-rate', 'https://tradingeconomics.com/vietnam/government-bond-yield', 'https://www.investing.com/rates-bonds/vietnam-10-year-bond-yield', 'https://asianbondsonline.adb.org/economy/?economy=VN', 'https://www.worldgovernmentbonds.com/country/vietnam/', 'https://api-finfo.vndirect.com.vn/v4/interbank_rates?size=3', 'https://api-finfo.vndirect.com.vn/v4/macro_statistics?size=3']:
    try:
        r = requests.get(u, headers=UA, timeout=25); t = L._chu(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r.text, flags=re.S))
        i = max(t.lower().find('qua đêm'), t.lower().find('overnight'), t.find('10Y'), t.find('10 năm'), 0)
        print(r.status_code, len(r.text), u, '|', t[max(0, i - 120):i + 420])
    except Exception as e: print('LỖI', u, type(e).__name__)
print('### quốc tế dự phòng')
for s in ['2YY=F', '^TNX', '^VIX', 'HG=F']: x = N.yahoo(s, '1mo'); print('yahoo', s, x[-1:] )
for s in ['hg.f', 'sb.f', 'ct.f', 'zc.f', 'zm.f', 'ng.f', 'cl.f', 'gc.f', 'dx.f', 'usdvnd', '2yusy.b', '10usy.b', '^spx', 'cb.f']: x = N.stooq(s); print('stooq', s, x[-1:])
for u in ['https://markets.newyorkfed.org/api/rates/unsecured/effr/last/3.json', 'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2026/all?type=daily_treasury_yield_curve&field_tdr_date_value=2026&page&_format=csv', 'https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv', 'https://portal.vietcombank.com.vn/Usercontrols/TVPortal.TyGia/pXML.aspx']:
    try: r = requests.get(u, headers=UA, timeout=30); print(r.status_code, u[:70], r.text[:260].replace('\n', ' '), '...', r.text[-120:].replace('\n', ' '))
    except Exception as e: print('LỖI', u[:60], type(e).__name__)
print(N.LOI[-14:])
