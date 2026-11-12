# -*- coding: utf-8 -*-
"""Đối chiếu số Q3/26 của hồ sơ v2 với bài báo đã ĐỌC TOÀN VĂN (12/11/2026, phiên 2) — VCB, CTG, MWG.

Quy tắc (không nới):
  · Bài báo là nguồn THỨ CẤP → trạng thái tối đa SECONDARY. VERIFIED chỉ khi có BCTC gốc + số trang: phiên này CHƯA có.
  · Mỗi số ghi nguồn, ngày đăng, ngày kiểm, và phép kiểm chéo đã làm (`doi_chieu`): khớp số NSI, khớp nguồn thứ hai,
    hoặc khớp phép cộng trừ trong chính bài. Số chỉ có một nguồn và không kiểm chéo được ghi rõ "một nguồn".
  · Số mâu thuẫn giữa các nguồn KHÔNG đưa vào so_lieu; ghi vào `mau_thuan` để người review xử lý.
  · Chạy lại không thêm dòng trùng (id cố định B1…); không sửa các dòng S* của NSI ngoài việc cập nhật dòng báo chí cũ.

Chạy: python3 -I doi_chieu_bao_chi.py <thư mục ho_so_v2>
"""
import json
import sys
from pathlib import Path

NGAY_KIEM = '2026-11-12'
NGUOI = 'Claude (đọc toàn văn bài báo qua WebFetch; chưa có BCTC gốc)'

NGUON = dict(
    VCB=[dict(id='N3', loai='BAO_CHI', ten='MekongAsean: "Lãi ngoại hối gấp đôi, Vietcombank đẩy mạnh dự phòng quý 3"', ky='Q3/26',
              ngay='2026-10-31', url_hoac_so_van_ban='https://mekongasean.vn/lai-ngoai-hoi-gap-doi-vietcombank-day-manh-du-phong-quy-3-61301.html',
              trang=None, ghi_chu='bài không nói rõ hợp nhất hay riêng lẻ; LNST khớp số NSI (cổ đông mẹ) trong 0,1%'),
         dict(id='N4', loai='BAO_CHI', ten='Báo Đấu thầu: "Ngân hàng báo lãi lớn, áp lực chi phí tăng cao"', ky='Q3/26', ngay=None,
              url_hoac_so_van_ban='https://baodauthau.vn/ngan-hang-bao-lai-lon-ap-luc-chi-phi-tang-cao-post211655.html', trang=None,
              ghi_chu='chỉ đọc trích đoạn kết quả tìm kiếm')],
    CTG=[dict(id='N3', loai='BAO_CHI', ten='MekongAsean: "VietinBank soán \'ngôi vương\' về lợi nhuận quý 3 của Vietcombank"', ky='Q3/26',
              ngay='2026-11-02', url_hoac_so_van_ban='https://mekongasean.vn/vietinbank-soan-ngoi-vuong-ve-loi-nhuan-quy-3-cua-vietcombank-61386.html',
              trang=None, ghi_chu='bài ghi rõ BCTC hợp nhất'),
         dict(id='N4', loai='BAO_CHI', ten='BBW: "VietinBank trích lập gần 7.800 tỉ đồng dự phòng quý III, lợi nhuận vẫn tăng 29%"', ky='Q3/26',
              ngay='2026-11-03', url_hoac_so_van_ban='https://bbw.vn/vietinbank-trich-lap-gan-7800-ti-dong-du-phong-quy-iii-loi-nhuan-van-tang-29-61285.html',
              trang=None, ghi_chu='chỉ đọc trích đoạn kết quả tìm kiếm')],
    MWG=[dict(id='N3', loai='BAO_CHI', ten='VietBao: "Bức tranh tài sản hơn 107.000 tỷ đồng của Thế Giới Di Động có gì đáng chú ý?"', ky='Q3/26',
              ngay='2026-10-29', url_hoac_so_van_ban='https://vietbao.vn/buc-tranh-tai-san-hon-107000-ty-dong-cua-the-gioi-di-dong-co-gi-dang-chu-y-613623.html',
              trang=None, ghi_chu='bài ghi rõ BCTC hợp nhất quý III/2026')],
)

# (chỉ tiêu, giá trị, đơn vị, kỳ, nguồn, đối chiếu)
SO = dict(
    VCB=[
        ('Thu nhập lãi thuần quý', 20386, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn (bài đọc toàn văn)'),
        ('Lãi thuần kinh doanh ngoại hối quý', 2576, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn'),
        ('Chi phí hoạt động quý', 8029, 'tỷ đồng', 'Q3/26', 'N3', 'cộng với LN trước dự phòng = 25.431 = "doanh thu quý theo NSI" S13 (25.431,1) → số NSI của ngân hàng là TỔNG THU NHẬP HOẠT ĐỘNG'),
        ('Lợi nhuận trước dự phòng quý', 17402, 'tỷ đồng', 'Q3/26', 'N3', '17.402 − 6.184 = 11.218 (khớp LNTT)'),
        ('Chi phí dự phòng rủi ro tín dụng quý (cùng kỳ 776)', 6184, 'tỷ đồng', 'Q3/26', 'N3', 'khớp N4 (6.184,10; cùng kỳ 775,58)'),
        ('LN trước thuế quý', 11218, 'tỷ đồng', 'Q3/26', 'N3', 'khớp N4 (11.217,67; −0,19% so cùng kỳ)'),
        ('LN sau thuế quý (toàn bộ)', 9041, 'tỷ đồng', 'Q3/26', 'N3', 'NSI S14 ghi 9.033,3 (phần cổ đông mẹ) — lệch 0,1%, cùng chiều +0,1–0,2% so cùng kỳ'),
        ('LN trước thuế 9 tháng', 40440, 'tỷ đồng', '9T/26', 'N3', 'khớp N4 (40.440,05; +22,05%)'),
        ('Chi phí dự phòng 9 tháng', 9180, 'tỷ đồng', '9T/26', 'N3', 'một nguồn'),
        ('Nợ xấu (nhóm 3–5) cuối kỳ', 12818, 'tỷ đồng', '30/09/2026', 'N3', 'nhóm 3 + 4 + 5 trong bài = 2.571 + 1.657 + 8.589 = 12.817'),
        ('Nợ nhóm 3 cuối kỳ (đầu năm 761)', 2571, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Nợ nhóm 4 cuối kỳ (đầu năm 302)', 1657, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Nợ nhóm 5 cuối kỳ (đầu năm 8.651)', 8589, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Tỷ lệ nợ xấu cuối kỳ (đầu năm 0,58%)', 0.71, '%', '30/09/2026', 'N3', '12.818 / ~1.816.000 = 0,706% (khớp phép chia)'),
        ('Cho vay khách hàng cuối kỳ (làm tròn, +8,5% từ đầu năm)', 1816000, 'tỷ đồng', '30/09/2026', 'N3', 'bài ghi "hơn 1.816.000" — số làm tròn'),
    ],
    CTG=[
        ('Thu nhập lãi thuần quý', 21816, 'tỷ đồng', 'Q3/26', 'N3', 'khớp N4 (21.816; +27%)'),
        ('Lãi thuần dịch vụ quý', 2487, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn'),
        ('Thu nhập hoạt động khác (thuần) quý', 3112, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn'),
        ('Tổng thu nhập hoạt động quý', 28654, 'tỷ đồng', 'Q3/26', 'N3', 'khớp NSI S13 (28.654,1) → số NSI là TỔNG THU NHẬP HOẠT ĐỘNG; tổng 7 cấu phần trong bài = 28.654'),
        ('Chi phí hoạt động quý', 7185, 'tỷ đồng', 'Q3/26', 'N3', '28.654 − 7.185 = 21.469 (khớp LN trước dự phòng)'),
        ('Chi phí dự phòng rủi ro quý', 7780, 'tỷ đồng', 'Q3/26', 'N3', 'khớp N4 (7.780; quý I 7.701, quý II 5.300)'),
        ('LN trước thuế quý', 13689, 'tỷ đồng', 'Q3/26', 'N3', 'khớp N4 và 21.469 − 7.780 = 13.689'),
        ('LN trước thuế 9 tháng', 39557, 'tỷ đồng', '9T/26', 'N3', 'một nguồn'),
        ('LN sau thuế 9 tháng (toàn bộ)', 31615, 'tỷ đồng', '9T/26', 'N3', 'NSI 3 quý (cổ đông mẹ) = 8.917,0 + 11.740,1 + 10.834,8 = 31.491,9 — lệch 0,4%'),
        ('Chi phí dự phòng 9 tháng', 20781, 'tỷ đồng', '9T/26', 'N3', '7.701 + 5.300 + 7.780 = 20.781 (khớp N4)'),
        ('Nợ xấu (nhóm 3–5) cuối kỳ (+17,6% từ đầu năm)', 25781, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Cho vay khách hàng cuối kỳ', 2141458, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Tỷ lệ nợ xấu cuối kỳ (đầu năm 1,1%)', 1.2, '%', '30/09/2026', 'N3', '25.781 / 2.141.458 = 1,204% (khớp phép chia)'),
        ('Dự phòng rủi ro cho vay khách hàng cuối kỳ (đầu năm 34.810)', 41353, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Tỷ lệ bao phủ nợ xấu cuối kỳ (đầu năm 159%)', 160, '%', '30/09/2026', 'N3', '41.353 / 25.781 = 160,4% (khớp phép chia)'),
    ],
    MWG=[
        ('Doanh thu thuần quý', 52613, 'tỷ đồng', 'Q3/26', 'N3', 'khớp NSI S13 (52.613,6)'),
        ('Giá vốn hàng bán quý', 41192, 'tỷ đồng', 'Q3/26', 'N3', '52.613 − 41.192 = 11.421 (khớp lợi nhuận gộp)'),
        ('Lợi nhuận gộp quý', 11421, 'tỷ đồng', 'Q3/26', 'N3', 'biên gộp 21,7%'),
        ('Chi phí bán hàng quý', 6887, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn'),
        ('Chi phí quản lý doanh nghiệp quý', 992, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn'),
        ('LN sau thuế quý (toàn bộ)', 3521, 'tỷ đồng', 'Q3/26', 'N3', 'một nguồn'),
        ('LN sau thuế quý thuộc cổ đông mẹ', 3094, 'tỷ đồng', 'Q3/26', 'N3', 'khớp NSI S14 (3.094,3) → lợi ích cổ đông thiểu số 427 tỷ (12% LNST) cần đọc thuyết minh'),
        ('LN sau thuế 9 tháng thuộc cổ đông mẹ', 9111, 'tỷ đồng', '9T/26', 'N3', 'NSI 3 quý = 2.714,4 + 3.302,5 + 3.094,3 = 9.111,2 (khớp)'),
        ('Tổng tài sản', 107392, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn (2 bài cùng số)'),
        ('Đầu tư tài chính ngắn hạn', 53315, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Tiền và tương đương tiền', 6456, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Hàng tồn kho', 35054, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Vay ngắn hạn', 27774, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
        ('Tổng nợ phải trả', 54997, 'tỷ đồng', '30/09/2026', 'N3', 'một nguồn'),
    ],
)

MAU_THUAN = dict(
    CTG=[dict(chi_tieu='Tỷ lệ nợ xấu 30/09/2026', gia_tri_a='1,2% (MekongAsean; khớp 25.781 / 2.141.458)', gia_tri_b='2,89% (VnBusiness "Lợi nhuận Big 3 tăng mạnh…")',
              xu_ly='dùng 1,2% vì khớp phép chia từ số tuyệt đối; 2,89% không khớp số nào đã đọc — cần BCTC gốc để đóng')],
    VCB=[dict(chi_tieu='LN trước thuế Q3/26', gia_tri_a='11.218 tỷ (MekongAsean, Báo Đấu thầu, VnBusiness "Big 3")', gia_tri_b='14.567 tỷ (VnBusiness dẫn báo cáo MBS — số ƯỚC TÍNH trước công bố)',
              xu_ly='14.567 là dự báo, không phải số báo cáo; không dùng'),
         dict(chi_tieu='Văn xuôi hồ sơ cũ: "nợ xấu khoảng 0,61%, bao phủ khoảng 279%"', gia_tri_a='0,71% tại 30/09/2026 (N3)', gia_tri_b='0,61% (hồ sơ cũ, không kỳ/nguồn)',
              xu_ly='văn xuôi đã lỗi thời — phải viết lại; tỷ lệ bao phủ Q3/26 CHƯA có nguồn (SOURCE_PENDING)')],
)

CON_THIEU = dict(
    VCB=['BCTC hợp nhất Q3/26 gốc + số trang', 'NIM', 'CASA', 'chi phí vốn', 'nợ nhóm 2', 'tỷ lệ bao phủ nợ xấu', 'CAR',
         'lý do nợ nhóm 3–4 tăng 3–5 lần trong 9 tháng (thuyết minh cho vay theo ngành/khách hàng)'],
    CTG=['BCTC hợp nhất Q3/26 gốc + số trang', 'NIM', 'CASA', 'chi phí vốn', 'nợ nhóm 2 và từng nhóm 3/4/5', 'CAR',
         'cấu phần "thu nhập hoạt động khác" 3.112 tỷ (thu hồi nợ đã xử lý? — không đều)', 'LN sau thuế quý toàn bộ'],
    MWG=['BCTC hợp nhất Q3/26 gốc + số trang', 'lưu chuyển tiền từ HĐKD 9 tháng (để kiểm tỷ lệ tiền KD/LN 0,22 của bot)',
         'doanh thu và chi phí tài chính quý', 'phải trả người bán', 'thuyết minh lợi ích cổ đông thiểu số 427 tỷ',
         'biên gộp theo chuỗi', 'cơ cấu 53.315 tỷ đầu tư tài chính ngắn hạn (tiền gửi/trái phiếu/cho vay)'],
)


def ap(hs: dict, ma: str) -> dict:
    co = {n['id'] for n in hs.get('nguon_ct') or []}
    hs['nguon_ct'] = [n for n in hs.get('nguon_ct') or [] if n['id'] not in {x['id'] for x in NGUON[ma]}] + NGUON[ma]
    # bỏ dòng báo chí cũ (lấy từ tóm tắt tìm kiếm, SOURCE_PENDING) và mọi dòng B* cũ → ghi lại từ bảng trên (idempotent)
    giu = [s for s in hs.get('so_lieu') or [] if not str(s.get('id', '')).startswith('B')
           and not (s.get('nguon') == 'N3' and s.get('trang_thai') == 'SOURCE_PENDING')]
    for k, s in enumerate(giu, 1):
        if str(s.get('id', '')).startswith('S'):
            s['id'] = f'S{k}'
    them = [dict(id=f'B{k}', chi_tieu=ct, gia_tri=v, don_vi=dv, ky=ky, nguon=ng, trang_thai='SECONDARY', cach_tinh=None,
                 ngay_kiem=NGAY_KIEM, nguoi_kiem=NGUOI, doi_chieu=dc) for k, (ct, v, dv, ky, ng, dc) in enumerate(SO[ma], 1)]
    hs['so_lieu'] = giu + them
    hs['mau_thuan'] = MAU_THUAN.get(ma, [])
    hs['nguon_goc_con_thieu'] = CON_THIEU[ma]
    qa = dict(hs.get('qa') or {})
    qa.update(phien_ban=2, trang_thai='NEEDS_EVIDENCE', ngay=NGAY_KIEM,
              ghi_chu=f'Phiên 2: thêm {len(them)} số Q3/26 từ bài báo đã đọc toàn văn, có kiểm chéo (SECONDARY). 0 số VERIFIED — '
                      'chưa có BCTC gốc/số trang nên CHƯA QA_PASS.')
    hs['qa'] = qa
    _ = co
    return hs


def main(argv) -> int:
    d = Path(argv[1])
    for ma in SO:
        f = d / f'{ma}.json'
        hs = ap(json.loads(f.read_text(encoding='utf-8')), ma)
        f.write_text(json.dumps(hs, ensure_ascii=False, indent=1), encoding='utf-8')
        print(ma, len(hs['so_lieu']), 'dòng số ·', sum(1 for s in hs['so_lieu'] if s['trang_thai'] == 'VERIFIED'), 'VERIFIED ·',
              len(hs['mau_thuan']), 'mâu thuẫn')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
