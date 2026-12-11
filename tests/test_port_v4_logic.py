# -*- coding: utf-8 -*-
"""AUDIT LOGIC Lọc Port V4 — mỗi test là MỘT Ý ANH SƠN ĐÃ CHỐT, dựng thành tình huống thật (22/11/2026).

Vì sao có file này: bản v0 qua hết test code nhưng SAI Ý — máy tự chấm catalyst bằng LNST tăng vọt nên BSR (lợi nhuận
đỉnh chu kỳ crack spread) lọt Pitch 8 và Tầm soát 5. Test code chỉ hỏi "code có chạy đúng như viết không"; file này hỏi
"code có làm đúng điều anh Sơn muốn không". Sửa lệch ý → test đỏ.

Ý đã chốt (nguồn: chat 22/11/2026 + quyết định 24–28/10/2026):
  Y1  Máy chỉ SÀNG và KIỂM TRA; Claude chấm Top 20 theo thang có lý do.
  Y2  Thang 30/25/20/15/10 (catalyst · bằng chứng · định giá · chất lượng/rủi ro · thời điểm), không dùng 70/30.
  Y3  Ưu tiên phục hồi / đáy chu kỳ — hàng chờ chỉ gồm mã VỪA giá thấp VỪA nền chặt, nền chặt hơn trước (24 + 28/10); 4 điều kiện mã bị hạ định giá: CFO xác nhận lợi nhuận, tăng trưởng không chậm lại,
      lý do giảm nằm ngoài doanh nghiệp, giá đã ổn định.
  Y4  Lợi nhuận đỉnh chu kỳ không phải catalyst; P/E thấp ở đỉnh chu kỳ có thể là bẫy.
  Y5  Catalyst là chuỗi nhân quả có bằng chứng; catalyst phải chi tiền trước cần thẻ catalyst (hoà vốn, điều kiện cần/đủ,
      khi nào tiền về).
  Y6  Không ép đủ số; Top 20/8/5 không tự thành READY; cổng rủi ro cứng không bị điểm bù.
  Y7  Không đưa nhận định chưa kiểm chứng thành dữ kiện: điểm không có lý do + bằng chứng = 0; bằng chứng không vượt
      trạng thái dữ liệu (PARTIAL ≤ 14, chưa đối chiếu ≤ 10 — siết 22/11 vì đợt chấm 1 "hơi lỏng").
  Y8  (22/11) Mã vol to, nhiều người để ý (kiểu HPG) khó chạy — ưu tiên NỀN DƯỚI, nền chặt, ÍT VOL, khối lượng XIẾT nền;
      mã đông người catalyst ≤ 12; điểm thời điểm ≤ thế nền máy đo; catalyst < 12 không vào Pitch nhờ định giá.
"""
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'port'))


def ct(nhom='san_xuat', loai='thuong', **v):
    return dict(co=True, nhom=nhom, loai_bctc=loai, ky='Q3/26', chi_tieu={k: dict(v=x) for k, x in v.items()})


def pool(ma, tu_dinh, nen30, vol=0.8, nganh=-0.25, vt=None):
    return dict(ma=ma, f=dict(tu_dinh=tu_dinh, nen30=nen30, vol_ratio=vol, vi_tri_52w=vt), nganh_tu_dinh=nganh, vi_sao=[])


TT_OK = dict(bang_chung='PARTIAL', doi_chieu=4, bang_chung_chi_tiet=['khớp'])
CT_BT = dict(lnst_me_ttm=100, lnst_me_ttm_lui4=95, lnst_me_ttm_lui8=90, cfo_tren_lnst=1.1, tang_lnst_quy_yoy=0.12,
             tang_lnst_ttm=0.08, no_vay_rong_tren_ebitda=1.0, bao_phu_lai_vay=8, von_chu_so_huu=1000)


def phieu(ma, d=(25, 18, 15, 12, 8), chuoi=3, **kw):
    p = dict(ma=ma, ky='2026Q4', nguoi_cham='Claude', ngay='2026-11-22', loai_co_hoi='phuc_hoi_chu_ky', luan_diem='x',
             chuoi_nhan_qua=[dict(buoc=f'b{i}', noi_dung='n', bang_chung=['BCTC Q3/26']) for i in range(chuoi)],
             da_vao_gia='một phần', sai_khi=['giá dầu giảm'],
             diem={k: dict(d=x, ly_do='lý do', bang_chung=['nguồn']) for k, x in zip(('catalyst', 'bang_chung', 'dinh_gia', 'chat_luong', 'thoi_diem'), d)},
             pitch={c: 'trả lời' for c in ('why', 'now', 'mis', 'chg', 'bad', 'miss', 'alt')})
    p.update(kw)
    return p


class _Moi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['PORT_V4_STATE'] = self.tmp.name
        import importlib
        import v4.luu
        importlib.reload(v4.luu)
        import v4.cham, v4.sang, v4.pheu, v4.dinh_gia  # noqa: E401
        for m in (v4.cham, v4.sang, v4.pheu, v4.dinh_gia):
            importlib.reload(m)
        self.CH, self.SG, self.P, self.V = v4.cham, v4.sang, v4.pheu, v4.dinh_gia

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop('PORT_V4_STATE', None)

    def nop(self, *ps):
        d = Path(self.tmp.name) / 'cham'
        d.mkdir(exist_ok=True)
        for p in ps:
            (d / f"{p['ma']}.json").write_text(json.dumps(p, ensure_ascii=False), encoding='utf-8')

    def chay(self, CT, POOL, TT=None, DG=None, ngay=date(2026, 11, 22), LK=None):
        ro = sorted(CT)
        TT = TT or {m: TT_OK for m in ro}
        DG = DG or {m: dict(co=True, kich_ban={'base': {'so_voi_gia': 0.2}}) for m in ro}
        S = self.SG.sang(ro, CT, TT, POOL, LK)
        return S, self.P.chay(ro, S, TT, DG, ngay, {}, {})


class Y1_MayKhongTuCham(_Moi):
    def test_chua_co_phieu_thi_top20_rong_va_co_hang_cho(self):
        CT = {f'M{i}': ct(**CT_BT) for i in range(30)}
        POOL = [pool(m, -0.35, 0.10) for m in CT]
        S, out = self.chay(CT, POOL)
        self.assertEqual(out['top20'], [], 'máy KHÔNG được tự sinh Top 20 khi Claude chưa chấm')
        self.assertEqual(len(out['hang_cho']), 30)
        self.assertNotIn('diem', json.dumps(S['ma']['M0']), 'máy sàng không có điểm đầu tư')


class Y2_Thang(_Moi):
    def test_thang_30_25_20_15_10(self):
        self.assertEqual(self.CH.THANG, dict(catalyst=30, bang_chung=25, dinh_gia=20, chat_luong=15, thoi_diem=10))
        self.assertEqual(sum(self.CH.THANG.values()), 100)

    def test_diem_vuot_tran_bi_cat(self):
        k = self.CH.kiem(phieu('A', d=(99, 18, 15, 12, 8)), {}, TT_OK, {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['catalyst'], 30)


class Y3_PhucHoi4DieuKien(_Moi):
    def test_ma_bi_ha_dinh_gia_dat_du_4_dieu_kien_len_dau_hang_cho(self):
        CT = {'TOT': ct(**CT_BT),                                                  # đủ 4 điều kiện
              'CFO': ct(**dict(CT_BT, cfo_tren_lnst=0.3)),                         # lợi nhuận chưa thành tiền
              'RIENG': ct(**CT_BT)}                                                # giảm sâu hơn ngành nhiều
        POOL = [pool('TOT', -0.30, 0.10, nganh=-0.28), pool('CFO', -0.30, 0.10, nganh=-0.28), pool('RIENG', -0.55, 0.10, nganh=-0.20)]
        S, out = self.chay(CT, POOL)
        self.assertEqual(out['hang_cho'][0], 'TOT')
        self.assertEqual(S['ma']['TOT']['so_dk_dat'], 4)
        dk = {x['dk']: x['ket_qua'] for x in S['ma']['CFO']['bon_dk']}
        self.assertEqual(dk[1], 'truot', 'CFO/LNST 0,3 → lợi nhuận lõi chưa được dòng tiền xác nhận')
        dk = {x['dk']: x['ket_qua'] for x in S['ma']['RIENG']['bon_dk']}
        self.assertEqual(dk[3], 'truot', 'giảm sâu hơn ngành 35 điểm % → có thể là vấn đề riêng, không phải thị trường')

    def test_gia_cao_nen_long_khong_vao_hang_cho(self):
        CT = {'CAO': ct(**CT_BT)}
        S, out = self.chay(CT, [pool('CAO', -0.05, 0.30, nganh=-0.05)])
        self.assertNotIn('CAO', out['hang_cho'], 'giá sát đỉnh, nền lỏng, ngành không ở đáy → không phải chuyện phục hồi')
        self.assertTrue(any('chưa ở vùng thấp' in c for c in S['ma']['CAO']['canh_bao']))

    def test_gia_thap_nhung_nen_long_khong_vao_hang_cho(self):
        CT = {'LONG': ct(**CT_BT)}
        _, out = self.chay(CT, [pool('LONG', -0.40, 0.30)])
        self.assertNotIn('LONG', out['hang_cho'], 'luật 24/10: phải VỪA giá thấp VỪA nền chặt')

    def test_chi_nganh_day_khong_du_vao_hang_cho(self):
        CT = {'NG': ct(**CT_BT)}
        _, out = self.chay(CT, [pool('NG', -0.08, 0.10, nganh=-0.45)])
        self.assertNotIn('NG', out['hang_cho'], 'ngành ở đáy nhưng giá mã chưa ở vùng thấp → không vào')

    def test_cung_so_dieu_kien_thi_nen_chat_hon_doc_truoc(self):
        CT = {'A': ct(**CT_BT), 'B': ct(**CT_BT)}
        _, out = self.chay(CT, [pool('A', -0.3, 0.18), pool('B', -0.3, 0.06)])
        self.assertEqual(out['hang_cho'], ['B', 'A'], 'luật 28/10: nền chặt hơn xếp cao hơn')

    def test_ngan_hang_khong_bi_thiet_vi_dieu_kien_cfo(self):
        CT = {'NH': ct(nhom='ngan_hang', loai='ngan_hang', **CT_BT), 'SX': ct(**dict(CT_BT, tang_lnst_quy_yoy=-0.2))}
        _, out = self.chay(CT, [pool('NH', -0.3, 0.06), pool('SX', -0.3, 0.05)])   # cùng thế nền → so 4 điều kiện
        self.assertEqual(out['hang_cho'][0], 'NH', 'ngân hàng đạt 3/3 điều kiện áp dụng được phải đứng trên mã đạt 3/4')

    def test_tang_truong_cham_lai_bi_bat(self):
        CT = {'CHAM': ct(**dict(CT_BT, tang_lnst_quy_yoy=-0.05, tang_lnst_ttm=0.40))}
        S, _ = self.chay(CT, [pool('CHAM', -0.3, 0.1)])
        self.assertEqual({x['dk']: x['ket_qua'] for x in S['ma']['CHAM']['bon_dk']}[2], 'truot')


class Y4_DinhChuKy(_Moi):
    BSR = dict(CT_BT, lnst_me_ttm=27961, lnst_me_ttm_lui4=2068, lnst_me_ttm_lui8=2994, tang_lnst_ttm=12.5, tang_lnst_quy_yoy=8.9)

    def test_bsr_dinh_chu_ky_la_canh_bao_khong_phai_co_hoi(self):
        CT = {'BSR': ct(**self.BSR)}
        S, _ = self.chay(CT, [pool('BSR', -0.23, 0.157, nganh=-0.30)])
        m = S['ma']['BSR']
        self.assertEqual(m['chu_ky']['vi_tri'], 'dinh')
        self.assertTrue(any('ĐỈNH CHU KỲ' in c for c in m['canh_bao']))
        self.assertFalse(any('vùng đáy chu kỳ' in c for c in m['co_hoi']))

    def test_bsr_cham_catalyst_cao_ma_khong_giai_thich_thi_khong_vao_tam_soat(self):
        CT = {'BSR': ct(**self.BSR)}
        CT.update({f'X{i}': ct(nhom=f'n{i}', **CT_BT) for i in range(4)})
        POOL = [pool('BSR', -0.23, 0.157)] + [pool(f'X{i}', -0.3, 0.1) for i in range(4)]
        self.nop(phieu('BSR', d=(28, 18, 16, 12, 9)), *[phieu(f'X{i}', d=(18, 15, 12, 10, 6)) for i in range(4)])
        _, out = self.chay(CT, POOL)
        k = out['cham']['BSR']
        self.assertEqual(k['thanh_phan']['catalyst'], 15, 'đỉnh chu kỳ không giải thích → catalyst tối đa 15')
        self.assertNotIn('BSR', out['tam_soat5'], 'mã đỉnh chu kỳ chưa giải thích không được chiếm suất Tầm soát')

    def test_dinh_gia_bull_khong_ngoai_suy_dinh(self):
        c = dict(co=True, nhom='san_xuat', loai_bctc='thuong', ky='Q3/26',
                 chi_tieu={k: dict(v=v) for k, v in dict(lnst_me_ttm=27961e9, lnst_me_ttm_lui4=2068e9, lnst_me_ttm_lui8=2994e9,
                                                         von_chu_so_huu=83525e9, roe_ttm=0.405, tang_lnst_ttm=12.5,
                                                         cfo_tren_lnst=0.7).items()})
        dg = self.V.dinh_gia('BSR', dict(price=23.6, mktcap=117000), c, {'san_xuat': 9.28, '_ro': 10})
        eps = dg['kich_ban']['bull']['gia_dinh']['eps_ttm']
        self.assertLessEqual(dg['kich_ban']['bull']['gia_tri'], eps * dg['kich_ban']['bull']['gia_dinh']['pe'] + 1e-6,
                             'kịch bản tốt không được cộng tăng trưởng lên trên lợi nhuận đỉnh')
        self.assertEqual(dg['kich_ban']['bull']['gia_dinh']['g_eps'], 0.0)


class Y5_ChuoiNhanQua(_Moi):
    def test_catalyst_cao_ma_khong_co_chuoi_nhan_qua(self):
        k = self.CH.kiem(phieu('A', chuoi=1), {}, TT_OK, {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['catalyst'], 10)

    def test_catalyst_chi_tien_truoc_thieu_the(self):
        k = self.CH.kiem(phieu('A', can_the_catalyst=True, the_catalyst=dict(chi_truoc='x')), {}, TT_OK, {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['catalyst'], 10)
        k = self.CH.kiem(phieu('A', can_the_catalyst=True, the_catalyst=dict(chi_truoc='x', hoa_von='y', dieu_kien_can='z',
                                                                            dieu_kien_du='w', tien_ve='v')), {}, TT_OK, {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['catalyst'], 25)


class Y6_KhongEpKhongReadyCongCung(_Moi):
    def test_khong_ep_du_va_cong_cung_khong_bi_bu(self):
        CT = {'A': ct(**CT_BT), 'NO': ct(**dict(CT_BT, no_vay_rong_tren_ebitda=9.0))}
        self.nop(phieu('A', d=(10, 10, 8, 8, 5)), phieu('NO', d=(30, 18, 20, 15, 10)))
        _, out = self.chay(CT, [pool('A', -0.3, 0.1), pool('NO', -0.3, 0.1)])
        self.assertNotIn('NO', out['top20'], 'nợ vay ròng/EBITDA 9 → cổng cứng, điểm 93 cũng không bù')
        self.assertEqual(out['top20'], [], 'A chỉ 41 điểm < 50 → Top 20 rỗng, không ép đủ')
        self.assertNotIn('READY', json.dumps(out['tang']))

    def test_phieu_ky_cu_khong_vao_ky_nay(self):
        CT = {'A': ct(**CT_BT)}
        self.nop(phieu('A', ky='2026Q3'))
        _, out = self.chay(CT, [pool('A', -0.3, 0.1)])
        self.assertEqual(out['top20'], [])
        self.assertIn('A', out['hang_cho'], 'phiếu quý trước hết hạn → mã quay lại hàng chờ cho Claude chấm lại')


class Y7_KhongBiaDuKien(_Moi):
    def test_diem_khong_ly_do_bang_chung_bang_0(self):
        p = phieu('A')
        p['diem']['dinh_gia'] = dict(d=20, ly_do='', bang_chung=[])
        self.assertEqual(self.CH.kiem(p, {}, TT_OK, {}, '2026Q4')['thanh_phan']['dinh_gia'], 0)

    def test_bang_chung_khong_vuot_trang_thai_du_lieu(self):
        k = self.CH.kiem(phieu('A', d=(20, 25, 15, 12, 8)), {}, dict(bang_chung='PARTIAL', doi_chieu=0), {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['bang_chung'], 10, 'số API chưa đối chiếu chéo → trần 10/25')
        k = self.CH.kiem(phieu('A', d=(20, 25, 15, 12, 8)), {}, TT_OK, {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['bang_chung'], 14, 'PARTIAL (chưa đọc thuyết minh) → trần 14/25')

    def test_dinh_gia_cao_khi_may_bao_am_phai_co_dinh_gia_rieng(self):
        dg = dict(co=True, kich_ban={'base': {'so_voi_gia': -0.3}})
        self.assertEqual(self.CH.kiem(phieu('A'), {}, TT_OK, dg, '2026Q4')['thanh_phan']['dinh_gia'], 10)
        k = self.CH.kiem(phieu('A', dinh_gia_rieng=dict(phuong_phap='RNAV', gia_dinh='…')), {}, TT_OK, dg, '2026Q4')
        self.assertEqual(k['thanh_phan']['dinh_gia'], 15)

    def test_khong_co_co_hoi_thi_0_va_khong_ghi_dieu_kien_sai_bi_ha(self):
        self.assertEqual(self.CH.kiem(phieu('A', loai_co_hoi='khong_co_co_hoi'), {}, TT_OK, {}, '2026Q4')['diem'], 0)
        self.assertEqual(self.CH.kiem(phieu('A', sai_khi=[]), {}, TT_OK, {}, '2026Q4')['thanh_phan']['chat_luong'], 5)


if __name__ == '__main__':
    unittest.main()


class Y8_NenDuoiItVol(_Moi):
    LK = dict(DONG=dict(gtgd=420.0), VUA=dict(gtgd=15.0), IT=dict(gtgd=30.0), **{f'X{i}': dict(gtgd=50.0 + i) for i in range(40)})

    def _ct(self):
        return {m: ct(**CT_BT) for m in self.LK}

    def test_ma_dong_nguoi_vol_to_xep_sau_ma_nen_duoi_vol_can(self):
        POOL = [pool('DONG', -0.22, 0.06, vol=0.94, vt=0.30), pool('IT', -0.30, 0.10, vol=0.55, vt=0.10),
                pool('VUA', -0.25, 0.08, vol=0.95, vt=0.20)] + [pool(f'X{i}', -0.05, 0.40) for i in range(40)]
        S, out = self.chay(self._ct(), POOL, LK=self.LK)
        self.assertEqual(out['hang_cho'][:3], ['IT', 'VUA', 'DONG'], 'nền dưới + vol cạn + ít người đọc trước mã đông người dù nền chặt hơn')
        self.assertEqual(S['ma']['DONG']['the_nen']['do_dong']['muc'], 'dong')
        self.assertTrue(any('ĐÔNG NGƯỜI' in c for c in S['ma']['DONG']['canh_bao']))
        self.assertEqual(S['ma']['IT']['the_nen']['tran'], 9)

    def test_nen_chat_xep_tren_nen_gan_long_du_vol_can_hon(self):
        LK = dict(CHAT=dict(gtgd=30.0), LONG=dict(gtgd=30.0), **{f'X{i}': dict(gtgd=50.0 + i) for i in range(40)})
        POOL = [pool('CHAT', -0.3, 0.09, vol=0.77, vt=0.02), pool('LONG', -0.3, 0.19, vol=0.65, vt=0.0)] + \
               [pool(f'X{i}', -0.05, 0.40) for i in range(40)]
        _, out = self.chay({m: ct(**CT_BT) for m in LK}, POOL, LK=LK)
        self.assertEqual(out['hang_cho'][:2], ['CHAT', 'LONG'], 'luật 28/10: nền 9% đứng trên nền 19% dù vol của nền 19% cạn hơn')

    def test_dong_nguoi_chan_catalyst_va_thoi_diem_theo_the_nen(self):
        POOL = [pool('DONG', -0.22, 0.06, vol=0.94, vt=0.30)] + [pool(m, -0.05, 0.40) for m in self.LK if m != 'DONG']
        S, _ = self.chay(self._ct(), POOL, LK=self.LK)
        k = self.CH.kiem(phieu('DONG', d=(25, 14, 15, 12, 9)), S['ma']['DONG'], TT_OK, {}, '2026Q4')
        self.assertEqual(k['thanh_phan']['catalyst'], 12, 'nhiều người để ý → khó có sai lệch giá lớn → catalyst ≤ 12')
        self.assertEqual(k['thanh_phan']['thoi_diem'], S['ma']['DONG']['the_nen']['tran'])
        self.assertLess(S['ma']['DONG']['the_nen']['tran'], 6, 'vol 94% + đông người không thể là thời điểm tốt')

    def test_catalyst_yeu_khong_vao_pitch_nho_dinh_gia(self):
        self.nop(phieu('A', d=(11, 14, 20, 12, 8)), phieu('B', d=(14, 14, 12, 12, 8)))
        CT = {'A': ct(**CT_BT), 'B': ct(**CT_BT)}
        _, out = self.chay(CT, [pool('A', -0.3, 0.06, vol=0.5, vt=0.1), pool('B', -0.3, 0.06, vol=0.5, vt=0.1)])
        self.assertIn('A', out['top20'])
        self.assertNotIn('A', out['pitch8'], 'catalyst 11/30 mà định giá 20/20 vẫn không được vào Pitch')
        self.assertIn('B', out['pitch8'])
        self.assertIn('catalyst < 12', out['ly_do_dung']['A'])


class Y9_DoiChieuPhanTich(_Moi):
    """11/12/2026: rổ 150 + đối chiếu trang Phân tích (SPEC anh Sơn 10/12)."""
    def _pt(self, **nhan):
        return {m: (dict(co_bao_cao=True, nhan=n, ten_nhan=n, tiem_nang={'TICH_CUC': 0.3, 'QUAN_SAT': 0.05, 'TIEU_CUC': -0.2}.get(n, 0),
                         cap_nhat='2026-11-01') if n else dict(co_bao_cao=False)) for m, n in nhan.items()}

    def _chay_pt(self, CT, POOL, pt):
        ro = sorted(CT)
        TT = {m: TT_OK for m in ro}
        DG = {m: dict(co=True, kich_ban={'base': {'so_voi_gia': 0.2}}) for m in ro}
        S = self.SG.sang(ro, CT, TT, POOL, None, pt)
        return S, self.P.chay(ro, S, TT, DG, date(2026, 12, 11), {}, {}, pt)

    def test_tam_soat_chi_nhan_bao_cao_khong_tieu_cuc(self):
        ma = ['A', 'B', 'C']
        self.nop(*[phieu(m, ky='2026Q4', d=(20, 14, 12, 12, 8)) for m in ma])
        CT = {m: ct(nhom=f'n{i}', **CT_BT) for i, m in enumerate(ma)}
        POOL = [pool(m, -0.3, 0.06, vol=0.5, vt=0.1) for m in ma]
        _, out = self._chay_pt(CT, POOL, self._pt(A='TICH_CUC', B='TIEU_CUC', C=None))
        self.assertEqual(set(out['pitch8']), set(ma))
        self.assertEqual(out['tam_soat5'], ['A'])
        self.assertIn('TIEU_CUC', out['ly_do_dung']['B'])
        self.assertIn('chưa có báo cáo Phân tích', out['ly_do_dung']['C'])

    def test_khong_doc_duoc_phan_tich_thi_chay_nhu_cu(self):
        self.nop(phieu('A', ky='2026Q4', d=(20, 14, 12, 12, 8)))
        CT = {'A': ct(**CT_BT)}
        _, out = self._chay_pt(CT, [pool('A', -0.3, 0.06, vol=0.5, vt=0.1)], None)
        self.assertEqual(out['tam_soat5'], ['A'])

    def test_dinh_gia_cao_ma_bao_cao_tieu_cuc_bi_chan_va_ghi_venh(self):
        k = self.CH.kiem(phieu('A', d=(20, 14, 16, 12, 8)), {}, TT_OK, {'kich_ban': {'base': {'so_voi_gia': 0.2}}}, '2026Q4',
                         dict(co_bao_cao=True, nhan='TIEU_CUC', tiem_nang=-0.2))
        self.assertEqual(k['thanh_phan']['dinh_gia'], 10)
        import v4.pt as PT
        self.assertTrue(PT.doi_chieu('A', k, dict(co_bao_cao=True, nhan='TIEU_CUC', tiem_nang=-0.2)))
        k2 = self.CH.kiem(phieu('A', d=(20, 14, 16, 12, 8), dinh_gia_rieng=dict(gia_dinh='EPS bình thường hoá')), {}, TT_OK,
                          {'kich_ban': {'base': {'so_voi_gia': 0.2}}}, '2026Q4', dict(co_bao_cao=True, nhan='TIEU_CUC', tiem_nang=-0.2))
        self.assertEqual(k2['thanh_phan']['dinh_gia'], 16, 'có định giá riêng giải thích thì giữ điểm')

    def test_hang_cho_cung_the_nen_doc_bao_cao_tich_cuc_truoc(self):
        CT = {'A': ct(**CT_BT), 'B': ct(**CT_BT)}
        POOL = [pool('A', -0.3, 0.1), pool('B', -0.3, 0.1)]
        S = self.SG.sang(['A', 'B'], CT, {m: TT_OK for m in CT}, POOL, None, self._pt(A='TIEU_CUC', B='TICH_CUC'))
        self.assertEqual(S['hang_cho'], ['B', 'A'])
