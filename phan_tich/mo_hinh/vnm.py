# -*- coding: utf-8 -*-
"""Mô hình VNM cho trang Phân tích (làm thử 10/12/2026). Chạy: python phan_tich/mo_hinh/vnm.py
-> ghi phan_tich/bao_cao/VNM.json. Mọi con số dẫn xuất tính ở đây để không lệch giữa bảng và chữ.
Nguồn số quá khứ: BCTC hợp nhất (kho facts V4, Vietcap) — quý Q1/25..Q3/26."""
import json, os

CP = 2089.955          # triệu cổ phiếu lưu hành
GIA = 54500            # đóng cửa 10/12/2026
NGAY_GIA = '2026-12-10'

# ---------- quá khứ (tỷ đồng, BCTC) ----------
Q = ['Q1/25', 'Q2/25', 'Q3/25', 'Q4/25', 'Q1/26', 'Q2/26', 'Q3/26']
DT = [12935, 16725, 16953, 17034, 16149, 18847, 18465]
LG = [5210, 7022, 7087, 6890, 6896, 8204, 7637]
BH = [3170, 3711, 3574, 3187, 3725, 4104, 3885]
QL = [431, 462, 466, 545, 460, 521, 538]
LNTT = [1951, 3096, 3126, 3477, 3014, 3899, 3694]
LNM = [1568, 2475, 2527, 2840, 2429, 3167, 2964]
# 2025A cả năm
A25 = dict(dt=sum(DT[:4]), lg=sum(LG[:4]), bh=sum(BH[:4]), ql=sum(QL[:4]), lntt=sum(LNTT[:4]), lnm=sum(LNM[:4]))
A25['khac'] = A25['lntt'] - (A25['lg'] - A25['bh'] - A25['ql'])
# thị trường: 9T/26 trong nước 41.313 (+11,1%), nước ngoài 12.148 (+27,9%); Q3/26 14.718 / 3.747
NN_9T25 = round(12148 / 1.279); TN_9T25 = round(41313 / 1.111)
NN_Q4_25 = round(3747 / 1.083)                 # giả định Q4/25 nước ngoài ≈ Q3/25 (công ty không tách Q4 trong tin)
NN_25 = NN_9T25 + NN_Q4_25; TN_25 = A25['dt'] - NN_25

# ---------- dự phóng ----------
def nam(tn, nn, bien, bh_tl, ql_tl, khac, thue=0.198, tieu_so=50):
    dt = tn + nn; lg = dt * bien; bh = dt * bh_tl; ql = dt * ql_tl
    lntt = lg - bh - ql + khac; lnm = lntt * (1 - thue) - tieu_so
    return dict(tn=tn, nn=nn, dt=dt, bien=bien, lg=lg, bh=bh, ql=ql, cot_loi=lg - bh - ql, khac=khac, lntt=lntt, lnm=lnm)

# 2026E = 9T thực tế + Q4E
Q4 = dict(tn=round(TN_25 - TN_9T25) * 1.05, nn=3700)
q4dt = Q4['tn'] + Q4['nn']; q4lg = q4dt * 0.415; q4bh = q4dt * 0.195; q4ql = q4dt * 0.031; q4khac = 330
q4lntt = q4lg - q4bh - q4ql + q4khac; q4lnm = q4lntt * 0.80 - 20
E26 = dict(tn=41313 + Q4['tn'], nn=12148 + Q4['nn'])
E26['dt'] = E26['tn'] + E26['nn']; E26['lg'] = sum(LG[4:]) + q4lg; E26['bien'] = E26['lg'] / E26['dt']
E26['bh'] = sum(BH[4:]) + q4bh; E26['ql'] = sum(QL[4:]) + q4ql; E26['cot_loi'] = E26['lg'] - E26['bh'] - E26['ql']
E26['lntt'] = sum(LNTT[4:]) + q4lntt; E26['khac'] = E26['lntt'] - E26['cot_loi']; E26['lnm'] = sum(LNM[4:]) + q4lnm

KB = {   # 2027E: trong nước · nước ngoài · biên gộp · BH/DT · QL/DT · tài chính+liên kết+khác
    'xau': nam(E26['tn'] * 1.02, E26['nn'] * 1.03, 0.400, 0.215, 0.030, 1150),
    'co_so': nam(E26['tn'] * 1.05, E26['nn'] * 1.08, 0.413, 0.210, 0.029, 1300),
    'tot': nam(E26['tn'] * 1.07, E26['nn'] * 1.12, 0.425, 0.208, 0.028, 1400),
}
PE = {'xau': 9.5, 'co_so': 11.5, 'tot': 13.5}
# Quỹ khen thưởng phúc lợi trích trước khi tới cổ đông (audit 13/12/2026, BCTC Q3/2026 KPMG soát xét):
# 9T/2026 trích 858 tỷ trên LN cổ đông 8.560 tỷ = 10,0%; EPS công bố 3.685 đ là SAU quỹ. Bản cũ chưa trừ → giá trị cao ~11%.
QUY_KTPL = 0.10
EPS = {k: v['lnm'] * (1 - QUY_KTPL) / CP * 1000 for k, v in KB.items()}          # đồng/cp, sau quỹ KTPL
GT = {k: round(EPS[k] * PE[k] / 100) * 100 for k in KB}           # đồng/cp, làm tròn trăm
TL = {k: GT[k] / GIA - 1 for k in KB}

def r(x, n=0): return round(x, n) if n else int(round(x))

# độ nhạy giá trị cơ sở (đồng/cp)
b = KB['co_so']
dn = dict(
    pe=round(b['lnm'] / CP * 1000 * 1.0),                                   # ±1 lần P/E
    bien=round(b['dt'] * 0.01 * (1 - 0.198) / CP * 1000 * PE['co_so']),     # ±1 điểm % biên gộp
    lai_suat=round(b['lnm'] / CP * 1000 * 1.5),                             # ±1 điểm % lãi suất ≈ ±1,5 lần P/E (Gordon)
    tn=round(b['tn'] * 0.05 * b['bien'] * 0.6 * (1 - 0.198) / CP * 1000 * PE['co_so']),  # ±5% DT trong nước (đóng góp 60% LN gộp biên)
)

if __name__ == '__main__':
    out = dict(A25=A25, TN_25=TN_25, NN_25=NN_25, E26={k: r(v) if k != 'bien' else round(v, 4) for k, v in E26.items()},
               KB={k: {kk: (round(vv, 4) if kk == 'bien' else r(vv)) for kk, vv in v.items()} for k, v in KB.items()},
               EPS={k: r(v) for k, v in EPS.items()}, GT=GT, TL={k: round(v, 3) for k, v in TL.items()}, dn=dn,
               q4=dict(dt=r(q4dt), lnm=r(q4lnm)))
    print(json.dumps(out, ensure_ascii=False, indent=1))
