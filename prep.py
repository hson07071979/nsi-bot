"""Chuẩn hoá dữ liệu: ma trận giá + bảng cơ bản theo ngày công bố (không nhìn trước)."""
import json, numpy as np, datetime as dt, os

def to_date(ts): return dt.datetime.utcfromtimestamp(ts).date()

def build():
    prices=json.load(open('data/prices_raw.json'))
    uni=json.load(open('data/universe.json'))
    ex=json.load(open('data/exchange.json'))
    prices={s:prices[s] for s in uni if s in prices}
    cal=sorted({t for d in prices.values() for t in d['t']})
    caldates=[to_date(t) for t in cal]
    idx={t:i for i,t in enumerate(cal)}
    S=sorted(prices); N=len(cal); M=len(S)
    O=np.full((N,M),np.nan); H=O.copy(); L=O.copy(); C=O.copy(); V=np.zeros((N,M))
    for j,s in enumerate(S):
        d=prices[s]
        ii=np.array([idx[t] for t in d['t']])
        O[ii,j]=d['o']; H[ii,j]=d['h']; L[ii,j]=d['l']; C[ii,j]=d['c']; V[ii,j]=d['v']
    return dict(sym=S,cal=cal,dates=caldates,O=O,H=H,L=L,C=C,V=V,exch={s:ex.get(s,'HOSE') for s in S})

def qend(y,q): return dt.date(y,[3,6,9,12][q-1], [31,30,30,31][q-1])

# ---------------- NGAY CONG BO DA NGUON — BIEN THE C (R36, anh Son chot 09/10/2026) ----------------
# Bo may dung so quy moi tu PHIEN SAU ngay ban DAU duoc dang (Vietstock + CafeF:
# thoi diem dang file, data/ngay_cong_bo.json; + Vietcap publicDate), NHUNG van
# khong som hon het quy + 45 ngay (SAN_NGAY = 45). Khac cach cu chu yeu o quy 2 /
# quy 4: Vietcap ghi ngay ban soat xet / kiem toan (cuoi thang 8 / cuoi thang 3),
# bien the C dung ngay ban dau -> keo ve moc 45 ngay. R36: +1.057% (cach cu +1.062%),
# PF 4,34 (4,28), MC p10 +719% (+667%). Bien the B (SAN_NGAY = 10) +813% — KHONG dung.
# Khong co data/ngay_cong_bo.json (buoc cao hong ca dem lan cache) -> tu lui ve cach cu.
#   * lay ngay som nhat co >= 2 nguon khop trong KHOP_NGAY ngay (lay ngay MUON hon
#     cua cap do); chi 1 nguon co ngay thi dung ngay do; lech nhau het -> ngay muon nhat
#   * ngay dung khong duoc som hon het quy + SAN_NGAY (day ve moc do); quy khong co ngay Vietstock/CafeF
#     (vd truoc 2023) hoac khong hop le -> cach cu (Vietcap + san 45 ngay)
NGAY_DA_NGUON = True
NGAY_FILE = 'data/ngay_cong_bo.json'
KHOP_NGAY = 3
SAN_NGAY = 45
# ---- SAN 10 NGAY TU PHIEN 10/11/2026 (anh Son chot 08/11/2026, R49/R49b) ----
# PROD moi = san 10 ngay + lenh thu 3 x0,5 (engine2 nth_mul). 09/11/2026: anh Son doi sang AP TU DAU
# (SAN_MOI[1] = 2000-01-01 -> moi quy dung luat 10 ngay, backtest chay lai toan bo). Co che ngay hieu luc giu lai:
# quy nao theo luat cu (het quy + SAN_NGAY) da dung duoc TRUOC ngay hieu luc thi khong doi; quy nao
# theo luat cu chi dung duoc tu ngay hieu luc tro di thi dung theo san moi (het quy + 10 ngay), nhung
# khong som hon ngay hieu luc. Tat: SAN_MOI = None (= luat 45 ngay thuan, dung cho nghien cuu).
SAN_MOI = (10, dt.date(2000, 1, 1))   # 09/11/2026 anh Son: ap TU DAU (2019), chay lai toan bo backtest
_ngay_cache = {}


def _san(y, q, nd):
    """Ngay dung cho luong bot (nguon da nguon). nd = ngay cong bo lan dau."""
    cu = max(nd + dt.timedelta(days=1), qend(y, q) + dt.timedelta(days=SAN_NGAY))
    if SAN_MOI and cu >= SAN_MOI[1]:
        return max(nd + dt.timedelta(days=1), qend(y, q) + dt.timedelta(days=int(SAN_MOI[0])), SAN_MOI[1])
    return cu

# ---- HAI LUONG (anh Son chot 07/11/2026) ----
#   'bot'    = bo may tin hieu (backtest, chuong, trang web, watchlist): quy moi dung tu
#              het quy + SAN_NGAY (45 ngay); tu 10/11/2026 la het quy + 10 ngay (SAN_MOI).
#   'co_ban' = Loc port + Ho so DN (+ Bo tam soat khi build): dung ngay PHIEN SAU ngay
#              BCTC duoc dang lan dau, de review / viet lai luan diem som. Van khong nhin
#              truoc (ngay cong bo that), van cho du 3 phan (cho_du_phan).
LUONG = ('bot', 'co_ban')

def _ngay_dung(y, q, nd, avail, luong):
    """Ngay dung theo luong. nd = ngay cong bo lan dau (date) hoac None."""
    if luong != 'co_ban' or nd is None: return avail
    if nd <= qend(y, q): return avail          # ngay cong bo vo ly -> giu san cu
    return min(avail, nd + dt.timedelta(days=1))

def _ngay_file():
    if NGAY_FILE not in _ngay_cache:
        try: _ngay_cache[NGAY_FILE] = json.load(open(NGAY_FILE, encoding='utf-8'))
        except Exception: _ngay_cache[NGAY_FILE] = {}
    return _ngay_cache[NGAY_FILE]

def ngay_dau(ung_vien, y, q):
    """ung_vien: {'vs': 'YYYY-MM-DD..', 'cf': .., 'vc': ..} (thieu thi None).
    Tra ve (ngay, nguon) hoac (None, None)."""
    qe = qend(y, q); ds = []
    for k, v in ung_vien.items():
        if not v: continue
        try: d = dt.date.fromisoformat(str(v)[:10])
        except Exception: continue
        if qe < d <= qe + dt.timedelta(days=150): ds.append((d, k))
    if not ds: return None, None
    ds.sort()
    for i in range(len(ds)):
        for j in range(i + 1, len(ds)):
            if (ds[j][0] - ds[i][0]).days <= KHOP_NGAY:
                return ds[j][0], ds[i][1] + '+' + ds[j][1]
    if len(ds) == 1: return ds[0][0], ds[0][1]
    return ds[-1][0], 'lech:' + ds[-1][1]

def parse_funda(path='data/funda_raw.json', luong='bot'):
    assert luong in LUONG, luong
    raw=json.load(open(path))
    out={}
    for s,d in raw.items():
        recs={}
        phan={}          # (y,q) -> {'ratio','is','cf'}: phan nao cua quy da ve
        pub_is={}        # (y,q) -> ngay cong bo KQKD THO (chua qua chot chan)
        for r in d.get('ratio',[]):
            y=int(r.get('yearReport') or r.get('year') or 0); q=r.get('quarter')
            if not y or not q or int(q) not in (1,2,3,4): continue
            q=int(q)
            phan.setdefault((y,q),set()).add('ratio')
            recs[(y,q)]={'marketCap':r.get('marketCap'),'de':r.get('debtToEquity'),
                'roe':r.get('roe'),'ebit':r.get('ebit'),'npl':r.get('npl'),'car':r.get('car'),
                'pe':r.get('pe'),'ps':r.get('ps'),'pcf':r.get('priceToCashFlow'),
                'atm':r.get('afterTaxProfitMargin'),'pb':r.get('pb')}
        pub={}
        for r in d.get('is',[]):
            y=r.get('yearReport'); lr=r.get('lengthReport')
            if not y or lr not in (1,2,3,4): continue
            k=(int(y),int(lr))
            recs.setdefault(k,{})
            phan.setdefault(k,set()).add('is')
            rev = (r.get('isa3') or r.get('isb38') or r.get('isb27')
                   or r.get('isi103') or r.get('iss141'))   # DN thuong / ngan hang / bao hiem / chung khoan
            # LNST CUA CO DONG CONG TY ME (isa22) truoc, khong phai LNST tong (isa20).
            # Chu C trong CANSLIM la tang truong EPS, ma EPS tinh tren phan cua co dong
            # cong ty me. Cac trang tai chinh (CafeF, Vietstock) cung cong bo so nay —
            # dung isa20 thi bang tren web lech han voi moi noi khac. Vi du FPT quy
            # 1/2025: tong 2.596 ty nhung phan cong ty me chi 2.174 ty, chenh 19%.
            # Do A/B: +540,5% -> +536,0%, DD 12,65% -> 11,97%. Chenh trong pham vi nhieu,
            # va ban dung dinh nghia lai cho sut giam nho hon.
            npat = r.get('isa22') or r.get('isa20')
            recs[k].update({'rev':rev,'npat':npat,'npat_p':r.get('isa22'),
                            'intexp':r.get('isa8'),'other':r.get('isa14'),'pretax':r.get('isa16')})
            p=r.get('publicDate')
            if p: pub[k]=p[:10]; pub_is[k]=p[:10]
        for r in d.get('cf',[]):
            y=r.get('yearReport'); lr=r.get('lengthReport')
            if not y or lr not in (1,2,3,4): continue
            k=(int(y),int(lr)); recs.setdefault(k,{})
            phan.setdefault(k,set()).add('cf')
            recs[k]['cfo']=r.get('cfa18')
            p=r.get('publicDate')
            if p and k not in pub: pub[k]=p[:10]
        rows=[]
        nf = _ngay_file().get(s) if NGAY_DA_NGUON else None
        for (y,q),v in sorted(recs.items()):
            if nf is not None:
                kq = f'{y}Q{q}'
                uv = {'vs': (nf.get('vs') or {}).get(kq), 'cf': (nf.get('cf') or {}).get(kq)}
                # phai co it nhat MOT nguon ngay dang file; chi co Vietcap -> cach cu
                nd, ng = (ngay_dau(dict(uv, vc=pub_is.get((y,q))), y, q)
                          if (uv['vs'] or uv['cf']) else (None, None))
                # ngay chon phai co Vietstock/CafeF gop vao; chi con Vietcap -> cach cu
                if nd is not None and ng not in ('vc', 'lech:vc'):
                    v=dict(v); v['y']=y; v['q']=q
                    # phien SAU ngay dang, khong som hon het quy + SAN_NGAY
                    v['avail'] = _san(y, q, nd)   # san 45 ngay; san 10 ngay tu SAN_MOI[1]
                    v['avail'] = _ngay_dung(y, q, nd, v['avail'], luong)
                    v['nguon_ngay'] = ng
                    v['phan']=sorted(phan.get((y,q),()))
                    v['pub_is'] = nd.isoformat()
                    rows.append(v)
                    continue
            pd_=pub.get((y,q))
            if pd_: avail=dt.date(*map(int,pd_.split('-')))
            else: avail=qend(y,q)+dt.timedelta(days=45)
            # ---- CHOT CHAN NHIN TRUOC (Lop 0.5 — toan ven du lieu) ----
            # Nguon doi khi tra ve ngay cong bo VO LY: CAP 2023Q1 ghi cong bo
            # 31/01/2023 trong khi quy do phai den 31/03/2023 moi ket thuc. Tin
            # theo con so do la cho bo may doc bao cao TRUOC KHI no ton tai —
            # dung loai nhin truoc am tham nhat, vi no khong bao loi, no chi lam
            # backtest dep len. Day ngay dung ve moc som nhat co the tin duoc.
            som_nhat = qend(y,q)+dt.timedelta(days=45)
            if avail < som_nhat: avail = som_nhat
            if pd_: avail = _ngay_dung(y, q, dt.date(*map(int,pd_.split('-'))), avail, luong)
            v=dict(v); v['y']=y; v['q']=q; v['avail']=avail
            v['phan']=sorted(phan.get((y,q),()))
            if pub_is.get((y,q)): v['pub_is']=pub_is[(y,q)]
            rows.append(v)
        out[s]=cho_du_phan(rows)
    return out


# ---------------- QUY MOI PHAI DU PHAN (anh Son duyet 09/10/2026) ----------------
# Vietcap tra ba phan RIENG: KQKD, luu chuyen tien te, bang chi so (ROE, D/E, EBIT).
# Truoc day ma nao co KQKD quy moi la bo may chuyen ngay sang quy do, ke ca khi
# hai phan kia chua ve -> mat ROE (tut 10 diem A2), mat EBIT/D-E (cong ICR, D/E
# bi bo qua), CFO 4 quy chi cong 3 quy (cong CFO co the lat). Gio:
#   * quy MOI NHAT chua co KQKD (chi co bang chi so / LCTT) -> chua dung quy do
#   * co KQKD nhung thieu phan ma quy truoc CO -> giu quy cu toi da CHO_DU_PHAN
#     ngay ke tu ngay cong bo KQKD; qua han thi nhan voi phan dang co, gan
#     'thieu_phan' de trang web canh bao
# Chi dung toi QUY MOI NHAT cua tung ma: lich su backtest (cac quy da du phan tu
# lau) khong doi.
CHO_DU_PHAN = 15

def cho_du_phan(rows):
    rows=list(rows)
    # quy moi nhat chua co KQKD: khong co gi de cham diem tang truong -> bo
    while rows and 'is' not in rows[-1].get('phan',()):
        rows.pop()
    if len(rows)<2: return rows
    moi, cu = rows[-1], rows[-2]
    can = {'is'} | (set(cu.get('phan',())) & {'cf','ratio'})
    thieu = sorted(can - set(moi.get('phan',())))
    if thieu:
        moi=dict(moi)
        moi['thieu_phan']=thieu
        goc = (dt.date(*map(int,moi['pub_is'].split('-'))) if moi.get('pub_is') else moi['avail'])
        moi['avail']=max(moi['avail'], goc+dt.timedelta(days=CHO_DU_PHAN))
        rows[-1]=moi
    return rows
