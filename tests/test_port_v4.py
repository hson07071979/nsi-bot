# -*- coding: utf-8 -*-
"""Test lớp NSI V4 của Lọc Port (port/v4) — chạy offline, không mạng.

Phủ các tiêu chí nghiệm thu PHẦN XI của master prompt V4 mà code kiểm được:
  Data      rổ 120 có phiên bản, đổi chỉ ở kỳ rà soát + lịch sử; kho BCTC idempotent, sửa số không ghi đè lịch sử,
            kỳ thiếu giữ số cũ, có ngày công bố/ghi kho; đơn vị
  Research  một dữ kiện một giá trị (đối chiếu chéo trang ↔ kho); Tầm soát chỉ hạ không nâng, có quyền REJECTED
  Selection Top 20/8/5 không tự thành READY; cổng cứng không bị điểm bù; không ép đủ số; sổ chốt chỉ nối thêm
  An toàn   lớp V4 không ghi vào sổ cũ (so_gia_lap, so_intel, luận điểm)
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
    def _du_lieu(self, n=30):
        ro = [f'M{i:02d}' for i in range(n)]
        CT = {m: _ct(tang_lnst_quy_yoy=i / n, tang_lnst_ttm=i / n, tang_doanh_thu_quy_yoy=i / n, bien_gop_quy_thay_doi_yoy=0.0,
                     roe_ttm=0.1 + i / 300, cfo_tren_lnst=1.0, no_vay_rong_tren_ebitda=1.0, bao_phu_lai_vay=10)
              for i, m in enumerate(ro)}
        DG = {m: _dg(0.3 if i % 2 else -0.05) for i, m in enumerate(ro)}
        TT = {m: _tt(m) for m in ro}
        return ro, CT, DG, TT

    def test_khong_tu_ready_va_cong_cung(self):
        ro, CT, DG, TT = self._du_lieu()
        CT['M29']['chi_tieu']['no_vay_rong_tren_ebitda'] = dict(v=9.0)     # điểm cao nhất nhưng vướng cổng
        TT['M28'] = _tt('M28', bang_chung='CONFLICT', bang_chung_chi_tiet=['lệch'])
        out = self.P.chay(ro, CT, DG, TT, {}, {}, date(2026, 11, 22), {m: 10.0 for m in ro}, {})
        self.assertNotIn('M29', out['top20'])
        self.assertNotIn('M28', out['top20'])
        self.assertIn('M29', out['vuong_cong'])
        for m in out['pitch8']:
            self.assertGreater(DG[m]['kich_ban']['base']['so_voi_gia'], 0)
        self.assertTrue(set(out['tam_soat5']) <= set(out['pitch8']) <= set(out['top20']))
        self.assertNotIn('READY', json.dumps(out['tang']), 'phễu không bao giờ sinh READY')

    def test_khong_ep_du_so(self):
        ro, CT, DG, TT = self._du_lieu(12)
        for m in ro:
            DG[m] = _dg(-0.2)
        out = self.P.chay(ro, CT, DG, TT, {}, {}, date(2026, 11, 22), {}, {})
        self.assertLessEqual(len(out['top20']), 12)
        self.assertEqual(out['pitch8'], [], 'base âm hết → Pitch 8 rỗng, không ép đủ')
        self.assertEqual(out['tam_soat5'], [])

    def test_chot_quy_va_so_chi_noi_them(self):
        ro, CT, DG, TT = self._du_lieu()
        a = self.P.chay(ro, CT, DG, TT, {}, {}, date(2026, 11, 22), {}, {})
        CT['M00']['chi_tieu']['tang_lnst_quy_yoy'] = dict(v=99)      # hôm sau điểm đổi
        b = self.P.chay(ro, CT, DG, TT, {}, {}, date(2026, 11, 23), {}, {})
        self.assertEqual(a['top20'], b['top20'], 'trong quý danh sách đã chốt không đổi')
        so = json.loads((Path(self.tmp.name) / 'pheu_so.json').read_text(encoding='utf-8'))
        self.assertEqual(len(so), 1)
        c = self.P.chay(ro, CT, DG, TT, {}, {}, date(2027, 1, 5), {}, {})
        so = json.loads((Path(self.tmp.name) / 'pheu_so.json').read_text(encoding='utf-8'))
        self.assertEqual([x['ky'] for x in so], ['2026Q4', '2027Q1'])
        self.assertEqual(so[0]['top20'], a['top20'], 'kỳ cũ không bị viết lại')
        self.assertEqual(c['ky_chot'], '2027Q1')
        # đổi phiên bản logic giữa quý → chốt lại, nối thêm, lần cũ còn nguyên
        cu = dict(self.P.TRONG_SO)
        self.P.TRONG_SO['phien_ban'] = 'thu-nghiem'
        try:
            self.P.chay(ro, CT, DG, TT, {}, {}, date(2027, 1, 6), {}, {})
        finally:
            self.P.TRONG_SO.clear(); self.P.TRONG_SO.update(cu)
        so = json.loads((Path(self.tmp.name) / 'pheu_so.json').read_text(encoding='utf-8'))
        self.assertEqual(len(so), 3)
        self.assertIn('chốt lại giữa quý', so[-1]['ly_do_chot'])
        self.assertEqual(so[1]['ky'], '2027Q1')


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
        base = dict(ro={'ma': ['AAA', 'BBB', 'CCC'], 'phien_ban': 1}, luan={}, so_gl={}, intel_rows=[], danh_sach={}, danh_muc=None,
                    funda={}, qa_v2={}, hom_nay=date(2026, 11, 22))
        base.update(kw)
        return self.T.tinh(**base)

    def test_vi_the_mot_nguon_va_mau_thuan(self):
        so_gl = {'vi_the': {'BBB': {'ngay_mo': '2026-10-16'}, 'ZZZ': {'ngay_mo': '2026-11-17'}},
                 'da_dong': [{'ma': 'AAA', 'dong': '2026-11-16', 'ly_do': 'cắt lỗ'}], 'lenh': []}
        luan = {'AAA': {'trang_thai': 'trong_port'}, 'BBB': {'trang_thai': 'nghien_cuu'}}
        out = self._tinh(so_gl=so_gl, luan=luan, danh_muc={'ngay': '2026-10-15', 'vi_tri': [{'ma': 'AAA', 'ty_trong': 12.5}]})
        self.assertEqual(out['ma']['AAA']['vi_the']['trang_thai'], 'CLOSED', 'vị thế chỉ theo sổ giả lập')
        self.assertEqual(out['ma']['BBB']['vi_the']['trang_thai'], 'HOLDING')
        loai = {(x['ma'], x['loai']) for x in out['mau_thuan']}
        self.assertIn(('AAA', 'luan_diem_ghi_trong_port_nhung_so_khong_cam'), loai)
        self.assertIn(('ZZZ', 'cam_ngoai_ro'), loai)
        self.assertIn(('AAA', 'danh_muc_pitch_cu'), loai)

    def test_ready_chi_tu_tam_soat(self):
        intel = [{'ngay': '2026-11-20', 'ma': 'AAA', 'ready': True, 'review': 'INTACT'}]
        out = self._tinh(intel_rows=intel, danh_sach={'giai_ngan': ['AAA']})
        self.assertEqual(out['ma']['AAA']['dau_tu'], 'CONDITIONAL', 'READY V3 không còn là READY V4')
        out = self._tinh(intel_rows=intel, danh_sach={'giai_ngan': ['AAA']}, tam_soat={'AAA': {'ket_luan': 'CONFIRMED'}})
        self.assertEqual(out['ma']['AAA']['dau_tu'], 'CONDITIONAL', 'CONFIRMED mà bằng chứng MISSING → hạ (P0)')
        self.assertIn(('AAA', 'ready_thieu_bang_chung'), {(x['ma'], x['loai']) for x in out['mau_thuan']})
        goc = self.T.doi_chieu_trang
        self.T.doi_chieu_trang = lambda ma, fu: dict(trang_thai='PARTIAL', chi_tiet=['khớp'])
        try:
            out = self._tinh(tam_soat={'AAA': {'ket_luan': 'CONFIRMED'}})
        finally:
            self.T.doi_chieu_trang = goc
        self.assertEqual(out['ma']['AAA']['dau_tu'], 'READY')
        out = self._tinh(luan={'BBB': {'trang_thai': 'loai'}})
        self.assertEqual(out['ma']['BBB']['dau_tu'], 'NOT_READY', 'REJECTED chỉ đến từ Tầm soát')


class TestKhongDungSoCu(unittest.TestCase):
    def test_v4_khong_ghi_so_cu(self):
        src = '\n'.join(p.read_text(encoding='utf-8') for p in (ROOT / 'port' / 'v4').glob('*.py'))
        for f in ('so_gia_lap.json', 'so_intel.json', 'luan_diem', 'danh_muc.json'):
            for dong in src.splitlines():
                if f in dong and ('wj(' in dong or 'write' in dong):
                    self.fail(f'V4 không được ghi {f}: {dong.strip()}')


if __name__ == '__main__':
    unittest.main()
