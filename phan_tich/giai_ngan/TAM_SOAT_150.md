# Tầm soát máy — rổ 150 mã (tham khảo, 13/12/2026)

**Bản tham khảo nội bộ.** Không phải phiếu chấm V4, không ghi port-data, không đổi luật vào lệnh.
Điểm máy dùng thang V4 (30/25/20/15/10) với công thức cố định trong `mo_hinh/tam_soat_150.py`, chỉ để xếp hạng.
Chỉ Tầm soát tay mới đưa một mã thành READY.

| Xếp loại | Số mã | Nghĩa |
|---|---|---|
| SẴN SÀNG (Tầm soát tay) | 1 | Đã Tầm soát tay, CONFIRMED |
| ỨNG VIÊN | 3 | Tiềm năng ≥ +15%, kịch bản xấu ≥ −30%, không cờ đỏ, điểm máy ≥ 50: đáng làm Tầm soát tay tiếp |
| THEO DÕI | 43 | Tiềm năng ≥ +15% nhưng có cờ đỏ, kịch bản xấu sâu hoặc điểm thấp |
| LOẠI | 103 | Tiềm năng dưới +15% hoặc không định giá |

## Ứng viên và theo dõi

| # | Mã | Ngành | Tiềm năng | Xấu | Điểm máy | Xếp loại | Cờ |
|---|---|---|---|---|---|---|---|
| 1 | **CTG** | Ngân hàng | +62% | +27% | 60 (tay) | SẴN SÀNG (Tầm soát tay) | — |
| 2 | **MBB** | Ngân hàng | +49% | +17% | 59 | ỨNG VIÊN | — |
| 3 | **SHB** | Ngân hàng | +77% | +28% | 57 | ỨNG VIÊN | — |
| 4 | **TPB** | Ngân hàng | +78% | +34% | 52 | ỨNG VIÊN | — |
| 5 | **CTR** | Hạ tầng viễn thông | +35% | −4% | 48 | THEO DÕI | — |
| 6 | **FPT** | Công nghệ thông tin | +43% | −11% | 46 | THEO DÕI | tiền từ kinh doanh 4 quý 0,49 lần LN |
| 7 | **IDC** | Bất động sản khu công nghiệp | +25% | −20% | 46 | THEO DÕI | — |
| 8 | **VGC** | Vật liệu xây dựng, KCN | +22% | −19% | 46 | THEO DÕI | — |
| 9 | **VPB** | Ngân hàng | +56% | +19% | 46 | THEO DÕI | máy cờ đỉnh chu kỳ lợi nhuận |
| 10 | **MWG** | Bán lẻ | +35% | −11% | 45 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ 0,22 lần LN; máy cờ đỉnh chu kỳ lợi nhuận |
| 11 | **ACB** | Ngân hàng | +28% | −2% | 43 | THEO DÕI | — |
| 12 | **DHC** | Giấy, bao bì | +30% | −6% | 43 | THEO DÕI | máy cờ đỉnh chu kỳ lợi nhuận |
| 13 | **GEE** | Thiết bị điện | +23% | −22% | 43 | THEO DÕI | tiền từ kinh doanh 4 quý 0,33 lần LN |
| 14 | **HAH** | Vận tải container | +19% | −28% | 43 | THEO DÕI | — |
| 15 | **VCP** | Thủy điện | +36% | −34% | 42 | THEO DÕI | — |
| 16 | **ACV** | Hạ tầng hàng không | +19% | −16% | 41 | THEO DÕI | — |
| 17 | **VCB** | Ngân hàng | +28% | +5% | 41 | THEO DÕI | — |
| 18 | **VVS** | Phân phối xe tải | +25% | −34% | 41 | THEO DÕI | — |
| 19 | **NAB** | Ngân hàng | +37% | +2% | 40 | THEO DÕI | dự phòng 9T giảm −79% — lợi nhuận được đỡ |
| 20 | **PVT** | Vận tải dầu khí | +18% | −29% | 40 | THEO DÕI | — |
| 21 | **VIB** | Ngân hàng | +39% | +3% | 40 | THEO DÕI | 🔴 vướng cổng cứng máy sàng: nợ xấu 3.2% > 3% và bao phủ 42% < 50% |
| 22 | **ANV** | Thủy sản (cá tra) | +22% | −22% | 39 | THEO DÕI | — |
| 23 | **HPG** | Thép | +19% | −39% | 39 | THEO DÕI | máy cờ đỉnh chu kỳ lợi nhuận |
| 24 | **TNG** | Dệt may | +60% | −20% | 39 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ 0,14 lần LN |
| 25 | **VRE** | Bất động sản bán lẻ | +25% | −13% | 39 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -0,18 lần LN; máy cờ đỉnh chu kỳ lợi nhuận |
| 26 | **BMP** | Nhựa xây dựng | +20% | −6% | 38 | THEO DÕI | tiền từ kinh doanh 4 quý 0,58 lần LN |
| 27 | **CSV** | Hóa chất | +20% | −27% | 38 | THEO DÕI | — |
| 28 | **DPG** | Xây dựng, thủy điện | +24% | −24% | 38 | THEO DÕI | 2026E cần Q4 ~161 tỷ = 1,6 lần bình quân 3 quý |
| 29 | **MSN** | Tiêu dùng, bán lẻ, tài nguyên | +19% | −43% | 38 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ 0,13 lần LN; kịch bản xấu −43%; máy cờ đỉnh chu kỳ lợi nhuận |
| 30 | **PVP** | Vận tải dầu khí | +24% | −28% | 38 | THEO DÕI | máy cờ đỉnh chu kỳ lợi nhuận |
| 31 | **HHV** | Hạ tầng giao thông (BOT) | +18% | −17% | 37 | THEO DÕI | 🔴 vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 7.2 > 6; 2026E cần Q4 ~257 tỷ = 1,5 lần bình quân 3 quý |
| 32 | **PAN** | Nông nghiệp, thực phẩm | +47% | −21% | 37 | THEO DÕI | máy cờ đỉnh chu kỳ lợi nhuận |
| 33 | **REE** | Điện, hạ tầng, cơ điện | +24% | −9% | 37 | THEO DÕI | — |
| 34 | **POW** | Điện | +45% | −24% | 36 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ 0,20 lần LN; máy cờ đỉnh chu kỳ lợi nhuận |
| 35 | **DPR** | Cao su, khu công nghiệp | +19% | −27% | 35 | THEO DÕI | — |
| 36 | **VGS** | Thép (ống thép) | +27% | −38% | 35 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -0,39 lần LN |
| 37 | **VHC** | Thủy sản (cá tra) | +25% | −22% | 35 | THEO DÕI | tiền từ kinh doanh 4 quý 0,38 lần LN |
| 38 | **CTD** | Xây dựng | +18% | −31% | 33 | THEO DÕI | — |
| 39 | **MZG** | Giấy, bao bì | +26% | −46% | 33 | THEO DÕI | kịch bản xấu −46%; máy cờ đỉnh chu kỳ lợi nhuận |
| 40 | **TCM** | Dệt may | +17% | −25% | 32 | THEO DÕI | — |
| 41 | **VCG** | Xây dựng | +20% | −12% | 31 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -0,75 lần LN |
| 42 | **BVH** | Bảo hiểm | +24% | −7% | 30 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -1,71 lần LN |
| 43 | **HDG** | Năng lượng, bất động sản | +15% | −16% | 29 | THEO DÕI | — |
| 44 | **KSB** | Đá xây dựng, KCN | +19% | −34% | 29 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -0,31 lần LN |
| 45 | **NLG** | Bất động sản | +19% | −21% | 27 | THEO DÕI | 🔴 EPS công bố chỉ bằng 0,81 lần LN/cp (năm 1,20, 0,94) — mô hình chưa trừ phần không về cổ đông; 🔴 tiền từ kinh doanh 4 quý chỉ -2,27 lần LN |
| 46 | **DXS** | Môi giới bất động sản | +16% | −23% | 26 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -2,77 lần LN |
| 47 | **OIL** | Phân phối xăng dầu | +16% | −34% | 23 | THEO DÕI | 🔴 tiền từ kinh doanh 4 quý chỉ -0,64 lần LN; máy cờ đỉnh chu kỳ lợi nhuận |

## Cờ đỏ số liệu (52 mã)

- **MWG** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ 0,22 lần LN
- **VIB** (THEO DÕI): vướng cổng cứng máy sàng: nợ xấu 3.2% > 3% và bao phủ 42% < 50%
- **TNG** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ 0,14 lần LN
- **VRE** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -0,18 lần LN
- **MSN** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ 0,13 lần LN
- **HHV** (THEO DÕI): vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 7.2 > 6
- **POW** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ 0,20 lần LN
- **VGS** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -0,39 lần LN
- **VCG** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -0,75 lần LN
- **BVH** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -1,71 lần LN
- **KSB** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -0,31 lần LN
- **NLG** (THEO DÕI): EPS công bố chỉ bằng 0,81 lần LN/cp (năm 1,20, 0,94) — mô hình chưa trừ phần không về cổ đông; tiền từ kinh doanh 4 quý chỉ -2,27 lần LN
- **DXS** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -2,77 lần LN
- **OIL** (THEO DÕI): tiền từ kinh doanh 4 quý chỉ -0,64 lần LN
- **DGW** (LOẠI): tiền từ kinh doanh 4 quý chỉ 0,15 lần LN
- **VEA** (LOẠI): tiền từ kinh doanh 4 quý chỉ -0,01 lần LN
- **NVL** (LOẠI): tiền từ kinh doanh 4 quý chỉ -0,39 lần LN
- **FRT** (LOẠI): tiền từ kinh doanh 4 quý chỉ -0,85 lần LN
- **DXG** (LOẠI): tiền từ kinh doanh 4 quý chỉ -5,80 lần LN
- **HDB** (LOẠI): vướng cổng cứng máy sàng: nợ xấu 3.4% > 3% và bao phủ 46% < 50%
- **KBC** (LOẠI): tiền từ kinh doanh 4 quý chỉ -5,36 lần LN
- **OPC** (LOẠI): tiền từ kinh doanh 4 quý chỉ 0,10 lần LN
- **VJC** (LOẠI): vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 7.7 > 6
- **IJC** (LOẠI): tiền từ kinh doanh 4 quý chỉ -2,94 lần LN
- **SJS** (LOẠI): tiền từ kinh doanh 4 quý chỉ 0,21 lần LN
- **HHS** (LOẠI): tiền từ kinh doanh 4 quý chỉ -11,53 lần LN
- **NAF** (LOẠI): tiền từ kinh doanh 4 quý chỉ -1,13 lần LN
- **SAM** (LOẠI): tiền từ kinh doanh 4 quý chỉ -4,01 lần LN
- **TAL** (LOẠI): tiền từ kinh doanh 4 quý chỉ -2,90 lần LN
- **KHG** (LOẠI): tiền từ kinh doanh 4 quý chỉ -11,59 lần LN
- **PET** (LOẠI): tiền từ kinh doanh 4 quý chỉ -5,54 lần LN
- **STB** (LOẠI): vướng cổng cứng máy sàng: nợ xấu 7.3% > 3% và bao phủ 35% < 50%
- **BAF** (LOẠI): tiền từ kinh doanh 4 quý chỉ -5,39 lần LN; vướng cổng cứng máy sàng: bao phủ lãi vay 1.2 < 1,5
- **BCM** (LOẠI): tiền từ kinh doanh 4 quý chỉ -1,14 lần LN; vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 6.2 > 6
- **HUT** (LOẠI): tiền từ kinh doanh 4 quý chỉ -7,90 lần LN; vướng cổng cứng máy sàng: bao phủ lãi vay 1.3 < 1,5
- **VTP** (LOẠI): tiền từ kinh doanh 4 quý chỉ -0,41 lần LN
- **KOS** (LOẠI): vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 10.0 > 6; bao phủ lãi vay 1.3 < 1,5
- **SBT** (LOẠI): tiền từ kinh doanh 4 quý chỉ -0,05 lần LN
- **TCH** (LOẠI): tiền từ kinh doanh 4 quý chỉ -3,28 lần LN
- **CII** (LOẠI): tiền từ kinh doanh 4 quý chỉ -20,56 lần LN; vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 6.4 > 6; bao phủ lãi vay 1.2 < 1,5
- **HDC** (LOẠI): tiền từ kinh doanh 4 quý chỉ -5,16 lần LN
- **HNG** (LOẠI): 2026E lỗ
- **MST** (LOẠI): tiền từ kinh doanh 4 quý chỉ -20,21 lần LN
- **NVB** (LOẠI): vướng cổng cứng máy sàng: nợ xấu 4.9% > 3% và bao phủ 25% < 50%
- **PDR** (LOẠI): tiền từ kinh doanh 4 quý chỉ -2,45 lần LN; vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 7.7 > 6
- **PNJ** (LOẠI): tiền từ kinh doanh 4 quý chỉ -1,53 lần LN; 2026E lỗ
- **VDS** (LOẠI): 2026E lỗ
- **VPL** (LOẠI): tiền từ kinh doanh 4 quý chỉ -0,82 lần LN
- **CEO** (LOẠI): tiền từ kinh doanh 4 quý chỉ -15,43 lần LN
- **DCL** (LOẠI): 2026E lỗ; vướng cổng cứng máy sàng: bao phủ lãi vay 1.0 < 1,5
- **HHP** (LOẠI): tiền từ kinh doanh 4 quý chỉ -3,21 lần LN; vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 7.1 > 6
- **VPI** (LOẠI): tiền từ kinh doanh 4 quý chỉ -5,09 lần LN; vướng cổng cứng máy sàng: nợ vay ròng/EBITDA 11.7 > 6

## Loại (tiềm năng < +15% hoặc không định giá)

GAS (+3%), VNM (+5%), SAB (+13%), HVN (+12%), PHP (+14%), TCB (+12%), PC1 (+7%), DCM (+2%), DGW (+14%), DRI (+13%), HAG (+5%), MBS (+7%), TV2 (+0%), GVR (−0%), PHR (−2%), TCX (−3%), VEA (+14%), VHM (+12%), MCH (−7%), NT2 (+0%), PVS (+3%), BID (+2%), BSR (+4%), DBC (+3%), DGC (+2%), OCB (−18%), VIC (−60%), GMD (+11%), KLB (−6%), VSC (+9%), KDC (−51%), ABB (−9%), LPB (−0%), NVL (+4%), SSI (+3%), VC3 (−38%), DIG (+10%), DPM (+3%), FRT (+12%), MVN (−16%), PLX (−22%), PVD (−0%), CDC (−30%), DXG (−1%), EIB (KĐG), HSG (+7%), KDH (+8%), MSR (−24%), NKG (+8%), SHS (+7%), SZC (−10%), VND (+10%), GEX (−8%), HDB (−17%), KBC (+5%), OPC (+1%), BVS (+1%), LGC (−51%), SHI (−23%), TIG (−4%), VFS (+7%), VJC (−47%), VTZ (−2%), EVF (KĐG), IJC (+13%), MSB (−51%), SJS (−18%), HHS (+10%), NAF (−17%), ORS (−10%), SAM (+11%), TAL (+1%), FTS (−7%), KHG (+2%), PET (−35%), SSB (KĐG), STB (−33%), BAF (−43%), BCM (−3%), BSI (+6%), DSE (−15%), HCM (−40%), HUT (−3%), VTP (−25%), VCI (−7%), KOS (−9%), SBT (−35%), TCH (+4%), CII (+1%), CTS (−37%), HDC (+4%), HNG (KĐG), MST (−5%), NVB (KĐG), PDR (−22%), PNJ (−28%), VDS (−17%), VIX (−6%), VPL (−72%), CEO (−19%), DCL (−12%), HHP (+6%), VPI (−60%)

## Công thức điểm máy

- **Catalyst (30):** 4 + 4 × số catalyst có mốc (tối đa 2); −3 nếu máy cờ đỉnh chu kỳ; mã đông người chặn 12.
- **Bằng chứng (25):** 12 nếu có đủ 8 quý BCTC trong kho, 6 nếu thiếu; −3 mỗi cờ đỏ. Chưa đọc BCTC gốc nên không vượt PARTIAL.
- **Định giá (20):** 20 × (tiềm năng + 5%) / 65%; chặn 14 nếu kịch bản xấu < −15%, chặn 10 nếu < −30%.
- **Chất lượng (15):** ROE ≥20% được 9, 15–20% được 7, 10–15% được 5, còn lại 2. Cộng tiền về/LN: ≥0,8 được +4, ≥0,3 được +2. Ngân hàng cộng +3.
- **Thời điểm (10):** trần thế nền máy sàng V4; mã ngoài rổ 120 của máy sàng tính 3.
