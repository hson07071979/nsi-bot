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

## Chế độ sinh tồn (24/12/2026)
- Dò nguồn trước khi cào (`do_song.py`), máy chủ hỏng 6 lần liên tiếp thì ngừng hỏi 5 phút (`nguon_dp/chung.py`): nguồn treo không ăn hết giờ của lượt dựng.
- Mất cache: `kho_sinh_ton.py` lấy lại giá + BCTC từ artifact (cất thứ Hai, thứ Năm, giữ 30 ngày).
- Cả sàn không giao dịch: `san_nghi.py` phân biệt sàn nghỉ thật với nguồn trả dòng rỗng.
- Luồng BCTC quý hỏng quá 3 đêm trong mùa báo cáo: giá ngày vẫn chạy, chỉ khoá mua mới các mã chưa xác nhận (`data/bctc_khoa_mua.json`).
- VPS, DNSE, KBS cùng chết: giá dự phòng tự kiểm bằng giá tham chiếu nối với phiên trước.
- Mọi nguồn giá cùng chết: không đăng số đoán. Web giữ bản cũ, tự hiện dòng "đang dừng ở phiên ..." và báo điện thoại.
- Thử phá nguồn: `tests/test_sinh_ton.py`. Monte Carlo: `dien_tap/monte_carlo_nguon.py` (ngày), `dien_tap/monte_carlo_quy.py` (quý).
