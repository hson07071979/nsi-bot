# -*- coding: utf-8 -*-
"""MONTE CARLO luồng BCTC TỪNG QUÝ (24/12/2026): từ lúc doanh nghiệp công bố kết quả kinh doanh tới lúc số vào bot thì trễ mấy ngày?

Một mùa = 45 ngày sau khi quý kết thúc, 700 mã công bố rải ngày 12–32 (dồn cuối hạn). Độ trễ đăng của từng nguồn là GIẢ ĐỊNH:
Vietcap 0–3 ngày, VNDIRECT/FireAnt 1–4, CafeF 1–3. Sự cố nguồn dùng chung bộ sinh với monte_carlo_nguon.py."""
import sys
import numpy as np
from monte_carlo_nguon import trang_thai

SM, M = 45, 700


def mua(rng, he):
    X = {k: v[0, 100:100 + SM + 20] for k, v in trang_thai(rng, 1, he).items()}
    song = {k: v == 0 for k, v in X.items()}
    ra = np.clip(np.rint(rng.normal(27, 4, M)), 12, 32).astype(int)
    tre = dict(VC=rng.integers(0, 4, M), VND=rng.integers(1, 5, M), FA=rng.integers(1, 5, M), CF=rng.integers(1, 4, M))
    lech = rng.random(M) < 0.01                    # 1% mã hai nguồn khác số: không tự nhận
    kq = {}
    for doi in ('cu', 'nay', 'va'):
        vao = np.full(M, 99)
        for d in range(SM + 20):
            co = {k: song[k][d] & (ra + t <= d) for k, t in tre.items()}
            nhan = co['VC'].copy()
            if doi != 'cu':
                hai = (co['VND'] & (co['FA'] | co['CF'])) | (co['FA'] & co['CF'])
                het_gio = doi == 'nay' and not song['VC'][d] and (X['VND'][d] == 2 or X['FA'][d] == 2)
                if not het_gio: nhan |= hai & ~lech & ((ra + 2 <= d) | (not song['VC'][d]))
            vao = np.where((vao == 99) & nhan, d, vao)
        t = vao - ra
        kq[doi] = (t.mean(), np.percentile(t, 95), (t > 5).mean(), t.max(), (t > 5).mean() > .1)
    return kq


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    for he in (1, 3):
        rng = np.random.default_rng(2412 + he); R = [mua(rng, he) for _ in range(N)]
        print(f'\n=== {N:,} mùa báo cáo × {M} mã · tần suất sự cố ×{he}')
        for d in ('cu', 'nay', 'va'):
            a = np.array([r[d] for r in R], float)
            print(f'{d:4s} trễ TB {a[:, 0].mean():.2f} ngày · 95% mã trong {a[:, 1].mean():.1f} ngày · mã trễ > 5 ngày {a[:, 2].mean():.2%} · mùa xấu nhất 1%: trễ tối đa {np.percentile(a[:, 3], 99):.0f} ngày · mùa có > 10% mã trễ > 5 ngày {a[:, 4].mean():.1%}')
