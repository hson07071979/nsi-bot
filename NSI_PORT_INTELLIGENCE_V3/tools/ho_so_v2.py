# -*- coding: utf-8 -*-
"""Dựng hồ sơ v2 (schema AUDIT_HO_SO §8) cho các mã WATCHLIST — giữ nguyên khóa cũ, thêm bảng số có kỳ/nguồn/trạng thái.

KHÔNG bịa số: mọi số trong `so_lieu` lấy nguyên từ DATA.funda của trang NSI (12 quý) → SECONDARY; văn xuôi cũ chưa đối chiếu
→ gắn SOURCE_PENDING; số tự tính (tổng 4 quý, tỷ lệ) → MODEL_ASSUMPTION? Không: phép cộng/chia số SECONDARY vẫn là SECONDARY,
ghi `cach_tinh`. VERIFIED chỉ khi có BCTC gốc + số trang — phiên này chưa có dòng nào.

Chạy: python3 -I ho_so_v2.py <port-data root> <mission_data.json> <thư mục ra>
"""
import json
import sys
from pathlib import Path

NGUON_NSI = 'N1'


def rj(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def so_lieu(r, asof):
    c, ch = r['co_ban'], r.get('chuoi') or {}
    out, k = [], 0
    q = ch.get('q') or []

    def add(chi_tieu, gia_tri, don_vi, ky, cach_tinh=None):
        nonlocal k
        if gia_tri is None:
            return None
        k += 1
        out.append(dict(id=f'S{k}', chi_tieu=chi_tieu, gia_tri=gia_tri, don_vi=don_vi, ky=ky, nguon=NGUON_NSI,
                        trang_thai='SECONDARY', cach_tinh=cach_tinh, ngay_kiem=None, nguoi_kiem=None))
        return f'S{k}'
    for i in range(max(0, len(q) - 4), len(q)):
        add('Doanh thu thuần quý' if r.get('nhom') in ('san_xuat', 'bds') else
            'Doanh thu quý theo NSI (ngân hàng/CK/BH: định nghĩa cần xác minh — TOI hay thu nhập lãi)', (ch.get('rev') or [None] * len(q))[i], 'tỷ đồng', q[i])
        add('LNST quý', (ch.get('np') or [None] * len(q))[i], 'tỷ đồng', q[i])
        add('LNST so cùng kỳ', (ch.get('ny') or [None] * len(q))[i], '%', q[i])
        add('ROE', (ch.get('roe') or [None] * len(q))[i], '%', q[i])
    ref = {}
    ref['np4'] = add('LNST 4 quý', c.get('np4'), 'tỷ đồng', f'4 quý tới {c.get("quy")}', 'tổng 4 quý LNST')
    ref['np4_yoy'] = add('LNST 4 quý so 4 quý trước', c.get('np4_yoy'), '%', f'4 quý tới {c.get("quy")}', 'tổng 4Q / tổng 4Q trước − 1')
    ref['rev4_yoy'] = add('Doanh thu 4 quý so 4 quý trước', c.get('rev4_yoy'), '%', f'4 quý tới {c.get("quy")}', 'như trên')
    ref['cfo'] = add('Tiền thuần từ HĐKD 12 tháng', c.get('cfo_12t'), 'tỷ đồng', f'12 tháng tới {c.get("quy")} (bot)', None)
    ref['cfo_ln'] = add('Tiền HĐKD / LNST 4 quý', c.get('cfo_tren_ln'), 'lần', f'tới {c.get("quy")}', 'cfo_12t / LNST 4 quý')
    ref['pe'] = add('P/E', c.get('pe'), 'lần', f'giá {asof}, LN tới {c.get("quy")}')
    ref['pb'] = add('P/B', c.get('pb'), 'lần', f'giá {asof}')
    return out, ref


def dung(old, t, r, asof):
    sl, ref = so_lieu(r, asof)
    c = r['co_ban']
    tc = t.get('the_catalyst') or {}
    hs = dict(old or {}, schema=2)
    hs['nguon_ct'] = [dict(id='N1', loai='NSI', ten='Trang Nguyễn Sơn Invest — DATA.funda (12 quý) + DATA.lookup', ky=c.get('quy'),
                           ngay=asof, url_hoac_so_van_ban='nguyensoninvest/index.html#DATA', trang=None),
                      dict(id='N2', loai='MO_HINH', ten='Hồ sơ cũ (văn xuôi) — chưa đối chiếu nguồn gốc', ky=(old or {}).get('quy'),
                           ngay=(old or {}).get('cap_nhat'), url_hoac_so_van_ban=f"port-data:port/ho_so/{r['ma']}.json", trang=None)]
    hs['so_lieu'] = sl
    hs['trang_thai_van_ban'] = dict(lam_gi='SOURCE_PENDING', tien_tu_dau='SOURCE_PENDING', chuoi_gia_tri='SOURCE_PENDING',
                                    vi_mo_xuong='MODEL_ASSUMPTION', vi_mo_nguoc='MODEL_ASSUMPTION',
                                    ghi_chu='Văn xuôi giữ từ hồ sơ cũ; số trong câu chưa có kỳ/nguồn riêng → chưa dùng làm bằng chứng.')
    hs['tai_chinh'] = dict(
        loai_tang_truong=c.get('loai_tang_truong'),
        chat_luong_ln=dict(lai_bat_thuong_4q=c.get('lai_bat_thuong_4q'), ghi_chu='cờ tim của bot; chưa tách lõi từ BCTC'),
        dong_tien=dict(cfo_ttm=ref['cfo'], cfo_tren_ln=ref['cfo_ln']),
        no=dict(no_vay_vcsh='SOURCE_PENDING', trai_phieu_dao_han_12t='SOURCE_PENDING'),
        chi_tieu_nganh_thieu=r['chi_tieu_nganh']['thieu'])
    hs['hanh_trinh'] = [dict(ky=x.get('quy'), su_kien=x.get('noi_dung'), tac_dong=x.get('ket_qua') or 'đang chờ',
                             nguon='luận điểm ' + str(x.get('id'))) for x in r.get('kiem_chung') or []]
    if t.get('ngay_mo'):
        hs['hanh_trinh'].insert(0, dict(ky=t['ngay_mo'], su_kien='mở luận điểm port', tac_dong=t.get('trang_thai'), nguon='luận điểm'))
    hs['catalyst'] = ([dict(id='C1', noi_dung=tc.get('catalyst'), dieu_kien_do=tc.get('dieu_kien_du'),
                            moc_quy=tc.get('moc_quy'), chi_truoc=tc.get('chi_truoc'))] if tc.get('catalyst') else []) + \
        [dict(id=f"C-{x.get('id')}", noi_dung=x.get('noi_dung'), ky_vong_ky=x.get('quy'), dieu_kien_do=
              f"{x.get('chi_tieu')} {x.get('so_sanh')} {x.get('nguong')}") for x in r.get('kiem_chung') or [] if x.get('trang_thai') == 'mo']
    hs['phan_bien'] = [dict(gia_thuyet_nguoc=b, bang_chung=[], xac_suat_dinh_tinh=None) for b in r.get('bear') or []]
    hs['vo_hieu'] = [dict(tin_hieu=t.get('vo_hieu'), chi_tieu=None, nguong=t.get('vo_hieu_gia'))] if t.get('vo_hieu') else []
    hs['review'] = dict(lan_cuoi=t.get('cap_nhat') or t.get('ngay_mo'), ke_tiep=r.get('NEXT_CHECKPOINT'),
                        trang_thai_luan_diem=r['review']['trang_thai'], cau_hoi=r['review']['cau_hoi'])
    thieu = []
    if not hs['vo_hieu']:
        thieu.append('thiếu tín hiệu vô hiệu')
    if not hs['catalyst']:
        thieu.append('thiếu catalyst đo được')
    thieu.append('văn xuôi chưa đối chiếu nguồn gốc (SOURCE_PENDING)')
    thieu.append('chỉ tiêu ngành chưa có: ' + ', '.join(r['chi_tieu_nganh']['thieu'][:4]))
    hs['qa'] = dict(phien_ban=1, trang_thai='NEEDS_EVIDENCE', ly_do=thieu, scanner='ho_so_v2.py + audit_ho_so.py',
                    ngay=asof, nguoi_duyet=None,
                    ghi_chu='Cấu trúc v2 đủ; chưa QA_PASS vì chưa có số VERIFIED và văn xuôi chưa đối chiếu.')
    return hs


def main(argv):
    root, md, out = Path(argv[1]), rj(argv[2]), Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    asof = md.get('asof')
    tom = []
    for r in md['intel']['watchlist']:
        old = rj(root / 'port' / 'ho_so' / f"{r['ma']}.json")
        t = rj(root / 'port' / 'luan_diem' / f"{r['ma']}.json") or {}
        hs = dung(old, t, r, asof)
        (out / f"{r['ma']}.json").write_text(json.dumps(hs, ensure_ascii=False, indent=1), encoding='utf-8')
        tom.append(dict(ma=r['ma'], so_lieu=len(hs['so_lieu']), catalyst=len(hs['catalyst']), vo_hieu=len(hs['vo_hieu']),
                        qa=hs['qa']['trang_thai']))
    print(json.dumps(tom, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
