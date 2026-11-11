# CHANGELOG — NSI Port Intelligence V3

## 2026-11-12 (nhánh `claude/determined-dijkstra-eyo426`, chưa merge)

### Thay đổi mã
- `.github/workflows/port.yml`: job chỉ chạy theo `workflow_run` khi daily `success` (P0-O1). Lịch/push/tay không đổi.
- `.github/workflows/tests.yml`: thêm `tests/test_port_intel_v3.py` vào bước test port.
- `port/nhan_dinh.py` `ly_do`: ngưỡng tương đối 10% đóng góp lớn nhất thay vì 0,03 tuyệt đối (P1-L1). Chỉ đổi phần giải thích,
  không đổi điểm/chiều/trọng số.
- `port/build.py`: gọi V3 trong try/except; `chay_qa_ho_so`; `du_lieu_mission`; đẩy thêm 3 khóa KV mới.
- MỚI `port/intel.py`, `port/learning_curve.py`, `port/trang_mission.html`, `port/trang_hanh_trinh.html`, `tests/test_port_intel_v3.py` (17 test).
- MỚI `NSI_PORT_INTELLIGENCE_V3/` (tài liệu, tools/audit_ho_so.py, tools/ho_so_v2.py, data, ui, tests, handoff).

### Quyết định GIỮ NGUYÊN (cần anh Sơn duyệt mới đổi)
- Luật giải ngân `danh_sach.py`, `giai_ngan.py`, `sim.py` (kể cả mâu thuẫn P0-R1).
- Thang pool (dù IC ngoài mẫu âm — P0-M1/M2), thành phần `ln_hoi` (P1-T3).
- Trọng số nhận định ridge (champion từ 06/11) — chưa đủ ngày live để đánh giá.
- Trang `/port`, `/port/ho-so`, `/port/tam-soat` cũ; Worker; dữ liệu port-data (không ghi gì).

### Kiểm thử
92/92 test port (pytest) + `test_trang_port.mjs` đạt; Playwright desktop 1366 & mobile 390: 0 lỗi console, không tràn ngang,
tìm/lọc/sắp xếp/so sánh/drawer/đổi kỳ/đổi tầng/persist đạt. Xem `tests/RESULTS.md`.
