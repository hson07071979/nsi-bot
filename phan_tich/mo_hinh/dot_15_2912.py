# -*- coding: utf-8 -*-
"""Đợt 15 (29/12/2026): VPX, VCK, VAB — ba mã mới vào rổ 150. python phan_tich/mo_hinh/dot_15_2912.py
VPX, VCK mới niêm yết, chưa có trong kho BCTC: số lấy từ báo chí trích BCTC Q3/2026 (nguồn ghi trong bài). VAB: BCTC (Vietcap IQ).
Định giá P/B × sổ sách cuối 2027 (giữ lại 80% lợi nhuận năm 2027 với công ty chứng khoán, 100% với VAB)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(HERE)
f0 = lambda v: f'{round(v):,}'.replace(',', '.')
f1 = lambda v, n=1: f'{v:.{n}f}'.replace('.', ',')
pc = lambda x: ('+' if x >= 0 else '−') + f'{abs(x) * 100:.0f}%'
KS = ('xau', 'co_so', 'tot')
MO = dict(
    VPX=dict(gia=12400, cp=2718.75, vc=36300, ln26=dict(lntt=4616, ln=3693), q4=880, lntt=(3300, 5200, 6700), pb=(.8, 1.15, 1.4), tl=.8, giu=.8),
    VCK=dict(gia=25000, cp=2434.9, vc=32074, ln26=dict(lntt=5144, ln=4113), q4=880, lntt=(3900, 5550, 7000), pb=(1.1, 1.4, 1.75), tl=.8, giu=.8),
    VAB=dict(gia=9000, cp=902.1, vc=11110, ln26=dict(lntt=1571, ln=1260), q4=304, lntt=(700, 1300, 1870), pb=(.4, .4, .65), tl=.804, giu=1.))
for m in MO.values():
    vc26 = m['vc'] + m['q4']; m['bv26'] = vc26 / m['cp'] * 1000; m['kb'] = {}
    for k, t, p in zip(KS, m['lntt'], m['pb']):
        ln = t * m['tl']; vc27 = vc26 + ln * m['giu']; bv = vc27 / m['cp'] * 1000
        m['kb'][k] = dict(lntt=t, ln=round(ln), bv=round(bv), pb=p, gia=int(round(round(bv) * p / 100) * 100), roe=ln / ((vc26 + vc27) / 2))
    m['pbn'] = m['gia'] / (m['vc'] / m['cp'] * 1000)


def ghi(ma, ten, nganh, pt, tom, tieu, L25, sn, nguon, kdg, KH, laNH=False):
    m = MO[ma]; X, C, T = (m['kb'][k] for k in KS)
    dg = dict(phuong_phap=pt, **{k: dict(gia=m['kb'][k]['gia'], eps=m['kb'][k]['bv'], pe=m['kb'][k]['pb']) for k in KS})
    if kdg: dg['khong_dinh_gia'] = kdg
    r = dict(ma=ma, ten=ten, nganh=nganh, san='HOSE', cap_nhat='2026-12-29', ky_so_lieu='BCTC Q3/2026', lam_lai='Sau BCTC Q4/2026 (khoảng cuối 1/2027)', nguoi_viet='Claude (Opus 5.6)', ban='chinh_thuc',
             gia_tham_chieu=float(m['gia']), ngay_gia='2026-12-28', tieu_de=tieu, tom_tat=tom,
             thong_tin=dict(cp_luu_hanh_trieu=m['cp'], lnst_ttm_ty=None, von_csh_ty=m['vc']), dinh_gia=dg,
             du_phong=dict(cot=['2025A', '2026E', '2027E'], dong=[dict(ten='LNTT (tỷ)', gt=[L25, m['ln26']['lntt'], C['lntt']]), dict(ten='LNST công ty mẹ (tỷ)', gt=[None, m['ln26']['ln'], C['ln']], dam=True),
                           dict(ten='Sổ sách/cp cuối kỳ (đ)', gt=[None, round(m['bv26']), C['bv']]), dict(ten='P/B tại giá hiện tại', gt=[None, None, None], dv='x', may_tinh=True, goc='Sổ sách')],
                           ghi=f"2026E = 9 tháng đã công bố + quý 4 ước tính. Tính theo {f1(m['cp'])} triệu cổ phiếu."),
             trang2=dict(gia_dinh=KH.pop('gia_dinh'), nguon=nguon), so_nganh=sn)
    mu = KH['muc']; r['luan_diem'] = [{k: mu[c][k] for k in ('so', 'nhan', 'tieu_de', 'noi_dung', 'nguon')} for c in ('A', 'D', 'E')]
    b = KH['bear']; r['catalyst'] = [dict(thoi_diem=z['khi'], loai='hai_chieu', tieu_de=z['su_kien'], noi_dung=z['dieu_kien'], tac_dong='—', tac_dong_ghi=z['tac_dong'], theo_doi=z['neu_tre']) for z in KH['moc']] + [
        dict(thoi_diem='Liên tục', loai='rui_ro', tieu_de=mu['E']['tieu_de'], noi_dung=b['gia_dinh'], tac_dong=b['tac_dong'], tac_dong_ghi='', theo_doi=b['xac_nhan'], muc=2)]
    r['lop_nsi'] = dict(khau5=dict(ky_vong_ngam=f"P/B {f1(m['pbn'], 2)} lần; cơ sở {pc(C['gia'] / m['gia'] - 1)}.", nguoi_ban='—', tin_xau_ke_tiep='KQKD Q4/2026 (cuối 1/2027).', phep_thu=b['xac_nhan'], ket_luan=b['tac_dong']),
                        bon_dk=[dict(dk=a, kq=c, gt=t) for a, c, t in KH['bon_dk']], sai_khi=KH['sai_khi'])
    json.dump(r, open(f'{G}/bao_cao/{ma}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    dong = [dict(ten='LNST công ty mẹ 2027 (tỷ)', gt=[f0(z['ln']) for z in (X, C, T)]), dict(ten='ROE 2027 (%)', gt=[f1(z['roe'] * 100) + '%' for z in (X, C, T)]),
            dict(ten='Sổ sách/cp cuối 2027 (đ)', gt=[f0(z['bv']) for z in (X, C, T)]), dict(ten='P/B', gt=[f1(z['pb'], 2) for z in (X, C, T)]), dict(ten='Giá trị mỗi cổ phiếu (đ)', gt=[f0(z['gia']) for z in (X, C, T)], dam=True)]
    v = round(C['bv'] * m['pbn'] / 100) * 100; q = lambda t, g, h: dict(tinh_huong=t, gia_tri=f0(g), so_gia=pc(g / m['gia'] - 1), ghi=h)
    K = dict(ma=ma, cap_nhat='2026-12-29', ky_so_lieu='BCTC Q3/2026', nguoi_viet='Claude (Opus 5.6)', tieu_de=tieu, mot_cau=KH['mot_cau'], muc=KH['muc'],
             ct=dict(doi_chieu=KH['doi_chieu'], kinh_doanh=KH['kinh_doanh'], moc=KH['moc'], kich_ban=dict(cot=['Xấu', 'Cơ sở', 'Tốt'], dong=dong, ghi=KH['ghi_kb']),
                     stress=[q(f"Thị trường giữ P/B {f1(m['pbn'], 2)} như ngày phát hành, trên số cơ sở 2027", v, 'Cho thấy phần tăng đến từ lợi nhuận hay từ việc thị trường định giá lại.'),
                             q(f"Kịch bản xấu: P/B {f1(X['pb'], 2)}", X['gia'], ''), q(f"Kịch bản tốt: P/B {f1(T['pb'], 2)}", T['gia'], 'Cần các giả định thuận lợi cùng xảy ra.')],
                     do_nhay=[f"P/B ±0,1 lần ↔ ±{f1(C['bv'] / 1e4)} nghìn/cp", f"LNTT 2027 ±10% ↔ ±{f1(C['lntt'] * .1 * m['tl'] * m['giu'] / m['cp'] * C['pb'], 2)} nghìn/cp"],
                     ctck=KH['ctck'], bear=KH['bear'], sai_khi=KH['sai_khi'], xem_lai='Sau BCTC quý 4/2026 (cuối 1/2027), chậm nhất 15/2/2027.', nguon=nguon),
             truot=dict(loai='pb', cp=m['cp'], bv=C['bv'], he=[.3, 2.2, C['pb']], buoc_he=.05, ln=[0, round(C['ln'] * 2), C['ln']], buoc_ln=100))
    json.dump(K, open(f'{G}/kh/{ma}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    for a, m in MO.items(): print(a, 'P/B nay', round(m['pbn'], 2), {k: (z['ln'], z['bv'], round(z['roe'], 3), z['gia'], pc(z['gia'] / m['gia'] - 1)) for k, z in m['kb'].items()})
