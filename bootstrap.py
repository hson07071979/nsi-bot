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
        # 24/12/2026: mất cả cache -> dựng danh sách từ VNDIRECT (không có tên công ty, chỉ đủ để chạy tiếp)
        ex = cap_nhat_san(pd.DataFrame(columns=['symbol', 'type', *VCI_COLS.values()], dtype=object))
        if len(ex) >= 300:
            ex = ex.fillna('')
            print(f'::warning::Vietcap (VCI) hỏng và mất cache — danh sách {len(ex)} mã lấy từ VNDIRECT')
            return ex
        raise SystemExit('KHỞI TẠO HỎNG: không lấy được danh sách mã từ Vietcap (VCI), cũng không có bản lượt trước, VNDIRECT cũng hỏng')
    print(f'::warning::Vietcap (VCI) hỏng — dùng danh sách mã của lượt trước ({len(ex)} dòng)')
    return cap_nhat_san(ex)


def cap_nhat_san(ex):
    """24/12/2026: bản lượt trước không biết mã mới lên sàn / chuyển sàn. Đối chiếu với danh sách VNDIRECT (đang niêm yết),
    chỉ khi nguồn đó đầy đủ. Không xoá mã nào: mã đã huỷ niêm yết vẫn cần cho backtest."""
    import pandas as pd
    from nguon_dp.chung import goi
    j = goi('https://api-finfo.vndirect.com.vn/v4/stocks', params={'q': 'type:STOCK~status:LISTED', 'size': 3000}, ten='vndirect')
    ds = {x['code']: {'HOSE': 'HSX'}.get(x['floor'], x['floor']) for x in (j or {}).get('data') or [] if x.get('floor') in ('HOSE', 'HNX', 'UPCOM')}
    if sum(1 for v in ds.values() if v != 'UPCOM') < 300:
        print('  VNDIRECT không trả đủ danh sách — giữ nguyên bản lượt trước')
        return ex
    co = ex.type == 'STOCK'
    moi = ex.symbol.map(ds).where(co)
    doi = moi.notna() & (moi != ex.exchange)
    # 28/12/2026: cả 299 mã HNX sang HOSE cùng lúc — đúng chiều này thì không phải "khác định nghĩa"
    chuyen = doi & (ex.exchange == 'HNX') & (moi == 'HSX') & (dt.date.today() >= dt.date(2026, 12, 25))
    if int((doi & ~chuyen).sum()) > 60:
        print(f'  VNDIRECT lệch sàn {int(doi.sum())} mã — nghi khác định nghĩa, giữ nguyên bản lượt trước')
        return ex
    ex.loc[doi, 'exchange'] = moi[doi]
    them = sorted(set(ds) - set(ex.symbol))
    if them:
        ex = pd.concat([ex, pd.DataFrame([{'symbol': s, 'exchange': ds[s], 'type': 'STOCK'} for s in them])], ignore_index=True)
    print(f'  đối chiếu VNDIRECT: {int(doi.sum())} mã đổi sàn, {len(them)} mã mới {them[:10]}')
    return ex


FILE_CU = 'data/ds_ma_truoc/by_exchange.csv'
VNI_CU = 'data/ds_ma_truoc/VNINDEX.json'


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
    for tu, den in (('data/by_exchange.csv', FILE_CU), ('data/VNINDEX.json', VNI_CU)):
        if os.path.exists(tu):
            shutil.copy(tu, den)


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


def theo_hose(ex, hom=None):
    """HNX nghi tu 24/12/2026, mo lai tren HOSE 28/12: doi nhan ngay, khong cho Vietcap doi (phien 28/12 dung bien do 7%, buoc gia HOSE)."""
    import san_ngay as SG
    hom = hom or (dt.datetime.utcnow() + dt.timedelta(hours=7)).date()
    m = (ex.type == 'STOCK') & (ex.exchange == 'HNX')
    if hom.isoformat() > SG.CUOI_HNX and int(m.sum()):
        ex.loc[m, 'exchange'] = 'HSX'
        ex.to_csv('data/by_exchange.csv', index=False)
        print(f'  {int(m.sum())} mã HNX chuyển nhãn sang HOSE (phiên đầu 28/12/2026)')
    return ex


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


def _cuoi(x):
    return dt.datetime.utcfromtimestamp(x['t'][-1]).date().isoformat()


def step_vnindex():
    """DNSE (chính). DNSE hỏng, hoặc chậm hơn nguồn khác một phiên -> nối phiên thiếu bằng nguon_dp/vnindex.py (24/12/2026)."""
    import requests
    to = int(time.time())
    url = ('https://api.dnse.com.vn/chart-api/v2/ohlcs/index'
           f'?symbol=VNINDEX&resolution=1D&from=1483228800&to={to}')
    out = None
    for attempt in range(4):
        try:
            r = requests.get(url, timeout=45)
            r.raise_for_status()
            j = r.json()
            x = {k: j[k] for k in ('t', 'o', 'h', 'l', 'c', 'v') if k in j}
            if len(x.get('t') or []) < 1000:
                raise ValueError(f"DNSE trả về {len(x.get('t') or [])} phiên")
            out = x
            break
        except Exception as e:
            print(f'  DNSE lỗi lần {attempt+1}: {e}')
            time.sleep(5 * (attempt + 1))
    from nguon_dp import vnindex as N
    nguon = 'DNSE'
    cu = out
    if cu is None:
        # bản lượt trước (cache) mới hơn bản trong repo thì dùng bản đó
        for f in (VNI_CU, 'data/VNINDEX.json'):
            try:
                x = json.load(open(f))
                if len(x['t']) >= 1000 and (cu is None or x['t'][-1] > cu['t'][-1]):
                    cu = x
            except Exception:
                pass
        if cu is None:
            raise SystemExit('KHỞI TẠO HỎNG: DNSE không trả VN-Index và không có bản lượt trước')
    gio = dt.datetime.utcnow() + dt.timedelta(hours=7)
    hom = gio.date().isoformat()
    can_bu = out is None or (gio.weekday() < 5 and gio.hour >= 16 and _cuoi(cu) < hom)
    if can_bu:
        kq = N.bu(cu)
        if kq is None and out is None:
            raise SystemExit('KHỞI TẠO HỎNG: DNSE hỏng và cả bốn nguồn VN-Index dự phòng đều không dùng được')
        if kq and (kq[2] or out is None):
            out, nguon = kq[0], (f'DNSE + {kq[1]}' if out is not None else f'{kq[1]} (dự phòng, DNSE hỏng)')
            print(f'::warning::VN-Index: nối phiên {kq[2] or "không thiếu"} từ {kq[1]}')
    out = out or cu
    json.dump(out, open('data/VNINDEX.json', 'w'))
    try:
        import data_health as DH
        DH.put('vnindex', dict(source=nguon, status='OK', freshness=_cuoi(out)))
    except Exception as e:
        print('  data_health:', e)
    print(f"  data/VNINDEX.json — {len(out['t'])} phiên, gần nhất {_cuoi(out)} · nguồn {nguon}")


if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    print('KHỞI TẠO — sinh các file tĩnh')
    import importlib.util as _iu
    if _iu.find_spec('vnstock') and not patch_vnstock():
        print('  cảnh báo: không vá được vnstock, thử chạy tiếp')
    ex, ind = step_listing()
    ex = theo_hose(ex)
    step_sector(ind)
    step_universe(ex)
    step_vnindex()
    cat_ban_cu()
    print('KHỞI TẠO XONG')
