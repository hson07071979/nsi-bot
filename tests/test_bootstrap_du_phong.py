# -*- coding: utf-8 -*-
"""Vietcap hỏng (400) → bản dựng tối dùng danh sách mã lượt trước thay vì dừng (21/12/2026)."""
import os
import sys
import tempfile
import unittest
from unittest import mock

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bootstrap as B


class T(unittest.TestCase):
    def setUp(self):
        self.cwd, self.d = os.getcwd(), tempfile.TemporaryDirectory()
        os.chdir(self.d.name)
        os.makedirs('data')

    def tearDown(self):
        os.chdir(self.cwd)
        self.d.cleanup()

    def goi(self):
        with mock.patch('requests.get', side_effect=OSError('400')), mock.patch('time.sleep'):
            return B.listing_vci()

    def test_hong_thi_dung_ban_truoc(self):
        n = 350
        pd.DataFrame(dict(symbol=['NA'] + [f'M{i:03d}' for i in range(n - 1)], exchange='HSX', type='STOCK')).to_csv('data/by_exchange.csv', index=False)
        B.cat_ban_cu()
        ex = self.goi()
        self.assertEqual((len(ex), ex.symbol[0]), (n, 'NA'))
        B.step_universe(ex)

    def test_khong_co_hoac_ban_truoc_hong_thi_dung(self):
        self.assertRaises(SystemExit, self.goi)
        pd.DataFrame(dict(symbol=['A'], exchange='HSX', type='STOCK')).to_csv('data/by_exchange.csv', index=False)
        B.cat_ban_cu()
        self.assertRaises(SystemExit, self.goi)


if __name__ == '__main__':
    unittest.main()
