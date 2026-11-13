# AUDIT LỌC PORT — NSI Port Intelligence V3

Phiên 12/11/2026, bắt đầu 06:21 (giờ VN). Người audit: Claude (phiên cloud, model do runtime chọn).
Phạm vi: `nsi-bot/port/*`, `.github/workflows/port.yml`, nhánh `port-data` (state, luận điểm, hồ sơ).
Không audit: Cloudflare/Worker/KV, Wyckoff, PROD giao dịch (chỉ đọc).

## 0. Baseline (trước khi sửa)

| Mục | Giá trị |
|---|---|
| nsi-bot `main` HEAD | `211fbd9` (PROD R50 cửa V) — workflow "Lọc port" chạy bằng mã này |
| port-data HEAD | `5e296a8` "port: chấm điểm 12/11/2026 01:42" |
| Lượt "Lọc port" gần nhất | run #125 `43080200691` (schedule, 11/11 18:41 UTC, success); #124 workflow_run success |
| PROD asof | 2026-11-11 (DATA trong `nguyensoninvest/index.html`, đèn CAM, VNI 1.746,9, dd 8%) |
| Tham số PROD | `DATA.prod_config_hash` = `956f040a9426` (asof 11/11). Phiên này không đổi file PROD nào (xem §5) |
| Luận điểm | 111 file (`theo_doi` 53 · `loai` 49 · `nghien_cuu` 6 · `trong_port` 3) |
| Danh sách giải ngân (chạy lại offline) | GIẢI NGÂN 0 · CẦN THÊM 21 · GIỮ 1 · LOẠI 40 · qua lọc pool 70 |
| Sổ giả lập | NAV 992,6 tr (−0,74%), giải ngân 45,2%, 10 mã đang cầm |
| Trọng số nhận định | đã TỰ ĐỔI 06/11/2026 từ v1 viết tay sang "ridge 2026-11-07, 59.352 mẫu" (t = 2,71) |
| Thang pool | chưa bao giờ đổi (bài thi trượt: IC mới −0,073 so với cũ −0,040) |

Chạy lại offline: `SITE_HTML=nguyensoninvest/index.html TIN_DIR=nsi-tin PORT_KHONG_CHUONG=1 PORT_NO_FA=1 python port/build.py`
trên bản sao port-data. Chạy 2 lần liên tiếp cùng asof: state giống hệt nhau (chỉ `nhac.json` đổi timestamp) → **idempotent**.
Giới hạn: offline không có cache `bctc-`/`port-gia-` (cache của GitHub Actions; tải artifact bị proxy chặn) → phần 4 điều kiện
b/d, đọc BCTC sâu và chạy lùi không chạy lại được trong phiên này; số chạy lùi dưới đây đọc từ state do CI ghi.

**LIVE_UI_NOT_VERIFIED**: phiên cloud không có Claude in Chrome / phiên đăng nhập trang quản trị, nên không mở được
`/port` và `/port/ho-so` thật. UI audit dựa trên mã nguồn + bản chạy cục bộ với dữ liệu thật (Playwright).

## 1. Đường dữ liệu (đã truy từng bước)

```
Cập nhật Nguyễn Sơn Invest (PROD, repo khác) ──► index.html DATA (asof, lookup, funda 12q, candles 240, regime)
        │ workflow_run: completed (TRƯỚC: kể cả thất bại)                     ▲ chỉ đọc qua raw.githubusercontent
        ▼
port.yml ─► mã main + dữ liệu port-data + cache bctc-/port-gia- ─► build.py
   build: hồ sơ máy (bot/tin/daily) → sổ bất đồng → mốc kiểm chứng → sẵn sàng → kế hoạch → điểm 70/30 → sổ dự đoán
   vong_moi: nhận định (ridge) + học → lọc quý → pool tuần (điểm 0–100) → danh_sach (GIẢI NGÂN/CẦN THÊM) → sổ giả lập
            → hồ sơ DN (vĩ mô thuận/nghịch) → nhắc
   [V3] intel: Candidate → Watchlist ≤10 → Ready ⊆ WL → sổ intel + lịch sử review ; learning_curve
   ─► state về port-data (git push) ; bundle + trang lên KV (port/bundle, port/html, port/page/*)
```

## 2. Kết quả theo 10 lăng kính

1. **Nguồn / as-of**: build đọc `index.html` công bố trên `main` của nguyensoninvest — đúng nguyên tắc chỉ đọc. Nhưng
   (a) workflow_run chạy cả khi daily thất bại (P0-O1, đã sửa); (b) không có kiểm tra asof cũ (V3 thêm `kiem_du_lieu`,
   asof > 4 ngày → khóa READY); (c) thiếu cache thì tự lùi về dữ liệu trang mà không chặn danh sách giải ngân (P0-D1).
2. **Kỳ/loại BCTC**: luồng cơ bản dùng quý từ phiên sau ngày công bố (07/11) — đúng, không nhìn trước. Hồ sơ/luận điểm
   còn ghi Q2/26 khi Q3/26 đã có (P1-T2).
3. **Công thức/đơn vị/NaN**: `ly_do` rỗng do ngưỡng tuyệt đối (P1-L1, đã sửa); `gia0` sổ pool theo đồng (21.300)
   nhưng sổ dự đoán theo nghìn (74,0) (P2-U1); P/E trung vị bị kéo bởi năm lợi nhuận đáy (MWG: P/E 499 ở Q4/23) — V3 lọc 0<P/E<200.
4. **Kinh tế ngành**: pool/loc_quy dùng một thang cho mọi ngành (trừ không xét CFO cho tài chính). Ngân hàng không có
   NIM/CASA/NPL/LLR trong dữ liệu; BĐS không có presales/người mua trả trước (P1-S1). V3: mô hình theo 5 nhóm ngành, chỉ
   tiêu thiếu được liệt kê rõ là SOURCE_PENDING thay vì ngầm bỏ qua.
5. **Chất lượng lợi nhuận & dòng tiền**: pool thưởng 10 điểm "lợi nhuận sắp hồi" khi LN quý GIẢM (P1-T3) — ngược mục tiêu
   tăng trưởng thực. V3 phân loại TĂNG TRƯỞNG THỰC / PHỤC HỒI CHU KỲ / LÃI BẤT THƯỜNG / SUY GIẢM / TĂNG CHƯA CHẮC.
   Ví dụ thật: MWG LN 4 quý +92% nhưng tiền KD 12 tháng / LN = 0,22 → "TĂNG CHƯA CHẮC — lãi chưa thành tiền".
6. **Chọn mẫu / sống sót / leakage**: mọi chạy lùi dùng vũ trụ = mã đang thanh khoản hôm nay (~170 mã) → thiên lệch sống
   sót (P1-L4, đã được hệ tự ghi chú nhưng chưa sửa). Leakage: BCTC theo `avail`, nhãn bỏ phần chồng năm thử — đạt.
7. **Dự báo ngoài mẫu** (số thật):
   - Thang pool đang dùng: IC 60 phiên −0,040 trên 5 năm chưa thấy, âm 3/5 năm (2022 −0,119, 2024 −0,068, 2026 −0,115) (P0-M1).
   - Lọc quý TOP110: top 10 thua cả rổ −7,4 điểm %/60 phiên (t −6,07), âm cả 8 năm; phần "rẻ so với chính nó" IC −0,27 (t −10,6) (P0-M2).
   - Nhận định hằng ngày live (v1, 21/10–04/11, 11 ngày đã chấm 5 phiên, ~179 mã/ngày): IC TB −0,139 (KTC95 −0,203…−0,075),
     top 30% sau phí −1,59%/5 phiên. Nhãn 5 phiên chồng nhau nên t phóng đại, nhưng chiều âm nhất quán 10/11 ngày (P1-L2).
   - Sổ dự đoán 4 nguồn, 20 phiên: port 5/11 đúng (KTC95 21–72%), bot 4/6, tin 2/5, daily 5/8 — chưa nguồn nào đủ 30 mẫu.
8. **UX/UI**: trang `/port` cũ 2 tab + 6 tab con, nặng bảng; không có Watchlist ≤10 / Ready, không có learning curve thật,
   không hiện cảnh báo thang pool IC âm (P1-U2). V3: 2 trang mới (§4).
9. **Giải ngân & giới hạn**: mâu thuẫn phiên bản luật (P0-R1, cần anh Sơn quyết, KHÔNG sửa).
10. **Vận hành / versioning / rollback**: chạy 2–4 lần/ngày (workflow_run nhiều lượt + 18h17 + push) nhưng idempotent theo asof
    (đã kiểm). Tự đổi trọng số có lịch sử + cooldown 28 ngày + rollback bằng xóa file — đạt. Champion được so in-sample (P1-L3).
    Trang lên KV từ `main` → không có preview/canary (P2-O3).

## 3. Sổ issue

Trạng thái: FIXED (đã sửa trên nhánh `claude/determined-dijkstra-eyo426`, chưa merge) · MITIGATED (V3 chặn ở lớp mới,
luật cũ giữ nguyên) · OPEN · DECISION_NEEDED (đụng luật/trọng số đã được anh Sơn chốt — không tự sửa).

| ID | Mức | Vị trí | Bằng chứng | Hậu quả | Sửa đề xuất | Phép thử nghiệm thu | Trạng thái |
|---|---|---|---|---|---|---|---|
| P0-O1 | P0 | `.github/workflows/port.yml` `on.workflow_run.types:[completed]` | Không có điều kiện `conclusion` | Daily lỗi vẫn chạy port, chấm/ghi sổ trên trang chưa cập nhật mà không báo | `if: github.event_name != 'workflow_run' \|\| …conclusion == 'success'` | daily lỗi → job port `skipped`; lịch 18h17 vẫn chạy | FIXED |
| P0-D1 | P0 | `vong_moi._funda_rows/_port_gia`, `danh_sach.lap` | Offline: `bon_dk` không đo được b/d, `nguon_moi` ghi "trang web (12 quý…)" nhưng danh sách vẫn lập | Thiếu cache → kết luận giải ngân trên dữ liệu thiếu, chỉ ghi chú | Lớp V3 `kiem_du_lieu` → READY = 0, banner đỏ | `test_du_lieu_thieu_hoac_cu_khoa_ready` | MITIGATED (danh_sach cũ chưa chặn — DECISION_NEEDED) |
| P0-M1 | P0 | `pool.py THANG` + `state/pool_hoc.json` | IC 60p bộ đang dùng −0,040 (5 năm chưa thấy), top hơn VNI −1,0%/60p | Pool tuần (đầu vào danh sách giải ngân) xếp hạng ngược trong backtest; hệ không có luật hạ cấp khi IC < 0 | (1) hiện cảnh báo; (2) đề xuất luật: champion IC OOS < 0 hai kỳ liền → chỉ dùng làm lọc loại cứng, không xếp hạng; (3) xét thang chất lượng | anh Sơn duyệt; walk-forward IC > 0 ≥ 3/5 năm | MITIGATED (V3 không dùng điểm pool để xếp Watchlist; Mission Control cảnh báo) · DECISION_NEEDED |
| P0-M2 | P0 | `pool.phan_goc` (thap 25, dinh_gia 15), `loc_quy` | IC "rẻ so với chính nó" −0,27/60p, −0,19/120p, −0,09/250p | 40/100 điểm pool thưởng đặc trưng có IC âm ở mọi kỳ hạn đo được | Không cộng điểm định giá rẻ; dùng làm bối cảnh "giá ngầm trả gì" | test V3 `chat_luong` không có thành phần định giá | MITIGATED trong V3 · DECISION_NEEDED cho pool |
| P0-R1 | P0 | `giai_ngan.py` vs `sim.py`/`danh_sach.py` vs README | giai_ngan: 8 mã × 12,5%, mở mới chỉ khi VNI ≤ −10% so đỉnh, ≤ 2 mã/20 phiên, ngừng mua −7% (R40, 15/10). sim: 10 mã, trần mã 15%, ngành 30%, tổng 90%, đợt 40/30/30, cờ −10%, KHÔNG có cổng VNI/nhịp (24–28/10). README R38: ≤ 20%/mã, 3 đợt 1/3. Sổ giả lập mở 6 mã ngày 16/10 (VNI cách đỉnh 10%) và 5 mã ngày 29/10 (VNI cách đỉnh 8% — dưới ngưỡng R40) → 11 lệnh mở/10 phiên, R40 cho tối đa 2 mã/20 phiên | Trang hiện 2 bộ luật khác nhau; không rõ bộ nào là luật hiện hành → không kiểm được "điều kiện giải ngân" | Anh Sơn xác nhận một bộ; ghi `LUAT_HIEN_HANH` duy nhất + test so khớp | một test đọc cả 3 nơi và so khớp | DECISION_NEEDED (không sửa) |
| P0-H1 | P0 | `port-data/port/ho_so/*` | 110/111 NEEDS_REWRITE; 101 hồ sơ tự ghi "kiến thức nền — cần đối chiếu"; 13 hồ sơ NH dẫn nguồn của mã khác | Hồ sơ không đủ làm bằng chứng cho Watchlist | Xem AUDIT_HO_SO.md | scanner `tools/audit_ho_so.py` | OPEN (V3 hạ mức bằng chứng, chặn READY qua P1 PROFILE_QA → EV ≤ C) |
| P1-L1 | P1 | `nhan_dinh.ly_do` | Ngưỡng 0,03 tuyệt đối; trọng số ridge ~0,001–0,03 → 111 dòng port ngày 11/11 phần lớn `ly_do: []` | Trang mất phần "vì sao" của nhận định | Ngưỡng tương đối 10% đóng góp lớn nhất | `test_ly_do_khong_rong_voi_trong_so_thang_nho` | FIXED |
| P1-L2 | P1 | sổ nhận định live | IC 5p TB −0,139 (11 ngày, v1) | v1 xếp ngược live; đã thay bằng ridge 06/11 — chưa có ngày nào của ridge được chấm | Learning curve hiển thị theo phiên bản; đánh giá lại sau ≥ 10 ngày chấm | Mission Control "Sổ mô hình" có live trước/sau | OPEN (đang đo) |
| P1-L3 | P1 | `nhan_dinh.hoc` | `dang_dung` được chấm trên các năm mà champion (luyện toàn bộ mẫu) đã thấy | So champion–challenger thiên về giữ champion; không đo được champion OOS | Lưu champion theo ngày áp + chỉ chấm trên dữ liệu sau `ngay_ap` | test so champion chỉ trên mẫu sau ngày áp | OPEN |
| P1-L4 | P1 | `xuat_gia.py` / mọi chạy lùi | Vũ trụ = mã thanh khoản hiện tại | Thiên lệch sống sót | Lưu danh sách vũ trụ theo ngày (point-in-time) | so IC trước/sau khi thêm mã hủy niêm yết | OPEN |
| P1-L5 | P1 | `hoc.cham_du_doan`, sổ bất đồng | Không trừ phí | Alpha phóng đại ~0,4%/lượt | Sổ intel V3 trừ 0,40% khứ hồi | `test_cham_so_khong_nhin_truoc` | MITIGATED (sổ cũ giữ nguyên để không sửa lịch sử) |
| P1-L6 | P1 | `so_pool.json`, `so_loc_quy.json` | Dòng không lưu phiên bản thang/đặc trưng | Đổi thang sẽ trộn kết quả 2 phiên bản | Thêm `thang`/`hash` vào dòng mới | — | OPEN (sổ intel V3 có `mo_hinh`, `thesis_version`, đặc trưng) |
| P1-T1 | P1 | `luan_diem/*.json` | 66 chỗ máy ngược chiều chưa trả lời; `vo_hieu_gia` 0/111; `the_catalyst` 2/111 | Không có giá vô hiệu đo được; catalyst không đo được | Bổ sung khi review quý (ưu tiên WL) | issue MACHINE_DISSENT/NO_INVALIDATION trong V3 | OPEN |
| P1-T2 | P1 | luận điểm CTG, VCB, HPG… | `quy_bctc: Q2/26`, dữ liệu đã có Q3/26 | Luận điểm chưa đối chiếu quý mới | V3: NEEDS_EVIDENCE (trừ khi `quy_tu_dong` tự gia hạn) | `test_bao_cao_tre_luan_diem_cu_can_bang_chung` | MITIGATED |
| P1-T3 | P1 | `pool.phan_goc ln_hoi` | LN quý giảm + doanh thu giữ → 10 điểm | Thưởng suy giảm lợi nhuận | Bỏ khỏi xếp hạng, giữ làm cờ "cần đọc BCTC" | — | DECISION_NEEDED |
| P1-S1 | P1 | dữ liệu | Không có NIM/CASA/NPL/LLR, presales, capex, nợ ròng trong DATA | Không chấm được bản chất ngành | Lấy từ `funda_raw2.json` (Vietcap: isb*, bs*) ở bước sau; hiện liệt kê SOURCE_PENDING | — | OPEN |
| P1-U2 | P1 | `trang_port.html` | 2 tab, nhiều bảng; không có WL/Ready/learning thật | Khó ra quyết định | `/port/mission`, `/port/hanh-trinh` | Playwright desktop/mobile | FIXED (trang mới, trang cũ giữ) |
| P2-U1 | P2 | `so_pool.gia0` vs `so_du_doan.gia0` | 21.300 vs 74,0 | Dễ nhầm khi ghép sổ | Chuẩn hóa đơn vị nghìn đồng | — | OPEN |
| P2-O3 | P2 | `build.kv_put` | Trang lên KV từ main | Không có preview | Đường `/port/mission` mới song song làm preview sau merge | — | MITIGATED |
| P2-O4 | P2 | `tests/*.py` | Nhiều test là script `sys.exit` → `pytest tests` bị INTERNALERROR | Dễ bỏ sót | Gọi test port bằng danh sách như tests.yml | — | OPEN |
| P2-R2 | P2 | `port/README.md` | Còn mô tả "5 tab", T1/T2 đã bỏ | Tài liệu lệch mã | Cập nhật README khi merge | — | OPEN |

## 4. Đã làm (mã)

- `port/intel.py` — phễu Universe → Candidate → Watchlist ≤ 10 → Ready ⊆ WL, mỗi mã có WHY_IN, WHY_NOT_READY, INVALIDATION,
  NEXT_CHECKPOINT, EVIDENCE_LEVEL (A–D), THESIS_VERSION (ngày + sha1), ASOF, đường nguồn; chất lượng theo 5 nhóm ngành
  (EXPERIMENTAL); review luận điểm (THESIS_INTACT/STRENGTHENED/WEAKENED/INVALIDATED/NEEDS_EVIDENCE) có lịch sử chỉ-ghi-thêm;
  sổ intel bất biến khóa `(asof, mã, mô hình)`; bất biến bằng `assert`.
- `port/learning_curve.py` — learning curve chỉ từ sổ thật (§ LEARNING_EVALUATION.md).
- `port/build.py` — gắn V3 trong try/except; chạy QA hồ sơ; đẩy `port/page/mission(+/data)` và `port/page/hanh-trinh`.
- `port/nhan_dinh.py` — sửa P1-L1. `.github/workflows/port.yml` — sửa P0-O1. `tests.yml` — thêm test V3.
- Kết quả trên dữ liệu thật (offline, asof 11/11): Universe 110 · Candidate 62 · Watchlist 10 (CTG, HPG, MBB, VNM, VCB, MWG,
  HHV, FPT, IDC, BID) · **READY 0** (offline: thiếu cache → P0 DATA; cả khi đủ dữ liệu, 0 mã nằm trong GIẢI NGÂN của luật hiện hành).

## 5. Bằng chứng không ảnh hưởng PROD

- `git diff 211fbd9..HEAD --stat` chỉ chạm `port/*`, `tests/test_port_intel_v3.py`, `.github/workflows/port.yml`,
  `.github/workflows/tests.yml`, `NSI_PORT_INTELLIGENCE_V3/*`. Không file PROD (`engine2.py`, `produce2.py`, `publish.py`,
  `allocator.py`, `exit_rules.py`, `site/*`, `daily.yml`) nào đổi. Không ghi vào nguyensoninvest/nsi-tin.
- Chưa merge vào `main` → workflow "Lọc port" vẫn chạy mã cũ; không có gì lên KV/live.
- Luật giải ngân (`danh_sach.py`, `giai_ngan.py`, `sim.py`) và trọng số (pool, nhận định) không đổi. 91/91 test port cũ + mới đạt.
- Test `test_v3_khong_dung_file_prod` khóa việc lớp V3 import/ghi module PROD.

## 6. Rollback

Chưa merge: không cần. Sau merge: `git revert <sha>` trên main. Dữ liệu mới V3 chỉ là file state thêm
(`state/so_intel.json`, `state/lich_su_review.json`) — xóa được không ảnh hưởng phần cũ. Trang mới nằm ở khóa KV riêng
(`port/page/mission*`, `port/page/hanh-trinh`), trang `/port` và `/port/ho-so` cũ không đổi.

---

## 7. Audit lại phiên 2 (12/11/2026, model Fable 5.2) — kiểm chứng bàn giao và phát hiện mới

Cách làm: không tin tóm tắt; clone lại `nsi-bot` (nhánh này @ `9874b49`), `port-data@5e296a8`, `nguyensoninvest`, `nsi-tin`,
chạy lại toàn bộ rồi mới đọc tài liệu.

### 7.1 Những gì bàn giao nói và kết quả kiểm chứng

| Điều bàn giao nói | Kiểm chứng | Kết quả |
|---|---|---|
| 92/92 test port | chạy lại đúng lệnh trong `tests.yml` | ĐÚNG — 92 passed |
| Phễu 110 → 62 → WL 10 (CTG, HPG, MBB, VNM, VCB, MWG, HHV, FPT, IDC, BID) → READY 0 | chạy `port/build.py` offline trên port-data thật | ĐÚNG — trùng từng mã, từng trạng thái review |
| Idempotent | chạy 2 lần liên tiếp, `diff -r port/state` | ĐÚNG — không khác file nào |
| Không file PROD nào đổi | `git diff 211fbd9..HEAD --stat` ngoài `port/`, `tests/test_port_intel_v3.py`, `NSI_PORT_INTELLIGENCE_V3/` | ĐÚNG — chỉ còn `port.yml` (+4 dòng) và `tests.yml` (1 dòng) |
| Playwright desktop/mobile 0 lỗi, 2 trang mới | chạy lại `t_mission.js`, `t_ht.js` với gói dữ liệu vừa dựng | ĐÚNG — `errs: []`, không tràn ngang, tìm/lọc/so sánh/drawer đạt |
| `node tests/test_trang_port.mjs` đạt | chạy lại | ĐÚNG |
| "Mạng chặn mekongasean.vn" | WebFetch | KHÔNG CÒN ĐÚNG ở phiên này — đọc được toàn văn (xem AUDIT_HO_SO §10) |
| Next step 1: "chạy workflow trên nhánh bằng workflow_dispatch với ref nhánh để có bundle CI thật" | đọc `port.yml` | **SAI** — bước checkout ghi cứng `ref: main`; chọn nhánh khi bấm Run chỉ đổi file workflow, mã chạy vẫn là `main`. Muốn có bundle V3 thật phải merge (hoặc tạm sửa `ref`) — xem P1-O5 |
| "Proxy chặn artifact/blob" | `gh api …/actions/caches` | ĐÚNG — API Actions bị chặn; không lấy được cache `bctc-`/`port-gia-` |

### 7.2 Phát hiện mới (bàn giao chưa có)

| ID | Mức | Vị trí | Bằng chứng | Hậu quả | Xử lý | Trạng thái |
|---|---|---|---|---|---|---|
| P1-L7 | P1 | `intel.cham_so` (và mọi sổ dùng `state/gia.json`: `so_du_doan`, `so_bat_dong`, mốc giá luận điểm) | `build.snapshot` chụp `lookup.price` (giá đóng cửa thô) mỗi lượt chạy; `gia0` đóng băng lúc ghi | (a) qua ngày chia cổ tức/thưởng/tách, giá thô tụt → sổ ghi lỗ giả; (b) ngày workflow không chạy thì thiếu ảnh → "n phiên" đếm thiếu. Với kỳ 60–250 phiên của sổ intel, sai số đủ đảo kết luận | Sổ intel: chấm bằng giá ĐIỀU CHỈNH trên lịch thật khi có `port_gia.npz`; không có thì lùi về ảnh chụp và gắn nhãn "độ tin cậy thấp" (`nguon_cham`). 2 test mới | FIXED cho sổ intel · OPEN cho 3 sổ cũ (không tự sửa để không đổi lịch sử chấm — cần anh Sơn quyết) |
| P2-L8 | P2 | `learning_curve.chay_lui` | `ic_cu=ph.get('ic_moi') and ph.get('ic_cu')` — khi `ic_moi` rỗng thì mất luôn `ic_cu` | Trang không hiện IC thang đang dùng đúng lúc cần cảnh báo | Lấy thẳng `ic_cu` + test | FIXED |
| P2-L9 | P2 | `learning_curve.so_mo_hinh` | dòng lịch sử thiếu `ngay_ap` → so sánh chuỗi với `None` → TypeError, cả khối learning mất (bị try/except nuốt) | Mission Control trống phần học | Bỏ qua dòng thiếu ngày + test | FIXED |
| P1-O5 | P1 | `port.yml` bước "Mã nguồn (main)" | `ref: main` ghi cứng | Không có cách chạy thử nhánh trên CI với cache thật trước khi merge → mọi thay đổi port chỉ được thử offline (thiếu BCTC từng dòng + giá dài) | Đề xuất: `ref: ${{ github.event_name == 'workflow_dispatch' && github.ref_name || 'main' }}` **và** bỏ đẩy KV + ghi port-data khi ref ≠ main | DECISION_NEEDED (đụng đường ghi KV/port-data → không tự sửa) |
| P1-T4 | P1 | `intel.review_quy` | `quy_tu_dong = tu_gia_han` làm tắt NEEDS_EVIDENCE: máy tự gia hạn (không ai đọc BCTC) vẫn có thể lên mức bằng chứng B | Trên CI (có `funda_raw2`) một mã có thể READY mà chưa ai đối chiếu quý mới. Hiện bị chặn gián tiếp vì 110/111 hồ sơ chưa QA_PASS — nhưng đó là may, không phải thiết kế | Thêm issue P1 `AUTO_EXTENDED` khi máy tự gia hạn mà `quy_bctc` còn cũ → bằng chứng ≤ C, không READY. Chỉ siết trong lớp V3, không đụng luật giải ngân. Test `test_tu_gia_han_khong_thay_nguoi_review` | FIXED |
| P2-D2 | P2 | `intel.kiem_du_lieu` | ngưỡng 4 ngày lịch | Kỳ nghỉ Tết (≥ 5 ngày) khóa mọi READY dù dữ liệu là phiên mới nhất | Đếm theo phiên giao dịch thay vì ngày lịch | OPEN (an toàn theo hướng chặt — không gấp) |
| P2-S2 | P2 | `chat_luong` cho ngân hàng | CTG 100/100 dù không có NIM/CASA/nợ nhóm 2 | Điểm tuyệt đối trên dữ liệu thiếu chỉ tiêu ngành dễ bị đọc là "hoàn hảo" | `do_phu` đã ghi "x/4 chỉ tiêu"; nên hiện thêm số chỉ tiêu ngành còn thiếu ngay cạnh điểm | OPEN (UI) |

### 7.3 Kiểm định điểm chất lượng (EXACT NEXT STEP 2) — đã viết, CHƯA có kết quả thật

`research/r52_intel_wf.py` + `tests/test_r52_intel_wf.py` (7 test, dữ liệu tổng hợp). Chi tiết ở LEARNING_EVALUATION §7.
Chưa chạy được trên dữ liệu thật: phiên cloud không có `fa.npz`/`funda_raw2.json` và không gọi được API Actions.
Cách chạy: Actions → "Nghiên cứu" → Run workflow → Branch `claude/determined-dijkstra-eyo426` → script `r52_intel_wf.py`
(workflow này checkout đúng nhánh được chọn; không ghi gì ra ngoài artifact `nghien-cuu`).

### 7.4 Bằng chứng không ảnh hưởng PROD (phiên 2)
Thêm so với §5: `research/r52_intel_wf.py`, `tests/test_r52_intel_wf.py`, `research.yml` (chỉ thêm 1 đường artifact),
`tests.yml` (thêm 1 file test). Không đổi `danh_sach.py`, `giai_ngan.py`, `sim.py`, thang pool, trọng số nhận định, bất kỳ
file PROD nào. Không ghi port-data / nguyensoninvest / nsi-tin / KV. Chưa merge, chưa deploy.


---

## 8. Phiên 5 (14/11/2026, Fable 5.2) — các việc logic đã làm

| ID | Việc | Cách làm | Test | Trạng thái |
|---|---|---|---|---|
| P0-H1 (một phần) | Nối sổ bằng chứng hồ sơ v2 vào lớp V3 | `port/ho_so_v2.py`: mã có file v2 → QA lấy từ v2. Máy chỉ HẠ: QA_PASS cần file ghi QA_PASS + người duyệt là người + ≥ 8 số VERIFIED từ BCTC gốc có trang + có số kỳ mới nhất + không SOURCE_PENDING + mâu thuẫn nguồn đã đóng + văn xuôi đã đối chiếu. Tắt: `intel.DUNG_HO_SO_V2 = False`. port-data không bị đụng | 5 test (`test_v2_*`, `test_intel_dung_v2_*`) | FIXED — hiện 0 mã QA_PASS (đúng) |
| P1-O5 | Thử nhánh trên dữ liệu thật trước khi merge | Workflow MỚI `port_thu.yml` (chỉ bấm tay, quyền chỉ đọc, không secret, không ghi KV/port-data, không chuông). `port.yml` live KHÔNG sửa | `test_port_thu_chi_doc` | FIXED |
| P1-L7 (3 sổ cũ) | Đo lệch giá thô vs điều chỉnh | `learning_curve.doi_chieu_gia_tho` — CHỈ ĐO, không sửa sổ: số dòng lệch > 2 điểm %, số dòng đổi đúng/sai, số dòng "phiên thứ n" sai. Cần `port_gia.npz` → chạy bằng `port_thu.yml` | `test_doi_chieu_gia_tho_do_dung_va_khong_sua_so` | ĐO ĐƯỢC · chấm lại lịch sử vẫn DECISION_NEEDED (sau khi có số đo) |
| CTG mâu thuẫn nợ xấu | 1,2% vs 2,89% | Đóng bằng BCTC gốc tr.37: 25.781.262 / 2.141.457.799 = 1,204% | idempotent | CLOSED |

Vẫn DECISION_NEEDED (đổi luật giải ngân / chấm pool → không tự làm): P0-R1, P0-M1, P0-M2, P1-T3, P0-D1.

### 8.1 Bốn quyết định của anh Sơn (14/11/2026) — đã thi hành

| ID | Quyết định | Thi hành | Test | Quay lại |
|---|---|---|---|---|
| P0-R1 | Luật hiện hành = bộ 24–28/10 | MỚI `port/luat.py` (đọc số thẳng từ sim/danh_sach, không có ngưỡng riêng) → `bundle.luat_hien_hanh` + `lech`; trường tính theo R38/R40 (`giai_ngan`, `luot`, `nhiet`) gắn `hieu_luc=False` (không trang nào hiển thị chúng); docstring `giai_ngan.py` ghi rõ; trang /port hiện tên luật | `test_luat_hien_hanh_mot_nguon` | — |
| P0-M1, P0-M2, P1-T3 | Pool chỉ lọc, không xếp hạng bằng điểm | `pool.XEP_HANG_BANG_DIEM = False`: chọn 25 mã riêng và sắp bảng theo độ chặt nền 30 phiên (tiêu chí danh_sach.py dùng từ 28/10); luật loại cứng giữ nguyên; điểm vẫn tính để đo; vòng học pool không tự đổi thang | `test_pool_chi_loc_khong_xep_hang_bang_diem` | đổi thành `True` |
| P0-D1 | Thiếu dữ liệu → chặn, giữ bản cũ | `danh_sach.chan_thieu_du_lieu`: thiếu `funda_raw2` hoặc `port_gia.npz` → mọi `duoc_mua = False` kèm lý do; mã đang cầm giữ; bản đủ gần nhất lưu `state/danh_sach_du.json` chỉ để xem; trang /port hiện khung đỏ | `test_chan_danh_sach_khi_thieu_du_lieu` | `CHAN_KHI_THIEU_DU_LIEU = False` |
| Công thức B | Chốt chính thức | Bỏ chữ "tạm", gỡ phương án C; giữ `uu_tien_a` và công tắc về A | `test_cong_thuc_B_chinh_thuc` | `CONG_THUC_UU_TIEN = 'A'` |

Tác động đã đo (build offline, state live 13/11): WATCHLIST không đổi, READY 0; sổ giả lập không phát sinh lệnh; pool tuần W46 không đổi
(pool chốt theo tuần → thành phần 25 mã riêng sẽ đổi theo độ chặt nền từ lần chốt tuần kế, có chuông vào/ra). Trên CI đủ cache thì việc
chặn không kích hoạt. **Lưu ý:** nhánh port-data có bản `port.yml` riêng cho trigger push — không sửa ở phiên này.
Còn mở: P0-H1 (hồ sơ: 0/10 QA_PASS — cần người duyệt), P1-L7 chấm lại 3 sổ cũ (chờ số đo), P1-L2/L3/L4/L6, P1-T1/T2, P1-S1, P2-*.
