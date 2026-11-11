# Review luận điểm theo quý và theo sự kiện

## Đã có trước V3
`port/quy_tu_dong.py` (29/10): khi BCTC quý mới về (đọc `funda_raw2.json`), máy chấm mốc K… đến hạn, kiểm LNST giảm ≥ 20%,
lợi nhuận cốt lõi đổi chiều, 4 điều kiện đổi trạng thái → `tu_gia_han` (không gì đổi) hoặc `can_review` (chặn giải ngân).
Không lưu lịch sử trạng thái; không phân loại luận điểm mạnh/yếu.

## V3 thêm (`intel.review_quy` + `intel.ghi_so`)
| Trạng thái | Điều kiện (code chấm, không AI tự chấm) |
|---|---|
| INVALIDATED | giá ≤ `vo_hieu_gia`, hoặc ≥ 2 mốc kiểm chứng SAI |
| WEAKENED | 1 mốc SAI; hoặc luận điểm "tăng" mà số 4 quý cho thấy SUY GIẢM / LÃI BẤT THƯỜNG |
| STRENGTHENED | có mốc ĐÚNG/ĐẠT, không mốc SAI |
| NEEDS_EVIDENCE | luận điểm đọc tới quý cũ hơn quý BCTC mới nhất và máy chưa tự gia hạn |
| THESIS_INTACT | còn lại |

- Mỗi lần trạng thái hoặc phiên bản luận điểm (`ngày cập nhật#sha1`) đổi → thêm 1 dòng vào `state/lich_su_review.json`
  (ngày, mã, trước → nay, lý do, quý). Không sửa dòng cũ. Chạy lại cùng dữ liệu không thêm dòng (test).
- Mỗi mã sinh **câu hỏi phản biện**: mốc còn mở, lãi chưa thành tiền, "tăng" mà số đi ngược.
- Không tự gắn VERIFIED, không mở khóa mua: trạng thái chỉ chặn (P0/P1), không bao giờ thêm quyền giải ngân.
- Chỉ tiêu ngành chưa có nguồn hiện **SOURCE_PENDING**.

## Kết quả trên dữ liệu 11/11 (offline)
CTG, HPG, MBB, VNM, HHV, FPT, IDC, BID: NEEDS_EVIDENCE (luận điểm `quy_bctc` Q2/26, Q3/26 đã có; mốc K đã ĐÚNG).
VCB: WEAKENED (K2 "LNST Q3/26 ≥ +10%" → +0,1%). MWG: STRENGTHENED (K2 +74,7%, K3 +32%) nhưng câu hỏi: tiền KD/LN 0,22.
(Trên CI có `funda_raw2.json` → `quy_tu_dong` có thể tự gia hạn; khi đó NEEDS_EVIDENCE sẽ không bật.)

## Chưa làm (NOT_DONE)
- Đọc toàn bộ thuyết minh BCTC gốc Q3/26 của 10 mã Watchlist, lưu số trang/note → hiện **SOURCE_PENDING** cho mọi mã.
- Trigger sớm theo sự kiện: ĐÃ LÀM bản đầu — `intel.su_kien_trong_yeu` đọc chủ đề NSI Tin nhắc trực tiếp mã (10 ngày) có từ
  khóa (trái phiếu, phát hành, pha loãng, thoái vốn, khởi tố, thanh tra, chậm tiến độ, sáp nhập, cổ đông lớn, kiểm toán
  ngoại trừ…) → issue P1 EVENT_REVIEW (chặn READY qua mức bằng chứng). Chưa làm: lọc theo `quan_trong`, nối CBTT chính thức.
- Diff quý (bảng dự báo đã khóa vs thực tế) cho mọi chỉ tiêu — hiện chỉ có mốc K của luận điểm.
