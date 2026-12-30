# -*- coding: utf-8 -*-
"""PHIÊN ĐÃ ĐÓNG CỬA CHƯA (30/12/2026). Một định nghĩa dùng chung cho daily.yml (bước `kiem`), fireant.py và cho_lenh.py.

Lỗi sáng 29/12/2026: FireAnt đã tạo sẵn dòng ngày 29/12 từ trước giờ mở cửa (khối lượng 0). Lượt 08:30 thấy dòng đó, tưởng
phiên 29/12 đã xong nên dựng cả bản trên một phiên rỗng, mất 65 phút rồi trượt kiểm tra. Từ nay phiên hôm nay chỉ được tính
sau 15:15 giờ Việt Nam (cùng mốc với gia_du_phong.phien_thieu)."""
import datetime as dt

DONG = 15 * 60 + 15


def gio_vn():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=7)


def het(now=None):
    """Ngày muộn nhất có thể đã đóng cửa (ISO). Ngày lễ / cuối tuần do dữ liệu nguồn quyết, không đoán ở đây."""
    now = now or gio_vn()
    d = now.date() if now.hour * 60 + now.minute >= DONG else now.date() - dt.timedelta(days=1)
    return d.isoformat()


def moi_nhat(ngay, now=None):
    """Phiên mới nhất ĐÃ ĐÓNG trong danh sách ngày của nguồn; '' nếu không có."""
    h = het(now)
    return max((str(d)[:10] for d in ngay if str(d)[:10] <= h), default='')
