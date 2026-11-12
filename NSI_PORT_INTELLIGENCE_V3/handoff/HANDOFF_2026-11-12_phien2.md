# HANDOFF — NSI Port Intelligence V3, phiên 2 (12/11/2026)

**Model phiên này**: Claude Fable 5.2 (`claude-fable-5-2`). **Nhánh**: `hson07071979/nsi-bot` @ `claude/determined-dijkstra-eyo426`
(gốc main `211fbd9`; phiên 1 kết thúc ở `9874b49`; commit phiên 2: xem `git log`). **Chưa merge, chưa PR, chưa deploy KV.**
Bản này THAY cho `HANDOFF_2026-11-12_1120.md` (giữ file cũ để đối chiếu).

## 1. Đã kiểm chứng phiên 1 (chạy lại, không tin tóm tắt) — AUDIT_PORT §7.1
Khớp: 92/92 test · phễu 110 → 62 → WL 10 → READY 0 (đúng từng mã) · idempotent · không file PROD đổi · Playwright 2 trang 0 lỗi.
Sai/đã cũ trong bàn giao phiên 1:
- "Chạy workflow trên nhánh bằng workflow_dispatch" KHÔNG chạy mã nhánh: `port.yml` checkout ghi cứng `ref: main`.
- "mekongasean.vn bị chặn": phiên này đọc được toàn văn bằng WebFetch.

## 2. Việc làm thật ở phiên 2 (có file + test)
| Việc | File | Test |
|---|---|---|
| Sổ intel chấm bằng giá điều chỉnh, lịch thật (P1-L7) | `port/intel.py` `cham_so`, `port/build.py` | `test_cham_so_qua_ngay_chia_quyen_dung_gia_dieu_chinh`, `test_cham_so_gia_dieu_chinh_khong_nhin_truoc` |
| Sửa `ic_cu`, dòng lịch sử thiếu `ngay_ap` (P2-L8/L9) | `port/learning_curve.py` | `test_learning_curve_ic_cu_va_lich_su_thieu_ngay` |
| Máy tự gia hạn không thay người review (P1-T4) | `port/intel.py` issue `AUTO_EXTENDED` | `test_tu_gia_han_khong_thay_nguoi_review` |
| Kiểm định ngoài mẫu `chat_luong` (next step 2) | `research/r52_intel_wf.py` | `tests/test_r52_intel_wf.py` (7) — **chưa chạy trên dữ liệu thật** |
| Đối chiếu số Q3/26 VCB, CTG, MWG (next step 3) | `tools/doi_chieu_bao_chi.py`, `data/ho_so_v2/{VCB,CTG,MWG}.json` | idempotent + kiểm số học; **0 VERIFIED** |
| Tài liệu | AUDIT_PORT §7, LEARNING_EVALUATION §7–8, AUDIT_HO_SO §10, CHANGELOG, tests/RESULTS | — |

Test: **103/103** pytest (bộ port + V3 21 + R52 7), `test_trang_port.mjs` đạt, Playwright desktop/mobile 0 lỗi.

## 3. PROD trước–sau
Không đổi: `prod_config_hash 956f040a9426`, asof 11/11. Diff so với main chỉ ở `port/`, `research/r52_intel_wf.py`,
`tests/test_port_intel_v3.py`, `tests/test_r52_intel_wf.py`, `NSI_PORT_INTELLIGENCE_V3/`, `port.yml` (+điều kiện success),
`tests.yml` (+2 file test), `research.yml` (+1 đường artifact). Không ghi port-data / nguyensoninvest / nsi-tin / KV.

## 4. Watchlist (offline asof 11/11) — CHƯA ĐỦ CHỨNG CỨ ĐỂ GIẢI NGÂN
CTG, HPG, MBB, VNM, VCB, MWG, HHV, FPT, IDC, BID. **READY = 0.** Lý do không đổi: thiếu cache dữ liệu (P0 DATA khi chạy offline),
hồ sơ chưa QA_PASS (10/10), không mã nào trong GIẢI NGÂN của luật hiện hành, VCB WEAKENED.
Thông tin mới (SECONDARY, đã kiểm chéo): VCB Q3/26 LNTT −0,2% do dự phòng 6.184 tỷ (cùng kỳ 776), nợ nhóm 3–4 tăng 3–5 lần trong
9 tháng; CTG LNTT +29%, nợ xấu 1,2%, bao phủ 160%; MWG LNST cổ đông mẹ 3.094 tỷ, lợi ích thiểu số 427 tỷ, chưa có dòng tiền HĐKD.

## 5. Bước 3 (tầm soát chuyên sâu) — CHƯA bắt đầu, đúng cổng
Điều kiện mở: hồ sơ của mã WL đạt QA + R52 có kết quả. Hiện 0/10 hồ sơ QA_PASS → không làm.

## 6. Quyết định cần anh Sơn (không tự sửa)
1. P0-R1: bộ luật giải ngân nào là hiện hành (giai_ngan R40 / sim 24–28/10 / README R38).
2. P0-M1/M2, P1-T3: hạ cấp thang pool IC âm; bỏ điểm "rẻ so với chính nó" và `ln_hoi`.
3. P0-D1: `danh_sach.py` cũ có chặn khi thiếu cache không.
4. P1-L7 (mới): 3 sổ cũ (`so_du_doan`, `so_bat_dong`, mốc giá luận điểm) có chấm lại bằng giá điều chỉnh không (sẽ đổi lịch sử chấm).
5. P1-O5 (mới): cho `port.yml` chạy mã của nhánh khi bấm tay (kèm tắt đẩy KV/ghi port-data) để thử trước khi merge.
6. Merge nhánh để `/port/mission`, `/port/hanh-trinh` lên KV; và bấm chạy R52 (mục 8).

## 7. Blocker
- API GitHub Actions bị proxy chặn → không lấy được cache `bctc-`/`port-gia-`, không đọc được kết quả run.
- Chưa có BCTC hợp nhất Q3/26 gốc (PDF) của bất kỳ mã nào → 0 số VERIFIED.
- Không có trình duyệt đăng nhập trang quản trị → LIVE_UI_NOT_VERIFIED.

## 8. EXACT NEXT STEP
Xem `RESUME_STATE.json.exact_next_step`.
