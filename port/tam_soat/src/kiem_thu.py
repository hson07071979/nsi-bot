# -*- coding: utf-8 -*-
"""Chay T01-T12 tren ban sao workbook, tinh lai bang LibreOffice, ghi truoc/sau."""
import openpyxl, subprocess, shutil, os, json
SRC = '/home/claude/gs/out/v2/GS_{m} - Tam soat cp - 11.2026.xlsx'
T = '/tmp/kt'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T)


def row_of(ws, prefix, col=1, start=1, nth=1):
    k = 0
    for r in range(start, ws.max_row + 1):
        v = ws.cell(r, col).value
        if isinstance(v, str) and v.startswith(prefix) or v == prefix:
            k += 1
            if k == nth:
                return r
    raise KeyError(prefix)


def tinh_lai(m, sua, ten):
    wb = openpyxl.load_workbook(SRC.format(m=m))
    sua(wb)
    p = f'{T}/{ten}.xlsx'; wb.save(p)
    subprocess.run(['soffice', '--headless', '--calc', '--convert-to', 'xlsx', '--outdir', f'{T}/out', p], capture_output=True)
    return openpyxl.load_workbook(f'{T}/out/{ten}.xlsx', data_only=True)


def goc(m):
    return tinh_lai(m, lambda wb: None, f'goc_{m}')


KQ = []
def ghi(t, mo_ta, truoc, sau, dat, gc=''):
    KQ.append(dict(test=t, mo_ta=mo_ta, truoc=truoc, sau=sau, ket_qua='ĐẠT' if dat else 'KHÔNG ĐẠT', ghi_chu=gc))
    print(t, 'ĐẠT' if dat else 'KHÔNG ĐẠT', truoc, '→', sau, gc)

UT, DG = 'Ước tính Q4-26 & 2027', 'Định giá'
H0, K0 = goc('HAG'), goc('KDH')

# T01
u = H0[UT]; r = row_of(u, 'Cả năm 2026: sau loại')
a, b = u.cell(r, 4).value, H0['HAG']['I11'].value / 1000
ghi('T01', 'HAG: lãi 2026 sau loại một lần — sheet Ước tính vs sheet HAG (I11); 9T = HAG!L21', round(a, 3), round(b, 3), abs(a - b) < 0.01 and abs(H0['HAG']['L21'].value / 1000 - 850.635) < 0.01, f"9T = {H0['HAG']['L21'].value/1000:.3f} tỷ")

# T02
k = K0['Lợi nhuận & bảng cân đối']; rq2 = row_of(k, 'Q2/26'); before = k.cell(rq2, 4).value
def s2(wb):
    w = wb['Lợi nhuận & bảng cân đối']; rb = row_of(w, 'Q2/26', nth=2); w.cell(rb, 7).value = 30.3
W = tinh_lai('KDH', s2, 't02'); after = W['Lợi nhuận & bảng cân đối'].cell(rq2, 4).value
ghi('T02', 'KDH: đổi thuế gắn khoản Q2 kịch bản (a) 0 → 30,3 ở bảng cầu nối', round(before, 1), round(after, 1), abs(after - before - 30.3) < 0.01)

# T03
def s3(wb):
    w = wb[UT]; rr = row_of(w, 'Sầu riêng Lào: năng suất'); w.cell(rr, 4).value = 7
W = tinh_lai('HAG', s3, 't03')
def lay(wb):
    u = wb[UT]; d = wb[DG]
    return (u.cell(row_of(u, 'LỢI NHUẬN CÔNG TY MẸ 2027'), 4).value, d.cell(row_of(d, 'Sầu riêng'), 2).value, d.cell(row_of(d, 'Giá theo P/E'), 2).value)
b0, b1 = lay(H0), lay(W)
ghi('T03', 'HAG: năng suất sầu riêng Lào 6 → 7 tấn/ha (lãi 2027, lãi mảng sầu riêng trong định giá từng mảng, giá theo P/E)',
    [round(x, 1) for x in b0], [round(x, 1) for x in b1], all(y > x for x, y in zip(b0, b1)) and abs(b1[0] - b0[0] - 61.11) < 0.1, 'lãi mẹ tăng 61,1 tỷ đúng công thức')

# T04
def s4(wb): wb[DG]['B5'] = 15000
W = tinh_lai('HAG', s4, 't04'); d0, d1 = H0[DG], W[DG]
r10 = [r for r in range(1, d0.max_row + 1) if d0.cell(r, 1).value == 10 and isinstance(d0.cell(r, 3).value, float) and d0.cell(r, 3).value < 30][0]
ghi('T04', 'HAG: giá 13.600 → 15.000, năng suất Lào hàm ý tại P/E 10', round(d0.cell(r10, 3).value, 3), round(d1.cell(r10, 3).value, 3), abs(d1.cell(r10, 3).value - 14.298) < 0.01)

# T05
def s5(wb):
    w = wb[UT]; rr = row_of(w, 'Gladia thấp tầng: số căn bàn giao', nth=2); w.cell(rr, 4).value = 0
W = tinh_lai('KDH', s5, 't05')
def lk(wb):
    u = wb[UT]; d = wb[DG]; rg = row_of(d, 'Gladia: lãi còn lại')
    return (u.cell(row_of(u, 'LỢI NHUẬN CÔNG TY MẸ 2027'), 4).value, d.cell(rg, 2).value, d.cell(rg, 4).value)
c0, c1 = lk(K0), lk(W)
ghi('T05', 'KDH: dời 30 căn Gladia 2027 sang 2028 (lãi 2027, tổng lãi Gladia còn lại, giá trị hôm nay)', [round(x, 1) for x in c0], [round(x, 1) for x in c1],
    c1[0] < c0[0] and abs(c1[1] - c0[1]) < 0.01 and c1[2] < c0[2], 'tổng lãi giữ nguyên, giá trị hôm nay giảm vì chậm')

# T06
def s6(wb):
    w = wb[DG]; rr = row_of(w, 'Chiết khấu/năm'); w.cell(rr, 2).value = 0.15
W = tinh_lai('KDH', s6, 't06')
ghi('T06', 'KDH: chiết khấu Gladia 12% → 15%', round(c0[2], 1), round(lk(W)[2], 1), lk(W)[2] < c0[2])

# T07
def s7(wb): wb[DG]['B6'] = wb[DG]['B6'].value * 1.1
W = tinh_lai('HAG', s7, 't07')
e0 = H0[UT].cell(row_of(H0[UT], 'EPS 2027'), 4).value; e1 = W[UT].cell(row_of(W[UT], 'EPS 2027'), 4).value
ghi('T07', 'HAG: số cổ phiếu +10% → EPS 2027 (sheet Ước tính dùng ô số cổ phiếu chung)', round(e0, 1), round(e1, 1), abs(e1 - e0 / 1.1) < 0.5)

# T08
d = H0[DG]; rs = row_of(d, 'P/E \\ kịch bản') + 1
def s8(wb): wb[DG].cell(rs, 1).value = 9.5
W = tinh_lai('HAG', s8, 't08')
ghi('T08', 'HAG: đổi nhãn dòng độ nhạy P/E 8 → 9,5', round(d.cell(rs, 3).value), round(W[DG].cell(rs, 3).value), abs(W[DG].cell(rs, 3).value - 9.5 * e0) < 1)

# T09
loi = 0
for wb in (H0, K0):
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value[:4] in ('#REF', '#DIV', '#VAL', '#NAM', 'Err:', '#N/A'):
                    loi += 1
ghi('T09', 'Quét lỗi công thức cả hai file (sau tính lại bằng LibreOffice)', '21 lỗi (bản 2.1)', f'{loi} lỗi', loi == 0, 'ô hỏng của mẫu gốc thay bằng nhãn, không che bằng 0')

# T11
def s11(wb):
    w = wb['Lịch tiền']
    for lab in ('+ Thu hồi cho bên ngoài vay', '+ Tiền HGI chào bán'):
        rr = row_of(w, lab)
        for c in (2, 3, 4): w.cell(rr, c).value = 0
W = tinh_lai('HAG', s11, 't11')
w0, w1 = H0['Lịch tiền'], W['Lịch tiền']
rv = row_of(w1, '+ Vay mới cần thêm')
tong1 = sum(w1.cell(rv, c).value for c in (2, 3, 4)); tong0 = sum(w0.cell(rv, c).value for c in (2, 3, 4))
rk = row_of(w0, 'Cơ sở')
ghi('T11', 'HAG: bỏ thu hồi cho vay và tiền HGI trong lịch tiền (giữ tiền đầu kỳ 487,3) → lịch tiền phát hiện cần vay; bảng kịch bản đọc công thức',
    round(tong0, 1), round(tong1, 1), abs(tong1 - 784.8) < 2 and abs(w1.cell(rk, 7).value - tong1) < 1,
    'khớp phép thử của auditor (~785 tỷ); ô kịch bản “Cơ sở” cũng đổi theo vì là công thức. Chưa có ràng buộc hạn mức vay')

KQ.append(dict(test='T10', mo_ta='Đối chiếu P/E, P/B lịch sử giữa sheet Định giá và sheet cũ', truoc='', sau='', ket_qua='CHƯA KIỂM',
               ghi_chu='Sheet cũ dùng P/E Vietstock (2025: 9,17); sheet mới dùng giá điều chỉnh VNDirect + EPS Vietcap (10,48). Chưa hòa giải.'))
KQ.append(dict(test='T12', mo_ta='Cập nhật một quý mới / báo cáo sửa đổi', truoc='', sau='', ket_qua='CHƯA KIỂM', ghi_chu='Chưa có quy trình cập nhật quý tự động.'))
json.dump(KQ, open('/home/claude/gs/out/v2/kiem_thu.json', 'w'), ensure_ascii=False, indent=1)
