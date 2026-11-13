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

## 2026-11-12 phiên 2 (cùng nhánh, model Fable 5.2, chưa merge)

### Kiểm chứng
Chạy lại toàn bộ từ bản clone sạch: 92/92 test, phễu WL/READY, idempotency, Playwright 2 trang, phạm vi diff — khớp bàn giao.
Hai điểm bàn giao sai/đã cũ ghi ở AUDIT_PORT §7.1 (workflow_dispatch không chạy mã nhánh; mekongasean.vn đọc được).

### Thay đổi mã
- `port/intel.py` `cham_so(..., bang=None)`: chấm sổ intel bằng giá điều chỉnh trên lịch thật khi có; gắn `nguon_cham` (P1-L7).
- `port/build.py`: dựng bảng giá điều chỉnh từ `port_gia.npz` (nếu có) cho `cham_so`; lỗi thì lùi về ảnh chụp, không chặn lượt chạy.
- `port/learning_curve.py`: sửa `ic_cu` (P2-L8); bỏ qua dòng lịch sử thiếu `ngay_ap` (P2-L9); sổ intel có `ket_luan` + `cham_bang_gia_tho`.
- MỚI `research/r52_intel_wf.py` (kiểm định ngoài mẫu `chat_luong`), `tests/test_r52_intel_wf.py` (7 test).
- MỚI `NSI_PORT_INTELLIGENCE_V3/tools/doi_chieu_bao_chi.py`; cập nhật `data/ho_so_v2/{VCB,CTG,MWG}.json` (44 số Q3/26 có kiểm chéo, 0 VERIFIED).
- `port/intel.py`: issue P1 `AUTO_EXTENDED` — máy tự gia hạn không thay người review (P1-T4).
- `tests/test_port_intel_v3.py`: +4 test (21 test). `tests.yml`: thêm test R52. `research.yml`: thêm `evidence/r52_*.json` vào artifact.

### GIỮ NGUYÊN
Mọi luật giải ngân, thang pool, trọng số nhận định, 3 sổ cũ, trang cũ, Worker, port-data, PROD. Không merge, không deploy.

### Kiểm thử
103/103 pytest (bộ port + V3 + R52); `test_trang_port.mjs` đạt; Playwright desktop/mobile 2 trang: 0 lỗi.


## 2026-11-12 phiên 3 (nhánh `claude/port-v3-r52` từ main @04b6216 = PR #46; model Opus 5.5)

### Kết quả R52 (anh Sơn chạy trên CI, mã @00eb282)
Cổng 120 phiên TRƯỢT: IC 0,051, 6/7 năm dương, t 0,84. Phần tăng trưởng IC ≤ 0; top 10 thua cả rổ 2025–2026.
Lưu nguyên kết quả: `evidence/r52_intel_wf.json`. Phân tích: LEARNING_EVALUATION §7.1.

### Thay đổi
- `research/r52_intel_wf.py` → R52b: đo riêng phi tài chính, so tài chính vs phi tài chính, bảng nhóm ngưỡng 8 mã. +1 test.
- `port/intel.py`: hằng `R52`; `chat_luong.trang_thai` ghi TRƯỢT; `phuong_an_xep_hang` (A/B/C, chỉ hiển thị); lưu `diem_pitch` trên từng mã;
  câu mô tả `luat.uu_tien` ghi "R52 TRƯỢT — chờ duyệt đổi". +1 test.

### GIỮ NGUYÊN
Công thức `uu_tien` đang dùng, WATCHLIST/READY (đã kiểm trên dữ liệu 11/11: trùng từng mã), mọi luật giải ngân, PROD.

### Kiểm thử
105/105 pytest; `test_trang_port.mjs` đạt; build offline: intel_loi None, phễu 110 → 62 → 10 → 0.


## 2026-11-12 17h — tạm dùng công thức B (nhánh `claude/port-v3-uu-tien-b` từ main @4040a9e = PR #47)
Anh Sơn chọn. `port/intel.py`: `CONG_THUC_UU_TIEN = 'B'` (pitch − 10 × P0), giữ `uu_tien_a`; WHY_IN và trang Mission ghi chất lượng
"chỉ mô tả — trượt R52". +1 test (106/106). Build offline: WL đổi 1 mã (BID → VRE), READY 0, idempotent; Playwright 0 lỗi.


## 2026-11-12 17h30 — audit trước merge công thức B (cùng nhánh `claude/port-v3-uu-tien-b`)
Anh Sơn yêu cầu 4 điểm; cả 4 đều đúng với mã @5a7b174 và đã sửa:
1. **Sổ intel trộn A/B (P1):** khóa `ngày|mã|mô hình` không có công thức → nếu A đã ghi một ngày thì dòng B cùng ngày bị bỏ qua lặng lẽ.
   Nay mỗi dòng ghi `cong_thuc_uu_tien` + `phien_ban_xep_hang`; khóa của A giữ nguyên (lịch sử cũ không đổi), công thức khác thêm hậu tố
   `|uu_tien-B`. Dòng cũ không có trường = A. `learning_curve.live.intel` tách theo công thức. Test cùng ngày/cùng mã/khác công thức.
2. **Mission gây hiểu nhầm (P1):** bỏ thanh điểm chất lượng; thẻ ghi "điểm mô tả DN x/100 — R52 chưa đạt kiểm định, không dùng để xếp
   hạng"; ô sắp xếp đổi tên; đầu trang ghi phiên bản xếp hạng.
3. **READY gián tiếp (P1):** điều kiện READY nay tính cho mọi ứng viên; mã đủ mọi điều kiện nhưng nằm ngoài top 10 được liệt kê
   (`du_dieu_kien_ready_ngoai_watchlist`) và hiện cảnh báo trên trang. Test mã đủ điều kiện ở vị trí 11.
4. **Hòa điểm A–Z (P2):** ghi `dong_hang_voi`, trang hiện "4=" và pill "Đồng hạng với …". Không thêm tiêu chí phụ. Mã vào top 10 CHỈ nhờ
   A–Z (có mã đồng hạng bị đẩy ra) không được READY và mã bị đẩy ra được ghi rõ. 2 test (hòa ở ranh giới / hòa bên trong).
110/110 pytest; build offline: dòng sổ A cài sẵn giữ nguyên, B ghi riêng, idempotent; WL như trước (IDC … VRE), READY 0, không hòa ở
ranh giới; Playwright desktop/mobile 0 lỗi. Không đổi luật giải ngân, sim, PROD; rollback vẫn là đổi `CONG_THUC_UU_TIEN`.


## 2026-11-12 17h50 — kết quả R52b (chỉ mô tả, không đổi công thức)
R52b (#19 @4040a9e): phi tài chính cổng TRƯỢT (4/7 năm, IC 0,026, t 0,33); tiền/lãi phi tài chính t 1,47/0,91/−0,09 → tín hiệu R52 chủ yếu
là hiệu ứng nhóm tài chính. `intel.R52.ghi_chu`, nhãn phương án C và LEARNING_EVALUATION §7.2b cập nhật. Công thức đang dùng vẫn B.


## 2026-11-14 phiên 4 (nhánh `claude/port-v3-r52b-ketqua`, đã gộp main @752c928; model Fable 5.2 rồi Opus 5.5)
- Kiểm live: `so_intel` port-data có 20 dòng công thức B (12/11, 13/11), READY 0 → lượt Lọc port chạy V3 + B thành công 2 phiên.
- MỚI `tools/doi_chieu_bctc_goc.py`; `ho_so_v2/CTG.json` 25 số VERIFIED, `MWG.json` 18 số VERIFIED (BCTC gốc, có trang). Báo chí khớp gốc 100%.
- Không đổi mã port/, luật giải ngân, PROD. 110/110 test; build offline intel_loi None, READY 0.


## 2026-11-14 phiên 5 (nhánh `claude/port-v3-ho-so-v2` từ main @dd1a0d5 = PR #52; model Fable 5.2)
- MỚI `port/ho_so_v2.py`; `intel.chay(..., ho_so_v2=)`, `DUNG_HO_SO_V2`; mỗi mã có `bang_chung_ho_so`; trang Mission hiện số VERIFIED/thứ cấp/mâu thuẫn.
- MỚI `.github/workflows/port_thu.yml` (chạy thử nhánh, chỉ đọc).
- `learning_curve.doi_chieu_gia_tho` + nối vào build (chỉ đo).
- `tools/doi_chieu_bctc_goc.py`: đóng mâu thuẫn nợ xấu CTG.
- +7 test → 117/117; build offline: intel_loi None, WL không đổi, READY 0, sổ live cũ nguyên vẹn, idempotent; Playwright 0 lỗi.
- Không đổi luật giải ngân, thang pool, port.yml live, port-data, PROD.

### Cùng nhánh, sau khi anh Sơn quyết 4 việc (14/11/2026)
- MỚI `port/luat.py`; `build.py` ghi `luat_hien_hanh`, gắn `hieu_luc=False` cho trường R38/R40.
- `pool.py`: `XEP_HANG_BANG_DIEM = False` (chọn/sắp theo độ chặt nền; vòng học không tự đổi thang).
- `danh_sach.py` + `vong_moi.py`: chặn mua khi thiếu dữ liệu, lưu `state/danh_sach_du.json`.
- `intel.py`: công thức B chính thức, gỡ phương án C. `trang_port.html`: khung cảnh báo chặn, tên luật hiện hành, ghi chú pool.
- +4 test → 121/121; build offline intel_loi None, idempotent; test_trang_port.mjs đạt.

## 2026-11-14 phiên 5b
- Hồ sơ v2 CTG: +7 dòng VERIFIED từ BCTC gốc (CASA KH 22,67%, VCSH, ROE 9T năm hoá 21,83%, bao phủ nợ xấu 160,4%); văn xuôi viết lại gắn mã dòng; catalyst C1 đo được (mốc Q4/26–Q2/27).
- Hồ sơ v2 MWG: +11 dòng VERIFIED (thuyết minh bộ phận tr.46: tỷ trọng 67,5% / 31,1%, biên gộp 19,9% / 24,7%; doanh thu tài chính 9T 2.978 tỷ — hồ sơ cũ ghi sai 2.614; đầu tư đáo hạn 53.315 tỷ; tồn kho gộp).
- Cả hai: `danh_gia` chỉ còn một lý do — chưa có người duyệt. Máy không đặt QA_PASS.
- port_thu.yml: tên artifact dùng run_id (tên nhánh có "/" làm hỏng upload ở run #1).
- LEARNING_EVALUATION §9: số đo giá thô thật (0 dòng đổi kết luận) → không chấm lại hai sổ; điều kiện mở lại.

### Cách duyệt (Sơn làm)
Trong `data/ho_so_v2/CTG.json` và `MWG.json`, mục `qa`: đọc `catalyst`, `tien_tu_dau`, `chuoi_gia_tri`; sửa nếu cần; rồi đặt
`"trang_thai": "QA_PASS"` và `"nguoi_duyet": "Nguyễn Hoàng Sơn"`. Tên chứa claude/ai/bot/gpt/gemini/máy bị từ chối.
