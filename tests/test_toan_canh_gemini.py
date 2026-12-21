# -*- coding: utf-8 -*-
"""Nhận định Toàn cảnh do Gemini viết (21/12/2026): không bịa số, không sai chiều, 503 thì chờ, bản anh Sơn không bị đè."""
import copy
import json
import os
import sys
import tempfile
import unittest

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [GOC, os.path.join(GOC, 'vimo')]
import lai_suat as LS
import toan_canh_gemini as N

GOI = dict(ngay='2026-12-18',
           den_20_phien=[dict(date='2026-12-17', light='DO', vni=1648.63, vma50=1704.1, g1=4315.5, g1ma=4595.1, dd=6, br50=0.256),
                         dict(date='2026-12-18', light='DO', vni=1643.33, vma50=1702.2, g1=4300.5, g1ma=4592.2, dd=7, br50=0.231)],
           toan_canh=dict(ngay='2026-12-18', dinh_gia=dict(pe=10.46, pb=1.73, roe=.165, ep=.0956, ls_tiet_kiem=5.4, ls_tu_nhan=5.7, pe_trung_vi_nay=10.4, pe_trung_vi_ls=15.6),
                          vi_mo=dict(vn=[], quoc_te=[dict(k='vix', ten='VIX', gt=20.38, dv='điểm', xu='giam')]),
                          khoi_ngoai=dict(rong20=-12099.6, rong60=-38388.9, chuoi=[['2026-12-18', 118.3]])))
TOT = dict(tieu_de='Giá rẻ nhưng đèn vẫn Đỏ.', tom_tat=['Đèn Đỏ, 7 phiên bán tháo.', 'Khối ngoại bán ròng 12.100 tỷ.'],
           muc={k: dict(nhan_dinh='Chưa đổi so với phiên trước.', doi_khi='Đèn chuyển Vàng.') for k in N.L.MUC},
           ket_luan='Chừng nào đèn còn Đỏ thì hệ thống giữ tiền mặt.', sai_khi=['VN-Index vượt 1.750.'])


def ban(**d):
    x = copy.deepcopy(TOT)
    for k, v in d.items():
        x['muc'][k]['nhan_dinh'] = v
    return x


class T(unittest.TestCase):
    def chay(self, *tra):
        ds, nghi = list(tra), []
        r = N.viet(GOI, None, lambda p: (copy.deepcopy(ds.pop(0)) if ds else None, dict(model='m', loi={'m': 'HTTP 503'})), nghi.append)
        return r[0], r[1], nghi, len(ds)

    def test_so_kieu_viet(self):
        self.assertEqual([N.so(-12099.6), N.gon(26045.0), N.gon(5.5)], ['−12.100', '26.045', '5,5'])

    def test_hai_muc_lai_tiet_kiem(self):
        self.assertIn('5,4% ở ngân hàng quốc doanh, 5,7% ở tư nhân; cổ phiếu hơn gửi tiết kiệm 3,9 điểm', ' '.join(N.so_lieu(GOI)[0]['dinh_gia']))

    def test_dat_ngay(self):
        x, _, nghi, _ = self.chay(ban())
        self.assertTrue(x['tac_gia'] == 'gemini:m' and not nghi and not N.L.kiem(x, '2026-12-18'))

    def test_loi_thi_bat_sua_roi_cat_cau(self):
        xau = ban(vi_mo='VIX giảm 20,38 điểm. Chưa đổi so với phiên trước.', nhiet_do='Sẽ về 1.500 điểm. Đèn vẫn Đỏ.',
                  dinh_gia='P/E cả rổ 10,5 lần thấp hơn 15,6 lần. Giá đang rẻ.', khoi_ngoai='Thanh khoản cạn kiệt. Ngoại vẫn bán.')
        self.assertEqual(sum('muc.' in e for e in N.soat(dict(xau, ngay_so_lieu='2026-12-18'), N.so_lieu(GOI)[0], '2026-12-18')), 4)
        x, _, _, con = self.chay(xau, xau, xau)
        self.assertEqual(con, 0)
        self.assertEqual([x['muc'][k]['nhan_dinh'] for k in ('vi_mo', 'nhiet_do', 'dinh_gia', 'khoi_ngoai')],
                         ['Chưa đổi so với phiên trước.', 'Đèn vẫn Đỏ.', 'Giá đang rẻ.', 'Ngoại vẫn bán.'])

    def test_503_thi_nghi_roi_thu_lai(self):
        x, _, nghi, _ = self.chay(None, None, ban())
        self.assertTrue(x and nghi == [180, 180])
        x, _, nghi, _ = self.chay()
        self.assertTrue(x is None and nghi == [180, 180])

    def test_ban_anh_son_khong_bi_de(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump(GOI['toan_canh'], open(d + '/t.json', 'w'))
            x = dict(ban(), ngay_so_lieu='2026-12-18', tac_gia='nguyen-son')
            json.dump(x, open(d + '/luan_diem.json', 'w'))
            os.environ['LAM_LAI'] = 'co'
            try:
                self.assertEqual(N.main([d + '/t.json', d + '/k.html', d]), 0)
            finally:
                del os.environ['LAM_LAI']
            self.assertEqual(json.load(open(d + '/luan_diem.json'))['tac_gia'], 'nguyen-son')


class LaiSuat(unittest.TestCase):
    def test_doc_bang_va_chan_so_la(self):
        ds = ['Agribank', 'BIDV', 'Vietcombank', 'VietinBank', 'ACB', 'MBBank', 'Techcombank', 'VPBank', 'SHB', 'VIB', 'OCB', 'MSB']
        h = '<table><tr><th>Ngân hàng</th><th>6 tháng</th><th>12 tháng</th></tr>' + ''.join(f'<tr><td>{t}</td><td>3,00</td><td>{5.4 if i < 4 else 6.0}</td></tr>' for i, t in enumerate(ds)) + '</table>'
        r, ly = LS.tinh(LS.bang(h))
        self.assertEqual((r['quoc_doanh'], r['tu_nhan'], ly), (5.4, 6.0, None))
        self.assertIsNone(LS.tinh(LS.bang(h), dict(quoc_doanh=8.6, tu_nhan=6.0))[0])
        self.assertIsNone(LS.tinh(LS.bang('<p>không có bảng</p>'))[0])


if __name__ == '__main__':
    unittest.main()
