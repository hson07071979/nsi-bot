# NSI V3 — Trading Entry/Exit Expansion (EE-V3) · Báo cáo bàn giao cho auditor

**Ngày:** 12/11/2026 · **Nhánh:** `claude/ee-v3-preview` (rebase lên `main` @ `889ccf6`, merge PR #48 R52b; số liệu chạy trên `4040a9e` — hai commit chênh lệch chỉ sửa `port/` + tài liệu port V3, không đụng engine/PROD; test port 35/35 và EE-V3 19/19 chạy lại sau rebase) · **Chế độ:** NGHIÊN CỨU / PREVIEW
**Dữ liệu:** FireAnt + Vietcap tải mới trong phiên làm việc (2017-01-03 → 2026-11-12, 2.462 phiên, 1.221 mã gồm cả mã đã ngừng giao dịch). Giao dịch backtest từ **2019-01-02** (cùng mốc PROD); 2017–2018 chỉ để khởi động chỉ báo.

---

## 0. Kết luận một đoạn

Ba setup (Pivot Retest, Capitulation V-Reversal, Trend Continuation) và bốn cơ chế thoát đã được cài đặt **đúng như giả thuyết ban đầu**, không tối ưu, có giải thích tín hiệu, chạy point-in-time với phí, trượt giá, trần/sàn, T+, thanh khoản. **Không setup nào có lợi thế đủ tin cậy sau phí**: kỳ vọng mỗi lệnh lần lượt +0,22% (PR, t=0,68), +0,24% (CV, t=0,22), +0,46% (TC, t=1,34); ngoài mẫu (walk-forward 2021–2026) gần 0 hoặc âm; chỉ TC sát ngưỡng vượt baseline ngẫu nhiên (p=0,06), CV kém ngẫu nhiên (p=0,93). Danh mục 10 slot × 10% NAV của PR/TC sụt giảm ~70%. **Không có bằng chứng tăng win rate** — không đề xuất đưa vào PROD. PROD giữ nguyên tuyệt đối: dấu vân tay (hash cấu hình + hash 265 lệnh + +1.545,95% / DD 10,08% / PF 4,72) **giống hệt trước và sau**. 19/19 test PASS; không P0/P1.

---

## 1. Audit kiến trúc hiện hữu (trước khi viết code)

| Thành phần | File | Ghi chú cho EE-V3 |
|---|---|---|
| Nạp dữ liệu | `fa_prep.build()` → `data/fa.npz`; `engine2.load()` | EE-V3 dùng **đúng nguồn này**, chỉ đọc |
| Chỉ báo | `fa_ind.indicators()` (MA, vma20/tvma20 tuần tự, base 30, RS, ordimb) | Không có RSI, pivot, relvol loại trừ phiên t → viết mới trong `ee_v3/features.py`, không sửa `fa_ind` |
| Cửa chính | `engine2.screen()` — 9 lớp, điểm CANSLIM, DK9 lệnh mua > bán; parity với `signal_spec` | Không đụng |
| Cửa V (R50, PROD 11/11) | `engine2.v_signals()` / `v_theo_doi()`; vào khi đã hồi +20% trong 10 phiên, trần giữ 40 phiên | **Trùng ý tưởng với CV** → CV thiết kế vào SỚM (phiên đảo chiều, chưa hồi quá 15%) và dùng cửa V PROD làm baseline đối chiếu, không thay thế |
| Thoát | `engine2._run_core` lớp 8 + `exit_rules.py` (hard −10%, cắt −7%, khoá lãi S1, van thời gian T+4, MA30/MA10) | Không đụng; EE-V3 có bộ thoát riêng `ee_v3/exits.py` |
| Đèn thị trường | `regime2.build_regime()` (XANH/VANG/CAM/DO) | Không thay; EE-V3 có phân loại 3 trạng thái riêng, chỉ để nghiên cứu |
| Vũ trụ | `vn300.build_topn()` TOP-N theo phiên + `mc_hieu_luc` (vốn hoá t−1) | EE-V3 tái dùng y hệt (TOP110, >1.000 tỷ, ≥250 phiên) |
| Học / vòng học | R41 vòng học, port tự học | **Không tạo learning engine mới** — EE-V3 không có bước học/tự chỉnh |

---

## 2. Thiết kế

### 2.1 Đặc trưng chuẩn hoá (`features.py`, tất cả point-in-time)
RSI(14) Wilder (đối chiếu cài đặt độc lập trong test) · KL/TB20 **của 20 phiên trước t** · lợi suất 1/60 phiên · ATR14% · MA20/50/200, độ dốc MA50 10 phiên · độ sâu điều chỉnh từ đỉnh 60/250 phiên · pivot fractal 3-3 **chỉ biết ở p+3** (không vẽ lại) · khoảng cách tới pivot đỉnh/đáy gần nhất · vị trí đóng cửa trong nến · nền 60 phiên (≈1 quý) kết thúc t−1 · đáy 20 phiên cao dần · đếm ngày phân phối 10 phiên · beta 120 phiên vs VN-Index.
Giá điều chỉnh cho đặc trưng; giá **thô** cho trần/sàn/bước giá.

### 2.2 Regime (`regime.py`)
UP: VNI > MA200, MA50 > MA200, MA50 dốc lên 20 phiên · DOWN: ngược lại cả ba · SIDE: còn lại. Phân bố 2017–2026: UP 1.103 / SIDE 907 / DOWN 452 phiên. Phiên 12/11/2026 = **DOWN**.

### 2.3 Ba setup (`setups.py`, tín hiệu ở đóng cửa t, lệnh ở mở cửa t+1)
Mọi ngưỡng = **giả thuyết ban đầu / ràng buộc của anh Sơn**, không phải tối ưu.

| Setup | Điều kiện | Phụ thuộc regime | Chống bẫy |
|---|---|---|---|
| **PR – Pivot Retest** | Phá pivot đỉnh đã xác nhận (đóng cửa, KL ≥1,5×, đóng nửa trên nến) → trong 2–20 phiên giá thấp chạm lại ≤ pivot +3%, đóng cửa ≥ pivot −3%, **cách pivot ≤7%**, nến xác nhận (đóng > đỉnh hôm qua hoặc 1/3 trên + xanh), **RSI ≥50** | KL retest ≥1,0× (UP/SIDE), ≥1,5× (DOWN) | Đóng < pivot −5% trước retest = breakout giả → huỷ; chỉ 1 retest / breakout |
| **CV – Capitulation V** | Đáy 10 phiên sâu **≥15%** từ đỉnh 60 phiên (DOWN **≥20%**), **RSI thấp nhất 10 phiên ≤30**, có ngày capitulation (giảm ≥3%, KL ≥1,8×), hôm nay không phải đáy, đóng > đỉnh 3 phiên trước, đóng ở 40% trên nến, KL ≥1,3×, chưa hồi quá 15% | DOWN: **xác nhận 2 phiên** | Nghỉ 20 phiên/mã; chặn CV 20 phiên sau lệnh CV thất bại (vô hiệu setup) — chống bắt đáy liên tục |
| **TC – Trend Continuation** | Đóng > MA50, MA20 > MA50, MA50 dốc lên, cách đỉnh 52 tuần ≤15%, đáy 20 phiên cao dần; nhịp chỉnh chạm vùng MA20 (+2%) trong 5 phiên, không thủng MA50 −2%, RSI không thủng 40; phiên tiếp diễn đóng > đỉnh hôm qua, **RSI ≥50**, nửa trên nến | KL ≥1,0× (UP), ≥1,3× (SIDE), **tắt ở DOWN** | Nghỉ 10 phiên/mã |

Mỗi tín hiệu lưu: `conds` (tên điều kiện, giá trị, ngưỡng, phép so, đạt), `ly_do` (câu tiếng Việt), regime, beta, nhóm, mức vô hiệu.

### 2.4 Bốn cơ chế thoát (`exits.py`, quyết ở đóng cửa t, khớp mở cửa t+1)
1. **SETUP_INVALIDATION** — đóng < mức vô hiệu (PR: pivot −3% ×0,99; CV: đáy V ×0,99; TC: min(đáy 5 phiên, MA50) ×0,99) hoặc lỗ ≤ −10%.
2. **MOMENTUM_FAILURE** — sau 5 phiên đỉnh lãi < 3% và đang lỗ; hoặc (PR/TC) RSI < 40.
3. **DISTRIBUTION** — ≥4 ngày phân phối trong 10 phiên (sau 3 phiên giữ); hoặc phiên đảo chiều KL ≥2,5×, đóng ở 25% dưới, giảm ≥3% khi đã lãi ≥10%.
4. **V_REBOUND_EXIT** (CV) — đã lãi ≥15% rồi trả lại ≥50% đỉnh lãi; hoặc hết **40 phiên (giữ 8 tuần)**.
Ngoài 4 cơ chế, PR/TC có cửa ra xu hướng **tương đương PROD** (2 phiên đóng < MA20) và trần 60 phiên — gắn nhãn riêng `TRAIL_MA20`, `TIME_CAP`.

### 2.5 Khớp lệnh (`backtest.py`)
Mua mở cửa t+1 × (1+0,2% trượt) × (1+0,15% phí) · bán × (1−0,2%) × (1−0,25%) · không mua khi mở cửa trần / khoá trần / ngừng giao dịch / mở cửa đã thủng mức vô hiệu · không bán khi khoá sàn (thử lại phiên sau) · bán sớm nhất phiên mua + 3 (khớp mở cửa; hàng về chiều T+2; giống `sell_from=3` của PROD) · khối lượng ≤ 5% GTGD TB20 các phiên trước, lô 100 · mất dữ liệu ≥20 phiên → đóng ở giá cuối (`DELISTED`) · lệnh còn mở cuối kỳ (`END`) không tính vào thống kê.
Hai chế độ: `trades` (mỗi tín hiệu 1 lệnh 100 triệu, 1 vị thế/mã/setup) để đo thống kê; `portfolio` (NAV 1 tỷ, 10% NAV/slot, tối đa 10 mã, ưu tiên KL/TB20) để đo MDD.

---

## 3. Kết quả (sau phí, 2019-01-02 → 2026-11-12)

### 3.1 Theo setup — chế độ `trades`
| Setup | Lệnh | Win rate | Kỳ vọng/lệnh | PF | MAE TB | MFE TB | t-stat | Cảnh báo mẫu |
|---|---|---|---|---|---|---|---|---|
| PR | 1.933 | 24,1% | +0,22% | 1,07 | −4,6% | +8,6% | 0,68 | đủ mẫu |
| CV | 103 | 28,2% | +0,24% | 1,07 | −5,5% | +7,3% | 0,22 | đủ mẫu (nhưng chỉ 103) |
| TC | 2.225 | 24,2% | +0,46% | 1,13 | −5,2% | +10,2% | 1,34 | đủ mẫu |

### 3.2 Theo regime
| Setup | UP (n / kỳ vọng / PF) | SIDE | DOWN |
|---|---|---|---|
| PR | 1.071 / +0,57% / 1,18 | 690 / −0,04% / 0,99 | 172 / **−0,97%** / 0,68 |
| CV | 35 / −0,67% / 0,78 | 63 / **+1,60%** / 1,55 | 5 / −10,7% / 0,03 (**MẪU NHỎ**) |
| TC | 1.663 / +0,40% / 1,11 | 562 / +0,65% / 1,21 | tắt |

### 3.3 Danh mục (`portfolio`, MDD)
| | Tổng lợi nhuận | CAGR | MDD | Sharpe | Số mã TB |
|---|---|---|---|---|---|
| PR | −37,6% | −5,9% | **69,7%** | −0,25 | 6,7 |
| CV | +1,1% | +0,1% | 10,1% | 0,05 | 0,9 |
| TC | +0,7% | +0,1% | **69,2%** | 0,11 | 6,4 |
| Gộp 3 setup | −43,6% | −7,1% | **80,3%** | −0,22 | 8,1 |
| *Đối chiếu: VN-Index* | *+94,5%* | | | | |
| *Đối chiếu: PROD (engine2.run(PROD))* | *+1.545,95%* | | *10,08%* | | |

### 3.4 Theo cơ chế thoát (kỳ vọng TB / tỷ lệ thắng)
- PR: MOMENTUM_FAILURE 860 lệnh −2,5% / 4% · TRAIL_MA20 727 +4,6% / 51% · INVALIDATION 267 −9,0% · DISTRIBUTION 64 +14,8% / 73%
- CV: MOMENTUM_FAILURE 51 −3,3% · V_REBOUND_EXIT 33 +10,2% / 79% · INVALIDATION 11 −11,1% · DISTRIBUTION 8 −2,9%
- TC: MOMENTUM_FAILURE 948 −2,8% · TRAIL_MA20 963 +4,0% / 43% · INVALIDATION 208 −12,4% · DISTRIBUTION 86 +12,6% / 74%

---

## 4. Kiểm định

### 4.1 Walk-forward neo (IS = các năm trước, OOS = năm Y, Y = 2021…2026)
"Fixed" = giả thuyết, không chọn gì. "Selected" = chọn biến thể kỳ vọng IS tốt nhất trong lưới nhỏ (5 điểm/setup), đo ở OOS.

| Setup | OOS fixed (n / kỳ vọng / PF) | OOS selected | Năm OOS dương | Ghi chú |
|---|---|---|---|---|
| PR | 1.483 / **−0,26%** / 0,92 | 1.436 / −0,45% / 0,87 | 2/6 | Chọn theo IS còn tệ hơn → không có gì để tối ưu |
| CV | 75 / **−0,00%** / 1,00 | 103 / +0,36% / 1,11 | 3/6 | n mỗi năm 3–25 → **MẪU NHỎ** |
| TC | 1.699 / **+0,02%** / 1,01 | 1.503 / +0,13% / 1,03 | 2/6 | 2022 −5,5%, 2023 −1,7%, 2024 −1,1%, 2026 −2,2% |

Bề mặt tham số toàn kỳ khá phẳng (PR 0,01–0,22%; TC 0,46–0,63%; CV −1,05%…+0,78%) — không có "đỉnh" để khai thác.

### 4.2 Baseline ngẫu nhiên (cùng ngày tín hiệu, cùng họ luật thoát, mã ngẫu nhiên trong vũ trụ ngày đó, 100 lần)
| Setup | Kỳ vọng thật | Ngẫu nhiên TB / p95 | p-value |
|---|---|---|---|
| PR | +0,22% | +0,14% / +0,52% | 0,34 |
| CV | +0,24% | +1,64% / +3,75% | **0,93** (kém ngẫu nhiên) |
| TC | +0,46% | +0,14% / +0,49% | 0,06 (sát ngưỡng, chưa đạt 0,05) |

### 4.3 Cô lập từng cơ chế thoát (giữ nguyên tín hiệu vào; kỳ vọng / PF)
| Biến thể | PR | CV | TC |
|---|---|---|---|
| Tất cả bật | +0,22% / 1,07 | +0,24% / 1,07 | +0,46% / 1,13 |
| Tắt MOMENTUM_FAILURE | +0,76% / 1,21 | +0,12% / 1,03 | +1,04% / 1,25 |
| Tắt riêng RSI<40 | +0,22% | +0,24% | +0,48% |
| Tắt DISTRIBUTION | +0,27% | +0,13% | +0,56% |
| Tắt V_REBOUND_EXIT | — | **+1,13% / 1,44** | — |
| Chỉ vô hiệu + MA20 + trần (kiểu PROD) | +0,84% / 1,23 | +0,84% / 1,31 | +1,13% / 1,27 |

Theo năm, Momentum Failure **giảm lãi năm tốt** (2020, 2021, 2025) và chỉ **giảm lỗ nhẹ năm xấu** (2022, 2024, 2026) — đánh đổi phương sai, không phải lợi thế. Đây là so sánh **toàn kỳ, chưa OOS** → chỉ là giả thuyết cho vòng sau, không kết luận.

### 4.4 Regime — kiểm tra luật phụ thuộc thị trường (chỉ lệnh ở DOWN)
| Biến thể | PR ở DOWN | CV ở DOWN | TC ở DOWN |
|---|---|---|---|
| Giả thuyết | 172 / −0,97% | 5 / −10,7% (MẪU NHỎ) | tắt |
| Bật TC ở DOWN (KL ≥1,3×) | | | 119 / **+2,65%** / PF 1,82 (mẫu vừa — chưa OOS) |
| CV không xác nhận 2 phiên, sâu 15% | | 27 / −2,0% / 0,63 | |
| PR KL retest thường (1,0×) | 291 / −0,49% / 0,84 | | |

### 4.5 Nhóm beta cao trong downtrend (không mặc định nhóm này tốt hơn)
PR ở DOWN: chứng khoán 11 lệnh +0,75% (MẪU NHỎ) · BĐS 31 lệnh +0,60% / PF 1,22 · nhóm khác 130 lệnh −1,49% · beta ≥1,2: 89 lệnh −1,42% · beta <1,2: 83 lệnh −0,49%.
→ Theo ngành có vẻ nhỉnh hơn nhưng mẫu nhỏ; theo beta đo được thì beta cao **tệ hơn**. Hai cách định nghĩa cho kết quả ngược nhau → **không kết luận**. CV/TC ở DOWN không đủ mẫu.

### 4.6 Đối chiếu cửa V PROD (R50)
Trong cùng lần chạy PROD: 44 lệnh cửa V, TB +6,66%/lệnh, thắng 31,8%. CV (vào sớm) TB +0,24%. CV **không thay thế** được cửa V.

---

## 5. Trước / sau thay đổi

| | Trước (chưa chạy EE-V3) | Sau (đã chạy toàn bộ EE-V3 trong cùng tiến trình) |
|---|---|---|
| `prod_config_hash` (CFG+PROD) | `956f040a9426` | `956f040a9426` |
| Hash danh sách lệnh PROD | `e1a1bc4571fa50dd` | `e1a1bc4571fa50dd` |
| Số lệnh / Lợi nhuận / MDD / PF | 265 / +1.545,95% / 10,08% / 4,72 | giống hệt |
| File PROD bị sửa | — | **0** (`git diff main -- ':!research/ee_v3' ':!tests/test_ee_v3.py' ':!evidence/ee_v3'` rỗng) |

Test hồi quy PROD chạy lại sau khi thêm module: `test_regressions` 33/33, `test_cua_v` 6/6, `test_prod_r49` 12/12, `test_parity` ĐẠT (121 khớp, 0 lệch).

---

## 6. Ma trận PASS/FAIL

### 6.1 Kỹ thuật (điều kiện nghiệm thu — tất cả phải PASS)
| # | Hạng mục | Bằng chứng | Kết quả |
|---|---|---|---|
| E1 | Không phá PROD (hash cấu hình + hash lệnh không đổi) | `report.json → truoc_sau`, `test_that_prod_khong_doi` | **PASS** |
| E2 | Không đổi scoring/Watchlist/Quality/Pitch/P0/R52/R52b/workflow | Không file ngoài `research/ee_v3/`, `tests/test_ee_v3.py`, `evidence/ee_v3/` bị đổi; `.github/` không đổi | **PASS** |
| E3 | Không module PROD nào import EE-V3; CFG/PROD không có khoá mới | `test_khong_file_prod_nao_import_ee_v3`, `test_prod_cfg_khong_co_khoa_ee` | **PASS** |
| E4 | Chỉ ghi `evidence/ee_v3/` (Preview), không vào Watchlist PROD | `test_chi_ghi_vao_evidence_ee_v3` | **PASS** |
| E5 | Chống nhìn trước — đặc trưng (cắt cụt dữ liệu) | `test_features_khong_nhin_truoc_cat_cut` | **PASS** |
| E6 | Chống nhìn trước — tín hiệu (làm nhiễu tương lai; cắt cụt dữ liệu thật 150 phiên) | `test_tin_hieu_khong_doi_khi_lam_nhieu_tuong_lai`, `test_that_tin_hieu_khong_nhin_truoc` | **PASS** |
| E7 | Chống vẽ lại (pivot chỉ biết ở p+3, không đổi khi thêm dữ liệu) | `test_pivot_khong_ve_lai` | **PASS** |
| E8 | Chống sống sót (mã đã chết có trong dữ liệu + từng vào vũ trụ; mã huỷ niêm yết đóng vị thế) | `test_that_vu_tru_co_ma_da_chet`, `test_ma_huy_niem_yet_dong_vi_the_va_khong_mat_lenh` | **PASS** |
| E9 | Phí/trượt giá/T+ (khứ hồi giá phẳng = đúng chi phí; bán ≥ phiên mua + 3) | `test_phi_truot_gia_va_T_cong` | **PASS** |
| E10 | Trần/sàn/ngừng giao dịch | `test_khong_mua_tran_khong_ban_san_khoa` | **PASS** |
| E11 | Giới hạn thanh khoản | `test_thanh_khoan_gioi_han_khoi_luong` | **PASS** |
| E12 | Giải thích mua/bán (mọi tín hiệu có `conds` + `ly_do`; mọi lệnh bán có `rule` + `rule_info` + ngày quyết) | `test_setup_bat_dung_mau_va_co_ly_do`, `test_moi_lenh_ban_co_ly_do_...` | **PASS** |
| E13 | Ngưỡng là giả thuyết, không tuyên bố tối ưu | `test_gia_thuyet_khong_bi_tuyen_bo_toi_uu` | **PASS** |
| E14 | Cảnh báo mẫu nhỏ | `test_metrics_canh_bao_mau_nho`, trường `canh_bao` trong mọi bảng | **PASS** |
| E15 | Chạy lại cho kết quả giống hệt (idempotent) | 3 lần `run full` cùng số | **PASS** |
| E16 | Không tự merge / deploy | Chỉ đẩy nhánh, không PR merge, không workflow mới | **PASS** |

### 6.2 Nghiên cứu (cổng để được CÂN NHẮC lên PROD — không phải điều kiện nghiệm thu)
| Cổng | PR | CV | TC |
|---|---|---|---|
| R1 n OOS ≥ 30 | PASS (1.483) | PASS (75) | PASS (1.699) |
| R2 Kỳ vọng OOS sau phí > 0 | **FAIL** (−0,26%) | **FAIL** (−0,00%) | PASS sát 0 (+0,02%) |
| R3 PF OOS ≥ 1,2 | **FAIL** (0,92) | **FAIL** (1,00) | **FAIL** (1,01) |
| R4 Vượt baseline ngẫu nhiên p < 0,05 | **FAIL** (0,34) | **FAIL** (0,93) | **FAIL** (0,06) |
| R5 ≥ 60% năm OOS dương | **FAIL** (2/6) | **FAIL** (3/6) | **FAIL** (2/6) |
| R6 MDD danh mục ≤ 20% | **FAIL** (69,7%) | PASS (10,1%) | **FAIL** (69,2%) |
| **Kết luận** | Không lên PROD | Không lên PROD | Không lên PROD |

### 6.3 Mức độ lỗi
- **P0:** không có.
- **P1:** không có.
- **P2 (hạn chế đã biết, ghi lại để auditor xét):**
  1. Mã ngừng giao dịch ≥20 phiên bị coi là huỷ niêm yết và đóng ở giá cuối — mã tạm ngừng rồi giao dịch lại sẽ bị đóng sớm (bảo thủ, hiếm).
  2. Khớp ở giá mở cửa giả định khớp đủ khối lượng ≤5% GTGD TB20; không mô hình hoá sổ lệnh phiên ATO.
  3. Khoá trần/sàn nhận diện bằng nến đơn giá (cao = thấp); phiên trần có KL dư mua lớn nhưng nến không phẳng vẫn coi là mua được.
  4. Tín hiệu PR bắt đầu quét từ 2019-01-02 nên breakout trước mốc này không được nhớ (ảnh hưởng vài tín hiệu đầu 2019).
  5. Baseline ngẫu nhiên dùng mức vô hiệu chung −7% (setup thật dùng mức cấu trúc) — khác biệt có chủ đích, ghi rõ.
  6. Chưa nối vào CI: `tests/test_ee_v3.py` chưa có bước trong `.github/workflows/tests.yml` (cố ý không sửa workflow hiện hữu; thêm 1 dòng khi anh Sơn duyệt).

---

## 7. Đề xuất bước tiếp (KHÔNG làm khi chưa được duyệt)
1. Không đưa PR/CV/TC lên PROD hay Watchlist.
2. Nếu muốn đi tiếp, hai giả thuyết đáng kiểm định OOS riêng (mỗi lần một thay đổi): (a) TC bật ở DOWN với KL ≥1,3× (119 lệnh, +2,65% toàn kỳ — cần walk-forward riêng); (b) bỏ MOMENTUM_FAILURE / V_REBOUND_EXIT, dùng cửa ra kiểu PROD — cần walk-forward riêng vì hiện là so sánh toàn kỳ.
3. Có thể dùng PR/TC làm **lớp quan sát** (hiển thị lý do kỹ thuật trên trang admin) mà không phát tín hiệu mua.

---

## 8. Tái lập & danh sách file

```bash
git checkout claude/ee-v3-preview
pip install -r requirements.txt
python bootstrap.py && python fireant.py && python fa_prep.py && python fetch_funda.py   # ~12 phút
python tests/test_ee_v3.py                 # 19/19 PASS (~1 phút)
python -m research.ee_v3.run full          # ~75 giây, ghi evidence/ee_v3/
```

| File | Vai trò |
|---|---|
| `research/ee_v3/features.py` | Đặc trưng chuẩn hoá point-in-time |
| `research/ee_v3/regime.py` | UP / SIDE / DOWN |
| `research/ee_v3/context.py` | Dựng dữ liệu, vũ trụ theo thời điểm, nhóm CK/BĐS |
| `research/ee_v3/setups.py` | PR, CV, TC + giải thích (`HYP` = giả thuyết) |
| `research/ee_v3/exits.py` | 4 cơ chế thoát + nhãn phụ (`XH`) |
| `research/ee_v3/backtest.py` | Khớp lệnh thực tế hoá, 2 chế độ |
| `research/ee_v3/metrics.py` | Số đo, cảnh báo mẫu |
| `research/ee_v3/run.py` | WF, baseline, cô lập thoát, regime, beta, trước/sau, Preview |
| `tests/test_ee_v3.py` | 19 test (16 chạy không cần dữ liệu) |
| `evidence/ee_v3/report.json` | Toàn bộ số trong báo cáo này |
| `evidence/ee_v3/trades.json.gz`, `signals.json.gz` | Từng lệnh (lý do mua, luật bán, MAE/MFE) và từng tín hiệu (điều kiện) |
| `evidence/ee_v3/preview_latest.json` | Preview phiên cuối (12/11/2026: DOWN, 0 tín hiệu, 11 vị thế nghiên cứu còn mở) |

## 9. Checklist cho auditor độc lập
- [ ] `git diff main --stat` chỉ có 3 vùng: `research/ee_v3/`, `tests/test_ee_v3.py`, `evidence/ee_v3/`.
- [ ] Chạy `python tests/test_ee_v3.py` → 19/19.
- [ ] Chạy `python -m research.ee_v3.run full` → `truoc_sau.giong_het == true`; số khớp bảng §3–§4 (cùng dữ liệu).
- [ ] Đọc `features.pivots`: cửa sổ kết thúc tại t, pivot ở t−k → không vẽ lại.
- [ ] Đọc `backtest.run`: mua ở `o[t]` cho tín hiệu `t−1`; bán chỉ khi `t − e ≥ sell_from`.
- [ ] Chọn ngẫu nhiên 5 lệnh trong `trades.json.gz`, đối chiếu giá mở cửa ĐC × phí/trượt với `data/fa.npz` (đã làm trong phiên: 5/5 khớp tới 0,001).
- [ ] Xác nhận không có câu nào khẳng định tăng win rate.
