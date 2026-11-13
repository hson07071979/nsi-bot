# -*- coding: utf-8 -*-
"""AI Learning Curve của Lọc port — CHỈ từ sổ thật, không có dữ liệu minh họa (12/11/2026).

Ba lớp, tách bạch:
  1. QUAN SÁT NGOÀI MẪU (forward, live): sổ nhận định hằng ngày (state/so_nhan_dinh/*.json, chấm 5/20/60 phiên),
     sổ dự đoán 4 nguồn (state/so_du_doan.json, 20/60/120), sổ intel (state/so_intel.json, 20/60/120/250, trừ phí).
     IC theo ngày = tương quan hạng giữa điểm hôm đó và mức hơn VN-Index sau n phiên. Chỉ ngày đủ ≥ 10 mã đã chấm.
  2. CHẠY LÙI ĐI TIẾN (walk-forward theo năm, đã có sẵn trong hệ): nhận định (nhan_dinh.hoc), thang pool
     (state/pool_hoc.json), lọc quý (state/loc_quy_lui.json). Đây là backtest — dán nhãn rõ, KHÔNG gộp với lớp 1.
  3. SỔ MÔ HÌNH: champion hiện tại, lịch sử đổi (state/lich_su_trong_so_tu_hoc.json), challenger gần nhất, cách
     rollback; hiệu quả trước/sau mỗi lần đổi đo trên sổ live (chỉ khi đủ mẫu).
Không tuyên bố "máy giỏi lên" nếu mẫu chưa đủ: mỗi số kèm số mẫu, khoảng tin cậy và nhãn ĐỦ MẪU / CHƯA ĐỦ MẪU.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

MIN_NGAY_IC = 10        # số ngày có IC tối thiểu trước khi ra kết luận
MIN_MA_NGAY = 10        # số mã đã chấm tối thiểu trong một ngày để tính IC ngày đó
PHI = 0.40


def _rj(p: Path, d):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return d


def _hang(a):
    o = sorted(range(len(a)), key=lambda i: a[i])
    r = [0.0] * len(a)
    i = 0
    while i < len(o):                 # hạng trung bình cho giá trị bằng nhau
        j = i
        while j + 1 < len(o) and a[o[j + 1]] == a[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 3:
        return None
    hx, hy = _hang(x), _hang(y)
    mx, my = sum(hx) / len(hx), sum(hy) / len(hy)
    sx = math.sqrt(sum((a - mx) ** 2 for a in hx))
    sy = math.sqrt(sum((b - my) ** 2 for b in hy))
    if sx == 0 or sy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(hx, hy)) / (sx * sy)


def _tk(xs):
    n = len(xs)
    if not n:
        return dict(n=0, tb=None, sd=None, t=None, ci95=None)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else None
    se = sd / math.sqrt(n) if sd else None
    return dict(n=n, tb=round(m, 4), sd=None if sd is None else round(sd, 4),
                t=None if not se else round(m / se, 2),
                ci95=None if not se else [round(m - 1.96 * se, 4), round(m + 1.96 * se, 4)])


def wilson(k, n, z=1.96):
    if n <= 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - s) / d * 100, 1), round((c + s) / d * 100, 1)]


# ---------------------------------------------------------------- 1. sổ nhận định (forward)
def doc_so_nd(state: Path) -> list[dict]:
    out = []
    for f in sorted((state / 'so_nhan_dinh').glob('*.json')):
        out += _rj(f, [])
    return out


def ic_theo_ngay(so: list[dict], n: int) -> list[dict]:
    by = {}
    for r in so:
        if r.get(f'vuot_{n}') is not None and r.get('diem') is not None:
            by.setdefault(r['ngay'], []).append(r)
    out = []
    for d in sorted(by):
        xs = by[d]
        if len(xs) < MIN_MA_NGAY:
            continue
        ic = spearman([r['diem'] for r in xs], [r[f'vuot_{n}'] for r in xs])
        if ic is None:
            continue
        xs2 = sorted(xs, key=lambda r: r['diem'])
        q = max(1, len(xs2) * 3 // 10)
        top = [r[f'vuot_{n}'] for r in xs2[-q:]]
        bot = [r[f'vuot_{n}'] for r in xs2[:q]]
        dung = sum(1 for r in xs if r.get(f'kq_{n}') == 'ĐÚNG')
        out.append(dict(ngay=d, n_ma=len(xs), ic=round(ic, 4), top30_vuot=round(sum(top) / len(top), 2),
                        top30_vuot_sau_phi=round(sum(top) / len(top) - PHI, 2),
                        chenh_top_day=round(sum(top) / len(top) - sum(bot) / len(bot), 2),
                        dung_pct=round(dung / len(xs) * 100, 1),
                        mo_hinh=max({r.get('trong_so') for r in xs}, key=lambda m: sum(1 for r in xs if r.get('trong_so') == m))))
    return out


def rolling(xs: list[dict], k: str, w: int = 10) -> list[dict]:
    out = []
    for i in range(len(xs)):
        cua = [x[k] for x in xs[max(0, i - w + 1):i + 1]]
        out.append(dict(ngay=xs[i]['ngay'], gia_tri=round(sum(cua) / len(cua), 4), cua_so=len(cua)))
    return out


def theo_mo_hinh(daily: list[dict]) -> list[dict]:
    g = {}
    for x in daily:
        g.setdefault(x['mo_hinh'], []).append(x)
    out = []
    for m, xs in g.items():
        st = _tk([x['ic'] for x in xs])
        out.append(dict(mo_hinh=m, tu=xs[0]['ngay'], den=xs[-1]['ngay'], so_ngay=len(xs), ic=st,
                        top30_sau_phi=_tk([x['top30_vuot_sau_phi'] for x in xs]),
                        ket_luan=('ĐỦ MẪU' if len(xs) >= MIN_NGAY_IC else f'CHƯA ĐỦ MẪU ({len(xs)}/{MIN_NGAY_IC} ngày)')))
    return sorted(out, key=lambda x: x['tu'])


# ---------------------------------------------------------------- 2. sổ dự đoán 4 nguồn (forward)
def du_doan(state: Path) -> dict:
    so = _rj(state / 'so_du_doan.json', [])
    out = {}
    for ng in ('port', 'bot', 'tin', 'daily'):
        rows = [r for r in so if r.get('nguon') == ng]
        o = dict(so_dong=len(rows))
        for n in (20, 60, 120):
            xs = [r for r in rows if r.get(f'dung_{n}p') is not None]
            k = sum(1 for r in xs if r[f'dung_{n}p'])
            al = [r[f'vuot_{n}p'] * (1 if r['chieu'] > 0 else -1) for r in xs]
            o[f'{n}p'] = dict(da_cham=len(xs), dung=k, ty_le=round(k / len(xs) * 100, 1) if xs else None,
                              ci95=wilson(k, len(xs)), alpha=_tk(al),
                              ket_luan='ĐỦ MẪU' if len(xs) >= 30 else f'CHƯA ĐỦ MẪU ({len(xs)}/30)')
        out[ng] = o
    return out


# ---------------------------------------------------------------- 3. chạy lùi (đã có) + sổ mô hình
def chay_lui(state: Path, hoc_nd: dict | None) -> dict:
    out = {}
    if hoc_nd and hoc_nd.get('theo_nam'):
        out['nhan_dinh'] = dict(
            loai='walk-forward theo năm (backtest, ~170 mã đang thanh khoản → thiên lệch sống sót)',
            theo_nam=[dict(nam=b['nam'], mau_luyen=b.get('mau_luyen'),
                           dang_dung_ic=((b.get('dang_dung') or {}).get(20) or (b.get('dang_dung') or {}).get('20') or {}).get('ic'),
                           mo_hinh_ic=((b.get('mo_hinh') or {}).get(20) or (b.get('mo_hinh') or {}).get('20') or {}).get('ic'))
                      for b in hoc_nd['theo_nam']],
            ket_luan=hoc_nd.get('ket_luan'), t=hoc_nd.get('t'))
    ph = _rj(state / 'pool_hoc.json', {})
    if ph:
        out['pool'] = dict(loai='walk-forward theo năm (backtest), nhãn hơn VN-Index 60 phiên',
                           theo_nam=[dict(nam=b['nam'], dang_dung_ic=b['dang_dung'].get('ic'), mo_hinh_ic=b['mo_hinh'].get('ic'),
                                          dang_dung_top_hon=b['dang_dung'].get('top_hon'), mau=b['dang_dung'].get('mau'))
                                     for b in ph.get('theo_nam') or []],
                           ic_cu=ph.get('ic_cu'), ic_moi=ph.get('ic_moi'), t=ph.get('t'),
                           ket_luan=ph.get('ket_luan'), so_mau=ph.get('so_mau'),
                           canh_bao=('THANG POOL ĐANG DÙNG CÓ IC ÂM NGOÀI MẪU' if (ph.get('ic_cu') or 0) < 0 else None))
    lq = _rj(state / 'loc_quy_lui.json', {})
    if lq:
        k60 = (lq.get('ket') or {}).get('60p') or {}
        out['loc_quy'] = dict(loai='chạy lùi theo đợt quý 2019→nay (backtest)', so_mau=lq.get('so_mau'),
                              ky={k: dict(ic_diem=(v.get('ic') or {}).get('diem'), ic_dinh_gia=(v.get('ic') or {}).get('dinh_gia'),
                                          top_hon_ca_ro=v.get('top_hon_ca_ro'))
                                  for k, v in (lq.get('ket') or {}).items()},
                              theo_nam_60p=k60.get('top_hon_ca_ro_theo_nam'), ghi_chu=lq.get('ghi_chu'))
    return out


def so_mo_hinh(state: Path, champion: dict | None, daily_ic: list[dict]) -> dict:
    ls = _rj(state / 'lich_su_trong_so_tu_hoc.json', [])
    doi = []
    for x in ls:
        ngay = x.get('ngay_ap')
        if not ngay:                      # dòng lịch sử thiếu ngày áp: không so trước/sau được, bỏ qua thay vì làm hỏng cả trang
            continue
        truoc = [d['ic'] for d in daily_ic if d['ngay'] < ngay]
        sau = [d['ic'] for d in daily_ic if d['ngay'] >= ngay]
        doi.append(dict(ngay=ngay, cu=(x.get('cu') or {}).get('ten'), moi=(x.get('moi') or {}).get('ten'),
                        bang_chung=x.get('bang_chung'), ly_do=(x.get('ly_do') or '').split('\n')[0],
                        live_truoc=_tk(truoc), live_sau=_tk(sau),
                        danh_gia_sau_doi=('CHƯA ĐỦ MẪU — chưa nói được lần đổi có cải thiện hay không'
                                          if len(sau) < MIN_NGAY_IC or len(truoc) < MIN_NGAY_IC else
                                          ('SAU ĐỔI TỐT HƠN' if sum(sau) / len(sau) > sum(truoc) / len(truoc) else 'SAU ĐỔI KHÔNG TỐT HƠN'))))
    return dict(champion=(champion or {}).get('ten'), champion_tu=(champion or {}).get('ngay_ap'), lich_su_doi=doi,
                rollback='Xóa port/state/trong_so_tu_hoc.json trên port-data (về port/trong_so.json hoặc v1), hoặc ghi lại '
                         'bộ "cu" trong lich_su_trong_so_tu_hoc.json vào file đó. Thang pool: xóa state/thang_pool.json.',
                gate='qua bài thi: thắng ≥ 2/3 số năm chưa thấy + IC TB cao hơn và dương + t ≥ 2; cách lần đổi trước ≥ 28 ngày')


def drift(state: Path, so_nd: list[dict]) -> list[dict]:
    """Lệch phân phối đặc trưng hôm nay so với thống kê mẫu chạy lùi (z của trung bình). |z| ≥ 1 → cảnh báo."""
    tk = _rj(state / 'thong_ke_dac_trung.json', {})
    if not tk or not so_nd:
        return []
    d = max(r['ngay'] for r in so_nd)
    rows = [r for r in so_nd if r['ngay'] == d and r.get('f')]
    out = []
    for k, (m, s) in tk.items():
        xs = [r['f'][k] for r in rows if r['f'].get(k) is not None]
        if len(xs) < 10 or not s:
            continue
        mu = sum(xs) / len(xs)
        z = (mu - m) / s
        out.append(dict(dac_trung=k, ngay=d, n=len(xs), tb_hom_nay=round(mu, 4), tb_chay_lui=round(m, 4),
                        z=round(z, 2), canh_bao=abs(z) >= 1.0))
    return sorted(out, key=lambda x: -abs(x['z']))


def doi_chieu_gia_tho(so: list[dict], gia: dict, bang, moc=(20, 60, 120), nguong: float = 2.0) -> dict:
    """14/11/2026 (P1-L7, CHỈ ĐO — không sửa sổ): các sổ cũ (dự đoán, bất đồng) chấm bằng ảnh chụp giá thô `state/gia.json`.
    Hàm này chấm lại CÙNG các dòng bằng giá điều chỉnh trên lịch giao dịch thật và báo mức lệch, để quyết có chấm lại lịch sử không.
    Mỗi dòng cần `ma`, `ngay`, và `chieu` (hoặc `chieu_port`) nếu muốn đếm số dòng đổi đúng/sai. Không có `bang` → trả lý do."""
    if bang is None:
        return dict(co=False, ly_do='lượt chạy không có bảng giá điều chỉnh (port_gia.npz)')
    v = gia.get('VNINDEX') or {}
    out = dict(co=True, nguong_lech=nguong, ky=[])
    for n in moc:
        ss, lech_lon, doi_dau, thieu_phien, vd = 0, 0, 0, 0, []
        for r in so or []:
            a, i = bang.c.get(r.get('ma')), bang.pos.get(r.get('ngay'))
            s0 = gia.get(r.get('ma')) or {}
            ps = [(d, p) for d, p in sorted(s0.items()) if d > str(r.get('ngay')) and d in v]
            p0, v0 = s0.get(r.get('ngay')), v.get(r.get('ngay'))
            if a is None or i is None or i + n >= len(bang.lich) or not (a[i] > 0 and a[i + n] > 0) or not (p0 and v0) or len(ps) < n:
                continue
            d, p = ps[n - 1]
            tho = ((p / p0) / (v[d] / v0) - 1) * 100
            dc = float((a[i + n] / a[i]) / (bang.vni[i + n] / bang.vni[i]) - 1) * 100
            ss += 1
            if d != bang.lich[i + n]:
                thieu_phien += 1                      # "phiên thứ n" theo ảnh chụp không phải phiên thứ n thật
            if abs(tho - dc) > nguong:
                lech_lon += 1
                if len(vd) < 5:
                    vd.append(dict(ma=r.get('ma'), ngay=r.get('ngay'), gia_tho=round(tho, 2), dieu_chinh=round(dc, 2),
                                   ngay_tho=d, ngay_that=bang.lich[i + n]))
            ch = r.get('chieu') if r.get('chieu') is not None else r.get('chieu_port')
            if ch and (tho * ch > 0) != (dc * ch > 0):
                doi_dau += 1
        out['ky'].append(dict(ky=n, so_sanh_duoc=ss, lech_qua_nguong=lech_lon, doi_ket_luan_dung_sai=doi_dau,
                              sai_phien_thu_n=thieu_phien, vi_du=vd))
    return out


def chay(state: Path, hoc_nd: dict | None, champion: dict | None, intel_so: list[dict] | None = None, gia: dict | None = None, bang=None) -> dict:
    so = doc_so_nd(state)
    ky = {}
    for n in (5, 20, 60):
        daily = ic_theo_ngay(so, n)
        ky[f'{n}p'] = dict(theo_ngay=daily, rolling_ic=rolling(daily, 'ic'), tong=_tk([d['ic'] for d in daily]),
                           top30_sau_phi=_tk([d['top30_vuot_sau_phi'] for d in daily]), theo_mo_hinh=theo_mo_hinh(daily),
                           ket_luan=('ĐỦ MẪU' if len(daily) >= MIN_NGAY_IC else f'CHƯA ĐỦ MẪU ({len(daily)}/{MIN_NGAY_IC} ngày đã chấm)'))
    intel = []
    # 12/11: tách theo công thức xếp hạng (A cũ / B từ 12/11) — không gộp hai mô hình vào một đường học.
    # Dòng cũ không có trường công thức = A (lúc đó chỉ có A).
    theo_ct = {}
    for r in intel_so or []:
        theo_ct.setdefault(r.get('cong_thuc_uu_tien') or 'A', []).append(r)
    for ct in sorted(theo_ct):
        rs = theo_ct[ct]
        for n in (20, 60, 120, 250):
            xs = [r[f'vuot_{n}'] for r in rs if r.get(f'vuot_{n}') is not None]
            tho = sum(1 for r in rs if r.get(f'vuot_{n}') is not None and 'thô' in str(r.get('nguon_cham') or ''))
            intel.append(dict(cong_thuc_uu_tien=ct, tu=min(r['ngay'] for r in rs), den=max(r['ngay'] for r in rs),
                              ky=n, mau=len(xs), vuot_sau_phi=_tk(xs), cham_bang_gia_tho=tho,
                              ket_luan='ĐỦ MẪU' if len(xs) >= 30 else f'CHƯA ĐỦ MẪU ({len(xs)}/30)'))
    lech = {}
    if gia is not None:
        for ten in ('so_du_doan', 'so_bat_dong'):
            try:
                lech[ten] = doi_chieu_gia_tho(_rj(state / f'{ten}.json', []), gia, bang)
            except Exception as e:  # noqa: BLE001 — phép đo phụ, không được làm hỏng khối learning
                lech[ten] = dict(co=False, ly_do=repr(e)[:160])
    return dict(
        doi_chieu_gia_tho=lech,
        nguyen_tac='Chỉ số thật từ sổ; chưa đủ mẫu thì ghi CHƯA ĐỦ MẪU, không vẽ đường giả lập.',
        live=dict(nhan_dinh=ky, du_doan_4_nguon=du_doan(state), intel=intel,
                  so_dong_nhan_dinh=len(so), tu=min((r['ngay'] for r in so), default=None),
                  den=max((r['ngay'] for r in so), default=None)),
        chay_lui=chay_lui(state, hoc_nd), so_mo_hinh=so_mo_hinh(state, champion, ky['5p']['theo_ngay']),
        drift=drift(state, so),
        kiem_tra=dict(
            leakage='Chạy lùi chỉ dùng BCTC có avail ≤ ngày mẫu (nhan_dinh.funda_luc/dac_trung); nhãn bỏ phần chồng năm thử '
                    '(n × 1,5 ngày). Sổ live chỉ chấm khi đủ n phiên đã chụp.',
                    survivorship='Vũ trụ chạy lùi = mã đang thanh khoản hôm nay trong port_gia.npz → thiên lệch sống sót (đã ghi '
                                 'trong loc_quy_lui.ghi_chu). CHƯA SỬA: cần danh sách mã hủy niêm yết theo ngày.',
            overfit='Champion nhận định được đánh giá lại trên chính dữ liệu đã luyện (in-sample) khi so với challenger → '
                    'thiên về giữ champion; ghi nhận trong AUDIT P1-L3.'))
