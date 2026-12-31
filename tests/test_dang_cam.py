# -*- coding: utf-8 -*-
"""MÃ ĐANG CẦM KHÔNG MUA THÊM (anh Sơn 31/12/2026, ca PAN 15/12/2026).
PAN mua dò 10/12, trượt ĐK9, bán ATC 15/12 — nhưng cùng phiên 15/12 bộ máy lại mua PAN. Lệnh mua đặt TRƯỚC ATC nên lúc đó
đang ôm 2 lô. Luật: mã còn cầm lúc đầu phiên thì cả phiên không mua. Lệnh nhồi (lớp 9) và lệnh Hard là luật riêng.
Chạy: python tests/test_dang_cam.py"""
import os, re, sys, unittest, warnings; warnings.filterwarnings('ignore')
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, G); os.chdir(G)
import engine2 as E
from produce2 import PROD
CO = os.path.exists('data/fa.npz')


def trung(r):
    cal = [str(x) for x in r['d']['cal']]; vt = {}
    for t in r['trades']: vt.setdefault((t['sym'], t['entry']), []).append(t['exit'])
    mo = {(s, cal[p.ei]): ['9999'] for s, p in r['pos'].items()}
    for k, v in mo.items(): vt.setdefault(k, []).extend(v)
    return sorted((s, n) for (s, n) in vt for (s2, n2), ex in vt.items() if s2 == s and n2 < n <= max(ex))


class Luat(unittest.TestCase):
    def test_prod_bat(self):
        self.assertEqual(PROD['cam_dau_phien'], 1); self.assertEqual(E.CFG['cam_dau_phien'], 0)
    def test_moi_duong_mua_deu_qua_tap_dang_cam(self):
        s = open('engine2.py', encoding='utf-8').read(); a = s.index('    for i in range(i0,N):'); s = s[a:]
        self.assertNotRegex(s, r'held=pos\b'); self.assertNotRegex(s, r'(chot_rows|dp_rows|dp_rows_ghi)\([^\n]*rows, pos,')
        self.assertEqual(len(re.findall(r'rows, _camp, day', s)), 3); self.assertIn('if sym in _dau or sym in pos', s)
        self.assertLess(s.index('_dau=set(pos)'), s.index('del pos[sym]'))        # chụp TRƯỚC mọi lệnh bán
    def test_len_trang(self):
        s = open('produce2.py', encoding='utf-8').read(); self.assertIn("'cam_dau_phien':list(", s); self.assertIn("'cam_duoi', 'cam_dau_phien'", s)
        self.assertIn('dang_cam:', open('site/p11.js', encoding='utf-8').read())


@unittest.skipUnless(CO, 'chưa có data/fa.npz')
class CaKy(unittest.TestCase):
    def test_khong_phien_nao_mua_ma_dang_cam(self):
        self.assertEqual(trung(E.run(PROD, log=False)), [])
    def test_bai_kiem_bat_duoc_loi_cu(self):
        self.assertIn(('PAN', '2026-12-15'), trung(E.run(dict(PROD, cam_dau_phien=0), log=False)))
    def test_doi_ngua_ban_thi_phai_mua_duoc(self):
        """01/01/2027: vòng thử ngẫu nhiên thấy bán SHB nhường vốn cho VCI rồi VCI vướng trần ngành -> bán không công."""
        for sd in (0, 26, 44):
            r = E.run(dict(PROD, miss_prob=.25 if sd else 0, miss_seed=sd or 1, start='2024-03-01', log_cands=True), log=True)
            vao = {(c['date'], x['sym']): x for c in r['cands'] for x in c['cands']}
            for t in r['trades']:
                if t['reason'].startswith('Đổi ngựa'):
                    x = vao[(t['exit'], t['reason'].split()[-1])]
                    self.assertTrue(x['taken'] or x['why'] == 'missed', (sd, t['sym'], t['exit'], x['sym'], x['why']))


if __name__ == '__main__': unittest.main()
