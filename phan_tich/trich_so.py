# -*- coding: utf-8 -*-
"""Trích số liệu cho báo cáo Phân tích (công cụ lúc viết, không chạy trong daily).
python phan_tich/trich_so.py <thư mục facts V4> MÃ [MÃ ...]
-> phan_tich/mo_hinh/so_lieu/<MÃ>.json: 8 quý gần nhất (tỷ đồng), vốn chủ, nợ vay, CFO,
   giá/vốn hóa/số CP từ data/fa.npz, lịch sử P/E và P/B cuối tháng.
Ảnh chụp cố định để báo cáo không lệch khi kho facts cập nhật; làm lại mỗi quý."""
import json, os, sys
import numpy as np

T = 1e9
KQ = dict(dt='isa3', lg='isa5', bh='isa9', ql='isa10', lntt='isa16', lnm='isa22',
          nii='isb27', phi='isb30', toi='isb38', cp='isb39', ppop='isb40', dp='isb41')
CD = dict(vcsh='bsa78', vay_ngan='bsa56', vay_dai='bsa71', tien='bsa2', dtnh='bsa5')
LC = dict(cfo='cfa18', capex='cfa19')


def _f(v):
    return None if v is None else round(v / T)


def trich(facts_dir, ma, d, S, cal):
    x = json.load(open(os.path.join(facts_dir, f'{ma}.json'), encoding='utf-8'))
    ky = [q['ky'] for q in x['ky']]
    out = dict(ma=ma, ky=ky[-8:], loai=None)
    for nhom, bang in (('kq', KQ), ('cd', CD), ('lc', LC)):
        src = x['bang_q'].get(nhom, {})
        for ten, k in bang.items():
            if k in src:
                v = [_f(z) for z in src[k][-8:]]
                if nhom == 'kq' and ten in ('bh', 'ql', 'cp', 'dp'):
                    v = [None if z is None else -z for z in v]       # chi phí -> số dương
                if nhom == 'lc' and ten == 'capex':
                    v = [None if z is None else -z for z in v]
                out[ten] = v
    out['loai'] = 'ngan_hang' if 'nii' in out else ('chung_khoan' if any(k.startswith('iss') for k in x['bang_q']['kq']) else 'thuong')
    j = S.index(ma)
    pc, mc = d['PriceClose'][:, j], d['MarketCap'][:, j]
    i = int(np.where(np.isfinite(pc))[0][-1])
    out.update(gia=float(pc[i]), ngay_gia=cal[i][:10], von_hoa=round(float(mc[i]) / T), cp_trieu=round(float(mc[i] / pc[i]) / 1e6, 1))
    # lịch sử P/E, P/B cuối tháng (vốn hóa / LN 4 quý đã công bố, / vốn chủ quý đã công bố)
    pub = [q['published_at'] for q in x['ky']]
    ln = x['bang_q']['kq'].get('isa22'); eq = x['bang_q']['cd'].get('bsa78')
    pe, pb = [], []
    for t, dt in enumerate(cal):
        if dt < '2019-04' or (t + 1 < len(cal) and cal[t + 1][:7] == dt[:7]) or not np.isfinite(mc[t]):
            continue
        n = [k for k, p in enumerate(pub) if p <= dt]
        if not n: continue
        n = n[-1]
        if ln and n >= 3 and all(v is not None for v in ln[n - 3:n + 1]) and sum(ln[n - 3:n + 1]) > 0:
            pe.append([dt[:7], round(float(mc[t]) / sum(ln[n - 3:n + 1]), 1)])
        if eq and eq[n]:
            pb.append([dt[:7], round(float(mc[t]) / eq[n], 2)])
    out['pe_ls'], out['pb_ls'] = pe, pb
    for k, s in (('pe', pe), ('pb', pb)):
        v = sorted(z[1] for z in s)
        if v: out[k + '_p10'], out[k + '_tv'] = v[len(v) // 10], v[len(v) // 2]
    l4 = [v for v in ln if v is not None][-4:] if ln else []
    out['ln_ttm'] = round(sum(l4) / T) if len(l4) == 4 else None
    out['pe_nay'] = round(float(mc[i]) / sum(l4), 1) if len(l4) == 4 and sum(l4) > 0 else None
    out['pb_nay'] = round(float(mc[i]) / eq[-1], 2) if eq and eq[-1] else None
    if eq and len(eq) >= 5 and len(l4) == 4:
        out['roe_ttm'] = round(sum(l4) / ((eq[-1] + eq[-5]) / 2), 4)
    return out


def boi_so(facts_dir, ds):
    """P/E, P/B, ROE hiện tại cho một danh sách mã (so sánh ngành)."""
    d = np.load('data/fa.npz', allow_pickle=True); S = [str(s) for s in d['sym']]; cal = [str(c) for c in d['cal']]
    kq = {}
    for m in ds:
        try:
            r = trich(facts_dir, m, d, S, cal)
            kq[m] = dict(pe=r['pe_nay'], pb=r['pb_nay'], roe=r.get('roe_ttm'))
        except Exception as e:
            kq[m] = dict(loi=str(e))
    return kq


if __name__ == '__main__':
    fd = sys.argv[1]
    d = np.load('data/fa.npz', allow_pickle=True); S = [str(s) for s in d['sym']]; cal = [str(c) for c in d['cal']]
    os.makedirs('phan_tich/mo_hinh/so_lieu', exist_ok=True)
    for m in sys.argv[2:]:
        r = trich(fd, m, d, S, cal)
        json.dump(r, open(f'phan_tich/mo_hinh/so_lieu/{m}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(m, r['loai'], r['ky'][-1], 'gia', r['gia'], 'cp', r['cp_trieu'], 'pe', r['pe_nay'], 'pb', r['pb_nay'], 'roe', r.get('roe_ttm'),
              'p10/tv pe', r.get('pe_p10'), r.get('pe_tv'), 'pb', r.get('pb_p10'), r.get('pb_tv'))
