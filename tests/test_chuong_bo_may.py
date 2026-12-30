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
if __name__ == '__main__': unittest.main()
