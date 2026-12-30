# -*- coding: utf-8 -*-
"""Tối tự chờ số lệnh mua/bán + không nhận phiên chưa đóng (30/12/2026). Không cần mạng."""
import datetime as dt, os, sys, unittest
from unittest import mock
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, G); os.chdir(G)
import cho_lenh as C, phien_xong as P

D = dt.datetime
def dg(n, co, tv=9e9): return [dict(TotalValue=tv, BuyCount=5 if i < co else 0, SellCount=5 if i < co else 0) for i in range(n)]


class Phien(unittest.TestCase):
    def test_sang_2912(self):      # đúng ca hỏng 08:30 ngày 29/12
        ng = ['2026-12-25', '2026-12-28T00:00:00', '2026-12-29T00:00:00']
        self.assertEqual(P.moi_nhat(ng, D(2026, 12, 29, 8, 30)), '2026-12-28')
        self.assertEqual(P.moi_nhat(ng, D(2026, 12, 29, 15, 14)), '2026-12-28')
        self.assertEqual(P.moi_nhat(ng, D(2026, 12, 29, 15, 15)), '2026-12-29')
        self.assertEqual(P.moi_nhat(ng, D(2026, 12, 30, 0, 20)), '2026-12-29')
        self.assertEqual(P.moi_nhat([], D(2026, 12, 30, 0, 20)), '')

    def test_fireant_cat_ngay(self):
        import fireant as F
        with mock.patch.object(F.phien_xong, 'gio_vn', return_value=D(2026, 12, 29, 8, 31)), \
             mock.patch.object(F.requests, 'get', return_value=mock.Mock(status_code=200, json=lambda: [])) as g:
            F.daily('FPT'); self.assertEqual(g.call_args[1]['params']['endDate'], '2026-12-28')

    def test_bo_dong_non_trong_cache(self):      # cache đã lỡ có phiên rỗng 29/12 -> lượt sau phải mất dòng đó
        import fireant as F
        def c(ds): return dict({'d': ds}, **{k: [1.0] * len(ds) for k in F.KEEP[1:]})
        m = F.noi(c(['2026-12-25', '2026-12-28', '2026-12-29']), c(['2026-12-25', '2026-12-28']))
        self.assertEqual(m['d'], ['2026-12-25', '2026-12-28'])


class DoPhu(unittest.TestCase):
    def test_trang_thai(self):
        self.assertEqual(C.phu_xet(dg(158, 0))[0], 'thieu')
        self.assertEqual(C.phu_xet(dg(100, 89))[0], 'thieu')
        self.assertEqual(C.phu_xet(dg(100, 90))[0], 'du')
        self.assertEqual(C.phu_xet([{}] * 180)[0], 'chua_phien')
        self.assertEqual(C.phu_xet([None] * 100 + dg(80, 80))[0], 'chet')
        self.assertEqual(C.phu_xet(dg(100, 95) + dg(80, 0, tv=1e9))[0], 'du')      # mã nhỏ không tính

    def test_san_sang(self):
        for rows, phu, kq in ((dg(158, 0), False, False), (dg(158, 0), True, True), (dg(158, 158), False, True), ([None] * 158, False, True), ([{}] * 158, False, False)):
            it = iter(rows)
            with mock.patch.object(C, 'dong', side_effect=lambda s, n: next(it)), mock.patch.object(C, 'nguon_phu', return_value=phu):
                self.assertEqual(C.san_sang(['x'] * len(rows), '2026-12-29'), kq)


class Canh(unittest.TestCase):
    def chay(self, tu, co_luc=None, asof='2026-12-28', loi=0):
        gio = [tu]; goi = []; dem = [0]
        def ngu(s): gio[0] += dt.timedelta(seconds=s)
        def ss(m, n): return co_luc is not None and gio[0] >= co_luc
        def tr():
            dem[0] += 1
            if dem[0] <= loi: raise OSError('mạng')
            return dict(asof=asof, syms={'A': 1})
        with mock.patch.object(C, 'trang', tr), mock.patch.object(C, 'san_sang', ss):
            kq = C.canh(lambda: gio[0], ngu, lambda: goi.append(gio[0]))
        return kq, goi, gio[0]

    def test_ca_2912(self):      # số ra lúc 22:40 -> tự gọi, không cần bấm
        kq, goi, _ = self.chay(D(2026, 12, 29, 21, 2), D(2026, 12, 29, 22, 40))
        self.assertEqual((kq, len(goi)), ('da_goi', 1)); self.assertLess(goi[0], D(2026, 12, 29, 22, 49))

    def test_khong_ra(self):
        kq, goi, t = self.chay(D(2026, 12, 29, 21, 2)); self.assertEqual((kq, goi), ('de_sang', [])); self.assertEqual(t.date(), dt.date(2026, 12, 29))

    def test_lich_som_cho_2105(self):
        _, goi, _ = self.chay(D(2026, 12, 29, 18, 17), D(2026, 12, 29, 16, 0)); self.assertGreaterEqual(goi[0], D(2026, 12, 29, 21, 5))

    def test_da_moi_va_ngoai_khung(self):
        self.assertEqual(self.chay(D(2026, 12, 29, 21, 6), asof='2026-12-29')[0], 'xong')
        for t in (D(2026, 12, 30, 0, 30), D(2026, 12, 27, 21, 6)): self.assertEqual(self.chay(t)[0], 'ngoai_khung')

    def test_mang_chap_chon(self):
        self.assertEqual(self.chay(D(2026, 12, 29, 21, 6), D(2026, 12, 29, 21, 0), loi=3)[0], 'da_goi')

    def test_mot_lan(self):
        for gio, asof, ss, cho in ((D(2026, 12, 29, 21, 1), '2026-12-28', False, True), (D(2026, 12, 29, 21, 1), '2026-12-28', True, False),
                                   (D(2026, 12, 29, 21, 1), '2026-12-29', False, False), (D(2026, 12, 30, 7, 31), '2026-12-28', False, False)):
            with mock.patch.object(C, 'gio_vn', return_value=gio), mock.patch.object(C, 'trang', return_value=dict(asof=asof, syms={'A': 1})), \
                 mock.patch.object(C, 'san_sang', return_value=ss), mock.patch.dict(os.environ, {'GITHUB_OUTPUT': os.devnull}):
                self.assertEqual(C.mot_lan(), cho)


class DayChuyen(unittest.TestCase):
    def test_noi_day(self):
        s = open('.github/workflows/daily.yml', encoding='utf-8').read()
        self.assertIn("steps.l.outputs.cho == 'true'", s); self.assertIn('canh_toi.yml', s)
        self.assertIn("needs.kiem.outputs.bo_qua != 'true'", s)
        self.assertIn('_c >= 0.80', open('verify_build.py', encoding='utf-8').read())      # chốt chặn giữ nguyên


if __name__ == '__main__':
    unittest.main()
