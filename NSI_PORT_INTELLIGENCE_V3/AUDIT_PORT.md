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
