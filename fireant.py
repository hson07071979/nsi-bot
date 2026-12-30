# -*- coding: utf-8 -*-
"""Cao du lieu truc tiep tu FireAnt (khong can token).
   Cho ra: gia dieu chinh, gia tham chieu (de bat TRAN chinh xac),
   GTGD thuc, khoi ngoai, thong ke lenh mua/ban, von hoa tung ngay."""
import requests, json, time, os, sys
import phien_xong
import pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor

H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36',
   'Referer':'https://fireant.vn/','Accept':'application/json'}
BASE='https://www.fireant.vn/api/Data'
START='2017-01-01'

ERR={}
def daily(sym, start=START, end=None, timeout=90, lan=4):
    """-> list (co the rong neu khung ngay khong co phien) khi FireAnt tra loi; None khi hong."""
    end = end or phien_xong.het()      # 30/12/2026: khong lay dong cua phien CHUA dong (FireAnt tao san tu truoc gio mo cua)
    last=None
    for a in range(lan):
        try:
            r=requests.get(BASE+'/Companies/HistoricalQuotes',
                params={'symbol':sym,'startDate':start,'endDate':end}, headers=H, timeout=timeout)
            if r.status_code!=200:
                last=f'HTTP {r.status_code}: {r.text[:120]!r}'
                if r.status_code in (400,404): break
                ra=r.headers.get('Retry-After')
                time.sleep(float(ra) if (ra and ra.isdigit()) else 1.5*(a+1)); continue
            d=r.json()
            if isinstance(d,list): return d
            last=f'schema: {type(d).__name__} {str(d)[:120]!r}'
        except Exception as e:
            last=f'{type(e).__name__}: {e}'
        time.sleep(1.5*(a+1))
    if last: ERR[sym]=last
    return None


# ---- CAO NOI TIEP (12/12/2026) ---------------------------------------------
# 12/12/2026 FireAnt cham ~7 lan roi gan nhu khong tra loi: ca 3 luot bi cat o moc 90 phut vi moi luot
# cao lai TOAN BO lich su tu 2017 cho 1.758 ma, du lieu da tai mat sach khi luot bi cat.
# Tu nay data/fireant_daily.json duoc giu qua cache GitHub (daily.yml). Luot sau chi cao CUA_SO ngay gan nhat
# roi noi vao ban cu — voi dieu kien phan chong len nhau khop gia dieu chinh (AdjClose). Lech (co chia co
# tuc / tach co phieu lam FireAnt tinh lai gia dieu chinh ca qua khu) -> cao lai toan bo ma do.
# Ma da chet co lich su dong bang -> khong cao lai. Moi 7 ngay (hoac FIREANT_FULL=1) cao toan bo nhu cu.
CUA_SO_NGAY = 45            # lui 45 ngay lich truoc phien cuoi da co (~30 phien) de co phan chong
DAY_DU_SAU_NGAY = 7
LECH_ADJ = 1e-3

def noi(cu, moi):
    """cu, moi: dict compact. -> compact da noi, hoac None neu phai cao lai toan bo."""
    if not moi['d']:
        return cu
    vi = {d: i for i, d in enumerate(cu['d'])}
    chung = [(i, vi[d]) for i, d in enumerate(moi['d']) if d in vi]
    if not chung:
        return None                       # khong co phien chong de doi chieu gia dieu chinh
    for i, j in chung:
        a, b = moi['AdjClose'][i], cu['AdjClose'][j]
        if a is None or b is None:
            if a != b: return None
        elif abs(a - b) > LECH_ADJ * max(abs(b), 1e-9):
            return None
    dau = moi['d'][0]
    k = sum(1 for d in cu['d'] if d < dau)
    out = {'d': cu['d'][:k] + moi['d']}
    for f in KEEP[1:]:
        out[f] = cu[f][:k] + moi[f]
    return out


def doc_cu(path='data/fireant_daily.json'):
    try:
        o = json.load(open(path))
        return o if isinstance(o.get('data'), dict) and o['data'] else None
    except Exception:
        return None


def tu_tu(ma, start):
    """Do FireAnt truoc khi chay: 3 ma lon, cho 20 giay. Khong ma nao tra loi -> dung ngay, khong ngoi cho 90 phut."""
    for s in ma:
        if daily(s, start=start, timeout=20, lan=2) is not None:
            return True
    return False

# ---- INTEGRITY GUARD (audit 23/09/2026) -----------------------------------
# A partial fetch must never be published as a normal healthy build. Coverage is
# measured on symbols LISTED TODAY on HOSE/HNX (dead symbols may legitimately be
# short or empty). Below these floors the run FAILS and the previous good file
# stays in place (atomic replace only after the guard passes).
MIN_LIVE_COVER=0.97      # listed HOSE/HNX symbols with a usable history
MIN_LAST_COVER=0.93      # ... of which carry the latest session

def intraday(sym):
    try:
        r=requests.get(BASE+'/Markets/IntradayQuotes', params={'symbol':sym}, headers=H, timeout=30)
        d=r.json()
        return d if isinstance(d,list) else []
    except Exception: return []

KEEP=['Date','PriceOpen','PriceHigh','PriceLow','PriceClose','PriceBasic','PriceAverage',
      'Volume','TotalValue','PutthroughVolume','AdjRatio','AdjOpen','AdjHigh','AdjLow','AdjClose',
      'BuyForeignQuantity','SellForeignQuantity','BuyCount','SellCount','BuyQuantity','SellQuantity',
      'TotalTrade','Shares','MarketCap']

def compact(rows):
    rows=sorted(rows, key=lambda x:x['Date'])
    out={}
    out['d']=[r['Date'][:10] for r in rows]
    for k in KEEP[1:]:
        out[k]=[ (None if r.get(k) is None else round(float(r[k]),4)) for r in rows]
    return out

def universe():
    """DANH SACH MA — bao gom ca ma DA CHET.

    ⚠️ LOI SURVIVORSHIP BIAS DA SUA (30/08/2026).
    Ban cu loc `exchange in ['HSX','HNX']`, ma cot `exchange` cua vnstock la
    TRANG THAI HOM NAY. Nghia la moi ma da huy niem yet hoac bi day xuong UPCOM
    trong 2019-2026 deu bi vut khoi vu tru backtest — 1.637 ma DELISTED va 818 ma
    UPCOM. Trong so do co FLC, ROS, HAI, AMD, KLF, GAB, ITA, HNG, POM...

    Vi sao dieu nay giet chet do tin cay cua backtest: he thong nay mua CHINH XAC
    kieu phien ma nhom FLC tao ra nam 2021 — tran, khoi luong gap doi, sau mot nen
    tich luy. Bo chung ra khoi qua khu roi do "he bat tran co lai khong" thi da tra
    loi truoc cau hoi roi. Backtest chi con thay nhung cu bat tran CUA MA SONG SOT.

    Nen bay gio lay het. San lich su suy ra tu bien do gia quan sat duoc, vi vnstock
    chi biet san HOM NAY chu khong biet san nam 2021.
    """
    d = pd.read_csv('data/by_exchange.csv')
    d = d[d.type == 'STOCK']
    song = d[d.exchange.isin(['HSX', 'HNX'])]
    chet = d[d.exchange.isin(['DELISTED', 'UPCOM'])]
    ex = {r.symbol: ('HOSE' if r.exchange == 'HSX' else 'HNX') for r in song.itertuples()}
    # ma chet: chua biet san lich su, danh dau de suy ra sau khi co gia
    for r in chet.itertuples():
        ex[r.symbol] = '?'
    print(f'universe: {len(song)} ma dang niem yet + {len(chet)} ma da chet/xuong UPCOM', flush=True)
    return ex


def universe_live():
    d = pd.read_csv('data/by_exchange.csv')
    d = d[(d.type == 'STOCK') & d.exchange.isin(['HSX', 'HNX'])]
    return {r.symbol: ('HOSE' if r.exchange == 'HSX' else 'HNX') for r in d.itertuples()}


def suy_ra_san(rows):
    """Suy ra san NIEM YET LICH SU tu bien do gia quan sat duoc.

    HOSE bien do +-7%, HNX +-10%, UPCOM +-15%. Lay phan vi 98 cua |thay doi so
    gia tham chieu| trong 250 phien DAU (luc ma con dang niem yet binh thuong),
    roi chon san co bien do gan nhat. Khong hoan hao, nhung dung hon nhieu so voi
    viec dan nhan san HOM NAY cho du lieu cua nam 2021.
    """
    import numpy as _np
    v = []
    for r in rows[:250]:
        c, b = r.get('PriceClose'), r.get('PriceBasic')
        if c and b and b > 0:
            v.append(abs(float(c) / float(b) - 1))
    if len(v) < 60:
        return 'HOSE'
    p98 = float(_np.percentile(v, 98))
    # chon san co tran gan p98 nhat
    return min((('HOSE', 0.07), ('HNX', 0.10), ('UPCOM', 0.15)),
               key=lambda x: abs(p98 - x[1]))[0]

if __name__=='__main__':
    import datetime as _dt
    ex=universe(); syms=sorted(ex)
    print('universe',len(syms),flush=True)
    hom_nay=time.strftime('%Y-%m-%d')
    CU=doc_cu()
    full_at=(CU or {}).get('full_at') or ''
    day_du = (os.environ.get('FIREANT_FULL')=='1' or not CU or not full_at
              or (_dt.date.fromisoformat(hom_nay)-_dt.date.fromisoformat(full_at)).days>=DAY_DU_SAU_NGAY)
    cu_data=(CU or {}).get('data') or {}; cu_ex=(CU or {}).get('ex') or {}; cu_bo=set((CU or {}).get('bo') or [])
    if CU and day_du: print(f'cao TOAN BO (lan day du gan nhat {full_at or "?"})', flush=True)
    elif CU: print(f'cao NOI TIEP tu ban cu {len(cu_data)} ma (day du gan nhat {full_at})', flush=True)
    else: print('chua co ban cu (cache trong) -> cao toan bo', flush=True)
    if not tu_tu(['FPT','VNM','HPG'], (_dt.date.today()-_dt.timedelta(days=10)).isoformat()):
        sys.exit('HONG: FireAnt KHONG PHAN HOI (FPT, VNM, HPG deu het gio 2 lan x 20 giay) — dung ngay, '
                 'KHONG ghi de data/fireant_daily.json. Chay lai khi FireAnt song lai.')
    res={}; bad=[]; fetched=set(); n_noi=[0,0,0]   # noi duoc / phai cao lai / giu ma chet

    # LOI 14/12/2026 (build do: "bo loc co 114 ma, phai la 120"): ma 'chet' (khong con niem yet
    # HOSE/HNX hom nay) bi GIU NGUYEN trong luot noi tiep. Nhung ABB ACV MVN VCP VGI VGR van giao
    # dich tren UPCOM, bi suy_ra_san gan nhan HOSE/HNX nen van nam trong TOP 120 theo GTGD cu —
    # dong bang thi khong co gia phien moi -> screener.py bo qua -> thieu 6 ma.
    # Nay: ma chet con phien trong CON_SONG_NGAY ngay gan day thi cao noi tiep nhu ma song,
    # giu nhan san cu (cu_ex). Chi ma that su dung giao dich moi dong bang. Hanh vi tro lai
    # dung nhu luot cao toan bo (truoc 12/12) — khong doi luat loc.
    CON_SONG_NGAY = 30
    moc_song = (_dt.date.fromisoformat(hom_nay)-_dt.timedelta(days=CON_SONG_NGAY)).isoformat()
    def job(s):
        chet = ex.get(s)=='?'
        if not day_du and chet and (s in cu_data or s in cu_bo):
            c0 = cu_data.get(s)
            if not (c0 and c0['d'] and c0['d'][-1] >= moc_song):
                return s, c0, None, 'giu'
        if not day_du and s in cu_data:
            c0=cu_data[s]
            bd=(_dt.date.fromisoformat(c0['d'][-1])-_dt.timedelta(days=CUA_SO_NGAY)).isoformat()
            d=daily(s, start=bd, timeout=45, lan=3)
            if d is None: return s, c0, None, 'hong'   # giu ban cu (cu), khong tinh la da tra loi
            m=noi(c0, compact(d))
            cu_data.pop(s, None)                     # nhả bộ nhớ bản cũ (~2 GB khi nạp hết)
            if m is not None: return s, m, None, 'noi'
        d=daily(s)
        if not d: return s, None, None, ('hong' if d is None else 'rong')
        # Suy ra san NGAY TAI DAY roi vut du lieu tho di. Giu lai ca 1.751 cuc
        # du lieu tho de xu ly sau thi het sach bo nho — da bi giet mot lan vi vay.
        san = suy_ra_san(sorted(d, key=lambda x: x['Date'])) if chet else None
        return s, compact(d), san, ('lai' if (s in cu_data or not day_du and CU and s in cu_ex) else 'moi')
    t0=time.time()
    n_suy = 0; bo_mai=set()
    with ThreadPoolExecutor(8) as pool:
        for i,(s,c,san,cach) in enumerate(pool.map(job,syms)):
            if cach=='noi': n_noi[0]+=1
            elif cach=='lai': n_noi[1]+=1
            elif cach=='giu': n_noi[2]+=1
            if c and c['d'] and cach in ('noi','lai','moi'): fetched.add(s)
            if cach=='giu' and not c:
                bad.append(s); ex.pop(s, None); bo_mai.add(s); continue
            if c and len(c['d'])>=250:
                res[s]=c
                if san: ex[s]=san; n_suy+=1
                elif ex.get(s)=='?' and cu_ex.get(s): ex[s]=cu_ex[s]   # ma chet giu/noi tiep: giu nhan san cu
            else:
                bad.append(s); ex.pop(s, None)
                if cach!='hong': bo_mai.add(s)
            if i%200==0: print(i,len(res),round(time.time()-t0),'s',flush=True)
            # hong qua nhieu ngay tu dau -> dung som, khong de luot bi cat o moc 90 phut
            if i>=150 and len(ERR)>0.6*(i+1):
                print(f'HONG: {len(ERR)}/{i+1} ma dau tien FireAnt khong tra loi — dung som, giu ban cu.', flush=True)
                os._exit(1)
    print(f'noi tiep {n_noi[0]} ma, cao lai toan bo {n_noi[1]} ma (gia dieu chinh doi), giu nguyen {n_noi[2]} ma da chet', flush=True)
    print(f'suy ra san lich su cho {n_suy} ma da chet', flush=True)
    from collections import Counter
    print('  phan bo:', dict(Counter(ex[s] for s in res)), flush=True)
    # UPCOM khong nam trong pham vi giao dich cua he — bo khoi vu tru
    bo_upcom = [s for s in res if ex.get(s) == 'UPCOM']
    for s in bo_upcom: res.pop(s, None); ex.pop(s, None); bo_mai.add(s)
    print(f'bo {len(bo_upcom)} ma suy ra la UPCOM (he chi giao dich HOSE + HNX)', flush=True)
    # ---------------- guard ----------------
    song=[s for s,v in universe_live().items()]
    got=[s for s in song if s in fetched]            # answered with data (any length)
    last=max((res[s]['d'][-1] for s in res), default='')
    hist=[s for s in song if s in res]                # >= 250 sessions, tradable history
    at_last=[s for s in hist if res[s]['d'][-1]==last]
    # order-flow coverage measured where it matters: liquid names (GTGD >= 5 bn today)
    liq=[s for s in at_last if (res[s]['TotalValue'][-1] or 0)>=5e9]
    oi_last=[s for s in liq if (res[s]['BuyCount'][-1] or 0)>0 and (res[s]['SellCount'][-1] or 0)>0]
    exch={}
    for s in song:
        e=universe_live()[s]; exch.setdefault(e,[0,0]); exch[e][0]+=1; exch[e][1]+= (s in got)
    H_=dict(source='FireAnt HistoricalQuotes', fetched=_dt.datetime.utcnow().isoformat(timespec='seconds')+'Z',
            expected_listed=len(song), received_listed=len(got), coverage=round(len(got)/max(1,len(song)),4),
            latest_session=last, latest_session_coverage=round(len(at_last)/max(1,len(hist)),4),
            by_exchange={k:dict(expected=v[0],received=v[1],coverage=round(v[1]/max(1,v[0]),4)) for k,v in exch.items()},
            orderflow_latest_coverage=round(len(oi_last)/max(1,len(liq)),4), orderflow_liquid_n=len(liq),
            http_errors=len(ERR), error_sample=dict(list(ERR.items())[:10]),
            missing_listed=sorted(set(song)-set(got))[:100])
    ok = H_['coverage']>=MIN_LIVE_COVER and H_['latest_session_coverage']>=MIN_LAST_COVER
    H_['status']='OK' if ok else 'FAIL'
    try:
        import data_health as _dh; _dh.put('fireant_price', H_)
        _dh.put('fireant_orderflow', dict(source='FireAnt HistoricalQuotes Buy/SellCount',
                status=('OK' if H_['orderflow_latest_coverage']>=0.70 else 'DEGRADED'),
                coverage=H_['orderflow_latest_coverage'], freshness=last))
    except Exception as e: print('data_health:',e)
    print(json.dumps({k:v for k,v in H_.items() if k not in ('missing_listed','error_sample')},ensure_ascii=False),flush=True)
    if not ok:
        sys.exit(f"HONG: FireAnt chi phu {H_['coverage']:.1%} ma dang niem yet / {H_['latest_session_coverage']:.1%} "
                 "co phien moi nhat — KHONG ghi de data/fireant_daily.json, KHONG dang ban thieu.")
    tmp='data/fireant_daily.json.tmp'
    json.dump({'ex':ex,'data':res,'full_at':(hom_nay if day_du else full_at),
               'bo':sorted(s for s in bo_mai if s not in universe_live())}, open(tmp,'w'))
    os.replace(tmp,'data/fireant_daily.json')
    print('OK',len(res),'bad',len(bad),'time',round(time.time()-t0),'s',
          'size MB',round(os.path.getsize('data/fireant_daily.json')/1e6,1))
