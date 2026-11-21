# NSI Research System V4 — handoff

## Trạng thái (21/11/2026, Opus 5.5)
- Giai đoạn 0 (audit): XONG → `NSI_V4_Deliverable_A_Audit_21-11-2026.docx`.
- Không sửa code, không ghi port-data, không đụng PROD/KV.
- Bằng chứng: `evidence/ro_120_2026-11-20.json` (rổ 120 + 18 mã thiếu hồ sơ + 9 hồ sơ ngoài rổ),
  `evidence/qa_ho_so_2026-11-21.json` (chạy lại tools/audit_ho_so.py: 110/111 NEEDS_REWRITE).

## Quyết định của anh Sơn (21/11/2026)
- V4 thay V3: phễu 120→20→8→5 thay Watchlist 10. Giữ quyết định 14/11 (công thức B, luật 24–28/10, chặn mua khi thiếu dữ liệu).
- Dữ liệu nghiên cứu ở repo private (nsi-bot / nhánh port-data). Không lưu luận điểm/Top 20/8/5 vào nguyensoninvest (public).
- Thuyết minh: số API cho cả 120 + cờ thiếu; đọc PDF thuyết minh cho Top 20, kỹ cho Top 5.
- Định giá 3 kịch bản cho cả 120 theo phương pháp ngành; Top 5 DCF/SOTP đầy đủ.
- Phễu tự động cả 3 nấc; xếp lại theo quý (mùa BCTC).
- Giao diện: thay /port bằng 1 trang 4 tab + ô tìm mã; gộp /port/ho-so.
- Sim V4: scenario mới, cùng luật 24–28/10. Sổ giả lập cũ giữ nguyên, không sửa lệnh đã khớp.
- Quyền: admin, được merge; được đổi luật PROD nếu backtest ngoài mẫu tốt hơn (có rollback).
- Báo cáo dạng Word .docx.

## Giả định đang dùng
- Rổ V4 phiên bản 1 = 120 mã `inuni` ngày 20/11/2026; chỉ đổi khi rà soát quý; mã rời rổ giữ hồ sơ.

## Chờ anh quyết
- V4-P0-05: repo nguyensoninvest public lộ tín hiệu từ 2019, danh mục, vị thế, lệnh Hard.
  (a) tách DATA quản trị sang KV qua Worker, hay (b) chuyển repo private (Pages cần gói trả phí).

## EXACT NEXT STEP — Giai đoạn 1
1. `port/ro.py` + `port-data/port/ro_120.json` (phiên bản, lịch sử) + khung hồ sơ 18 mã thiếu.
2. Kho financial_facts: thêm BALANCE_SHEET vào fetch_funda, ghi port-data/port/facts/<MÃ>.json có provenance + as-of.
3. Schema hồ sơ v3 (gộp v1 + v2) + industry adapter, thử 5 ngành rồi đủ 120.
4. Module định giá 3 kịch bản; gỡ suy luận "kỳ vọng ngầm".
