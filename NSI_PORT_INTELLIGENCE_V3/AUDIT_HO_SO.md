# Kiểm định chất lượng hồ sơ doanh nghiệp (AUDIT_HO_SO)

Ngày kiểm: 2026-11-12 · Quý BCTC mới nhất dùng làm mốc: **Q3/26**
Dữ liệu: nhánh `port-data` (`/home/user/port-data/port/`), chỉ đọc, không sửa gì.
Scanner: `NSI_PORT_INTELLIGENCE_V3/tools/audit_ho_so.py` (chỉ thư viện chuẩn).
Kết quả máy: `NSI_PORT_INTELLIGENCE_V3/data/audit_ho_so_result.json`.

```
python3 -I NSI_PORT_INTELLIGENCE_V3/tools/audit_ho_so.py /home/user/port-data \
        NSI_PORT_INTELLIGENCE_V3/data/audit_ho_so_result.json [--asof 2026-11-12] [--quy-moi Q3/26]
```

> Giới hạn: scanner **không đối chiếu số liệu với tài liệu gốc**. Nó chỉ đo cấu trúc, độ dài, từ khoá đặc thù ngành,
> kỳ/nguồn được khai, trùng lặp và độ mới. Không có con số nào trong báo cáo này được đánh dấu "đã kiểm chứng".
> Mọi nhãn nguồn bên dưới là nhãn **khai báo** (declared), không phải VERIFIED.

---

## 1. Kết quả tổng hợp (số thật từ lần chạy)

| Chỉ số | Số |
|---|---|
| File trong `port/ho_so/*.json` | 112 (111 hồ sơ mã + `vi_mo_vn.json` là sổ vĩ mô, không phải hồ sơ) |
| **EXISTING** (hồ sơ có `ma`) | **111** |
| File ngành `ho_so/nganh/*.json` | 27 (đủ cho mọi `nganh_slug` đang dùng) |
| File luận điểm `luan_diem/*.json` | 111 (khớp 1–1 với hồ sơ; theo_doi 53 · loai 49 · nghien_cuu 6 · trong_port 3) |

**Trạng thái QA (một nhãn/hồ sơ, lấy cổng trượt đầu tiên theo thứ tự C → E → T):**

| Trạng thái | Số hồ sơ |
|---|---|
| **NEEDS_REWRITE** | **110** |
| **NEEDS_EVIDENCE** | **0** (là nhãn chính) |
| **STALE** | **0** (là nhãn chính) |
| **QA_PASS** | **1** (CTR) |

Vì nhãn chính che các lỗi phía sau, đây là số hồ sơ **trượt từng cổng độc lập**:

| Cổng | Trượt |
|---|---|
| C — nội dung (→ NEEDS_REWRITE) | 110 / 111 |
| E — bằng chứng (→ NEEDS_EVIDENCE) | 110 / 111 |
| T — độ mới (→ STALE) | 110 / 111 (104 hồ sơ `quy = Q2/26`, 6 hồ sơ `quy = null`) |

Kiểm độ nhạy: nếu bỏ hẳn ngưỡng độ dài, vẫn còn 106 NEEDS_REWRITE, 4 NEEDS_EVIDENCE (HHV, KBC, VNM, VRE), 1 QA_PASS.
Tức là kết luận không phụ thuộc vào việc chọn ngưỡng độ dài.

Lưu ý về CTR (QA_PASS duy nhất): chỉ đạt rubric **v1**. CTR vẫn thiếu toàn bộ trường v2 (lợi thế cạnh tranh, hành trình,
dự án/công suất, bảng số có trạng thái, catalyst, vô hiệu, ngày rà soát); luận điểm CTR không có `the_catalyst`, nguồn
gồm 1 nguồn báo chí có ngày + 1 nguồn nội bộ ("Luận điểm CTR (Claude 10/2026)"). Theo yêu cầu v2: **0/111 hồ sơ đạt**.

## 2. Rubric (cơ học, tham số in trong `meta.tham_so` của file kết quả)

| Mã | Cổng | Kiểm tra | Ngưỡng |
|---|---|---|---|
| C1 | Nội dung | Có đủ `lam_gi`, `tien_tu_dau`, `chuoi_gia_tri.{dau_vao,dau_ra,vi_tri,khac_doi_thu}`, `vi_mo_xuong`, `vi_mo_nguoc` | không trống |
| C2 | Nội dung | Độ dài tối thiểu (ký tự) | lam_gi 200 · tien_tu_dau 120 · vi_mo_xuong 150 · vi_mo_nguoc 80 · dau_vao/dau_ra/vi_tri 40 · khac_doi_thu 80 |
| C3 | Nội dung | `bien` ≥ 2 biến, mỗi biến có `kenh` ≥ 20 ký tự và `tre`; `nganh_slug` có file ngành | — |
| C4 | Nội dung | Không dùng câu dẫn chiếu thay nội dung ("Như PLX.", "Như cả ngành: …" ngắn) | < 60 ký tự → trượt |
| C5 | Nội dung | **Đặc thù ngành**: số nhóm từ khoá đạt + nhóm bắt buộc. VD ngân hàng: NIM/biên lãi ròng, nợ xấu/NPL, CASA/không kỳ hạn/huy động/chi phí vốn, trích lập/bao phủ/CAR (đủ 4). Chứng khoán: margin/ký quỹ + FVTPL/tự doanh bắt buộc. BĐS nhà ở: bán hàng/mở bán + bàn giao + quỹ đất bắt buộc, 4/5 nhóm (thêm người mua trả trước/tồn kho, pháp lý). Sản xuất (thép, hoá chất, cao su, VLXD, thiết bị điện, dệt may, thực phẩm, sữa, chăn nuôi, thuỷ sản, dược, ô tô, dầu khí): công suất/sản lượng, capex/mở rộng, **biên gộp/giá vốn (bắt buộc)**, giá bán — 3/4. Có luật riêng cho KCN, BĐS cho thuê, bảo hiểm, điện, xây dựng, bán lẻ, cảng, hạ tầng GT, hàng không, công nghệ, trang sức | xem `SECTOR_RULES` |
| C6 | Nội dung | **Chất lượng tài chính**: dòng tiền · nợ vay/đòn bẩy (tài chính: CAR/vốn) · chất lượng lợi nhuận (một lần, không đều, thu nhập khác…) · sở hữu/cổ đông | ≥ 3/4 nhóm |
| C7 | Nội dung | Tỉ lệ văn bản nằm trong cụm câu trùng ≥ 3 mã (shingle 3 từ, Jaccard ≥ 0,70, union-find) | ≤ 30% |
| E1 | Bằng chứng | `nguon` có ít nhất 1 mục có kỳ/ngày; có ít nhất 1 nguồn **bên ngoài** (BCTC/công bố/báo/CTCK) kèm ngày | bắt buộc |
| E2 | Bằng chứng | Không có nguồn tự nhận "kiến thức nền — cần đối chiếu" (SOURCE_PENDING) | 0 |
| E3 | Bằng chứng | Nguồn không ghi cho mã khác (chuỗi nguồn nêu ≥ 2 mã khác và không nêu mã mình) | 0 |
| E4 | Bằng chứng | Không tự ghi "NSI chưa có số BCTC"; không có lỗi điền khuôn ("không có số%", None, null…) | 0 |
| E5 | Bằng chứng | Câu có số liệu nhưng **không có kỳ** (quý, Qx/yy, 9 tháng, năm, tháng, ngày, cùng kỳ…) | ≤ 1 |
| E6 | Bằng chứng | Câu "hàng đầu / lớn nhất / độc quyền / dẫn đầu…" không có số | ≤ 1 |
| T1 | Độ mới | `quy` đọc được và ≥ Q3/26 | — |
| T2 | Độ mới | `cap_nhat` không cũ quá 45 ngày | — |
| I* | Thông tin | Luận điểm có/không, `kiem_chung`, `vo_hieu`, `the_catalyst`; lệch kỳ hồ sơ–luận điểm; "trộn kỳ"; biến vĩ mô không có trong sổ; trường v2 còn thiếu | không chặn cổng v1 |

QA_PASS = qua C (đặc thù ngành + tài chính + không chép) **và** E (nguồn + kỳ) **và** T. Có JSON không phải là qua.

## 3. Lý do trượt phổ biến (đếm số hồ sơ)

| Lý do | Hồ sơ |
|---|---|
| `quy` = Q2/26, cũ hơn Q3/26 | 104 |
| Nguồn tự nhận "kiến thức nền … cần đối chiếu báo cáo thường niên" | 101 |
| Thiếu nội dung chất lượng tài chính (< 3/4 nhóm) | 83 |
| Không có nguồn bên ngoài kèm ngày (chỉ NSI nội bộ / "kiến thức nền") | 83 |
| `vi_mo_nguoc` < 80 ký tự | 71 |
| `tien_tu_dau` < 120 ký tự | 58 |
| `vi_mo_xuong` < 150 ký tự | 56 |
| > 30% văn bản trùng với ≥ 3 hồ sơ khác | 50 |
| Thiếu nội dung đặc thù ngành | 41 |
| ≥ 2 câu có số nhưng không có kỳ (tổng 157 câu trên 323 câu có số, toàn bộ 111 hồ sơ) | 30 |
| Nguồn ghi cho mã khác | 13 |
| `quy = null` + tự ghi "NSI chưa có số BCTC" | 6 |

Nhóm chất lượng tài chính có mặt (trên 111 hồ sơ): nợ vay 74/78 phi tài chính, CAR/vốn 30/33 tài chính,
**dòng tiền 29**, **sở hữu 35**, **chất lượng lợi nhuận 37**.

## 4. Vấn đề hệ thống (có trích dẫn)

**4.1. 101/111 hồ sơ là bản khuôn mẫu sinh tự động, tự nhận chưa đối chiếu.** Chỉ 10 hồ sơ không có dòng nguồn
"kiến thức nền": CTG, CTR, FPT, HHV, HPG, IDC, MBB, MWG, VCB, VNM (đúng 9 mã đang nghien_cuu/trong_port + CTR).
Hai chuỗi nguồn lặp nhiều nhất: `"kiến thức nền về mô hình kinh doanh, cổ đông — cần đối chiếu báo cáo thường niên"` (83 hồ sơ)
và `"NSI (BCTC, chỉ số Q2/26)"` (77). Loại nguồn khai báo trên toàn bộ 253 dòng `nguon`: INTERNAL (NSI/Claude) 111 ·
PENDING 101 · báo chí 35 · CTCK 3 · công bố DN (không qua báo) 1 · không phân loại 2. **Không có dòng nào có đường dẫn,
số văn bản hay trang.**

**4.2. Nguồn chép sang mã khác.** 18 hồ sơ ngân hàng cùng có dòng
`"tin KQKD 9 tháng 2026 (CafeF, Mekong Asean, Dân trí 10/2026) cho TCB, VPB, SHB, VBB, NVB"`; 13 trong đó không phải 5 mã
này (ACB, BID, EIB, HDB, LPB, MSB, NAB, OCB, SSB, STB, TPB, VAB, VIB). Nguồn của mã khác đang được hiển thị như nguồn của mã
mình (UI in `nguon` nguyên văn ở cuối mục 1).

**4.3. Lệch kỳ / trộn kỳ.** `quy` là nhãn duy nhất cho cả hồ sơ, nhưng nội dung trộn nhiều kỳ:
- HPG (`quy: "Q2/26"`), `tien_tu_dau`: "9 tháng 2026 bán 10,3 triệu tấn (+39%)" cùng với `dau_vao`: "khoảng 98.500 tỷ cuối quý 2/2026".
- 17 hồ sơ `quy` Q2/26 có số của kỳ sau (9 tháng 2026 / tháng 9–10/2026 / Q3/2026): EIB, FPT, HDB, HHV, HPG, LPB, MWG, NAB, NVB, OCB, SHB, SSB, TCB, VAB, VBB, VIB, VPB.
- MWG: luận điểm `quy_bctc = "Q3/26"`, hồ sơ `quy = "Q2/26"`.
- ACB: hồ sơ `lam_gi` "tiền gửi không kỳ hạn khoảng 20,6%" (Q2/2026), luận điểm `chuoi.vi_mo` "tiền gửi không kỳ hạn khoảng 22%" (không ghi kỳ). Hai file hiển thị trên cùng trang, hai số khác nhau, không có kỳ để người đọc phân biệt.

**4.4. Hồ sơ rỗng số liệu (6 mã, `quy = null`).** ACV, DRI, MSR, OIL, VCR, VEA đều có câu "NSI chưa có số BCTC của mã này".
Ví dụ OIL `vi_mo_xuong`: **"Như PLX."** (8 ký tự); `chuoi_gia_tri.vi_tri`: "Hạ nguồn."; VCR `lam_gi`: "Vinaconex – ITC — du lịch nghỉ dưỡng Cát Bà (Cát Bà Amatina). NSI chưa có số BCTC của mã này."
UI vẫn in "(BCTC )" rỗng và vẫn chấm THUẬN/NGHỊCH vĩ mô hằng ngày cho các mã này (`state/so_ho_so.json` có dòng cho cả 111 mã mỗi ngày).

**4.5. Lỗi điền khuôn.** NVB `lam_gi`: "… ROE 2,2%, lợi nhuận 4 quý **không có số%**" — biến trống được ghép thẳng vào câu.

**4.6. Thiếu nội dung đặc thù ngành (41 hồ sơ).** Ví dụ:
- VCB (trong_port) không có NIM/biên lãi ròng ở bất kỳ trường nào.
- FPT (trong_port) không nhắc hợp đồng ký mới/backlog — động lực chính của mảng phần mềm.
- VTZ gắn `nganh_slug: "phan-bon-hoa-chat"` nhưng `lam_gi` là "Nhựa Việt Thành — sản xuất bao bì, sản phẩm nhựa" (phân ngành sai; đạt 1/4 nhóm).
- DXS (môi giới/phân phối) dùng chung câu của chủ đầu tư: `khac_doi_thu` "Doanh nghiệp tầm trung, lợi nhuận phụ thuộc vài dự án nên rủi ro tập trung cao hơn VHM."
- Hầu hết mã sản xuất (thép HSG/NKG, phân bón DCM/DPM, dầu khí PVD/PVS/PLX/BSR, thực phẩm, chăn nuôi…) không có công suất, capex hay chuyển hoá capex → lợi nhuận.

**4.7. Thiếu chất lượng lợi nhuận / dòng tiền / sở hữu (83 hồ sơ).** Ví dụ MWG (trong_port) chỉ đạt 1/4 (có nợ vay; không có
dòng tiền, chất lượng lợi nhuận, sở hữu) trong khi luận điểm MWG ghi "dòng tiền kinh doanh 9 tháng 3.044 tỷ (giảm hơn một nửa)".
Tức là số quan trọng nằm ở luận điểm nhưng hồ sơ không có.

**4.8. Số không kỳ, khẳng định không số.** 157/323 câu có số không ghi kỳ. Ví dụ:
CTG `tien_tu_dau` "ROE 21,8%, cao nhất nhóm quốc doanh"; HPG `vi_mo_xuong` "Lãi suất là chi phí trực tiếp trên gần 100.000 tỷ nợ vay";
HPG `khac_doi_thu` "Thị phần HRC trong nước 40–55% tùy cách tính"; MBB `chuoi_gia_tri.dau_vao` "Tiền gửi không kỳ hạn khoảng 34,6% (top 2 ngành)".
Khẳng định không số: VNM `lam_gi` "Doanh nghiệp sữa lớn nhất Việt Nam…"; FPT `lam_gi` "Tập đoàn công nghệ lớn nhất Việt Nam…";
DXS `lam_gi` "môi giới, phân phối dự án lớn nhất cả nước".

**4.9. Vĩ mô hai chiều quá mỏng.** Trung vị `vi_mo_nguoc` 57 ký tự (71 hồ sơ < 80). Ví dụ chung cho 5 mã xây dựng:
"Hạ tầng là nền cho tăng trưởng dài hạn; ngành xây dựng tạo nhiều việc làm." Không có lượng hoá, không có kênh ngược.

**4.10. Thiếu chỗ cho catalyst / vô hiệu / ngày rà soát trong hồ sơ.** Các trường này chỉ có ở luận điểm, và ở đó:
`the_catalyst` chỉ 2/111 (HHV, MWG); `vo_hieu_gia` > 0 ở **0/111** (mẫu yêu cầu là số để code chấm); `muc_tieu` không rỗng 6/111;
`kiem_chung` có ở 111/111 nhưng thường chỉ 1 mốc. Không file nào có ngày rà soát kế tiếp.

## 5. Cụm chép–dán (số hồ sơ chứa câu gần trùng, Jaccard ≥ 0,70)

50 hồ sơ có > 30% văn bản nằm trong cụm trùng: ngân hàng 18, BĐS nhà ở 11, chứng khoán 10, cảng–logistics 6, xây dựng 5.
51 cụm câu xuất hiện ở ≥ 3 mã; 80 trường trùng **nguyên văn** ở ≥ 2 mã (đầy đủ trong `cum_trung`, `truong_trung_nguyen_van`).

| Cụm | Số mã | Trường | Câu mẫu |
|---|---|---|---|
| Ngân hàng | 19 | vi_mo_xuong | "Như cả ngành: NHNN giao hạn mức tín dụng quyết định quy mô; …" |
| Ngân hàng | 18 | tien_tu_dau | "Thu nhập lãi thuần (cho vay trừ trả lãi tiền gửi) là nguồn chính; cộng phí dịch vụ, bảo hiểm qua ngân hàng…" |
| Ngân hàng | 18 | chuoi_gia_tri.dau_ra | "Khách vay cá nhân, hộ kinh doanh, doanh nghiệp theo định vị riêng của ngân hàng." (nguyên văn) |
| Ngân hàng | 18 | vi_mo_nguoc | "Cho vay của ngân hàng là mạch máu của tăng trưởng tín dụng; …" (nguyên văn) |
| Ngân hàng | 16 | khac_doi_thu | "So với trung vị ngành (22 ngân hàng trong NSI: P/E khoảng 8,2, P/B khoảng 1,25, ROE khoảng 16%): P/E …" (khuôn điền số; số từng mã khác nhau) |
| BĐS nhà ở | 11 | dau_vao, vi_tri, khac_doi_thu, vi_mo_xuong, vi_mo_nguoc | "Quỹ đất, tiền sử dụng đất, nhà thầu, vốn vay." · "Hạ nguồn: chủ đầu tư / phân phối sản phẩm bất động sản." · "Doanh nghiệp tầm trung … rủi ro tập trung cao hơn VHM." |
| Chứng khoán | 10 | gần như mọi trường | "Phí môi giới cạnh tranh gần về 0; khác biệt nằm ở quy mô vốn cho vay ký quỹ…" · "Trung gian tài chính trên thị trường vốn." |
| Cảng–logistics | 6 | dau_vao, dau_ra, vi_tri, vi_mo_* | "Bến bãi, đội tàu hoặc xe, nhiên liệu, nhân công; vốn vay đầu tư tàu, cảng." (GMD, HAH, PVP, PVT, VSC, VTP dùng chung) |
| Xây dựng | 5 | tien_tu_dau, dau_ra, vi_tri, vi_mo_* | "Trung nguồn: biến vốn đầu tư thành công trình." (CDC, CTD, PC1, VCG, VGC) |
| Thuỷ sản | 2 | 6 trường nguyên văn | ANV và VHC giống hệt nhau ở tien_tu_dau, dau_vao, dau_ra, vi_tri, vi_mo_xuong, vi_mo_nguoc |
| Rỗng số | 6 | lam_gi/khac_doi_thu | "NSI chưa có số BCTC của mã này" (ACV, DRI, MSR, OIL, VCR, VEA) |

Kênh truyền dẫn vĩ mô (`bien[].kenh`) cũng chép nguyên văn: "Kinh tế tốt → nợ xấu thấp, cầu vay cao" (19 mã);
"Lãi suất tăng → người mua nhà vay đắt, chi phí vốn dự án tăng" (18 mã). Hệ quả: điểm THUẬN/NGHỊCH của cả nhóm luôn đi cùng nhau, không phân biệt được mã.

## 6. Mã/UI dùng trường nào (đọc `port/ho_so.py`, `port/chung_ho_so.js`)

- `ho_so.py::doc` nạp mọi file có `ma` (bỏ `vi_mo_vn`); `trang_thai` chỉ dùng `bien[].{bien,chieu,kenh,tre}`. Không kiểm schema, không đọc `quy`/`nguon`.
- `chung_ho_so.js::veLamGi` hiển thị `lam_gi`, `tien_tu_dau`, `chuoi_gia_tri.{dau_vao,vi_tri,dau_ra,khac_doi_thu}`, `mo_hinh`, `cap_nhat`, `quy`, `nguon` (nối bằng "; "); `veChuoi` hiển thị `vi_mo_xuong`, `vi_mo_nguoc`. `ten`, `nganh`, `cham_boi` không được dùng ở hai file này.
- Không có trường nào chứa trạng thái bằng chứng từng số → UI không thể hiển thị VERIFIED/SECONDARY/… .
- `state/so_ho_so.json` (1.221 dòng, 11 ngày × 111 mã) ghi `{ngay, ma, dau, diem}` nhưng **không ghi phiên bản/hash hồ sơ** → không truy được trạng thái ngày nào sinh từ nội dung nào.
- Tất cả biến trong `bien` đều có trong sổ vĩ mô (`vi_mo_vn.json` + `state/vi_mo/moi_nhat.json`, cộng `thanh_khoan_ck_vn` do code tự tính) — không có lỗi khoá.

## 7. Khoảng trống schema so với yêu cầu

| Yêu cầu | Schema hiện tại | Khoảng trống |
|---|---|---|
| Làm gì, kiếm tiền thế nào | `lam_gi`, `tien_tu_dau`, `mo_hinh` | Có nhưng mỏng; không có cơ cấu doanh thu/lợi nhuận theo mảng có kỳ |
| Lợi thế cạnh tranh | `chuoi_gia_tri.khac_doi_thu` (văn xuôi) | Không có trường riêng, không có bằng chứng định lượng |
| Chuỗi giá trị | `chuoi_gia_tri.*` + file ngành | Có; phần lớn là câu chung của ngành |
| Lịch sử, dự án, công suất, capex → lợi nhuận | — | **Không có** (`hanh_trinh`, `du_an`) |
| Chất lượng lợi nhuận, dòng tiền thật, nợ, sở hữu, rủi ro TC | rải rác trong văn xuôi | **Không có** trường cấu trúc |
| Vĩ mô ↔ ngành ↔ DN hai chiều | `vi_mo_xuong`, `vi_mo_nguoc`, `bien` | Chiều ngược quá ngắn; `bien` không có độ lớn/ngưỡng |
| Catalyst 12–24 tháng, phản biện, tín hiệu vô hiệu, ngày rà soát | chỉ ở luận điểm (2/111 có catalyst; 0/111 có `vo_hieu_gia`) | **Không có** trong hồ sơ |
| Mỗi số có kỳ, nguồn, trạng thái | `nguon` là list chuỗi cấp hồ sơ; `quy` một nhãn | **Không có** bảng số; không có VERIFIED/SECONDARY/MODEL_ASSUMPTION/SOURCE_PENDING |
| QA / người duyệt | `cham_boi` (không dùng) | Không có kết quả QA, không có người duyệt, không có phiên bản |

## 8. Đề xuất schema hồ sơ v2 (tương thích ngược)

Giữ nguyên mọi khoá cũ (UI và `ho_so.py` không phải đổi). Thêm khoá mới; code cũ bỏ qua khoá lạ. Các giá trị dưới đây là
**chỗ trống minh hoạ** (`null`/`"…"`), không phải số thật.

```json
{
  "schema": 2,
  "ma": "XXX", "ten": "…", "nganh": "…", "nganh_slug": "…", "vi_tri": "…", "mo_hinh": "…",
  "lam_gi": "…", "tien_tu_dau": "…",
  "chuoi_gia_tri": {"dau_vao": "…", "dau_ra": "…", "vi_tri": "…", "khac_doi_thu": "…"},
  "vi_mo_xuong": "…", "vi_mo_nguoc": "…",
  "bien": [{"bien": "ls_huy_dong_vn", "chieu": -1, "kenh": "…", "tre": "1 quý",
            "do_lon": "…", "so_lieu_ref": ["S3"]}],
  "nguon": ["… (giữ để UI cũ hiển thị; sinh tự động từ nguon_ct)"],
  "cap_nhat": "YYYY-MM-DD", "quy": "Q3/26", "cham_boi": "…",

  "co_cau": [{"mang": "…", "ty_trong_dt": "S1", "ty_trong_ln": "S2", "ky": "9T/26"}],
  "loi_the": [{"noi_dung": "…", "bang_chung": ["S4"], "do_ben": "…"}],
  "hanh_trinh": [{"ky": "YYYY hoặc Qx/yy", "su_kien": "…", "tac_dong": "…", "nguon": "N1"}],
  "du_an": [{"ten": "…", "loai": "nha_may|du_an_bds|cang|…", "cong_suat": "S5", "capex": "S6",
             "tien_do": "…", "nam_dong_gop": "…", "dong_gop_ln_uoc": "S7", "nguon": "N2"}],
  "tai_chinh": {
    "chat_luong_ln": {"ln_mot_lan": "S8", "ghi_chu": "…"},
    "dong_tien": {"cfo_ttm": "S9", "cfo_tren_ln": "S10"},
    "no": {"no_vay_vcsh": "S11", "no_ngan_han_ty_le": "S12", "trai_phieu_dao_han_12t": "S13"},
    "rui_ro": ["…"]
  },
  "so_huu": [{"co_dong": "…", "ty_le": "S14", "ky": "…", "nguon": "N3"}],
  "so_lieu": [{"id": "S1", "chi_tieu": "…", "gia_tri": null, "don_vi": "%|tỷ|…", "ky": "Q3/26",
               "nguon": "N1", "trang_thai": "VERIFIED|SECONDARY|MODEL_ASSUMPTION|SOURCE_PENDING",
               "ngay_kiem": "YYYY-MM-DD", "nguoi_kiem": "…"}],
  "nguon_ct": [{"id": "N1", "loai": "BCTC|CBTT|BCTN|DHDCD|BAO_CHI|CTCK|NSI|MO_HINH", "ten": "…",
                "ky": "Q3/26", "ngay": "YYYY-MM-DD", "url_hoac_so_van_ban": "…", "trang": "…"}],
  "catalyst": [{"id": "C1", "noi_dung": "…", "ky_vong_ky": "Q2/27", "chieu": 1,
                "dieu_kien_do": "…", "so_lieu_ref": ["S…"]}],
  "phan_bien": [{"gia_thuyet_nguoc": "…", "bang_chung": ["S…"], "xac_suat_dinh_tinh": "thap|vua|cao"}],
  "vo_hieu": [{"tin_hieu": "…", "chi_tieu": "…", "so_sanh": "<", "nguong": null, "ky": "…"}],
  "review": {"lan_cuoi": "YYYY-MM-DD", "ke_tiep": "YYYY-MM-DD", "ly_do_ke_tiep": "BCTC Q4/26"},
  "qa": {"phien_ban": 1, "trang_thai": "QA_PASS|NEEDS_REWRITE|NEEDS_EVIDENCE|STALE",
         "ly_do": ["…"], "scanner": "audit_ho_so.py", "ngay": "YYYY-MM-DD", "nguoi_duyet": "…"}
}
```

Quy tắc kèm theo: (1) mọi số trong văn xuôi phải tham chiếu được về một dòng `so_lieu` (hoặc ghi kỳ ngay trong câu);
(2) `trang_thai = VERIFIED` chỉ được đặt khi `nguon_ct.loai` là BCTC/CBTT/BCTN/ĐHĐCĐ **và** có `url_hoac_so_van_ban` + `ngay_kiem`;
báo chí/CTCK tối đa SECONDARY; số tự tính/ước tối đa MODEL_ASSUMPTION; "kiến thức nền" = SOURCE_PENDING;
(3) `quy` của hồ sơ = kỳ mới nhất mà **tất cả** số chính đã cập nhật; số kỳ khác phải ghi `ky` riêng;
(4) `so_ho_so.json` ghi thêm `qa.phien_ban` để truy vết.

## 9. Mã ưu tiên viết lại (luận điểm `nghien_cuu` / `trong_port`)

| Mã | Luận điểm | QA hồ sơ | Lỗi chính (từ scanner) | Luận điểm: catalyst · mục tiêu · vo_hieu_gia |
|---|---|---|---|---|
| FPT | trong_port | NEEDS_REWRITE | thiếu ký mới/backlog; tài chính 2/4; 2 khẳng định "lớn nhất" không số; trộn kỳ (9 tháng 2026 trong hồ sơ Q2/26) | không · 2 · không |
| MWG | trong_port | NEEDS_REWRITE | tài chính 1/4 (không dòng tiền, chất lượng LN, sở hữu); 3 câu số không kỳ; hồ sơ Q2/26 vs luận điểm Q3/26 | có · 2 · không |
| VCB | trong_port | NEEDS_REWRITE | không có NIM; tài chính 2/4; `lam_gi` 137 ký tự; 3 câu số không kỳ | không · 2 · không |
| CTG | nghien_cuu | NEEDS_REWRITE | tài chính 2/4; `lam_gi` 134 ký tự; 5 câu số không kỳ | không · 2 · không |
| HHV | nghien_cuu | NEEDS_REWRITE | `lam_gi` 183 ký tự; 4 câu số không kỳ; trộn kỳ | có · 0 · không |
| HPG | nghien_cuu | NEEDS_REWRITE | tài chính 2/4 (không dòng tiền, sở hữu); 3 câu số không kỳ; trộn kỳ | không · 2 · không |
| IDC | nghien_cuu | NEEDS_REWRITE | tài chính 2/4; `lam_gi` 110 ký tự; `vi_mo_nguoc` 76 ký tự | không · 2 · không |
| MBB | nghien_cuu | NEEDS_REWRITE | tài chính 1/4; 6 câu số không kỳ | không · 0 · không |
| VNM | nghien_cuu | NEEDS_REWRITE | `lam_gi` 195 ký tự; 4 câu số không kỳ; 3 khẳng định "lớn nhất" không số | không · 0 · không |

Cả 9 mã đều `quy = Q2/26` → sau khi sửa nội dung vẫn STALE cho tới khi cập nhật Q3/26.
Đây cũng là 9/10 hồ sơ duy nhất **không** có nguồn "kiến thức nền" — tức là phần viết tay tốt nhất hiện có vẫn trượt.

## 10. Danh sách vấn đề P0/P1/P2

| ID | Mức | Vị trí | Bằng chứng | Hệ quả | Sửa | Kiểm thử chấp nhận |
|---|---|---|---|---|---|---|
| HS-01 | P0 | `ho_so/{ACB,BID,EIB,HDB,LPB,MSB,NAB,OCB,SSB,STB,TPB,VAB,VIB}.json` → `nguon` | "tin KQKD 9 tháng 2026 … cho TCB, VPB, SHB, VBB, NVB" | Nguồn sai mã hiển thị như nguồn thật | Xoá dòng này khỏi 13 hồ sơ; chỉ giữ ở mã được nêu nếu có số tương ứng | Scanner E3 = 0 hồ sơ |
| HS-02 | P0 | `ho_so/NVB.json` → `lam_gi` | "lợi nhuận 4 quý không có số%" | Lỗi khuôn hiển thị cho người đọc | Sửa sinh văn bản: bỏ vế khi giá trị trống | Scanner E4 (khuôn) = 0; grep `không có số%` = 0 |
| HS-03 | P0 | 6 hồ sơ `quy = null`: ACV, DRI, MSR, OIL, VCR, VEA | OIL `vi_mo_xuong` "Như PLX."; "NSI chưa có số BCTC" | Vẫn được chấm THUẬN/NGHỊCH hằng ngày dù không có số nền | Viết lại có BCTC, hoặc gắn `qa.trang_thai` và ẩn/ghi rõ "chưa đủ dữ liệu" trong UI và sổ | 0 hồ sơ `quy=null`; hoặc UI hiện nhãn thiếu dữ liệu |
| HS-04 | P0 | 9 mã ưu tiên (mục 9) | Tất cả NEEDS_REWRITE, `quy` Q2/26 | Quyết định giải ngân dựa trên hồ sơ trượt QA | Viết lại theo schema v2, cập nhật Q3/26, có `so_lieu` + `nguon_ct` | 9/9 QA_PASS theo scanner + mọi số chính có `trang_thai` ≠ SOURCE_PENDING |
| HS-05 | P1 | 101 hồ sơ → `nguon` | "kiến thức nền … cần đối chiếu báo cáo thường niên" | Không có nguồn có thể kiểm; nội dung chưa đối chiếu | Đối chiếu BCTN/BCTC, thay bằng `nguon_ct` có ngày + văn bản | Scanner E2 = 0 |
| HS-06 | P1 | Trường `quy` (104 hồ sơ Q2/26; 17 trộn kỳ) | HPG: "9 tháng 2026 bán 10,3 triệu tấn" trong hồ sơ Q2/26 | Người đọc không biết số thuộc kỳ nào; lệch với luận điểm (MWG, ACB) | Cập nhật Q3/26; mỗi số có `ky` riêng | Scanner T1 = 0; cờ "trộn kỳ" = 0 |
| HS-07 | P1 | 50 hồ sơ NH/BĐS/CK/cảng/XD; ANV≡VHC | 51 cụm câu ≥ 3 mã; 80 trường trùng nguyên văn | Hồ sơ không phân biệt được DN; kênh vĩ mô giống hệt → điểm thuận/nghịch đồng loạt | Đưa phần chung về file ngành; hồ sơ chỉ viết phần riêng, có số | Scanner C7 ≤ 30% cho mọi hồ sơ |
| HS-08 | P1 | 41 hồ sơ trượt luật đặc thù ngành (gồm VCB, FPT); VTZ sai ngành | VCB không có NIM; VTZ (nhựa) ở `phan-bon-hoa-chat` | Thiếu chỉ số cốt lõi của ngành | Bổ sung theo `SECTOR_RULES`; đổi `nganh_slug` VTZ (và tạo file ngành phù hợp nếu cần) | Scanner C5 = 0 |
| HS-09 | P1 | 83 hồ sơ thiếu chất lượng tài chính | MWG chỉ 1/4 nhóm | Không thấy dòng tiền thật, nợ, sở hữu | Thêm `tai_chinh`, `so_huu` v2 | Scanner C6 = 0 |
| HS-10 | P1 | `luan_diem/*.json` | `vo_hieu_gia` > 0: 0/111; `the_catalyst`: 2/111 | Code không chấm được mức vô hiệu; không có catalyst có ngày | Điền cho ít nhất 9 mã ưu tiên; thêm `catalyst`/`vo_hieu`/`review` vào hồ sơ v2 | 9/9 mã ưu tiên có `vo_hieu_gia` > 0, ≥ 1 catalyst có kỳ, `review.ke_tiep` |
| HS-11 | P2 | 157 câu có số không kỳ; 4 hồ sơ ≥ 2 khẳng định không số | CTG "ROE 21,8%, cao nhất nhóm quốc doanh" | Số không truy được kỳ | Ghi kỳ trong câu hoặc tham chiếu `so_lieu` | Scanner E5, E6 đạt cho mọi hồ sơ |
| HS-12 | P2 | `state/so_ho_so.json`; `ho_so.py::doc` | Dòng sổ không có phiên bản hồ sơ; `doc` không kiểm schema | Không tái lập được trạng thái lịch sử; hồ sơ lỗi vẫn vào sổ | Ghi `qa.phien_ban`; `doc` cảnh báo khi thiếu khoá bắt buộc hoặc `qa.trang_thai` ≠ QA_PASS | Dòng sổ mới có `phien_ban`; test đơn vị cho `doc` với hồ sơ thiếu khoá |
| HS-13 | P2 | `vi_mo_nguoc` (trung vị 57 ký tự) | "Hạ tầng là nền cho tăng trưởng dài hạn; ngành xây dựng tạo nhiều việc làm." | Chiều DN → vĩ mô không có nội dung | Viết kênh ngược có lượng hoá (tỷ trọng xuất khẩu, tín dụng, việc làm…) có nguồn | Scanner C2 cho `vi_mo_nguoc` đạt |

## 11. Ghi chú phương pháp

- Câu được tách theo dấu `.;!?` + khoảng trắng (không tách số kiểu "98.500"). Câu < 5 từ không đưa vào so trùng.
- Luật từ khoá là heuristic: có thể có dương tính giả (VD câu có từ khoá nhưng không có số). Không đạt luật thì chắc chắn thiếu; đạt luật chưa chắc đủ.
- "Cụm khuôn mẫu che số" (`cum_khuon_mau_che_so`) chỉ là thông tin: câu khuôn điền số khác nhau theo mã (VD câu so với trung vị 22 ngân hàng) không bị coi là chép số.
- Luận điểm không chặn cổng v1; trạng thái luận điểm và thiếu sót được ghi trong `ho_so[].luan_diem` và `thong_tin`.

## 12. Bản nháp hồ sơ v2 cho 10 mã Watchlist (phiên 12/11, bổ sung sau audit)

`tools/ho_so_v2.py` dựng `data/ho_so_v2/<MÃ>.json` cho CTG, HPG, MBB, VNM, VCB, MWG, HHV, FPT, IDC, BID: giữ toàn bộ khóa cũ,
thêm `schema: 2`, `nguon_ct`, `so_lieu` (22–23 số/mã, mỗi số có kỳ, đơn vị, nguồn N1 = DATA NSI, trạng thái **SECONDARY**,
cách tính), `trang_thai_van_ban` (văn xuôi cũ = SOURCE_PENDING / MODEL_ASSUMPTION), `tai_chinh` (loại tăng trưởng, tiền/lãi,
nợ = SOURCE_PENDING, chỉ tiêu ngành còn thiếu), `hanh_trinh`, `catalyst`, `phan_bien`, `vo_hieu`, `review`, `qa`.

- QA của cả 10 bản v2: **NEEDS_EVIDENCE** (không mã nào QA_PASS) — vì chưa có số VERIFIED từ BCTC gốc/thuyết minh, văn xuôi
  chưa đối chiếu, và các chỉ tiêu bản chất ngành (NIM/CASA/NPL; capex/công suất; presales…) chưa có nguồn.
- Bản v2 nằm trên nhánh tính năng, **chưa đẩy vào port-data** (đẩy vào `port/ho_so/**` sẽ kích hoạt workflow live).
- Số đếm sau phiên: EXISTING 111 · NEEDS_REWRITE 110 · QA_PASS 1 (CTR, chỉ đạt rubric v1) · bản nháp v2 có cấu trúc 10 · VERIFIED 0.


---

## 10. Phiên 2 (12/11/2026) — đối chiếu số Q3/26 cho VCB, CTG, MWG (EXACT NEXT STEP 3)

**Kết quả thẳng: 0 số VERIFIED.** Không tìm được file BCTC hợp nhất Q3/26 gốc (trang quan hệ cổ đông của ba công ty không
ra trong kết quả tìm kiếm; cổng CBTT chưa thử được). Việc làm được là đọc TOÀN VĂN bài báo dẫn BCTC và kiểm chéo từng số —
đủ để nâng từ "tóm tắt tìm kiếm" lên SECONDARY có kiểm chéo, chưa đủ để QA_PASS.

Công cụ: `tools/doi_chieu_bao_chi.py` (idempotent) → `data/ho_so_v2/{VCB,CTG,MWG}.json`: thêm `so_lieu` B1…, `mau_thuan`,
`nguon_goc_con_thieu`; `qa.phien_ban = 2`, vẫn NEEDS_EVIDENCE.

| Mã | Số thêm | Kiểm chéo đạt | Điều rút ra (chỉ là SECONDARY) |
|---|---|---|---|
| VCB | 15 | LNTT, dự phòng, LNTT 9T khớp nguồn thứ hai; LN trước dự phòng − dự phòng = LNTT; nhóm 3+4+5 = nợ xấu; nợ xấu / cho vay = 0,706% | Q3/26: LN trước dự phòng +45% nhưng dự phòng 6.184 tỷ (cùng kỳ 776) → LNTT −0,2%. Nợ nhóm 3 tăng 761 → 2.571, nhóm 4 302 → 1.657 trong 9 tháng; tỷ lệ nợ xấu 0,58% → 0,71%. Khớp trạng thái WEAKENED (mốc K2 SAI) và cho biết lý do: dự phòng, không phải thu nhập |
| CTG | 15 | TOI khớp số NSI đến 0,1 tỷ và khớp tổng 7 cấu phần; dự phòng, LNTT khớp nguồn thứ hai; nợ xấu / cho vay = 1,204%; dự phòng / nợ xấu = 160,4% | Q3/26: TOI +27,4%, dự phòng 7.780 tỷ (+32,7%), LNTT +29%. Nợ xấu +17,6% từ đầu năm, tỷ lệ 1,1% → 1,2%, bao phủ 160%. "Thu nhập khác" 3.112 tỷ/quý là khoản cần tách (không đều) |
| MWG | 14 | doanh thu và LNST cổ đông mẹ khớp NSI; doanh thu − giá vốn = LN gộp; LNST 9T khớp tổng 3 quý NSI | Biên gộp Q3/26 21,7%. LNST toàn bộ 3.521 vs cổ đông mẹ 3.094 → 427 tỷ lợi ích thiểu số. Tồn kho 35.054, vay ngắn hạn 27.774, đầu tư tài chính ngắn hạn 53.315. **Chưa có dòng tiền HĐKD** → câu hỏi "lãi chưa thành tiền (0,22)" vẫn mở |

Việc đối chiếu còn đóng được một câu hỏi cũ của hồ sơ v2: cột "doanh thu quý theo NSI" của ngân hàng là **tổng thu nhập hoạt
động** (CTG khớp trực tiếp; VCB khớp qua LN trước dự phòng + chi phí hoạt động = 25.431).

Mâu thuẫn nguồn (không đưa vào số liệu): tỷ lệ nợ xấu CTG 1,2% (khớp phép chia) vs 2,89% (một bài khác); LNTT Q3 của VCB
14.567 tỷ là số ƯỚC TÍNH của một báo cáo ngành trước công bố, không phải số báo cáo. Văn xuôi hồ sơ VCB cũ ("nợ xấu khoảng
0,61%, bao phủ khoảng 279%") đã lỗi thời.

Còn thiếu để QA_PASS: xem `nguon_goc_con_thieu` trong từng file. 7 mã Watchlist còn lại (HPG, MBB, VNM, HHV, FPT, IDC, BID)
chưa làm bước này.


---

## 11. Phiên 4 (14/11/2026) — BCTC hợp nhất GỐC: CTG, MWG VERIFIED

`tools/doi_chieu_bctc_goc.py` (idempotent) → `data/ho_so_v2/{CTG,MWG}.json`: nguồn `G0` (BCTC gốc, trang IR của doanh nghiệp),
dòng `G1…` mức VERIFIED kèm trang in + trang PDF; dòng báo chí `B*` trùng chỉ tiêu được ghi `doi_chieu_goc`.

| Mã | VERIFIED | Báo chí lệch gốc | Nguồn |
|---|---|---|---|
| CTG | 25 | không (mọi B* khớp ≤ 0,5%) | investor.vietinbank.vn — BCTC hợp nhất Q3/2026, 61 tr., KQHĐ tr.4–5, cho vay + nhóm nợ + dự phòng tr.37, giải trình tr.47 |
| MWG | 18 | không | mwg.vn/bao-cao — BCTC hợp nhất Q3/2026, 51 tr., KQKD tr.6–7, LCTT tr.8 |
| VCB | 0 | — | trang nhà đầu tư Vietcombank (14/11) mới đăng tới Q2/2026 → giữ SECONDARY |

Phát hiện chỉ BCTC gốc mới cho thấy:
- **CTG:** nợ nhóm 3 tăng 5 lần trong 9 tháng (1.491 → 7.523 tỷ), nhóm 2 +33%; tỷ lệ nợ xấu chỉ 1,10% → 1,20% vì đã dùng 14.195 tỷ dự phòng xử lý
  nhóm 5. "Thu nhập khác" 3.112 tỷ là chênh của thu 8.170 tỷ − chi 5.058 tỷ (cùng kỳ chi 458 tỷ).
- **MWG:** dòng tiền HĐKD 9T 3.044 tỷ = 0,33 × LNST, chỉ bằng 45% cùng kỳ, do tồn kho tăng 7.953 tỷ → xác nhận câu hỏi "lãi chưa thành tiền".
  Lợi ích cổ đông không kiểm soát quý 427 tỷ (cùng kỳ 12,8 tỷ).

**Vẫn NEEDS_EVIDENCE, chưa QA_PASS:** còn thiếu catalyst đo được và văn xuôi đối chiếu nguồn — việc của người review, không tự đặt.
**Chưa nối vào pipeline:** `port/intel.py` đọc QA từ hồ sơ port-data (`port/ho_so/*.json`), không đọc `ho_so_v2` → số VERIFIED chưa ảnh hưởng
WATCHLIST/READY (build 14/11: CTG/MWG vẫn mức D, NEEDS_REWRITE). Xem mục "Cần Fable 5.2 audit" trong handoff phiên 4.
Còn lại: VCB (chờ IR đăng Q3), 7 mã WL chưa đối chiếu: IDC, FPT, VNM, HPG, HHV, MBB, VRE.
