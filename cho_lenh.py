# -*- coding: utf-8 -*-
"""TỐI NAY ĐÃ CÓ SỐ LỆNH MUA/BÁN CHƯA (30/12/2026). Không đổi luật nào: chốt chặn 80% của verify_build.py giữ nguyên.

Lỗi tối 29/12/2026: 21:00 FireAnt có giá nhưng chưa có số lệnh mua/bán (0/180 mã, tới khoảng 23:45 mới đủ). Lượt dựng chạy 33 phút
rồi trượt ở bước cuối, và không ai gọi lại cho tới sáng. Từ nay:

  python cho_lenh.py mot_lan   daily.yml gọi trước khi dựng: chưa có số thì in `cho=true` (bỏ lượt này, gọi người canh)
  python cho_lenh.py canh      canh_toi.yml: hỏi lại mỗi 8 phút tới 23:50; đủ số thì gọi daily.yml rồi thoát.
                               Quá 23:50 thì thôi, bốn lượt sáng 07:30–08:30 dựng tiếp.

FireAnt chết hẳn, hoặc nguồn phụ (Vietstock / CafeF) đã có số -> coi là SẴN SÀNG: dây chuyền có sẵn nguồn dự phòng."""
import datetime as dt, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from phien_xong import gio_vn, DONG

PHU = 0.90              # cao hơn chốt chặn 0.80 một bậc, để dựng xong không trượt sát nút
GTGD = 5e9              # mã "thanh khoản", bằng verify_build.py / orderflow_fill.py
NGHI, HAN, SOM = 8 * 60, 23 * 60 + 50, 21 * 60 + 5
MAU_PHU = ('FPT', 'HPG', 'VCB', 'SSI', 'MBB')
CHU, WEB, BOT = os.environ.get('CHU') or 'hson07071979', os.environ.get('REPO') or 'nguyensoninvest', os.environ.get('GITHUB_REPOSITORY') or 'hson07071979/nsi-bot'


def _get(u, timeout=20):
    r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json', 'Referer': 'https://fireant.vn/', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(r, timeout=timeout) as x:
        return json.loads(x.read().decode('utf-8'))


def trang():
    return _get(f'https://raw.githubusercontent.com/{CHU}/{WEB}/main/thresholds.json?t={int(time.time())}', 40)


def dong(sym, ngay):
    """Dòng ngày của một mã: dict · {} nếu nguồn trả lời mà chưa có phiên này · None nếu nguồn hỏng."""
    for lan in range(2):
        try:
            a = _get(f'https://www.fireant.vn/api/Data/Companies/HistoricalQuotes?symbol={sym}&startDate={ngay}&endDate={ngay}')
            if isinstance(a, list):
                return next((r for r in a if str(r.get('Date'))[:10] == ngay), {})
        except Exception:
            pass
        time.sleep(1 + lan)
    return None


def phu_xet(rows):
    """rows: kết quả dong() của từng mã -> (trạng thái, độ phủ, số mã thanh khoản). chet / chua_phien / thieu / du"""
    song = [r for r in rows if r is not None]
    if len(song) < 0.5 * max(1, len(rows)):
        return 'chet', 0.0, 0
    tk = [r for r in song if (r.get('TotalValue') or 0) >= GTGD]
    if len(tk) < 20:
        return 'chua_phien', 0.0, len(tk)
    p = sum(1 for r in tk if (r.get('BuyCount') or 0) > 0 and (r.get('SellCount') or 0) > 0) / len(tk)
    return ('du' if p >= PHU else 'thieu'), p, len(tk)


def nguon_phu(ngay):
    """Vietstock hoặc CafeF đã có số lệnh của phiên này chưa (cùng định nghĩa, orderflow_fill.py dùng để lấp)."""
    try:
        from sources import vietstock, cafef
    except Exception as e:
        print('  không nạp được nguồn phụ:', type(e).__name__); return False
    for ten, m in (('Vietstock', vietstock), ('CafeF', cafef)):
        n = 0
        for s in MAU_PHU:
            try:
                n += any(r.get('available') and r.get('date') == ngay for r in m.probe(s, ngay) or [])
            except Exception:
                pass
        if n == len(MAU_PHU):
            print(f'  {ten} đã có số lệnh {n}/{len(MAU_PHU)} mã mẫu'); return True
    return False


def san_sang(ma, ngay):
    with ThreadPoolExecutor(8) as p:
        tt, phu, n = phu_xet(list(p.map(lambda s: dong(s, ngay), ma)))
    print(f'{gio_vn():%H:%M} · phiên {ngay} · FireAnt: {tt} · {phu:.0%} của {n} mã thanh khoản có số lệnh', flush=True)
    if tt in ('du', 'chet'):
        return True
    return nguon_phu(ngay)              # thieu / chua_phien: gia_du_phong.py + orderflow_fill.py lấp được nếu nguồn phụ đã có


def buoi_toi(now):
    """Ngày của phiên cần chờ, hoặc None ngoài khung chờ (cuối tuần, trước 15:15)."""
    return now.date().isoformat() if now.weekday() < 5 and now.hour * 60 + now.minute >= DONG else None


def ma_theo_doi(t):
    return sorted(t.get('syms') or {})


def mot_lan():
    ngay = buoi_toi(gio_vn()); cho = False
    if ngay:
        t = trang()
        if str(t.get('asof') or '') < ngay and ma_theo_doi(t):
            cho = not san_sang(ma_theo_doi(t), ngay)
    print('=> ' + ('CHƯA đủ số lệnh mua/bán — bỏ lượt này, chuyển cho người canh' if cho else 'không cần chờ'))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write(f'cho={"true" if cho else "false"}\n')
    return cho


def goi_dung():
    r = urllib.request.Request(f'https://api.github.com/repos/{BOT}/actions/workflows/daily.yml/dispatches', method='POST',
                               data=json.dumps(dict(ref='main', inputs=dict(nguon='dong-ho'))).encode(),
                               headers={'Authorization': f'Bearer {os.environ["GH_TOKEN"]}', 'Accept': 'application/vnd.github+json', 'User-Agent': 'nsi-canh-toi'})
    with urllib.request.urlopen(r, timeout=30) as x:
        print('đã gọi bản dựng:', x.status)


def canh(bay_gio=gio_vn, ngu=time.sleep, goi=goi_dung):
    ngay = buoi_toi(bay_gio())
    if not ngay:
        print('ngoài khung buổi tối — không làm gì'); return 'ngoai_khung'
    while True:
        now = bay_gio()
        if now.date().isoformat() != ngay or now.hour * 60 + now.minute > HAN:
            print('::warning::Tới 23:50 vẫn chưa đủ số lệnh mua/bán. Lượt 07:30 sáng mai dựng tiếp.'); return 'de_sang'
        if now.hour * 60 + now.minute < SOM:
            ngu(300); continue              # để đồng hồ 21:00 đi trước, người canh chỉ là lưới đỡ
        try:
            t = trang()
            if str(t.get('asof') or '') >= ngay:
                print('trang đã có phiên', ngay); return 'xong'
            if ma_theo_doi(t) and san_sang(ma_theo_doi(t), ngay):
                goi(); return 'da_goi'
        except Exception as e:
            print(f'  lượt hỏi lỗi: {type(e).__name__}: {e}', flush=True)
        ngu(NGHI)


if __name__ == '__main__':
    {'mot_lan': mot_lan, 'canh': canh}[sys.argv[1]]()
