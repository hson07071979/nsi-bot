# -*- coding: utf-8 -*-
"""GHEP TRANG: du lieu + khuon part1.html + thu vien bieu do + ma JavaScript -> mot chuoi index.html.

Tach tu build_site2.py (13/12/2026) de dung chung cho dang_phan_tich.py — ban dang du phong khi FireAnt chet:
lay DATA cua ban dang gan nhat, ghep lai voi ma JS moi nhat (vd. tab Phan tich, Toan canh) ma khong can
chay lai ca day chuyen. Thu tu file JS va cach nhung giu nguyen tung chu.
"""
import json


def ghep(data):
    # p7.js phai o CUOI: no chay bo dieu huong, doi moi ham trang da khai bao xong.
    # p12.js khai bao mo hinh du lieu chung nen phai dung truoc p7.
    js = ''.join(open(f'site/{p}', encoding='utf-8').read() for p in [
        # exit_rules.js = ban JS cua exit_rules.py (TOP110 + S1, 26/09/2026) — test_exit_js.py doi chieu
        'part2.js', 'exit_rules.js', 'p3.js', 'p4.js', 'p5.js', 'part6.js',
        'p8.js', 'p9.js', 'p10.js', 'p22.js', 'p11.js', 'p12.js',
        # p13 = lop real-time VPS (ghi de napRealtime cua p11 -> phai SAU p11)
        # p14 = trang Kiem dinh (khai bao pageKiemDinh, duoc p3 tham chieu — ham
        #       khai bao duoc keo len dau pham vi nen dat sau van chay dung)
        'p13.js', 'p14.js',
        # p15 = kien truc thong tin huong khach hang (pageHomNay/pageCoHoi/pageHieuQua)
        'p15.js',
        # p16 = trang So sanh trong nganh (pageNganh). Phai sau p9 vi dung `so` va
        #       `_cpId` khai bao o do; truoc p7 vi p7 chay bo dieu huong ngay khi nap.
        'p16.js',
        # p18 = trang Chan doan & kiem toan (audit 23/09/2026), truoc p7.
        'p18.js',
        # p19 = lop quan sat R27A (duong di sau breakout + gan dat 7/8) — chi hien thi, truoc p7
        'p19.js',
        # p21 = lenh ban: viec tung ma dang cam + chuong khi gia xuong duoi nguong (03/10/2026)
        'p21.js',
        # p20 = loi le de hieu cho khach (doi thuat ngu tren trang khach, 03/10/2026) — chi doi chu hien thi
        'p20.js',
        # p23 = trang quan tri He thong giao dich (luat + lenh theo cua vao + vi the real-time, 26/11/2026)
        'p23.js',
        # p24 = trang Phan tich 150 ma (10/12/2026): tai phan_tich/*.json theo yeu cau, truoc p7
        'p24.js',
        # p25 = trang Toan canh thi truong cho khach (11/12/2026): dung ham ve + CSS cua p24
        'p25.js',
        # p26 = lớp tương tác (20/12/2026): bảng lọc 147 báo cáo, Đọc nhanh bấm được, đếm số, theo dõi mục A–F,
        #       thanh tiến độ + nút lên đầu trang. Chỉ THÊM giao diện, đọc DOM đã vẽ — đặt trước p7.
        'p26.js',
        # p27 = xem nhanh một mã, đánh dấu mã, biểu đồ vốn tương tác, kéo để đóng (24/12/2026). Đặt trước p7.
        'p27.js',
        # p28 = trang Bắt đầu cho người mới + lời mời đăng ký, che tên mã với khách chưa đăng nhập (24/12/2026)
        'p28.js',
        # p29 = bản gọn cho khách trên máy tính + đi một vòng hướng dẫn (24/12/2026)
        'p29.js',
        # p30 = hiệu ứng vào trang, đường vốn tự chạy, giá nháy khi đổi (01/01/2027). Chỉ hiển thị. Sau p27 (nối sauDoiTrang), trước p7
        'p30.js',
        # p31 = hành trình "Hệ thống có hợp với bạn?" (02/01/2027), đang chỉ mở ở trang quản trị. Trước p7
        'p31.js',
        'p7.js',
        # p17 = lop dien thoai + cai thanh app (service worker, thanh dieu huong duoi).
        #       Day la file DUY NHAT duoc nam SAU p7.js: no DOC `secs` va `go` ma p7
        #       khai bao, va chi them giao dien chu khong dinh nghia trang nao — nen
        #       dat sau khong pha thu tu. Dung them file nao khac vao sau p7.
        'p17.js'])

    html = open('site/part1.html', encoding='utf-8').read()
    # CHAN NaN/Infinity: Python ghi ra duoc, JSON.parse cua trinh duyet thi KHONG
    # -> mot o NaN lam ca trang trang. Doi het thanh null truoc khi nhung vao trang.
    data = json.loads(json.dumps(data), parse_constant=lambda c: None)

    html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))

    # Thu vien bieu do nen (Lightweight Charts cua TradingView, Apache 2.0) duoc NHUNG
    # THANG vao trang chu khong tai tu CDN. Ly do: trang nay la mot file duy nhat, anh
    # Son van mo bang duong dan tren may. Tai tu CDN thi mo offline la bieu do trang.
    try:
        lwc = open('vendor/lwc.js', encoding='utf-8').read()
        html += '<script>' + lwc.replace('</', '<\\/') + '</script>\n'
        print('nhung thu vien bieu do', round(len(lwc) / 1024), 'KB')
    except FileNotFoundError:
        print('CANH BAO: thieu vendor/lwc.js — trang Chi tiet ma se khong ve duoc bieu do')

    html += '<script>' + js + "\n</script>\n</body>\n</html>\n"
    return html
