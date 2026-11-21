# -*- coding: utf-8 -*-
"""Tạo 3 bản index.html để so trang khách trước/sau khi tách DATA (chạy offline, không ghi gì ra repo thật).

python3 -I tao_ban_thu.py <index.html đang chạy> <thư mục ra>
  cu.html        = y hệt bản đang chạy (JS cũ + DATA đầy đủ)
  moi_full.html  = JS mới + DATA đầy đủ   (trang quản trị sau khi Worker chèn KV)
  moi_pub.html   = JS mới + DATA công khai (repo public)
JS mới = JS cũ + đúng các thay đổi của site/part2.js, p12.js, p21.js (áp bằng thay chuỗi — test lỗi nếu chuỗi không khớp).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import cong_khai_data as CK  # noqa: E402

THAY = [
    ("""function heSoKH() {
  if (typeof laQuanTri === 'function' && laQuanTri()) return 1;
  if (heSoKH._k != null) return heSoKH._k;""",
     """function heSoKH() {
  if (typeof laQuanTri === 'function' && laQuanTri()) return 1;
  if (D.kh_goc) return 1;
  if (heSoKH._k != null) return heSoKH._k;"""),
    ("function navHienTai()", "function laKhach() { return !(typeof laQuanTri === 'function' && laQuanTri()); }\nfunction navHienTai()"),
    ("const shK = p.shares ? (kKH === 1 ? p.shares :", "const shK = p.shares ? (!laKhach() ? p.shares :"),
    ("tu: heSoKH() === 1 ? '02/01/2019' : '01/2023' };", "tu: !laKhach() ? '02/01/2019' : '01/2023' };"),
    ("sh: heSoKH() === 1 ? v.sh : Math.max(100,", "sh: !laKhach() ? v.sh : Math.max(100,"),
]
RX = re.compile(r'(<script id="DATA"[^>]*>)(.*?)(</script>)', re.S)


def main(src, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    s = Path(src).read_text(encoding='utf-8')
    m = RX.search(s)
    D = json.loads(m.group(2))
    moi = s
    for a, b in THAY:
        assert moi.count(a) == 1, ('chuỗi JS không khớp đúng 1 lần', a[:60], moi.count(a))
        moi = moi.replace(a, b)
    P, info = CK.tach(D)
    loi = CK.kiem(P)
    assert not loi, loi
    (out / 'cu.html').write_text(s, encoding='utf-8')
    (out / 'moi_full.html').write_text(moi, encoding='utf-8')
    pub = RX.sub(lambda mm: mm.group(1) + CK.dumps(P) + mm.group(3), moi, count=1)
    (out / 'moi_pub.html').write_text(pub, encoding='utf-8')
    print(json.dumps(dict(info, kb_cu=len(s) // 1024, kb_pub=len(pub) // 1024), ensure_ascii=False))


if __name__ == '__main__':
    main(*sys.argv[1:3])
