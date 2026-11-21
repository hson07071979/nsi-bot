# NSI Research System V4 — handoff (cập nhật 22/11/2026, Opus 5.5)

## Phạm vi (anh Sơn 22/11/2026)
CHỈ Lọc Port: port/, .github/workflows/port.yml, nhánh port-data, trang /port. KHÔNG đụng bộ máy nsi-bot
(daily.yml, publish.py, site/, luật giao dịch PROD, sổ giả lập cũ). Anh duyệt hết; Claude tự sửa, tự audit.

## Đã xong (đã chạy production)
- PR #61 (9d7a0a6) port/v4: ro, facts, nganh, dinh_gia, trang_thai, pheu, tam_soat, chay; trang /port V4; build.py khối V4 + KV
- PR #62 lượt port kích bằng push cũng cập nhật kho BCTC · PR #63 audit vòng 3 (phễu v0.1)
- port-data dc8000a: kho BCTC 129 mã + ro_120 v1 + FPT trong_port→theo_doi; 9b51cc6 lượt production đầu tiên thành công
- Báo cáo: NSI_V4_Bao_cao_trien_khai_Loc_Port_22-11-2026.docx (Deliverable B–G); audit: NSI_V4_Deliverable_A_Audit_21-11-2026.docx

## Quyết định của anh Sơn
- V4 thay V3; dữ liệu nghiên cứu ở repo private; thuyết minh: số API cho 120, PDF cho Top 20, kỹ cho Top 5
- định giá 3 kịch bản cả 120 theo ngành; Top 5 DCF/SOTP/RNAV đầy đủ
- phễu tự động cả 3 nấc, chốt theo quý; /port = V4 (cũ ở /port/cu); sim V4 = scenario mới cùng luật 24–28/10
- được đổi luật nếu backtest ngoài mẫu tốt hơn; báo cáo dạng Word

## Bất biến (test giữ)
READY chỉ từ Tầm soát CONFIRMED · Top 20/8/5 không tự READY · cổng cứng không bị điểm bù · không ép đủ số ·
sổ chốt phễu chỉ nối thêm · vị thế chỉ từ so_gia_lap · V4 không ghi sổ cũ · test không gọi mạng

## Cất lại, CHƯA dùng
nhánh claude/tach-cong-khai-CHUA-DUNG — tách DATA public/quản trị (phương án a). Đụng bộ máy → cần anh mở lại phạm vi.
Đã kiểm: trang khách y hệt từng byte, trang quản trị y hệt 19/19; cần dán Worker nsi-quantri mới.

## EXACT NEXT STEP
1. Kiểm /port live (cần anh đăng nhập admin trong trình duyệt của app Claude).
2. Lập Tầm soát 5 mã: port-data/port/state/v4/tam_soat/{CTG,MBB,NT2,VHM,BSR}.json (mục A–F, nguoi_lap, ngay, ket_luan).
3. Thẻ catalyst có cấu trúc cho Top 20 (luận điểm .the_catalyst) → rồi 120.
4. Sổ giả lập V4 (scenario riêng) + code chấm pheu_so sau 60/120/250 phiên, so baseline V3.
5. Hồ sơ văn bản 120 mã theo ngành, nối số kho facts.
