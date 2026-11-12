# Kết quả kiểm thử — 12/11/2026

## pytest (bộ test port như tests.yml + V3)
```
........................................................................ [ 78%]
....................                                                     [100%]
92 passed in 3.55s
```

## node tests/test_trang_port.mjs
```
trang /port: đạt
exit 0
```

## Browser (Playwright, Chromium, dữ liệu offline asof 2026-11-11)
```
desk {"errs":[],"hscroll":false,"searchMWG":1,"banks":4,"cmp":"So sánh CTG · HPG\n\tCTG\tHPG\nNhóm ngành\tNgân hàng\tSản xuất / d","drawerOpen":true,"drawerClosed":true,"ic":"CHƯA ĐỦ MẪU (0/10 ngày đã chấm) Sổ live từ 2026-10-21 đến 2026-11-11."}
mob {"errs":[],"hscroll":false,"searchMWG":1,"banks":4,"cmp":"So sánh CTG · HPG\n\tCTG\tHPG\nNhóm ngành\tNgân hàng\tSản xuất / d","drawerOpen":true,"drawerClosed":true,"ic":"CHƯA ĐỦ MẪU (0/10 ngày đã chấm) Sổ live từ 2026-10-21 đến 2026-11-11."}
desk {"errs":[],"svgs":4,"bars4":4,"drawer":true,"chips":["VCB"],"t":"Hành trình VCB","hscroll":false,"persistTier":"t30m"}
mob {"errs":[],"svgs":4,"bars4":4,"drawer":true,"chips":["VCB"],"t":"Hành trình VCB","hscroll":false,"persistTier":"t30m"}
```

---

# Phiên 2 — 12/11/2026 (chạy lại từ bản clone sạch + test mới)

## pytest
```
PORT_KHONG_CHUONG=1 python -m pytest -q tests/test_port.py tests/test_port_moi.py tests/test_loc_quy.py tests/test_pool.py \
  tests/test_tu_hoc.py tests/test_danh_sach.py tests/test_vimo.py tests/test_ho_so.py tests/test_port_intel_v3.py tests/test_r52_intel_wf.py
103 passed
```
Trước khi sửa (nhánh @ 9874b49): 92 passed — khớp bàn giao.

## Chạy lại build offline (asof 2026-11-11, port-data@5e296a8)
`intel_loi: None` · phễu `{universe 110, candidate 62, watchlist 10, ready 0}` · chạy 2 lần: `diff -r port/state` rỗng.

## Browser (Playwright, Chromium) — gói dữ liệu dựng lại trong phiên 2
```
mission desk/mob {"errs":[],"hscroll":false,"searchMWG":1,"banks":4,"drawerOpen":true,"drawerClosed":true}
hanh-trinh desk/mob {"errs":[],"svgs":4,"bars4":4,"drawer":true,"hscroll":false,"persistTier":"t30m"}
```
LIVE_UI_NOT_VERIFIED vẫn giữ: chưa merge nên chưa có `/port/mission`, `/port/hanh-trinh` thật để mở.

## Chưa chạy được
`research/r52_intel_wf.py` trên dữ liệu thật (cần CI). Đọc BCTC gốc Q3/26 (chưa tìm được file gốc).
