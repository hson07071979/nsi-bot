# Kiến trúc & luồng dữ liệu Lọc Port (sau V3)

```
nguyensoninvest (PROD, chỉ đọc)            nsi-tin (chỉ đọc)                    nsi-bot Actions cache (chỉ đọc)
  index.html DATA: asof, lookup,             out/YYYY-MM-DD.json (chủ đề theo mã)  bctc-*: funda_raw2.json, ngay_cong_bo
  funda 12q, candles, regime, prod hash      out/daily/latest.json, so_du_bao      port-gia-*: port_gia.npz (giá đ/c + vol)
          │                                          │                                   │
          └───────────────► port.yml (main code + port-data) ◄───────────────────────────┘
                 trigger: workflow_run "Cập nhật Nguyễn Sơn Invest" (CHỈ khi success — V3) · cron 11:17 UTC T2–T6
                          · push port-data (luận điểm/hồ sơ/danh mục) · tay. concurrency: loc-port, không hủy lượt đang chạy
                                     │
                              port/build.py
   ┌──────────────── phần cũ (không đổi luật) ────────────────┐   ┌──────── V3 (chỉ đọc, try/except) ─────────┐
   │ hồ sơ máy · sổ bất đồng · mốc · sẵn sàng · kế hoạch       │   │ chay_qa_ho_so (tools/audit_ho_so.py)       │
   │ vong_moi: nhận định+học, lọc quý, pool, danh_sach, sim,   │──►│ intel.chay: phễu, review, issue, EV        │
   │           hồ sơ vĩ mô, nhắc                               │   │ intel.ghi_so: so_intel, lich_su_review     │
   └───────────────────────────────────────────────────────────┘   │ learning_curve.chay                        │
                                     │                              └────────────────────────────────────────────┘
          state → port-data (git push bởi bot)          KV (Cloudflare, binding SLIDES; Worker không đổi)
          port/state/*.json (+ so_intel.json,            port/bundle · port/html · port/page/ho-so(+/data)
            lich_su_review.json — V3)                    port/page/tam-soat · port/page/mission(+/data) · port/page/hanh-trinh (V3)
```

## Bảo đảm
- **Không ghi ngược PROD**: port chỉ GET raw `index.html`; không file nào của port được PROD đọc.
- **Idempotent**: giá chụp theo khóa asof; sổ dự đoán chỉ thêm khi đổi chiều; sổ nhận định khóa (mã, ngày); sổ intel khóa
  (asof, mã, mô hình); lịch sử review chỉ thêm khi (trạng thái, phiên bản luận điểm) đổi. Chạy 2 lần cùng asof → state giống hệt.
- **Lỗi lớp V3 không làm hỏng lượt cũ**: bọc try/except, ghi `bundle.intel_loi`.
- **Dữ liệu thiếu/cũ**: V3 khóa READY và hiện banner đỏ; phần cũ vẫn lùi về dữ liệu trang như trước (P0-D1 chờ quyết).

## Khóa Worker
Worker `/port/<tên>` đọc `port/page/<tên>`, `/port/<tên>/data` đọc `port/page/<tên>/data` (`port/worker_port_page.js`) → 2 trang
mới không cần sửa Worker. Chúng chỉ lên KV khi nhánh được merge vào `main` và workflow chạy.
