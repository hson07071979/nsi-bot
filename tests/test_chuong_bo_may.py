# -*- coding: utf-8 -*-
"""Bộ máy không ghi lệnh dò mà chuông không thể đã báo (30/12/2026, ca VBB)."""
import os, sys, unittest
from unittest import mock
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, G); os.chdir(G)
import engine2 as E
from produce2 import PROD
D = dict(cal=['2026-12-29', '2026-12-30'])
P = {'VBB': {'2026-12-29': [1409], '2026-12-30': [1409]}, 'AAA': {'2026-12-30': [1409]}}
def loc(i, rows, C=PROD):
    with mock.patch.object(E, 'phut_chot', return_value=P): return [r['sym'] for r in E.loc_khong_bao(i, D, rows, C)]
class T(unittest.TestCase):
    def test_vbb(self): self.assertEqual(loc(1, [dict(sym='VBB')]), [])
    def test_chuong_da_bao(self): self.assertEqual(loc(1, [dict(sym='AAA', chot=1409), dict(sym='VBB', dp=True)]), ['AAA', 'VBB'])
    def test_thieu_nen_phut_giu(self): self.assertEqual(loc(1, [dict(sym='ZZZ')]), ['ZZZ'])
    def test_lich_su_khong_doi(self): self.assertEqual(loc(0, [dict(sym='VBB')]), ['VBB'])
    def test_tat(self): self.assertEqual(loc(1, [dict(sym='VBB')], {}), ['VBB'])
class So(unittest.TestCase):
    def test_moi_kieu_lenh_deu_vao_so(self):
        import re, produce2 as P
        s = open('engine2.py', encoding='utf-8').read()
        kieu = set(re.findall(r"else '?(close)|'(chot)' if|'(du_phong)' if|'(ngay)' if|mode='(v)'", s)); kieu = {x for k in kieu for x in k if x} | {'close'}
        self.assertEqual(kieu, {'close', 'chot', 'du_phong', 'v', 'ngay'}); self.assertTrue(kieu <= set(P.MODE_VAO_SO))
        self.assertEqual(open('produce2.py', encoding='utf-8').read().count('in MODE_VAO_SO]'), 2)
class ChotBiChan(unittest.TestCase):
    def test_van_xet_lenh_chuong_da_bao_khi_co_ma_chot(self):
        s = open('engine2.py', encoding='utf-8').read(); a = s.index('_rc=chot_rows('); b = s.index("elif C.get('dp_vao'):", a)
        self.assertIn('dp_rows_ghi(', s[a:b]); self.assertIn('else (_rc+_dpr+_rest)', s[a:b])   # mã chốt trước, rồi mã chuông đã báo
if __name__ == '__main__': unittest.main()
