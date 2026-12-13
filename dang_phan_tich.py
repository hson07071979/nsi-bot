# -*- coding: utf-8 -*-
"""ĐĂNG DỰ PHÒNG trang Phân tích 150 mã + Toàn cảnh — KHÔNG cần FireAnt (anh Sơn yêu cầu 13/12/2026).

Bối cảnh: 12–13/12/2026 FireAnt chết hơn 24 giờ, mọi lượt "Cập nhật Nguyễn Sơn Invest" dừng ở bước cào giá nên
trang Phân tích/Toàn cảnh đã viết xong không lên được web.

Cách làm (chỉ đụng hai thứ trên repo public: index.html và thư mục phan_tich/):
  1. DATA = khối dữ liệu của bản đang đăng (đọc từ public/index.html) — giữ NGUYÊN, nên tín hiệu, sổ lệnh,
     đèn, watchlist… y hệt bản khách đang thấy. Không tính lại gì của bộ máy giao dịch.
  2. Ghép lại index.html bằng mã JavaScript mới nhất (site_ghep.ghep — cùng hàm build_site2.py dùng).
  3. Số liệu trang Phân tích:
       · có data/fa.npz (cache của lượt cập nhật thành công gần nhất) → chạy lại phan_tich.py + toan_canh.py;
       · không có → dùng bản dựng sẵn trong du_phong/phan_tich/ (ghi rõ ngày giá trong index.json).
  4. Tự kiểm trước khi ghi: DATA đọc được và có ngày phiên, rổ ≥ 140 mã, trang mới có hàm pagePhanTich/pageToanCanh,
     DATA sau khi ghép trùng khớp từng byte ý nghĩa với DATA cũ.

Chạy:  python dang_phan_tich.py <thư mục repo public>
"""
import glob
import json
import os
import re
import shutil
import sys

import site_ghep

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'phan_tich')
SEED = os.path.join(HERE, 'du_phong', 'phan_tich')
RE_DATA = re.compile(r'<script id="DATA" type="application/json">(.*?)</script>', re.S)


def doc_data(html):
    m = RE_DATA.search(html)
    if not m:
        raise SystemExit('HONG: không tìm thấy khối DATA trong index.html đang đăng')
    return json.loads(m.group(1))


def so_lieu_phan_tich():
    fa = os.path.join(HERE, 'data', 'fa.npz')
    if os.path.exists(fa):
        import phan_tich
        import toan_canh
        phan_tich.chay()
        try:
            toan_canh.chay()
        except Exception as e:  # thiếu vĩ mô… → trang Toàn cảnh tự để trống mục đó
            print('::warning::toan_canh.py lỗi:', type(e).__name__, e)
        return 'tính lại từ fa.npz (cache lượt cập nhật gần nhất)'
    if not os.path.exists(os.path.join(SEED, 'index.json')):
        raise SystemExit('HONG: không có data/fa.npz lẫn bản dựng sẵn du_phong/phan_tich/')
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(SEED, '*.json')):
        shutil.copy(f, OUT)
    # 13/12/2026: bản dựng sẵn có thể còn luận điểm cũ -> ghi lại phần chữ cho khách từ bao_cao + kh/ (chuẩn CTG)
    import phan_tich
    print('ĐĂNG DỰ PHÒNG: mã đã viết lại theo chuẩn mới:', phan_tich.ghi_ban_khach(out=OUT))
    # nhận định hằng ngày (toan_canh_ld) vẫn gắn được vào bản dựng sẵn — đúng ngày số liệu thì hiện
    import toan_canh_ld
    f_tc = os.path.join(OUT, 'toan_canh.json')
    T = json.load(open(f_tc, encoding='utf-8'))
    toan_canh_ld.gan(T)
    json.dump(T, open(f_tc, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return 'bản dựng sẵn du_phong/phan_tich/'


def main(pub):
    f_idx = os.path.join(pub, 'index.html')
    cu = open(f_idx, encoding='utf-8').read()
    D = doc_data(cu)
    if not D.get('asof'):
        raise SystemExit('HONG: DATA của bản đang đăng không có ngày phiên')
    nguon = so_lieu_phan_tich()
    idx = json.load(open(os.path.join(OUT, 'index.json'), encoding='utf-8'))
    n = len(idx.get('ds') or [])
    if n < 140:
        raise SystemExit(f'HONG: rổ Phân tích chỉ {n} mã')

    moi = site_ghep.ghep(json.loads(json.dumps(D)))
    for ham in ('function pagePhanTich', 'function pageToanCanh'):
        if ham not in moi:
            raise SystemExit(f'HONG: trang ghép thiếu {ham}')
    if doc_data(moi) != json.loads(json.dumps(D), parse_constant=lambda c: None):
        raise SystemExit('HONG: DATA sau khi ghép khác bản đang đăng — không ghi')

    open(f_idx, 'w', encoding='utf-8').write(moi)
    dst = os.path.join(pub, 'phan_tich')
    os.makedirs(dst, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, '*.json')):
        shutil.copy(f, dst)
    print(f'ĐĂNG DỰ PHÒNG: giữ DATA phiên {D["asof"]} · Phân tích {n} mã, giá ngày {idx.get("ngay")} ({nguon}) · '
          f'{len(glob.glob(os.path.join(dst, "*.json")))} file phan_tich/')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'public')
