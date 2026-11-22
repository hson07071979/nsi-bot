# Lưu trữ Lọc Port V3 (chỉ đọc)

Ngày 22/11/2026 anh Sơn chốt: bộ máy V4 thay V3, đóng sổ cũ, mở sổ V4. Mọi thứ trong thư mục này là dữ liệu V3 lúc đóng. Không lượt chạy nào đọc hay ghi vào đây nữa (port.yml chỉ chép và ghi `port/state/v4/`).

- `chot_so_v3.json`: ảnh chốt sổ giả lập V3, tính bằng port/sim.py trên giá đóng cửa phiên 20/11/2026. NAV 970.226.534 đ (−2,98%; VN-Index cùng kỳ −0,56%), 13 lệnh, đang cầm 10 mã, đã giải ngân 43,8% NAV.
- `so_gia_lap.json`: sổ lệnh đầy đủ. Các file `so_*` là các sổ V3 (intel, nhận định, pool, lọc quỹ, dự đoán, bất đồng, hồ sơ).
- `luan_diem/`, `ho_so/`, `danh_muc.json`, `so_lenh.json`: luận điểm, hồ sơ doanh nghiệp và pitch cũ. Đây là nguồn tham khảo khi viết hồ sơ V4, nhưng phải kiểm lại trước khi dùng vì đây không phải dữ kiện đã xác minh.
- Mã V3 nằm trong lịch sử git của nsi-bot (trước PR #68).
