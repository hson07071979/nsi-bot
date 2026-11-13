# Prompt tiếp nối (dán vào phiên sau)

CLAUDE — RESUME NSI PORT INTELLIGENCE V3 (sau phiên 3, 12/11/2026)

Repo `hson07071979/nsi-bot`, nhánh `claude/port-v3-r52` (main đã có phiên 1–2). Đọc trước, theo thứ tự:
`NSI_PORT_INTELLIGENCE_V3/handoff/HANDOFF_2026-11-14_phien4.md`, `handoff/RESUME_STATE.json`, `AUDIT_PORT.md` (nhất là §7),
`LEARNING_EVALUATION.md` (§7–8, nhất là §7.1 kết quả R52), `AUDIT_HO_SO.md` (§10), `CHANGELOG.md`, `tests/RESULTS.md`.
Xác minh bằng cách chạy lại (không tin tóm tắt):
`PORT_KHONG_CHUONG=1 python -m pytest -q tests/test_port.py tests/test_port_moi.py tests/test_loc_quy.py tests/test_pool.py tests/test_tu_hoc.py tests/test_danh_sach.py tests/test_vimo.py tests/test_ho_so.py tests/test_port_intel_v3.py tests/test_r52_intel_wf.py` → phải ra 110 passed.

Sứ mệnh không đổi: (1) Lọc Port + vòng học + /port; (2) Hồ sơ DN + /port/ho-so; (3) tầm soát chuyên sâu CHỈ mã WATCHLIST/READY
sau khi (1)(2) đạt QA. WATCHLIST ≤ 10, READY ⊆ WL, 0 READY hợp lệ. Không Screening 100, không audit Cloudflare, không Wyckoff C/D/E.
Không tự đổi luật giao dịch / trọng số / PROD. Luôn kiểm lookahead, leakage, idempotency, nguồn/bằng chứng, cổng + rollback.

Đi thẳng vào `RESUME_STATE.json.exact_next_step`. Nếu tôi đính kèm `r52_intel_wf.json` hoặc PDF BCTC Q3/26 thì dùng ngay.
Không nói đã deploy/merge khi chưa làm. Gần hết ngữ cảnh thì viết handoff mới + cập nhật RESUME_STATE.
