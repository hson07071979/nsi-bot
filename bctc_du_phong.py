# -*- coding: utf-8 -*-
"""BCTC QUÝ KHÔNG ĐƯỢC PHỤ THUỘC MỘT NGUỒN (24/12/2026). Chạy SAU fetch_funda.py + fetch_ngay_cong_bo.py, dù hai bước đó hỏng hay không.

Ba tình huống:
  A. Vietcap chết cả đêm        -> bản đêm trước (cache) làm gốc. Hỏi VNDIRECT / FireAnt từng mã: đã có quý mới hơn chưa?
                                   Chưa có -> số đang dùng VẪN LÀ số mới nhất, xác nhận, không tính là cũ. Có -> dựng quý đó.
  B. Vietcap sống, thiếu vài mã -> chỉ hỏi các mã đang phải mượn số đêm trước.
  C. Vietcap ra CHẬM trong mùa báo cáo: Vietstock/CafeF đã đăng BCTC quý mới >= CHAM_NGAY ngày mà Vietcap chưa có -> dựng từ nguồn dự phòng.

Quý dựng từ nguồn dự phòng chỉ được nhận khi (1) ánh xạ chỉ tiêu tự học khớp số Vietcap ở >= 4 quý trước (nguon_dp/bctc.py) và
(2) lợi nhuận quý mới khớp với một nguồn THỨ HAI. Lệch nhau -> không nhận, ghi vào danh sách cần xem tay.
Vietcap có quý đó rồi thì đêm sau số Vietcap tự thay (fetch_funda.py cào mới hoàn toàn).
"""
import datetime as dt, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from nguon_dp import bctc as B

F, AGE = 'data/funda_raw2.json', 'data/funda_age.json'
CHAM_NGAY = 2
MAX_DEM_CHUA_RO = 3        # số đêm liên tiếp tối đa một mã không nguồn nào xác nhận được
KHOA = 'data/bctc_khoa_mua.json'      # manual.py đọc: các mã này không có lệnh MUA mới


def quy(k):
    return f'{k[0]}Q{k[1]}'


def cuoi(vc):
    I = B.dong(vc, 'is')
    return max(I) if I else None


def da_dang(nf, sau, hom, cham=CHAM_NGAY):
    """Quý mới nhất mà Vietstock hoặc CafeF đã đăng >= `cham` ngày, mới hơn quý `sau`."""
    ra = []
    for ng in ('vs', 'cf'):
        for k, v in ((nf or {}).get(ng) or {}).items():
            try:
                ky = (int(k[:4]), int(k[5:])); d = dt.date.fromisoformat(str(v)[:10])
            except Exception:
                continue
            if ky > sau and ky[1] in (1, 2, 3, 4) and (hom - d).days >= cham and d > dt.date(ky[0], ky[1] * 3, 28):
                ra.append(ky)
    return max(ra) if ra else None


def loi_nhuan(rec):
    return rec.get('isa22') or rec.get('isa20')


def dung_quy(sym, vc, sau, hom):
    """-> dict(kq='moi'|'khong_co'|'lech'|'khong_ro', ...)"""
    X = {'VNDIRECT': B.vndirect(sym), 'FireAnt': B.fireant(sym)}
    song = {t: x for t, x in X.items() if x and x['ky']}
    if sau >= B.quy_cuoi(hom) and not any(k > sau for x in song.values() for k in x['ky']):
        return dict(kq='khong_co')          # quý đang giữ là quý cuối cùng đã kết thúc: chưa thể có BCTC mới hơn, nguồn chết cũng không sao
    if not song:
        return dict(kq='khong_ro', ly='VNDIRECT và FireAnt đều không trả lời')
    han = B.quy_cuoi(hom)
    co = {t: sorted(k for k in x['ky'] if sau < k <= han) for t, x in song.items()}
    if not any(co.values()):
        # chỉ xác nhận "chưa có quý mới" khi nguồn thật sự có quý ta đang giữ
        return dict(kq='khong_co') if any(sau in x['ky'] for x in song.values()) else dict(kq='khong_ro', ly='nguồn dự phòng không có cả quý đang dùng')
    ky = min(k for v in co.values() for k in v)       # nối lần lượt, quý sớm nhất trước
    ghi, dung = [], {}
    for t, x in song.items():
        if ky in co[t]:
            r, g = B.dich(vc, x, ky)
            ghi.append(f'{t}: {g}')
            if r:
                dung[t] = r
    if not dung:
        return dict(kq='khong_ro', ky=ky, ly='; '.join(ghi))
    chinh = next(t for t in ('VNDIRECT', 'FireAnt') if t in dung)
    ln = loi_nhuan(dung[chinh]['is'])
    khac = {t: loi_nhuan(r['is']) for t, r in dung.items() if t != chinh}
    cf = B.cafef(sym, ky)
    khop = [t for t, v in khac.items() if v and abs(v / ln - 1) < 0.01]
    if cf and any(abs(v / ln - 1) < 0.01 for v in cf):
        khop.append('CafeF')
    if not khop:
        if khac or cf:
            return dict(kq='lech', ky=ky, ly=f'{chinh} {ln/1e9:.1f} tỷ; khác: {[(t, round(v/1e9, 1)) for t, v in khac.items() if v]} CafeF {[round(v/1e9, 1) for v in cf or []]}')
        return dict(kq='khong_ro', ky=ky, ly=f'chỉ {chinh} có quý này, chờ nguồn thứ hai')
    rec = dung[chinh]
    if rec['cf'] is None:       # thiếu LCTT ở nguồn chính thì lấy ở nguồn kia, đã qua cùng phép kiểm
        rec['cf'] = next((r['cf'] for r in dung.values() if r['cf']), None)
    for p in ('is', 'cf'):
        if rec[p]:
            rec[p]['publicDate'] = rec[p].get('publicDate') or hom.isoformat()
            rec[p]['nguon_du_phong'] = f'{chinh} + {"/".join(khop)}'
    return dict(kq='moi', ky=ky, rec=rec, nguon=chinh, khop=khop, ghi='; '.join(ghi))


def chay(hom=None):
    hom = hom or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=7)).date()
    vc_hong = os.environ.get('VIETCAP_KQ', 'success') != 'success'
    if not os.path.exists(F):
        sys.exit('HỎNG: Vietcap không trả lời và không có bản BCTC đêm trước — không có gì để dùng.')
    raw = json.load(open(F, encoding='utf-8'))
    import bctc_lich_su
    print('BCTC cũ giữ lại:', bctc_lich_su.bu(raw), 'dòng', flush=True)      # cache đêm trước có thể đã mất năm 2018
    doc = lambda f: json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    tuoi, nf, uni = doc(AGE), doc('data/ngay_cong_bo.json'), set(json.load(open('data/universe.json')))
    ma = {s: d for s, d in raw.items() if s in uni and cuoi(d)}
    viec = {}
    for s, d in ma.items():
        if vc_hong:
            viec[s] = 'Vietcap hỏng'
        elif tuoi.get(s):
            viec[s] = 'đang mượn số đêm trước'
        else:
            k = da_dang(nf.get(s), cuoi(d), hom)
            if k:
                viec[s] = f'Vietcap chưa có {quy(k)}'
    print(f'Vietcap đêm nay: {"HỎNG" if vc_hong else "chạy được"} · {len(ma)} mã · cần hỏi nguồn dự phòng: {len(viec)}', flush=True)
    kq = {}
    if viec:
        with ThreadPoolExecutor(4) as p:
            for i, (s, r) in enumerate(zip(viec, p.map(lambda s: _im(s, raw[s], cuoi(raw[s]), hom), viec))):
                kq[s] = r
                if i % 100 == 0: print(' ', i, s, r['kq'], flush=True)
    moi, chua, lech = {}, [], []
    for s, r in kq.items():
        if r['kq'] == 'moi':
            for p in ('is', 'cf'):
                if r['rec'][p]:
                    raw[s][p] = [x for x in raw[s].get(p) or [] if (x.get('yearReport'), x.get('lengthReport')) != r['ky']] + [r['rec'][p]]
            moi[s] = f"{quy(r['ky'])} từ {r['nguon']} (khớp {'/'.join(r['khop'])})"; tuoi.pop(s, None)
        elif r['kq'] == 'khong_co':
            tuoi.pop(s, None)                       # số đang giữ vẫn là số mới nhất
        else:
            if vc_hong or tuoi.get(s):
                tuoi[s] = int(tuoi.get(s, 0)) + (1 if vc_hong else 0); chua.append(s)
            if r['kq'] == 'lech':
                lech.append(f"{s} {quy(r['ky'])}: {r['ly']}")
    qua = [s for s in chua if tuoi.get(s, 0) > MAX_DEM_CHUA_RO]
    print(f'dựng quý mới: {len(moi)} mã {dict(list(moi.items())[:12])}\nxác nhận chưa có quý mới: {sum(1 for r in kq.values() if r["kq"] == "khong_co")}'
          f'\nchưa rõ: {len(chua)} (quá {MAX_DEM_CHUA_RO} đêm: {len(qua)}) · hai nguồn lệch nhau: {lech[:10]}')
    for s in chua[:15]: print('   ', s, kq[s].get('ly'))
    from nguon_dp.chung import LOI, bao
    import data_health as DH
    json.dump(sorted(qua) if vc_hong else [], open(KHOA, 'w'))
    if vc_hong:
        # Luồng QUÝ hỏng không được kéo chết luồng NGÀY (24/12/2026): giá vẫn chạy, chỉ khoá lệnh MUA mới ở mã chưa biết đã có quý mới chưa.
        khoa = sorted(qua)
        DH.put('vietcap', dict(source='VNDIRECT + FireAnt + CafeF (DỰ PHÒNG — Vietcap không trả lời)', status='OK', khoa_mua=khoa, expected=len(uni), received=len(ma),
                               coverage=round(1 - len(chua) / max(1, len(ma)), 4), missing_is=0, missing_cf=0, stale=len(chua), stale_sample={s: tuoi[s] for s in chua[:40]},
                               last_error='Vietcap hỏng lượt này', quy_moi=moi, lech=lech[:20]))
        bao('BCTC đang chạy bằng nguồn dự phòng', f'Vietcap không trả lời. {len(moi)} mã có quý mới lấy từ VNDIRECT/FireAnt, {len(chua)} mã chưa xác nhận được.')
        if khoa:
            bao('BCTC: khoá mua mới một số mã', f'{len(khoa)} mã không nguồn nào xác nhận được quá {MAX_DEM_CHUA_RO} đêm: {" ".join(khoa[:30])}. Giá và luật bán vẫn chạy; nguồn sống lại thì tự mở.')
    else:
        DH.put('bctc_du_phong', dict(source='VNDIRECT + FireAnt + CafeF', status='OK', coverage=None, hoi=len(viec), quy_moi=moi, lech=lech[:20], chua_ro=chua[:40],
                                     last_error=(LOI.most_common(1) or [(None,)])[0][0]))
        if len(moi) >= 5:
            print(f'::notice::Vietcap ra chậm: {len(moi)} mã dùng quý mới từ nguồn dự phòng')
    if lech:
        bao('BCTC: hai nguồn báo số khác nhau', ' | '.join(lech[:8]) + ' — chưa dùng quý này, cần xem tay.')
    thieu = bctc_lich_su.thieu_nam(raw, hom.year - 2)
    if thieu:       # chỉ báo, không chặn: trang đứng thì chuông phiên sau cũng đứng
        bao('BCTC cũ bị hụt, số backtest sẽ lệch', ' · '.join(f'năm {y} chỉ còn {n} mã' for y, n in thieu.items()))
    for f, x in ((F, raw), (AGE, tuoi)):
        json.dump(x, open(f + '.tmp', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f + '.tmp', f)
    return kq


def _im(s, d, sau, hom):
    try:
        return dung_quy(s, d, sau, hom)
    except Exception as e:
        return dict(kq='khong_ro', ly=f'{type(e).__name__}: {e}')


if __name__ == '__main__':
    chay()
