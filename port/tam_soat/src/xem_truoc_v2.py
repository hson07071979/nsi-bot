# -*- coding: utf-8 -*-
"""Trang xem truoc tam soat HAG + KDH (ban 2)."""
import html, json
from so_lieu_v2 import *
from noi_dung import *
import tinh

E = html.escape


def so(v, d=0):
    if v is None or v == '': return '—'
    if abs(v) < 0.05: v = 0
    s = f'{v:,.{d}f}'
    return s.replace(',', '§').replace('.', ',').replace('§', '.')


def pt(v, d=1):
    return '—' if v is None else so(v * 100, d) + '%'


def para(t):
    return ''.join(f'<p>{E(x)}</p>' for x in t.split('\n') if x.strip())


def bang(cot, rows, cls=''):
    h = ''.join(f'<th>{E(str(c))}</th>' for c in cot)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def cot_bar(nhan, gia_tri, dv='tỷ', fmt=lambda v: so(v), w=640, h=200):
    """Bieu do cot mot chuoi, co am."""
    n = len(gia_tri)
    vmax = max(max(gia_tri), 0); vmin = min(min(gia_tri), 0)
    rng = (vmax - vmin) or 1
    top, bot = 24, 28
    ph = h - top - bot
    y0 = top + ph * vmax / rng
    bw = (w - 20) / n
    out = [f'<div style="max-width:{w}px"><svg viewBox="0 0 {w} {h}" class="ch" role="img">',
           f'<line x1="10" x2="{w-10}" y1="{y0:.1f}" y2="{y0:.1f}" class="base"/>']
    for i, (l, v) in enumerate(zip(nhan, gia_tri)):
        x = 10 + i * bw + bw * 0.2
        bh = ph * abs(v) / rng
        y = y0 - bh if v >= 0 else y0
        out.append(f'<g class="b"><title>{E(l)}: {fmt(v)} {dv}</title>'
                   f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw*0.6:.1f}" height="{max(bh,1):.1f}" rx="3"/>'
                   f'<text x="{x+bw*0.3:.1f}" y="{(y-5) if v>=0 else (y+bh+12):.1f}" class="v">{fmt(v)}</text>'
                   f'<text x="{x+bw*0.3:.1f}" y="{h-8}" class="l">{E(l)}</text></g>')
    out.append('</svg></div>')
    return ''.join(out)


def nd(x):
    return 0 if x % 1 == 0 else (1 if round(x, 1) == x else 2)


def gd_bang(bang_gd):
    rows = [[E(t), E(dv), so(a, nd(a)), f'<b>{so(b, nd(b))}</b>', so(c, nd(c)), f'<span class="src">{E(ng)}</span>']
            for _, t, dv, a, b, c, ng in bang_gd]
    return bang(['Giả định', 'Đơn vị', 'Thấp', 'Cơ sở', 'Cao', 'Nguồn / lý do'], rows, 'gd')


def chuoi(ma, rows):
    return (f'<h2 id="{ma}-chuoi">Chuỗi nhân quả doanh nghiệp ↔ ngành ↔ vĩ mô</h2>' +
            bang(['Biến số', 'Cơ chế tác động', 'Độ trễ', 'Chỉ tiêu để kiểm', 'Ngưỡng xem lại (giả định cơ sở)', 'Điều gì bác bỏ chính cơ chế'], [[E(x) for x in r] for r in rows], 'nho') +
            '<p class="src">Đây là khung giả thuyết cần kiểm, chưa có quan sát mới hay so sánh với doanh nghiệp cùng ngành.</p>')


def phan_chung(ma, trang_thai, ket_luan, numbers, pitch, rui_ro, doi_y, thay_doi):
    toc = ''.join(f'<a href="#{ma}-{k}">{t}</a>' for k, t in (('tt', 'Thông tin chung'), ('so', 'Số liệu lịch sử'), ('ut', 'Ước tính'), ('tien', 'Dòng tiền & tài trợ'), ('dg', 'Định giá'), ('chuoi', 'Chuỗi nhân quả')))
    s = f'<div class="tt">{E(trang_thai)}</div><nav class="toc">{toc}</nav><div class="kl">{E(ket_luan)}</div>'
    s += '<h3>Số chính</h3>' + bang(['Chỉ tiêu', 'Số', 'Ghi chú'], [[E(a), f'<b>{E(b)}</b>', E(c)] for a, b, c in numbers])
    s += '<h3>Pitch</h3><div class="pitch">' + para(pitch) + '</div>'
    s += '<div class="hai"><div><h3>3 rủi ro chính</h3><ol>' + ''.join(f'<li>{E(x)}</li>' for x in rui_ro) + '</ol></div>'
    s += '<div><h3>Quy tắc quyết định</h3><ul>' + ''.join(f'<li>{E(x)}</li>' for x in doi_y) + '</ul></div></div>'
    s += '<h3>So với luận điểm cũ (29/10/2026): thay đổi gì</h3><ul>' + ''.join(f'<li>{E(x)}</li>' for x in thay_doi) + '</ul>'
    return s


def thong_tin(ma, mo_ta, cot, rows, moc):
    s = f'<h2 id="{ma}-tt">Thông tin chung</h2>'
    for nhan, t in mo_ta:
        s += f'<div class="mt"><div class="mtn">{E(nhan)}</div><div>{para(t)}</div></div>'
    s += '<h3>Từng mảng / dự án</h3>' + bang(cot, [[('<b>' + E(c) + '</b>') if j == 0 else (f'<span class="src">{E(c)}</span>' if j == len(r) - 1 else E(c)) for j, c in enumerate(r)] for r in rows], 'nho')
    s += '<h3>Khi nào doanh thu, lợi nhuận về (2026–2030)</h3>' + bang(['Thời điểm', 'Sự kiện', 'Ảnh hưởng'], [[f'<b>{E(a)}</b>', E(b), E(c)] for a, b, c in moc])
    return s


# ======================================================= HAG
def trang_hag():
    d = tinh.hag_dinh_gia()
    s = '<h1>HAG — Hoàng Anh Gia Lai <span class="gia">13.600 đ · 06/11/2026</span></h1>'
    s += phan_chung('hag', HAG_TRANG_THAI, HAG_KET_LUAN, HAG_NUMBERS, HAG_PITCH, HAG_RUI_RO, HAG_DOI_Y, HAG_THAY_DOI)
    s += thong_tin('hag', HAG_MO_TA, HAG_BANG_MANG_COT, HAG_BANG_MANG, HAG_MOC)
    # breakdown
    s += '<h2 id="hag-so">Doanh thu, lãi gộp theo mảng</h2>'
    rows = []
    for ten in HAG_TONG_KEYS:
        dt = HAG_MANG[ten]['dt']; gv = HAG_MANG[ten]['gv']
        rows.append([f'<b>{E(ten)}</b> – doanh thu'] + [so(x) for x in dt])
        if sum(dt) > 100:
            rows.append([E('   biên gộp')] + [pt((a - b) / a) if a else '—' for a, b in zip(dt, gv)])
    tong_dt = [sum(HAG_MANG[t]['dt'][i] for t in HAG_TONG_KEYS) for i in range(len(HAG_COT))]
    tong_gv = [sum(HAG_MANG[t]['gv'][i] for t in HAG_TONG_KEYS) for i in range(len(HAG_COT))]
    rows.append(['<b>Tổng doanh thu</b>'] + [f'<b>{so(x)}</b>' for x in tong_dt])
    rows.append(['<b>Biên gộp chung</b>'] + [pt((a - b) / a) for a, b in zip(tong_dt, tong_gv)])
    rows.append(['Tỷ trọng trái cây'] + [pt(HAG_MANG[HAG_TONG_KEYS[0]]['dt'][i] / tong_dt[i], 0) for i in range(len(HAG_COT))])
    s += bang(['tỷ đồng'] + HAG_COT, rows, 'so')
    s += ('<p class="src">2021–2025: thuyết minh BCTC năm (file mẫu). Q1/26*: bản công bố lần đầu, hàng hóa ghi theo tổng. '
          '6T/26 = 9T − Q3 (bản soát xét; kiểm toán đổi hàng hóa sang ghi thuần nên không tách Q2 riêng cho mảng này). '
          'Q3/26, 9T: BCTC Q3/2026 thuyết minh 27–28. Hàng hóa, dịch vụ 6T/26 và Q3/26 tách riêng: xem file Excel.</p>')
    s += '<p>Xu hướng chính: trái cây tăng từ 1.004 tỷ (2021) lên 5.713 tỷ (2025) và giờ chiếm hơn 80% doanh thu; heo gần như biến mất. Biên gộp trái cây giữ quanh 47–55%.</p>'
    q = HAG_TRAI_CAY_QUY
    s += '<div class="hai"><div><h4>Doanh thu trái cây theo quý (tỷ)</h4>' + cot_bar([x[0] for x in q], [x[1] for x in q]) + '</div>'
    s += '<div><h4>Biên gộp trái cây theo quý (%)</h4>' + cot_bar([x[0] for x in q], [(x[1] - x[2]) / x[1] * 100 for x in q], dv='%', fmt=lambda v: so(v, 1)) + '</div></div>'
    ln = HAG_LN_QUY
    s += '<h4>Lãi công ty mẹ theo quý: báo cáo và sau khi loại khoản một lần (tỷ)</h4>'
    s += bang(['Quý', 'Báo cáo', 'Sau loại một lần', 'Khoản đã loại'], [[f'<b>{x[0]}</b>', so(x[1]), f'<b>{so(x[2])}</b>' if x[2] is not None else '—', f'<span class="src" style="white-space:normal">{E(x[3])}</span>'] for x in ln], 'so')
    s += ('<h4>Cầu nối 6 tháng 2026 (tỷ)</h4>' + bang(['Bước', 'Số', 'Ghi chú'], [
        ['Lợi nhuận trước thuế 6T', so(1162.7 + 1127.2, 1), 'BCTC Q1, Q2 (Vietcap IQ)'],
        ['− Khoản DATC miễn lãi (trước thuế)', so(-1534.5, 1), 'Q1 ghi ~750,5 vào chi phí tài chính; Q2 đảo lại và ghi 1.534,5 vào thu nhập khác'],
        ['− Lãi thanh lý phần vốn HNG (Q1)', so(-46.4, 1), 'OCBS cập nhật Q1/2026'],
        ['− Thuế 6T (giả định cơ sở: toàn bộ thuộc phần còn lại)', so(-(-10.0 + 95.9), 1), 'Q1 +10,0 (hoàn thuế); Q2 −95,9'],
        ['− Cổ đông thiểu số 6T', so(-(47.1 + 131.2), 1), 'Q2 cao bất thường (131 tỷ) — chưa rõ có gắn với khoản một lần'],
        ['= Lãi mẹ 6T sau loại (cơ sở)', f'<b>{so(1162.7+1127.2-1534.5-46.4-85.9-178.3,1)}</b>', 'giả định khoản một lần không chịu thuế, thuộc 100% công ty mẹ'],
        ['Kịch bản khác: gán toàn bộ thuế 6T vào khoản miễn lãi', so(1162.7+1127.2-1534.5-46.4-178.3,1), 'chưa xác minh — cần thuyết minh thuế BCTC soát xét'],
    ], 'so'))
    s += ('<p class="src">Chi phí lãi vay vào lãi lỗ (đã bỏ khoản miễn): 6T khoảng 389,5 tỷ (~195/quý), Q3 248,3 tỷ. Tiền lãi đã trả 9T: 956 tỷ. '
          'Q4/25 có ~1.056 tỷ miễn lãi và −369 tỷ lỗ thanh lý vườn; chưa tách đủ nên để trống, chưa có chuỗi lãi chuẩn hóa liên tục cho 2025.</p>')
    # estimate
    s += '<h2 id="hag-ut">Ước tính quý 4/2026 và năm 2027 (từ dưới lên theo từng mảng)</h2>'
    s += '<p>Cách làm: doanh thu mỗi mảng = diện tích × năng suất × giá (hoặc doanh thu quý gần nhất), nhân biên gộp ra lãi gộp; trừ chi phí bán hàng, quản lý, lãi vay; cộng doanh thu tài chính; trừ thuế và phần cổ đông thiểu số. Ba kịch bản để thấy biên độ.</p>'
    s += '<h3>Quý 4/2026 — giả định</h3>' + gd_bang(HAG_GD_Q4)
    k = {kb: tinh.hag_q4(kb) for kb in tinh.KB}
    rows = [[E(t)] + [so(k[kb]['dong'][t][0]) for kb in tinh.KB] for t in k['co_so']['dong']]
    rows += [['<b>Doanh thu</b>'] + [f'<b>{so(k[kb]["dt"])}</b>' for kb in tinh.KB],
             ['Lãi gộp'] + [so(k[kb]['lng']) for kb in tinh.KB],
             ['Lợi nhuận trước thuế'] + [so(k[kb]['lntt']) for kb in tinh.KB],
             ['<b>Lãi công ty mẹ quý 4</b>'] + [f'<b>{so(k[kb]["me"])}</b>' for kb in tinh.KB],
             ['Cả năm 2026, sau loại khoản một lần'] + [so(tinh.LN_9T_HAG_LOI + k[kb]['me']) for kb in tinh.KB]]
    s += '<h3>Quý 4/2026 — kết quả (tỷ)</h3>' + bang(['', 'Thấp', 'Cơ sở', 'Cao'], rows, 'so')
    s += '<p class="src">Đối chiếu: Q3/26 doanh thu 1.909, lãi gộp 871, lãi mẹ 406. Kịch bản thấp/cao thay đổi cùng lúc giá, sản lượng, biên, chi phí — không phải chỉ do năng suất sầu riêng.</p>'
    co = tinh.hag_q4('co_so')['me']
    import copy
    rows = []
    for ten, ma, gt in (('Diện tích sầu riêng cho trái 600 ha (thay 1.200)', 'sr_ha', 600), ('Năng suất sầu riêng 2,5 tấn/ha (thay 4)', 'sr_ns', 2.5),
                        ('Giá sầu riêng 70 triệu/tấn (thay 80)', 'sr_gia', 70), ('Giá chuối 10,5 triệu/tấn (thay 11,5)', 'ch_gia', 10.5),
                        ('Lãi vay 265 tỷ (thay 255)', 'lai_vay', 265)):
        bak = [list(r) for r in HAG_GD_Q4]
        for r in HAG_GD_Q4:
            pass
        i = [r[0] for r in HAG_GD_Q4].index(ma)
        old = HAG_GD_Q4[i]
        HAG_GD_Q4[i] = old[:4] + (gt,) + old[5:]
        v = tinh.hag_q4('co_so')['me']
        HAG_GD_Q4[i] = old
        rows.append([E(ten), so(v), so(v - co)])
    s += '<h4>Đổi từng giả định một (giữ các giả định cơ sở khác) — lãi mẹ quý 4 (tỷ)</h4>' + bang(['Thay đổi', 'Lãi mẹ Q4', 'Chênh so cơ sở'], rows, 'so')
    s += '<h3>Năm 2027 — giả định</h3>' + gd_bang(HAG_GD_27)
    k = {kb: tinh.hag_27(kb) for kb in tinh.KB}
    rows = [[E(t)] + [so(k[kb]['dong'][t][0]) for kb in tinh.KB] for t in k['co_so']['dong']]
    rows += [['<b>Doanh thu</b>'] + [f'<b>{so(k[kb]["dt"])}</b>' for kb in tinh.KB],
             ['Lãi gộp'] + [so(k[kb]['lng']) for kb in tinh.KB],
             ['Lợi nhuận trước thuế'] + [so(k[kb]['lntt']) for kb in tinh.KB],
             ['Lợi nhuận sau thuế'] + [so(k[kb]['lnst']) for kb in tinh.KB],
             ['<b>Lãi công ty mẹ 2027</b>'] + [f'<b>{so(k[kb]["me"])}</b>' for kb in tinh.KB],
             ['EPS 2027 (đ)'] + [so(k[kb]['me'] / HAG['so_cp'] * 1000) for kb in tinh.KB]]
    s += '<h3>Năm 2027 — kết quả (tỷ)</h3>' + bang(['', 'Thấp', 'Cơ sở', 'Cao'], rows, 'so')
    s += f'<p class="src">{E(HAG_OCBS)}</p>'
    s += '<h2 id="hag-tien">Dòng tiền và nhu cầu tài trợ</h2><h4>9 tháng 2026 (thực tế)</h4>' + bang(['Khoản', 'Số', 'Nguồn / ghi chú'], [[E(a), f'<b>{E(b)}</b>', E(c)] for a, b, c in HAG_TAI_TRO])
    L = tinh.hag_lich_tien('co_so')
    dong = [('Tiền đầu kỳ dùng được (tiền 87 + tiền gửi 400)', 'dau'), ('LNST ước (đã trừ lãi vay)', 'lnst'), ('+ Khấu hao', 'kh'), ('± Vốn lưu động', 'vld'),
            ('= Tiền tự tạo ra (proxy, không phải tiền từ kinh doanh đã ước đủ)', 'tao'), ('+ Thu hồi cho bên ngoài vay (giả định 50%/50%)', 'thu_hoi'),
            ('+ Tiền HGI chào bán cổ phiếu (giải tỏa 07/10)', 'ipo'), ('− Chi đầu tư (giữ nhịp 9T)', 'capex'),
            ('− Cho vay ròng ra ngoài', 'cho_vay'), ('− Trả gốc dài hạn đã biết', 'tra_goc'), ('= Tiền trước vay mới', 'truoc_vay'),
            ('+ Vay mới cần để giữ tối thiểu 500 tỷ', 'vay'), ('= Tiền cuối kỳ', 'cuoi')]
    rows = [[('<b>' + E(t) + '</b>') if t.startswith('=') else E(t)] + [so(r[k]) for r in L] for t, k in dong]
    s += '<h4>Lịch tiền Q4/2026–2028, kịch bản cơ sở (tỷ, tự khớp: cuối kỳ = đầu kỳ cột sau)</h4>' + bang(['', 'Q4/2026', '2027', '2028'], rows, 'so')
    rows = []
    for ten, th, hg, ch, cvm in tinh.HAG_KICH_BAN_TIEN:
        rows.append([E(ten)] + [so(sum(r['vay'] for r in tinh.hag_lich_tien(kb, ch, cvm, th, hg))) for kb in tinh.KB])
    s += '<h4>Vay mới cần thêm lũy kế đến hết 2028 (tỷ)</h4>' + bang(['Kịch bản', 'Lãi thấp', 'Lãi cơ sở', 'Lãi cao'], rows, 'so')
    s += ('<p class="src">Bản 2.3 coi 1.660 tỷ là tiền và tiền gửi — sai: 1.172 tỷ trong đó là khoản cho bên ngoài vay và lãi phải thu (thuyết minh 5). '
          'Tiền HGI 1.139 tỷ thuộc công ty con HGI (HAG còn 74,79%), dùng theo phương án chào bán; trước ngày tăng vốn (08/10) cũng là khoản phải trả cùng số. '
          'Giả định khác: khấu hao 600–650 tỷ/năm (9T: 445); vốn lưu động −300 tỷ/năm; chi đầu tư 600 / 2.400 / 1.800 tỷ (9T: 1.774) — chưa khớp được với kế hoạch cà phê 5.300 tỷ; LNST 2028 = 2027 × 1,3; trả trái phiếu 1.000 tỷ 08/2028. '
          'Lãi vay đã nằm trong LNST nên không trừ lại. Mọi kịch bản giả định ngân hàng đảo 5.473 tỷ nợ ngắn hạn — chưa có lịch đáo hạn từng khoản. '
          'Kết luận: chưa chứng minh được HAG tự tài trợ đến 2028; kết quả phụ thuộc thu hồi cho vay và cách dùng tiền HGI.</p>')
    # valuation
    s += '<h2 id="hag-dg">Định giá</h2>'
    ng = tinh.hag_nguoc()
    s += ('<h3>Đọc ngược từ giá 13.600 đ: thị trường đang cần gì?</h3>' + bang(['Nếu thị trường trả P/E', 'Lãi mẹ 2027 cần (tỷ)', 'Tương đương năng suất sầu riêng Lào (tấn/ha), giữ các giả định khác'],
          [[f'{p} lần', so(c), so(n, 1)] for p, c, n in ng], 'so') +
          '<p class="src">Ước tính cơ sở: 1.394 tỷ, 6 tấn/ha. Đây là các tổ hợp tương thích với giá, không phải suy ra duy nhất: thị trường cũng có thể đang nhìn lãi 2028 khi cà phê vào số.</p>')
    s += (f'<h3>Cách 1 — P/E: {so(d["pe"],0)} lần × EPS 2027 {so(d["eps27"])} đ = <b>{so(d["gia_pe"])} đ</b></h3>'
          '<p>P/E cuối năm của HAG: 2021 60,75 (bỏ — năm tái cấu trúc, lãi chỉ 203 tỷ); 2022 7,53; 2023 7,36; 2024 12,57; 2025 10,48 → trung bình 2022–2025 là 9,5. '
          'Cùng ngành (Q3/2026): DBC 6,6; PAN 3,4; BAF 122 (lãi gần 0); HNG đang lỗ — nhóm này ít mã và lãi bất thường nên chỉ tham khảo. '
          'Chọn 10 lần: bằng trung bình của chính HAG, cao hơn DBC vì HAG còn tăng sầu riêng, cà phê. File mẫu cũ dùng 15 lần vì lấy trung bình 5 năm có năm 2021.</p>')
    s += (f'<h3>Cách 2 — P/B: {so(d["pb"],1)} lần × giá trị sổ sách cuối 2026 {so(d["bv26"])} đ = <b>{so(d["gia_pb"])} đ</b></h3>'
          '<p>Giữ từ bản trước để so sánh. P/B trung bình 2022–2025 ~1,6 nhưng khi đó lợi nhuận trên vốn bị đẩy lên bởi các khoản xóa nợ. Với lợi nhuận trên vốn 2026–2027 ~8–9%, mức 1,1 chưa có cơ sở — xem cách 2b.</p>')
    rows = [[E(t), so(v), so(h, 1), f'<b>{so(g)}</b>', E(c)] for t, v, h, g, c in d['sotp']]
    rows += [[E(t), so(v), so(h, 1), f'<b>{so(v*h)}</b>', E(c)] for t, v, h, c in d['xdcb']]
    rows += [['<b>Tổng giá trị các mảng</b>', '', '', f'<b>{so(d["tong_ev"])}</b>', ''],
             ['Trừ nợ ròng (vay 8.724 − tiền 87 − tiền gửi 400)', '', '', so(-d['no_rong']), ''],
             ['Cộng cho bên ngoài vay + lãi (1.172) × hệ số thu hồi 1,0; hợp tác KD dài hạn (1.281) × 0', '', '', so(d['tstc']), 'thu hồi chưa kiểm'],
             ['Trừ phần cổ đông thiểu số (14%)', '', '', so(-d['ts']), ''],
             ['<b>Giá trị cho cổ đông HAG → mỗi cổ phiếu</b>', '', '', f'<b>{so(d["von_cp"])} tỷ → {so(d["gia_sotp"])} đ</b>', '']]
    s += '<h3>Cách 3 — Cộng giá trị từng mảng</h3>' + bang(['Mảng', 'Lãi hoạt động 2027 sau thuế / chi phí đã bỏ', 'Hệ số', 'Giá trị (tỷ)', 'Cách tính'], rows, 'so')
    s += ('<p class="src">Lãi hoạt động = lãi gộp 2027 − chi phí bán hàng, quản lý chia theo tỷ trọng doanh thu; hệ số nhân trên lãi hoạt động (trước chi phí vay) rồi mới trừ nợ ròng — khác P/E. '
          'Lãi sầu riêng 2027 dùng 2.000 ha (300 VN + 1.700 Lào). Vườn cây ăn quả dở dang 5.664 tỷ (30/09) có thể gồm một phần chính diện tích đó (chưa chuyển sang tài sản cố định), cùng 700 ha trồng mới 2026, mắc ca và cây khác. '
          'Chưa có bản đồ vườn nên KHÔNG loại được trùng; cơ sở để khoản này = 0 (không cộng). Cộng toàn bộ chỉ là kịch bản. Giảm hệ số (như bản 2.1 dùng 0,5) không phải loại trùng. '
          'Phần thiểu số trừ 14% theo tỷ trọng lợi nhuận — chỉ là xấp xỉ; giá trị từng công ty con chưa tách, mức thực có thể nằm ngoài khoảng độ nhạy.</p>')
    rows = [[f'<b>Thiểu số {round(n*100)}%</b>'] + [so(tinh.hag_dinh_gia(he_so_xdcb=x, nci=n)['gia_sotp']) for x in (0, 0.5, 1.0)] for n in (0.10, 0.14, 0.20)]
    s += '<h4>Kịch bản cộng từng mảng: phần thiểu số × phần vườn dở dang được cộng (đ)</h4>' + bang(['', 'Vườn × 0 (cơ sở)', 'Vườn × 0,5', 'Vườn × 1,0'], rows, 'so')
    s += ('<h3>Cách 2b — P/B theo lợi nhuận trên vốn</h3>'
          f'<p>Lợi nhuận trên vốn 2027 ước ~{pt(d["roe27"])}. P/B hợp lý = (ROE − tăng trưởng) ÷ (chi phí vốn − tăng trưởng) = (8,5% − 4%) ÷ (13% − 4%) ≈ {so(d["pb_lt"],2)} lần → <b>{so(d["gia_pb_lt"])} đ</b>. '
          f'Chi phí vốn 13% và tăng trưởng dài hạn 4% là giả định. P/B ngang DBC, PAN (~0,77) → <b>{so(d["gia_pb_nganh"])} đ</b>. P/B 1,1 chỉ hợp lý nếu lợi nhuận trên vốn lên ~14% (khi cà phê vào số).</p>')
    rows = [['P/E 10 × EPS 2027', so(d['gia_pe']), 'nhạy nhất với sầu riêng, lãi vay'],
            ['P/B theo lợi nhuận trên vốn (~0,5 lần)', so(d['gia_pb_lt']), 'phụ thuộc chi phí vốn, tăng trưởng giả định'],
            ['P/B ngang ngành (0,77 lần)', so(d['gia_pb_nganh']), 'DBC, PAN — ít mã, chỉ tham khảo'],
            ['Cộng từng mảng, vườn dở dang = 0', so(d['gia_sotp']), 'định giá thử: hệ số 8–10 lần chưa có benchmark cùng cơ sở'],
            ['P/B 1,1 lần', so(d['gia_pb']), 'cần lợi nhuận trên vốn ~14% — chưa có cơ sở cho 2027'],
            ['Kịch bản: cộng toàn bộ vườn dở dang', so(tinh.hag_dinh_gia(he_so_xdcb=1.0)['gia_sotp']), 'chưa loại trùng — không dùng làm cơ sở']]
    s += ('<h3>Tổng hợp — trình bày từng cách, không lấy trung bình</h3>' + bang(['Cách (kịch bản cơ sở)', 'Giá (đ)', 'Ghi chú'], rows, 'so') +
          '<p><b>Đọc kết quả:</b> trong kịch bản cơ sở không cách nào cho giá trị cao hơn giá 13.600 đ từ 20% trở lên; chỉ kịch bản cộng toàn bộ vườn dở dang (chưa loại trùng) cho ~16.700 đ. '
          'Các cách dùng chung nguồn lợi nhuận và tài sản nên không độc lập; đây không phải khoảng bao trùm kịch bản xấu/tốt (xem độ nhạy theo kịch bản lãi bên dưới).</p>')
    # sensitivity
    e = {kb: tinh.hag_27(kb)['me'] / HAG['so_cp'] * 1000 for kb in tinh.KB}
    rows = [[f'<b>P/E {p}</b>'] + [so(p * e[kb]) for kb in tinh.KB] for p in (8, 9, 10, 11, 12)]
    s += '<div class="hai"><div><h4>Độ nhạy: P/E × kịch bản lãi 2027 (đ)</h4>' + bang(['', 'Thấp', 'Cơ sở', 'Cao'], rows, 'so') + '</div>'
    rows = []
    for hs in (6, 7, 8, 9, 10):
        rows.append([f'<b>Chuối {hs} lần</b>'] + [so(tinh.hag_dinh_gia(he_so_chuoi=hs, he_so_xdcb=hv)['gia_sotp']) for hv in (0, 0.5, 1.0)])
    s += '<div><h4>Độ nhạy: cộng từng mảng — hệ số chuối × hệ số vườn chưa cho trái (đ)</h4>' + bang(['', '0', '0,5', '1,0'], rows, 'so') + '</div></div>'
    s += chuoi('hag', HAG_CHUOI)
    return s


# ======================================================= KDH
def trang_kdh():
    d = tinh.kdh_dinh_gia()
    s = '<h1>KDH — Nhà Khang Điền <span class="gia">15.100 đ · 06/11/2026</span></h1>'
    s += phan_chung('kdh', KDH_TRANG_THAI, KDH_KET_LUAN, KDH_NUMBERS, KDH_PITCH, KDH_RUI_RO, KDH_DOI_Y, KDH_THAY_DOI)
    cot = ['Dự án', 'Vị trí · quy mô (ha)', 'Sản phẩm', 'KDH sở hữu', 'Tiến độ (đến 11/2026)', 'Khi nào có doanh thu', 'Lãi / giá trị dự kiến', 'Nguồn']
    rows = [[x['ten'], f"{x['noi']} · {x['ha']}", x['sp'], x['so_huu'], x['tien_do'], x['doanh_thu'], x['loi_nhuan'], x['nguon']] for x in KDH_DU_AN]
    s += thong_tin('kdh', KDH_MO_TA, cot, rows, KDH_MOC)
    s += '<h2 id="kdh-so">Lợi nhuận theo quý: báo cáo và sau khi loại khoản một lần</h2>'
    ln = KDH_LN_QUY
    c20 = {'Q1/26': 281.4 - 285.2, 'Q2/26': 751.6 - 896.3 * 0.8, 'Q3/26': 175.6 - 129.4 * 0.8}
    s += bang(['Quý', 'Doanh thu', 'Lãi mẹ báo cáo', '(a) khoản một lần không chịu thuế', '(b) gánh hết thuế báo cáo', '(c) phép thử thuế 20%', 'Ghi chú'],
              [[f'<b>{q}</b>', so(dt, 1), so(me, 1), so(lo, 1), so(hi, 1), so(c20.get(q, lo), 1), f'<span class="src" style="white-space:normal">{E(g)}</span>'] for q, dt, me, lo, hi, g in ln], 'so')
    t9 = [sum(x[3] for x in ln[4:]), sum(x[4] for x in ln[4:]), sum(c20.values())]
    s += bang(['9 tháng 2026', '(a)', '(b)', '(c)'], [['Lãi mẹ sau loại khoản một lần', so(t9[0], 1), so(t9[1], 1), so(t9[2], 1)]], 'so')
    rows = [[f'<b>{q}</b>', so(lntt, 1), so(th, 1), so(nci, 1), so(me, 1), so(mot, 1), E(mt)] for q, dt, lntt, th, nci, me, mot, mt, tmin, tmax in KDH_CAU_NOI]
    s += ('<h4>Số gốc từng quý (tỷ)</h4>' + bang(['Quý', 'LNTT', 'Thuế báo cáo (ròng)', 'Thiểu số', 'Lãi mẹ', 'Khoản một lần trước thuế', 'Khoản'], rows, 'so') +
          '<p class="src"><b>Theo thuyết minh 31 (BCTC Q3/2026):</b> thuế hiện hành 9 tháng 89,2 tỷ (quý 3: 22,3); thuế hoãn lại ghi vào lãi lỗ 9 tháng là thu nhập 10,1 tỷ. '
          'Khoản thuế hoãn lại 272,7 tỷ “do thoái vốn công ty con dẫn đến mất quyền kiểm soát” chỉ nằm ở bảng cân đối, không có dòng tương ứng trong lãi lỗ; thuế hoãn lại 517,2 tỷ của An Lập ghi qua hợp nhất kinh doanh, cũng không qua lãi lỗ. '
          'Vì vậy khoản 896,3 tỷ quý 2 không gánh thuế trong lãi lỗ — cột (c) quý 2 (thuế 179 tỷ) không khớp thuyết minh; (a) = (b) cho quý 2. '
          'Quý 3: thuế hiện hành 22,3 tỷ tính trên thu nhập chịu thuế cả pháp nhân, chưa tách được phần của khoản bồi thường → giữ khoảng (a)–(b). '
          'Khoản 874,7 tỷ là lãi cũ nằm trong lợi nhuận chưa phân phối của cổ đông công ty mẹ (thuyết minh 4.3, 24.1) → thuộc 100% công ty mẹ. '
          'Bản scan đọc bằng OCR — số đã đối chiếu với tổng trên báo cáo. HSC tính 6 tháng lỗ ~4 tỷ; chưa có bảng HSC để hòa giải.</p>')
    s += '<h4>Lãi sau loại khoản một lần theo quý — kịch bản (a) (tỷ)</h4>' + cot_bar([x[0] for x in ln], [x[3] for x in ln])
    s += '<h2 id="kdh-ut">Ước tính quý 4/2026 và năm 2027 (theo từng dự án)</h2>'
    s += '<p>Cách làm: lãi Gladia = số căn bàn giao × lãi phần KDH mỗi căn (đi qua dòng lãi liên doanh, đã sau thuế). Phần KDH tự làm = lãi gộp − chi phí bán hàng, quản lý − lãi vay không vốn hóa + doanh thu tài chính, trừ thuế.</p>'
    s += '<h3>Quý 4/2026 — giả định</h3>' + gd_bang(KDH_GD_Q4)
    k = {kb: tinh.kdh_q4(kb) for kb in tinh.KB}
    rows = [['Lãi Gladia (phần KDH)'] + [so(k[kb]['lien_doanh']) for kb in tinh.KB],
            ['Lãi/lỗ phần tự làm trước thuế'] + [so(k[kb]['tu_lam']) for kb in tinh.KB],
            ['Thuế phần tự làm (chỉ khi có lãi)'] + [so(-k[kb]['thue']) for kb in tinh.KB],
            ['<b>Lãi công ty mẹ quý 4</b>'] + [f'<b>{so(k[kb]["me"])}</b>' for kb in tinh.KB],
            ['Cả năm 2026 báo cáo'] + [so(1208.6 + k[kb]['me']) for kb in tinh.KB],
            ['Cả năm 2026 sau loại một lần — kịch bản thuế (a) / (b)'] + [f"{so(KDH_9T_SAU_LOAI[0] + k[kb]['me'])} / {so(KDH_9T_SAU_LOAI[1] + k[kb]['me'])}" for kb in tinh.KB]]
    s += '<h3>Quý 4/2026 — kết quả (tỷ)</h3>' + bang(['', 'Thấp', 'Cơ sở', 'Cao'], rows, 'so')
    s += '<h3>Năm 2027 — giả định</h3>' + gd_bang(KDH_GD_27)
    k = {kb: tinh.kdh_27(kb) for kb in tinh.KB}
    rows = [['Gladia thấp tầng'] + [so(k[kb]['ld_thap']) for kb in tinh.KB],
            ['Gladia Heights'] + [so(k[kb]['ld_cao']) for kb in tinh.KB],
            ['Doanh thu KCN Lê Minh Xuân'] + [so(k[kb]['kcn_dt']) for kb in tinh.KB],
            ['Lãi/lỗ phần tự làm trước thuế'] + [so(k[kb]['tu_lam']) for kb in tinh.KB],
            ['Thuế phần tự làm (20%, chỉ khi có lãi; lỗ không tạo lợi ích thuế)'] + [so(-k[kb]['thue']) for kb in tinh.KB],
            ['<b>Lãi công ty mẹ 2027</b>'] + [f'<b>{so(k[kb]["me"])}</b>' for kb in tinh.KB],
            ['EPS 2027 (đ)'] + [so(k[kb]['me'] / KDH['so_cp'] * 1000) for kb in tinh.KB]]
    s += '<h3>Năm 2027 — kết quả (tỷ)</h3>' + bang(['', 'Thấp', 'Cơ sở', 'Cao'], rows, 'so')
    s += ('<p class="src">Lãi Gladia (thấp tầng, cao tầng) đã là lãi sau thuế của liên doanh. 8,85 tỷ/căn suy từ 1 quý (15 căn) — chưa kiểm cơ cấu loại căn; là ước tạm. '
          'CTCK dự báo (2025) lãi 2027 khoảng 1.468–1.932 tỷ; khác ngày dự báo và phạm vi (khi đó Gladia còn hợp nhất 51%), nên không so trực tiếp.</p>')
    s += '<h2 id="kdh-tien">Dòng tiền và nhu cầu tài trợ</h2>' + bang(['Khoản', 'Số', 'Nguồn / ghi chú'], [[E(a), f'<b>{E(b)}</b>', E(c)] for a, b, c in KDH_TAI_TRO])
    s += '<p class="src">Lịch trả gốc từng khoản ở bảng “Vay theo từng khoản” bên dưới. Chưa ghép được với dòng tiền thu từ dự án theo năm (cần lịch mở bán và thu tiền) — không giả định vốn luôn sẵn.</p>'
    rows = [[E(t), so(a1, 1), so(a0, 1), so(a1 - a0, 1)] for t, a1, a0 in KDH_HTK_DU_AN]
    rows.append(['<b>Tổng</b>', f'<b>{so(sum(x[1] for x in KDH_HTK_DU_AN),1)}</b>', f'<b>{so(sum(x[2] for x in KDH_HTK_DU_AN),1)}</b>', ''])
    s += '<h3>Tồn kho theo dự án (thuyết minh 10, tỷ)</h3>' + bang(['Dự án', '30/09/2026', '31/12/2025', 'Tăng'], rows, 'so')
    s += '<p class="src">Lãi vay vốn hóa vào tồn kho 9T: 822 tỷ. Quyền sử dụng đất các dự án đã thế chấp cho khoản vay. An Lập vào sổ theo giá trị hợp lý 5.429,5 tỷ lúc mua (02/03/2026), kèm nợ OCB 2.100 tỷ.</p>'
    L = tinh.kdh_lich_no()
    rows = [[E(nh), E(kh), so(du, 1), f'{bd[8:]}/{bd[5:7]}/{bd[:4]}', f'{kt[8:]}/{kt[5:7]}/{kt[:4]}', E(md)] for nh, kh, du, bd, kt, md in KDH_VAY]
    s += '<h3>Vay theo từng khoản (thuyết minh 23)</h3>' + bang(['Ngân hàng', 'Khoản', 'Dư nợ (tỷ)', 'Bắt đầu trả gốc', 'Kết thúc', 'Mục đích'], rows, 'nho')
    tong = sum(L.values())
    s += bang(['Trả gốc theo năm (tỷ)'] + [str(y) for y in L], [['Giả định trả đều trong khoảng thời gian'] + [so(v) for v in L.values()]], 'so')
    s += (f'<p class="src">Năm 2027 phải trả ~{so(L.get(2027,0))} tỷ (OCB 1.479 tỷ đến hạn 20/04/2027; VietinBank Tân Tạo bắt đầu trả 24/02/2027), nhỏ hơn tiền mặt 6.484 tỷ. '
          f'Theo cách trả đều, 2028–2029 chiếm {pt((L.get(2028,0)+L.get(2029,0))/tong,0)}; auditor dẫn BSC 05/11/2026 là ~64% (có thể tính theo năm bắt đầu trả) — chưa đối chiếu được báo cáo BSC.</p>')
    s += '<h2 id="kdh-dg">Định giá</h2>'
    r = d['r']
    rows = [[E(t), f'<b>{so(v)}</b>', E(c), f'<span class="src">{E(n)}</span>'] for t, v, c, n in r['rows']]
    rows += [['<b>Tổng giá trị dự án</b>', f'<b>{so(r["tong"])}</b>', '', ''],
             ['+ Tiền và đầu tư ngắn hạn', so(KDH['tien'] + KDH['dt_nh']), '', 'BCTC Q3/26'],
             ['− Nợ vay', so(-KDH['vay']), '', 'BCTC Q3/26'],
             ['− Cổ đông không kiểm soát', so(-KDH['thieu_so']), '', 'BCTC Q3/26'],
             ['− Thuế TNDN hoãn lại phải trả', so(-KDH_THUE_HOAN_LAI), 'gồm 517,2 tỷ từ đánh giá lại An Lập', 'BCTC Q3/26 TM 31.3'],
             ['<b>Giá trị tài sản ròng → mỗi cổ phiếu</b>', f'<b>{so(r["rnav"])} tỷ → {so(r["cp"])} đ</b>', '', '1.245,3 triệu cp']]
    gl = tinh.gladia_lich()
    s += ('<h3>Gladia: lịch lãi còn lại phần KDH (ngày định giá 30/09/2026, chiết khấu 12%/năm)</h3>' +
          bang(['Đợt', 'Mốc giả định', 't (năm)', 'Lãi phần KDH (tỷ)', 'Hệ số 1/1,12^t', 'Giá trị hôm nay (tỷ)'],
               [[E(a), E(m), so(t, 3), so(v, 1), so(f, 3), so(p, 1)] for a, m, t, v, f, p in gl] +
               [['<b>Cộng</b>', '', '', f'<b>{so(sum(x[3] for x in gl),1)}</b>', '', f'<b>{so(sum(x[5] for x in gl),1)}</b>']], 'so') +
          f'<p class="src">Lãi/căn thấp tầng 18,07 tỷ cấp dự án (= 132,7 ÷ 48,95% ÷ 15, suy từ 1 quý). Mốc = giữa kỳ ghi nhận; giả định tiền về KDH cùng lúc ghi lãi (chưa kiểm — tiền chỉ về khi liên doanh chia). '
          f'Khoản đầu tư liên doanh theo sổ sách 1.276,5 tỷ (vốn góp + lãi đã ghi) chiết khấu đến mốc hoàn vốn giả định 30/09/2028 (t = 2) → {so(KDH["ts_lk"]/1.12**2,1)} tỷ. '
          'Chưa biết thành phần giá sổ sách, vốn phải góp thêm, nợ ở liên doanh và tỷ lệ phân phối — chưa chứng minh được hai khoản không trùng (A19 mở).</p>')
    s += '<h3>Cách 1 — Giá trị tài sản ròng (RNAV): cộng giá trị từng dự án, cộng tiền, trừ nợ và thiểu số</h3>' + bang(['Dự án', 'Giá trị (tỷ)', 'Cách tính', 'Nguồn'], rows, 'so')
    s += (f'<p>Giá 15.100 đ bằng {pt(1-d["ck_hien"],0)} giá trị này (chiết khấu {pt(d["ck_hien"],0)}). Cổ phiếu bất động sản thường giao dịch dưới giá trị quỹ đất vì phải chờ nhiều năm và rủi ro pháp lý; '
          f'mức chiết khấu trung bình 3 năm của KDH khoảng 37%. Áp 37% → <b>{so(d["gia_rnav"])} đ</b>.</p>'
          '<p class="src">Bảng gốc MBS (30/10/2025) trộn hai loại: chiết khấu dòng tiền (Solina, Tân Tạo, Lê Minh Xuân) và giá sổ sách (Phong Phú 2, Bình Trưng Đông, khác). Ở đây: tính lại Gladia theo 49%, số căn còn lại và lịch bàn giao; '
          'thêm An Lập theo giá mua; trừ thêm 30% cho Tân Tạo (rủi ro pháp lý riêng, ngoài phần chiết khấu MBS đã có). Không cộng phần tồn kho tăng 4.273 tỷ từ 10/2025 vì chưa tách được theo dự án — đưa vào độ nhạy. '
          'Ba tầng chiết khấu (DCF của MBS, trừ 30% Tân Tạo, chiết khấu thị trường 37%) nhằm xử lý thời gian, pháp lý một dự án, và mức thị trường thường trả cho RNAV — nhưng chưa chứng minh được chúng không chồng lên nhau. '
          'Mức 37% lấy từ Vietcap (2025, qua elibook) — chưa có bảng dữ liệu gốc theo thời điểm. Mô hình lai giá trị dự án ngày 10/2025 với tiền, nợ ngày 30/09/2026.</p>')
    s += bang(['Độ nhạy', 'RNAV (đ/cp)', 'Giá trị ước tính (đ)'], [
        ['Cơ sở', so(r['cp']), so(d['gia_hop'])],
        ['Cộng thêm tồn kho tăng 4.273 tỷ (bản trước)', so(tinh.kdh_rnav(them_htk=True)['cp']), so(tinh.kdh_dinh_gia(them_htk=True)['gia_hop'])],
        ['Gladia chiết khấu 15%/năm', so(tinh.kdh_rnav(ck_lai=0.15)['cp']), ''],
        ['Không tính khoản vốn trong liên doanh Gladia', so(tinh.kdh_rnav(he_von=0)['cp']), so(tinh.kdh_dinh_gia(he_von=0)['gia_hop'])]], 'so')
    s += (f'<h3>Cách 2 — P/B: 1,1 lần × giá trị sổ sách {so(d["bv"])} đ = <b>{so(d["gia_pb"])} đ</b></h3>'
          '<p>P/B cuối năm của KDH: 2021 1,99 (bỏ — đỉnh thị trường); 2022 1,10; 2023 1,21; 2024 1,55; 2025 1,52 → trung bình 1,35. Cùng ngành hiện nay: NLG 0,88; DIG 0,87; DXG 0,97; VHM 1,78 → trung vị 0,92. '
          'Chọn 1,1: KDH có quỹ đất sạch tốt hơn mặt bằng ngành nhưng lãi kinh doanh chính 2026–2027 rất thấp.</p>')
    s += (f'<h3>Tham khảo — P/E 2027 ở giá hiện tại: {so(KDH["gia"]/d["eps27"],1)} lần</h3>'
          '<p>Không dùng để ra giá: lãi nhảy theo đợt bàn giao (2026 chủ yếu là khoản một lần, 2027 thấp, 2028 cao). Cùng ngành: NLG 22,3; DIG 13,4; VHM 5,2; DXG 120.</p>')
    s += bang(['Cách', 'Giá (đ)', 'Trọng số'], [['RNAV trừ chiết khấu 37%', so(d['gia_rnav']), '50%'], ['P/B 1,1 lần', so(d['gia_pb']), '50%'],
                                               ['<b>Giá trị ước tính hôm nay (30/09/2026)</b>', f'<b>{so(d["gia_hop"])}</b>', f'{pt(d["gia_hop"]/KDH["gia"]-1)} so giá 15.100']], 'so')
    rows = []
    for ck in (0.25, 0.30, 0.37, 0.45, 0.50):
        rows.append([f'<b>Chiết khấu {round(ck*100)}%</b>'] + [so(tinh.kdh_rnav(cat_tan_tao=c)['cp'] * (1 - ck)) for c in (0, 0.3, 0.5)])
    s += '<h4>Độ nhạy: chiết khấu so với RNAV × phần trừ rủi ro Tân Tạo (đ)</h4>' + bang(['', 'Trừ 0%', 'Trừ 30%', 'Trừ 50%'], rows, 'so')
    s += ('<p class="src">Đây là giá trị hôm nay, không phải giá mục tiêu ngày tương lai. Chưa tính lợi suất mỗi năm: cần giá trị và giá bán giả định ở một ngày cụ thể (vd 30/09/2028), '
          'cộng tiền chia cho cổ đông (Q2/26 KDH trả 224 tỷ cổ tức), rồi so chi phí vốn cùng kỳ hạn. Bản 2.1 viết “~3%/năm” — đã rút.</p>')
    s += chuoi('kdh', KDH_CHUOI)
    return s


def trang_excel():
    """Hien thi lai moi sheet cua 2 file Excel (gia tri da tinh lai) — HTML la loi, Excel chi la ban sao co cong thuc."""
    import openpyxl, datetime
    out = ['<section id="xl"><h1>Số liệu Excel — toàn bộ các sheet</h1><p class="src">Giá trị đã tính lại từ file Excel cùng phiên bản. '
           'Ô màu vàng trong Excel là giả định. Lỗi #REF!/#DIV/0! ở sheet “PT theo nganh” có sẵn trong file mẫu gốc.</p>']
    for ma in ('HAG', 'KDH'):
        wb = openpyxl.load_workbook(f'/home/claude/gs/out/v2/recalc/GS_{ma} - Tam soat cp - 11.2026.xlsx', data_only=True)
        out.append(f'<h2>{ma}</h2><nav class="toc">' + ''.join(f'<a href="#xl-{ma}-{i}">{E(ws.title)}</a>' for i, ws in enumerate(wb)) + '</nav>')
        for i, ws in enumerate(wb):
            rows = []
            maxc = 0
            for row in ws.iter_rows(max_col=min(ws.max_column, 30)):
                v = [c for c in row]
                if any(c.value not in (None, '') for c in v):
                    last = max(j for j, c in enumerate(v) if c.value not in (None, ''))
                    maxc = max(maxc, last + 1)
                    rows.append(v)
            def f(c):
                if c is None: return ''
                x = c.value
                fm = c.number_format or ''
                if isinstance(x, (int, float)) and not isinstance(x, bool) and '%' in fm:
                    return pt(x, 1)
                if x is None: return ''
                if isinstance(x, bool): return str(x)
                if isinstance(x, float):
                    if abs(x) < 1 and x != 0: return so(x, 3)
                    return so(x, 1) if abs(x) < 1000 else so(x, 0)
                if isinstance(x, int): return so(x, 0)
                if isinstance(x, (datetime.date, datetime.datetime)): return x.strftime('%d/%m/%Y')
                return E(str(x)).replace('\n', '<br>')
            body = ''.join('<tr>' + ''.join(f'<td>{f(x)}</td>' for x in (r + [None] * maxc)[:maxc]) + '</tr>' for r in rows)
            out.append(f'<h3 id="xl-{ma}-{i}">{ma} · {E(ws.title)}</h3><div class="tw"><table class="nho xl"><tbody>{body}</tbody></table></div>')
    out.append('</section>')
    return ''.join(out)


CSS = '''
:root{--bg:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--line:#e4e2dc;--acc:#1f4e78;--soft:#eef4fb;--bar:#2a78d6}
@media (prefers-color-scheme:dark){:root{--bg:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--acc:#86b6ef;--soft:#22303f;--bar:#3987e5}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,Segoe UI,Roboto,sans-serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 20px;display:flex;gap:10px;align-items:center;z-index:2;flex-wrap:wrap}
header b{margin-right:auto}button{border:1px solid var(--line);background:transparent;color:var(--ink);padding:6px 14px;border-radius:6px;cursor:pointer;font:inherit}
button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
main{max-width:1180px;margin:0 auto;padding:10px 20px 60px}section{display:none}section.on{display:block}
h1{font-size:24px;margin:18px 0 10px}h1 .gia{font-size:15px;color:var(--ink2);font-weight:400;margin-left:8px}
h2{font-size:19px;margin:34px 0 8px;padding-top:12px;border-top:2px solid var(--acc);color:var(--acc)}h3{font-size:16px;margin:20px 0 6px}h4{font-size:14px;margin:14px 0 4px;color:var(--ink2)}
.kl{background:var(--soft);border-left:4px solid var(--acc);padding:12px 16px;font-weight:600;border-radius:4px}
.pitch p{margin:0 0 10px}.hai{display:grid;grid-template-columns:1fr 1fr;gap:24px}@media(max-width:800px){.hai{grid-template-columns:1fr}}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13.5px;margin:4px 0 8px}th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:var(--soft);font-weight:600;position:sticky;top:0}table.so td:not(:first-child){text-align:right;white-space:nowrap}table.nho{font-size:12.5px}
table.gd td:nth-child(3),table.gd td:nth-child(4),table.gd td:nth-child(5){text-align:right;white-space:nowrap}
.src{color:var(--ink2);font-size:12px}p.src{margin-top:2px}
.mt{display:grid;grid-template-columns:190px 1fr;gap:14px;padding:8px 0;border-bottom:1px solid var(--line)}.mt p{margin:0 0 6px}.mtn{font-weight:600;color:var(--acc)}
@media(max-width:700px){.mt{grid-template-columns:1fr;gap:2px}}
svg.ch{width:100%;height:auto}svg .base{stroke:var(--ink2);stroke-width:1}svg rect{fill:var(--bar)}svg g.b:hover rect{opacity:.8}
svg text{font-size:11px;fill:var(--ink2);text-anchor:middle}svg text.v{fill:var(--ink)}
.tt{background:#fff2cc;color:#5a4500;border:1px solid #e6c200;padding:8px 12px;border-radius:6px;font-size:13px;margin-bottom:10px}
.toc{display:flex;flex-wrap:wrap;gap:6px 14px;margin:6px 0 12px;font-size:13.5px}.toc a,a{color:var(--acc)}
h2{scroll-margin-top:60px}
table.xl td{white-space:nowrap;max-width:420px;overflow:hidden;text-overflow:ellipsis}table.xl td:hover{white-space:normal}
.note{background:var(--soft);padding:10px 14px;border-radius:6px;font-size:13.5px}
'''


def main():
    nguon = ''.join(f'<li>{E(t)} — ' + (f'<a href="{E(u)}" target="_blank" rel="noopener">{E(u)}</a>' if u.startswith('http') else f'<span class="src">{E(u)}</span>') + '</li>' for t, u in NGUON_CHUNG)
    nk = bang(['Ngày', 'Mã', 'Phiên bản', 'Nội dung'], [[E(a), E(b), E(c), E(d)] for a, b, c, d in NHAT_KY])
    gui = ''.join(f'<li>{E(x)}</li>' for x in CAN_SON_GUI)
    chung = ('<section id="nguon"><h1>Nguồn và tài liệu cần thêm</h1><h2>Nguồn đã dùng</h2><ol>' + nguon + '</ol>'
             '<h2>Tài liệu tôi chưa tải được — nhờ anh Sơn gửi</h2><ul>' + gui + '</ul>'
             '<h2>Nhật ký phiên bản và dự báo đã khóa</h2>' + nk +
             '<h2>Audit 10 vòng (chiều 09/11/2026) — trạng thái</h2>' + bang(['Phát hiện', 'Mức', 'Trạng thái', 'Bằng chứng'], [[E(a), E(b), f'<b>{E(c)}</b>', E(d)] for a, b, c, d in AUDIT_10V], 'nho') +
             '<h2>Audit Excel 09/11/2026 — trạng thái</h2>' + bang(['Mục', 'Nội dung', 'Trạng thái', 'Bằng chứng'], [[E(a), E(b), f'<b>{E(c)}</b>', E(d)] for a, b, c, d in EXCEL_AUDIT], 'nho') +
             '<h2>Phép thử T01–T12 (chạy trên bản sao, tính lại bằng LibreOffice)</h2>' + bang(['Test', 'Thao tác', 'Trước', 'Sau', 'Kết quả', 'Ghi chú'],
                 [[E(k['test']), E(k['mo_ta']), E(str(k['truoc'])), E(str(k['sau'])), f"<b>{E(k['ket_qua'])}</b>", E(k['ghi_chu'])] for k in __import__('json').load(open('/home/claude/gs/out/v2/kiem_thu.json'))], 'nho') +
             '<h2>Trạng thái 28 mục audit (chấm lại 09/11/2026 theo bằng chứng)</h2>' + bang(['Mục', 'Mức', 'Trạng thái', 'Ghi chú'], [[E(a), E(b), f'<b>{E(c)}</b>', E(d)] for a, b, c, d in AUDIT], 'nho') +
             '<h2>Cách đọc</h2><div class="note">Đơn vị: tỷ đồng, trừ khi ghi khác. “Sau loại khoản một lần” = lợi nhuận báo cáo trừ các khoản một lần (miễn lãi, thanh lý HNG, lãi mua rẻ, ghi nhận lại lãi cũ, bồi thường) theo kịch bản thuế ghi kèm — chưa phải lợi nhuận chuẩn hóa đầy đủ. '
             'Giả định là ô màu vàng trong Excel; mọi sheet Excel hiển thị lại ở tab “Số liệu Excel”. Trạng thái: nghiên cứu — chưa nghiệm thu.</div></section>')
    body = (f'<header><b>Tầm soát — bản 2.4 · 09/11/2026 · nghiên cứu, chưa nghiệm thu</b>'
            '<button class="on" data-t="hag">HAG</button><button data-t="kdh">KDH</button><button data-t="xl">Số liệu Excel</button><button data-t="nguon">Nguồn</button></header>'
            f'<main><section id="hag" class="on">{trang_hag()}</section><section id="kdh">{trang_kdh()}</section>{trang_excel()}{chung}</main>')
    js = ('<script>document.querySelectorAll("header button").forEach(b=>b.onclick=()=>{document.querySelectorAll("header button").forEach(x=>x.classList.toggle("on",x===b));'
          'document.querySelectorAll("section").forEach(s=>s.classList.toggle("on",s.id===b.dataset.t));scrollTo(0,0)})</script>')
    doc = f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tầm soát HAG, KDH — xem trước</title><style>{CSS}</style></head><body>{body}{js}</body></html>'
    out = '/home/claude/gs/out/v2/tam_soat_xem_truoc_v2.html'
    open(out, 'w', encoding='utf-8').write(doc)
    print(out, len(doc))


if __name__ == '__main__':
    main()
