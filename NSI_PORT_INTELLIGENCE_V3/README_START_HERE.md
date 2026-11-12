# NSI Port Intelligence V3 — bắt đầu ở đây

Nhánh: `hson07071979/nsi-bot` @ `claude/determined-dijkstra-eyo426` (chưa merge, chưa deploy). PROD không đổi.

## Hiện trạng (12/11/2026)
- **Audit Lọc Port** xong 10 lăng kính, 21 issue (6 P0, 11 P1, 4 P2) → `AUDIT_PORT.md`. Số thật quan trọng nhất:
  thang pool đang dùng có IC ngoài mẫu âm; lọc quý top 10 thua cả rổ −7,4 điểm %/60 phiên; nhận định v1 live IC −0,14;
  luật giải ngân có 3 phiên bản mâu thuẫn (giai_ngan R40 vs sim/danh_sach vs README).
- **Đã sửa**: workflow chạy cả khi daily thất bại (P0-O1); lý do nhận định rỗng sau khi tự đổi trọng số (P1-L1).
- **Lớp mới chỉ đọc** `port/intel.py`: Universe 110 → Candidate 62 → Watchlist 10 → **Ready 0** (dữ liệu 11/11, offline).
- **Learning curve thật** `port/learning_curve.py` + **2 trang mới** `/port/mission`, `/port/hanh-trinh` (trang cũ giữ nguyên).
- **Hồ sơ DN**: 111 hồ sơ, 110 NEEDS_REWRITE, 1 QA_PASS (rubric v1) → `AUDIT_HO_SO.md`; bản nháp v2 có cấu trúc số/kỳ/nguồn
  cho 10 mã Watchlist (`data/ho_so_v2/`), tất cả NEEDS_EVIDENCE.
- **Tầm soát chuyên sâu (bước 3): NOT_DONE** — chưa đủ điều kiện (Port + Hồ sơ chưa qua nghiệm thu: hồ sơ 0 QA_PASS trong WL).
- **LIVE_UI_NOT_VERIFIED**: phiên cloud không có Claude in Chrome/đăng nhập quản trị; UI kiểm bằng Playwright cục bộ.

## Quyền & giới hạn đã gặp
- GitHub: đọc/ghi nhánh tính năng nsi-bot; đọc nguyensoninvest, nsi-tin. Không ghi port-data (để không kích hoạt workflow live).
- Không tải được artifact `port-bundle` (proxy chặn blob storage) và cache Actions (`bctc-`, `port-gia-`) → chạy lại offline
  bằng dữ liệu trang; số chạy lùi đọc từ state CI.

## Chạy
```bash
# build offline trên bản sao (KHÔNG chạy trong repo thật có port-data thật nếu không muốn ghi state):
SITE_HTML=../nguyensoninvest/index.html TIN_DIR=../nsi-tin PORT_KHONG_CHUONG=1 PORT_NO_FA=1 python port/build.py
# test
PORT_KHONG_CHUONG=1 python -m pytest -q tests/test_port_intel_v3.py tests/test_port.py tests/test_danh_sach.py ...
# xem trước UI
NSI_PORT_INTELLIGENCE_V3/ui/preview.sh   # rồi mở URL in trong file
# QA hồ sơ
python3 -I NSI_PORT_INTELLIGENCE_V3/tools/audit_ho_so.py <port-data root> out.json
```

## Bản đồ file
| File | Nội dung | Trạng thái |
|---|---|---|
| AUDIT_PORT.md | audit + issue ledger P0/P1/P2, baseline, bằng chứng không đụng PROD, rollback | DONE |
| PORT_ARCHITECTURE_AND_DATA_FLOW.md | luồng dữ liệu, khóa KV, file state | DONE |
| PORT_SCREENING_CONTRACT.md | tầng, cổng, ngưỡng, chất lượng theo ngành | DONE |
| LEARNING_EVALUATION.md | số OOS thật, leakage/sống sót, sổ mô hình | DONE (chất lượng intel chưa walk-forward: NOT_DONE) |
| QUARTERLY_THESIS_REVIEW.md | trạng thái luận điểm, lịch sử, trigger sự kiện | PARTIAL (đọc thuyết minh gốc NOT_DONE) |
| AUDIT_HO_SO.md | rubric, số đếm, cụm chép–dán, schema v2, HS-01..13 | DONE (viết lại thật NOT_DONE) |
| ui/ | ảnh desktop/mobile + preview.sh (mã nguồn trang ở `port/trang_mission.html`, `port/trang_hanh_trinh.html`) | DONE |
| data/ | gói dữ liệu offline cho preview, kết quả QA hồ sơ, hồ sơ v2 nháp | DONE |
| tests/ | RESULTS.md + script browser; unit test ở `tests/test_port_intel_v3.py` | DONE |
| CHANGELOG.md | thay đổi + quyết định giữ nguyên | DONE |
| handoff/ | RESUME_STATE.json, HANDOFF_2026-11-12_1120.md, PROMPT_FOR_NEXT_SESSION.md | DONE |
