# -*- coding: utf-8 -*-
"""NSI Research System V4 — tầng dữ liệu của Lọc Port (22/11/2026).

Phạm vi (anh Sơn 22/11/2026): CHỈ Lọc Port. Không đụng bộ máy giao dịch nsi-bot (daily, publish, site, luật PROD).
Mọi thứ ở đây ghi vào port/state/v4/ → workflow port.yml chép về nhánh port-data.

  ro.py         rổ 120 có phiên bản + lịch sử (không trôi theo ngày như cờ thanh khoản của bot)
  facts.py      kho BCTC từng dòng (KQKD, CĐKT, LCTT, thuyết minh) — nguồn, kỳ, đơn vị, ngày công bố, lịch sử sửa
  trang_thai.py trạng thái 4 chiều (nghiên cứu / bằng chứng / đầu tư / vị thế) + đối chiếu mâu thuẫn giữa các sổ
  nganh.py      chỉ tiêu đặc thù ngành tính từ kho BCTC
  dinh_gia.py   định giá 3 kịch bản theo ngành + độ nhạy
  pheu.py       phễu 120 → 20 → 8 → 5 + cổng rủi ro + sổ lựa chọn

Quy ước dữ liệu (dùng chung, đừng tự chế):
  · giá cổ phiếu: NGHÌN ĐỒNG (59.2 = 59.200đ)          · tiền BCTC: ĐỒNG (như Vietcap trả)
  · ngày: 'YYYY-MM-DD' giờ VN                          · kỳ quý: 'Qn/YY'
  · mỗi số có `nguon`; không có nguồn = không phải dữ kiện
"""
DON_VI_GIA = 'nghin_dong'
DON_VI_TIEN = 'dong'
