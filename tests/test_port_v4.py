# -*- coding: utf-8 -*-
"""Test lớp NSI V4 của Lọc Port (port/v4) — chạy offline, không mạng.

Phủ các tiêu chí nghiệm thu PHẦN XI của master prompt V4 mà code kiểm được:
  Data      rổ 120 có phiên bản, đổi chỉ ở kỳ rà soát + lịch sử; kho BCTC idempotent, sửa số không ghi đè lịch sử,
            kỳ thiếu giữ số cũ, có ngày công bố/ghi kho; đơn vị
  Research  một dữ kiện một giá trị (đối chiếu chéo trang ↔ kho); Tầm soát chỉ hạ không nâng, có quyền REJECTED
  Selection Top 20/8/5 không tự thành READY; cổng cứng không bị điểm bù; không ép đủ số; sổ chốt chỉ nối thêm
  An toàn   lớp V4 tự đủ — không đọc/ghi sổ V3 (đã lưu trữ 22/11); sổ giả lập V4 chỉ mua READY theo luật 24–28/10
"""
import copy
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'port'))
FIX = json.loads((ROOT / 'tests' / 'fixtures' / 'v4_hpg_vietcap.json').read_text(encoding='utf-8'))


class _Kho(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['PORT_V4_STATE'] = self.tmp.name
        import importlib
        import v4.luu as L
        importlib.reload(L)
        import v4.facts, v4.ro, v4.nganh, v4.dinh_gia, v4.trang_thai, v4.pheu, v4.tam_soat  # noqa: E401
        for m in (v4.facts, v4.ro, v4.nganh, v4.dinh_gia, v4.trang_thai, v4.pheu, v4.tam_soat):
            importlib.reload(m)
        self.F, self.R, self.N, self.V, self.T, self.P, self.TS = (v4.facts, v4.ro, v4.nganh, v4.dinh_gia, v4.trang_thai,
                                                                  v4.pheu, v4.tam_soat)

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop('PORT_V4_STATE', None)


class TestRo(_Kho):
    def D(self, ds):
        return {'lookup': {m: {'inuni': True} for m in ds}}

    def test_v1_va_khong_troi_giua_ky(self):
        goc = [f'M{i:03d}' for i in range(120)]
        ro, bc = self.R.cap_nhat(None, self.D(goc), date(2026, 11, 22), goc)
        self.assertEqual(ro['phien_ban'], 1)
        self.assertEqual(ro['so_ma'], 120)
        moi = goc[:-3] + ['X1', 'X2', 'X3']
        ro2, bc2 = self.R.cap_nhat(ro, self.D(moi), date(2026, 12, 15), goc)
        self.assertEqual(ro2['ma'], ro['ma'], 'giữa quý thanh khoản đổi nhưng rổ KHÔNG được đổi')
        self.assertEqual(sorted(bc2['lech_thanh_khoan']['ngoai_ro_nay_thanh_khoan']), ['X1', 'X2', 'X3'])

    def test_ra_soat_quy_co_lich_su_va_ly_do(self):
        goc = [f'M{i:03d}' for i in range(120)]
        ro, _ = self.R.cap_nhat(None, self.D(goc), date(2026, 11, 22), goc)
        moi = goc[:-2] + ['X1', 'X2']
        ro2, bc = self.R.cap_nhat(ro, self.D(moi), date(2027, 2, 20), goc)     # 2027Q1, sau 01/01 + 45 ngày
        self.assertTrue(bc['ra_soat'])
        self.assertEqual(ro2['phien_ban'], 2)
        h = ro2['lich_su'][-1]
        self.assertEqual(sorted(h['them']), ['X1', 'X2'])
        self.assertEqual(len(h['bot']), 2)
        self.assertIn('rà soát quý', h['ly_do'])
        ro3, bc3 = self.R.cap_nhat(ro2, self.D(goc), date(2027, 3, 1), goc)     # cùng quý → không rà lần hai
        self.assertFalse(bc3['ra_soat'])
        self.assertEqual(self.R.ro_tai_ngay(ro2, '2026-12-31'), sorted(goc), 'rổ point-in-time cho chạy lùi')

    def test_truoc_45_ngay_chua_ra_soat(self):
        goc = [f'M{i:03d}' for i in range(120)]
        ro, _ = self.R.cap_nhat(None, self.D(goc), date(2026, 11, 22), goc)
        _, bc = self.R.cap_nhat(ro, self.D(goc[:-1] + ['X']), date(2027, 1, 20), goc)
        self.assertFalse(bc['ra_soat'])


    def test_chuyen_ro_150_ngay_va_ra_soat_theo_ro_150(self):
        goc = [f'M{i:03d}' for i in range(120)]
        ro, _ = self.R.cap_nhat(None, self.D(goc), date(2026, 11, 22), goc)
        r150 = goc + [f'N{i:02d}' for i in range(30)]
        ro2, bc = self.R.cap_nhat(ro, self.D(goc), date(2026, 12, 11), goc, r150)
        self.assertTrue(bc['chuyen_150'])
        self.assertEqual((ro2['phien_ban'], ro2['so_ma']), (2, 150))
        self.assertEqual(len(ro2['lich_su'][-1]['them']), 30)
        self.assertIn('rổ 150', ro2['lich_su'][-1]['ly_do'])
        ro3, bc3 = self.R.cap_nhat(ro2, self.D(goc), date(2026, 12, 20), goc, r150[:-1] + ['Z'])
        self.assertEqual(ro3['ma'], ro2['ma'], 'đã chuyển rồi thì giữa quý không đổi rổ')
        self.assertFalse(bc3['chuyen_150'])
        self.assertEqual(bc3['lech_thanh_khoan']['ngoai_ro_nay_thanh_khoan'], ['Z'])
        ro4, bc4 = self.R.cap_nhat(ro3, self.D(goc), date(2027, 2, 20), goc, r150[:-1] + ['Z'])
        self.assertTrue(bc4['ra_soat'])
        self.assertIn('Z', ro4['ma'])
        ro5, bc5 = self.R.cap_nhat(ro4, self.D(goc), date(2027, 5, 20), goc, None)
        self.assertEqual(ro5['ma'], ro4['ma'], 'không đọc được rổ 150 thì không quay về cờ inuni')


class TestFacts(_Kho):
    def test_idempotent_sua_khong_ghi_de_ky_thieu_giu(self):
        F = self.F
        r1 = F.cap_nhat_ma('HPG', luc='2026-11-22T04:00:00+07:00', tho=copy.deepcopy(FIX))
        self.assertTrue(r1['ok'])
        p = Path(self.tmp.name) / 'facts' / 'HPG.json'
        b1 = p.read_bytes()
        F.cap_nhat_ma('HPG', luc='2026-11-22T05:00:00+07:00', tho=copy.deepcopy(FIX))
        d2 = F.doc_kho('HPG')
        self.assertEqual(d2['phien_ban'], json.loads(b1)['phien_ban'], 'cùng đầu vào → cùng phiên bản')
        self.assertEqual(d2['lay_luc'], '2026-11-22T04:00:00+07:00')
        self.assertEqual(d2['sua'], [])
        # Vietcap sửa một số + thiếu một kỳ
        t3 = copy.deepcopy(FIX)
        q = t3['kq']['quarters']
        cu = q[-1]['isa3']
        q[-1]['isa3'] = cu * 1.05
        bo = (q[0]['yearReport'], q[0]['lengthReport'])
        for k in ('kq', 'cd', 'lc', 'tm'):
            t3[k]['quarters'] = [r for r in t3[k]['quarters'] if (r['yearReport'], r['lengthReport']) != bo]
        r3 = F.cap_nhat_ma('HPG', luc='2026-11-23T04:00:00+07:00', tho=t3)
        d3 = F.doc_kho('HPG')
        self.assertEqual(r3['so_sua'], 1)
        s = d3['sua'][-1]
        self.assertEqual((s['bang'], s['dong'], s['cu']), ('kq', 'isa3', cu), 'giá trị cũ phải còn trong sổ sửa')
        w = F.mo('HPG')
        self.assertTrue(w['q']['kq'].get(bo), 'kỳ Vietcap không trả lần này vẫn giữ số đã lưu')
        self.assertEqual(w['q']['kq'][(q[-1]['yearReport'], q[-1]['lengthReport'])]['isa3'], cu * 1.05)

    def test_moc_thoi_gian_va_don_vi(self):
        self.F.cap_nhat_ma('HPG', luc='2026-11-22T04:00:00+07:00', tho=copy.deepcopy(FIX))
        d = self.F.doc_kho('HPG')
        self.assertEqual(d['don_vi'], 'dong')
        self.assertEqual(d['kiem_chung'], 'thu_cap')
        for m in d['ky']:
            self.assertTrue(m['period_end'] and m['ingested_at'])
            self.assertLess(m['period_end'], m.get('published_at') or '9999', 'ngày công bố phải sau ngày hết kỳ')
        # quý cộng đủ ra năm (số quý là số riêng từng quý, không cộng dồn)
        w = self.F.mo('HPG')
        y = max(k for k in w['y']['kq'] if all((k, q) in w['q']['kq'] for q in (1, 2, 3, 4)))
        tong = sum(w['q']['kq'][(y, q)]['isa3'] for q in (1, 2, 3, 4))
        self.assertAlmostEqual(tong, w['y']['kq'][y]['isa3'], delta=1e6)


class TestNganhDinhGia(_Kho):
    def test_chi_tieu_co_nguon_va_dinh_gia_3_kich_ban(self):
        self.F.cap_nhat_ma('HPG', luc='2026-11-22T04:00:00+07:00', tho=copy.deepcopy(FIX))
        ct = self.N.chi_tieu('HPG', 'Tài nguyên Cơ bản')
        self.assertEqual(ct['nhom'], 'san_xuat')
        for k, v in ct['chi_tieu'].items():
            self.assertTrue(v['nguon'], k)
            self.assertEqual(v['ky'], ct['ky'])
        self.assertTrue(ct['can_nguon_ngoai'], 'chỉ tiêu ngoài BCTC phải được liệt kê, không tự điền')
        dg = self.V.dinh_gia('HPG', {'price': 20.45, 'mktcap': 172659}, ct, {'san_xuat': 9.4, '_ro': 10.0})
        self.assertTrue(dg['co'])
        kb = dg['kich_ban']
        self.assertLessEqual(kb['bear']['gia_tri'], kb['base']['gia_tri'])
        self.assertLessEqual(kb['base']['gia_tri'], kb['bull']['gia_tri'])
        self.assertEqual(len(dg['do_nhay']['gia_tri']), 3)
        self.assertNotIn('ngầm', json.dumps(dg, ensure_ascii=False), 'không suy kỳ vọng ngầm từ bội số')

    def test_pb_roe_khong_ve_0_khi_roe_bang_g(self):
        self.assertGreater(self.V._pb_roe(0.06, 0.15, 0.06), 0.3)
        self.assertAlmostEqual(self.V._pb_roe(0.15, 0.15, 0.06), 1.0)


def _tt(ma, **kw):
    base = dict(nghien_cuu='THEO_DOI', bang_chung='PARTIAL', bang_chung_chi_tiet=[], dau_tu='NOT_READY', vi_the={'trang_thai': 'NO_POSITION'})
    base.update(kw)
    return base


def _ct(nhom='san_xuat', **v):
    return dict(co=True, nhom=nhom, loai_bctc='thuong', ky='Q3/26', chi_tieu={k: dict(v=x) for k, x in v.items()})


def _dg(base, bear=-0.1, bull=0.5, tin='trung_binh'):
    return dict(co=True, tin_cay=tin, ty_le_len_xuong=(bull / -bear) if bear < 0 else None,
                kich_ban={'bear': {'so_voi_gia': bear}, 'base': {'so_voi_gia': base}, 'bull': {'so_voi_gia': bull}})


class TestPheu(_Kho):
    """Phễu v1: máy sàng + Claude chấm (logic ý anh Sơn ở tests/test_port_v4_logic.py). Ở đây chỉ kiểm sổ chốt."""
    def _chay(self, ngay, phieu_ma=()):
        import v4.sang, v4.cham, importlib
        importlib.reload(v4.cham); importlib.reload(v4.sang); importlib.reload(self.P)
        ro = [f'M{i:02d}' for i in range(10)]
        CT = {m: _ct(lnst_me_ttm=100, lnst_me_ttm_lui4=95, lnst_me_ttm_lui8=90, cfo_tren_lnst=1.0, tang_lnst_quy_yoy=0.1,
                     tang_lnst_ttm=0.1) for m in ro}
        TT = {m: _tt(m, doi_chieu=4) for m in ro}
        d = Path(self.tmp.name) / 'cham'; d.mkdir(exist_ok=True)
        for m in phieu_ma:
            (d / f'{m}.json').write_text(json.dumps(dict(ma=m, ky=self.P._ky(ngay), loai_co_hoi='phuc_hoi_chu_ky', sai_khi=['x'],
                chuoi_nhan_qua=[dict(noi_dung='n', bang_chung=['b'])] * 3,
                diem={k: dict(d=v, ly_do='l', bang_chung=['b']) for k, v in (('catalyst', 25), ('bang_chung', 18), ('dinh_gia', 15),
                                                                             ('chat_luong', 12), ('thoi_diem', 8))})), encoding='utf-8')
        S = v4.sang.sang(ro, CT, TT, [dict(ma=m, f=dict(tu_dinh=-0.3, nen30=0.1, vol_ratio=0.8), nganh_tu_dinh=-0.25) for m in ro])
        return self.P.chay(ro, S, TT, {m: _dg(0.3) for m in ro}, ngay, {}, {})

    def test_chot_quy_so_chi_noi_them_va_chot_lai_khi_nop_phieu(self):
        a = self._chay(date(2026, 11, 22))
        self.assertEqual(a['top20'], [])
        b = self._chay(date(2026, 11, 23), phieu_ma=('M01', 'M02'))
        self.assertEqual(sorted(b['top20']), ['M01', 'M02'], 'Claude nộp phiếu trong quý → chốt lại')
        c = self._chay(date(2026, 11, 24), phieu_ma=('M01', 'M02'))
        so = json.loads((Path(self.tmp.name) / 'pheu_so.json').read_text(encoding='utf-8'))
        self.assertEqual(len(so), 2, 'không nộp gì mới → không chốt thêm')
        self.assertEqual(so[0]['top20'], [], 'lần chốt cũ giữ nguyên')
        self.assertIn('số phiếu chấm 0 → 2', so[1]['ly_do_chot'])
        self.assertEqual(c['id_chot'], b['id_chot'])


class TestTamSoatTrangThai(_Kho):
    def test_tam_soat_chi_ha(self):
        ts = self.TS.khung('CTG', '2026-11-22')
        ts['ket_luan'] = 'CONFIRMED'
        self.assertEqual(self.TS.hieu_luc(ts, date(2026, 11, 22))['ket_luan'], 'INSUFFICIENT_EVIDENCE', 'thiếu mục → hạ')
        for k in ts['muc']:
            ts['muc'][k]['noi_dung'] = 'x'
        ts.update(nguoi_lap='Sơn', ngay='2026-11-22')
        self.assertEqual(self.TS.hieu_luc(ts, date(2026, 11, 23))['ket_luan'], 'CONFIRMED')
        self.assertEqual(self.TS.hieu_luc(ts, date(2027, 6, 1))['ket_luan'], 'INSUFFICIENT_EVIDENCE', 'quá hạn review → hạ')
        ts['ket_luan'] = 'REJECTED'
        self.assertEqual(self.TS.hieu_luc(ts, date(2027, 6, 1))['ket_luan'], 'REJECTED', 'bác bỏ không bị nâng')

    def _tinh(self, **kw):
        base = dict(ro={'ma': ['AAA', 'BBB', 'CCC'], 'phien_ban': 1}, so={}, funda={}, hom_nay=date(2026, 11, 22))
        base.update(kw)
        return self.T.tinh(**base)

    def test_vi_the_mot_nguon_va_mau_thuan(self):
        so = {'vi_the': {'BBB': {'ngay_mo': '2026-10-16'}, 'ZZZ': {'ngay_mo': '2026-11-17'}},
              'da_dong': [{'ma': 'AAA', 'dong': '2026-11-16', 'ly_do': 'cắt lỗ'}], 'lenh': []}
        out = self._tinh(so=so)
        self.assertEqual(out['ma']['AAA']['vi_the']['trang_thai'], 'CLOSED', 'vị thế chỉ theo sổ giả lập V4')
        self.assertEqual(out['ma']['BBB']['vi_the']['trang_thai'], 'HOLDING')
        loai = {(x['ma'], x['loai']) for x in out['mau_thuan']}
        self.assertIn(('ZZZ', 'cam_ngoai_ro'), loai)
        self.assertIn(('BBB', 'cam_khi_het_ready'), loai)

    def test_ready_chi_tu_tam_soat(self):
        self.assertEqual(self._tinh()['ma']['AAA']['dau_tu'], 'NOT_READY')
        out = self._tinh(tam_soat={'AAA': {'ket_luan': 'CONFIRMED'}})
        self.assertEqual(out['ma']['AAA']['dau_tu'], 'CONDITIONAL', 'CONFIRMED mà bằng chứng MISSING → hạ (P0)')
        self.assertIn(('AAA', 'ready_thieu_bang_chung'), {(x['ma'], x['loai']) for x in out['mau_thuan']})
        goc = self.T.doi_chieu_trang
        self.T.doi_chieu_trang = lambda ma, fu: dict(trang_thai='PARTIAL', chi_tiet=['khớp'])
        try:
            out = self._tinh(tam_soat={'AAA': {'ket_luan': 'CONFIRMED', 'ho_so': {'ngay': '2026-11-21'}},
                                       'BBB': {'ket_luan': 'REJECTED'}})
        finally:
            self.T.doi_chieu_trang = goc
        self.assertEqual(out['ma']['AAA']['dau_tu'], 'READY')
        self.assertEqual(out['ma']['AAA']['tam_soat_ngay'], '2026-11-21')
        self.assertEqual(out['ma']['BBB']['dau_tu'], 'REJECTED', 'REJECTED chỉ đến từ Tầm soát')


def _P(ngay, **gia):
    P = {'VNINDEX': {d: 1800.0 for d in ngay}}
    for m, xs in gia.items():
        P[m] = dict(zip(ngay, xs))
    return P


class TestSoV4(_Kho):
    NG = ['2026-11-23', '2026-11-24', '2026-11-25', '2026-11-26']

    def setUp(self):
        super().setUp()
        import importlib
        import v4.so
        importlib.reload(v4.so)
        self.SO = v4.so

    def test_chi_mua_ready_dung_ty_trong_o_phien_sau_quyet_dinh(self):
        so = self.SO.so_moi('2026-11-23')
        P = _P(self.NG, AAA=[10, 11, 11, 11], BBB=[20, 20, 20, 20], CCC=[30] * 4)
        ready = {'AAA': dict(diem=72, ngay_qd='2026-11-23'), 'BBB': dict(diem=63, ngay_qd='2026-11-23'),
                 'CCC': dict(diem=55, ngay_qd='2026-11-23')}
        so = self.SO.xu_ly(so, P, self.NG, ready, set(), {})
        mua = [l for l in so['lenh'] if l['loai'] == 'MUA']
        self.assertEqual({l['ma'] for l in mua}, {'AAA', 'BBB'}, 'điểm < 60 → 0, không mua')
        self.assertTrue(all(l['ngay'] == '2026-11-24' for l in mua), 'khớp ở phiên SAU ngày quyết định, không mua bằng giá đã biết')
        a = next(l for l in mua if l['ma'] == 'AAA')
        self.assertAlmostEqual(a['tien'] / 1e9, 0.12, delta=0.002, msg='điểm ≥ 70 → 12% NAV, vào đủ một lần')
        b = next(l for l in mua if l['ma'] == 'BBB')
        self.assertAlmostEqual(b['tien'] / 1e9, 0.08, delta=0.0025, msg='60–69 → 8% NAV (sai số ≤ 1 lô)')
        self.assertEqual(len(mua), 2, 'vào một lần — không mua thêm các phiên sau khi đã đủ tỷ trọng')

    def test_khong_ready_thi_khong_mua(self):
        so = self.SO.xu_ly(self.SO.so_moi('2026-11-23'), _P(self.NG, AAA=[10] * 4), self.NG, {}, set(), {})
        self.assertEqual(so['lenh'], [])
        self.assertEqual(so['nav'][-1]['nav'], self.SO.VON)

    def test_cat_lo_15_va_bac_bo_ban_het_khong_mo_lai(self):
        so = self.SO.so_moi('2026-11-23')
        P = _P(self.NG, AAA=[10, 10, 8.4, 8.4], BBB=[20] * 4)
        ready = {'AAA': dict(diem=75, ngay_qd='2026-11-23'), 'BBB': dict(diem=75, ngay_qd='2026-11-23')}
        so = self.SO.xu_ly(so, P, self.NG[:2], ready, set(), {})
        so = self.SO.xu_ly(so, P, self.NG, ready, {'BBB'}, {})
        ban = {l['ma']: l['ly_do'] for l in so['lenh'] if l['loai'] == 'BÁN'}
        self.assertIn('15%', ban['AAA'])
        self.assertIn('REJECTED', ban['BBB'])
        self.assertNotIn('AAA', so['vi_the'], 'đã đóng thì không tự mở lại khi Tầm soát chưa lập mới')

    def test_tran_nganh_30_va_toi_da_10_ma(self):
        ma = [f'M{i:02d}' for i in range(12)]
        P = _P(self.NG, **{m: [10] * 4 for m in ma})
        ready = {m: dict(diem=80, ngay_qd='2026-11-23') for m in ma}
        so = self.SO.xu_ly(self.SO.so_moi('2026-11-23'), P, self.NG, ready, set(), {m: 'Ngân hàng' for m in ma})
        self.assertLessEqual(sum(l['tien'] for l in so['lenh']), 0.30 * 1e9 + 1, 'mỗi ngành ≤ 30% NAV')
        so = self.SO.xu_ly(self.SO.so_moi('2026-11-23'), P, self.NG, ready, set(), {})
        self.assertLessEqual(len(so['vi_the']), 10, 'tối đa 10 mã có tiền')
        self.assertLessEqual(sum(l['tien'] for l in so['lenh']), 0.90 * 1e9 + 1, 'tổng ≤ 90% NAV')


class TestKhongDungSoCu(unittest.TestCase):
    def test_v4_tu_du_khong_doc_so_v3(self):
        src = '\n'.join(p.read_text(encoding='utf-8') for p in (ROOT / 'port' / 'v4').glob('*.py'))
        for f in ("'so_gia_lap.json'", 'so_intel', 'luan_diem/', 'danh_muc.json', 'danh_sach_du'):
            self.assertNotIn(f, src, f'V4 không được đọc/ghi sổ V3: {f}')
        for m in ('hoc', 'sim', 'giai_ngan', 'vong_moi', 'intel', 'pool', 'ho_so_v2', 'danh_sach', 'nhan_dinh'):
            self.assertNotIn(f'import {m}', src, f'V4 không được import module V3 {m}')
        self.assertFalse((ROOT / 'port' / 'sim.py').exists(), 'bộ máy V3 đã gỡ (anh Sơn 22/11)')

    def test_chay_thu_chi_doc(self):
        y = (ROOT / '.github' / 'workflows' / 'port_thu.yml').read_text(encoding='utf-8')
        self.assertNotIn('CF_API_TOKEN', y, 'chạy thử không được có quyền ghi KV')
        self.assertNotIn('git push', y, 'chạy thử không được ghi port-data')
        self.assertIn("PORT_V4_MANG: '0'", y, 'chạy thử không gọi Vietcap')
        self.assertIn("bien == '1' or (bien is None", (ROOT / 'port' / 'v4' / 'chay.py').read_text(encoding='utf-8'))
        y = (ROOT / '.github' / 'workflows' / 'port.yml').read_text(encoding='utf-8')
        self.assertTrue(y.startswith('name: Lọc port V4'), 'tên workflow là khóa bật lượt thật')


if __name__ == '__main__':
    unittest.main()
