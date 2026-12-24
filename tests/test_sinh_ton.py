# -*- coding: utf-8 -*-
"""CHẾ ĐỘ SINH TỒN (24/12/2026): phá từng nguồn trên code thật, không gọi mạng."""
import datetime as dt, io, json, os, re, subprocess, sys, tempfile, time, unittest, zipfile
from pathlib import Path
from unittest import mock

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, G)
import bao_trang_dung as BT, bctc_du_phong as BC, bootstrap, do_song, gia_du_phong as GP, kho_sinh_ton as K, san_nghi as SN  # noqa: E402
from nguon_dp import bctc as B, chung, gia  # noqa: E402


def lich_su(n=60, gia0=20000.0):
    return {f'M{i:02d}': dict(d=['2026-12-23'], PriceClose=[gia0 + 100 * i], TotalValue=[1e10 + i]) for i in range(n)}


def dong_moi(data, lech=0, kl=1e6):
    return {s: dict(PriceBasic=c['PriceClose'][-1] * (1 + lech), PriceClose=c['PriceClose'][-1] * (1 + lech) * 1.01, _khop=kl) for s, c in data.items()}


class SanNghi(unittest.TestCase):
    def test_hnx_chuyen_san(self):
        cam = mock.Mock(side_effect=AssertionError('không được hỏi mạng'))
        self.assertTrue(SN.xet('HNX', '2026-12-24', 299, 0, cam)[0])
        self.assertTrue(SN.xet('HNX', '2026-12-29', 0, 0, cam)[0])          # từ 28/12 không còn mã HNX
        self.assertFalse(SN.xet('HOSE', '2026-12-29', 0, 0, cam)[0])        # HOSE trống thì luôn chặn

    def test_nguon_chinh_tra_dong_rong(self):
        self.assertFalse(SN.xet('HNX', '2026-11-05', 299, 0, lambda *a: 8e7)[0])
        self.assertFalse(SN.xet('HNX', '2026-11-05', 299, 0, lambda *a: None)[0])
        self.assertFalse(SN.xet('HNX', '2026-11-05', 299, 0, mock.Mock(side_effect=OSError))[0])
        self.assertTrue(SN.xet('HNX', '2026-11-05', 299, 0, lambda *a: 0)[0])


class Gia(unittest.TestCase):
    def test_het_nguon_doi_chung(self):
        d = lich_su()
        with mock.patch.object(gia, 'dong_cua', return_value=None):
            self.assertTrue(GP.doi_chung(dong_moi(d), d, '2026-12-25')[0])
            self.assertFalse(GP.doi_chung(dong_moi(d, lech=.05), d, '2026-12-25')[0])     # số của phiên khác
            self.assertFalse(GP.doi_chung(dong_moi(d, kl=0), d, '2026-12-25')[0])         # dòng rỗng
            r = dong_moi(d)
            for x in r.values(): x['PriceClose'] /= 1000                                  # nguồn đổi đơn vị
            self.assertFalse(GP.doi_chung(r, d, '2026-12-25')[0])

    def test_ca_ba_nguon_chet(self):
        d = lich_su()
        with mock.patch.multiple(gia, vndirect=mock.Mock(return_value=None), vietstock=mock.Mock(side_effect=OSError, __name__='vietstock'),
                                 cafef=mock.Mock(side_effect=OSError, __name__='cafef')):
            self.assertIsNone(GP.lay_phien('2026-12-25', d, set(d), {}))


class BCTC(unittest.TestCase):
    def _chet(self, sau, hom):
        with mock.patch.multiple(B, vndirect=mock.Mock(return_value=None), fireant=mock.Mock(return_value=None)):
            return BC.dung_quy('FPT', {}, sau, hom)['kq']

    def test_moi_nguon_chet(self):
        self.assertEqual(self._chet((2026, 3), dt.date(2026, 12, 24)), 'khong_co')     # Q3 là quý cuối đã kết thúc
        self.assertEqual(self._chet((2026, 3), dt.date(2027, 1, 25)), 'khong_ro')      # Q4 có thể đã ra: không tự nhận
        self.assertEqual(self._chet((2026, 2), dt.date(2026, 12, 24)), 'khong_ro')


    def test_luong_quy_khong_keo_chet_luong_ngay(self):
        """Mùa báo cáo, Vietcap + mọi nguồn BCTC chết 5 đêm liền: không thoát lỗi, chỉ khoá mua mới; nguồn sống lại thì tự mở."""
        import data_health as DH, manual, publish
        cu = os.getcwd()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(DH, 'put') as put, mock.patch('nguon_dp.chung.bao'), \
                mock.patch.multiple(B, vndirect=mock.Mock(return_value=None), fireant=mock.Mock(return_value=None)):
            os.chdir(d)
            try:
                os.mkdir('data'); ky = [dict(yearReport=2026, lengthReport=3, isa22=1e9)]
                json.dump({s: {'is': ky, 'cf': ky} for s in ('FPT', 'HPG')}, open('data/funda_raw2.json', 'w')); json.dump(['FPT', 'HPG'], open('data/universe.json', 'w'))
                with mock.patch.dict(os.environ, VIETCAP_KQ='failure'):
                    for i in range(5):
                        BC.chay(dt.date(2027, 1, 25) + dt.timedelta(days=i))
                        self.assertEqual(len(manual.khoa_bctc()), 0 if i < 3 else 2)
                self.assertEqual(put.call_args[0][1]['status'], 'OK')
                th = dict(syms={'FPT': dict(spec=dict(thr=.05, blocked=False)), 'SSI': dict(spec=dict(blocked=False))}, cua_v=dict(ds=[dict(sym='HPG'), dict(sym='SSI')]), nhoi=dict(gia=dict(FPT=1, SSI=2)))
                publish.khoa_mua(th)
                self.assertEqual((th['syms']['FPT']['spec']['blocked'], th['syms']['SSI']['spec']['blocked'], [v['sym'] for v in th['cua_v']['ds']], list(th['nhoi']['gia'])), (True, False, ['SSI'], ['SSI']))
                json.dump({}, open('data/funda_age.json', 'w'))
                with mock.patch.dict(os.environ, VIETCAP_KQ='success'): BC.chay(dt.date(2027, 1, 31))
                self.assertEqual(manual.khoa_bctc(), [])
            finally:
                os.chdir(cu)


class DoiSan(unittest.TestCase):
    """HNX -> HOSE: quá khứ giữ nguyên từng ô, từ 24/12/2026 theo HOSE. Chạy qua fa_ind + engine2 thật trên giá giả lập."""
    def _d(self, nhan, cal):
        import numpy as np
        N, S = len(cal), ['SHS', 'FPT', 'PVS']; r = np.random.default_rng(1)
        C = 20000 * np.cumprod(1 + r.normal(0, .045, (N, 3)), 0); B = np.vstack([C[:1], C[:-1]])
        d = {k: C.copy() for k in ('AdjClose', 'AdjHigh', 'AdjLow', 'AdjOpen', 'PriceClose', 'PriceOpen', 'PriceHigh', 'PriceLow')}
        d.update(PriceBasic=B, sym=np.array(S), cal=np.array(cal), exch=np.array(nhan), **{k: np.full((N, 3), 1e6) for k in
                 ('Volume', 'TotalValue', 'MarketCap', 'BuyCount', 'SellCount', 'BuyQuantity', 'SellQuantity', 'BuyForeignQuantity', 'SellForeignQuantity', 'AdjRatio', 'TotalTrade')})
        return d

    def test_moc_theo_ngay(self):
        import numpy as np, engine2 as E, spec_export as SE
        from fa_ind import indicators
        cal = [str(x) for x in np.arange('2025-06-01', '2027-01-09', dtype='datetime64[D]') if np.is_busday(x)]
        k = cal.index('2026-12-23') + 1; C = dict(hard_ceiling=False, trig_hose=.056, trig_hnx=.088)
        d = self._d(['HOSE'] * 3, cal); I = indicators(d); t = E._trig_thr(d, I['thr_ls'], C)
        cu = np.array([.088, .056, .088], np.float32)                               # mốc trước khi đổi nhãn
        self.assertTrue((t[:k] == cu).all()); self.assertTrue((t[k:] == np.float32(.056)).all())
        a = I['pct'] >= t; b = I['pct'] >= np.broadcast_to(cu, I['pct'].shape)
        self.assertTrue((a[:k] == b[:k]).all()); self.assertGreater(int(a[k - 200:k, 0].sum()), 0)
        self.assertGreater(int((I['pct'][:k] >= np.float32(.056)).sum()), int(a[:k].sum()))   # áp HOSE ngược thì số sẽ đổi
        i = cal.index('2026-12-22')
        self.assertAlmostEqual(SE._thr_phien(d, I, i, 0, None), .088, 5); self.assertAlmostEqual(SE._thr_phien(d, I, i + 1, 0, None), .056, 5)
        for het in ('2026-12-23', '2026-12-25'):                                    # bản dựng tối 25/12 phải cho mốc HOSE sáng 28/12
            n = cal.index(het) + 1; e = self._d(['HNX', 'HOSE', 'HNX'], cal[:n]); self.assertTrue((indicators(e)['thr'] == np.float32(.056)).all())
        e = self._d(['HNX', 'HOSE', 'HNX'], cal[:i + 1]); self.assertAlmostEqual(float(indicators(e)['thr'][0]), .088, 5)

    def test_nhan_san(self):
        import pandas as pd
        f = lambda: pd.DataFrame([dict(symbol='SHS', exchange='HNX', type='STOCK'), dict(symbol='ACV', exchange='UPCOM', type='STOCK')])
        cu = os.getcwd()
        with tempfile.TemporaryDirectory() as t:
            os.chdir(t)
            try:
                os.mkdir('data')
                self.assertEqual(list(bootstrap.theo_hose(f(), dt.date(2026, 12, 23)).exchange), ['HNX', 'UPCOM'])
                self.assertEqual(list(bootstrap.theo_hose(f(), dt.date(2026, 12, 25)).exchange), ['HSX', 'UPCOM'])
            finally: os.chdir(cu)


class Treo(unittest.TestCase):
    def test_cau_dao(self):
        chung._hong.clear(); chung._mo.clear()
        S = mock.Mock(); S.request.side_effect = TimeoutError
        with mock.patch.object(chung, '_phien', return_value=S), mock.patch.object(chung.time, 'sleep'):
            for _ in range(300): self.assertIsNone(chung.goi('https://treo.vn/x', nhip=0))
            self.assertEqual(S.request.call_count, 3 * chung.NGAT)                     # không phải 900 lần
            S.request.side_effect = None; S.request.return_value = mock.Mock(status_code=404, headers={})
            for _ in range(50): chung.goi('https://thieu-ma.vn/x', nhip=0)
            self.assertNotIn('thieu-ma.vn', chung._mo)                                 # 404 không ngắt
            chung._mo['treo.vn'] = 0; S.request.return_value = mock.Mock(status_code=200, json=lambda: {'ok': 1})
            self.assertEqual(chung.goi('https://treo.vn/x', nhip=0), {'ok': 1})        # hết nghỉ thì hỏi lại được
        chung._hong.clear(); chung._mo.clear()

    def test_do_song(self):
        with mock.patch.object(do_song.requests, 'get', side_effect=TimeoutError):
            for n in do_song.NGUON: self.assertFalse(do_song.song(n, cho=0))
        with mock.patch.object(do_song.requests, 'get', return_value=mock.Mock(status_code=200, json=lambda: [1])):
            for n in do_song.NGUON: self.assertTrue(do_song.song(n, cho=0))

    def test_tran_thoi_gian(self):
        Y = Path(G, '.github/workflows/daily.yml').read_text(encoding='utf-8')
        b = Y[Y.index('\n  build:'):Y.index('\n  bao_bi_cat:')]
        t = [int(x) for x in re.findall(r'timeout-minutes: (\d+)', b)]
        for x in ('fireant', 'vietcap', 'congbo'): self.assertIn(f'do_song.py {x} &&', b)
        self.assertGreaterEqual(t[0], 40 + 20 + 40 + 30 + 25 + 15 + 20)
        self.assertIn("needs.build.result == 'cancelled'", Y)


class MatCache(unittest.TestCase):
    def test_kho(self):
        z = io.BytesIO()
        with zipfile.ZipFile(z, 'w') as f: f.writestr('fireant_daily.json', '{"data":{"FPT":1}}')
        hu = b'khong phai zip'
        ds = json.dumps(dict(artifacts=[dict(created_at='2026-12-24', expired=False, archive_download_url='hu'), dict(created_at='2026-12-21', expired=False, archive_download_url='tot'),
                                        dict(created_at='2026-12-28', expired=True, archive_download_url='het')])).encode()
        goi = mock.Mock(side_effect=lambda u: {'hu': hu, 'tot': z.getvalue()}.get(u, ds))
        cu = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            try:
                self.assertEqual(K.lay(K.GIA, goi), []); self.assertTrue(K.tot(K.GIA[0]))
                goi.reset_mock(); K.lay(K.GIA, goi); goi.assert_not_called()           # đủ cache thì không đụng gì
            finally:
                os.chdir(cu)

    def test_danh_sach_ma(self):
        nd = dict(data=[dict(code=f'A{i:03d}', floor='HOSE' if i < 400 else 'UPCOM') for i in range(900)])
        with mock.patch('requests.get', side_effect=OSError), mock.patch.object(bootstrap.time, 'sleep'), mock.patch.object(bootstrap, 'listing_cu', return_value=None):
            with mock.patch.object(chung, 'goi', return_value=nd):
                ex = bootstrap.listing_vci(); self.assertEqual(int((ex.exchange == 'HSX').sum()), 400)
            with mock.patch.object(chung, 'goi', return_value=None), self.assertRaises(SystemExit): bootstrap.listing_vci()

    def test_299_ma_doi_san(self):
        import pandas as pd
        ex = pd.DataFrame([dict(symbol=f'A{i:03d}', exchange='HNX' if i < 299 else 'HSX', type='STOCK') for i in range(700)])
        nd = dict(data=[dict(code=f'A{i:03d}', floor='HOSE') for i in range(700)])
        class Ngay(dt.date):
            @classmethod
            def today(cls): return cls(2026, 12, 28)
        with mock.patch.object(chung, 'goi', return_value=nd), mock.patch.object(bootstrap.dt, 'date', Ngay):
            self.assertEqual(int((bootstrap.cap_nhat_san(ex.copy()).exchange == 'HNX').sum()), 0)


class Chuong(unittest.TestCase):
    def test_moi_nguon_chet_van_keu(self):
        class Gio(dt.datetime):
            @classmethod
            def utcnow(cls): return cls(2026, 12, 25, 1, 0)
        def get(u, timeout=30):
            if 'thresholds' in u: return dict(asof='2026-12-23')
            raise OSError
        cu = os.getcwd()
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, CHU='a', REPO='b'), mock.patch.object(BT.dt, 'datetime', Gio), \
                mock.patch.object(BT, '_get', get), mock.patch.object(BT, 'gui', return_value=True) as g:
            os.chdir(d)
            try: BT.main()
            finally: os.chdir(cu)
        g.assert_called_once(); self.assertIn('2026-12-24', g.call_args[0][0])


class Trang(unittest.TestCase):
    def test_bang_so_cu(self):
        s = Path(G, 'site/p11.js').read_text(encoding='utf-8')
        f = s[s.index('function phienLamViecTu'):s.index('function renderLiveBar')]
        js = "const esc=x=>x;let D={},LIVE={};" + f + """
const t=(a,b)=>{D.asof=a;LIVE.server=b&&{session:b};return noiSoLieuCu()?1:0};
console.log([t('2026-12-23','2026-12-24'),t('2026-12-23','2026-12-25'),t('2026-12-24','2026-12-24'),t('2026-12-25','2026-12-28'),t('2026-12-25','2026-12-29'),t('2027-02-04','2027-02-04')].join(''))"""
        self.assertEqual(subprocess.run(['node', '-e', js], capture_output=True, text=True).stdout.strip(), '010010')


if __name__ == '__main__':
    unittest.main()
