# -*- coding: utf-8 -*-
"""KHOI TAO — chay tren mot may hoan toan trong, truoc moi thu khac.

Sinh 5 file ma cac buoc sau can:
  data/by_exchange.csv   danh sach ma + san + ten cong ty   (vnstock/VCI, hoac VCI truc tiep)
  industries.csv         nganh ICB tung ma                  (vnstock/VCI; khong co thi giu
                                                             data/sector2.json da commit)
  data/sector2.json      {ma: ten nganh cap 2}
  data/universe.json     danh sach ma HOSE + HNX
  data/VNINDEX.json      nen ngay VN-Index tu 2017          (DNSE)

Chay: python3 bootstrap.py
"""
import json
import os
import sys
import time
import datetime as dt


def patch_vnstock():
    """vnstock loi UnboundLocalError: hosting_service khi chay tren may chu.
    Va truoc khi import, khong thi moi lenh Listing() deu no."""
    try:
        import vnstock.core.utils.env as env
    except Exception:
        return False
    p = env.__file__
    src = open(p, encoding='utf-8').read()
    if 'hosting_service = "Local or Unknown"' in src:
        return True
    marker = 'def get_hosting_service('
    if marker not in src:
        return False
    i = src.index(marker)
    j = src.index('try:', i)
    indent = ' ' * (len(src[:j].split('\n')[-1]))
    src = src[:j] + 'hosting_service = "Local or Unknown"\n' + indent + src[j:]
    open(p, 'w', encoding='utf-8').write(src)
    print('  đã vá vnstock env.py')
    # nap lai module cho lan import sau
    import importlib
    importlib.reload(env)
    return True


# 25/09/2026: PyPI go het cac ban vnstock/vnai ("from versions: none") -> pip install
# hong, CI va ban dung toi dung ngay buoc dau. vnstock chi dung de lay danh sach ma
# tu Vietcap (VCI), nen goi thang API do. Co vnstock thi van dung nhu cu.
VCI_ALL = 'https://trading.vietcap.com.vn/api/price/symbols/getAll'
VCI_COLS = {'board': 'exchange', 'organName': 'organ_name', 'organShortName': 'organ_short_name',
            'enOrganName': 'en_organ_name', 'enOrganShortName': 'en_organ_short_name',
            'productGrpID': 'product_grp_id'}


def listing_vci():
    import pandas as pd
    import requests
    h = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json',
         'Referer': 'https://trading.vietcap.com.vn/', 'Origin': 'https://trading.vietcap.com.vn'}
    for attempt in range(4):
        try:
            r = requests.get(VCI_ALL, headers=h, timeout=45)
            r.raise_for_status()
            ex = pd.DataFrame(r.json()).rename(columns=VCI_COLS)
            thieu = {'symbol', 'exchange', 'type'} - set(ex.columns)
            if thieu:
                raise ValueError(f'thieu cot {sorted(thieu)}; co {sorted(ex.columns)[:12]}')
            n = int(((ex.type == 'STOCK') & ex.exchange.isin(['HSX', 'HNX'])).sum())
            if n < 300:
                raise ValueError(f'chi {n} ma HOSE+HNX — nghi du lieu hong')
            return ex
        except Exception as e:
            print(f'  VCI loi lan {attempt+1}: {type(e).__name__}: {e}')
            time.sleep(5 * (attempt + 1))
    # 21/12/2026: Vietcap trả 400 lúc 21h (đã hỏng y vậy 15/12) làm cả bản dựng tối dừng ở bước đầu.
    # Danh sách mã đổi rất chậm → dùng bản của lượt thành công gần nhất (cache, xem daily.yml).
    ex = listing_cu()
    if ex is None:
        raise SystemExit('KHỞI TẠO HỎNG: không lấy được danh sách mã từ Vietcap (VCI), cũng không có bản lượt trước')
    print(f'::warning::Vietcap (VCI) hỏng — dùng danh sách mã của lượt trước ({len(ex)} dòng)')
    return ex


FILE_CU = 'data/ds_ma_truoc/by_exchange.csv'


def listing_cu(path=FILE_CU):
    import pandas as pd
    try:
        # keep_default_na=False: tránh mã trùng chữ "NA"/"NAN" bị đọc thành ô trống
        ex = pd.read_csv(path, dtype={'symbol': str}, keep_default_na=False)
        n = int(((ex.type == 'STOCK') & ex.exchange.isin(['HSX', 'HNX'])).sum())
        return ex if n >= 300 else None
    except Exception as e:
        print(f'  không đọc được danh sách mã lượt trước: {type(e).__name__}')
        return None


def cat_ban_cu():
    import shutil
    os.makedirs(os.path.dirname(FILE_CU), exist_ok=True)
    shutil.copy('data/by_exchange.csv', FILE_CU)


def step_listing():
    try:
        from vnstock import Listing
    except ImportError:
        print('  không có vnstock — lấy danh sách mã thẳng từ Vietcap (VCI)')
        ex = listing_vci()
        ex.to_csv('data/by_exchange.csv', index=False)
        print(f'  data/by_exchange.csv — {len(ex)} dòng')
        return ex, None
    ls = Listing(source='VCI')
    ex = ls.symbols_by_exchange()
    ex.to_csv('data/by_exchange.csv', index=False)
    print(f'  data/by_exchange.csv — {len(ex)} dòng')

    ind = ls.symbols_by_industries()
    ind.to_csv('industries.csv', index=False)
    print(f'  industries.csv — {len(ind)} dòng')
    return ex, ind


def step_sector(ind):
    if ind is None:
        # nganh ICB doi rat cham; giu ban da commit thay vi dung ca ban dung toi
        try:
            sect = json.load(open('data/sector2.json', encoding='utf-8'))
        except Exception:
            sect = {}
        if len(sect) < 300:
            raise SystemExit('KHỞI TẠO HỎNG: không có vnstock và data/sector2.json trống')
        print(f'  data/sector2.json — giữ bản đã commit ({len(sect)} mã có ngành)')
        return
    sect = {}
    for r in ind.itertuples():
        try:
            if int(getattr(r, 'icb_level', 0)) == 2:
                sect[str(r.symbol)] = str(getattr(r, 'icb_name', 'Khác'))
        except Exception:
            continue
    json.dump(sect, open('data/sector2.json', 'w'), ensure_ascii=False)
    print(f'  data/sector2.json — {len(sect)} mã có ngành')


def step_universe(ex):
    d = ex[(ex.type == 'STOCK') & (ex.exchange.isin(['HSX', 'HNX']))]
    syms = sorted({str(s) for s in d.symbol})
    json.dump(syms, open('data/universe.json', 'w'))
    print(f'  data/universe.json — {len(syms)} mã HOSE + HNX')


def step_vnindex():
    import requests
    to = int(time.time())
    url = ('https://api.dnse.com.vn/chart-api/v2/ohlcs/index'
           f'?symbol=VNINDEX&resolution=1D&from=1483228800&to={to}')
    for attempt in range(4):
        try:
            r = requests.get(url, timeout=45)
            r.raise_for_status()
            j = r.json()
            out = {k: j[k] for k in ('t', 'o', 'h', 'l', 'c', 'v') if k in j}
            if not out.get('t'):
                raise ValueError('DNSE trả về rỗng')
            json.dump(out, open('data/VNINDEX.json', 'w'))
            last = dt.date.fromtimestamp(out['t'][-1]).isoformat()
            print(f"  data/VNINDEX.json — {len(out['t'])} phiên, gần nhất {last}")
            return
        except Exception as e:
            print(f'  DNSE lỗi lần {attempt+1}: {e}')
            time.sleep(5 * (attempt + 1))
    raise SystemExit('KHỞI TẠO HỎNG: không lấy được VN-Index từ DNSE')


if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    print('KHỞI TẠO — sinh các file tĩnh')
    import importlib.util as _iu
    if _iu.find_spec('vnstock') and not patch_vnstock():
        print('  cảnh báo: không vá được vnstock, thử chạy tiếp')
    ex, ind = step_listing()
    step_sector(ind)
    step_universe(ex)
    step_vnindex()
    cat_ban_cu()
    print('KHỞI TẠO XONG')
