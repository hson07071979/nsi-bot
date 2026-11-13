# HANDOFF — NSI Port Intelligence V3, phiên 4 (14/11/2026)

**Model**: Fable 5.2 (đầu phiên) → Opus 5.5 (anh Sơn đổi bằng /model). **Nhánh**: `claude/port-v3-r52b-ketqua` (gộp main @752c928) — CHƯA merge.

## Trạng thái đã xác minh
| Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|
| V3 phiên 1–3 + công thức B trong main | ĐÃ merge (PR #46, #47, #48) | git log main |
| Lọc port live chạy V3 + B | ĐẠT 2 phiên (12/11, 13/11) | port-data `port/state/so_intel.json`: 20 dòng `cong_thuc_uu_tien = B`, READY 0 |
| R52 / R52b | TRƯỢT / phi tài chính trượt rõ hơn | LEARNING_EVALUATION §7.1, §7.2b |
| Trang /port/mission thật | CHƯA mở được (cần anh đăng nhập trang quản trị) | LIVE_UI_NOT_VERIFIED |
| Số VERIFIED từ BCTC gốc | CTG 25, MWG 18, VCB 0 | AUDIT_HO_SO §11 |
| QA_PASS hồ sơ WL | 0/10 | còn thiếu catalyst + văn xuôi đối chiếu (người review) |
| Tầm soát chuyên sâu (bước 3) | CHƯA mở — đúng cổng | cần ≥ 1 hồ sơ WL QA_PASS |

Watchlist live 13/11 (công thức B): MWG, FPT, CTG, VNM, HPG, IDC, HHV, MBB, VCB, VRE. READY 0.

## Cần Fable 5.2 audit (logic/code nặng — Opus không tự làm)
1. **Nối `ho_so_v2` vào pipeline** (`port/intel.py` → qa_ho_so / evidence_level đọc từ ho_so_v2, đưa ho_so_v2 vào port-data). Hiện số VERIFIED
   không ảnh hưởng gì. Cần thiết kế: đâu là nguồn chuẩn, QA_PASS do ai đặt, rollback.
2. **P1-L7 phần còn lại:** 3 sổ cũ (`so_du_doan`, `so_bat_dong`, mốc giá luận điểm) chấm bằng giá thô → có chấm lại bằng giá điều chỉnh không
   (đổi lịch sử chấm, cần anh quyết + Fable kiểm lookahead).
3. **P1-O5:** cho `port.yml` chạy mã nhánh khi bấm tay, tắt đẩy KV / ghi port-data ở chế độ đó.
4. **P0 còn treo từ phiên 1:** P0-R1 (bộ luật giải ngân nào hiện hành), P0-M1/M2 (thang pool IC âm, điểm "rẻ so với chính nó"), P0-D1.
5. **R52b chi tiết:** đọc `tai_chinh_vs_phi`, `theo_nhom` trong artifact `nghien-cuu` của research #19 (hết hạn sau 30 ngày, ~12/12/2026).
6. Chốt công thức B từ "tạm" sang chính thức (sau khi anh quyết).

## Việc dữ liệu còn lại (không cần Fable)
- VCB: lấy BCTC gốc Q3/26 khi trang IR Vietcombank đăng (14/11 mới tới Q2/2026), chạy lại `tools/doi_chieu_bctc_goc.py` sau khi thêm bảng VCB.
- 7 mã WL chưa đối chiếu: IDC, FPT, VNM, HPG, HHV, MBB, VRE — cùng quy trình: IR → PDF gốc → đọc ảnh trang → bảng SO + kiểm số học.
- Người review viết catalyst + đối chiếu văn xuôi cho CTG, MWG → mới xét QA_PASS.

## Cách làm đã chứng minh hiệu quả
`curl` tải được PDF từ trang IR (investor.vietinbank.vn, bhxcdn.vn); bản scan → `pdftoppm` + đọc ảnh trang (tesseract -l vie chỉ để định vị trang,
không dùng làm nguồn số). Trang IR động (mwg.vn, vietcombank) cần Claude in Chrome để lấy link.
