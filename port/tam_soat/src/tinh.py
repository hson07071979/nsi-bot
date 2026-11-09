# -*- coding: utf-8 -*-
"""Tinh uoc tinh + dinh gia tu gia dinh. Cung cong thuc se ghi vao Excel."""
from so_lieu_v2 import *

KB = ('thap', 'co_so', 'cao')


def gd(bang, kb):
    i = KB.index(kb) + 3
    return {r[0]: r[i] for r in bang}


def hag_q4(kb):
    g = gd(HAG_GD_Q4, kb)
    dong = {}
    dong['Chuối'] = (g['ch_sl'] * g['ch_gia'] / 1000, g['ch_bien'])
    dong['Sầu riêng (Lào trái vụ)'] = (g['sr_ha'] * g['sr_ns'] * g['sr_gia'] / 1000, g['sr_bien'])
    dong['Dâu tằm'] = (g['dau'], g['dau_bien'])
    dong['Hàng hóa'] = (g['hh'], g['hh_bien'])
    dong['Dịch vụ'] = (g['dv'], g['dv_bien'])
    dong['Heo'] = (g['heo'], g['heo_bien'])
    return _hag_kq(dong, g)


def hag_27(kb):
    g = gd(HAG_GD_27, kb)
    dong = {}
    dong['Chuối'] = (g['ch_ha'] * g['ch_ns'] * g['ch_gia'] / 1000, g['ch_bien'])
    dong['Sầu riêng Việt Nam'] = (g['srvn_ha'] * g['srvn_ns'] * g['srvn_gia'] / 1000, g['sr_bien'])
    dong['Sầu riêng Lào'] = (g['srl_ha'] * g['srl_ns'] * g['srl_gia'] / 1000, g['sr_bien'])
    dong['Cà phê (vụ đầu)'] = (g['cf_ha'] * g['cf_ns'] * g['cf_gia'] / 1000 * g['cf_ghi'] / 100, g['cf_bien'])
    dong['Dâu tằm – tơ'] = (g['dau'], g['dau_bien'])
    dong['Hàng hóa + dịch vụ'] = (g['hh'], g['hh_bien'])
    dong['Heo'] = (g['heo'], g['heo_bien'])
    return _hag_kq(dong, g)


def _hag_kq(dong, g):
    dt = sum(v[0] for v in dong.values())
    lng = sum(v[0] * v[1] / 100 for v in dong.values())
    lntt = lng - g['cp_bh'] - g['lai_vay'] + g['tc_thu'] + g['khac']
    lnst = lntt - max(lntt, 0) * g['thue'] / 100  # lỗ không tạo lợi ích thuế
    me = lnst * (1 - g['ts'] / 100)
    return dict(dong=dong, dt=dt, lng=lng, lntt=lntt, lnst=lnst, me=me, g=g)


def kdh_q4(kb):
    g = gd(KDH_GD_Q4, kb)
    ld = g['gl_can'] * g['gl_lai']
    lng = g['bds'] * g['bds_bien'] / 100 + g['dv'] * g['dv_bien'] / 100
    tu_lam = lng - g['cp_bh'] - g['tc_chi'] + g['tc_thu']
    thue = max(tu_lam, 0) * 0.2
    me = ld + tu_lam - thue
    return dict(thue=thue, lien_doanh=ld, dt=g['bds'] + g['dv'], lng=lng, tu_lam=tu_lam, me=me, g=g)


def kdh_27(kb):
    g = gd(KDH_GD_27, kb)
    ld_thap = g['gl_can'] * g['gl_lai']
    ld_cao = g['gh_tl'] / 100 * g['gh_ln'] * g['gh_sh'] / 100
    kcn_dt = g['kcn_ha'] * 10000 * g['kcn_gia'] / 1000  # ha → m² ; triệu/m² → tỷ
    lng = kcn_dt * g['kcn_bien'] / 100 + g['bds'] * g['bds_bien'] / 100
    tu_lam = lng - g['cp_bh'] - g['tc_chi'] + g['tc_thu']
    thue = max(tu_lam, 0) * g['thue'] / 100
    me = ld_thap + ld_cao + tu_lam - thue
    return dict(thue=thue, ld_thap=ld_thap, ld_cao=ld_cao, kcn_dt=kcn_dt, dt=kcn_dt + g['bds'] + g['dv'], lng=lng,
                tu_lam=tu_lam, me=me, g=g)


# ------------------------------------------------------------ HAG định giá
LN_9T_HAG_LOI = HAG_LN_9T_SAU_LOAI  # 850,7: LN mẹ 9T/26 sau khi loại miễn lãi DATC và lãi HNG
LN_9T_HAG_BC = 1125.5635 + 900.1796 + 405.796


def hag_dinh_gia(pe=10.0, pb=1.1, kb='co_so', he_so_chuoi=8.0, he_so_sr=10.0, he_so_xdcb=0.0, nci=0.14, thu_hoi=1.0, he_bcc=0.0):
    q4 = hag_q4(kb)
    n27 = hag_27(kb)
    sc = HAG['so_cp']
    eps26 = (LN_9T_HAG_LOI + q4['me']) / sc * 1000
    eps27 = n27['me'] / sc * 1000
    bv26 = (HAG['vcsh_me'] + q4['me']) / sc * 1000
    # P/E
    gia_pe = pe * eps27
    gia_pb = pb * bv26
    # Tổng giá trị từng mảng (năm 2027, cơ sở)
    d = n27['dong']
    g = n27['g']
    dt = n27['dt']
    def ebit(*ten):
        dt_m = sum(d[t][0] for t in ten)
        lng_m = sum(d[t][0] * d[t][1] / 100 for t in ten)
        return lng_m - g['cp_bh'] * dt_m / dt
    thue = 1 - g['thue'] / 100
    m = []
    m.append(('Chuối', ebit('Chuối') * thue, he_so_chuoi, 'lợi nhuận hoạt động 2027 sau thuế × hệ số'))
    m.append(('Sầu riêng', ebit('Sầu riêng Việt Nam', 'Sầu riêng Lào') * thue, he_so_sr, 'như trên, hệ số cao hơn vì còn tăng sản lượng'))
    m.append(('Dâu tằm – tơ', ebit('Dâu tằm – tơ') * thue, he_so_sr, 'như sầu riêng'))
    m.append(('Hàng hóa, dịch vụ, heo', ebit('Hàng hóa + dịch vụ', 'Heo') * thue, 6.0, 'mảng thương mại, hệ số thấp'))
    gt = [(t, v, h, v * h, c) for t, v, h, c in m]
    xdcb = [('Vườn cà phê đang trồng (chi phí đã bỏ)', 3920.0, 1.0, 'giá gốc × 1,0 — vụ đầu 10/2027'),
            ('Vườn cây ăn quả dở dang (chưa phân giải trùng với sầu riêng 2027)', 5664.3, he_so_xdcb, f'giá gốc × {he_so_xdcb} — cơ sở 0 cho tới khi có bản đồ vườn'),
            ('Chăn nuôi, nhà xưởng đang xây', 765.0 + 79.8 + 96.3, 0.5, 'giá gốc × 0,5 — mảng heo đã thu hẹp')]
    tong_ev = sum(x[3] for x in gt) + sum(v * h for _, v, h, _ in xdcb)
    no_rong = HAG['vay'] - HAG['tien'] - HAG['tien_gui']
    tstc = (HAG['cho_vay'] + HAG['lai_cho_vay']) * thu_hoi + HAG['hop_tac'] * he_bcc
    truoc_ts = tong_ev - no_rong + tstc
    ts = truoc_ts * nci
    von_cp = truoc_ts - ts
    gia_sotp = von_cp / sc * 1000
    roe27 = n27['me'] / (bv26 * sc / 1000)
    pb_ly_thuyet = (roe27 - 0.04) / (0.13 - 0.04)
    gia_pb_lt = pb_ly_thuyet * bv26
    gia_pb_nganh = 0.77 * bv26
    gia_hop = (gia_pe + gia_pb + gia_sotp) / 3
    return dict(tstc=tstc, roe27=roe27, pb_lt=pb_ly_thuyet, gia_pb_lt=gia_pb_lt, gia_pb_nganh=gia_pb_nganh, q4=q4, n27=n27, eps26=eps26, eps27=eps27, bv26=bv26, gia_pe=gia_pe, gia_pb=gia_pb,
                sotp=gt, xdcb=xdcb, tong_ev=tong_ev, no_rong=no_rong, ts=ts, von_cp=von_cp,
                gia_sotp=gia_sotp, gia_hop=gia_hop, pe=pe, pb=pb)


# ------------------------------------------------------------ KDH định giá
GL_CON_LAI = 226 - 95
SH_GL = 0.4895
GL_LAI_CAN_DA = 132.7 / SH_GL / 15  # lãi cấp dự án mỗi căn


# Ngày định giá: 30/09/2026. Mốc dòng tiền = giữa kỳ ghi nhận; giả định tiền về cùng lúc ghi lãi (chưa xác minh).
GL_LICH = [  # (mô tả, số căn hoặc tỷ lệ, loại, mốc, t năm từ 30/09/2026)
    ('Thấp tầng Q4/2026', 15, 'can', '15/11/2026', 0.125),
    ('Thấp tầng 2027', 30, 'can', '30/06/2027', 0.75),
    ('Thấp tầng 2028 (86 căn còn lại)', None, 'can', '30/06/2028', 1.75),
    ('Gladia Heights 35% (Q4/2027)', 0.35, 'cao', '15/11/2027', 1.125),
    ('Gladia Heights 65% (2028)', 0.65, 'cao', '30/06/2028', 1.75),
]
GL_VON_T = 2.0  # hoàn vốn góp/lãi đã ghi khi liên doanh kết thúc phần lớn dự án, giả định 30/09/2028


def gladia_lich(ck=0.12, lai_can=None, lai_cao=2000.0):
    lc = lai_can or GL_LAI_CAN_DA
    rows = []
    for ten, sl, loai, moc, t in GL_LICH:
        if loai == 'can':
            n = sl if sl is not None else GL_CON_LAI - 45
            goc = n * lc * SH_GL
        else:
            goc = sl * lai_cao * SH_GL
        rows.append((ten, moc, t, goc, 1 / (1 + ck) ** t, goc / (1 + ck) ** t))
    return rows


def gladia_pv(ck=0.12, lai_can=None):
    rows = gladia_lich(ck, lai_can)
    return sum(r[3] for r in rows), sum(r[5] for r in rows)


def kdh_rnav(cat_tan_tao=0.30, ck_lai=0.12, them_htk=False, he_von=1.0, he_dtl=1.0):
    goc, gl = gladia_pv(ck_lai)
    rows = []
    for ten, v, he, cach, nguon in KDH_RNAV:
        if v is None:
            rows.append((ten, gl, cach, nguon))
        elif ten.startswith('Tân Tạo'):
            rows.append((f'Tân Tạo (đã trừ {round(cat_tan_tao*100)}% rủi ro pháp lý)', v * (1 - cat_tan_tao),
                         f'MBS 25.352 tỷ × {round((1-cat_tan_tao)*100)}%', nguon))
        else:
            rows.append((ten, v * he, cach, nguon))
    # khoản đầu tư liên doanh theo sổ sách: chiết khấu đến mốc hoàn vốn giả định (chưa phân giải)
    rows = [(t, (KDH['ts_lk'] / (1 + ck_lai) ** GL_VON_T * he_von if t.startswith('Khoản đầu tư') else v), c, n) for t, v, c, n in rows]
    if them_htk:
        rows.append(('Tiền đổ thêm vào dự án từ 10/2025 (độ nhạy)', KDH_HTK_TANG, 'HTK tăng trừ An Lập', 'BCTC'))
    tong = sum(r[1] for r in rows)
    rnav = tong + KDH['tien'] + KDH['dt_nh'] - KDH['vay'] - KDH['thieu_so'] - KDH_THUE_HOAN_LAI * he_dtl
    return dict(rows=rows, tong=tong, rnav=rnav, cp=rnav / KDH['so_cp'] * 1000, gl_goc=goc)


def kdh_dinh_gia(ck_rnav=0.37, pb=1.1, cat_tan_tao=0.30, them_htk=False, he_von=1.0):
    r = kdh_rnav(cat_tan_tao, them_htk=them_htk, he_von=he_von)
    bv = KDH['vcsh_me'] / KDH['so_cp'] * 1000
    gia_rnav = r['cp'] * (1 - ck_rnav)
    gia_pb = bv * pb
    n27 = kdh_27('co_so')
    eps27 = n27['me'] / KDH['so_cp'] * 1000
    gia_hop = 0.5 * gia_rnav + 0.5 * gia_pb
    return dict(r=r, bv=bv, gia_rnav=gia_rnav, gia_pb=gia_pb, eps27=eps27, gia_hop=gia_hop,
                ck_hien=1 - KDH['gia'] / r['cp'], n27=n27)


KY = ('Q4/26', '2027', '2028')
HAG_TIEN_GD = {  # giả định lịch tiền (tỷ). Proxy, ghi rõ.
    'tien_dau': 87.3 + 400.0,  # tiền + tiền gửi có kỳ hạn 30/09/2026 (TM 4.1, 5)
    'tien_toi_thieu': 500.0,
    'hgi_ipo': {'Q4/26': 1139.0, '2027': 0.0, '2028': 0.0},  # TM 4.2: giải tỏa 07/10/2026 — tiền của HGI (HAG còn 74,79%), dùng theo phương án chào bán
    'thu_hoi_cho_vay': {'Q4/26': 0.0, '2027': 586.1, '2028': 586.1},  # 1.172,2 tỷ cho vay + lãi, giả định thu 50%/50% 2027–2028
    'khau_hao': {'Q4/26': 150.0, '2027': 600.0, '2028': 650.0},
    'von_luu_dong': {'Q4/26': 0.0, '2027': -300.0, '2028': -300.0},
    'capex': {'Q4/26': 600.0, '2027': 2400.0, '2028': 1800.0},
    'cho_vay_rong': {'Q4/26': 0.0, '2027': 0.0, '2028': 0.0},
    'tra_goc_dai_han': {'Q4/26': 0.0, '2027': 0.0, '2028': 1000.0},
    'lnst_2028_tang': 0.30,
}
HAG_KICH_BAN_TIEN = [  # (tên, hệ số thu hồi cho vay, hệ số tiền HGI, hệ số chi đầu tư, cho vay mới/năm)
    ('Cơ sở', 1.0, 1.0, 1.0, 0.0),
    ('Không thu hồi được cho vay', 0.0, 1.0, 1.0, 0.0),
    ('Không thu hồi + không dùng tiền HGI', 0.0, 0.0, 1.0, 0.0),
    ('Chi đầu tư × 1,5', 1.0, 1.0, 1.5, 0.0),
    ('Tiếp tục cho vay ~1.200 tỷ/năm', 1.0, 1.0, 1.0, 1200.0),
]


def hag_lich_tien(kb='co_so', capex_he=1.0, cho_vay=0.0, thu_hoi=1.0, hgi=1.0):
    g = HAG_TIEN_GD
    lnst = {'Q4/26': hag_q4(kb)['lnst'], '2027': hag_27(kb)['lnst']}
    lnst['2028'] = lnst['2027'] * (1 + g['lnst_2028_tang'])
    out, dau = [], g['tien_dau']
    for k in KY:
        th = g['thu_hoi_cho_vay'][k] * thu_hoi
        ipo = g['hgi_ipo'][k] * hgi
        tao = lnst[k] + g['khau_hao'][k] + g['von_luu_dong'][k]
        capex = g['capex'][k] * capex_he
        cv = g['cho_vay_rong'][k] + (cho_vay if k != 'Q4/26' else cho_vay / 4)
        chi = capex + cv + g['tra_goc_dai_han'][k]
        truoc_vay = dau + tao + th + ipo - chi
        vay = max(0.0, g['tien_toi_thieu'] - truoc_vay)
        cuoi = truoc_vay + vay
        out.append(dict(ky=k, dau=dau, lnst=lnst[k], kh=g['khau_hao'][k], vld=g['von_luu_dong'][k], tao=tao, thu_hoi=th, ipo=ipo,
                        capex=capex, cho_vay=cv, tra_goc=g['tra_goc_dai_han'][k], chi=chi, truoc_vay=truoc_vay, vay=vay, cuoi=cuoi))
        dau = cuoi
    return out


def kdh_lich_no():
    """Phân bổ trả gốc đều theo thời gian giữa ngày bắt đầu và kết thúc (giả định — thuyết minh chỉ ghi khoảng thời gian)."""
    import datetime as dt
    nam = {}
    for nh, kh, du, bd, kt, md in KDH_VAY:
        a = dt.date.fromisoformat(bd); b = dt.date.fromisoformat(kt)
        if a == b:
            nam[a.year] = nam.get(a.year, 0) + du
            continue
        tong = (b - a).days
        for y in range(a.year, b.year + 1):
            s_ = max(a, dt.date(y, 1, 1)); e_ = min(b, dt.date(y, 12, 31))
            if e_ >= s_:
                nam[y] = nam.get(y, 0) + du * ((e_ - s_).days + 1) / (tong + 1)
    return dict(sorted(nam.items()))


def hag_nguoc(gia=None):
    """Dinh gia nguoc: o gia hien tai can lai 2027 bao nhieu, tuong ung nang suat sau rieng Lao bao nhieu."""
    gia = gia or HAG['gia']
    co_so = hag_27('co_so')
    g = co_so['g']
    moi_tan = g['srl_ha'] * g['srl_gia'] / 1000 * g['sr_bien'] / 100 * (1 - g['thue'] / 100) * (1 - g['ts'] / 100)
    out = []
    for pe in (8, 10, 12):
        can = gia / pe * HAG['so_cp'] / 1000
        ns = g['srl_ns'] + (can - co_so['me']) / moi_tan
        out.append((pe, can, ns))
    return out


if __name__ == '__main__':
    for kb in KB:
        a = hag_q4(kb); b = hag_27(kb)
        print('HAG', kb, 'Q4 dt %.0f lng %.0f me %.0f | 2027 dt %.0f lng %.0f me %.0f' % (a['dt'], a['lng'], a['me'], b['dt'], b['lng'], b['me']))
    d = hag_dinh_gia()
    print('HAG eps26 %.0f eps27 %.0f bv26 %.0f | PE %.0f PB %.0f SOTP %.0f -> %.0f' % (d['eps26'], d['eps27'], d['bv26'], d['gia_pe'], d['gia_pb'], d['gia_sotp'], d['gia_hop']))
    for t in d['sotp']: print('  ', t[0], round(t[1]), t[2], round(t[3]))
    print('  EV', round(d['tong_ev']), 'no rong', round(d['no_rong']), 'ts', round(d['ts']))
    for kb in KB:
        a = kdh_q4(kb); b = kdh_27(kb)
        print('KDH', kb, 'Q4 me %.0f (ld %.0f, tu lam %.0f) | 2027 me %.0f (thap %.0f cao %.0f kcn dt %.0f tu lam %.0f)' % (a['me'], a['lien_doanh'], a['tu_lam'], b['me'], b['ld_thap'], b['ld_cao'], b['kcn_dt'], b['tu_lam']))
    k = kdh_dinh_gia()
    for row in k['r']['rows']: print('  ', row[0][:50], round(row[1]))
    print('KDH tong', round(k['r']['tong']), 'rnav', round(k['r']['rnav']), 'cp', round(k['r']['cp']), 'ck hien %.0f%%' % (k['ck_hien'] * 100))
    print('KDH bv %.0f gia rnav %.0f gia pb %.0f eps27 %.0f -> %.0f' % (k['bv'], k['gia_rnav'], k['gia_pb'], k['eps27'], k['gia_hop']))
