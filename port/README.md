# Lọc Port V4

Phần lọc cổ phiếu dài hạn cho khách hàng của Nguyễn Sơn Invest. Từ 22/11/2026 chỉ còn bộ máy V4. Anh Sơn đã chốt: "bộ máy mới thay bộ máy cũ, những gì thuộc bộ máy cũ thì cook đi". Bộ máy giao dịch nsi-bot (daily.yml, publish.py, luật PROD) nằm ngoài phạm vi thư mục này.

## Phễu

Hồ sơ DN (rổ 120, có phiên bản) → máy sàng → hàng chờ → Claude chấm → Top 20 → Pitching 8 → Tầm soát 5 → READY (có thể 0) → sổ giả lập V4.

| Bước | Ai làm | File |
|---|---|---|
| Rổ 120 có phiên bản, rà soát theo quý | máy | `v4/ro.py` → `state/v4/ro_120.json` |
| Kho BCTC từng dòng (Vietcap), lịch sử sửa số | máy | `v4/facts.py` → `state/v4/facts/` |
| Chỉ tiêu ngành, định giá 3 kịch bản | máy | `v4/nganh.py`, `v4/dinh_gia.py` |
| Tín hiệu giá: cách đỉnh, vị trí 52 tuần, nền 30 phiên, khối lượng 20/120 | máy | `v4/tin_hieu.py` |
| Sàng: cổng rủi ro cứng, cờ phục hồi, 4 điều kiện mã bị hạ định giá, **thế nền** (nền dưới · chặt · vol cạn · ít người để ý) | máy — không cho điểm | `v4/sang.py` → `state/v4/sang.json` |
| Phiếu chấm thang 30/25/20/15/10 có lý do + bằng chứng | **Claude** | `state/v4/cham/<MÃ>.json` |
| Kiểm phiếu: chỉ HẠ điểm không khớp bằng chứng (thời điểm ≤ thế nền, mã đông người catalyst ≤ 12, bằng chứng ≤ trạng thái dữ liệu…) | máy | `v4/cham.py` |
| Top 20 ≥ 50 điểm · Pitch 8 cần 7 câu pitch + định giá ≥ 10 + catalyst ≥ 12 · Tầm soát 5 | máy chọn theo phiếu | `v4/pheu.py` → `state/v4/pheu.json`, `pheu_so.json` (chỉ nối thêm) |
| Tầm soát A–F, kết luận CONFIRMED / CONDITIONAL / REJECTED | **Claude** (máy chỉ hạ) | `state/v4/tam_soat/<MÃ>.json` |
| Trạng thái 4 chiều, mỗi chiều một nguồn | máy | `v4/trang_thai.py` |
| Sổ giả lập V4: chỉ mua READY; ≥ 70 điểm → 12% NAV, 60–69 → 8%; trần 15/30/90%; tối đa 10 mã; −15% bán hết | máy | `v4/so.py` → `state/v4/so_gia_lap_v4.json` |

Không bước nào tự sinh lệnh thật. READY chỉ đến từ Tầm soát CONFIRMED.

## Chạy

- `port.yml` (tên "Lọc port V4") chạy sau dây chuyền hằng ngày, lúc 18h17, hoặc khi có push phiếu chấm / Tầm soát lên nhánh `port-data`. Mã lấy từ main, dữ liệu từ `port-data`. Lượt chạy đẩy `port/html` + `port/page/v4/data` lên KV (Worker nsi-quantri phục vụ `/port` sau đăng nhập admin).
- `port_thu.yml`: chạy thử một nhánh, chỉ đọc (không KV, không ghi port-data, không gọi Vietcap).
- Chạy tay: `SITE_HTML=... PORT_V4_STATE=... python port/build.py`.
- `xuat_gia.py` do daily.yml gọi để cắt bảng giá gọn `data/port_gia.npz`. Giữ nguyên vì nó thuộc dây chuyền hằng ngày.

## V3 đã gỡ (22/11/2026)

Trang /port cũ, chấm 70/30, Lọc quỹ TOP110, danh sách giải ngân, Intel/R52, learning curve, các vòng học, nhận định hằng ngày, Hồ sơ DN v2, Tầm soát HAG/KDH, Mission và Hành trình đều đã gỡ. Mã còn trong lịch sử git. Dữ liệu V3 (sổ giả lập, sổ intel, luận điểm, hồ sơ…) được lưu trữ chỉ đọc ở `port-data:port/state/luu_tru_v3/`, kèm `chot_so_v3.json` là ảnh chốt NAV sổ cũ.
