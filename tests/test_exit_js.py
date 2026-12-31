# -*- coding: utf-8 -*-
"""LUAT VIET HAI LAN PHAI GIONG NHAU (01/01/2027): site/exit_rules.js = exit_rules.py, nhoiXet (site/p21.js) = nhoi_live.xet,
quy doi ngay khong huong quyen. Chay JS that bang node tren luoi tinh huong ngau nhien; lech mot cau la hong.
Chay: python -m unittest tests/test_exit_js.py -v"""
import json, os, random, re, shutil, subprocess, sys, tempfile, unittest
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, G)
import exit_rules as ER, nhoi_live as NL, signal_spec as SP  # noqa: E402

CFG = dict(sell_from=3, hs_from=3, use_hard_stop=True, hard_stop=-.10, stop=-.07, mo_by=3, mo_window=None, mo_need=.01, t_valve=4, valve_min=0.0,
           profit_lock=[[.08, .02], [.12, .06], [.15, .08]], big_win=.20, conf=2, trail_fast=10, trail_ma=30, v_hold_cap=40, use_be=False,
           use_orange_cut=False, orange_cut_only_if_worse=True, max_pos=.5, fee_buy=.0015)


def node(ma):
    f = os.path.join(tempfile.mkdtemp(), 'x.js')
    open(f, 'w', encoding='utf-8').write(ma)
    r = subprocess.run(['node', f], capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise AssertionError(r.stderr[-1500:])
    return json.loads(r.stdout)


def doc(p):
    return open(os.path.join(G, 'site', p), encoding='utf-8').read()


@unittest.skipUnless(shutil.which('node'), 'khong co node')
class HaiBan(unittest.TestCase):
    def test_luat_thoat(self):
        rg = random.Random(7); ca = []
        for k in range(20000):
            pk = rg.choice([rg.uniform(-.05, .5), .08, .12, .15, .2, .01, 0]); g = min(pk, rg.choice([rg.uniform(-.2, .5), .02, .06, .08, -.07, -.1, 0]))
            ca.append(dict(g=g, pk=pk, h=rg.randint(0, 45), o=dict(probe_fail=rg.random() < .1, b10=rg.randint(0, 3), b20=rg.randint(0, 3), door=rg.choice([None, 'V']),
                           part=rg.random() < .1, light_today=rg.choice(['XANH', 'CAM']), light_entry=rg.choice(['XANH', 'CAM'])), cam=k % 7 == 0))
        js = node(doc('exit_rules.js') + ';const C=' + json.dumps(CFG) + ',A=' + json.dumps(ca) +
                  ";console.log(JSON.stringify(A.map(x=>{const d=erDecide(Object.assign({},C,x.cam?{use_orange_cut:true}:{}),x.g,x.pk,x.h,x.o);return [d.rule,d.phan,d.pending,d.sellable,erActionText(d)]})))")
        for x, y in zip(ca, js):
            d = ER.decide(dict(CFG, use_orange_cut=x['cam']), x['g'], x['pk'], x['h'], **x['o'])
            self.assertEqual([d['rule'], round(d['phan'], 9), d['pending'], d['sellable'], ER.action_text(d)], [y[0], round(y[1], 9), *y[2:]], x)

    def test_nhoi(self):
        ma = re.search(r'function nhoiXet\(.*?\n}\n', doc('p21.js'), re.S).group(0)
        rg = random.Random(9); ca = []
        for _ in range(20000):
            lr = rg.uniform(8e3, 9e4); g = round(lr * rg.uniform(.93, 1.07), 1)
            ca.append(dict(vt=dict(sym='AAA', held_next=rg.randint(2, 9), gain_last=rg.uniform(.02, .2), last_raw=lr, sh=rg.randint(0, 400) * 100, pyr=rg.random() < .1, door=rg.choice([None, None, None, 'V']),
                           probe_fail=rg.random() < .05, part=rg.random() < .05), g=g, cao=g * rg.choice([1, 1, 1.0005, 1.01]), h9=rg.choice([None, lr * rg.uniform(.95, 1.03)]),
                           den=rg.choice(['XANH', 'XANH', 'XANH', 'VANG']), nav=1e9, cash=rg.choice([None, rg.uniform(0, 5e8)])))
        js = node("const PHI_MUA=.0015,D={nhoi:{luat:" + json.dumps(NL.LUAT) + "}},cpV=(k,m)=>k==='max_pos'?.5:m;" + ma + ';const A=' + json.dumps(ca) +
                  ";console.log(JSON.stringify(A.map(x=>{const r=nhoiXet(x.vt,x.g,x.cao,x.h9,x.den,x.nav,x.cash);return [r.ok,r.them]})))")
        n = 0
        for x, y in zip(ca, js):
            r = NL.xet(x['vt'], x['g'], x['cao'], x['h9'], x['den'], nav=x['nav'], cash=x['cash'], cfg=CFG); n += r['ok']
            self.assertEqual([r['ok'], r['them_sh']], y, x)
        self.assertGreater(n, 200)

    def test_dem_phien_ngay_le(self):
        ma = re.search(r'function phienKeTiep\(d\).*?\n}\n', doc('p21.js'), re.S).group(0)
        ds = ['2026-12-30', '2026-12-31', '2027-02-03', '2027-04-29', '2027-08-31', '2027-01-08']
        js = node('const D=' + json.dumps(dict(nghi=sorted(SP.NGHI))) + ';' + ma + ';console.log(JSON.stringify(' + json.dumps(ds) + '.map(phienKeTiep)))')
        self.assertEqual(js, [SP.phien_ke(x) for x in ds])
        self.assertEqual(js[1], '2027-01-04')


if __name__ == '__main__':
    unittest.main()
