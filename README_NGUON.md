# Nguồn dữ liệu và nguồn dự phòng (24/12/2026)

| Dữ liệu | Nguồn chính | Dự phòng, theo thứ tự | Chặn số sai |
|---|---|---|---|
| Giá ngày, khối ngoại | FireAnt | VNDIRECT → Vietstock → CafeF | so 30 mã lớn với VPS / DNSE / KBS |
| Số lệnh đặt mua, bán | FireAnt | HNX, Vietstock, CafeF | trống thì để trống |
| BCTC quý | Vietcap | VNDIRECT, FireAnt; CafeF đối chứng | phải có nguồn thứ hai khớp ≤ 1% mới nhận |
| Danh sách mã | Vietcap | bản đêm trước + cập nhật từ VNDIRECT | ≥ 300 mã |
| VN-Index ngày | DNSE | VNDIRECT → VPS → SSI → CafeF | khối lượng quy về thang DNSE |
| Giá trong phiên (bộ quét) | FireAnt | Vietcap → VPS | không có thì để "chưa biết", không báo MUA |
| Lãi tiết kiệm | Cake | CafeF (trang) → CafeF (file) | hai nguồn lệch > 0,3 điểm thì không ghi |
| Liên ngân hàng, trái phiếu 10 năm | NHNN, VIRA | không có: giữ số cũ, web ghi "số cũ" | khoảng hợp lý, ngày số liệu |
| Vĩ mô quốc tế | FRED, Yahoo | Kho bạc Mỹ, Fed New York, Stooq, Vietcombank | nguồn thứ hai để đối chiếu; hỏng hết thì giữ số cũ |

- `gia_du_phong.py`, `bctc_du_phong.py`: chạy ngay sau bước cào chính trong `daily.yml`. Nguồn chính tốt thì không làm gì.
- Lượt sau nguồn chính sống lại sẽ ghi đè số dự phòng.
- Phần chỉ số BCTC (ROE, nợ/vốn, EBIT) không dựng lại từ nguồn dự phòng; quý đó chờ như luật "BCTC ra chậm" sẵn có.
- Bảng giá dự phòng trong phiên không gồm khối lượng thoả thuận (FireAnt có), nên chuông có thể báo thiếu, không báo thừa.
- `kiem_nguon.yml` (thứ Bảy): giả lập từng nguồn chính chết rồi so với số thật; trượt thì báo điện thoại. Không ghi, không đăng gì.
