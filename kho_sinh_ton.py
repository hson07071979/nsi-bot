# -*- coding: utf-8 -*-
"""KHO SINH TỒN (24/12/2026). Nguồn dự phòng chỉ NỐI THÊM phiên vào bản cũ; bản cũ nằm trong cache GitHub, mà cache bị xoá sau 7 ngày
không dùng hoặc khi quá dung lượng. Mất cache đúng lúc FireAnt/Vietcap chết thì không còn gì để nối.

Mỗi thứ Hai và thứ Năm cất một bản giá + BCTC thành artifact (giữ 30 ngày). Đầu lượt dựng, file nào thiếu hoặc hỏng thì lấy lại từ đó.
  python kho_sinh_ton.py lay gia|bctc      lấy lại file còn thiếu (không thiếu thì không làm gì)
  python kho_sinh_ton.py den_ngay          in "co=true/false" cho GITHUB_OUTPUT"""
import datetime as dt
import io
import json
import os
import sys
import urllib.request
import zipfile

TEN = 'kho-sinh-ton'
GIA = ['data/fireant_daily.json']
BCTC = ['data/funda_raw2.json', 'data/funda_age.json', 'data/ngay_cong_bo.json']


def tot(f):
    """File có và đọc được JSON không rỗng (funda_age rỗng là bình thường)."""
    try:
        x = json.load(open(f, encoding='utf-8'))
        return f.endswith('funda_age.json') or bool(x)
    except Exception:
        return False


class _KhongMang(urllib.request.HTTPRedirectHandler):
    """Link tải là địa chỉ ký sẵn ở máy chủ khác: gửi kèm token GitHub sang đó sẽ bị từ chối."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return urllib.request.Request(newurl)


def _goi(url):
    r = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': 'application/vnd.github+json'})
    return urllib.request.build_opener(_KhongMang).open(r, timeout=300).read()


def lay(ds, goi=_goi):
    thieu = [f for f in ds if not tot(f)]
    if not thieu:
        print('cache còn đủ:', ', '.join(ds)); return []
    print('::warning::cache thiếu hoặc hỏng:', ', '.join(thieu), '— tìm trong kho sinh tồn')
    api = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/artifacts?name={TEN}&per_page=20"
    ban = sorted((a for a in json.loads(goi(api)).get('artifacts') or [] if not a.get('expired')), key=lambda a: a['created_at'], reverse=True)
    for a in ban[:3]:
        try:
            z = zipfile.ZipFile(io.BytesIO(goi(a['archive_download_url'])))
            ten = {n.split('/')[-1]: n for n in z.namelist()}
            for f in list(thieu):
                n = ten.get(os.path.basename(f))
                if not n:
                    continue
                os.makedirs(os.path.dirname(f), exist_ok=True)
                open(f + '.tmp', 'wb').write(z.read(n))
                if f.endswith('funda_age.json') or tot(f + '.tmp'):
                    os.replace(f + '.tmp', f); thieu.remove(f); print('  lấy lại', f, 'từ bản', a['created_at'])
                else:
                    os.remove(f + '.tmp')
        except Exception as e:
            print('  bản', a.get('created_at'), 'không dùng được:', type(e).__name__)
        if not thieu:
            break
    if thieu:
        print('::warning::kho sinh tồn không có:', ', '.join(thieu))
    return thieu


if __name__ == '__main__':
    if sys.argv[1] == 'den_ngay':
        hom = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)).date()
        dau = hom <= dt.date(2026, 12, 31)      # tuần đầu cất mọi lượt để kho có bản ngay
        print('co=' + ('true' if (dau or hom.weekday() in (0, 3)) and tot(GIA[0]) and tot(BCTC[0]) else 'false'))
    else:
        lay(dict(gia=GIA, bctc=BCTC)[sys.argv[2]])
