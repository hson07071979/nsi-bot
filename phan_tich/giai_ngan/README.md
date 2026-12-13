# Danh sách sẵn sàng giải ngân từ rổ 150 — 13/12/2026 (nội bộ)

Lập: Claude, theo luật Port V4 (`port/v4/so.py`, `cham.py`, `pheu.py`).
Giá tham chiếu là giá đóng cửa 10/12/2026.

Luật áp dụng:
- Chỉ mã Tầm soát CONFIRMED mới được READY.
- Điểm ≥70 được 12% NAV, 60–69 được 8%, dưới 60 không giải ngân.
- Trần: mỗi mã 15%, mỗi ngành 30%, tổng 90%, tối đa 2 mã cùng nhóm ở Tầm soát 5.
- **Không ép đủ số.**

## Kết luận: 1 mã đủ chuẩn, không phải 4–5

| Mã | Ngành | Điểm V4 | Tầm soát | Tỷ trọng | Trần ngành dùng | Báo cáo |
|---|---|---|---|---|---|---|
| **CTG** | Ngân hàng | **60** | CONFIRMED | **8% NAV** | 8/30% | `CTG.md` |
| **Tổng** | | | | **8% NAV** | | 92% còn lại là tiền mặt |

Lọc thô ra 19 mã: kịch bản cơ sở ≥ +20%, kịch bản xấu ≥ −20%, không vướng cổng cứng.
Chấm lại các mã đầu danh sách thì chỉ CTG đạt ≥60.
Các mã còn lại đều có lý do cụ thể để **chưa** giải ngân:

| Mã | Điểm ước | Vướng ở đâu | Cần gì để lên ≥60 |
|---|---|---|---|
| MWG | ~55 | Tiền từ kinh doanh 9T chỉ 3.044 tỷ trên 9.111 tỷ lãi (CFO/LN ~0,3), tồn kho +7.953 tỷ. Máy cờ đỉnh chu kỳ. Sau đợt ĐMX phát hành (Q3), MWG còn 85,96% ĐMX — mô hình đã tính (LN cổ đông/LNTT 0,73). 2027 cơ sở chỉ +9%. | BCTC Q4: tồn kho giảm, CFO bắt kịp LN. |
| FPT | ~53–55 | Trần thời điểm 0 (thế nền chưa có), mã đông người nên catalyst ≤12, nền lỏng 21%, CFO/LN 0,49. Chưa đọc BCTC gốc. | Nền giá hình thành; BCTC gốc xác nhận dòng tiền. |
| MBB | ~52 | Bao phủ nợ xấu 85%, cho vay BĐS tăng nhanh. | Bao phủ ≥100% hoặc nợ xấu chững. |
| TPB | ~50 | Bao phủ 57%. | Như trên. |
| VNM | ~50 | **Lỗi mô hình đã sửa:** EPS chưa trừ quỹ khen thưởng phúc lợi (~10% LN, 858 tỷ 9T theo BCTC Q3 KPMG soát xét). Giá trị cơ sở 63,3 → **57,0 nghìn (+4,6%)**, không còn biên an toàn. | Giá về ≤ ~48 nghìn hoặc LN 2027 vượt dự phóng. |
| GAS | ~50 | Cơ sở chỉ +2,5%. | Giá giảm. |
| VCB | thấp | Thế nền 1. | Nền giá. |
| ACB | ~47 | P/B cơ sở dưới p10 lịch sử — nhạy với chi phí vốn. | — |

Nếu muốn thêm mã thứ hai: ứng viên gần nhất là MWG sau BCTC Q4 (cuối 1/2027), với điều kiện CFO cải thiện.
Mã ngân hàng thứ hai (MBB) chỉ vào khi bao phủ cải thiện; trần ngân hàng còn dư 22%.

## Lỗi kiểm toán — anh Sơn duyệt 13/12/2026, đã xử lý

1. **Quỹ khen thưởng phúc lợi.**
   - Dò cả rổ bằng EPS công bố (kho facts, isa23) so với LN cổ đông/cp. Áp `quy_ktpl` (EPS = LN × (1 − quỹ) / cp) cho các mã lệch ổn định nhiều quý/năm.
   - **VNM** 10% (BCTC Q3 KPMG): 63,3 → 57,0 nghìn.
   - **PLX** 30% (BCTN 2025: LN mẹ 2.675 tỷ, EPS 1.472 đ): 33,2 → 23,3 nghìn — chuyển TIÊU CỰC.
   - **DCM** 12%: 33,7 → 29,6. **DPM** 10%: 19,6 → 17,7. **VHC** 6,5%: 60,3 → 56,4. **SZC** 8% (định giá P/B, gần như không đổi).
   - Chưa áp: mã thiếu EPS trong kho (CTG, MBB, TCB, SSI, DGC, BMP, PHR…), mã lệch không ổn định (NLG, HHP, BCM ~4%). Ngân hàng định giá P/B nên ảnh hưởng nhỏ.
2. **Ngân hàng chạm sàn P/B 0,4** (EIB, SSB, NVB, EVF) → chuyển **không định giá** (ROE 4 quý 0,7–9,7% dưới chi phí vốn); định giá lại khi ROE ổn định > 10%.
3. **CTG vào port V4:** phiếu chấm 55 → 60 và hồ sơ Tầm soát CONFIRMED đã ghi vào port-data (`port/state/v4/cham/CTG.json`, `tam_soat/CTG.json`), review 15/2/2027. Mô phỏng phễu với state mới: CTG qua Top 20 → Pitch 8 → Tầm soát 5 → READY 8%; lượt chạy port kế tiếp sẽ vào sổ giả lập V4. VNM phiếu chấm định giá 15 → 9 (còn 50 điểm, dừng ở Top 20).

Còn mở (không thuộc 3 ý đã duyệt): MWG lợi nhuận chưa phân phối +11.400 tỷ Q3 phần lớn là chênh lệch vốn khi ĐMX phát hành (~8.368 tỷ), không phải lãi; COE ngân hàng 15,5% nhạy với ACB, BID, HDB, MSB, OCB, VCB, VIB.

## Trang khách hàng

Bản chi tiết (luận điểm cũ + Tầm soát `.md`) **ở lại trong code**.
Lúc build, `phan_tich.py` gọi `mo_hinh/tam_soat_gon.ban_kh()` để trang KH nhận bản brief 6 câu hỏi, lời dễ hiểu:
1. Số liệu có đáng tin không?
2. Công ty kiếm tiền thế nào?
3. Điều gì có thể đẩy giá lên, khi nào?
4. Giá đang đắt hay rẻ?
5. Nếu mọi chuyện xấu đi?
6. Tóm lại.

Cách viết bản brief:
- 150 mã có bản máy viết từ số BCTC và bảng dự phóng (không bịa số).
- Mã đã kiểm số gốc có phần viết tay trong `mo_hinh/tam_soat/ts_giai_ngan.py`: hiện là CTG, MWG, VNM.

Không có lệnh thật nào được đặt.
Ghi Tầm soát vào port-data (`port/state/v4/tam_soat/CTG.json`) và vào lệnh cần anh Sơn duyệt.
