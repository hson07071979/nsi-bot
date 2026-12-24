# -*- coding: utf-8 -*-
"""MONTE CARLO nguồn dữ liệu chết (24/12/2026). Không gọi mạng. python dien_tap/monte_carlo_nguon.py [số năm giả lập]

Mỗi "năm" = 365 ngày; mỗi nguồn sống / chết hẳn / TREO theo chuỗi sự cố ngẫu nhiên. Tần suất là GIẢ ĐỊNH, neo vào sổ sự cố thật:
FireAnt chết > 24 giờ 12–13/12; Vietcap trả 400 tối 15/12 và 21/12. Vì vậy chạy thêm mức ×3 để xem kết luận có đổi không.
Ba đời: cu = trước 24/12 (một nguồn) · nay = bản đang chạy (có nguồn dự phòng) · va = bản vá chế độ sinh tồn."""
import sys
import numpy as np

# lần/năm, số ngày trung bình mỗi lần
SU_CO = dict(FA=(4, 1.5), VC=(8, 1.2), VND=(4, 1.2), VS=(6, 1.5), CF=(5, 1.2), VPS=(4, 1.0), DNSE=(4, 1.0), KBS=(5, 1.5))
TREO = 0.35               # tỷ lệ sự cố kiểu treo
CHUNG = (1.0, 1.0, 0.6)   # đứt cáp / chặn IP GitHub: 1 lần/năm, 1 ngày, mỗi nguồn dính 60%
DOI_API = (0.15, 14)      # nguồn đổi hẳn API: 0,15 lần/năm, 14 ngày mới sửa xong
MAT_CACHE = 1.0           # lần/năm
SAI = 0.002               # xác suất/ngày một nguồn dự phòng trả số sai
D = 365


def trang_thai(rng, N, he):
    X = {}
    def rai(lan, ngay, treo):
        A = np.zeros((N, D), np.int8); bd = rng.random((N, D)) < lan * he / D
        for i, j in zip(*np.nonzero(bd)):
            A[i, j:j + rng.geometric(min(1, 1 / ngay))] = 2 if rng.random() < treo else 1
        return A
    ch = rai(CHUNG[0], CHUNG[1], TREO)
    for s, (l, n) in SU_CO.items():
        a = rai(l, n, TREO); b = rai(DOI_API[0], DOI_API[1], 0)
        dinh = rng.random((N, D)) < CHUNG[2]
        X[s] = np.maximum(np.maximum(a, b), np.where(dinh, ch, 0))
    return X


def chay(N, he, rng):
    X = trang_thai(rng, N, he); S = {k: v == 0 for k, v in X.items()}; T = {k: v == 2 for k, v in X.items()}
    ngay = np.arange(D); phien = (ngay % 7 < 5)[None]
    mua = ((ngay % 91) < 35)[None]                           # 35 ngày sau khi quý kết thúc: BCTC mới có thể ra
    mat = rng.random((N, D)) < MAT_CACHE * he / D
    sai = rng.random((N, D)) < SAI * he
    kq = {}
    for doi in ('cu', 'nay', 'va'):
        va = doi == 'va'
        if doi == 'cu':
            gia, bctc, ds, gio = S['FA'], S['VC'], np.ones((N, D), bool), np.ones((N, D), bool)
            hong_so = np.zeros((N, D), bool)
        else:
            goc = np.ones((N, D), bool) if va else ~mat
            dp = S['VND'] | S['VS'] | S['CF']
            kiem = S['VPS'] | S['DNSE'] | S['KBS']
            gia = S['FA'] | (goc & dp)                      # không có đối chứng: "nay" cho qua không kiểm, "va" tự kiểm bằng lịch sử
            hong_so = ~S['FA'] & goc & dp & ~kiem & sai & (not va)
            gia = gia & ~(~S['FA'] & ~kiem & sai & va)      # tự kiểm trượt -> không đăng
            hoi = S['VND'] | S['FA']                        # nguồn xác nhận BCTC
            treo_bc = ~S['VC'] & T['VND'] | ~S['VC'] & T['FA']      # hỏi 700 mã gặp nguồn treo: quá trần 25 phút
            dem = np.zeros((N, D), int)
            for j in range(D):
                ko = ~S['VC'][:, j] & ~hoi[:, j] & (mua[0, j] if va else True)
                dem[:, j] = np.where(ko, (dem[:, j - 1] if j else 0) + 1, 0)
            bctc = S['VC'] | (goc & (dem <= 3) & (True if va else ~treo_bc))
            ds = S['VC'] | goc | (va & S['VND'])
            phut = 25 + 40 * T['FA'] + 20 * (~S['FA'] & T['VND']) + 40 * T['VC'] + 30 * (T['VS'] & T['CF']) + 15 * T['VC']
            gio = np.ones((N, D), bool) if va else phut <= 150      # "va": dò trước + cầu dao, tối đa ~60 phút
        ok = (gia & bctc & ds & gio) | ~phien
        ket = ~ok
        n = ket.sum(1)
        dai = np.zeros(N, int); c = np.zeros(N, int)
        for j in range(D):
            if phien[0, j]:
                c = np.where(ket[:, j], c + 1, 0); dai = np.maximum(dai, c)
        # "chết câm": kẹt mà không có chuông
        if va: cam = np.zeros((N, D), bool)
        else: cam = ket & (~S['FA'] | (~gio))
        kq[doi] = dict(tb=n.mean(), p95=np.percentile(n, 95), it1=(n > 0).mean(), dai3=(dai >= 3).mean(), dai5=(dai >= 5).mean(),
                       cam=cam.sum(1).mean(), sai=(hong_so & phien).sum(1).mean(),
                       ly=dict(gia=(~gia & phien).sum(1).mean(), bctc=(~bctc & phien).sum(1).mean(), gio=(~gio & phien).sum(1).mean(), ds=(~ds & phien).sum(1).mean()))
    return kq


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    for he in (1, 3):
        print(f'\n=== {N:,} năm giả lập · tần suất sự cố ×{he}')
        gop = [chay(2000, he, np.random.default_rng(2412 + he * 100 + b)) for b in range(max(1, N // 2000))]
        for d in ('cu', 'nay', 'va'):
            m = lambda k: np.mean([g[d][k] for g in gop])
            print(f"{d:4s} phiên kẹt/năm {m('tb'):6.2f} · năm xấu (95%) {m('p95'):5.1f} · P(kẹt ≥1) {m('it1'):6.1%} · P(≥3 phiên liền) {m('dai3'):6.1%} · P(≥5) {m('dai5'):6.1%}"
                  f" · kẹt không chuông {m('cam'):5.2f} · số sai lọt {m('sai'):.4f} | " + ' '.join(f"{k} {np.mean([g[d]['ly'][k] for g in gop]):.3f}" for k in gop[0][d]['ly']))
