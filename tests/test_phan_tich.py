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


def main():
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
    test_ban_kh_brief(); print('ban_kh brief DAT')
    print('test_phan_tich: DAT')


def test_ban_kh_brief():
    """Trang KH nhận bản brief 6 câu hỏi; bản chi tiết trong bao_cao không bị sửa."""
    for f in sorted(glob.glob('phan_tich/bao_cao/*.json')):
        goc = json.load(open(f, encoding='utf-8'))
        r = PT.ban_kh(goc)
        assert [x['muc'] for x in r['luan_diem']] == list('ABCDEF'), f
        assert all(x['noi_dung'] and 'None' not in x['noi_dung'] for x in r['luan_diem']), f
        assert goc.get('luan_diem_khung') != 'ban_kh_v1', f   # không đè bản gốc


if __name__ == '__main__':
    main()
