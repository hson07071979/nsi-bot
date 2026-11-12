# Đánh giá vòng học (Learning Evaluation) — số thật, 12/11/2026

Nguồn: state trên `port-data@5e296a8` (do CI ghi) + chạy lại offline `port/learning_curve.py`. Không có số minh họa.

## 1. Vòng học đang có — cái gì chạy thật

| Thành phần | Chạy thật? | Ghi chú |
|---|---|---|
| Sổ nhận định hằng ngày (`state/so_nhan_dinh/`) | Có, từ 21/10; 2.815 dòng; ~179 mã/ngày | Chấm 5/20/60 phiên. Đã chấm 5p: 1.904 dòng; 20p/60p: 0 (chưa đủ phiên) |
| Học ridge đi tiến theo năm (`nhan_dinh.hoc`) | Có, mỗi lượt CI (~60k mẫu) | Qua bài thi 06/11 → TỰ ĐỔI v1 → ridge (t 2,71; thắng 6/6 năm; IC 20p +0,059 vs −0,024) |
| Tự đổi + cooldown + lịch sử (`tu_hoc.py`) | Có | 1 lần đổi; rollback = xóa `state/trong_so_tu_hoc.json` |
| Thang pool học tuần (`pool_hoc.py`) | Có | Chưa bao giờ qua bài thi: IC mới −0,073 vs cũ −0,040, hơn 1/5 năm, t −3,73 → giữ thang. Gate hoạt động đúng |
| Lọc quý chạy lùi (`loc_quy_lui.json`) | Có | 3.898 mẫu, 165 mã, 2019→nay |
| Sổ dự đoán 4 nguồn (`so_du_doan.json`) | Có, 117 dòng từ 14/10 | 20p đã chấm: port 11, bot 6, tin 5, daily 8 |
| Sổ pool bóng / lọc quý bóng | Có ghi dòng | Chưa đủ 20 phiên để chấm (bắt đầu 22–23/10) |
| Learning curve trên UI | **Chưa có trước V3** | V3: `learning_curve.py` + Mission Control |

## 2. Kết quả ngoài mẫu (forward/live)

Nhận định hằng ngày, kỳ hạn 5 phiên, bộ v1 viết tay (21/10 → 04/11, 11 ngày đủ nhãn):

| Ngày | IC | Mã | Top 30% hơn VNI sau phí |
|---|---|---|---|
| 21/10 | +0,056 | 112 | −2,63% |
| 22/10 | −0,091 | 179 | −2,91% |
| 23/10 | −0,228 | 179 | −3,82% |
| 26/10 | −0,306 | 180 | −4,49% |
| 27/10 | −0,164 | 180 | −1,60% |
| 28/10 | −0,240 | 179 | −0,76% |
| 29/10 | −0,208 | 179 | −0,82% |
| 30/10 | −0,151 | 179 | −0,03% |
| 02/11 | −0,033 | 179 | +1,70% |
| 03/11 | −0,147 | 179 | −1,10% |
| 04/11 | −0,016 | 180 | −1,04% |

IC TB −0,139 (KTC95 −0,203 … −0,075), top 30% sau phí TB −1,59%/5 phiên. **Lưu ý**: nhãn 5 phiên của các ngày liền nhau
chồng nhau → KTC và t bị phóng đại; 11 ngày trong một nhịp thị trường là một chế độ duy nhất. Kết luận đủ an toàn: bộ v1
không xếp hạng đúng trong giai đoạn này. Bộ ridge (champion từ 06/11) chưa có ngày nào đủ 5 phiên để chấm → **CHƯA ĐỦ MẪU**.

Sổ dự đoán 4 nguồn, 20 phiên (KTC95 Wilson): port 5/11 (21–72%), bot 4/6 (30–90%), tin 2/5 (12–77%), daily 5/8 (31–86%).
Alpha TB (theo chiều) đều âm, |t| < 2. Không nguồn nào đủ 30 mẫu → không kết luận ai đáng tin hơn.

## 3. Chạy lùi đi tiến (backtest — tách riêng, có thiên lệch sống sót)

- Thang pool đang dùng, IC 60p trên năm chưa thấy: 2022 −0,119 · 2023 +0,080 · 2024 −0,068 · 2025 +0,023 · 2026 −0,115.
  Toàn kỳ: 20p −0,013, 60p −0,040, 120p +0,004. → Thang pool **không có khả năng xếp hạng**; P0-M1.
- Lọc quý TOP110: top 10 − cả rổ: 60p −7,4 (t −6,1), 120p −9,5 (t −5,4), 250p −6,7 (t −1,7). IC "rẻ so với chính nó": −0,27/−0,19/−0,09.
- Nhận định (ridge vs v1, 20p): ridge thắng 6/6 năm chưa thấy, IC +0,059 — đây là đánh giá **thủ tục** đi tiến; bộ áp dụng
  được luyện lại trên toàn mẫu.

## 4. Kiểm tra leakage / overfitting / sống sót / ổn định

| Kiểm tra | Kết quả |
|---|---|
| Lookahead BCTC | Đạt — dùng `avail` (ngày công bố, luồng cơ bản: phiên sau ngày công bố) |
| Nhãn chồng sang năm thử | Đạt — bỏ mẫu cách mốc năm < n × 1,5 ngày |
| Sổ live chấm sớm | Đạt — chỉ chấm khi đủ n phiên đã chụp (`test_cham_so_khong_nhin_truoc`) |
| Sống sót | **Không đạt** — vũ trụ = mã thanh khoản hiện tại (P1-L4) |
| Champion so in-sample | **Không đạt** — thiên giữ champion (P1-L3) |
| Ổn định khi đổi dữ liệu | Chưa đo — cần chạy lại với vũ trụ point-in-time |
| Phí giao dịch | Sổ cũ không trừ; sổ intel V3 trừ 0,40% khứ hồi |

## 5. Sổ mô hình (champion/challenger/rollback)

| Mô hình | Vai trò | Từ | Bằng chứng | Live sau đổi |
|---|---|---|---|---|
| v1 viết tay 22/10 | champion cũ | 22/10 | — | IC 5p −0,139 (11 ngày) |
| ridge 2026-11-07, 59.352 mẫu, 20p | champion | 06/11 | walk-forward 6/6 năm, t 2,71 | CHƯA ĐỦ MẪU |
| thang pool 24/10 | champion pool | 24/10 | IC OOS âm | — |
| thang pool học 09/11 | challenger (bị loại) | — | IC OOS −0,073 | — |
| intel-v0.1 | lớp nghiên cứu mới | 12/11 (nhánh) | **EXPERIMENTAL**, chưa có mẫu | sổ `so_intel.json` bắt đầu ghi khi merge |

Gate (không đổi): thắng ≥ 2/3 năm chưa thấy + IC TB cao hơn và dương + t ≥ 2; cách lần đổi trước ≥ 28 ngày; chỉ trọng số
nghiên cứu, không luật giao dịch. Rollback: xóa file state tương ứng trên port-data hoặc ghi lại bộ `cu` trong lịch sử.

## 6. Việc tiếp (chưa làm)
1. Chấm champion ridge chỉ trên dữ liệu sau `ngay_ap` (P1-L3) — sửa `nhan_dinh.hoc` nhận `ts['ngay_ap']`.
2. Vũ trụ point-in-time cho chạy lùi (P1-L4).
3. Walk-forward cho `intel.chat_luong` dùng đúng thủ tục `pool_hoc` (năm chưa thấy, 60/120/250 phiên) — cần `port_gia.npz` +
   `funda_raw2.json` trên CI; nếu IC ≤ 0 thì bỏ thành phần đó, ghi kết quả vào đây. Trước đó chất lượng chỉ là mô tả.
4. Đề xuất luật hạ cấp: champion có IC OOS < 0 hai kỳ đánh giá liền → chỉ dùng làm lọc, không xếp hạng (cần anh Sơn duyệt).

---

## 7. R52 — kiểm định ngoài mẫu điểm chất lượng `intel.chat_luong` (phiên 2, 12/11/2026)

**Trạng thái: mã + test xong; KẾT QUẢ THẬT CHƯA CÓ** (phiên cloud không có giá dài/BCTC từng dòng). Cho tới khi có kết quả,
`chat_luong` vẫn là EXPERIMENTAL và việc nó chiếm 60% điểm ưu tiên Watchlist là giả định chưa kiểm.

Thiết kế (`research/r52_intel_wf.py`):

| Hạng mục | Cách làm |
|---|---|
| BCTC | chỉ quý có `avail` ≤ ngày mẫu (luồng cơ bản); chuỗi cắt tại chỗ hổng, không nội suy; cần ≥ 8 quý liền nhau |
| Vũ trụ | top 110 theo GTGD trung bình 60 phiên TRƯỚC ngày mẫu (không dùng danh sách thanh khoản hôm nay) |
| Mẫu | 5 phiên một ngày mẫu, từ 2020 |
| Nhãn | giá điều chỉnh, (mã/VNI) sau 60/120/250 phiên, trừ phí khứ hồi 0,40%; chưa đủ phiên → bỏ |
| Thước đo | IC hạng theo ngày (≥ 20 mã); top 10 − cả rổ; theo năm; theo nhóm ngành; theo từng thành phần điểm; theo nhãn tăng trưởng |
| t-thống kê | chỉ trên các ngày cách nhau ≥ n phiên (nhãn không chồng) |
| Cổng (không nới) | kỳ chính 120p: IC dương ≥ 2/3 số năm · IC TB > 0 · t ≥ 2. < 3 năm hoặc không tính được t → CHƯA ĐỦ MẪU |
| Trượt thì | `chat_luong` chỉ còn là mô tả; đề xuất đổi `uu_tien` sang chỉ dùng pitch 70/30 + issue (cần anh Sơn duyệt) |

Giới hạn đã ghi trong kết quả: cờ lãi bất thường (`tim`) và cổng CFO/ICR (`block`) của bot không dựng lại theo ngày được →
để trung tính; mã hủy niêm yết chỉ có nếu nguồn giá còn giữ; công thức viết sau khi đã biết lịch sử nên đây là kiểm định công
thức cố định theo năm, không thay được sổ live `so_intel.json`.

Test (`tests/test_r52_intel_wf.py`, 7): đổi số các quý chưa công bố → điểm không đổi; vũ trụ chỉ thấy GTGD trước ngày mẫu;
nhãn trừ đúng phí và không đoán khi thiếu phiên; cổng QUA với tín hiệu cài sẵn; cổng không cho qua nhiễu thuần (≤ 1/5 hạt
giống); thiếu mẫu → không qua.

## 8. Sổ intel: chấm bằng giá điều chỉnh (P1-L7)
Trước: chấm bằng ảnh chụp giá thô `state/gia.json` → sai qua ngày chia quyền và khi thiếu ảnh. Nay: có `port_gia.npz` thì chấm
bằng tỷ số giá điều chỉnh trên lịch giao dịch thật; không có thì giữ cách cũ và gắn `nguon_cham = ảnh chụp giá thô … độ tin
cậy thấp`; learning curve đếm riêng số mẫu chấm bằng giá thô (`cham_bang_gia_tho`) và ghi ĐỦ MẪU chỉ khi ≥ 30. Ba sổ cũ
(`so_du_doan`, `so_bat_dong`, mốc giá luận điểm) vẫn dùng ảnh chụp giá thô — các tỷ lệ đúng/sai 20 phiên ở §2 vì vậy có thể
lệch nếu trong kỳ có mã chia quyền; chưa sửa vì sửa là đổi lịch sử chấm (cần anh Sơn quyết).
