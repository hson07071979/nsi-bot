# -*- coding: utf-8 -*-
"""Dung file Excel tam soat ban 2 cho HAG va KDH tu file da cap nhat Q3/26 (ban 1)."""
import sys, shutil, re
import openpyxl
from openpyxl.styles import Font, Alignment
from xl import *
from so_lieu_v2 import *
from noi_dung import *
import tinh
CP = "'Định giá'!$B$6"

SRC = '/home/claude/gs/out/GS_{m} - Tam soat cp - 11.2026.xlsx'
DST = '/home/claude/gs/out/v2/GS_{m} - Tam soat cp - 11.2026.xlsx'


def them_nguon(wb):
    ws = wb.create_sheet('Nguồn')
    rong_cot(ws, [8, 70, 70, 22])
    r = tieu_de(ws, 1, 'SỔ NGUỒN (bản 2.3, 09/11/2026)')
    r = dau_bang(ws, r + 1, ['Mã', 'Tài liệu', 'Đường dẫn', 'Lấy ngày'])
    for i, (t, u) in enumerate(NGUON_CHUNG, 1):
        o(ws, r, 1, f'S{i:02d}'); o(ws, r, 2, t, wrap=True)
        c = o(ws, r, 3, u)
        if u.startswith('http'):
            c.hyperlink = u
        o(ws, r, 4, '07–09/11/2026'); r += 1
    ghi_chu(ws, r + 1, 'Chưa có số trang/thuyết minh cho từng số; chưa có cột kỳ, ngày công bố, điều chỉnh hồi tố cho từng nguồn — việc của vòng sau.', merge_to=4)


def lam_thong_tin_chung(wb, ten, mo_ta, bang_cot, bang, moc, tieu, vi_tri=0):
    if 'Thông tin chung' in wb.sheetnames:
        del wb['Thông tin chung']
    ws = wb.create_sheet('Thông tin chung', vi_tri)
    rong_cot(ws, [24, 26, 24, 28, 18, 34, 30, 26])
    r = tieu_de(ws, 1, f'{ten} — THÔNG TIN CHUNG (cập nhật 08/11/2026, số liệu đến BCTC Q3/2026)')
    r = ghi_chu(ws, r, 'Đơn vị tiền: tỷ đồng, trừ khi ghi khác. Nguồn ghi ở cột cuối từng bảng và sheet "Định giá".', merge_to=8)
    r += 1
    r = tieu_de(ws, r, 'A. Doanh nghiệp làm gì')
    for nhan, text in mo_ta:
        r = doan_van(ws, r, nhan, text)
    r += 1
    r = tieu_de(ws, r, tieu)
    r = dau_bang(ws, r, bang_cot)
    for row in bang:
        for j, v in enumerate(row):
            o(ws, r, 1 + j, v, wrap=True, bold=(j == 0), italic=(j == len(row) - 1))
        ws.row_dimensions[r].height = max(30, 14 * (max(len(str(x)) for x in row) // 26 + 1))
        r += 1
    r += 1
    r = tieu_de(ws, r, 'C. Khi nào doanh thu, lợi nhuận về (2026–2030)')
    r = dau_bang(ws, r, ['Thời điểm', 'Sự kiện', '', '', 'Ảnh hưởng lên doanh thu / lãi'])
    for t, sk, ah in moc:
        o(ws, r, 1, t, bold=True)
        o(ws, r, 2, sk, wrap=True); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        o(ws, r, 5, ah, wrap=True); ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=8)
        ws.row_dimensions[r].height = 30
        r += 1
    ws.sheet_view.showGridLines = False
    return ws


# ================================================================== HAG
def hag():
    wb = openpyxl.load_workbook(SRC.format(m='HAG'))
    lam_thong_tin_chung(wb, 'HAG — CTCP Hoàng Anh Gia Lai', HAG_MO_TA, HAG_BANG_MANG_COT, HAG_BANG_MANG, HAG_MOC,
                        'B. Từng mảng: quy mô, vốn, tiến độ, khi nào có tiền')

    # ---------------- Mảng kinh doanh
    ws = wb.create_sheet('Mảng kinh doanh', 1)
    rong_cot(ws, [40] + [11] * 10)
    r = tieu_de(ws, 1, 'HAG — DOANH THU, GIÁ VỐN, LÃI GỘP THEO MẢNG (tỷ đồng)')
    r = ghi_chu(ws, r, '2021–2025: thuyết minh BCTC năm (theo sheet "PT theo nganh" của file mẫu). Q1/26*: BCTC Q1 công bố lần đầu (tự lập, ghi hàng hóa theo tổng). '
                     '6T/26: số soát xét = 9T/26 − Q3/26 (kiểm toán đổi sang ghi hàng hóa theo thuần nên không trừ được ra Q2 riêng cho mảng hàng hóa). '
                     'Q3/26, 9T/26, 9T/25: BCTC hợp nhất Q3/2026, thuyết minh 27–28.', merge_to=11)
    ws.row_dimensions[2].height = 45
    r += 1
    hang = {}
    for khoi, kh in (('DOANH THU', 'dt'), ('GIÁ VỐN', 'gv')):
        r = dau_bang(ws, r, [khoi] + HAG_COT)
        r0 = r
        for ten in HAG_MANG:
            o(ws, r, 1, ten, bold=ten in HAG_TONG_KEYS)
            for j, v in enumerate(HAG_MANG[ten][kh]):
                o(ws, r, 2 + j, v, fmt=SO1)
            hang[(kh, ten)] = r
            r += 1
        o(ws, r, 1, 'Tổng (= trái cây + HH&DV gộp + heo + khác)', bold=True, fill=XAM)
        for j in range(len(HAG_COT)):
            col = get_column_letter(2 + j)
            refs = '+'.join(f'{col}{hang[(kh, t)]}' for t in HAG_TONG_KEYS)
            o(ws, r, 2 + j, f'={refs}', fmt=SO1, bold=True, fill=XAM)
        hang[(kh, 'tong')] = r
        r += 2
    r = dau_bang(ws, r, ['LÃI GỘP'] + HAG_COT)
    for ten in list(HAG_MANG) + ['tong']:
        o(ws, r, 1, 'Tổng' if ten == 'tong' else ten, bold=ten in HAG_TONG_KEYS + ['tong'])
        for j in range(len(HAG_COT)):
            col = get_column_letter(2 + j)
            a, b = hang[('dt', ten)], hang[('gv', ten)]
            o(ws, r, 2 + j, f'=IF(ISNUMBER({col}{a}),{col}{a}-{col}{b},"")', fmt=SO1)
        hang[('lg', ten)] = r
        r += 1
    r += 1
    r = dau_bang(ws, r, ['BIÊN LÃI GỘP'] + HAG_COT)
    for ten in list(HAG_MANG) + ['tong']:
        o(ws, r, 1, 'Tổng' if ten == 'tong' else ten)
        for j in range(len(HAG_COT)):
            col = get_column_letter(2 + j)
            a, b = hang[('lg', ten)], hang[('dt', ten)]
            o(ws, r, 2 + j, f'=IF(AND(ISNUMBER({col}{b}),{col}{b}<>0),{col}{a}/{col}{b},"")', fmt=PT)
        r += 1
    r += 1
    r = dau_bang(ws, r, ['TỶ TRỌNG DOANH THU'] + HAG_COT)
    for ten in HAG_TONG_KEYS:
        o(ws, r, 1, ten)
        for j in range(len(HAG_COT)):
            col = get_column_letter(2 + j)
            o(ws, r, 2 + j, f'={col}{hang[("dt", ten)]}/{col}{hang[("dt", "tong")]}', fmt=PT)
        r += 1
    r += 1
    r = tieu_de(ws, r, 'Trái cây theo quý — để nhìn xu hướng mảng chính')
    r = dau_bang(ws, r, ['Quý', 'Doanh thu', 'Giá vốn', 'Lãi gộp', 'Biên gộp', 'So cùng kỳ'])
    q0 = r
    for i, (q, dt, gv) in enumerate(HAG_TRAI_CAY_QUY):
        o(ws, r, 1, q, bold=True); o(ws, r, 2, dt, fmt=SO1); o(ws, r, 3, gv, fmt=SO1)
        o(ws, r, 4, f'=B{r}-C{r}', fmt=SO1); o(ws, r, 5, f'=D{r}/B{r}', fmt=PT)
        o(ws, r, 6, f'=B{r}/B{r-4}-1' if i >= 4 else '', fmt=PT)
        r += 1
    r = ghi_chu(ws, r, 'Q2/25 = 9T/25 − Q1/25 − Q3/25; Q4/25 = cả năm 2025 − 9T/25; Q2/26 = 6T/26 soát xét − Q1/26. '
                     'Sản lượng chuối Q1/26: 108.557 tấn, giá 11,66 triệu/tấn (OCBS). BCTC không công bố sản lượng theo quý.', merge_to=11)
    r += 1
    r = tieu_de(ws, r, 'Lợi nhuận công ty mẹ theo quý: báo cáo và kinh doanh chính')
    r = dau_bang(ws, r, ['Quý', 'LN mẹ báo cáo', 'Sau loại khoản một lần', 'Chênh lệch', 'Khoản đã loại'])
    for q, bc, loi, gc in HAG_LN_QUY:
        o(ws, r, 1, q, bold=True); o(ws, r, 2, bc, fmt=SO1); o(ws, r, 3, loi, fmt=SO1)
        o(ws, r, 4, f'=IF(ISNUMBER(C{r}),B{r}-C{r},"")', fmt=SO1); o(ws, r, 5, gc, italic=True)
        r += 1
    r = ghi_chu(ws, r, 'Loại: DATC miễn lãi trái phiếu 1.534,5 tỷ (Q1 ghi ~750,5 vào chi phí tài chính, Q2 đảo lại và ghi đủ vào thu nhập khác → ròng Q2 ~784,0) và lãi thanh lý HNG ~46,4 tỷ Q1 (OCBS). '
                     'Giả định cơ sở: không chịu thuế, 100% thuộc mẹ (kịch bản chưa xác minh). Kịch bản khác: gán toàn bộ thuế 6T (85,9 tỷ) vào khoản miễn → +85,9 tỷ. Không phải cận trên/dưới. '
                     'Q4/25 có ~1.056 tỷ miễn lãi và −369 tỷ lỗ thanh lý vườn: chưa tách đủ nên để trống.', merge_to=11)
    ws.row_dimensions[r - 1].height = 45
    ws.freeze_panes = 'B4'

    # ---------------- Ước tính
    ws = wb.create_sheet('Ước tính Q4-26 & 2027', 2)
    rong_cot(ws, [42, 16, 11, 11, 11, 70])
    r = tieu_de(ws, 1, 'HAG — ƯỚC TÍNH QUÝ 4/2026 VÀ NĂM 2027, TỪ DƯỚI LÊN THEO TỪNG MẢNG')
    r = ghi_chu(ws, r, 'Cách làm: doanh thu mỗi mảng = diện tích × năng suất × giá (hoặc doanh thu quý gần nhất); lãi gộp = doanh thu × biên gộp; '
                     'trừ chi phí bán hàng, quản lý, lãi vay; cộng doanh thu tài chính; trừ thuế và phần cổ đông thiểu số. '
                     'Ô màu vàng là giả định — sửa ô đó thì toàn bộ kết quả và sheet "Định giá" tự tính lại.', merge_to=6)
    ws.row_dimensions[2].height = 42
    r += 1
    r = tieu_de(ws, r, '1. Giả định quý 4/2026')
    r, v4 = bang_gia_dinh(ws, r, HAG_GD_Q4)
    r += 1
    r = tieu_de(ws, r, '2. Kết quả quý 4/2026')
    r = dau_bang(ws, r, ['Chỉ tiêu', '', 'Thấp', 'Cơ sở', 'Cao', 'Đối chiếu'])
    dong4 = [
        ('Chuối – doanh thu', '{ch_sl}*{ch_gia}/1000', '{ch_sl}*{ch_gia}/1000*{ch_bien}/100'),
        ('Sầu riêng Lào – doanh thu', '{sr_ha}*{sr_ns}*{sr_gia}/1000', '{sr_ha}*{sr_ns}*{sr_gia}/1000*{sr_bien}/100'),
        ('Dâu tằm – doanh thu', '{dau}', '{dau}*{dau_bien}/100'),
        ('Hàng hóa – doanh thu', '{hh}', '{hh}*{hh_bien}/100'),
        ('Dịch vụ – doanh thu', '{dv}', '{dv}*{dv_bien}/100'),
        ('Heo – doanh thu', '{heo}', '{heo}*{heo_bien}/100'),
    ]
    q4 = {}
    rdt, rlg = [], []
    for ten, f_dt, f_lg in dong4:
        o(ws, r, 1, ten)
        for j, c in enumerate('CDE'):
            o(ws, r, 3 + j, cong_thuc(f_dt, v4, c), fmt=SO1)
        rdt.append(r); r += 1
    for ten, f_dt, f_lg in dong4:
        o(ws, r, 1, ten.replace('doanh thu', 'lãi gộp'))
        for j, c in enumerate('CDE'):
            o(ws, r, 3 + j, cong_thuc(f_lg, v4, c), fmt=SO1)
        rlg.append(r); r += 1

    def tong(nhan, rows, key, doi_chieu=''):
        nonlocal r
        o(ws, r, 1, nhan, bold=True, fill=XAM)
        for j, c in enumerate('CDE'):
            o(ws, r, 3 + j, '=' + '+'.join(f'{c}{x}' for x in rows), fmt=SO1, bold=True, fill=XAM)
        o(ws, r, 6, doi_chieu, italic=True)
        q4[key] = r; r += 1

    def dong(nhan, mau, key, doi_chieu='', fmt=SO1, bold=False):
        nonlocal r
        o(ws, r, 1, nhan, bold=bold)
        for j, c in enumerate('CDE'):
            f = mau.replace('#', c)
            o(ws, r, 3 + j, '=' + f, fmt=fmt, bold=bold)
        o(ws, r, 6, doi_chieu, italic=True)
        q4[key] = r; r += 1

    tong('Doanh thu thuần', rdt, 'dt', 'Q4/25: 1.829,7 · Q3/26: 1.908,9')
    tong('Lãi gộp', rlg, 'lg', 'Q4/25: 491,8 · Q3/26: 871,0')
    dong('Biên lãi gộp', f'#{q4["lg"]}/#{q4["dt"]}', 'bien', 'Q3/26: 45,6%', fmt=PT)
    dong('Chi phí bán hàng + quản lý', f'-#{v4["cp_bh"]}', 'cp')
    dong('Chi phí lãi vay', f'-#{v4["lai_vay"]}', 'lv')
    dong('Doanh thu tài chính', f'#{v4["tc_thu"]}', 'tc')
    dong('Lãi/lỗ khác', f'#{v4["khac"]}', 'kh')
    dong('Lợi nhuận trước thuế', f'#{q4["lg"]}+#{q4["cp"]}+#{q4["lv"]}+#{q4["tc"]}+#{q4["kh"]}', 'lntt', 'Q3/26: 487,7', bold=True)
    dong('Lợi nhuận sau thuế', f'#{q4["lntt"]}-MAX(#{q4["lntt"]},0)*#{v4["thue"]}/100', 'lnst', 'Q3/26: 470,3 (lỗ không tạo lợi ích thuế)')
    dong('LỢI NHUẬN CÔNG TY MẸ QUÝ 4/2026', f'#{q4["lnst"]}*(1-#{v4["ts"]}/100)', 'me', 'Q3/26: 405,8 · Q4/25 lõi: không so được', bold=True)
    dong('Cả năm 2026: sau loại khoản một lần (9T từ sheet HAG dòng 28 + Q4)', f'SUM(HAG!$O$28:$Q$28)/1000+#{q4["me"]}', 'nam26', 'Kế hoạch LNST 2026: 4.202 (gồm miễn lãi)', bold=True)
    dong('Cả năm 2026: lãi báo cáo (9T + Q4)', f"SUM('SL TC theo Quý'!$N$7:$P$7)/1000+#{q4['me']}", 'nam26bc')
    dong('EPS 2026 sau loại khoản một lần (đ)', f'#{q4["nam26"]}/{CP}*1000', 'eps26', 'Số cổ phiếu: 1.267,4 triệu', fmt=SO)

    r += 1
    r = tieu_de(ws, r, '3. Giả định năm 2027')
    r, v7 = bang_gia_dinh(ws, r, HAG_GD_27)
    r += 1
    r = tieu_de(ws, r, '4. Kết quả năm 2027')
    r = dau_bang(ws, r, ['Chỉ tiêu', '', 'Thấp', 'Cơ sở', 'Cao', 'Đối chiếu'])
    dong7 = [
        ('Chuối', '{ch_ha}*{ch_ns}*{ch_gia}/1000', '{ch_bien}'),
        ('Sầu riêng Việt Nam', '{srvn_ha}*{srvn_ns}*{srvn_gia}/1000', '{sr_bien}'),
        ('Sầu riêng Lào', '{srl_ha}*{srl_ns}*{srl_gia}/1000', '{sr_bien}'),
        ('Cà phê (vụ đầu)', '{cf_ha}*{cf_ns}*{cf_gia}/1000*{cf_ghi}/100', '{cf_bien}'),
        ('Dâu tằm – tơ', '{dau}', '{dau_bien}'),
        ('Hàng hóa + dịch vụ', '{hh}', '{hh_bien}'),
        ('Heo', '{heo}', '{heo_bien}'),
    ]
    n7 = {}
    rdt, rlg = [], []
    for ten, f_dt, f_b in dong7:
        o(ws, r, 1, ten + ' – doanh thu')
        for j, c in enumerate('CDE'):
            o(ws, r, 3 + j, cong_thuc(f_dt, v7, c), fmt=SO1)
        rdt.append(r); r += 1
    for (ten, f_dt, f_b), rd in zip(dong7, rdt):
        o(ws, r, 1, ten + ' – lãi gộp')
        for j, c in enumerate('CDE'):
            o(ws, r, 3 + j, f'={c}{rd}*' + cong_thuc(f_b, v7, c)[1:] + '/100', fmt=SO1)
        rlg.append(r); r += 1
    RDT27, RLG27 = list(rdt), list(rlg)
    q4_backup = q4
    q4 = n7
    tong('Doanh thu thuần', rdt, 'dt', '2025: 7.432 · 2026 ước: 9T 4.948 + Q4')
    tong('Lãi gộp', rlg, 'lg', '2025: 2.705')
    dong('Biên lãi gộp', f'#{n7["lg"]}/#{n7["dt"]}', 'bien', fmt=PT)
    dong('Chi phí bán hàng + quản lý', f'-#{v7["cp_bh"]}', 'cp')
    dong('Chi phí lãi vay', f'-#{v7["lai_vay"]}', 'lv')
    dong('Doanh thu tài chính', f'#{v7["tc_thu"]}', 'tc')
    dong('Lãi/lỗ khác', f'#{v7["khac"]}', 'kh')
    dong('Lợi nhuận trước thuế', f'#{n7["lg"]}+#{n7["cp"]}+#{n7["lv"]}+#{n7["tc"]}+#{n7["kh"]}', 'lntt', bold=True)
    dong('Lợi nhuận sau thuế', f'#{n7["lntt"]}-MAX(#{n7["lntt"]},0)*#{v7["thue"]}/100', 'lnst', 'lỗ không tạo lợi ích thuế')
    dong('LỢI NHUẬN CÔNG TY MẸ 2027', f'#{n7["lnst"]}*(1-#{v7["ts"]}/100)', 'me', 'OCBS (Q1/2026) LN mẹ 2027F: 5.160; LNST 5.525', bold=True)
    dong('EPS 2027 (đ)', f'#{n7["me"]}/{CP}*1000', 'eps27', fmt=SO, bold=True)
    q4 = q4_backup
    r = ghi_chu(ws, r + 1, HAG_OCBS, merge_to=6)
    ws.row_dimensions[r - 1].height = 45
    ws.freeze_panes = 'C4'
    SH_UT = "'Ước tính Q4-26 & 2027'"

    # ---------------- Định giá
    ws = wb.create_sheet('Định giá', 3)
    rong_cot(ws, [46, 14, 12, 12, 12, 12, 12, 50])
    d = tinh.hag_dinh_gia()
    r = tieu_de(ws, 1, 'HAG — ĐỊNH GIÁ BẰNG 3 CÁCH (giá ngày 06/11/2026)')
    r = ghi_chu(ws, r, 'Ô màu vàng là hệ số tự chọn, có giải thích bên cạnh. Trình bày từng cách, không lấy trung bình (từ bản 2.2).', merge_to=8)
    r += 1
    r = dau_bang(ws, r, ['Thông số', 'Giá trị', '', '', '', '', '', 'Nguồn'])
    P = {}
    def tso(nhan, v, key, fmt=SO, nguon='', fill=None):
        nonlocal r
        o(ws, r, 1, nhan); o(ws, r, 2, v, fmt=fmt, fill=fill); o(ws, r, 8, nguon, italic=True, wrap=True)
        P[key] = f'B{r}'; r += 1
    tso('Giá cổ phiếu (đ)', HAG['gia'], 'gia', nguon='VNDirect, đóng cửa 06/11/2026')
    tso('Số cổ phiếu (triệu)', HAG['so_cp'], 'cp', fmt=SO1, nguon='Vietcap IQ')
    tso('EPS 2026 sau loại khoản một lần (đ)', f'={SH_UT}!D{q4_backup["eps26"]}', 'eps26', nguon='sheet Ước tính, kịch bản cơ sở')
    tso('EPS 2027 ước (đ)', f'={SH_UT}!D{n7["eps27"]}', 'eps27', nguon='sheet Ước tính, kịch bản cơ sở')
    tso('Nợ vay 30/09/2026', HAG['vay'], 'vay', fmt=SO1, nguon='BCTC Q3/26: ngắn hạn 5.472,8 + dài hạn 3.250,7')
    tso('Tiền và tương đương tiền', HAG['tien'], 'tien', fmt=SO1, nguon='BCTC TM 4.1')
    tso('Tiền gửi có kỳ hạn', HAG['tien_gui'], 'gui', fmt=SO1, nguon='BCTC TM 5 (bản 2.3 ghi nhầm 1.572,2 — gồm cả cho vay)')
    tso('Cho bên ngoài vay ngắn hạn + lãi phải thu', HAG['cho_vay'] + HAG['lai_cho_vay'], 'cv', fmt=SO1, nguon='BCTC TM 5: 1.055,9 + 116,3')
    tso('Hệ số thu hồi khoản cho vay', 1.0, 'th', fmt='0.00', fill=VANG, nguon='giả định — chưa kiểm khả năng trả của bên vay')
    tso('Hợp đồng hợp tác kinh doanh dài hạn + lãi', HAG['hop_tac'], 'bcc', fmt=SO1, nguon='BCTC TM 5: 1.251,5 + 29,5')
    tso('Hệ số tính hợp tác kinh doanh', 0.0, 'hbcc', fmt='0.00', fill=VANG, nguon='cơ sở 0: chưa biết giá trị và lịch thu')
    tso('Vốn chủ sở hữu công ty mẹ 30/09/2026', HAG['vcsh_me'], 'vcsh', fmt=SO1, nguon='BCTC Q3/26: VCSH 17.590,7 − cổ đông không kiểm soát 1.646,5')
    tso('Giá trị sổ sách/cp cuối 2026 ước (đ)', f'=({P["vcsh"]}+{SH_UT}!D{q4_backup["me"]})/{P["cp"]}*1000', 'bv', nguon='VCSH mẹ 30/09 + lãi Q4 ước')
    r += 1
    # Cách 1: P/E
    r = tieu_de(ws, r, 'Cách 1 — P/E: giá = P/E chọn × EPS 2027')
    r = dau_bang(ws, r, ['Lịch sử HAG (cuối năm)', 'P/E', 'P/B', 'Dùng?', '', '', '', 'Ghi chú'])
    rh = []
    for y, (pe, pb) in LICH_SU['HAG'].items():
        dung = 'Bỏ' if y == 2021 else 'Dùng'
        o(ws, r, 1, y); o(ws, r, 2, pe, fmt='0.00'); o(ws, r, 3, pb, fmt='0.00'); o(ws, r, 4, dung)
        o(ws, r, 8, 'Lãi 2021 chỉ 203 tỷ (năm tái cấu trúc) nên P/E 60,75 làm méo trung bình' if y == 2021 else
          ('Lãi 2025 gồm ~1.056 tỷ miễn lãi; P/E trên lãi kinh doanh chính ~21' if y == 2025 else ''), italic=True, wrap=True)
        if y != 2021: rh.append(r)
        r += 1
    o(ws, r, 1, 'Trung bình 2022–2025 (bỏ 2021)', bold=True)
    o(ws, r, 2, f'=AVERAGE(B{rh[0]}:B{rh[-1]})', fmt='0.00', bold=True); o(ws, r, 3, f'=AVERAGE(C{rh[0]}:C{rh[-1]})', fmt='0.00', bold=True)
    P['pe_ls'] = f'B{r}'; P['pb_ls'] = f'C{r}'; r += 1
    r = ghi_chu(ws, r, 'Giá dùng là giá đã điều chỉnh (VNDirect); P/B tính trên VCSH gồm cổ đông thiểu số; file mẫu cũ dùng P/E trung bình 5 năm 19,39 (có 2021) và P/E ngành 22,38.', merge_to=8)
    r = dau_bang(ws, r, ['Doanh nghiệp cùng ngành (Q3/2026)', 'P/E', 'P/B', 'Ngành', '', '', '', 'Ghi chú'])
    for m in ('PAN', 'DBC', 'BAF', 'HNG'):
        pe, pb, ng = PEERS[m]
        o(ws, r, 1, m); o(ws, r, 2, pe, fmt='0.00'); o(ws, r, 3, pb, fmt='0.00'); o(ws, r, 4, ng)
        o(ws, r, 8, 'Lãi gần như bằng 0 → P/E vô nghĩa' if m == 'BAF' else ('Đang lỗ' if m == 'HNG' else ''), italic=True)
        r += 1
    r = ghi_chu(ws, r, 'Nguồn: Vietcap IQ, chỉ số theo quý gần nhất (lấy ngày 08/11/2026). Nhóm nông nghiệp niêm yết ít và lãi bất thường, nên chỉ dùng để tham khảo.', merge_to=8)
    o(ws, r, 1, 'P/E chọn', bold=True); o(ws, r, 2, 10.0, fmt='0.0', fill=VANG)
    o(ws, r, 8, 'Lấy ≈ trung bình 2022–2025 (9,5); cao hơn DBC (6,6) vì HAG còn tăng sầu riêng, cà phê; thấp hơn 15 của file mẫu vì 15 dựa trên trung bình có năm 2021.', italic=True, wrap=True)
    ws.row_dimensions[r].height = 40
    P['pe'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Giá theo P/E (đ)', bold=True); o(ws, r, 2, f'={P["pe"]}*{P["eps27"]}', fmt=SO, bold=True, fill=XAM)
    P['g1'] = f'B{r}'; r += 2
    # Cách 2: P/B
    r = tieu_de(ws, r, 'Cách 2 — P/B: giá = P/B chọn × giá trị sổ sách/cp cuối 2026')
    o(ws, r, 1, 'P/B chọn', bold=True); o(ws, r, 2, 1.1, fmt='0.00', fill=VANG)
    o(ws, r, 8, 'Trung bình 2022–2025 là ~1,60 nhưng khi đó ROE bị đẩy lên bởi khoản xóa nợ. ROE kinh doanh chính 2026–2027 chỉ ~8–9%, '
               'nên dùng 1,1 (PAN, DBC đang 0,76–0,77).', italic=True, wrap=True)
    ws.row_dimensions[r].height = 40
    P['pb'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Giá theo P/B (đ)', bold=True); o(ws, r, 2, f'={P["pb"]}*{P["bv"]}', fmt=SO, bold=True, fill=XAM)
    P['g2'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Lợi nhuận trên vốn 2027 ước'); o(ws, r, 2, f'={P["eps27"]}/{P["bv"]}', fmt=PT); P['roe'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Chi phí vốn chủ'); o(ws, r, 2, 0.13, fmt=PT, fill=VANG); P['ke'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Tăng trưởng dài hạn'); o(ws, r, 2, 0.04, fmt=PT, fill=VANG); P['gt'] = f'B{r}'; r += 1
    o(ws, r, 1, 'P/B theo lợi nhuận trên vốn = (ROE − g) ÷ (chi phí vốn − g)'); o(ws, r, 2, f'=({P["roe"]}-{P["gt"]})/({P["ke"]}-{P["gt"]})', fmt='0.00'); P['pblt'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Giá theo P/B lợi nhuận trên vốn (đ)', bold=True); o(ws, r, 2, f'={P["pblt"]}*{P["bv"]}', fmt=SO, bold=True, fill=XAM); P['g2b'] = f'B{r}'; r += 1
    o(ws, r, 1, 'P/B ngang ngành (DBC, PAN)'); o(ws, r, 2, 0.77, fmt='0.00', fill=VANG); P['pbng'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Giá theo P/B ngang ngành (đ)', bold=True); o(ws, r, 2, f'={P["pbng"]}*{P["bv"]}', fmt=SO, bold=True, fill=XAM); P['g2c'] = f'B{r}'; r += 2
    # Cách 3: SOTP
    r = tieu_de(ws, r, 'Cách 3 — Cộng giá trị từng mảng (năm 2027, kịch bản cơ sở)')
    r = dau_bang(ws, r, ['Mảng', 'Lãi hoạt động sau thuế 2027', 'Hệ số', 'Giá trị', '', '', '', 'Cách tính'])
    s0 = r
    he_so_cell = {}
    # E04: lãi hoạt động mảng nối công thức với sheet Ước tính (lãi gộp − chi phí BH&QL phân bổ theo doanh thu) × (1 − thuế)
    U = SH_UT
    nhom = {'Chuối': [0], 'Sầu riêng': [1, 2], 'Dâu tằm – tơ': [4], 'Hàng hóa, dịch vụ, heo': [5, 6]}
    for t, v, h, gt, cach in d['sotp']:
        idx = nhom[t]
        lg = '+'.join(f'{U}!D{RLG27[i]}' for i in idx); dtm = '+'.join(f'{U}!D{RDT27[i]}' for i in idx)
        f = f'=(({lg})-{U}!D{v7["cp_bh"]}*({dtm})/{U}!D{n7["dt"]})*(1-{U}!D{v7["thue"]}/100)'
        o(ws, r, 1, t); o(ws, r, 2, f, fmt=SO1); o(ws, r, 3, h, fmt='0.0', fill=VANG)
        o(ws, r, 4, f'=B{r}*C{r}', fmt=SO1); o(ws, r, 8, cach, italic=True)
        he_so_cell[t] = f'C{r}'; r += 1
    for t, v, h, cach in d['xdcb']:
        o(ws, r, 1, t); o(ws, r, 2, v, fmt=SO1); o(ws, r, 3, h, fmt='0.0', fill=VANG)
        o(ws, r, 4, f'=B{r}*C{r}', fmt=SO1); o(ws, r, 8, cach, italic=True)
        he_so_cell[t] = f'C{r}'; r += 1
    o(ws, r, 1, 'Tổng giá trị các mảng', bold=True, fill=XAM); o(ws, r, 4, f'=SUM(D{s0}:D{r-1})', fmt=SO1, bold=True, fill=XAM)
    P['ev'] = f'D{r}'; r += 1
    o(ws, r, 1, 'Trừ nợ ròng (vay − tiền − tiền gửi), cộng cho vay × hệ số thu hồi và hợp tác KD × hệ số')
    o(ws, r, 4, f'=-({P["vay"]}-{P["tien"]}-{P["gui"]})+{P["cv"]}*{P["th"]}+{P["bcc"]}*{P["hbcc"]}', fmt=SO1)
    P['nr'] = f'D{r}'; r += 1
    o(ws, r, 1, 'Tỷ lệ thiểu số áp lên giá trị (xấp xỉ theo tỷ trọng lợi nhuận — chưa tách theo công ty con)'); o(ws, r, 3, 0.14, fmt=PT, fill=VANG); o(ws, r, 4, f'=-({P["ev"]}+{P["nr"]})*C{r}', fmt=SO1)
    P['ts'] = f'D{r}'; r += 1
    o(ws, r, 1, 'Giá trị cho cổ đông HAG', bold=True); o(ws, r, 4, f'={P["ev"]}+{P["nr"]}+{P["ts"]}', fmt=SO1, bold=True)
    P['vcp'] = f'D{r}'; r += 1
    o(ws, r, 1, 'Giá theo từng mảng (đ)', bold=True); o(ws, r, 4, f'={P["vcp"]}/{P["cp"]}*1000', fmt=SO, bold=True, fill=XAM)
    P['g3'] = f'D{r}'; r += 1
    r = ghi_chu(ws, r, 'Lãi hoạt động mỗi mảng = lãi gộp 2027 − chi phí bán hàng, quản lý chia theo tỷ trọng doanh thu; sau thuế 5%. '
                     'Hệ số 8 lần cho chuối (mảng chín, không tăng); 10 lần cho sầu riêng và dâu tằm (còn tăng sản lượng). '
                     'Vườn cây ăn quả dở dang có thể trùng với diện tích sầu riêng đã đưa vào lãi 2027 — chưa có bản đồ vườn nên cơ sở = 0 (không cộng). Giảm hệ số không phải loại trùng. Số liệu xây dựng dở dang: thuyết minh BCTC Q3/26.', merge_to=8)
    ws.row_dimensions[r - 1].height = 45
    r += 1
    # Tổng hợp — từng cách, không lấy trung bình (bản 2.2)
    r = tieu_de(ws, r, 'Tổng hợp — từng cách, không lấy trung bình')
    r = dau_bang(ws, r, ['Cách (kịch bản cơ sở)', 'Giá (đ)', 'So giá', '', '', '', '', 'Ghi chú'])
    t0 = r
    for nhan, ref, gc in (('P/E 10 lần × EPS 2027', P['g1'], 'nhạy nhất với sầu riêng, lãi vay'),
                          ('P/B theo lợi nhuận trên vốn', P['g2b'], 'phụ thuộc chi phí vốn, tăng trưởng giả định'),
                          ('P/B ngang ngành 0,77', P['g2c'], 'ít mã so sánh'),
                          ('Cộng từng mảng (vườn dở dang = 0)', P['g3'], 'định giá thử; hệ số 8–10 chưa có benchmark cùng cơ sở'),
                          ('P/B 1,1 lần', P['g2'], 'cần ROE ~14% — chưa có cơ sở cho 2027')):
        o(ws, r, 1, nhan); o(ws, r, 2, f'={ref}', fmt=SO); o(ws, r, 3, f'=B{r}/{P["gia"]}-1', fmt=PT); o(ws, r, 8, gc, italic=True)
        r += 1
    o(ws, r, 1, 'Thấp nhất – cao nhất', bold=True); o(ws, r, 2, f'=MIN(B{t0}:B{r-1})', fmt=SO, bold=True); o(ws, r, 3, f'=MAX(B{t0}:B{r-1})', fmt=SO, bold=True)
    o(ws, r, 8, 'Không phải khoảng bao trùm kịch bản xấu/tốt; các cách dùng chung nguồn nên không độc lập.', italic=True, wrap=True)
    P['gia_hop'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Có cách nào cao hơn giá ≥ 20%?'); o(ws, r, 2, f'=IF(MAX(C{t0}:C{r-2})>=0.2,"Có","Không")'); P['up'] = f'B{r}'; r += 1
    r = ghi_chu(ws, r, 'Quy tắc quyết định: giá hoặc sự kiện chỉ kích hoạt XEM LẠI. MUA chỉ khi đủ: số liệu mới đã kiểm, luận điểm chưa bị bác, giá trị cập nhật cao hơn giá ≥ 20%, tài trợ không pha loãng mạnh.', merge_to=8)
    r += 1
    r = tieu_de(ws, r, 'Đọc ngược từ giá hiện tại')
    r = dau_bang(ws, r, ['P/E thị trường trả', 'Lãi mẹ 2027 cần (tỷ)', 'Năng suất sầu riêng Lào tương ứng (tấn/ha)'])
    U = SH_UT
    moi_tan = f'({U}!D{v7["srl_ha"]}*{U}!D{v7["srl_gia"]}/1000*{U}!D{v7["sr_bien"]}/100*(1-{U}!D{v7["thue"]}/100)*(1-{U}!D{v7["ts"]}/100))'
    for pe in (8, 10, 12):
        o(ws, r, 1, pe, fill=VANG); o(ws, r, 2, f'={P["gia"]}/A{r}*{P["cp"]}/1000', fmt=SO1)
        o(ws, r, 3, f'={U}!D{v7["srl_ns"]}+(B{r}-{U}!D{n7["me"]})/{moi_tan}', fmt='0.0'); r += 1
    r = ghi_chu(ws, r, 'Năng suất hàm ý = năng suất cơ sở + (lãi cần − lãi cơ sở) ÷ lãi mẹ thêm mỗi tấn/ha (diện tích × giá × biên × (1−thuế) × (1−thiểu số)). '
                     'Giữ mọi giả định khác; tuyến tính khi lãi trước thuế dương. Không có giới hạn sinh học — kết quả > 15 tấn/ha nên coi là không khả thi trong 2027.', merge_to=8)
    r += 1
    # Độ nhạy
    r = tieu_de(ws, r, 'Độ nhạy 1 — Giá theo P/E: P/E (dòng) × lãi 2027 theo kịch bản (cột)')
    r = dau_bang(ws, r, ['P/E \\ kịch bản', 'Thấp', 'Cơ sở', 'Cao'])
    for pe in (8, 9, 10, 11, 12):
        o(ws, r, 1, pe, bold=True, fill=VANG)
        for j, c in enumerate('CDE'):
            o(ws, r, 2 + j, f'=$A{r}*{SH_UT}!{c}{n7["eps27"]}', fmt=SO)
        r += 1
    r += 1
    r = tieu_de(ws, r, 'Độ nhạy 2 — Giá theo từng mảng: hệ số chuối (dòng) × hệ số vườn cây ăn quả chưa cho trái (cột)')
    hr = r
    r = dau_bang(ws, r, ['Hệ số chuối \\ vườn', 0, 0.5, 1.0])
    ch = he_so_cell['Chuối']; vu = he_so_cell['Vườn cây ăn quả dở dang (chưa phân giải trùng với sầu riêng 2027)']
    rch, rvu = ch[1:], vu[1:]
    for hs in (6, 7, 8, 9, 10):
        o(ws, r, 1, hs, bold=True, fill=VANG)
        for j, hv in enumerate((0, 0.5, 1.0)):
            col = 'BCD'[j]
            f = (f'=(({P["ev"]})+B{rch}*($A{r}-C{rch})+B{rvu}*({col}${hr}-C{rvu})+{P["nr"]})*(1-{P["ts"].replace("D", "C")})/{P["cp"]}*1000')
            o(ws, r, 2 + j, f, fmt=SO)
        r += 1
    r = ghi_chu(ws, r, 'Mỗi ô tính lại giá trị cho cổ đông khi đổi hai hệ số, giữ nguyên các mảng khác.', merge_to=8)
    ws.freeze_panes = 'A4'

    # ---------------- Lịch tiền (bản 2.2)
    ws = wb.create_sheet('Lịch tiền', 4)
    rong_cot(ws, [52, 14, 14, 14, 60])
    g = tinh.HAG_TIEN_GD
    r = tieu_de(ws, 1, 'HAG — LỊCH TIỀN Q4/2026–2028 (tỷ đồng), kịch bản cơ sở')
    r = ghi_chu(ws, r, 'Tự khớp: tiền đầu kỳ cột sau = tiền cuối kỳ cột trước. LNST đã trừ lãi vay nên không trừ lại. Tiền tự tạo ra là proxy (LNST + khấu hao ± vốn lưu động), không phải tiền từ kinh doanh đã ước đủ. '
                     'Nợ ngắn hạn 5.473 tỷ giả định được đảo — chưa có lịch đáo hạn.', merge_to=5)
    ws.row_dimensions[2].height = 45
    r += 1
    r = dau_bang(ws, r, ['Khoản', 'Q4/2026', '2027', '2028', 'Nguồn / giả định'])
    ky = ('Q4/26', '2027', '2028'); C = 'BCD'
    R = {}
    def hang(nhan, key, vals=None, f=None, nguon='', bold=False, fill=None):
        nonlocal r
        o(ws, r, 1, nhan, bold=bold, fill=fill)
        for j, c in enumerate(C):
            v = vals[j] if vals is not None else ('=' + f.replace('#', c).replace('@', C[j - 1] if j else ''))
            o(ws, r, 2 + j, v, fmt=SO1, bold=bold, fill=(VANG if vals is not None and key not in ('lnst',) else fill))
        o(ws, r, 5, nguon, italic=True, wrap=True)
        R[key] = r; r += 1
    o(ws, r, 1, 'Tiền đầu kỳ dùng được'); o(ws, r, 2, g['tien_dau'], fmt=SO1, fill=VANG); o(ws, r, 5, 'Tiền 87,3 (TM 4.1) + tiền gửi có kỳ hạn 400 (TM 5) ngày 30/09/2026. Không gồm 1.172,2 tỷ cho vay + lãi (bản 2.3 gộp nhầm)', italic=True, wrap=True)
    R['dau'] = r; r += 1
    hang('LNST ước (kịch bản cơ sở)', 'lnst', [f"={SH_UT}!D{q4_backup['lnst']}", f"={SH_UT}!D{n7['lnst']}", None], nguon='Q4 và 2027 từ sheet Ước tính; 2028 = 2027 × (1 + tăng trưởng)')
    ws.cell(R['lnst'], 4, f'=C{R["lnst"]}*(1+{g["lnst_2028_tang"]})')
    hang('+ Khấu hao', 'kh', [g['khau_hao'][k] for k in ky], nguon='9T/26: 445 tỷ')
    hang('± Vốn lưu động', 'vld', [g['von_luu_dong'][k] for k in ky], nguon='giả định')
    hang('→ Tiền tự tạo ra (proxy)', 'tao', f=f'#{R["lnst"]}+#{R["kh"]}+#{R["vld"]}', bold=True)
    hang('+ Thu hồi cho bên ngoài vay', 'thv', [g['thu_hoi_cho_vay'][k] for k in ky], nguon='1.172,2 tỷ (TM 5), giả định thu 50% 2027, 50% 2028 — chưa kiểm khả năng trả')
    hang('+ Tiền HGI chào bán cổ phiếu', 'ipo', [g['hgi_ipo'][k] for k in ky], nguon='TM 4.2, 35: 1.139 tỷ giải tỏa 07/10/2026; tiền của HGI (HAG 74,79%), dùng theo phương án chào bán')
    hang('− Chi đầu tư', 'capex', [g['capex'][k] for k in ky], nguon='9T/26: 1.774 tỷ (~590/quý); chưa chứng minh khớp kế hoạch cà phê 5.300 tỷ')
    hang('− Cho vay ròng ra ngoài', 'cv', [g['cho_vay_rong'][k] for k in ky], nguon='9T/26: ~920 tỷ; giả định dừng')
    hang('− Trả gốc dài hạn đã biết', 'tg', [g['tra_goc_dai_han'][k] for k in ky], nguon='trái phiếu 1.000 tỷ đáo hạn 08/2028')
    for j, c in enumerate('CD'):
        ws.cell(R['dau'], 3 + j, f'={"BC"[j]}{R["dau"]+11}').number_format = SO1
    hang('→ Tiền trước vay mới', 'tv', f=f'#{R["dau"]}+#{R["tao"]}+#{R["thv"]}+#{R["ipo"]}-#{R["capex"]}-#{R["cv"]}-#{R["tg"]}', bold=True)
    o(ws, r, 1, 'Tiền tối thiểu giữ lại'); o(ws, r, 2, g['tien_toi_thieu'], fmt=SO1, fill=VANG); R['min'] = r; r += 1
    hang('+ Vay mới cần thêm', 'vay', f=f'MAX(0,$B${R["min"]}-#{R["tv"]})', bold=True)
    hang('→ Tiền cuối kỳ', 'cuoi', f=f'#{R["tv"]}+#{R["vay"]}', bold=True, fill=XAM)
    # tiền đầu kỳ các cột sau = cuối kỳ cột trước
    for j, c in enumerate('CD'):
        ws.cell(R['dau'], 3 + j, f'={"BC"[j]}{R["cuoi"]}').number_format = SO1
    r += 1
    r = tieu_de(ws, r, 'Vay mới cần thêm đến hết 2028 theo kịch bản (công thức, đọc các dòng giả định bên trên)')
    r = dau_bang(ws, r, ['Kịch bản', 'Hệ số thu hồi cho vay', 'Hệ số tiền HGI', 'Hệ số chi đầu tư', 'Cho vay mới/năm', 'Vay thêm — lãi thấp', 'Vay thêm — lãi cơ sở', 'Vay thêm — lãi cao'])
    rong_cot(ws, [52, 14, 14, 14, 16, 16, 16, 16])
    def cf(cot, lnst, rr):
        return (f'({lnst}+{cot}{R["kh"]}+{cot}{R["vld"]}+$B{rr}*{cot}{R["thv"]}+$C{rr}*{cot}{R["ipo"]}'
                f'-$D{rr}*{cot}{R["capex"]}-({cot}{R["cv"]}+$E{rr}*{1/4 if cot == "B" else 1})-{cot}{R["tg"]})')
    for ten, th, hg, ch, cvm in tinh.HAG_KICH_BAN_TIEN:
        o(ws, r, 1, ten, bold=True)
        for j, v in enumerate((th, hg, ch, cvm)):
            o(ws, r, 2 + j, v, fmt='0.00' if j < 3 else SO1, fill=VANG)
        for j, uc in enumerate('CDE'):
            l4 = f'{SH_UT}!{uc}{q4_backup["lnst"]}'; l7 = f'{SH_UT}!{uc}{n7["lnst"]}'; l8 = f'{SH_UT}!{uc}{n7["lnst"]}*(1+{g["lnst_2028_tang"]})'
            S = f'$B${R["dau"]}'; m = f'$B${R["min"]}'
            c1, c2, c3 = cf('B', l4, r), cf('C', l7, r), cf('D', l8, r)
            f = f'=MAX(0,{m}-({S}+{c1}),{m}-({S}+{c1}+{c2}),{m}-({S}+{c1}+{c2}+{c3}))'
            o(ws, r, 6 + j, f, fmt=SO1, bold=True)
        r += 1
    r = ghi_chu(ws, r, 'Mỗi ô = vay thêm lũy kế cần để tiền không xuống dưới mức tối thiểu ở cuối Q4/2026, 2027, 2028. Đổi bất kỳ dòng giả định nào ở bảng trên thì bảng này đổi theo. '
                     'Tất cả kịch bản giả định ngân hàng tiếp tục đảo 5.473 tỷ nợ ngắn hạn — chưa có lịch đáo hạn từng khoản.', merge_to=8)

    # ---------------- Sheet HAG cũ: nối ước tính và giá về sheet mới
    wb['PT theo nganh']['S26'] = "Q3'2026: xem sheet 'Mảng kinh doanh' (đủ doanh thu, giá vốn theo mảng từ thuyết minh 27–28 BCTC Q3/2026)."
    # Vòng 1: dọn ô hỏng của file mẫu ở 'PT theo nganh' (không che bằng 0)
    pt = wb['PT theo nganh']
    for a, (tu, mau) in {'R9': ('N9', 'P9'), 'R14': ('N14', 'P14'), 'R19': ('N19', 'P19')}.items():
        pt[a] = f'=IF({mau}=0,"không có số kỳ trước",{tu}/{mau}-1)'
    for c in ('D', 'L', 'N', 'P'):
        pt[f'{c}25'] = f'=IF({c}9=0,"không có doanh thu",{c}19/{c}9)'
    hong = []
    for row in pt['F37:I46']:
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith('='):
                hong.append(cell.coordinate)
    for a in hong:
        pt[a] = 'mẫu gốc mất tham chiếu'
    pt['K37'] = 'Ghi chú 09/11/2026: các ô F37:I46 trong file mẫu gốc tham chiếu tới vùng đã bị xóa (#REF!) nên đã thay bằng nhãn; không dùng ở định giá.'
    h = wb['HAG']
    # E01: một cầu nối — Q1/26 trừ cả miễn lãi DATC 750,5 tỷ và lãi thanh lý HNG 46,4 tỷ
    h['O28'] = "='SL TC theo Quý'!N7-750500-46400"
    h['B28'] = 'LNST Cty mẹ (2023–2025: báo cáo; 2026: sau loại khoản một lần — miễn lãi DATC, thanh lý HNG)'
    h['J2'] = 'Dữ liệu: BCTC Q3/2026 · giá 06/11/2026 · bản 2.3 ngày 09/11/2026'
    h['R25'] = f"={SH_UT}!D{q4_backup['dt']}*1000"
    h['R26'] = f"={SH_UT}!D{q4_backup['lg']}*1000"
    h['R28'] = f"={SH_UT}!D{q4_backup['me']}*1000"
    h['H40'] = 10
    h['J4'] = 'Không chốt 1 giá — xem sheet Định giá'
    h['K5'] = None
    h['E4'] = 'THEO DÕI — NGHIÊN CỨU, CHƯA NGHIỆM THU. Chưa thấy biên an toàn theo giả định hiện tại; khoảng giá trị 11.000–14.750 đ'
    h['T37'] = ('Ghi chú (cập nhật 08/11/2026): dòng 28 Q1–Q2/2026 là lãi kinh doanh chính (đã trừ DATC miễn lãi 1.534,5 tỷ). '
                'Q4/2026 (cột R) lấy từ sheet "Ước tính Q4-26 & 2027" (ước từng mảng: diện tích × năng suất × giá). '
                'Giá dự kiến (ô J4) lấy từ sheet "Định giá" (trung bình P/E, P/B, cộng từng mảng). P/E chọn đổi từ 15 xuống 10.')
    them_nguon(wb)
    wb._external_links = []
    out = DST.format(m='HAG')
    wb.save(out)
    return out


# ================================================================== KDH
def kdh():
    import json
    wb = openpyxl.load_workbook(SRC.format(m='KDH'))
    cot = ['Dự án', 'Vị trí · quy mô (ha)', 'Sản phẩm', 'KDH sở hữu', 'Tiến độ (đến 11/2026)', 'Khi nào có doanh thu',
           'Lãi / giá trị dự kiến', 'Nguồn']
    rows = [[d['ten'], f"{d['noi']} · {d['ha']}", d['sp'], d['so_huu'], d['tien_do'], d['doanh_thu'], d['loi_nhuan'], d['nguon']]
            for d in KDH_DU_AN]
    lam_thong_tin_chung(wb, 'KDH — CTCP Đầu tư và Kinh doanh Nhà Khang Điền', KDH_MO_TA, cot, rows, KDH_MOC,
                        'B. Quỹ đất và từng dự án: quy mô, tiến độ, khi nào có tiền')

    # ---------------- Số liệu theo quý
    ws = wb.create_sheet('Lợi nhuận & bảng cân đối', 1)
    rong_cot(ws, [44, 12, 12, 12, 12, 12, 12, 12, 60])
    r = tieu_de(ws, 1, 'KDH — LỢI NHUẬN THEO QUÝ: BÁO CÁO VÀ KINH DOANH CHÍNH (tỷ đồng)')
    r = dau_bang(ws, r + 1, ['Quý', 'Doanh thu', 'LN mẹ báo cáo', '(a) không chịu thuế', '(b) gánh hết thuế báo cáo', '(c) phép thử 20%', '', '', 'Ghi chú'])
    c20 = {'Q1/26': 281.4 - 285.2, 'Q2/26': 751.6 - 896.3 * 0.8, 'Q3/26': 175.6 - 129.4 * 0.8}
    r_ln0 = r
    for q, dt, me, lo, hi, gc in KDH_LN_QUY:
        o(ws, r, 1, q, bold=True); o(ws, r, 2, dt, fmt=SO1); o(ws, r, 3, me, fmt=SO1); o(ws, r, 4, lo, fmt=SO1, bold=True)
        o(ws, r, 5, hi, fmt=SO1, bold=True); o(ws, r, 6, round(c20.get(q, lo), 1), fmt=SO1, bold=True); o(ws, r, 9, gc, italic=True, wrap=True)
        r += 1
    o(ws, r, 1, '9 tháng 2026', bold=True, fill=XAM)
    for j, c in enumerate('DEF'):
        o(ws, r, 4 + j, f'=SUM({c}{r-3}:{c}{r-1})', fmt=SO1, bold=True, fill=XAM)
    r += 1
    r += 1
    r = tieu_de(ws, r, 'Cầu nối từng khoản một lần (tỷ)')
    r = dau_bang(ws, r, ['Quý', 'LNTT', 'Thuế báo cáo (ròng)', 'Thiểu số', 'LN mẹ', 'Khoản một lần trước thuế', 'Thuế gắn khoản (a)', 'Thuế gắn khoản (b)', 'Khoản'])
    for i, (q, dt, lntt, th, nci, me, mot, mt, tmin, tmax) in enumerate(KDH_CAU_NOI):
        for j, v in enumerate((q, lntt, th, nci, me, mot, tmin, tmax)):
            o(ws, r, 1 + j, v, fmt=SO1 if j else None, bold=(j == 0), fill=VANG if j in (6, 7) else None)
        o(ws, r, 9, mt, italic=True, wrap=True)
        rr = r_ln0 + 4 + i  # dòng Q1–Q3/26 ở bảng trên
        ws[f'D{rr}'] = f'=E{r}-F{r}+G{r}'; ws[f'E{rr}'] = f'=E{r}-F{r}+H{r}'
        ws[f'F{rr}'] = f'=E{r}-F{r}+IF(A{r}="Q1/26",0,F{r}*0.2)'
        r += 1
    r = ghi_chu(ws, r, 'LN mẹ sau loại = LN mẹ − khoản một lần + thuế gắn với khoản. Ba cột (a)(b)(c) là kịch bản thuế, không phải cận đã chứng minh: thuế báo cáo là số ròng nên không suy ra được thuế từng khoản (bản 2.1 viết “thuế là trần” — đã rút). '
                     'Giả định khoản thuộc 100% công ty mẹ. Nguồn: Vietcap IQ (số quý), BCTC Q1–Q3/2026, HSC qua elibook (Q2), Báo Pháp Luật (Q3). Chưa xác minh bằng thuyết minh thuế.', merge_to=9)
    ws.row_dimensions[r - 1].height = 45
    r += 1
    raw = json.load(open('/home/claude/gs/KDH_raw.json'))
    bs = sorted(raw['bs'], key=lambda a: (int(a['yearReport']), int(a['lengthReport'])))[-7:]
    r = tieu_de(ws, r, 'Bảng cân đối các quý gần nhất (tỷ đồng)')
    r = dau_bang(ws, r, ['Khoản mục'] + [f"Q{b['lengthReport']}/{str(b['yearReport'])[2:]}" for b in bs] + ['Ý nghĩa'])
    for nhan, f, y in (('Tiền và tương đương tiền', 'bsa2', ''), ('Hàng tồn kho (đất, nhà đang làm)', 'bsa15', 'phần lớn tài sản; tăng là tiền đổ vào dự án'),
                       ('Đầu tư vào liên doanh, liên kết', 'bsa45', 'Gladia từ Q2/26'), ('Người mua trả tiền trước', 'bsa58', 'tiền cọc — báo trước doanh thu tương lai'),
                       ('Vay ngắn hạn', 'bsa56', ''), ('Vay dài hạn', 'bsa71', ''), ('Vốn chủ sở hữu (gồm thiểu số)', 'bsa78', ''),
                       ('Cổ đông không kiểm soát', 'bsa210', 'giảm mạnh khi Gladia ra khỏi hợp nhất')):
        o(ws, r, 1, nhan)
        for j, b in enumerate(bs):
            o(ws, r, 2 + j, round((b.get(f) or 0) / 1e9, 1), fmt=SO1)
        o(ws, r, 9, y, italic=True)
        r += 1
    o(ws, r, 1, 'Nợ vay / vốn chủ sở hữu', bold=True)
    for j in range(len(bs)):
        c = get_column_letter(2 + j)
        o(ws, r, 2 + j, f'=({c}{r-4}+{c}{r-3})/{c}{r-2}', fmt='0.00')
    r += 2
    r = ghi_chu(ws, r, 'Nguồn: Vietcap IQ (bảng cân đối hợp nhất theo quý).', merge_to=9)

    # ---------------- Ước tính
    ws = wb.create_sheet('Ước tính Q4-26 & 2027', 2)
    rong_cot(ws, [46, 16, 11, 11, 11, 70])
    r = tieu_de(ws, 1, 'KDH — ƯỚC TÍNH QUÝ 4/2026 VÀ NĂM 2027 THEO TỪNG DỰ ÁN')
    r = ghi_chu(ws, r, 'Cách làm: lãi Gladia = số căn bàn giao × lãi phần KDH mỗi căn (ghi ở dòng lãi liên doanh, đã sau thuế); '
                     'phần tự làm = lãi gộp (doanh thu × biên) − chi phí bán hàng, quản lý − lãi vay không vốn hóa + doanh thu tài chính, trừ thuế. '
                     'Ô màu vàng là giả định.', merge_to=6)
    ws.row_dimensions[2].height = 42
    r += 1
    r = tieu_de(ws, r, '1. Giả định quý 4/2026')
    r, v4 = bang_gia_dinh(ws, r, KDH_GD_Q4)
    r += 1
    r = tieu_de(ws, r, '2. Kết quả quý 4/2026')
    r = dau_bang(ws, r, ['Chỉ tiêu', '', 'Thấp', 'Cơ sở', 'Cao', 'Đối chiếu'])
    K = {}
    def dong(nhan, mau, key, vi, doi='', fmt=SO1, bold=False):
        nonlocal r
        o(ws, r, 1, nhan, bold=bold)
        for j, c in enumerate('CDE'):
            f = re.sub(r'\{(\w+)\}', lambda m: f'{c}{vi[m.group(1)]}' if m.group(1) in vi else f'{c}{K[m.group(1)]}', mau)
            o(ws, r, 3 + j, '=' + f, fmt=fmt, bold=bold)
        o(ws, r, 6, doi, italic=True)
        K[key] = r; r += 1
    dong('Lãi Gladia thấp tầng (phần KDH, qua liên doanh)', '{gl_can}*{gl_lai}', 'ld', v4, 'Q3/26: 132,7')
    dong('Lãi gộp BĐS tự làm', '{bds}*{bds_bien}/100', 'lg1', v4)
    dong('Lãi gộp dịch vụ, cho thuê', '{dv}*{dv_bien}/100', 'lg2', v4, 'Q3/26 lãi gộp cả công ty: 6,2')
    dong('Chi phí bán hàng + quản lý', '-{cp_bh}', 'cp', v4)
    dong('Chi phí tài chính', '-{tc_chi}', 'tcc', v4)
    dong('Doanh thu tài chính', '{tc_thu}', 'tct', v4)
    dong('Lãi/lỗ phần tự làm trước thuế', '{lg1}+{lg2}+{cp}+{tcc}+{tct}', 'tl', v4, bold=True)
    dong('Thuế phần tự làm (20% nếu có lãi)', '-MAX({tl},0)*0.2', 'th', v4)
    dong('LỢI NHUẬN CÔNG TY MẸ QUÝ 4/2026', '{ld}+{tl}+{th}', 'me', v4, 'Q3/26: 175,6 (gồm ~103,5 bồi thường) · Q4/25: 488,7', bold=True)
    dong('Cả năm 2026: LN mẹ báo cáo (9T 1.208,6 + Q4)', '1208.6+{me}', 'nam', v4, 'Kế hoạch LNST 1.500', bold=True)
    dong('Cả năm 2026: sau loại một lần — kịch bản thuế (a)', f'{KDH_9T_SAU_LOAI[0]:.1f}+{{me}}', 'nam_loi', v4)
    dong('Cả năm 2026: sau loại một lần — kịch bản thuế (b)', f'{KDH_9T_SAU_LOAI[1]:.1f}+{{me}}', 'nam_loi2', v4)
    K4 = dict(K)
    r += 1
    r = tieu_de(ws, r, '3. Giả định năm 2027')
    r, v7 = bang_gia_dinh(ws, r, KDH_GD_27)
    r += 1
    r = tieu_de(ws, r, '4. Kết quả năm 2027')
    r = dau_bang(ws, r, ['Chỉ tiêu', '', 'Thấp', 'Cơ sở', 'Cao', 'Đối chiếu'])
    K.clear()
    dong('Lãi Gladia thấp tầng (phần KDH)', '{gl_can}*{gl_lai}', 'ld1', v7)
    dong('Lãi Gladia Heights (phần KDH)', '{gh_tl}/100*{gh_ln}*{gh_sh}/100', 'ld2', v7, 'cả dự án ~2.000 tỷ, ghi Q4/2027–2028')
    dong('Doanh thu KCN Lê Minh Xuân', '{kcn_ha}*10000*{kcn_gia}/1000', 'kdt', v7)
    dong('Lãi gộp KCN', '{kdt}*{kcn_bien}/100', 'klg', v7)
    dong('Lãi gộp BĐS tự làm khác', '{bds}*{bds_bien}/100', 'blg', v7)
    dong('Chi phí bán hàng + quản lý', '-{cp_bh}', 'cp', v7)
    dong('Lãi vay không vốn hóa', '-{tc_chi}', 'tcc', v7)
    dong('Doanh thu tài chính', '{tc_thu}', 'tct', v7)
    dong('Lãi/lỗ phần tự làm trước thuế', '{klg}+{blg}+{cp}+{tcc}+{tct}', 'tl', v7, bold=True)
    dong('Thuế phần tự làm', '-MAX({tl},0)*{thue}/100', 'th', v7)
    dong('LỢI NHUẬN CÔNG TY MẸ 2027', '{ld1}+{ld2}+{tl}+{th}', 'me', v7, 'Dự báo CTCK (2025): 1.468–1.932', bold=True)
    dong('EPS 2027 (đ)', f'{{me}}/{CP}*1000', 'eps', v7, 'Số cổ phiếu 1.245,3 triệu', fmt=SO, bold=True)
    K27 = dict(K)
    r = ghi_chu(ws, r + 1, 'Vì sao thấp hơn dự báo CTCK: phần lớn lãi Gladia Heights rơi vào 2028; chưa tính bán bớt vốn Bình Trưng Đông, Lê Minh Xuân (ACBS nêu khả năng này) — nếu có sẽ là khoản một lần.', merge_to=6)
    SH = "'Ước tính Q4-26 & 2027'"

    # ---------------- Định giá
    ws = wb.create_sheet('Định giá', 3)
    rong_cot(ws, [60, 14, 12, 12, 12, 12, 12, 50])
    d = tinh.kdh_dinh_gia()
    r = tieu_de(ws, 1, 'KDH — ĐỊNH GIÁ (giá ngày 06/11/2026)')
    r = ghi_chu(ws, r, 'Với công ty bất động sản lãi theo đợt bàn giao, cách chính là cộng giá trị từng dự án (giá trị quỹ đất). P/B dùng để đối chiếu; P/E chỉ tham khảo.', merge_to=8)
    r += 1
    P = {}
    r = dau_bang(ws, r, ['Thông số', 'Giá trị', '', '', '', '', '', 'Nguồn'])
    for nhan, v, key, fmt, ng in (
            ('Giá cổ phiếu (đ)', KDH['gia'], 'gia', SO, 'VNDirect, đóng cửa 06/11/2026'),
            ('Số cổ phiếu (triệu)', KDH['so_cp'], 'cp', SO1, 'Vietcap IQ (gồm cổ phiếu thưởng; vốn điều lệ trên BCTC Q3 vẫn 11.222 tỷ)'),
            ('Vốn chủ sở hữu công ty mẹ 30/09/2026', KDH['vcsh_me'], 'vcsh', SO1, 'BCTC Q3/26: 20.145,0 − cổ đông không kiểm soát 1.361,3'),
            ('Tiền + đầu tư ngắn hạn', KDH['tien'] + KDH['dt_nh'], 'tien', SO1, 'BCTC Q3/26'),
            ('Nợ vay', KDH['vay'], 'vay', SO1, 'BCTC Q3/26: ngắn hạn 1.651,0 + dài hạn 16.125,5'),
            ('Cổ đông không kiểm soát (giá sổ sách)', KDH['thieu_so'], 'ts', SO1, 'BCTC Q3/26')):
        o(ws, r, 1, nhan); o(ws, r, 2, v, fmt=fmt); o(ws, r, 8, ng, italic=True, wrap=True)
        P[key] = f'B{r}'; r += 1
    o(ws, r, 1, 'Giá trị sổ sách/cp (đ)'); o(ws, r, 2, f'={P["vcsh"]}/{P["cp"]}*1000', fmt=SO); P['bv'] = f'B{r}'; r += 2

    r = tieu_de(ws, r, 'Cách 1 — Cộng giá trị từng dự án (RNAV)')
    r = dau_bang(ws, r, ['Dự án', 'Giá trị gốc', 'Hệ số', 'Giá trị tính', '', '', 'Cách tính', 'Nguồn'])
    r0 = r
    goc, pv = tinh.gladia_pv()
    r_gl = r
    o(ws, r, 1, 'Gladia: lãi còn lại phần KDH (131 căn thấp tầng + cao tầng)')
    o(ws, r, 2, None, fmt=SO1); o(ws, r, 3, None, fmt='0.000')
    o(ws, r, 4, f'=B{r}*C{r}', fmt=SO1); o(ws, r, 7, 'Hệ số = giá trị hôm nay ÷ lãi gốc theo bảng lịch Gladia bên dưới (ngày định giá 30/09/2026, 12%/năm)', italic=True, wrap=True)
    ws.row_dimensions[r].height = 45
    o(ws, r, 8, 'Tự tính: BCTC Q3/26, 24hmoney, CafeF', italic=True); r += 1
    rtt = None
    for ten, v, he, cach, nguon in KDH_RNAV[1:]:
        if ten.startswith('Khoản đầu tư'):
            he, cach = None, 'giá sổ sách chiết khấu đến mốc hoàn vốn giả định (ô t ở bảng lịch Gladia) — chưa phân giải trùng với lãi còn lại'
            r_von = r
        o(ws, r, 1, ten); o(ws, r, 2, v, fmt=SO1); o(ws, r, 3, he, fmt='0.000', fill=VANG); o(ws, r, 4, f'=B{r}*C{r}', fmt=SO1)
        o(ws, r, 7, cach, italic=True, wrap=True); o(ws, r, 8, nguon, italic=True, wrap=True)
        if ten.startswith('Tân Tạo'): rtt = r
        r += 1
    o(ws, r, 1, 'Tổng giá trị dự án', bold=True, fill=XAM); o(ws, r, 4, f'=SUM(D{r0}:D{r-1})', fmt=SO1, bold=True, fill=XAM); P['tong'] = f'D{r}'; r += 1
    o(ws, r, 1, '+ Tiền và đầu tư ngắn hạn'); o(ws, r, 4, f'={P["tien"]}', fmt=SO1); r += 1
    o(ws, r, 1, '− Nợ vay'); o(ws, r, 4, f'=-{P["vay"]}', fmt=SO1); r += 1
    o(ws, r, 1, '− Cổ đông không kiểm soát'); o(ws, r, 4, f'=-{P["ts"]}', fmt=SO1); r += 1
    o(ws, r, 1, '− Thuế TNDN hoãn lại phải trả (gồm 517,2 tỷ từ đánh giá lại An Lập)'); o(ws, r, 3, 1.0, fmt='0.00', fill=VANG); o(ws, r, 4, f'=-{KDH_THUE_HOAN_LAI}*C{r}', fmt=SO1)
    o(ws, r, 8, 'BCTC Q3/26 thuyết minh 31.3', italic=True); r += 1
    o(ws, r, 1, 'Giá trị tài sản ròng (RNAV)', bold=True); o(ws, r, 4, f'=SUM(D{r-5}:D{r-1})', fmt=SO1, bold=True); P['rnav'] = f'D{r}'; r += 1
    o(ws, r, 1, 'RNAV / cổ phiếu (đ)', bold=True); o(ws, r, 4, f'={P["rnav"]}/{P["cp"]}*1000', fmt=SO, bold=True, fill=XAM); P['rcp'] = f'D{r}'; r += 1
    o(ws, r, 1, 'Giá hiện tại bằng bao nhiêu % RNAV'); o(ws, r, 4, f'={P["gia"]}/{P["rcp"]}', fmt=PT); r += 1
    o(ws, r, 1, 'Chiết khấu chọn', bold=True); o(ws, r, 4, 0.37, fmt=PT, fill=VANG)
    o(ws, r, 7, 'Mức chiết khấu trung bình 3 năm của KDH so với RNAV ~37% (Vietcap, qua elibook 2025)', italic=True, wrap=True)
    P['ck'] = f'D{r}'; r += 1
    o(ws, r, 1, 'Giá theo RNAV (đ)', bold=True); o(ws, r, 4, f'={P["rcp"]}*(1-{P["ck"]})', fmt=SO, bold=True, fill=XAM); P['g1'] = f'D{r}'; r += 2
    r = tieu_de(ws, r, 'Lịch lãi Gladia còn lại, phần KDH (ngày định giá 30/09/2026)')
    r = dau_bang(ws, r, ['Đợt', 'Lãi phần KDH (tỷ)', 't (năm)', 'Giá trị hôm nay', '', '', 'Mốc giả định', 'Ghi chú'])
    g0 = r
    o(ws, r, 1, 'Chiết khấu/năm'); o(ws, r, 2, 0.12, fmt=PT, fill=VANG); rck = r; r += 1
    g0 = r
    S = SH
    lai_f = [f'={S}!D{v4["gl_can"]}*{S}!D{v4["gl_lai"]}',
             f'={S}!D{v7["gl_can"]}*{S}!D{v7["gl_lai"]}',
             f'=(131-{S}!D{v4["gl_can"]}-{S}!D{v7["gl_can"]})*{S}!D{v7["gl_lai"]}',
             f'={S}!D{v7["gh_tl"]}/100*{S}!D{v7["gh_ln"]}*{S}!D{v7["gh_sh"]}/100',
             f'=(1-{S}!D{v7["gh_tl"]}/100)*{S}!D{v7["gh_ln"]}*{S}!D{v7["gh_sh"]}/100']
    for (ten, moc, t, v, f, p), lf in zip(tinh.gladia_lich(), lai_f):
        o(ws, r, 1, ten); o(ws, r, 2, lf, fmt=SO1); o(ws, r, 3, t, fmt='0.000', fill=VANG)
        o(ws, r, 4, f'=B{r}/(1+$B${rck})^C{r}', fmt=SO1); o(ws, r, 7, moc); o(ws, r, 8, 'số căn, lãi/căn, % bàn giao lấy từ sheet Ước tính; giả định tiền về cùng lúc ghi lãi', italic=True)
        r += 1
    o(ws, r, 1, 'Cộng', bold=True); o(ws, r, 2, f'=SUM(B{g0}:B{r-1})', fmt=SO1, bold=True); o(ws, r, 4, f'=SUM(D{g0}:D{r-1})', fmt=SO1, bold=True)
    ws[f'B{r_gl}'] = f'=B{r}'; ws[f'C{r_gl}'] = f'=D{r}/B{r}'; r += 1
    o(ws, r, 1, 'Mốc hoàn vốn liên doanh giả định, t (năm từ 30/09/2026)'); o(ws, r, 3, tinh.GL_VON_T, fmt='0.00', fill=VANG)
    ws[f'C{r_von}'] = f'=1/(1+$B${rck})^C{r}'; ws[f'C{r_von}'].number_format = '0.000'; r += 1
    r = ghi_chu(ws, r, 'Thấp tầng: 18,05 tỷ lãi/căn cấp dự án (132,7 ÷ 49% ÷ 15, suy từ 1 quý) × 49%. Cao tầng: 2.000 tỷ × 49%.', merge_to=8)
    r = ghi_chu(ws, r, 'Bảng gốc MBS (30/10/2025) trộn chiết khấu dòng tiền (Solina, Tân Tạo, Lê Minh Xuân) và giá sổ sách (Phong Phú 2, Bình Trưng Đông, khác). Ở đây: tính lại Gladia theo 49% và lịch bàn giao; thêm An Lập theo giá mua; '
                     'trừ thêm 30% cho Tân Tạo. KHÔNG cộng phần tồn kho tăng từ 10/2025 (chưa tách theo dự án). Mức chiết khấu 37%: Vietcap 2025 qua elibook, chưa có bảng gốc.', merge_to=8)
    ws.row_dimensions[r - 1].height = 45
    r += 1
    r = tieu_de(ws, r, 'Cách 2 — P/B')
    r = dau_bang(ws, r, ['Lịch sử KDH / cùng ngành', 'P/E', 'P/B', 'Dùng?', '', '', '', 'Ghi chú'])
    rh = []
    for y, (pe, pb) in LICH_SU['KDH'].items():
        o(ws, r, 1, f'KDH cuối {y}'); o(ws, r, 2, pe, fmt='0.00'); o(ws, r, 3, pb, fmt='0.00'); o(ws, r, 4, 'Bỏ' if y == 2021 else 'Dùng')
        o(ws, r, 8, 'đỉnh thị trường 2021' if y == 2021 else '', italic=True)
        if y != 2021: rh.append(r)
        r += 1
    o(ws, r, 1, 'Trung bình KDH 2022–2025', bold=True); o(ws, r, 3, f'=AVERAGE(C{rh[0]}:C{rh[-1]})', fmt='0.00', bold=True); r += 1
    rp = r
    for m in ('NLG', 'DIG', 'DXG', 'VHM'):
        pe, pb, ng = PEERS[m]
        o(ws, r, 1, m); o(ws, r, 2, pe, fmt='0.00'); o(ws, r, 3, pb, fmt='0.00'); o(ws, r, 4, ng)
        o(ws, r, 8, 'Lãi rất thấp → P/E vô nghĩa' if m == 'DXG' else '', italic=True); r += 1
    o(ws, r, 1, 'Trung vị cùng ngành', bold=True); o(ws, r, 3, f'=MEDIAN(C{rp}:C{r-1})', fmt='0.00', bold=True); r += 1
    o(ws, r, 1, 'P/B chọn', bold=True); o(ws, r, 2, 1.1, fmt='0.00', fill=VANG)
    o(ws, r, 8, 'Giữa trung vị ngành (~0,92) và trung bình KDH 2022–2025 (~1,35); KDH có quỹ đất sạch tốt hơn ngành nhưng ROE kinh doanh chính 2026–2027 rất thấp.', italic=True, wrap=True)
    ws.row_dimensions[r].height = 40
    P['pb'] = f'B{r}'; r += 1
    o(ws, r, 1, 'Giá theo P/B (đ)', bold=True); o(ws, r, 2, f'={P["pb"]}*{P["bv"]}', fmt=SO, bold=True, fill=XAM); P['g2'] = f'B{r}'; r += 2
    r = tieu_de(ws, r, 'Tham khảo — P/E (không dùng để ra giá)')
    o(ws, r, 1, 'EPS 2027 ước (đ)'); o(ws, r, 2, f'={SH}!D{K27["eps"]}', fmt=SO); r += 1
    o(ws, r, 1, 'P/E 2027 ở giá hiện tại'); o(ws, r, 2, f'={P["gia"]}/B{r-1}', fmt='0.0'); r += 1
    r = ghi_chu(ws, r, 'Lãi KDH nhảy theo đợt bàn giao (2026 phần lớn là khoản một lần, 2027 thấp, 2028 cao) nên P/E một năm không phản ánh giá trị.', merge_to=8)
    r += 1
    r = tieu_de(ws, r, 'Tổng hợp')
    r = dau_bang(ws, r, ['Cách', 'Giá (đ)', 'Trọng số', '', '', '', '', 'Ghi chú'])
    t0 = r
    for nhan, ref, w, gc in (('RNAV trừ chiết khấu 37%', P['g1'], 0.5, 'giá trị quỹ đất'),
                             ('P/B 1,1 lần', P['g2'], 0.5, 'đối chiếu theo sổ sách')):
        o(ws, r, 1, nhan); o(ws, r, 2, f'={ref}', fmt=SO); o(ws, r, 3, w, fmt=PT, fill=VANG); o(ws, r, 8, gc, italic=True); r += 1
    o(ws, r, 1, 'GIÁ TRỊ ƯỚC TÍNH HÔM NAY (30/09/2026, đ)', bold=True, fill=XAM); o(ws, r, 2, f'=SUMPRODUCT(B{t0}:B{r-1},C{t0}:C{r-1})', fmt=SO, bold=True, fill=XAM); P['gh'] = f'B{r}'; r += 1
    r = ghi_chu(ws, r, 'Đây là giá trị hôm nay, không phải giá mục tiêu tương lai; không dùng để tính lợi suất mỗi năm.', merge_to=8)
    o(ws, r, 1, 'So với giá hiện tại'); o(ws, r, 2, f'={P["gh"]}/{P["gia"]}-1', fmt=PT); P['up'] = f'B{r}'; r += 1
    r = ghi_chu(ws, r, 'Quy tắc quyết định: giá hoặc sự kiện chỉ kích hoạt XEM LẠI. MUA chỉ khi đủ: BCTC đầy đủ đã kiểm, luận điểm chưa bị bác, giá trị cập nhật cao hơn giá ≥ 25%, không pha loãng mới.', merge_to=8)
    o(ws, r, 1, 'Độ nhạy: nếu cộng thêm 4.273 tỷ (cách của bản 2.1) → giá trị ước tính (đ)')
    o(ws, r, 2, f'=(({P["rnav"]}+{KDH_HTK_TANG})/{P["cp"]}*1000*(1-{P["ck"]}))*0.5+{P["g2"]}*0.5', fmt=SO); r += 2
    r = tieu_de(ws, r, 'Độ nhạy — Giá theo RNAV: chiết khấu (dòng) × phần trừ rủi ro Tân Tạo (cột)')
    hr = r
    r = dau_bang(ws, r, ['Chiết khấu \\ trừ Tân Tạo', 0, 0.3, 0.5])
    for c_ in 'BCD':
        ws[f'{c_}{hr}'].number_format = '0%'
    for ck in (0.25, 0.30, 0.37, 0.45, 0.50):
        o(ws, r, 1, ck, fmt='0%', bold=True, fill=VANG)
        for j, cut in enumerate((0, 0.3, 0.5)):
            col = 'BCD'[j]
            f = f'=({P["rnav"]}+B{rtt}*((1-{col}${hr})-C{rtt}))/{P["cp"]}*1000*(1-$A{r})'
            o(ws, r, 2 + j, f, fmt=SO)
        r += 1
    r = ghi_chu(ws, r, 'Giá hiện tại 15.100 đ. Ô nào thấp hơn giá hiện tại nghĩa là với giả định đó cổ phiếu đang đắt.', merge_to=8)

    # ---------------- Nợ vay và tồn kho theo dự án (BCTC Q3/2026)
    import datetime as _dt
    ws = wb.create_sheet('Nợ & tồn kho', 4)
    rong_cot(ws, [16, 12, 12, 12, 12] + [11] * 8 + [48])
    r = tieu_de(ws, 1, 'KDH — VAY THEO TỪNG KHOẢN VÀ LỊCH TRẢ GỐC (BCTC Q3/2026, thuyết minh 23)')
    r = ghi_chu(ws, r, 'Thuyết minh chỉ ghi khoảng thời gian trả gốc; lịch theo năm dưới đây GIẢ ĐỊNH trả đều theo số ngày trong khoảng đó (công thức). Bản scan đọc bằng OCR — tổng dư nợ khớp 17.776 tỷ.', merge_to=14)
    nam = list(range(2026, 2034))
    r = dau_bang(ws, r + 1, ['Ngân hàng', 'Khoản', 'Dư nợ (tỷ)', 'Bắt đầu trả', 'Kết thúc'] + [str(y) for y in nam] + ['Mục đích'])
    v0 = r
    for nh, kh, du, bd, kt, md in KDH_VAY:
        o(ws, r, 1, nh); o(ws, r, 2, kh); o(ws, r, 3, du, fmt=SO1)
        o(ws, r, 4, _dt.date.fromisoformat(bd), fmt='dd/mm/yyyy', fill=VANG); o(ws, r, 5, _dt.date.fromisoformat(kt), fmt='dd/mm/yyyy', fill=VANG)
        for j, y in enumerate(nam):
            f = (f'=IF($E{r}=$D{r},IF(YEAR($D{r})={y},$C{r},0),'
                 f'$C{r}*MAX(0,MIN($E{r},DATE({y},12,31))-MAX($D{r},DATE({y},1,1))+1)/($E{r}-$D{r}+1))')
            o(ws, r, 6 + j, f, fmt=SO)
        o(ws, r, 14, md, italic=True, wrap=True)
        r += 1
    o(ws, r, 1, 'Tổng', bold=True, fill=XAM); o(ws, r, 3, f'=SUM(C{v0}:C{r-1})', fmt=SO1, bold=True, fill=XAM)
    for j in range(len(nam)):
        c_ = get_column_letter(6 + j)
        o(ws, r, 6 + j, f'=SUM({c_}{v0}:{c_}{r-1})', fmt=SO, bold=True, fill=XAM)
    rt = r; r += 1
    o(ws, r, 1, 'Tỷ trọng 2028–2029'); o(ws, r, 3, f'=(H{rt}+I{rt})/C{rt}', fmt=PT); r += 1
    o(ws, r, 1, 'Tiền + tiền gửi 30/09/2026'); o(ws, r, 3, KDH['tien'] + KDH['dt_nh'], fmt=SO1); r += 2
    r = ghi_chu(ws, r, 'Auditor dẫn BSC 05/11/2026: ~64% dư nợ trả gốc trong 2028–2029 (có lẽ tính theo năm bắt đầu trả). Cách trả đều cho tỷ trọng thấp hơn — chưa đối chiếu được báo cáo BSC.', merge_to=14)
    r += 1
    r = tieu_de(ws, r, 'Tồn kho (bất động sản dở dang) theo dự án — thuyết minh 10 (tỷ đồng)')
    r = dau_bang(ws, r, ['Dự án', '', '30/09/2026', '31/12/2025', 'Tăng'])
    h0 = r
    for ten, a1, a0 in KDH_HTK_DU_AN:
        o(ws, r, 1, ten); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        o(ws, r, 3, a1, fmt=SO1); o(ws, r, 4, a0, fmt=SO1); o(ws, r, 5, f'=C{r}-D{r}', fmt=SO1); r += 1
    o(ws, r, 1, 'Tổng', bold=True, fill=XAM)
    for c_ in 'CDE':
        o(ws, r, ' CDE'.index(c_) + 2, f'=SUM({c_}{h0}:{c_}{r-1})', fmt=SO1, bold=True, fill=XAM)
    r += 1
    r = ghi_chu(ws, r, 'Lãi vay vốn hóa vào tồn kho 9T/2026: 822,0 tỷ. Toàn bộ quyền sử dụng đất các dự án trên đã thế chấp cho khoản vay (TM 10).', merge_to=14)

    # ---------------- Sheet KDH cũ
    h = wb['KDH'] if 'KDH' in wb.sheetnames else None
    if h is not None:
        h['J2'] = 'Dữ liệu: BCTC Q3/2026 · giá 06/11/2026 · bản 2.3 ngày 09/11/2026'
        h['B28'] = 'LNST Cty mẹ (2023–2025: báo cáo; 2026: sau loại khoản một lần, kịch bản thuế (b))'
        h['E4'] = 'THEO DÕI — NGHIÊN CỨU, CHƯA NGHIỆM THU. Giá ~gần giá trị ước tính (~16.000 đ); lãi thật về từ 2028'
        h['J4'] = f"='Định giá'!{P['gh']}"
        h['R25'] = f"=({SH}!D{v4['bds']}+{SH}!D{v4['dv']})*1000"
        h['R26'] = f"=({SH}!D{K4['lg1']}+{SH}!D{K4['lg2']})*1000"
        h['R28'] = f"={SH}!D{K4['me']}*1000"
        h['T37'] = ('Ghi chú (cập nhật 08/11/2026): Q4/2026 (cột R) lấy từ sheet "Ước tính Q4-26 & 2027" (Gladia: số căn × lãi mỗi căn; phần tự làm). '
                    'Giá dự kiến (ô J4) lấy từ sheet "Định giá" (RNAV trừ chiết khấu 37% và P/B 1,1; mỗi cách 50%).')
    them_nguon(wb)
    wb._external_links = []
    out = DST.format(m='KDH')
    wb.save(out)
    return out


if __name__ == '__main__':
    import os
    os.makedirs('/home/claude/gs/out/v2', exist_ok=True)
    print(hag())
    print(kdh())
