# -*- coding: utf-8 -*-
"""CHỈ TIÊU ĐẶC THÙ NGÀNH (industry adapter) — tính từ kho BCTC (NSI V4, 22/11/2026).

Không áp cùng một bộ tỷ số cho mọi doanh nghiệp. Nhóm mô hình kinh tế:
  ngan_hang     NII, NIM (xấp xỉ trên tổng tài sản bình quân), tăng trưởng cho vay/tiền gửi, CASA, nợ xấu (nhóm 3–5),
                nợ nhóm 2, bao phủ nợ xấu (LLR), CIR, chi phí dự phòng / LN trước dự phòng, ROE
  chung_khoan   doanh thu hoạt động, cho vay ký quỹ (nếu có dòng), LN trước thuế, ROE, đòn bẩy (tài sản/vốn)
  bao_hiem      doanh thu, LNST, ROE (Vietcap ít dòng chuẩn — đánh dấu thiếu)
  bat_dong_san  hàng tồn kho (quỹ dự án), người mua trả tiền trước (≈ backlog đã thu), nợ vay ròng / vốn, CFO, biên gộp
  ban_le        tăng trưởng doanh thu, biên gộp, ngày tồn kho, chi phí bán hàng+QLDN / doanh thu
  san_xuat      biên gộp, biên EBITDA, capex, nợ vay ròng / EBITDA, vòng quay tài sản
  cong_nghe     tăng trưởng doanh thu, biên gộp, biên EBIT, doanh thu chưa thực hiện (≈ backlog đã ký nếu có)
  chung         bộ chung cho mọi DN phi tài chính
Chỉ tiêu nào BCTC không có (same-store sales, công suất, sản lượng, presales, backlog hợp đồng…) được liệt kê ở
`can_nguon_ngoai` — KHÔNG tự điền. Mọi số đều kèm kỳ + mã dòng nguồn để truy ngược.
"""
from __future__ import annotations

from . import facts as F

NHOM_THEO_NGANH = {      # tên ngành ICB cấp 2 trên trang (lookup.sector) → nhóm mô hình kinh tế
    'bat_dong_san': ('bất động sản',),
    'cong_nghe': ('công nghệ', 'viễn thông'),
    'ban_le': ('bán lẻ', 'thực phẩm', 'đồ uống', 'hàng cá nhân', 'gia dụng', 'du lịch', 'giải trí', 'truyền thông'),
    'san_xuat': ('tài nguyên', 'dầu khí', 'hóa chất', 'hoá chất', 'điện, nước', 'xây dựng', 'vật liệu', 'công nghiệp', 'ô tô',
                 'phụ tùng'),
}
CAN_NGUON_NGOAI = {
    'ngan_hang': ['NIM chuẩn (cần tài sản sinh lãi bình quân)', 'tỷ lệ LDR/vốn ngắn hạn cho vay trung dài hạn (NHNN)', 'CAR'],
    'chung_khoan': ['thị phần môi giới (HOSE/HNX)', 'dư nợ ký quỹ theo công bố'],
    'bao_hiem': ['tỷ lệ bồi thường', 'tỷ lệ kết hợp'],
    'bat_dong_san': ['pháp lý từng dự án', 'quỹ đất (ha)', 'presales/doanh số bán hàng', 'lịch đáo hạn trái phiếu', 'RNAV'],
    'ban_le': ['same-store sales', 'số cửa hàng / doanh thu mỗi cửa hàng', 'doanh thu/m²'],
    'san_xuat': ['công suất', 'sản lượng', 'giá bán bình quân', 'giá nguyên liệu / spread'],
    'cong_nghe': ['hợp đồng ký mới', 'backlog theo hợp đồng', 'cơ cấu doanh thu theo thị trường', 'nhân sự'],
    'chung': [],
}


def loai_bctc(w: dict) -> str:
    """Theo mã dòng Vietcap: isb* ngân hàng, iss* chứng khoán, isi* bảo hiểm, còn lại DN thường."""
    f = set()
    for key, hang in (w.get('q') or {}).get('kq', {}).items():
        f |= set(hang)
    if any(x.startswith('isb') for x in f):
        return 'ngan_hang'
    if any(x.startswith('iss') for x in f):
        return 'chung_khoan'
    if any(x.startswith('isi') for x in f):
        return 'bao_hiem'
    return 'thuong'


def nhom(loai: str, nganh: str | None) -> str:
    if loai != 'thuong':
        return loai
    n = (nganh or '').lower()
    for k, tu in NHOM_THEO_NGANH.items():
        if any(t in n for t in tu):
            return k
    return 'chung'


class _Doc:
    def __init__(self, w: dict):
        self.w = w
        self.keys = [(m['nam'], m['quy']) for m in w['ky']]
        self.ky = [m['ky'] for m in w['ky']]

    def v(self, bang: str, f: str, i: int = -1):
        if not self.keys or abs(i) > len(self.keys):
            return None
        return (self.w['q'][bang].get(self.keys[i]) or {}).get(f)

    def ttm(self, bang: str, f: str, lui: int = 0):
        n = len(self.keys)
        if n < 4 + lui:
            return None
        xs = [self.v(bang, f, -1 - lui - j) for j in range(4)]
        return None if any(x is None for x in xs) else sum(xs)

    def bq(self, bang: str, f: str, so: int = 5):
        """Bình quân số dư cuối kỳ của `so` quý gần nhất (cho mẫu số tỷ suất TTM)."""
        xs = [self.v(bang, f, -1 - j) for j in range(min(so, len(self.keys)))]
        xs = [x for x in xs if x is not None]
        return sum(xs) / len(xs) if xs else None


def _chia(a, b):
    return None if a is None or b in (None, 0) else a / b


def _tang(a, b):
    return None if a is None or b in (None, 0) or b < 0 else a / b - 1


def chi_tieu(ma: str, nganh: str | None = None) -> dict:
    w = F.mo(ma)
    if not w or not w.get('ky'):
        return dict(ma=ma, co=False, ly_do='chưa có trong kho BCTC')
    d = _Doc(w)
    loai = loai_bctc(w)
    nh = nhom(loai, nganh)
    ct: dict[str, dict] = {}

    def ghi(ten, gia_tri, nguon, don_vi='ty_le', ghi_chu=None):
        if gia_tri is not None:
            ct[ten] = dict(v=round(gia_tri, 6), don_vi=don_vi, ky=d.ky[-1], nguon=nguon, **({'ghi_chu': ghi_chu} if ghi_chu else {}))

    np_ttm = d.ttm('kq', 'isa22') if d.ttm('kq', 'isa22') is not None else d.ttm('kq', 'isa20')
    np_ttm_tr = d.ttm('kq', 'isa22', 4) if d.ttm('kq', 'isa22', 4) is not None else d.ttm('kq', 'isa20', 4)
    eq_bq = d.bq('cd', 'bsa78')
    ghi('lnst_me_ttm', np_ttm, 'kq.isa22 (hoặc isa20) 4 quý', 'dong')
    # TTM của 1 năm và 2 năm trước — để chuẩn hoá lợi nhuận/ROE khi năm gần nhất đột biến (định giá dùng)
    for lui in (4, 8):
        npl = d.ttm('kq', 'isa22', lui) if d.ttm('kq', 'isa22', lui) is not None else d.ttm('kq', 'isa20', lui)
        eql = d.v('cd', 'bsa78', -1 - lui) if len(d.keys) > lui else None
        ghi(f'lnst_me_ttm_lui{lui}', npl, f'kq.isa22 4 quý, lùi {lui} quý', 'dong')
        ghi(f'roe_ttm_lui{lui}', _chia(npl, eql), f'kq.isa22 TTM lùi {lui} quý / cd.bsa78 cuối kỳ đó')
    ghi('tang_lnst_ttm', _tang(np_ttm, np_ttm_tr), 'kq.isa22 TTM so cùng kỳ')
    ghi('roe_ttm', _chia(np_ttm, eq_bq), 'kq.isa22 TTM / cd.bsa78 bình quân 5 quý')
    ghi('von_chu_so_huu', d.v('cd', 'bsa78'), 'cd.bsa78', 'dong')
    # THAY ĐỔI ĐÃ XẢY RA (quý gần nhất so cùng kỳ) — đầu vào "tác động kinh tế" của phễu
    npq = d.v('kq', 'isa22') if d.v('kq', 'isa22') is not None else d.v('kq', 'isa20')
    npq_tr = d.v('kq', 'isa22', -5) if d.v('kq', 'isa22', -5) is not None else d.v('kq', 'isa20', -5)
    ghi('tang_lnst_quy_yoy', _tang(npq, npq_tr), 'kq.isa22 quý gần nhất so cùng kỳ')
    ghi('tong_tai_san', d.v('cd', 'bsa53'), 'cd.bsa53', 'dong')

    if loai == 'ngan_hang':
        nii = d.ttm('kq', 'isb27')
        ghi('thu_nhap_lai_thuan_ttm', nii, 'kq.isb27 4 quý', 'dong')
        ghi('nim_xap_xi', _chia(nii, d.bq('cd', 'bsa53')), 'kq.isb27 TTM / tổng tài sản bình quân (xấp xỉ — không phải tài sản sinh lãi)')
        ghi('cir', _chia(-(d.ttm('kq', 'isb39') or 0) if d.ttm('kq', 'isb39') is not None else None, d.ttm('kq', 'isb38')),
            '−kq.isb39 / kq.isb38 TTM')
        ghi('du_phong_tren_ln_truoc_dp', _chia(-(d.ttm('kq', 'isb41') or 0) if d.ttm('kq', 'isb41') is not None else None, d.ttm('kq', 'isb40')),
            '−kq.isb41 / kq.isb40 TTM')
        ghi('tang_cho_vay_yoy', _tang(d.v('cd', 'bsb103'), d.v('cd', 'bsb103', -5)), 'cd.bsb103 so cùng kỳ')
        ghi('tang_tien_gui_yoy', _tang(d.v('cd', 'bsb113'), d.v('cd', 'bsb113', -5)), 'cd.bsb113 so cùng kỳ')
        tong_no = d.v('tm', 'nob39')
        xau = [d.v('tm', f) for f in ('nob42', 'nob43', 'nob44')]
        if tong_no and all(x is not None for x in xau):
            ghi('no_xau', sum(xau) / tong_no, 'tm.(nob42+nob43+nob44)/nob39')
            ghi('no_nhom_2', _chia(d.v('tm', 'nob41'), tong_no), 'tm.nob41/nob39')
            ghi('bao_phu_no_xau', _chia(-(d.v('cd', 'bsb105') or 0), sum(xau)), '−cd.bsb105 / nợ nhóm 3–5')
        ghi('casa', _chia(d.v('tm', 'nob66'), d.v('tm', 'nob65')), 'tm.nob66 / nob65 (tiền gửi không kỳ hạn / tổng)')
        tn4 = d.v('tm', 'nob39', -5)
        xau4 = [d.v('tm', f, -5) for f in ('nob42', 'nob43', 'nob44')]
        if tong_no and tn4 and all(x is not None for x in xau + xau4):
            ghi('no_xau_thay_doi_yoy', sum(xau) / tong_no - sum(xau4) / tn4, 'nợ xấu nay − cùng kỳ (điểm %)')
    elif loai == 'chung_khoan':
        ghi('doanh_thu_hoat_dong_ttm', d.ttm('kq', 'isa1'), 'kq.isa1 4 quý', 'dong')
        ghi('don_bay_tai_san_von', _chia(d.v('cd', 'bsa53'), d.v('cd', 'bsa78')), 'cd.bsa53 / bsa78')
    elif loai == 'bao_hiem':
        ghi('doanh_thu_ttm', d.ttm('kq', 'isa3'), 'kq.isa3 4 quý', 'dong')
    else:
        dt, dt_tr = d.ttm('kq', 'isa3'), d.ttm('kq', 'isa3', 4)
        gop = d.ttm('kq', 'isa5')
        ebit = None
        if d.ttm('kq', 'isa16') is not None:
            ebit = d.ttm('kq', 'isa16') - (d.ttm('kq', 'isa8') or 0)        # isa8 âm (chi phí lãi vay)
        kh = d.ttm('lc', 'cfa2')
        ebitda = ebit + kh if ebit is not None and kh is not None else None
        vay = (d.v('cd', 'bsa56') or 0) + (d.v('cd', 'bsa71') or 0)
        tien = (d.v('cd', 'bsa2') or 0) + (d.v('cd', 'bsa6') or 0) + (d.v('cd', 'bsb108') or 0)
        cfo = d.ttm('lc', 'cfa18')
        capex = d.ttm('lc', 'cfa19')
        ghi('doanh_thu_ttm', dt, 'kq.isa3 4 quý', 'dong')
        ghi('tang_doanh_thu_ttm', _tang(dt, dt_tr), 'kq.isa3 TTM so cùng kỳ')
        ghi('bien_gop_ttm', _chia(gop, dt), 'kq.isa5 / isa3 TTM')
        bg, bg_tr = _chia(d.v('kq', 'isa5'), d.v('kq', 'isa3')), _chia(d.v('kq', 'isa5', -5), d.v('kq', 'isa3', -5))
        ghi('bien_gop_quy_thay_doi_yoy', bg - bg_tr if bg is not None and bg_tr is not None else None, 'biên gộp quý − cùng kỳ (điểm %)')
        ghi('tang_doanh_thu_quy_yoy', _tang(d.v('kq', 'isa3'), d.v('kq', 'isa3', -5)), 'kq.isa3 quý so cùng kỳ')
        ghi('bien_rong_ttm', _chia(np_ttm, dt), 'kq.isa22 / isa3 TTM')
        ghi('bien_ebitda_ttm', _chia(ebitda, dt), '(LNTT − chi phí lãi vay + khấu hao) / doanh thu, TTM')
        ghi('no_vay', vay, 'cd.bsa56 + bsa71', 'dong')
        ghi('no_vay_rong_tren_von', _chia(vay - tien, d.v('cd', 'bsa78')), '(vay − tiền − đầu tư ngắn hạn − giữ đến đáo hạn) / vốn CSH')
        ghi('no_vay_rong_tren_ebitda', _chia(vay - tien, ebitda), 'nợ vay ròng / EBITDA TTM')
        ghi('bao_phu_lai_vay', _chia(ebit, -(d.ttm('kq', 'isa8') or 0) if d.ttm('kq', 'isa8') else None), 'EBIT / chi phí lãi vay TTM')
        ghi('cfo_ttm', cfo, 'lc.cfa18 4 quý', 'dong')
        ghi('cfo_tren_lnst', _chia(cfo, np_ttm), 'lc.cfa18 / kq.isa22 TTM')
        ghi('capex_ttm', -capex if capex is not None else None, '−lc.cfa19 4 quý', 'dong')
        ghi('fcf_ttm', cfo + capex if cfo is not None and capex is not None else None, 'lc.cfa18 + cfa19 TTM', 'dong')
        if nh == 'bat_dong_san':
            ghi('hang_ton_kho', d.v('cd', 'bsa15'), 'cd.bsa15 (quỹ dự án dở dang, ròng)', 'dong')
            ghi('nguoi_mua_tra_truoc', (d.v('cd', 'bsa58') or 0) + (d.v('cd', 'bsa170') or 0), 'cd.bsa58 + bsa170 (≈ doanh số đã thu chưa ghi nhận)', 'dong')
            ghi('tra_truoc_tren_ton_kho', _chia((d.v('cd', 'bsa58') or 0) + (d.v('cd', 'bsa170') or 0), d.v('cd', 'bsa15')), '(bsa58 + bsa170) / bsa15')
        if nh in ('ban_le', 'san_xuat', 'chung'):
            gv = d.ttm('kq', 'isa4')
            ghi('ngay_ton_kho', _chia(d.bq('cd', 'bsa15'), -gv / 365 if gv else None), 'tồn kho bình quân / (giá vốn TTM / 365)', 'ngay')
        if nh == 'ban_le':
            ghi('chi_phi_ban_hang_qldn_tren_dt', _chia(-((d.ttm('kq', 'isa9') or 0) + (d.ttm('kq', 'isa10') or 0)), dt), '−(isa9 + isa10) / isa3 TTM')
        if nh in ('san_xuat', 'chung'):
            ghi('vong_quay_tai_san', _chia(dt, d.bq('cd', 'bsa53')), 'doanh thu TTM / tổng tài sản bình quân')
        if nh == 'cong_nghe':
            ghi('doanh_thu_chua_thuc_hien', (d.v('cd', 'bsa167') or 0) + (d.v('cd', 'bsa76') or 0), 'cd.bsa167 + bsa76', 'dong')
    return dict(ma=ma, co=True, loai_bctc=loai, nhom=nh, ky=d.ky[-1], so_quy=len(d.ky), chi_tieu=ct,
                can_nguon_ngoai=CAN_NGUON_NGOAI.get(nh, []))
