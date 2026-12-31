# -*- coding: utf-8 -*-
"""Không mua đuổi + loại hàng mỏng (anh Sơn chốt 31/12/2026, ca VBB). Chuông, watchlist, bộ máy phải cùng một định nghĩa."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E, produce2 as P

def du_lieu():
    N, K = 25, 4; tv = np.full((N, K), 40e9); pct = np.zeros((N, K)); vr = np.ones((N, K))
    tv[:20, 1] = .2e9; tv[20:, 1] = 150e9                 # ma 1 = kieu VBB: 16/20 phien gan nhu khong giao dich
    pct[24, 2] = .068; vr[24, 2] = 3                       # ma 2 bung dung phien cuoi
    pct[23, 3] = .068; vr[23, 3] = 3                       # ma 3 bung cach 1 phien
    d = dict(cal=np.array([f'2026-12-{q+1:02d}' for q in range(N)]), TotalValue=tv)
    return d, dict(pct=pct, volr=vr, thr_ls=np.full((N, K), .056), thr_hard=np.full((N, K), .068))
C = dict(E.CFG); C.update(P.PROD); C['do_nong'] = None      # do nong co lop test rieng

class T(unittest.TestCase):
    def test_prod(self): self.assertEqual((P.PROD['cam_duoi'], P.PROD['gtgd_giua_min']), (1, 10e9))
    def test_chan(self):
        d, I = du_lieu(); v = E.chan_vao(d, I, C, 24)
        self.assertEqual(sorted(v), [1, 2]); self.assertIn('mỏng', v[1]); self.assertIn('không mua đuổi', v[2])
        self.assertEqual(sorted(E.chan_vao(d, I, dict(C, cam_duoi=2), 24)), [1, 2, 3])
    def test_khong_nhin_truoc(self):
        d, I = du_lieu(); a = dict(E.chan_vao(d, I, C, 22)); d['TotalValue'][23:] = 0; I['pct'][23:] = .068; I['volr'][23:] = 9
        E._CHAN.clear(); self.assertEqual(a, E.chan_vao(d, I, C, 22))
    def test_tat(self): d, I = du_lieu(); self.assertEqual(E.chan_vao(d, I, dict(C, cam_duoi=0, gtgd_giua_min=None), 24), {})
    def test_moi_noi_deu_goi(self):
        for f in ('spec_export.py', 'screener.py', 'lookup.py', 'observability.py', 'missed.py', 'alerts2.py'):
            self.assertIn('chan_vao(', open(f, encoding='utf-8').read(), f)

class DoNong(unittest.TestCase):
    def test_prod(self): self.assertEqual(tuple(P.PROD['do_nong']), (0.5, 2.0))
    def test_khoang(self):
        tv = np.full((140, 5), 40e9)
        for j, k in enumerate((1.0, 2.5, 0.4, 2.0, 0.5)): tv[120:, j] = 40e9 * k
        d = dict(cal=np.arange(140), TotalValue=tv); I = {}; c = dict(E.CFG, cam_duoi=0, gtgd_giua_min=None, do_nong=(0.5, 2.0))
        v = E.chan_vao(d, I, c, 139); self.assertEqual(sorted(v), [1, 2]); self.assertIn('nóng', v[1]); self.assertIn('rút', v[2])
        self.assertEqual(E.chan_vao(d, I, c, 138), {})          # chua du 140 phien -> khong ket luan
    def test_khong_nhin_truoc(self):
        tv = np.random.default_rng(1).uniform(1e9, 90e9, (150, 6)); c = dict(E.CFG, cam_duoi=0, gtgd_giua_min=None, do_nong=(0.95, 1.05)); I = {}
        a = E.chan_vao(dict(cal=np.arange(150), TotalValue=tv), I, c, 145); b = tv.copy(); b[146:] = 0
        self.assertTrue(a); self.assertEqual(a, E.chan_vao(dict(cal=np.arange(150), TotalValue=b), I, c, 145))

class ThieuNenPhut(unittest.TestCase):
    """Bản dựng 21:01 ngày 30/12: Vietcap hỏng, không có nến phút -> dựa vào nhật ký chuông."""
    def loc(self, nk, nen=None):
        E._CACHE['_phut'] = E._CACHE.get('_phut'); E._CACHE['_nk'] = nk
        o, E.phut_chot = E.phut_chot, lambda: (nen or {})
        try: return [r['sym'] for r in E.loc_khong_bao(0, dict(cal=['2026-12-30']), [dict(sym='VBB'), dict(sym='PVT')], C)]
        finally: E.phut_chot = o; E._CACHE.pop('_nk', None)
    def test_nhat_ky(self):
        nk = lambda s, **k: dict(alerted=dict(session='2026-12-30', syms=s), ntfy_cai=True, **k)
        self.assertEqual(self.loc(nk([])), []); self.assertEqual(self.loc(nk(['D:PVT'])), ['PVT'])
        self.assertEqual(self.loc({}), ['VBB', 'PVT'])                                     # khong co nhat ky -> cach cu
        self.assertEqual(self.loc({}, {'VBB': {'2026-12-30': [1]}}), ['PVT'])
        self.assertEqual(self.loc(dict(nk([]), alerted=dict(session='2026-12-29', syms=[]))), ['VBB', 'PVT'])   # nhat ky phien khac
if __name__ == '__main__': unittest.main()
