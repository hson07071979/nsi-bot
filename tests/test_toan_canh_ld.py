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


class TestTuViet(unittest.TestCase):
    """Như watchlist: mỗi lượt cập nhật tự viết nếu chưa có nhận định đúng ngày; đã có thì không gọi API."""
    def setUp(self):
        self.x = json.load(open(MAU, encoding='utf-8'))
        self.d = tempfile.mkdtemp()
        self.f = os.path.join(self.d, 'ld.json')
        self.goi = []
        os.environ['ANTHROPIC_API_KEY'] = 'gia'

    def tearDown(self):
        os.environ.pop('ANTHROPIC_API_KEY', None)

    def viet(self, R, html, cu):
        self.goi.append(R['ngay'])
        y = dict(self.x, ngay_so_lieu=R['ngay'])
        return y

    def test_khong_khoa_thi_khong_goi(self):
        os.environ.pop('ANTHROPIC_API_KEY')
        self.assertFalse(L.tu_viet({'ngay': '2026-12-11'}, self.f, self.viet))
        self.assertEqual(self.goi, [])

    def test_lech_ngay_thi_viet_moi_roi_gan(self):
        json.dump(self.x, open(self.f, 'w', encoding='utf-8'))          # nhận định cũ 10/12
        R = {'ngay': '2026-12-11'}
        self.assertTrue(L.tu_viet(R, self.f, self.viet))
        self.assertEqual(self.goi, ['2026-12-11'])
        L.gan(R, self.f)
        self.assertEqual(R['luan_diem']['ngay_so_lieu'], '2026-12-11')

    def test_da_co_dung_ngay_thi_khong_goi_lai(self):
        json.dump(self.x, open(self.f, 'w', encoding='utf-8'))
        self.assertFalse(L.tu_viet({'ngay': '2026-12-10'}, self.f, self.viet))
        self.assertEqual(self.goi, [])

    def test_api_loi_khong_lam_do_trang(self):
        def hong(*a):
            raise RuntimeError('mạng')
        self.assertFalse(L.tu_viet({'ngay': '2026-12-11'}, self.f, hong))
        self.assertFalse(os.path.exists(self.f))


class _Khoi:
    def __init__(self, text): self.type, self.text = 'text', text


class _Resp:
    def __init__(self, text):
        self.content, self.stop_reason, self.stop_details, self.model = [_Khoi(text)], 'end_turn', None, 'claude-x'
        self.usage = type('U', (), dict(input_tokens=1, output_tokens=1))()


class _Client:
    def __init__(self, tra): self.tra, self.hoi = list(tra), []
    @property
    def beta(self): return self
    @property
    def messages(self): return self
    def create(self, **k):
        self.hoi.append(k)
        return _Resp(self.tra.pop(0))


class TestVietAPI(unittest.TestCase):
    def setUp(self):
        import toan_canh_viet
        self.V = toan_canh_viet
        self.x = json.load(open(MAU, encoding='utf-8'))

    def test_dat_ngay_lan_dau(self):
        c = _Client(['```json\n' + json.dumps(self.x, ensure_ascii=False) + '\n```'])
        y = self.V.viet({'ngay': '2026-12-11'}, None, None, client=c)
        self.assertEqual(y['ngay_so_lieu'], '2026-12-11')      # hệ thống tự điền ngày, không tin lời model
        self.assertEqual(len(c.hoi), 1)
        self.assertIn('KHUNG', c.hoi[0]['system'][0]['text'])

    def test_sai_khung_thi_sua_1_lan_roi_bo(self):
        xau = dict(self.x, ket_luan='Nên mua ngay.')
        c = _Client([json.dumps(xau, ensure_ascii=False)] * 2)
        self.assertIsNone(self.V.viet({'ngay': '2026-12-11'}, None, None, client=c))
        self.assertEqual(len(c.hoi), 2)


if __name__ == '__main__':
    unittest.main()
