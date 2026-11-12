# HANDOFF — NSI Port Intelligence V3, phiên 3 (12/11/2026 chiều)

**Model**: Claude Opus 5.5 (`claude-opus-5-5`) — runtime cấp ở phiên này; Fable 5.2 không còn được gán.
**Trạng thái repo**: PR #46 (phiên 1 + 2) **đã merge vào main** (@04b6216, cây trùng 00eb282). Việc phiên 3 nằm ở nhánh
`claude/port-v3-r52` (từ main) — **chưa PR, chưa merge**.

## Kết quả R52 — TRƯỢT cổng (LEARNING_EVALUATION §7.1)
120 phiên: IC 0,051, 6/7 năm dương, t 0,84 (cần ≥ 2). Phần tăng trưởng không có tín hiệu (hơi âm). Top 10 thua cả rổ 2025–2026.
`tien_hoac_sach` mạnh nhất (t 2,19) nhưng (a) chưa qua ngưỡng đa kiểm định, (b) lẫn hiệu ứng tài chính vs phi tài chính.

## Đã làm phiên 3 (file + test)
| Việc | File | Test |
|---|---|---|
| R52b tách phi tài chính, ngưỡng nhóm 8 | `research/r52_intel_wf.py` | `test_r52b_tach_phi_tai_chinh_bat_nhieu_cau_truc` |
| Gắn kết luận R52 + 3 phương án xếp hạng chỉ để so | `port/intel.py` | `test_r52_phuong_an_chi_de_so_sanh` |
| Lưu kết quả gốc | `evidence/r52_intel_wf.json` | — |
105/105 pytest. WATCHLIST thật không đổi (CTG, HPG, MBB, VNM, VCB, MWG, HHV, FPT, IDC, BID), READY 0.

## Quyết định cần anh Sơn (mới)
- Công thức ưu tiên sau R52: A giữ (ghi rõ chỉ mô tả) / B bỏ chất lượng (BID ra, VRE vào) / C rút gọn (chờ R52b).
  Tác động thật nhỏ: 9/10 ô là luận điểm giữ chỗ.
Các quyết định cũ vẫn treo: xem HANDOFF phiên 2 §6.

## EXACT NEXT STEP
Xem `RESUME_STATE.json.exact_next_step`.
