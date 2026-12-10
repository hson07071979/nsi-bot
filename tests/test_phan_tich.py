# -*- coding: utf-8 -*-
"""Trang Phan tich 150 ma (10/12/2026): nguong nhan + bao cao hop le + ro 150 (neu co du lieu).
Run: python tests/test_phan_tich.py"""
import os, sys, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import phan_tich as PT


def main():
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
        print('ro', i['so_ma'], 'ma thang', i['thang_chot'], 'DAT')
    print('test_phan_tich: DAT')


if __name__ == '__main__':
    main()
