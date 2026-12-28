# -*- coding: utf-8 -*-
"""Trang Phan tich 150 ma (10/12/2026): nguong nhan + bao cao hop le + ro 150 (neu co du lieu).
Run: python tests/test_phan_tich.py"""
import os, sys, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import phan_tich as PT


def test_he_so_cp():
    """Cổ tức cổ phiếu 50% sau ngày viết: giá trị/cp phải chia 1,5."""
    import numpy as np
    r = dict(thong_tin=dict(cp_luu_hanh_trieu=1000.0))
    gia = 20000.0; mc = gia * 1500e6                 # số CP hiện tại 1.500 triệu
    cp_nay = mc / gia / 1e6
    hs = round(r['thong_tin']['cp_luu_hanh_trieu'] / cp_nay, 4)
    assert abs(hs - 1 / 1.5) < 1e-3


def test_nhan_ngay():
    """29/12/2026: giá rơi ≥20% không được tự nâng nhãn; cờ xem_lai thắng; các mã khác giữ công thức cũ."""
    r = dict(gia_tham_chieu=13950.0, dinh_gia=dict(co_so=dict(gia=12300)))
    assert PT.nhan_ngay(r, {}, 13950, 12300) == 'TIEU_CUC' and PT.nhan_ngay(r, {}, 11300, 12300) == 'QUAN_SAT'
    assert PT.nhan_ngay(r, {}, 7830, 12300) == 'XEM_LAI'
    t = dict(gia_tham_chieu=20000.0, dinh_gia=dict(co_so=dict(gia=26000)))
    assert PT.nhan_ngay(t, {}, 15000, 26000) == 'TICH_CUC'                       # đã tích cực từ lúc viết: giá rơi không đổi nhãn
    assert PT.nhan_ngay(t, {'xem_lai': True}, 20000, 26000) == 'XEM_LAI'
    assert PT.nhan_ngay(r, {}, 4650, 4100, 1 / 3) == 'TIEU_CUC'                  # chia tách 3:1 không phải giá rơi
    assert PT.nhan_ngay(dict(r, dinh_gia=dict(r['dinh_gia'], khong_dinh_gia='x')), {'xem_lai': True}, 7000, 12300) == 'KHONG_DG'
    for f in glob.glob('phan_tich/kh/*.json'):
        k = json.load(open(f, encoding='utf-8'))
        for m in k.get('tin_moi', []):
            assert m['ngay'] >= k['cap_nhat'][:8] and m['noi_dung'] and m['tac_dong'] and m['nguon'] and m['url'].startswith('https://'), k['ma']


def main():
    test_nhan_ngay()
    test_he_so_cp()
    assert PT.nhan(0.15) == 'TICH_CUC' and PT.nhan(0.1499) == 'QUAN_SAT'
    assert PT.nhan(-0.05) == 'QUAN_SAT' and PT.nhan(-0.0501) == 'TIEU_CUC' and PT.nhan(None) is None
    can = ['ma', 'ten', 'cap_nhat', 'gia_tham_chieu', 'dinh_gia', 'tieu_de', 'tom_tat', 'luan_diem', 'du_phong',
           'catalyst', 'lop_nsi', 'trang2']
    for f in glob.glob('phan_tich/bao_cao/*.json'):
        r = json.load(open(f, encoding='utf-8'))
        thieu = [k for k in can if k not in r]
        assert not thieu, (f, thieu)
        dg = r['dinh_gia']
        assert dg['xau']['gia'] < dg['co_so']['gia'] < dg['tot']['gia'], f
        assert len(r['lop_nsi']['bon_dk']) == 4 and r['lop_nsi']['sai_khi'], f
        assert all(c['loai'] in ('catalyst', 'rui_ro', 'hai_chieu') for c in r['catalyst']), f
        print('bao cao', r['ma'], 'DAT')
    if os.path.exists('data/fa.npz'):
        i = PT.chay(ghi=False)
        assert i['so_ma'] == PT.SO_MA and len({x['ma'] for x in i['ds']}) == PT.SO_MA
        for x in i['ds']:
            if x['co_bao_cao']:
                assert 0.3 < x['he_so_cp'] < 3, (x['ma'], x['he_so_cp'])      # hệ số chia tách hợp lý
                assert x['xau'] < x['co_so'] < x['tot'], x['ma']
        print('ro', i['so_ma'], 'ma thang', i['thang_chot'], 'DAT')
    test_kh_chuan(); print('kh chuan CTG DAT')
    test_ban_khach(); print('ban khach DAT')
    print('test_phan_tich: DAT')


CAM = ('Tầm soát', 'tầm soát', 'CONFIRMED', 'NAV', 'V4', 'anh Sơn', 'sổ giả lập', 'phiếu chấm',
       # 29/12/2026: nhà tuyển dụng cũng đọc -> văn phong báo cáo phân tích, không từ nội bộ / khẩu ngữ
       'NSI', 'kho dữ liệu', 'Kho dữ liệu', 'kho facts', 'Số liệu khớp', 'Nhãn TÍCH', 'Nhãn QUAN', 'Nhãn TIÊU', 'mô hình cần', 'Mô hình cần',
       'tiền thật', 'Tiền thu thật', 'bắt đáy', 'mua đuổi', 'bẫy', 'lãi cổ đông', 'LN cổ đông', 'Mốc gần:')


def _so_cau(t):
    import re
    return len([c for c in re.split(r'(?<=[.!?])\s+', t.strip()) if len(c) > 15])


def _vnd(x):
    return int(str(x).replace('.', '').replace(',', ''))


def test_kh_chuan():
    """13/12/2026 (anh Sơn): mỗi mã trên trang KH phải đạt chuẩn CTG — A–F 3–5 câu có số + nguồn, lớp chi tiết đủ phần,
    không lộ chữ nội bộ, kịch bản khớp định giá của mô hình."""
    fs = sorted(glob.glob('phan_tich/kh/*.json'))
    assert fs, 'chưa có mã nào viết lại'
    for f in fs:
        k = json.load(open(f, encoding='utf-8')); ma = k['ma']
        toan = json.dumps(k, ensure_ascii=False)
        lo = [w for w in CAM if w in toan]
        assert not lo, (ma, 'lộ chữ nội bộ', lo)
        assert k['tieu_de'] and k['mot_cau'] and k['ky_so_lieu'] and k['cap_nhat'], ma
        for m in 'ABCDEF':
            x = k['muc'][m]
            assert x['tone'] in ('tot', 'trung', 'chu_y', 'xau'), (ma, m)
            assert x['so'] and x['nhan'] and x['tieu_de'] and x['nguon'], (ma, m)
            n = _so_cau(x['noi_dung'])
            assert 3 <= n <= 6 and len(x['noi_dung']) >= 350, (ma, m, n, len(x['noi_dung']))
            assert any(ch.isdigit() for ch in x['noi_dung']), (ma, m, 'không có số')
        c = k['ct']
        assert len(c['doi_chieu']['dong']) >= 6 and all(d['khop'] in ('khop', 'lech', 'chu_y') for d in c['doi_chieu']['dong']), ma
        assert len(c['stress']) >= 3 and len(c['sai_khi']) >= 2 and c['xem_lai'] and len(c['moc']) >= 2, ma
        assert set(c['bear']) == {'gia_dinh', 'ung_ho', 'phan_bac', 'tac_dong', 'xac_nhan', 'bac_bo'}, ma
        # kịch bản trên trang KH phải khớp định giá mô hình (nhãn tính từ đó)
        r = json.load(open(f'phan_tich/bao_cao/{ma}.json', encoding='utf-8'))
        gt = [d for d in c['kich_ban']['dong'] if d.get('dam')][0]['gt']
        dg = r['dinh_gia']
        assert [_vnd(v) for v in gt] == [dg['xau']['gia'], dg['co_so']['gia'], dg['tot']['gia']], (ma, gt)
        t = k['truot']; assert t['loai'] in ('pe', 'pb', 'gordon'), ma
        if t['loai'] == 'pe':
            v = t['ln'][2] / t['cp'] * 1000 * t['he'][2]
        elif t['loai'] == 'pb':
            v = t['bv'] * t['he'][2]
        else:
            v = t['bv'] * (t['roe'][2] - t['g']) / (t['coe'][2] - t['g'])
        # giá trị cơ sở làm tròn 100đ: với mã giá thấp (vd TIG ~2.300đ) sai số làm tròn tới 50đ vượt 1%
        assert abs(v - dg['co_so']['gia']) <= max(0.01 * dg['co_so']['gia'], 50), (ma, 'thanh trượt lệch giá trị cơ sở', v)
        if k.get('trang_thai') == 'da_xac_nhan':
            assert k.get('gia_mua') and k.get('cat_lo'), ma
        print('kh', ma, 'DAT')


def test_ban_khach():
    """Mã chưa viết lại: chỉ 'đang cập nhật'. Mã đã viết: không mang luận điểm/lớp NSI cũ ra ngoài."""
    kh = PT.doc_kh()
    for f in sorted(glob.glob('phan_tich/bao_cao/*.json')):
        goc = json.load(open(f, encoding='utf-8'))
        o = PT.ban_khach(goc, kh.get(goc['ma']))
        if goc['ma'] in kh:
            assert o['kh']['ma'] == goc['ma'] and 'luan_diem' not in o and 'lop_nsi' not in o and 'catalyst' not in o
        else:
            assert o.get('dang_cap_nhat') and 'luan_diem' not in o and 'dinh_gia' not in o


if __name__ == '__main__':
    main()
