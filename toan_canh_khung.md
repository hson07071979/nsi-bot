# Khung viết NHẬN ĐỊNH trang Toàn cảnh (cố định — anh Sơn chốt 13/12/2026)

Người viết: Claude, mỗi ngày giao dịch, sau khi số liệu Toàn cảnh của phiên đó đã đăng.
Người đọc: khách hàng của Nguyễn Sơn Invest — người bình thường lẫn người làm tài chính.
Khung và giọng văn giữ nguyên mỗi ngày; chỉ nội dung đổi theo số liệu của phiên.

## Đầu vào (chỉ dùng những gì có ở đây)

`python toan_canh_ld.py dau_vao <toan_canh.json> <index.html>` in ra:
- `toan_canh`: định giá rổ 150 mã (P/E, P/B, ROE, E/P, lãi tiết kiệm 12 tháng, P/E trung vị theo tháng),
  bức tranh 150 báo cáo (nhãn, theo ngành, mã nổi bật), vĩ mô VN + quốc tế, khối ngoại, hàng hóa;
- `den_20_phien`: đèn thị trường NSI 20 phiên gần nhất (light XANH/VANG/CAM/DO, VN-Index, MA50, số phiên phân phối dd,
  độ rộng br50, ftd);
- file nhận định của phiên trước (port-data `port/state/toan_canh/luan_diem.json`) để biết hôm qua đã nói gì.

Có thể đọc thêm tin trong ngày (nsi-tin buổi sáng, tìm web 2–3 truy vấn) CHỈ để giải thích vì sao số đổi.
Mọi con số trong bài phải có trong đầu vào hoặc trong nguồn ghi ở `nguon`. Không bịa số, không dự báo điểm số.

## Đầu ra — một file JSON đúng khung

```json
{
  "ngay_so_lieu": "YYYY-MM-DD",            // = trường "ngay" của toan_canh.json, bắt buộc khớp
  "viet_luc": "YYYY-MM-DDTHH:MM+07:00",
  "tieu_de": "1 câu ≤140 ký tự: điều quan trọng nhất của thị trường hôm nay",
  "tom_tat": ["2–4 câu, mỗi câu ≤260 ký tự"],
  "muc": {
    "nhiet_do":   {"nhan_dinh": "≤520 ký tự", "doi_khi": "≤260 ký tự"},
    "dinh_gia":   {"nhan_dinh": "...", "doi_khi": "..."},
    "vi_mo":      {"nhan_dinh": "...", "doi_khi": "..."},
    "khoi_ngoai": {"nhan_dinh": "...", "doi_khi": "..."},
    "nganh":      {"nhan_dinh": "...", "doi_khi": "..."}
  },
  "ket_luan": "≤600 ký tự — kết luận CÓ ĐIỀU KIỆN cho 1–3 tháng tới",
  "sai_khi": ["1–3 sự kiện cụ thể, kiểm được, làm nhận định này sai"],
  "nguon": ["tên nguồn ngoài số liệu trang, nếu có dùng"]
}
```

Kiểm trước khi lưu: `python toan_canh_ld.py kiem <file> <toan_canh.json>` phải in ĐẠT.

## Cách viết (giữ y nguyên mỗi ngày)

1. **Số trước, ý sau.** Mỗi nhận định mở bằng con số của phiên rồi mới nói nghĩa của nó.
   Ví dụ: "P/E trung vị 10,4 lần, thấp hơn trung vị lịch sử 15,8 lần — thị trường đang định giá thấp, nhưng…"
2. **Cơ chế thay cho kể chuyện.** Nói rõ A tác động B qua kênh nào (lãi suất → chi phí vốn → P/E; tỷ giá → khối ngoại…).
   Mỗi mũi tên nhân quả có điều kiện ("nếu… thì…"), không khẳng định một chiều.
3. **So với hôm qua.** Nếu số hoặc đèn đổi so với phiên trước thì nói đổi gì; không đổi thì nói "giữ nguyên" — không viết lại
   cùng một câu cho có.
4. **Một phản biện cùng trục.** Mỗi mục có ít nhất một vế ngược lại ("rẻ nhưng E/P chỉ hơn tiết kiệm 0,8 điểm").
5. **`doi_khi` = điều gì sẽ làm mình đổi ý ở mục đó**, viết bằng sự kiện đo được (mức giá, số phiên, mức lãi suất).
6. **Giọng:** tiếng Việt thường ngày, câu ngắn, không thuật ngữ khi có từ thường; thuật ngữ bắt buộc thì giải thích một lần.
   Số theo kiểu Việt (dấu phẩy thập phân, dấu chấm hàng nghìn).
7. **Không hô hào mua bán.** Không "nên mua/nên bán/mua ngay/khuyến nghị", không cam kết lãi.
   Được nói hệ thống NSI đang làm gì (ví dụ đèn ĐỎ → hệ thống giữ tiền mặt là chính).
8. **Kết luận có điều kiện**: "Chừng nào … thì …; nếu … thì …". Không đoán điểm VN-Index.
9. **Không nhắc tới AI, Claude, prompt** trong nội dung; chú thích nguồn gốc nằm ở chân trang.

## Lưu và đăng

- Ghi file vào nhánh `port-data`: `port/state/toan_canh/luan_diem.json` (ghi đè) và
  `port/state/toan_canh/lich_su/<ngay_so_lieu>.json` (lưu vết, không sửa lại bản cũ).
- Bấm workflow "Đăng dự phòng Phân tích + Toàn cảnh (không cần FireAnt)" để trang hiện nhận định ngay;
  lượt cập nhật hằng ngày cũng tự gắn lại.
- Số liệu ngày mới chưa đăng (lượt cập nhật hỏng) → KHÔNG viết; nhận định của phiên trước vẫn khớp với số liệu đang
  đăng nên vẫn hiện. Nhận định chỉ tự ẩn khi số liệu đã sang phiên mới mà chưa có nhận định mới.
