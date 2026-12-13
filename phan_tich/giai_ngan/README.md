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

## Lỗi kiểm toán phát hiện trong rổ 150 (cần anh Sơn quyết)

1. **VNM — quỹ khen thưởng phúc lợi:** đã sửa trong `mo_hinh/vnm.py`; báo cáo dựng lại.
   - Các doanh nghiệp khác có trích quỹ lớn (thường là DN nhà nước: GAS, PLX, BSR, DGC…) cũng cần kiểm cùng lỗi này.
   - Chưa sửa hàng loạt vì phải đọc tỷ lệ trích của từng mã.
2. **MWG — lợi nhuận chưa phân phối +11.400 tỷ trong Q3** chủ yếu là chênh lệch ghi thẳng vào vốn khi ĐMX phát hành (~8.368 tỷ), không phải lãi kinh doanh, không chia cổ tức được. Mô hình không dùng khoản này — chỉ ghi để không ai đọc nhầm ROE.
3. **Ngân hàng chạm sàn P/B 0,4** (EIB, SSB, NVB, EVF) cho giá trị cơ sở −60%: đây là do sàn mô hình, không phải nhận định. Nên đổi sang "không định giá" hoặc dùng ROE chuẩn hóa.
4. **CTG bản cũ:**
   - "Nợ xấu +2,8%" là so với quý trước; so với đầu năm là +17,6%.
   - Nợ nhóm 3–4 tăng khoảng 5 lần.
   - Đã ghi trong `CTG.md` và bản brief.
5. **COE ngân hàng 15,5%** (anh Sơn hạ từ 17% ngày 11/12): CTG ở COE 17% vẫn ~41,5 nghìn (+40%). Các ngân hàng có P/B cơ sở dưới p10 lịch sử (ACB, BID, HDB, MSB, OCB, VCB, VIB) nhạy hơn.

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
