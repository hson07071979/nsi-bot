# -*- coding: utf-8 -*-
"""Bản nháp Toàn cảnh (21/12/2026): số do code lấy, Gemini không được bịa số, hỏng Gemini vẫn ra nháp."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import toan_canh_nhap as N

GOI = dict(ngay='2026-12-18',
           den_20_phien=[dict(date='2026-12-17', light='DO', vni=1648.63, vma50=1704.1, g1=4315.5, g1ma=4595.1, dd=6, br50=0.256),
                         dict(date='2026-12-18', light='DO', vni=1643.33, vma50=1702.2, g1=4300.5, g1ma=4592.2, dd=7, br50=0.231)],
           toan_canh=dict(ngay='2026-12-18', khoi_ngoai=dict(rong20=-12099.6, rong60=-38388.9, chuoi=[['2026-12-18', 118.3]])))


class T(unittest.TestCase):
    def test_so_kieu_viet(self):
        self.assertEqual(N.so(-12099.6), '−12.100')
        self.assertEqual(N.gon(26045.0), '26.045')
        self.assertEqual(N.gon(5.5), '5,5')

    def test_bo_y_co_so_la_va_ho_hao(self):
        out = dict(dieu_chinh=['Khối ngoại bán ròng 12.100 tỷ', 'VN-Index sẽ về 1.500'],
                   muc=dict(khoi_ngoai=dict(y_chinh=['Bán ròng 12.100 tỷ là lực cản', 'Nên mua ngay']), nhiet_do='sai kiểu'))
        x = N.dung(GOI, None, lambda p: (out, dict(model='m')))
        self.assertEqual(x['y']['dieu_chinh'], ['Khối ngoại bán ròng 12.100 tỷ'])
        self.assertEqual(x['y']['muc']['khoi_ngoai']['y_chinh'], ['Bán ròng 12.100 tỷ là lực cản'])
        self.assertEqual(len(x['bo']), 2)
        self.assertTrue(N.xong(x, '2026-12-18') and not N.xong(x, '2026-12-21'))

    def test_gemini_hong_van_co_so(self):
        for h in (None, lambda p: (None, dict(loi={'m': 'HTTP 429'}))):
            x = N.dung(GOI, None, h)
            self.assertFalse(N.xong(x, '2026-12-18'))
            self.assertIn('12.100 tỷ', N.md(x))


if __name__ == '__main__':
    unittest.main()
