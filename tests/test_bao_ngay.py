# -*- coding: utf-8 -*-
"""R63 bao ngay khi du: bo may vao DUNG ma + gia chuong da bao, TRUOC ma chot 14:10; lich su khong doi khi khong co ban ghi."""
import os, sys, unittest
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, G); os.chdir(G)
import engine2 as E, produce2 as P
C = dict(E.CFG); C.update(P.PROD)


class Cfg(unittest.TestCase):
    def test_prod(self):
        self.assertEqual((P.PROD['ngay_tu'], P.PROD['ngay_kl'], P.PROD['ngay_dp'], P.PROD['ngay_hm']), ('2027-01-04', 0.8, 4.0, 915))
        s = open('produce2.py', encoding='utf-8').read(); self.assertIn("'ngay_tu', 'ngay_kl', 'ngay_dp', 'ngay_hm'", s); self.assertIn('ngay', P.MODE_VAO_SO)


@unittest.skipUnless(os.path.exists('data/fa.npz') and os.path.exists('data/phut_chot.json'), 'khong co du lieu')
class BoMay(unittest.TestCase):
    def test_vao_dung_ban_ghi(self):
        C = dict(globals()['C'], dp_ghi_tu='2026-06-01'); E.load(); goc = dict(E.du_phong_ghi()); E._CACHE['_dpg'] = goc
        r0 = E.run(C, log=True); S0 = [s for s in r0['signals'] if s['date'] >= '2026-06-01' and s['mode'] == 'chot']
        if not S0: self.skipTest('khong co lenh chot de thu')
        x = S0[0]; ng = x['date']; d = E.load()[0]; i = [str(v) for v in d['cal']].index(ng); S = [str(v) for v in d['sym']]
        khac = next(s for s in ('FPT', 'HPG', 'VCB', 'MBB') if s != x['sym'] and not any(p['sym'] == s for p in r0['signals'] if p['date'] <= ng and p['date'] > '2026-04-01'))
        gia = float(d['PriceBasic'][i, S.index(khac)]) * 1.06
        try:
            E._CACHE['_dpg'] = dict(goc, **{ng: dict(sym=khac, gia=gia, luc='10:01:05', volr=1.0, kieu='ngay', phut=1000)})
            r1 = E.run(C, log=True); a = [(s['sym'], s['mode'], round(s['raw_px'], 2)) for s in r1['signals'] if s['date'] == ng and s['mode'] != 'v']
            self.assertEqual(a, [(khac, 'ngay', round(gia, 2))])       # ma chot het luot, bo may vao ma chuong bao ngay
            t = [t for t in r1['trades'] if t['sym'] == khac and t['entry'] == ng]
            if t: self.assertEqual(t[0]['held'], 3)                      # dong cua hut DK1-8 -> ban T+3
            E._CACHE['_dpg'] = dict(goc, **{ng: dict(sym=x['sym'], gia=gia, luc='10:01:05', volr=1.0, kieu='ngay', phut=1000)})
            r2 = E.run(C, log=True); b = [(s['sym'], s['mode']) for s in r2['signals'] if s['date'] == ng and s['mode'] != 'v']; self.assertEqual(b, [(x['sym'], 'ngay')])
        finally: E._CACHE['_dpg'] = goc
        cu = [s for s in r0['signals'] if s['date'] < ng]; self.assertEqual(cu, [s for s in r1['signals'] if s['date'] < ng])


if __name__ == '__main__': unittest.main()
