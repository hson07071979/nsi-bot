# -*- coding: utf-8 -*-
"""BÁO CÁO CŨ KHÔNG ĐƯỢC RƠI MẤT (01/01/2027).

Vietcap chỉ trả BCTC của khoảng 8 năm gần nhất. Sang 2027 nguồn cắt nguyên năm 2018: bộ máy thiếu nền so sánh cho các phiên đầu
chuỗi, lịch sử lệnh đổi 273 -> 269 (BSR 18/01/2023 thành TCM) và "từ 2023" trên web tụt từ +274,5% xuống +265,6% dù luật và giá không đổi.

Quý CŨ HƠN quý sớm nhất mà nguồn vừa trả thì lấy lại từ (1) bản đêm trước, (2) bản cất cứng lich_su/bctc_2018.json.gz.
Chỉ bù phía đầu chuỗi: quý nguồn đang trả thì số của nguồn luôn thắng, lỗ ở giữa chuỗi không bị lấp.
"""
import gzip, json, os

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lich_su', 'bctc_2018.json.gz')
PHAN = ('ratio', 'is', 'cf')


def khoa(r, phan):
    try:
        return int(r.get('yearReport') or r.get('year') or 0), int((r.get('quarter') if phan == 'ratio' else r.get('lengthReport')) or 0)
    except (TypeError, ValueError):
        return 0, 0


def bu(raw, truoc=None, goc=None):
    """Sửa `raw` tại chỗ. -> số dòng đã bù."""
    if goc is None:
        goc = json.loads(gzip.open(GOC).read()) if os.path.exists(GOC) else {}
    n = 0
    for s, d in raw.items():
        for p in PHAN:
            co = [k for k in (khoa(r, p) for r in d.get(p) or []) if k[0]]
            if not co:
                continue            # mã đang hỏng phần này: để bước mượn số đêm trước lo, không dựng chuỗi chỉ có số cũ
            dau, them = min(co), {}
            for kho in (goc, truoc or {}):      # bản đêm trước ghi đè bản cất cứng
                for r in (kho.get(s) or {}).get(p) or []:
                    k = khoa(r, p)
                    if k[0] and k < dau:
                        them[k] = r
            if them:
                d[p] = [them[k] for k in sorted(them)] + list(d[p]); n += len(them)
    return n


def bu_ngay(moi, truoc):
    """Ngày công bố: CafeF chỉ trả vài năm gần nhất. Giữ ngày của quý cũ hơn quý sớm nhất nguồn vừa trả. -> số ngày đã bù."""
    n = 0
    for s, d in moi.items():
        for ng, ds in d.items():
            if not ds:
                continue
            dau = min(ds)
            for k, v in ((truoc.get(s) or {}).get(ng) or {}).items():
                if k < dau:
                    ds[k] = v; n += 1
    return n


def thieu_nam(raw, den_nam, toi_thieu=600):
    """Các năm từ 2018 tới `den_nam` mà quá ít mã còn KQKD -> {năm: số mã}. Rỗng = lịch sử đủ."""
    dem = {y: du_lich_su(raw, y) for y in range(2018, den_nam + 1)}
    return {y: n for y, n in dem.items() if n < toi_thieu}


def du_lich_su(raw, nam=2018):
    """Số mã còn KQKD của năm `nam`."""
    return sum(1 for d in raw.values() if any(khoa(r, 'is')[0] == nam for r in d.get('is') or []))
