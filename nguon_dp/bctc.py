# -*- coding: utf-8 -*-
"""BCTC QUÝ từ nguồn dự phòng, quy về mã chỉ tiêu Vietcap bằng cách TỰ HỌC ÁNH XẠ.

Mỗi loại hình (sản xuất, ngân hàng, chứng khoán, bảo hiểm) có tên chỉ tiêu khác nhau, gõ tay bảng quy đổi là chỗ dễ sai nhất.
Thay vào đó: với TỪNG mã, lấy các quý mà Vietcap đã có, tìm dòng của nguồn dự phòng có số TRÙNG KHỚP ở những quý đó.
Khớp đủ nhiều quý thì dòng ấy chính là chỉ tiêu cần tìm; không khớp thì không dùng nguồn đó cho mã đó. Không bao giờ đoán.

  fireant(sym)   www.fireant.vn  Finance/LastestFinancialReports (KQKD, lưu chuyển tiền tệ, cân đối)
  vndirect(sym)  api-finfo.vndirect.com.vn  financial_statements (mã số chỉ tiêu)
  cafef(sym)     tóm tắt KQKD (đơn vị nghìn đồng) — chỉ để ĐỐI CHỨNG
Mỗi hàm trả {'ky': {(năm, quý): {tên dòng: số}}, 'ngay': {(năm, quý): 'YYYY-MM-DD'}}.
"""
import datetime as dt
from .chung import goi

FA = 'https://www.fireant.vn/api/Data/Finance/LastestFinancialReports'
VND = 'https://api-finfo.vndirect.com.vn/v4/financial_statements'
CF = 'https://cafef.vn/du-lieu/Ajax/PageNew/FinanceReport.ashx'

DOANH_THU = ('isa3', 'isb38', 'isb27', 'isi103', 'iss141')      # thứ tự ưu tiên y như prep.parse_funda
IS_CAN = ('isa22', 'isa20', 'isa16', 'isa14', 'isa8')           # LNST công ty mẹ, LNST, LNTT, lợi nhuận khác, lãi vay
CF_CAN = ('cfa18',)                                             # lưu chuyển tiền thuần từ kinh doanh


def quy_cuoi(ngay=None):
    d = ngay or dt.date.today()
    q = (d.month - 1) // 3          # quý vừa kết thúc
    return (d.year, q) if q else (d.year - 1, 4)


def fireant(sym, n=10, ky=None):
    y, q = ky or quy_cuoi()
    out = {}
    for ty in (2, 4, 3, 1):
        if ty == 3 and any(t == 'cf' for v in out.values() for (t, _) in v):
            continue                # đã có LCTT gián tiếp thì khỏi hỏi trực tiếp
        j = goi(FA, params=dict(symbol=sym, type=ty, year=y, quarter=q, count=n), ref='https://fireant.vn/', nhip=0.12, ten='fireant BCTC')
        if j is None and ty == 2:
            return None
        phan = {2: 'is', 3: 'cf', 4: 'cf', 1: 'bs'}[ty]
        for i, r in enumerate(j or []):
            for v in r.get('Values') or []:
                if v.get('Value') is not None and v.get('Quarter') in (1, 2, 3, 4):
                    out.setdefault((int(v['Year']), int(v['Quarter'])), {})[(phan, f"{i}:{str(r.get('Name'))[:60]}")] = float(v['Value'])
    # LCTT trực tiếp của nhiều mã dừng ở 2007: chỉ giữ quý trong 4 năm gần đây
    return dict(ky={k: v for k, v in out.items() if k[0] >= y - 4}, ngay={})


def vndirect(sym, n=10, ky=None):
    y, q = ky or quy_cuoi()
    tu = dt.date(y - 3, 1, 1).isoformat()
    out, ngay = {}, {}
    for p in range(1, 9):
        j = goi(VND, params=dict(q=f'code:{sym}~reportType:QUARTER~fiscalDate:gte:{tu}', sort='fiscalDate', size=2000, page=p), ten='vndirect BCTC', nhip=0.12)
        if not isinstance(j, dict) or not isinstance(j.get('data'), list):
            return None if p == 1 else dict(ky=out, ngay=ngay)
        for x in j['data']:
            if x.get('numericValue') is None:
                continue
            d = str(x['fiscalDate'])
            k = (int(d[:4]), (int(d[5:7]) + 2) // 3)
            out.setdefault(k, {})[('x', f"{int(x['modelType'])}:{int(x['itemCode'])}")] = float(x['numericValue'])
            if x.get('createdDate'):
                c = str(x['createdDate'])[:10]
                ngay[k] = min(ngay.get(k, c), c)
        if p >= int(j.get('totalPages') or 1):
            break
    return dict(ky=out, ngay=ngay)


def cafef(sym, ky):
    """Lợi nhuận quý `ky` theo CafeF (đồng) để đối chứng; None nếu chưa có."""
    j = goi(CF, params=dict(Type=1, Symbol=sym, TotalRow=4, EndDate=f'{ky[1]}-{ky[0]}', ReportType='QUY', Sort='DESC'), ref='https://cafef.vn/', ten='cafef BCTC')
    try:
        for x in j['Data']['Value']:
            if (int(x['Year']), int(x['Quater'])) == tuple(ky):
                return [float(v['Value']) * 1000 for v in x['Value'] if v['Code'] in ('NetIncome', 'LNSTTNDN') and v.get('Value') is not None]
    except Exception:
        pass
    return None


def _khop(a, b):
    return abs(a - b) <= max(2e-3 * abs(a), 2e6)


def hoc(goc, nguon, truong, toi_thieu=4, ty_le=0.8):
    """goc: {(y,q): {chỉ tiêu Vietcap: số}} · nguon['ky'] -> {chỉ tiêu: (tên dòng, dấu)} cho các chỉ tiêu khớp được."""
    K = nguon['ky']
    chung = sorted(set(goc) & set(K))[-9:]
    out = {}
    for f in truong:
        ks = [k for k in chung if goc[k].get(f)]
        if len(ks) < toi_thieu:
            continue
        ung = {}
        for ten in set().union(*(K[k].keys() for k in ks)):
            for dau in (1, -1):
                co = [k for k in ks if K[k].get(ten) is not None]
                dung = [k for k in co if _khop(goc[k][f], dau * K[k][ten])]
                if len(dung) >= max(toi_thieu, ty_le * len(ks)):
                    ung[(ten, dau)] = (len(dung), ks[-1] in dung)
        if ung:     # nhiều dòng cùng khớp (vd LNTT ở KQKD và ở LCTT): ưu tiên khớp nhiều quý nhất, có quý gần nhất, rồi theo tên
            out[f] = max(ung, key=lambda t: (ung[t], str(t)))
    return out


def dong(vc, phan):
    """Danh sách quý của Vietcap ('is'/'cf') -> {(năm, quý): bản ghi}"""
    return {(int(r['yearReport']), int(r['lengthReport'])): r for r in vc.get(phan) or [] if r.get('yearReport') and r.get('lengthReport') in (1, 2, 3, 4)}


def dich(vc, nguon, ky):
    """Dựng bản ghi quý `ky` theo khuôn Vietcap. -> ({'is': rec|None, 'cf': rec|None}, ghi chú)"""
    I, C = dong(vc, 'is'), dong(vc, 'cf')
    x = nguon['ky'].get(tuple(ky))
    if not x:
        return None, 'nguồn chưa có quý này'
    gan = [I[k] for k in sorted(I)[-6:]]
    dt_ = next((f for f in DOANH_THU if gan and sum(1 for r in gan if r.get(f)) >= 4), None)
    if not dt_:
        return None, 'không rõ dòng doanh thu'
    can = [dt_] + [f for f in IS_CAN if sum(1 for r in gan if r.get(f)) >= 4]
    m = hoc(I, nguon, can)
    if dt_ not in m or not ({'isa22', 'isa20'} & set(m)):
        return None, f'chưa khớp được {[f for f in can if f not in m]}'
    lay = lambda mm: {f: dau * x[ten] for f, (ten, dau) in mm.items() if x.get(ten) is not None}
    r = lay(m)
    if dt_ not in r or not (r.get('isa22') or r.get('isa20')):
        return None, 'quý mới thiếu doanh thu hoặc lợi nhuận'
    dau = dict(yearReport=int(ky[0]), lengthReport=int(ky[1]), publicDate=nguon['ngay'].get(tuple(ky)))
    out = {'is': dict(dau, **r), 'cf': None}
    mc = hoc(C, nguon, CF_CAN)
    rc = lay(mc)
    if rc.get('cfa18') is not None:
        out['cf'] = dict(dau, **rc)
    return out, 'thiếu ' + ' '.join(f for f in can if f not in r) if any(f not in r for f in can) else 'đủ'
