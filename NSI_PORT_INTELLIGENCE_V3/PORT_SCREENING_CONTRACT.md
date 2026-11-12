# Hợp đồng sàng lọc Port V3 (Universe → Candidate → Watchlist → Ready)

Mã: `port/intel.py` (`MO_HINH = intel-v0.1 (12/11/2026, EXPERIMENTAL)`). Lớp này chỉ đọc; luật giải ngân hiện hành giữ nguyên.

## Các tầng

| Tầng | Định nghĩa (đúng như mã) | Ghi chú |
|---|---|---|
| Universe | `DATA.lookup[*].inuni == true` (vũ trụ bot, ~110 mã) | Số tra cứu tổng (~1.058) chỉ để tham chiếu |
| Candidate | Mọi luận điểm có `trang_thai ∉ {loai, dong}` | Mã qua lọc pool nhưng chưa có luận điểm → danh sách "cần viết luận điểm" (không vào Watchlist) |
| Watchlist | ≤ 10 mã. Luận điểm `trong_port`/`nghien_cuu` giữ chỗ trước, phần còn lại theo `uu_tien` giảm dần, hòa thì theo mã | `uu_tien = 0,6 × chất lượng + 0,4 × điểm pitch 70/30 − 10 × số P0` |
| Ready | ⊆ Watchlist **và** nằm trong GIẢI NGÂN của `danh_sach.py` với `duoc_mua` **và** không P0 **và** dữ liệu OK **và** luận điểm không WEAKENED/INVALIDATED **và** bằng chứng A/B | 0 Ready là hợp lệ. Ready chặt hơn luật cũ, không bao giờ lỏng hơn |

Bất biến (assert trong `kiem_bat_bien`, test trong `tests/test_port_intel_v3.py`): WATCHLIST ≤ 10; READY ⊆ WATCHLIST;
P0 → không READY; dữ liệu lỗi → 0 READY.

## Dữ liệu OK (`kiem_du_lieu`)
- có BCTC từng dòng (`funda_raw2.json`, luồng cơ bản) và giá dài (`port_gia.npz`);
- asof PROD cách ngày chạy ≤ 4 ngày lịch.

## Chất lượng doanh nghiệp theo nhóm ngành (EXPERIMENTAL — chưa kiểm ngoài mẫu)

Tăng trưởng 40 · Chất lượng lợi nhuận 40 · An toàn 20. Không có thành phần "rẻ so với chính nó" (IC âm trong chạy lùi).

| Thành phần | Sản xuất/dịch vụ | Ngân hàng | Chứng khoán / Bảo hiểm | Bất động sản |
|---|---|---|---|---|
| LN 4 quý so 4 quý trước (20) | ≥25%:20 ≥15:15 ≥5:10 ≥0:4; phục hồi từ lỗ: 8 | như trái | như trái | như trái |
| Đều đặn (10) | số quý tăng cùng kỳ /4 | như trái | như trái | cố định 5 (lợi nhuận theo bàn giao) |
| Doanh thu 4 quý (10) | ≥15:10 ≥5:7 ≥0:3 | TOI | doanh thu HĐ | như trái |
| ROE (20) | ≥15:20 ≥12:14 ≥8:7 | ≥18:20 ≥14:14 ≥10:7 | ≥15… | ≥15… |
| Xu hướng ROE (5) | ≥0:5 ≥−2:2 | như trái | như trái | như trái |
| Tiền/lãi (15) | tiền KD 12T / LN 4Q ≥1:15 ≥0,7:10 ≥0,3:5; lãi bất thường −8 | không có lãi bất thường:15 | như NH | như SX |
| An toàn (20) | cổng CFO/ICR của bot chặn: 0; tiền KD > 0: 20; còn lại 8 | không bị chặn: 20 | như NH | như SX |

Chỉ tiêu bắt buộc của ngành mà dữ liệu hiện không có được liệt kê rõ là **SOURCE_PENDING** (`CHI_TIEU_NGANH`):
ngân hàng NIM, CASA, COF, nợ xấu nhóm 2–5, LLR, CAR, trái phiếu DN; chứng khoán margin/VCSH, FVTPL thực hiện vs đánh giá lại,
chi phí vốn; BĐS presales, người mua trả trước, tồn kho theo dự án, pháp lý, lịch đáo hạn trái phiếu; sản xuất biên gộp
theo mảng, capex/công suất, FCF, nợ ròng/EBITDA, vốn lưu động.

## Phân loại tăng trưởng (`loai_tang_truong`)
LÃI BẤT THƯỜNG (cờ `tim` của bot trong 4 quý) → PHỤC HỒI CHU KỲ (4 quý trước ≤ 0, nay > 0) → SUY GIẢM (< 0%) →
TĂNG TRƯỞNG THỰC (≥ 10%, doanh thu tăng, tiền KD/LN ≥ 0,5 với phi tài chính, ≥ 3/4 quý tăng) → còn lại TĂNG CHƯA CHẮC (kèm lý do).

## Issue theo mã (`issues_ma`)
P0: DATA, THESIS_INVALIDATED (giá ≤ `vo_hieu_gia` hoặc ≥ 2 mốc SAI), QUARTER_REVIEW (`quy_tu_dong = can_review`).
P1: THESIS_WEAKENED, STALE_THESIS, AUTO_EXTENDED (máy tự gia hạn, luận điểm còn ghi quý cũ — phiên 2), MACHINE_DISSENT, NO_PROFILE, PROFILE_QA (≠ QA_PASS), NO_INVALIDATION, NO_FUNDA_CHECKPOINT.
P2: FUNDA_GAP.

## Mức bằng chứng
A = dữ liệu OK + hồ sơ QA_PASS + có mốc ĐÚNG + không P0/P1 · B = dữ liệu OK, luận điểm đủ khung, không P0/P1 ·
C = thiếu một phần · D = có P0 hoặc dữ liệu lỗi.

## Ngưỡng hiện hành của luật cũ (không đổi, chỉ ghi lại)
`danh_sach.py`: TOI_DA_MA 10, NEN_CAN_BANG 12%, ngành cách đỉnh ≥ 10%, lệch ngành ≤ 15 điểm %, điểm 70/30 ≥ 60.
`sim.py LUAT`: đợt 40/30/30 (hoảng loạn 60/40 khi VNI ≤ −20%), trần mã 15%, ngành 30%, tổng 90%, cắt −15%, cờ −10%,
tỷ trọng 12/8/4%. `giai_ngan.py`: 8 mã × 12,5%, mở mới khi VNI ≤ −10%, ≤ 2 mã/20 phiên, ngừng mua −7%, bán −15%.
→ mâu thuẫn ghi ở AUDIT_PORT P0-R1, chờ anh Sơn chốt.
