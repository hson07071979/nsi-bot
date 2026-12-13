# -*- coding: utf-8 -*-
"""Nhận định Toàn cảnh (toan_canh_ld.py, 13/12/2026): chỉ gắn khi đúng ngày + đúng khung + không hô hào mua bán."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import toan_canh_ld as L

MAU = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'du_lieu', 'toan_canh_luan_diem_mau.json')


class TestNhanDinh(unittest.TestCase):
    def setUp(self):
        self.x = json.load(open(MAU, encoding='utf-8'))

    def test_mau_dat(self):
        self.assertEqual(L.kiem(self.x, '2026-12-10'), [])

    def test_lech_ngay_thi_khong_gan(self):
        R = {'ngay': '2026-12-11'}
        L.gan(R, MAU)
        self.assertIsNone(R['luan_diem'])
        self.assertIn('2026-12-11', R['luan_diem_bo_qua'])

    def test_dung_ngay_thi_gan(self):
        R = {'ngay': '2026-12-10'}
        L.gan(R, MAU)
        self.assertEqual(set(R['luan_diem']['muc']), set(L.MUC))

    def test_ho_hao_mua_ban_bi_chan(self):
        self.x['ket_luan'] = 'Nên mua ngay nhóm ngân hàng.'
        self.assertTrue(any('hô hào' in e for e in L.kiem(self.x, '2026-12-10')))

    def test_ho_hao_bien_the_bi_chan(self):
        for c in ('Hãy mua nhóm thép.', 'Nhà đầu tư nên gom cổ phiếu.', 'Nên chốt lời bớt.', 'Giải ngân ngay khi đèn xanh.', 'Cơ hội vàng cho bank.'):
            self.x['ket_luan'] = c
            self.assertTrue(any('hô hào' in e for e in L.kiem(self.x, '2026-12-10')), c)

    def test_mau_khong_bi_chan_nham(self):
        self.x['ket_luan'] = 'Hệ thống NSI giữ tiền mặt là chính khi đèn đỏ; nếu đèn chuyển xanh thì hệ thống mới giải ngân dần.'
        self.assertEqual(L.kiem(self.x, '2026-12-10'), [])

    def test_thieu_muc_hoac_qua_dai(self):
        del self.x['muc']['nganh']
        self.x['tieu_de'] = 'x' * 300
        loi = L.kiem(self.x, '2026-12-10')
        self.assertTrue(any('muc.nganh' in e for e in loi) and any('tieu_de' in e for e in loi))

    def test_file_hong_khong_lam_do_trang(self):
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
            f.write('{hong')
        R = {'ngay': '2026-12-10'}
        L.gan(R, f.name)
        self.assertIsNone(R['luan_diem'])
        R2 = {'ngay': '2026-12-10'}
        L.gan(R2, '/khong/co/file.json')
        self.assertIsNone(R2['luan_diem'])


if __name__ == '__main__':
    unittest.main()
