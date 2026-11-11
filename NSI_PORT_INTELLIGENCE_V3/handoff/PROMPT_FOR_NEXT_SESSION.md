# Prompt tiếp nối (dán vào phiên mới; dùng Fable 5.2 nếu khả dụng, nếu không thì model được cấp và nói rõ)

Tiếp nối NSI Port Intelligence V3. Repo `hson07071979/nsi-bot`, nhánh `claude/determined-dijkstra-eyo426`.
Đọc trước, theo thứ tự: `NSI_PORT_INTELLIGENCE_V3/handoff/HANDOFF_2026-11-12_1120.md`, `handoff/RESUME_STATE.json`,
`AUDIT_PORT.md`, `LEARNING_EVALUATION.md`, `AUDIT_HO_SO.md`, `CHANGELOG.md`, `tests/RESULTS.md`. Xác minh bằng
`git log`, chạy `PORT_KHONG_CHUONG=1 python -m pytest -q tests/test_port_intel_v3.py tests/test_danh_sach.py tests/test_pool.py`
trước khi tin bất kỳ tóm tắt nào. Không làm lại từ đầu.

Giữ nguyên ràng buộc: không đổi PROD/luật giải ngân/trọng số khi chưa có anh Sơn duyệt; không ghi port-data nếu chưa được
phép (push vào port/ho_so/** hoặc port/luan_diem/** kích hoạt workflow live); WATCHLIST ≤ 10, READY ⊆ WATCHLIST, 0 READY hợp lệ,
P0 → NOT_READY; không Screening 100, không audit Cloudflare, không Wyckoff C/D/E; không bịa số, không gắn VERIFIED khi chưa đọc
BCTC gốc có số trang.

Làm theo `RESUME_STATE.json.exact_next_step`:
1. Nếu anh Sơn đã merge/cho chạy workflow trên nhánh: lấy bundle CI thật, mở `/port/mission` và `/port/hanh-trinh` (Claude in
   Chrome nếu có), ghi kết quả live, cập nhật Watchlist/READY thật.
2. Walk-forward cho `intel.chat_luong` (research/r51_chat_luong.py, theo mẫu `pool_hoc.py`): năm chưa thấy, 60/120/250 phiên,
   trừ phí, ghi `evidence/r51_*.json`; IC ≤ 0 thì bỏ thành phần đó. Cập nhật LEARNING_EVALUATION.md.
3. Đọc BCTC hợp nhất Q3/26 + thuyết minh của VCB, MWG, CTG; nâng số trong `data/ho_so_v2/` lên VERIFIED kèm số trang; chạy
   lại `tools/audit_ho_so.py`.
4. Cập nhật handoff khi gần hết context.
