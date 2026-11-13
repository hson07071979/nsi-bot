# -*- coding: utf-8 -*-
"""Nâng số Q3/26 lên VERIFIED từ BCTC hợp nhất GỐC (14/11/2026) — CTG, MWG.

Quy tắc:
  · VERIFIED chỉ khi số đọc trực tiếp từ file BCTC gốc do doanh nghiệp công bố trên trang quan hệ cổ đông, kèm số trang
    (số trang IN trên báo cáo + số trang PDF) và đơn vị gốc. Người đọc: Claude, đọc ảnh trang (không dùng OCR làm nguồn số).
  · Dòng báo chí B* trùng chỉ tiêu: giữ nguyên, thêm `doi_chieu_goc` = khớp / lệch (không xoá lịch sử đối chiếu).
  · Chạy lại không thêm dòng trùng (id G1…).
  · KHÔNG tự đặt QA_PASS: QA còn cần catalyst đo được + văn xuôi đối chiếu nguồn (việc của người review).

Chạy: python3 -I doi_chieu_bctc_goc.py <thư mục ho_so_v2>
"""
import json
import sys
from pathlib import Path

NGAY = '2026-11-14'
NGUOI = 'Claude (đọc ảnh trang BCTC gốc)'

NGUON = dict(
    CTG=dict(id='G0', loai='BCTC_GOC', ten='VietinBank — Báo cáo tài chính hợp nhất Quý III/2026 (61 trang, bản scan có chữ ký, lập 30/10/2026)',
             ky='Q3/26', ngay='2026-10-30',
             url_hoac_so_van_ban='https://investor.vietinbank.vn/documents/20126/1872056/BCTC%20hop%20nhat%20Quy%203.2026.pdf.pdf/705b46cf-4b1f-7981-7487-131330123101',
             trang='xem từng dòng', ghi_chu='kèm công văn CBTT số 911/HĐQT-NHCT-VPHĐQT1 ngày 30/10/2026; đơn vị gốc triệu đồng'),
    MWG=dict(id='G0', loai='BCTC_GOC', ten='Thế Giới Di Động — Báo cáo tài chính hợp nhất Quý 3 năm 2026 (51 trang, bản scan, phê duyệt 28/10/2026)',
             ky='Q3/26', ngay='2026-10-28',
             url_hoac_so_van_ban='https://bhxcdn.vn/mwgvn/investorrelations/files/posts/2026/10/5006274/19/58/19583127f70b55bfe273554764cd1c73.pdf',
             trang='xem từng dòng', ghi_chu='tải từ mwg.vn/bao-cao; đơn vị gốc đồng (VND)'),
)

# (chỉ tiêu, giá trị gốc, đơn vị gốc, kỳ, trang in / trang PDF, mã B* báo chí trùng hoặc None, kiểm số học)
SO = dict(
    CTG=[
        ('Thu nhập lãi thuần quý (Q3/25: 17.175.718)', 21815808, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), KQHĐ hợp nhất mục I', 'B1', None),
        ('Lãi thuần hoạt động dịch vụ quý', 2486532, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục II', 'B2', None),
        ('Lãi thuần kinh doanh ngoại hối quý', 1169528, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục III', None, None),
        ('Lãi/(lỗ) thuần mua bán chứng khoán kinh doanh quý', -33759, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục IV', None, None),
        ('Thu nhập hoạt động khác quý (gộp)', 8169917, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), dòng 5', None, None),
        ('Chi phí hoạt động khác quý (gộp; Q3/25: 458.157)', 5057546, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), dòng 6', None, None),
        ('Lãi thuần hoạt động khác quý', 3112371, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục VI', 'B3', '8.169.917 − 5.057.546 = 3.112.371'),
        ('Chi phí hoạt động quý', 7185474, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục VIII', 'B5', None),
        ('LN thuần trước dự phòng quý', 21468649, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục IX', None, None),
        ('Chi phí dự phòng rủi ro tín dụng quý (Q3/25: 5.863.409)', 7780121, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục X', 'B6',
         '21.468.649 − 7.780.121 = 13.688.528'),
        ('Tổng LN trước thuế quý (Q3/25: 10.614.390)', 13688528, 'triệu đồng', 'Q3/26', 'tr.4 (PDF 6), mục XI', 'B7', None),
        ('LN sau thuế quý (toàn bộ)', 10871287, 'triệu đồng', 'Q3/26', 'tr.5 (PDF 7), mục XIII', None, None),
        ('LN sau thuế cổ đông ngân hàng quý (Q3/25: 8.448.784)', 10834809, 'triệu đồng', 'Q3/26', 'tr.5 (PDF 7), mục XV', None,
         'khớp số NSI 10.834,8 tỷ'),
        ('LN trước thuế 9 tháng', 39556633, 'triệu đồng', '9T/26', 'tr.4 (PDF 6), mục XI', 'B8', None),
        ('LN sau thuế 9 tháng (toàn bộ)', 31614818, 'triệu đồng', '9T/26', 'tr.5 (PDF 7), mục XIII', 'B9', None),
        ('LN sau thuế cổ đông ngân hàng 9 tháng', 31491848, 'triệu đồng', '9T/26', 'tr.5 (PDF 7), mục XV', None,
         'khớp tổng 3 quý NSI 31.491,9 tỷ'),
        ('Chi phí dự phòng rủi ro tín dụng 9 tháng', 20781334, 'triệu đồng', '9T/26', 'tr.4 (PDF 6), mục X', 'B10', None),
        ('Cho vay khách hàng 30/09/2026 (31/12/2025: 1.992.272.868)', 2141457799, 'triệu đồng', '30/09/2026', 'tr.37 (PDF 39), TM 3', 'B12', None),
        ('Nợ cần chú ý (nhóm 2) 30/09/2026 (đầu năm 17.345.911)', 23062745, 'triệu đồng', '30/09/2026', 'tr.37 (PDF 39), TM 3.1', None, None),
        ('Nợ dưới tiêu chuẩn (nhóm 3) 30/09/2026 (đầu năm 1.490.975)', 7522913, 'triệu đồng', '30/09/2026', 'tr.37 (PDF 39), TM 3.1', None, None),
        ('Nợ nghi ngờ (nhóm 4) 30/09/2026 (đầu năm 578.479)', 2957001, 'triệu đồng', '30/09/2026', 'tr.37 (PDF 39), TM 3.1', None, None),
        ('Nợ có khả năng mất vốn (nhóm 5) 30/09/2026 (đầu năm 19.846.742)', 15301348, 'triệu đồng', '30/09/2026', 'tr.37 (PDF 39), TM 3.1', None, None),
        ('Nợ xấu nhóm 3–5 30/09/2026 (đầu năm 21.916.196)', 25781262, 'triệu đồng', '30/09/2026', 'tính từ tr.37 (PDF 39), TM 3.1', 'B11',
         '7.522.913 + 2.957.001 + 15.301.348'),
        ('Dự phòng rủi ro cho vay khách hàng 30/09/2026 (đầu năm 34.810.365)', 41352565, 'triệu đồng', '30/09/2026', 'tr.37 (PDF 39), TM 4', 'B14',
         'chung 15.945.603 + cụ thể 25.406.962'),
        ('Sử dụng dự phòng (xử lý nợ) 9 tháng', 14194764, 'triệu đồng', '9T/26', 'tr.37 (PDF 39), TM 4', None, None),
    ],
    MWG=[
        ('Doanh thu thuần quý (Q3/25: 39.852.507.152.646)', 52613578800211, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 10', 'B1', None),
        ('Giá vốn hàng bán quý', 41192312833767, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 11', 'B2', None),
        ('Lợi nhuận gộp quý (Q3/25: 7.478.186.877.900)', 11421265966444, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 20', 'B3',
         '52.613.578.800.211 − 41.192.312.833.767'),
        ('Doanh thu hoạt động tài chính quý', 1162449732069, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 22', None, None),
        ('Chi phí tài chính quý (lãi vay 456.207.814.542)', 465643658262, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 23–24', None, None),
        ('Chi phí bán hàng quý', 6887411833837, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 25', 'B4', None),
        ('Chi phí quản lý doanh nghiệp quý', 991992522914, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 26', 'B5', None),
        ('LN thuần hoạt động kinh doanh quý', 4247992927626, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 30', None, None),
        ('Tổng LN trước thuế quý (Q3/25: 2.172.351.166.079)', 4239093227324, 'đồng', 'Q3/26', 'tr.6 (PDF 8), mã 50', None, None),
        ('LN sau thuế quý (toàn bộ; Q3/25: 1.783.665.633.985)', 3521134267906, 'đồng', 'Q3/26', 'tr.7 (PDF 9), mã 60', 'B6', None),
        ('LN sau thuế công ty mẹ quý (Q3/25: 1.770.898.917.304)', 3094266112572, 'đồng', 'Q3/26', 'tr.7 (PDF 9), mã 61', 'B7', 'khớp số NSI 3.094,3 tỷ'),
        ('LN sau thuế cổ đông không kiểm soát quý (Q3/25: 12.766.716.681)', 426868155334, 'đồng', 'Q3/26', 'tr.7 (PDF 9), mã 62', None,
         '3.521.134.267.906 − 3.094.266.112.572'),
        ('LN sau thuế công ty mẹ 9 tháng', 9111243938690, 'đồng', '9T/26', 'tr.7 (PDF 9), mã 61', 'B8', None),
        ('Doanh thu thuần 9 tháng', 147826814378941, 'đồng', '9T/26', 'tr.6 (PDF 8), mã 10', None, None),
        ('Lưu chuyển tiền thuần từ HĐKD 9 tháng (9T/25: 6.708.012.370.123)', 3043566595633, 'đồng', '9T/26', 'tr.8 (PDF 10), mã 20', None, None),
        ('Tăng hàng tồn kho 9 tháng (dòng tiền)', -7953171244671, 'đồng', '9T/26', 'tr.8 (PDF 10), mã 10', None, None),
        ('Tiền chi cho vay, mua công cụ nợ 9 tháng', -47923710174547, 'đồng', '9T/26', 'tr.8 (PDF 10), mã 23', None, None),
        ('Lưu chuyển tiền thuần từ hoạt động đầu tư 9 tháng', -10477624001312, 'đồng', '9T/26', 'tr.8 (PDF 10), mã 30', None, None),
    ],
)

NHAN_XET = dict(
    CTG=['Nợ nhóm 2 tăng 33% và nhóm 3 tăng 5 lần trong 9 tháng (1.491 → 7.523 tỷ) dù tỷ lệ nợ xấu chỉ 1,10% → 1,20%: nhóm 5 giảm nhờ xử lý '
         '14.195 tỷ bằng dự phòng. Nợ xấu "mới hình thành" lớn hơn con số tỷ lệ cho thấy.',
         'Lãi thuần hoạt động khác 3.112 tỷ/quý là CHÊNH của thu 8.170 tỷ và chi 5.058 tỷ (Q3/25 chi chỉ 458 tỷ) — cần thuyết minh để tách thu '
         'hồi nợ đã xử lý; không phải nguồn thu đều.',
         'Thuyết minh 24 (tr.47) của ngân hàng chỉ giải trình 2 khoản: lãi thuần +4.640 tỷ, dự phòng +1.917 tỷ.'],
    MWG=['Dòng tiền HĐKD 9 tháng 3.044 tỷ, bằng 0,33 lần LNST 9T (9.634 tỷ) và chỉ còn 45% cùng kỳ (6.708 tỷ) — chủ yếu do tồn kho tăng '
         '7.953 tỷ. Câu hỏi "lãi chưa thành tiền" của bot (0,22, theo 4 quý) được BCTC gốc xác nhận về hướng.',
         'Lợi ích cổ đông không kiểm soát quý 427 tỷ (Q3/25: 12,8 tỷ) = 12% LNST — cần thuyết minh (khả năng do thay đổi sở hữu ở công ty con).',
         'Doanh thu tài chính 1.162 tỷ/quý = 27% LN trước thuế; lãi trước thuế không tính tài chính ≈ 3.542 tỷ.'],
)

DONG_MAU_THUAN = dict(
    CTG=('Tỷ lệ nợ xấu 30/09/2026', 'BCTC gốc tr.37: nợ nhóm 3–5 = 25.781.262 / cho vay 2.141.457.799 triệu đồng = 1,204% → 1,2% đúng; '
                                    '2,89% không có trong báo cáo'),
)


def ap(hs: dict, ma: str) -> dict:
    hs['nguon_ct'] = [n for n in hs.get('nguon_ct') or [] if n['id'] != 'G0'] + [NGUON[ma]]
    giu = [s for s in hs.get('so_lieu') or [] if not str(s.get('id', '')).startswith('G')]
    goc = {}
    them = []
    for k, (ct, v, dv, ky, tr, b, kiem) in enumerate(SO[ma], 1):
        them.append(dict(id=f'G{k}', chi_tieu=ct, gia_tri=v, don_vi=dv, ky=ky, nguon='G0', trang=tr, trang_thai='VERIFIED',
                         cach_tinh=kiem, ngay_kiem=NGAY, nguoi_kiem=NGUOI))
        if b:
            goc[b] = (f'G{k}', v, dv)
    for s in giu:
        if s.get('id') in goc:
            gid, v, dv = goc[s['id']]
            ty = v / (1e3 if dv == 'triệu đồng' else 1e9)
            lech = abs(ty - s['gia_tri']) / max(abs(ty), 1e-9) if isinstance(s.get('gia_tri'), (int, float)) else None
            s['doi_chieu_goc'] = (f'khớp {gid} (lệch {lech:.2%})' if lech is not None and lech <= 0.005
                                  else f'LỆCH {gid}: gốc {ty:,.1f} tỷ' if lech is not None else f'xem {gid}')
    hs['so_lieu'] = giu + them
    for m in hs.get('mau_thuan') or []:                     # đóng mâu thuẫn mà số gốc trả lời được
        if ma in DONG_MAU_THUAN and DONG_MAU_THUAN[ma][0] in str(m.get('chi_tieu')):
            m.update(da_dong=True, dong_boi=DONG_MAU_THUAN[ma][1], ngay_dong=NGAY)
    hs['nhan_xet_bctc_goc'] = NHAN_XET[ma]
    hs['nguon_goc_con_thieu'] = [x for x in hs.get('nguon_goc_con_thieu') or []
                                 if not x.startswith('BCTC hợp nhất Q3/26 gốc') and not x.startswith('lưu chuyển tiền')
                                 and not x.startswith('doanh thu và chi phí tài chính') and not x.startswith('nợ nhóm 2 và từng nhóm')]
    qa = dict(hs.get('qa') or {})
    qa.update(phien_ban=3, ngay=NGAY, trang_thai='NEEDS_EVIDENCE',
              ghi_chu=f'Phiên 4: {len(them)} số Q3/26 VERIFIED từ BCTC gốc (có số trang). Chưa QA_PASS: còn thiếu catalyst đo được '
                      'và văn xuôi chưa đối chiếu — cần người review.')
    hs['qa'] = qa
    return hs


def main(argv) -> int:
    d = Path(argv[1])
    for ma in SO:
        f = d / f'{ma}.json'
        hs = ap(json.loads(f.read_text(encoding='utf-8')), ma)
        f.write_text(json.dumps(hs, ensure_ascii=False, indent=1), encoding='utf-8')
        lech = [s['id'] + ' ' + s['doi_chieu_goc'] for s in hs['so_lieu'] if 'LỆCH' in str(s.get('doi_chieu_goc'))]
        print(ma, sum(1 for s in hs['so_lieu'] if s['trang_thai'] == 'VERIFIED'), 'VERIFIED · báo chí lệch gốc:', lech or 'không')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
