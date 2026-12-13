# Danh sách sẵn sàng giải ngân — 13/12/2026 (tham khảo, review theo quý)

Đây là bản tham khảo, không đổi luật vào lệnh của hệ thống.
- Chỉ mã đã Tầm soát tay và được kết luận CONFIRMED mới nằm ở mục **Sẵn sàng**.
- Trần áp dụng: mỗi mã 15%, mỗi ngành 30%, tổng 90%, tối đa 2 ngân hàng trong Tầm soát 5.
- Lịch review: sau BCTC Q4/2026, chậm nhất 15/2/2027; sau đó mỗi quý một lần.

## 1. Sẵn sàng giải ngân

| Mã | Ngành | Điểm V4 | Tỷ trọng | Giá TC | Cơ sở | Xấu | Cắt lỗ | Review |
|---|---|---|---|---|---|---|---|---|
| **CTG** | Ngân hàng | 60 (tay) | **8% NAV** | 29.7 | 48.0 (+62%) | +27% | −15% giá vốn | 15/2/2027 |

Tổng giải ngân: **8% NAV**. Ngân hàng dùng 8/30% trần ngành. 92% còn lại để tiền mặt.

## 2. Hàng chờ Tầm soát tay — vào được nếu đạt CONFIRMED

Cả ba ứng viên đều là ngân hàng. Vì CTG đã chiếm một suất, theo trần 2 ngân hàng **chỉ một mã được vào thêm**.

| Mã | Tiềm năng | Xấu | Điểm máy | Cần kiểm trước khi vào |
|---|---|---|---|---|
| **MBB** | +49% | +17% | 59 | Bao phủ nợ xấu ~85%, nhóm 3 gấp đôi trong Q3, cho vay BĐS tăng nhanh — cần thuyết minh nhóm nợ Q4. |
| **SHB** | +77% | +28% | 57 | Lãi bán SHBFinance là một lần (đặt vào Q4/2026E); cần bao phủ và nợ nhóm 2 từ BCTC gốc; vốn hóa so với ROE 16–19%. |
| **TPB** | +78% | +34% | 52 | Bao phủ ~57% (thấp) — rủi ro trích lập bổ sung; cần nợ nhóm 2–5 Q3/Q4. |

Gợi ý thứ tự Tầm soát tay: **MBB → SHB → TPB**.
- MBB có chất lượng và thanh khoản tốt nhất nhóm.
- TPB có bao phủ thấp nhất.

## 3. Theo dõi — tiềm năng đủ nhưng chưa sạch

| Mã | Tiềm năng | Xấu | Điểm máy | Vướng |
|---|---|---|---|---|
| CTR | +35% | −4% | 48 | điểm máy < 50 |
| FPT | +43% | −11% | 46 | tiền từ kinh doanh 4 quý 0,49 lần LN |
| IDC | +25% | −20% | 46 | điểm máy < 50 |
| VGC | +22% | −19% | 46 | điểm máy < 50 |
| VPB | +56% | +19% | 46 | máy cờ đỉnh chu kỳ lợi nhuận |
| MWG | +35% | −11% | 45 | tiền từ kinh doanh 4 quý chỉ 0,22 lần LN; máy cờ đỉnh chu kỳ lợi nhuận |
| ACB | +28% | −2% | 43 | điểm máy < 50 |
| DHC | +30% | −6% | 43 | máy cờ đỉnh chu kỳ lợi nhuận |
| GEE | +23% | −22% | 43 | tiền từ kinh doanh 4 quý 0,33 lần LN |
| HAH | +19% | −28% | 43 | điểm máy < 50 |
| VCP | +36% | −34% | 42 | điểm máy < 50 |
| ACV | +19% | −16% | 41 | điểm máy < 50 |
| VCB | +28% | +5% | 41 | điểm máy < 50 |
| VVS | +25% | −34% | 41 | điểm máy < 50 |
| NAB | +37% | +2% | 40 | dự phòng 9T giảm −79% — lợi nhuận được đỡ |

Đủ 43 mã theo dõi và 103 mã loại: `TAM_SOAT_150.md`. Hồ sơ A–F từng mã: `tam_soat/<MÃ>.json`.

## Cập nhật 13/12/2026 — Tầm soát tay đợt 1 (hàng chờ ngân hàng)
| Mã | Kết luận tay | Lý do chính | Điều kiện xem lại |
|---|---|---|---|
| MBB | Chưa đạt | Nợ xấu thực 1,67% (báo cáo ghi 1,42% — số cũ), nợ chuyển quá hạn 0,99%/quý, LDR 99,4% | Q4: chuyển quá hạn <0,6%, bao phủ ≥85% |
| SHB | Chưa đạt | Lãi Q4 có khoản bán SHBFinance một lần; pha loãng ~9%; P/B mục tiêu 1,0 quá tay (NSI: 0,85 → ~14k) | Q4 lõi +15%, nhóm 2 <1,2% |
| TPB | Loại | Nợ xấu +750 tỷ Q3 nhưng dự phòng giảm → bao phủ 57% | Bao phủ >70% |

→ Danh sách sẵn sàng giải ngân vẫn chỉ **CTG**. Slot ngân hàng thứ 2 để trống. Đợt tiếp: 43 mã THEO DÕI ngoài ngân hàng.

## Cập nhật 13/12/2026 — xong Tầm soát tay mức 1 cho cả 150 mã
- Sẵn sàng (đã xác nhận): **CTG** — giá mua tham khảo ≤29.700đ, cắt lỗ <25.250đ.
- Ứng viên làm sâu mức 2: VPB (NH thứ 2), ACB (dự bị), CTR, FPT, DHC, MZG.
- Chi tiết từng mã: phan_tich/giai_ngan/<MÃ>.md · tiến độ: TIEN_DO.md.
