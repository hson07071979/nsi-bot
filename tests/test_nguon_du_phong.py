# -*- coding: utf-8 -*-
"""Nguồn dự phòng (24/12/2026): Toàn cảnh, VN-Index, và dây chuyền tối đi tiếp khi FireAnt/Vietcap chết. Không gọi mạng."""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [G, os.path.join(G, 'vimo')]
import cao  # noqa: E402
import lai_suat as L  # noqa: E402
import toan_canh as TC  # noqa: E402
import vn_ngay as V  # noqa: E402
from nguon_dp import vnindex as VI  # noqa: E402

SBV = ('Lãi suất NHNN Lãi suất BQ liên ngân hàng Lãi suất thị trường liên ngân hàng Ngày áp dụng: 22/12/2026 Thời hạn Lãi suất BQ liên Ngân hàng (% năm) '
       'Doanh số (Tỷ đồng) Qua đêm 2,79 812.345,0 1 Tuần 3,32 50.000,0')
VIRA = 'x 5.45% Avg interbank rate (1W) 4.39% Avg bond yield (10Y) 3.6% CPI Bản tin Kinh tế - Tài chính ngày 23/12/2026 y'


class ToanCanh(unittest.TestCase):
    def test_doc_nguon_goc(self):
        self.assertEqual(V.doc_sbv(SBV), ('2026-12-22', 2.79))
        self.assertIsNone(V.doc_sbv(SBV.replace('Qua đêm', 'O/N')))          # trang đổi khuôn: không đoán
        self.assertEqual(V.doc_vira(VIRA), ('2026-12-23', 4.39))

    def test_ghi_de_so_tieu_de_bao(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p / 'vn_ai.json').write_text(json.dumps(dict(ngay='2026-12-21', bien=dict(
                ls_lien_nh_vn=dict(gia_tri=4.0, ngay='2026-12-10', loi='giữ số cũ'), cpi_vn=dict(gia_tri=3.6)))))
            self.assertTrue(V.cap_nhat(p, 'ls_lien_nh_vn', ('2026-12-22', 2.79), 'NHNN', '2026-12-23'))
            J = json.loads((p / 'vn_ai.json').read_text()); x = J['bien']['ls_lien_nh_vn']
            self.assertEqual((x['gia_tri'], x['ngay'], x['xu_huong'], 'loi' in x, J['bien']['cpi_vn']['gia_tri']), (2.79, '2026-12-22', 'ngang', False, 3.6))
            self.assertFalse(V.cap_nhat(p, 'ls_lien_nh_vn', ('2026-12-22', 27.9), 'NHNN', '2026-12-23'))
            self.assertFalse(V.cap_nhat(p, 'ls_lien_nh_vn', ('2026-11-02', 3.0), 'NHNN', '2026-12-23'))
            V.cap_nhat(p, 'ls_lien_nh_vn', ('2027-01-12', 4.1), 'NHNN', '2027-01-13')     # 21 ngày sau, tăng 1,3 điểm
            self.assertEqual(json.loads((p / 'vn_ai.json').read_text())['bien']['ls_lien_nh_vn']['xu_huong'], 'tang')

    def test_lai_tiet_kiem_ba_nguon(self):
        b = lambda q, t: {**{x: q for x in ('agribank', 'bidv', 'vietcombank', 'vietinbank')}, **{x: t for x in ('acb', 'mb', 'techcombank', 'vpbank', 'shb', 'vib', 'ocb', 'msb', 'tpbank', 'hdbank')}}
        ds = [('Cake', 'u1', b(5.4, 5.7)), ('CafeF', 'u2', b(5.4, 5.8))]
        r, ly = L.chon(ds)
        self.assertEqual((r['quoc_doanh'], r['doi_chung'], ly), (5.4, 'CafeF', None))
        self.assertIn('lệch', L.chon([ds[0], ('CafeF', 'u2', b(5.4, 6.4))])[1])
        self.assertIsNotNone(L.chon(ds[1:])[0]); self.assertIsNone(L.chon([])[0])
        self.assertEqual(L.bang_json(dict(Data=[dict(name='Vietcombank', interestRates=[dict(deposit=6, value=3), dict(deposit=12, value=5.4)])])), {'vietcombank': 5.4})

    def test_quoc_te_giu_so_cu_co_ghi_ro(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); k = 'dong'
            (p / 'moi_nhat.json').write_text(json.dumps(dict(bien={k: dict(ten='Đồng', gia_tri=5.4, ngay_so='2026-12-22')})))
            anh = {k: dict(ten='Đồng', gia_tri=None)}
            self.assertEqual(cao.giu_cu(p, '2026-12-24', anh), [k])
            self.assertEqual((anh[k]['gia_tri'], anh[k]['ngay_so'], anh[k]['giu']), (5.4, '2026-12-22', '2026-12-24'))
            self.assertEqual(cao.giu_cu(p, '2027-06-01', {k: dict(gia_tri=None)}), [])      # quá cũ thì thôi

    def test_so_cu_va_khoi_ngoai(self):
        self.assertEqual(TC.tuoi('2026-12-10', dt.date(2026, 12, 23)), 13)
        self.assertGreater(TC.tuoi('2026-12-10', dt.date(2026, 12, 23)), TC.HAN_NGAY['ls_lien_nh_vn'])
        M = dict(vn=[dict(k='von_ngoai_vn', gt=-2.3), dict(k='cpi_vn')])
        TC.von_ngoai(M, dict(chuoi=[('2026-11-30', 999), ('2026-12-01', -500.0), ('2026-12-02', 1250.0)]))
        x = M['vn'][-1]
        self.assertEqual((len(M['vn']), x['gt'], x['ngay']), (2, 0.75, '2026-12-02'))


class DayChuyen(unittest.TestCase):
    def test_buoc_du_phong_dung_cho(self):
        s = open(os.path.join(G, '.github/workflows/daily.yml'), encoding='utf-8').read()
        vt = [s.index(x) for x in ('run: python fireant.py', 'run: python gia_du_phong.py', 'run: python fetch_funda.py', 'run: python bctc_du_phong.py', 'name: Cất BCTC đêm nay')]
        self.assertEqual(vt, sorted(vt))
        self.assertIn('steps.fireant.outcome', s); self.assertIn('steps.vietcap.outcome', s)

    def test_vnindex_noi_quy_thang(self):
        ng = [f'2026-11-{i:02d}' for i in range(2, 28)]
        t0 = [int(dt.datetime.fromisoformat(d + 'T00:00:00+00:00').timestamp()) for d in ng]
        cu = dict(t=t0, o=[1600.0] * 26, h=[1610.0] * 26, l=[1590.0] * 26, c=[1600.0 + i for i in range(26)], v=[600e6] * 26)
        moi = {d: (1600.0, 1610.0, 1590.0, 1600.0 + i, 400e6) for i, d in enumerate(ng)}
        moi['2026-11-30'] = (1626.0, 1640.0, 1620.0, 1630.0, 500e6)
        b, them = VI.noi(cu, moi)
        self.assertEqual(them, ['2026-11-30']); self.assertAlmostEqual(b['v'][-1] / 750e6, 1, places=6); self.assertEqual(b['c'][-1], 1630.0)


if __name__ == '__main__':
    unittest.main()
