# -*- coding: utf-8 -*-
"""NGUYEN SON INVEST - BOT v2 (du lieu FireAnt)
   He 9 lop theo 'He Thong Giao Dich Hop Nhat v1.0', chay walk-forward khong nhin truoc."""
import numpy as np, json, datetime as dt, copy
from exit_rules import profit_floor as _pl, lock_reason as _plr
from fa_prep import build as fa_build
from fa_ind import indicators
from regime2 import build_regime
from prep import parse_funda
from engine import funda_timeline, as_of, risk_gate, canslim_score, BANKS, BROKERS, INSUR
import hard as _HD

CFG = dict(
  nav0=1_000_000_000.0, fee_buy=0.0015, fee_sell=0.0025, slip=0.002,
  base_size=0.10, max_pos=0.20, max_total=0.60, max_pos_n=8, min_size=0.02,
  min_mktcap=1000e9, min_history=250,
  use_top_liquid=True, top_n=300,   # chi giao dich TOP 300 GTGD binh quan 20 phien (tinh theo tung phien)
  vol_floor=2.0, vol_ceil=4.5, gtgd_min=15e9, volat_min=0.015,
  base_len=30, base_range=0.18, no_ceil_in_base=False,
  score_floor=45, use_cond6=False, use_cond8=True,
  t_valve=6, stop=-0.07, hard_stop=-0.10, big_win=0.25,
  trail_ma=30, trail_fast=10, conf=2,
  use_protective_candle=False, use_big_sell=False, use_orange_cut=True,
  # Chi ha 1/3 khi den THUC SU XAU DI so voi luc mua. Mua duoi den Cam (co 35%)
  # roi hai phien sau lai ha 1/3 cung vi den Cam la vo ly — khong co gi thay doi ca.
  orange_cut_only_if_worse=False,
  use_partial_take=False, use_hard_stop=True, use_pyramid=True,
  use_market_gate=True, use_ftd=True, ftd_gain=0.015,
  size_map={'XANH':1.0,'VANG':0.5,'CAM':0.0,'DO':0.0},
  use_ordimb=False, ordimb_min=1.0, hard_ceiling=False, use_fnet=False, rs_min=0,
  use_giveback=False, gb_trigger=0.10, gb_keep=0.50, use_shelf=False, shelf_range=0.10,
  re_cfo_warn=False, icr_cfo_rescue=False, cfo_icr_min=3.0,   # True = BDS co CFO<0 chi bi co vang (size x0.5) thay vi chan han
  use_be=False, be_trigger=0.08, be_level=0.01,
  profit_lock=None,         # S1 (PROD 26/09/2026): [[peak_trigger, floor], ...] — exit_rules.profit_floor
  # nan_tot_fix=False -> tai hien loi cu (tran tong von + tran nganh bi NaN lam
  # ngung ap dung khi co ma bi treo). Chi de chay A/B, dung bat o PROD.
  nan_tot_fix=True,
  start='2019-01-02', end=None,
  # --- LOP KIEM DINH: truot gia bat doi xung ---
  # Chieu MUA tran thuong truot it (khop duoc la may) nhung THIEU khoi luong.
  # Chieu BAN thao khi gay MA thi truot RAT NANG vi trang ben mua.
  # De None thi ca hai chieu dung chung 'slip' nhu cu — khong doi hanh vi PROD.
  slip_buy=None, slip_sell=None,
  # --- LOP KIEM DINH: ngat mach bao ve von (circuit breaker) ---
  # Win rate ~36% thi mot chuoi 8-10 lenh thua lien tiep la chuyen binh thuong
  # ve mat xac suat. Ngat mach KHONG doan thi truong — no chi ha do lon vi the
  # sau khi thiet hai da xay ra, va tu mo lai khi NAV lap dinh moi.
  cb_enable=False, cb_dd=0.08, cb_losses=6, cb_cut=0.5, cb_days=10,
  # --- 2026-09-23 audit flags. Defaults reproduce the pre-audit engine exactly;
  #     PROD in produce2.py decides which ones are switched on. ---
  sector_cap=0.30,          # was a hard-coded 0.30 inside run()
  pyr_caps=False,           # True = pyramid add-on respects max_total + sector_cap (shared allocator)
  max_n_in_loop=False,      # True = max_pos_n re-checked for every same-day entry
  rank_mode='score',        # same-session priority when capital is scarce (see RANKERS)
  cfo_mode='hard',          # hard | off | warn | sector | repeat   (see engine.risk_gate)
  cfo_warn_mul=0.5,
  hs_from=2,                # first holding session where exits (incl. hard stop) are evaluated
  fill_ratio=1.0,           # fraction of the intended shares actually filled
  miss_prob=0.0, miss_seed=1, force_miss=None,   # missed-signal stress
  stage1=None,              # two-stage entry: fraction bought at signal close w/o Cond9
  log_cands=False,          # record every same-day candidate set (ranking research)
  chot_phut=None,           # R48: chot lenh do bang nen 1 phut truoc HHMM (PROD 1425); None = dong cua nhu cu
  cam_duoi=0,               # 31/12/2026: n > 0 = ma da bung (gia + KL + GTGD) trong n phien gan nhat thi khong mua (mua duoi)
  cam_dau_phien=0,          # 31/12/2026 (ca PAN 15/12): 1 = ma con cam luc DAU PHIEN thi ca phien khong mua, ke ca khi se ban ATC phien do
  gtgd_giua_min=None,       # 31/12/2026 (ca VBB): GTGD o GIUA cua 20 phien truoc phai >= so nay (dong) -> loai hang bo cung
  do_nong=None,             # 31/12/2026 (R60): (min, max) cua GTGD TB 20 phien / GTGD TB 120 phien TRUOC do; ngoai khoang -> khong mua
  chi_vao_khi_bao_tu=None,  # 30/12/2026 (ca VBB): tu phien nay khong mo lenh do ma CHUONG KHONG THE da bao (xem loc_khong_bao)
  dp_vao=None,              # R57 NGHIEN CUU (mac dinh TAT = PROD): phien khong co ma chot 14:25 ma co ma dat luat
                            # DU PHONG ATC cua chuong (KL luc chot >= dp_now x san, du phong tuyen tinh >= dp_proj x san)
                            # thi VAO LENH du dong cua hut KL. 'T3' = truot DK1-8 luc dong cua -> ban T+sell_from
                            # (dung tin chuong hien tai); 'DK9' = chi DK9 toi quyet nhu lenh thuong.
  dp_now=0.75, dp_proj=0.90, dp_frac=0.903,   # = live_scan KL_NOW_K, KL_PROJ_K, clock_frac(14:25)
  dp_1429=False, dp_frac2=0.92,               # R57: xet them moc 14:29 (data/phut_1430c.json), clock_frac(14:30)
  dp_ghi_tu=None,           # R57 PROD: tu phien nay dung lenh du phong chuong DA BAO (data/du_phong.json), khong dung lai
  ngay_tu=None, ngay_kl=None, ngay_dp=None, ngay_hm=915,   # R63 (31/12/2026): BAO NGAY KHI DU tu phien ngay_tu (signal_spec.bao_ngay_du)
  # LENH HARD (28/10/2026, hard.py): khoa cfg 'hard_orders' — KHONG khai bao o day de prod_config_hash
  # (sha cua CFG + PROD) giu nguyen. Chi lan chay chinh cua produce2 truyen vao; preset / robustness /
  # walk-forward khong co lenh tay.
)

EXTRA = {}   # R30: mang nghien cuu (wave_on [N,S] bool da lui 1 phien, liq [N]) — rong = PROD

class Pos:
    __slots__=('sym','j','ei','epx','sh','peak','b20','b10','part','pyr','sector','bo_low','stage','oi_ok','tgt','eraw','pyr_d','pyr_raw','pyr_adj','x0','xp',
               # LENH HARD (28/10/2026): 'mua' = vi the mo bang Hard Buy, 'them' = Hard Buy them vao vi the bot.
               # adds = [(phien, so co)] cac lan mua THEM (nhoi, Hard) — de biet bao nhieu co da ve tai khoan (T+sell_from).
               'hard','adds',
               # CUA V (R50, 11/11/2026): door='V' = vi the mo bang cua 'pha nen roi giat nguoc chu V'; v_low = day chu V (gia dieu chinh)
               'door','v_low')
    def __init__(s,**kw):
        for k,v in kw.items(): setattr(s,k,v)

# ---------------------------------------------------------------------------
# SAME-SESSION PRIORITY. When several stocks break out on the same day and cash
# or caps bind, the order below decides who gets the money. Every key uses only
# information known at the signal-session close. Ties -> symbol (deterministic).
# Percentile ranks are computed WITHIN the day's candidate set (0 = worst, 1 = best).
# ---------------------------------------------------------------------------
def _pr(vals, higher_better=True):
    n=len(vals)
    if n<=1: return [1.0]*n
    order=sorted(range(n), key=lambda k:(vals[k] if higher_better else -vals[k]))
    out=[0.0]*n
    for r,k in enumerate(order): out[k]=r/(n-1)
    return out

RANKERS=('score','base','oi','score_base','score_oi','score_base_oi','multi','score_sector','pct','score_wave')
# R38 (22/10/2026; PROD = 'score_volr' tu 22/10, anh Son duyet): tieu chi QUAN SAT DUOC truoc ATC (khong dung OrdImb:
# PROD mua do 2 giai doan nen DK9 chua co so luc chon ma). 'rev_score' / 'random' la doi chung.
RANKERS_R38=('volr','rs','mom','fund','tech','liq','score_volr','score_rs','score_mom','score_pct',
             'score_base_volr','multi_obs','rev_score','random')
OBSERVABLE_AT_ATC=('score','base','pct','score_base','score_sector','score_wave')+tuple(
    m for m in RANKERS_R38 if m not in ('rev_score','random'))
_RANK_SEED=[0]
_VW=[None]   # R38: trong so diem trong score_volr (None = 0,5/0,5 nhu ban dau)
def rank_rows(rows, mode='score', held_sectors=()):
    if not rows: return rows
    if mode=='score':          # CURRENT PROD behaviour: CANSLIM score desc, then symbol
        rows.sort(key=lambda r:(-r['sc'], r['sym'])); return rows
    sc=_pr([r['sc'] for r in rows]); bs=_pr([r['base'] for r in rows], False)
    oi=_pr([r['oi'] if r['oi']==r['oi'] else 0.0 for r in rows]); vr=_pr([r['volr'] for r in rows])
    rs=_pr([r['rs'] for r in rows])
    if mode=='base':            key=lambda k:-bs[k]
    elif mode=='oi':            key=lambda k:-oi[k]
    elif mode=='pct':           key=lambda k:-rows[k]['pct']
    elif mode=='score_base':    key=lambda k:-(sc[k]+bs[k])
    elif mode=='score_oi':      key=lambda k:-(sc[k]+oi[k])
    elif mode=='score_base_oi': key=lambda k:-(sc[k]+bs[k]+oi[k])
    elif mode=='multi':         key=lambda k:-(sc[k]+bs[k]+oi[k]+vr[k]+rs[k])
    elif mode=='score_sector':  key=lambda k:(rows[k]['sector'] in held_sectors, -rows[k]['sc'])
    elif mode=='score_wave':    key=lambda k:(not rows[k].get('wv',False), -rows[k]['sc'])   # R30 K8: ma co song nganh (T-1) duoc tien truoc
    elif mode in RANKERS_R38:
        mo=_pr([r.get('mom',0.0) for r in rows]); fu=_pr([r.get('fund',0.0) for r in rows])
        te=_pr([r['sc']-r.get('fund',0.0) for r in rows]); lq=_pr([r.get('liq',0.0) for r in rows])
        pc=_pr([r['pct'] for r in rows])
        if mode=='volr':              key=lambda k:-vr[k]
        elif mode=='rs':              key=lambda k:-rs[k]
        elif mode=='mom':             key=lambda k:-mo[k]
        elif mode=='fund':            key=lambda k:(-fu[k], -rows[k]['sc'])
        elif mode=='tech':            key=lambda k:(-te[k], -rows[k]['sc'])
        elif mode=='liq':             key=lambda k:-lq[k]
        elif mode=='score_volr':      key=(lambda k:-(sc[k]+vr[k])) if _VW[0] is None else (lambda k:-(_VW[0]*sc[k]+(1-_VW[0])*vr[k]))
        elif mode=='score_rs':        key=lambda k:-(sc[k]+rs[k])
        elif mode=='score_mom':       key=lambda k:-(sc[k]+mo[k])
        elif mode=='score_pct':       key=lambda k:-(sc[k]+pc[k])
        elif mode=='score_base_volr': key=lambda k:-(sc[k]+bs[k]+vr[k])
        elif mode=='multi_obs':       key=lambda k:-(sc[k]+bs[k]+vr[k]+rs[k])
        elif mode=='rev_score':       key=lambda k:rows[k]['sc']
        else:                         # random: hat giong theo (ngay, rank_seed) — lap lai duoc
            import random as _r, zlib as _z
            _g=_r.Random(_z.crc32(f"{rows[0].get('_day','')}|{_RANK_SEED[0]}".encode()))
            _rv=[_g.random() for _ in rows]; key=lambda k:_rv[k]
    else: raise ValueError(mode)
    idx=sorted(range(len(rows)), key=lambda k:(key(k), rows[k]['sym']))
    rows[:]=[rows[k] for k in idx]
    return rows

_CACHE={}

# ---------------------------------------------------------------------------
# CUA V (R50, 11/11/2026 — anh Son: "ma pha nen roi giat nguoc chu V len ~20% trong 2 tuan thi giu 8 tuan").
# MOT dinh nghia cho backtest (run), bang theo doi (produce2) va chuong (thresholds.json -> live_scan):
#   nen     : nen 30 phien DO TAI phien i - v_look (truoc khi gay) co bien do <= v_base
#   pha nen : day (gia THAP NHAT / DONG CUA thap nhat, v_low_kind) cua v_win phien gan nhat < day nen x (1 - v_brk)
#   chu V   : dong cua phien i >= day x (1 + v_up); tin hieu = phien DAU TIEN dat (phien truoc chua dat)
#   vu tru  : TOP-N thanh khoan + von hoa + du lich su — nhu cua chinh
# Mac dinh TAT (khong co khoa v_door trong CFG -> prod_config_hash khong doi khi tat).
# ---------------------------------------------------------------------------
V_DEFAULTS=dict(v_win=10, v_up=0.20, v_look=20, v_base=0.24, v_brk=0.03, v_low_kind='close')
def v_tham_so(C):
    return {k:(C.get(k) if C.get(k) is not None else v) for k,v in V_DEFAULTS.items()}

def v_signals(d, I, C, base_rng, TOPN):
    """-> dict(sig [N,K] bool: phien dau tien dat chu V; cond [N,K] bool; low [N,K]: day chu V (gia dieu chinh))."""
    from fa_ind import rmin, shift
    P=v_tham_so(C)
    AC=d['AdjClose']; K=AC.shape[1]
    src=d['AdjLow'] if P['v_low_kind']=='low' else AC
    L=rmin(src, int(P['v_win']))
    blo=shift(I['base_lo'], int(P['v_look'])); brg=shift(base_rng, int(P['v_look']))
    with np.errstate(invalid='ignore'):
        cond=(AC>=L*(1+float(P['v_up']))) & (L<blo*(1-float(P['v_brk']))) & (brg<=float(P['v_base']))
        uni=(mc_hieu_luc(d)>C['min_mktcap']) & (I['nbars']>=C['min_history'])
    if TOPN is not None: uni=uni & TOPN
    cond=cond & uni
    first=cond & ~np.vstack([np.zeros((1,K),dtype=bool), cond[:-1]])
    return dict(sig=first, cond=cond, low=L)

def v_theo_doi(d, I, C, base_rng, TOPN, tls, sect, day_next=None):
    """BANG THEO DOI CUA V cho PHIEN KE TIEP (chuong trong phien, thresholds.json['cua_v']).
    Ma nao phien toi DONG CUA >= gia `can` thi thanh tin hieu cua V theo dung v_signals:
      day    = day chu V cua v_win - 1 phien gan nhat (phien toi ma tao day moi thi khong the +v_up trong 1 phien)
      nen    = nen do tai phien (toi) - v_look, da bi pha (day < day nen x (1 - v_brk)), bien do <= v_base
      chua o trang thai chu V o phien cuoi (tin hieu = phien DAU TIEN dat)
      vu tru = TOP-N + von hoa + lich su o phien cuoi; khong bi cong rui ro chan (v_fa)
    Chi giu ma `can` nam trong bien do tran cua phien toi (HOSE 7%, HNX 10%). Gia tra ve = gia THO (dong)."""
    from fa_ind import rmin
    P=v_tham_so(C); W=int(P['v_win']); look=int(P['v_look'])
    AC=d['AdjClose']; PC=d['PriceClose']; N,K=AC.shape
    if N<look+W+2: return []
    src=d['AdjLow'] if P['v_low_kind']=='low' else AC
    V=v_signals(d, I, C, base_rng, TOPN)
    Lp=np.nanmin(src[N-(W-1):N], axis=0) if W>1 else np.full(K,np.nan)
    kb=N-look                                   # phien (toi) - v_look  => chi so N - look trong mang hien co
    blo=I['base_lo'][kb]; brg=base_rng[kb]
    uni=(mc_gan_nhat(d)[-1]>C['min_mktcap']) & (I['nbars'][-1]>=C['min_history'])
    if TOPN is not None: uni=uni & TOPN[-1]
    with np.errstate(invalid='ignore'):
        ok=uni & (Lp<blo*(1-float(P['v_brk']))) & (brg<=float(P['v_base'])) & ~V['cond'][-1] & (AC[-1]>0) & (PC[-1]>0)
    out=[]
    for j in np.where(ok)[0]:
        sym=str(d['sym'][j]); fx=float(PC[-1,j]/AC[-1,j])
        can=float(Lp[j])*(1+float(P['v_up']))*fx
        import san_ngay as SG       # phien toi: tu 24/12/2026 ma HNX cu theo bien do HOSE
        bien={'HNX':0.10,'UPCOM':0.15}.get(SG.san_phien(sym, d['exch'][j], day_next or d['cal'][-1]).upper(),0.07)
        if can>float(PC[-1,j])*(1+bien)+1e-6: continue          # ngoai bien do tran phien toi
        rmul=1.0
        if C.get('v_fa','gate')!='off':
            tl=tls.get(sym); f=as_of(tl,day_next) if (tl and day_next is not None) else (as_of(tl,dt.date.fromisoformat(str(d['cal'][-1]))) if tl else None)
            if f is None: continue
            blk,_w,rmul=risk_gate(sym,f)
            if blk: continue
        vm=I['vma20'][-1,j]
        out.append(dict(sym=sym, exch=str(d['exch'][j]), sector=sect.get(sym,'Khác'), rmul=float(rmul),
                        can=round(can), day=round(float(Lp[j])*fx), dong_cua=round(float(PC[-1,j])),
                        can_pct=round((can/float(PC[-1,j])-1)*100,2),
                        vma20=(round(float(vm)) if vm==vm else None)))
    out.sort(key=lambda x:(x['can_pct'], x['sym']))
    return out

def mc_gan_nhat(d):
    """Von hoa > 0 gan nhat tinh TOI HET phien i (MarketCap trong / 0 -> so truoc do). Cache theo mang."""
    MC=d['MarketCap']
    c=_CACHE.get('_mc_ff')
    if c is not None and c[0] is MC: return c[1]
    x=MC.astype(np.float32).copy()
    x[~(x>0)]=np.nan
    for i in range(1,x.shape[0]):
        m=np.isnan(x[i])
        if m.any(): x[i,m]=x[i-1,m]
    _CACHE['_mc_ff']=(MC,x)
    return x

def mc_hieu_luc(d):
    """VON HOA DUNG CHO DIEU KIEN 'Von hoa >= 1.000 ty' — PROD tu R45 (04/11/2026, anh Son chot):
    von hoa cua phien t-1 (so DA CHOT, khong bi FireAnt dien tre nhu TCH 04/11/2026); phien t-1
    trong / 0 -> so > 0 gan nhat truoc do. Backtest 2019-11/2026: +1.232,4%, PF 5,11, DD 10,72%,
    215 lenh (PROD cu +1.174,9%, PF 4,87, 216 lenh — khac duy nhat KSB 20/02/2020).
    signal_spec.evaluate() dung sp['mc_last'] = mc_gan_nhat phien t-1 (spec_export) -> parity.
    Den thi truong (regime2) van dung MarketCap goc: KHONG doi."""
    MC=d['MarketCap']
    c=_CACHE.get('_mc_eff')
    if c is not None and c[0] is MC: return c[1]
    x=mc_gan_nhat(d)
    g=np.full_like(x,np.nan); g[1:]=x[:-1]
    _CACHE['_mc_eff']=(MC,g)
    return g

_PHUT_F='data/phut_chot.json'
def phut_chot():
    """{ma: {ngay: [hm, gia, cao, thap, kl, gtgd]}} — trang thai luy ke truoc gio chot (signal_spec.trang_thai_phut),
    gia THO. Khong co file -> {} (moi phien xep bang so dong cua nhu cu)."""
    if '_phut' not in _CACHE:
        try: _CACHE['_phut']=json.load(open(_PHUT_F))
        except Exception: _CACHE['_phut']={}
    return _CACHE['_phut']

def chot_rows(i, d, I, tls, sect, C, rows_close, held, day, base_rng, MCE, RNG):
    """R48 — ung vien lenh do CHOT TRUOC 14:25 cua phien i (signal_spec.chot_du, dung chung voi live).
    rows_close: ung vien dong cua (screen, bo DK9) -> biet toi ma chot con du DK1-8 khong.
    oi_ok = DK9 dong cua dat VA dong cua van du DK1-8; khong thi lenh do truot -> ban T+sell_from."""
    import signal_spec as _SP
    from spec_export import sp_ma as _spm
    PH=phut_chot(); ds=str(d['cal'][i])
    if not PH or i<1: return []
    S=d['sym']; PC=d['PriceClose']; AC=d['AdjClose']; PB=d['PriceBasic']
    cr={r['sym'] for r in rows_close}
    _OI=_oi_arr(d, I, C); out=[]
    for sym, by in PH.items():
        st=by.get(ds)
        if not st or sym in held: continue
        j=_SYMJ(d).get(sym)
        if j is None: continue
        if not (PC[i,j]==PC[i,j] and AC[i,j]==AC[i,j] and AC[i,j]>0): continue
        sp=_spm(d, I, tls, sect, C, i-1, j, day, MCE=MCE, rng=RNG)
        if sp is None: continue
        ar=float(PC[i,j]/AC[i,j])
        res=_SP.chot_du(sp, st, float(PB[i,j]), C, ar=ar)
        if not res['ok']: continue
        oi=float(_OI[i,j])
        out.append(dict(sc=float(res['score']),j=int(j),sym=sym,rmul=float(sp['rmul']),
                        bm=(1.2 if base_rng[i,j]<=0.10 else 1.0),pts=dict(sp.get('pts_static') or {}),
                        base=float(base_rng[i,j]),oi=oi,oi_ok=bool(oi>=C['ordimb_min']) and (sym in cr),
                        volr=float(res['volr']),rs=float(sp.get('rs_prev') or 0.0),mom=float(sp.get('mom_prev') or 0.0),
                        pct=float(res['pct']),sector=sect.get(sym,'Khác'),
                        fund=float(sum((sp.get('pts_static') or {}).get(k,0) for k in ('C1','C2','C3','A1','A2'))),
                        liq=float(I['tvma20'][i-1,j]) if not np.isnan(I['tvma20'][i-1,j]) else 0.0,_day=ds,
                        fill_adj=float(res['gia'])/ar, fill_raw=float(res['gia']), chot=int(res['phut']),
                        dat_dk18_dong_cua=(sym in cr)))
    return out

_PHUT2_F='data/phut_1430c.json'
def phut_chot2():
    """R57: trang thai luy ke toi het phut 14:29 (cung khuon phut_chot, gia THO) — research/r57 dung."""
    if '_phut2' not in _CACHE:
        try: _CACHE['_phut2']=json.load(open(_PHUT2_F))
        except Exception: _CACHE['_phut2']={}
    return _CACHE['_phut2']

def dp_rows(i, d, I, tls, sect, C, rows_close, held, day, base_rng, MCE, RNG):
    """R57 (NGHIEN CUU) — phien KHONG co ma chot 14:25: ma chuong live bao MUA DU PHONG ATC (live_scan.du_phong_ok)
    o moc 14:25, hoac (dp_1429) moc 14:29 neu 14:25 chua du. Dieu kien: chi thieu KL/GTGD; KL >= dp_now x san;
    KL / phan phien da qua >= dp_proj x san; GTGD du phong >= san. Gia vao = GIA LUC CHUONG BAO (anh Son chot 27/11).
    oi_ok: ma van du DK1-8 luc dong cua -> DK9 nhu thuong; ma hut luc dong cua -> 'T3' ban T+sell_from, 'DK9' chi DK9."""
    import signal_spec as _SP
    from spec_export import sp_ma as _spm
    ds=str(d['cal'][i])
    if C.get('dp_ghi_tu') and ds >= str(C['dp_ghi_tu']):
        return dp_rows_ghi(i, d, I, tls, sect, C, rows_close, held, day, base_rng, MCE, RNG)
    moc=[(phut_chot(), float(C.get('dp_frac') or 0.903))]
    if C.get('dp_1429'): moc.append((phut_chot2(), float(C.get('dp_frac2') or 0.92)))
    if i<1 or not moc[0][0]: return []
    S=d['sym']; PC=d['PriceClose']; AC=d['AdjClose']; PB=d['PriceBasic']
    cr={r['sym'] for r in rows_close}
    _OI=_oi_arr(d, I, C); out=[]; vf=float(C['vol_floor'])
    syms=set()
    for PH,_ in moc: syms |= {s_ for s_, by in PH.items() if ds in by}
    for sym in sorted(syms):
        if sym in held: continue
        j=_SYMJ(d).get(sym)
        if j is None: continue
        if not (PC[i,j]==PC[i,j] and AC[i,j]==AC[i,j] and AC[i,j]>0): continue
        sp=_spm(d, I, tls, sect, C, i-1, j, day, MCE=MCE, rng=RNG)
        if sp is None: continue
        ar=float(PC[i,j]/AC[i,j]); hit=None
        for PH, F in moc:
            st=(PH.get(sym) or {}).get(ds)
            if not st: continue
            res=_SP.chot_du(sp, st, float(PB[i,j]), C, ar=ar)
            miss=set(res['missing'] or [])
            if res.get('volr') is None or res.get('score') is None: continue
            if miss and not miss <= {'vol','gtgd'}: continue
            volr=float(res['volr'])
            if 'vol' in miss and not (volr >= float(C.get('dp_now',0.75))*vf and volr/F >= float(C.get('dp_proj',0.90))*vf): continue
            if 'gtgd' in miss and not (float(st[5])/F >= float(C['gtgd_min'])): continue
            hit=(res, st); break
        if hit is None: continue
        res, st = hit
        oi=float(_OI[i,j]); dk9=bool(oi>=C['ordimb_min'])
        oi_ok = dk9 if (sym in cr or C.get('dp_vao')=='DK9') else False
        out.append(dict(sc=float(res['score']),j=int(j),sym=sym,rmul=float(sp['rmul']),
                        bm=(1.2 if base_rng[i,j]<=0.10 else 1.0),pts=dict(sp.get('pts_static') or {}),
                        base=float(base_rng[i,j]),oi=oi,oi_ok=oi_ok,
                        volr=float(res['volr']),rs=float(sp.get('rs_prev') or 0.0),mom=float(sp.get('mom_prev') or 0.0),
                        pct=float(res['pct'] or 0.0),sector=sect.get(sym,'Khác'),
                        fund=float(sum((sp.get('pts_static') or {}).get(k,0) for k in ('C1','C2','C3','A1','A2'))),
                        liq=float(I['tvma20'][i-1,j]) if not np.isnan(I['tvma20'][i-1,j]) else 0.0,_day=ds,
                        fill_adj=float(res['gia'])/ar, fill_raw=float(res['gia']),
                        dp=True, dp_phut=int(res['phut']), wv=False, dat_dk18_dong_cua=(sym in cr)))
    return out

_DPG_F='data/du_phong.json'
def du_phong_ghi():
    """R57 PROD: {phien: {sym, luc, gia (dong, tho), volr, du_phong}} = lenh du phong CHUONG DA BAO that
    (nguyensoninvest/du_phong.json, live_scan.ghi_du_phong; daily.yml keo ve)."""
    if '_dpg' not in _CACHE:
        try: _CACHE['_dpg']=json.load(open(_DPG_F, encoding='utf-8'))
        except Exception: _CACHE['_dpg']={}
    return _CACHE['_dpg']

_NK_F='data/live_chuong.json'
def nhat_ky_chuong(ds):
    """Tap khoa chuong DA GUI cua phien ds (nguyensoninvest/live.json `alerted`, daily.yml keo ve), None = khong co nhat ky phien do."""
    if '_nk' not in _CACHE:
        try: _CACHE['_nk']=json.load(open(_NK_F, encoding='utf-8'))
        except Exception: _CACHE['_nk']={}
    al=(_CACHE['_nk'] or {}).get('alerted') or {}
    return set(al.get('syms') or []) if (al.get('session')==ds and _CACHE['_nk'].get('ntfy_cai')) else None

def loc_khong_bao(i, d, rows, C):
    """Chuong va bo may phai la MOT (anh Son 30/12/2026, ca VBB): chuong mua do chi keu cho ma chot 14:10 hoac ma du phong
    (co ban ghi). Ma con lai chi du dieu kien khi san da dong — khach khong duoc bao, khong mua duoc -> bo may cung khong ghi.
    Chi bo khi BIET CHAC: (a) co nen phut truoc gio chot cua dung ma + phien do; hoac (b) thieu nen phut (Vietcap hong, ban dung
    21:01 ngay 30/12 -> VBB lot vao so) nhung co NHAT KY CHUONG cua phien do (live.json `alerted`) va khong co khoa 'D:<ma>'.
    Thieu ca hai -> giu cach cu, de khong lam mat lenh chuong da bao that. Chi ap tu C['chi_vao_khi_bao_tu'], lich su truoc do khong doi."""
    tu=C.get('chi_vao_khi_bao_tu'); ds=str(d['cal'][i])
    if not tu or ds < str(tu): return rows
    PH=phut_chot(); nk=nhat_ky_chuong(ds)
    return [r for r in rows if r.get('chot') or r.get('dp') or ('D:'+r['sym'] in nk if nk is not None else ds not in (PH.get(r['sym']) or {}))]

def dp_rows_ghi(i, d, I, tls, sect, C, rows_close, held, day, base_rng, MCE, RNG):
    """Tu phien dp_ghi_tu: bo may vao DUNG ma chuong da bao du phong, DUNG gia luc bao (khong dung lai).
    Khong co ban ghi phien do -> khong co lenh du phong."""
    from spec_export import sp_ma as _spm
    import signal_spec as _SP
    ds=str(d['cal'][i]); rec=du_phong_ghi().get(ds)
    if not rec or not rec.get('sym') or not rec.get('gia'): return []
    sym=str(rec['sym'])
    if sym in held: return []
    j=_SYMJ(d).get(sym)
    if j is None: return []
    PC=d['PriceClose']; AC=d['AdjClose']; PB=d['PriceBasic']
    if not (PC[i,j]==PC[i,j] and AC[i,j]==AC[i,j] and AC[i,j]>0): return []
    sp=_spm(d, I, tls, sect, C, i-1, j, day, MCE=MCE, rng=RNG)
    if sp is None: return []
    ar=float(PC[i,j]/AC[i,j]); cr={r['sym'] for r in rows_close}
    st=(phut_chot().get(sym) or {}).get(ds)
    res=_SP.chot_du(sp, st, float(PB[i,j]), C, ar=ar) if st else {}
    sc=res.get('score') if res.get('score') is not None else float(C.get('score_floor', 45))
    oi=float(_oi_arr(d, I, C)[i,j]); dk9=bool(oi>=C['ordimb_min'])
    gia=float(rec['gia'])
    return [dict(sc=float(sc),j=int(j),sym=sym,rmul=float(sp['rmul']),
                 bm=(1.2 if base_rng[i,j]<=0.10 else 1.0),pts=dict(sp.get('pts_static') or {}),
                 base=float(base_rng[i,j]),oi=oi,oi_ok=(dk9 if (sym in cr or C.get('dp_vao')=='DK9') else False),
                 volr=float(rec.get('volr') or res.get('volr') or 0.0),rs=float(sp.get('rs_prev') or 0.0),
                 mom=float(sp.get('mom_prev') or 0.0),pct=float(gia/float(PB[i,j])-1) if PB[i,j]>0 else 0.0,
                 sector=sect.get(sym,'Khác'),
                 fund=float(sum((sp.get('pts_static') or {}).get(k,0) for k in ('C1','C2','C3','A1','A2'))),
                 liq=float(I['tvma20'][i-1,j]) if not np.isnan(I['tvma20'][i-1,j]) else 0.0,_day=ds,
                 fill_adj=gia/ar, fill_raw=gia, dp=True, dp_ghi=True, dp_luc=rec.get('luc'), ngay=(rec.get('kieu')=='ngay'), wv=False,
                 dat_dk18_dong_cua=(sym in cr))]

def _SYMJ(d):
    k=id(d['sym'])
    if _CACHE.get('_symj_k')!=k:
        _CACHE['_symj']={str(x):n for n,x in enumerate(d['sym'])}; _CACHE['_symj_k']=k
    return _CACHE['_symj']

def load():
    if 'd' not in _CACHE:
        d=fa_build(); _CACHE['d']=d
        _CACHE['I']=indicators(d)
        fu=parse_funda('data/funda_raw2.json')
        _CACHE['tls']={s:funda_timeline(r) for s,r in fu.items() if r}
        try: _CACHE['sect']=json.load(open('data/sector2.json'))
        except Exception: _CACHE['sect']={}
        from engine import load_sector_groups
        load_sector_groups(_CACHE['sect'])
    return _CACHE['d'], _CACHE['I'], _CACHE['tls'], _CACHE['sect']

def lap_gia(A):
    """Gia gan nhat con giao dich (lap cac phien trong o giua / cuoi)."""
    k=np.where(np.isnan(A),0,np.arange(A.shape[0])[:,None]); np.maximum.accumulate(k,axis=0,out=k)
    return np.take_along_axis(A,k,axis=0)

_CHAN={}
def chan_vao(d, I, C, i):
    """{j: ly do} — ma KHONG duoc mo lenh o phien SAU phien i (chi dung so den het phien i). MOT dinh nghia cho bo may,
    dac ta chuong (spec_export), watchlist (screener), tra cuu (lookup).
      cam_duoi      : da du gia tang + KL + GTGD trong `cam_duoi` phien gan nhat -> mua phien sau la MUA DUOI.
      gtgd_giua_min : GTGD o giua (trung vi) cua 20 phien. KHONG dung trung binh: VBB 30/12/2026 16/20 phien duoi 1 ty,
                      4 phien dot bien day trung binh len 26 ty -> lot TOP120.
      do_nong       : GTGD TB 20 phien / TB 120 phien truoc 20 phien do. Tren max = tien da vao o at TRUOC khi bung (de la
                      stage 3 / but pha gia); duoi min = dong tien da rut.
    CHI ap cho cua chinh. Cua V giu nguyen (ap vao thi mat DBC 04/2020, CMG 12/2026; ca ky +2.759% -> +2.157%)."""
    n=int(C.get('cam_duoi') or 0); g=C.get('gtgd_giua_min'); h=C.get('do_nong')
    if i<0 or not (n or g or h): return {}
    k=(int(i), n, g, tuple(h or ()), C['vol_floor'], C['gtgd_min'])
    if _CHAN.get('k')==k and _CHAN['d'] is d and _CHAN['I'] is I: return _CHAN['v']
    out={}
    if g:
        x=np.median(np.nan_to_num(d['TotalValue'][max(0,i-19):i+1]),axis=0)
        for j in np.where(x<float(g))[0]:
            out[int(j)]=f'Thanh khoản mỏng: quá nửa số phiên trong 20 phiên giao dịch dưới {float(g)/1e9:.0f} tỷ'
    if h and i>=139:
        T=np.nan_to_num(d['TotalValue'][i-139:i+1]).astype('f8'); r=T[120:].mean(0)/np.maximum(T[:120].mean(0),1.0)
        for j in np.where((r<float(h[0]))|(r>float(h[1])))[0]:
            v=f'{r[j]:.1f}'.replace('.',',') if r[j]<100 else 'hơn 100'
            out.setdefault(int(j), f'Thanh khoản đã quá nóng trước khi bùng nổ: gấp {v} lần 6 tháng trước đó' if r[j]>float(h[1])
                                   else f'Dòng tiền đang rút: thanh khoản chỉ bằng {v} lần 6 tháng trước đó')
    for q in range(max(0,i-n+1), i+1) if n else ():
        with np.errstate(invalid='ignore'):
            b=((I['pct'][q]>=(I['thr_hard'] if C['hard_ceiling'] else I['thr_ls'])[q])
               & (I['volr'][q]>=C['vol_floor']) & (d['TotalValue'][q]>=C['gtgd_min']))
        ng=str(d['cal'][q])[:10]
        for j in np.where(b)[0]: out.setdefault(int(j), f'Đã bùng nổ phiên {ng[8:10]}/{ng[5:7]}, không mua đuổi')
    _CHAN.update(k=k, v=out, d=d, I=I)
    return out

def screen(i, d, I, tls, sect, C, TOPN, base_rng, base_ok, trig, day, held=(),
           blocked=None, ignore_ordimb=False):
    """THE production entry screen for session i (every condition except capital).
    Single source of truth: run() calls it, and tests/test_parity.py compares the
    live scanner's signal_spec.evaluate() against it session by session."""
    S=d['sym']; AC=d['AdjClose']; AH=d['AdjHigh']; AL_=d['AdjLow']; MC=mc_hieu_luc(d); TV=d['TotalValue']
    uni = TOPN[i] if TOPN is not None else np.ones(len(S),dtype=bool)
    _volok = I['volr'][i]>=C['vol_floor']
    if C.get('ceil_vol_floor') is not None:     # research: closes AT the ceiling may pass on less volume
        _volok = _volok | ((I['pct'][i]>=I['thr_hard'][i]-0.001) & (I['volr'][i]>=C['ceil_vol_floor']))
    cand=np.where(trig[i] & uni & (MC[i]>C['min_mktcap']) & (I['nbars'][i]>=C['min_history'])
                  & _volok & (TV[i]>=C['gtgd_min'])
                  & (I['volat20'][i]>=C['volat_min'])
                  & base_ok[i])[0]
    rows=[]; _cv=chan_vao(d, I, C, i-1)
    for j in cand:
        sym=str(S[j])
        if sym in held or int(j) in _cv: continue
        if C['use_cond8'] and AC[i,j] < (AH[i,j]+AL_[i,j])/2: continue
        if C['use_cond6'] and I['volr'][i,j]>C['vol_ceil']: continue
        _OI = _oi_arr(d, I, C)
        oi_ok = bool(_OI[i,j]>=C['ordimb_min'])
        # Two-stage research mode: Cond9 is NOT observable at the signal close,
        # so the candidate set is built without it and Cond9 is only used the
        # next morning to confirm (top up) or abort (sell the probe).
        if C['use_ordimb'] and not oi_ok and not ignore_ordimb: continue
        # research: pre-filter for the two-stage ATC probe using an intraday-observable proxy
        if C.get('pre_proxy') and not (_oi_arr(d, I, dict(oi_proxy=C['pre_proxy']))[i,j] >= C.get('pre_min', 0.0)): continue
        if C.get('pre_set') is not None and (str(day), sym) not in C['pre_set']: continue
        if C['use_fnet'] and not (I['fnet'][i,j]>=0): continue
        if C['rs_min'] and not (I['rs'][i,j]>=C['rs_min']): continue
        tl=tls.get(sym)
        f=as_of(tl,day) if tl else None
        if f is None: continue
        blk,why,rmul=risk_gate(sym,f)
        if blk:
            if blocked is not None:
                k=(why or 'NA').split()[0]; blocked[k]=blocked.get(k,0)+1
            continue
        npg=f.get('npat_yoy')
        if npg is not None and C.get('dk5_lo',0.0)<=npg<C.get('dk5_hi',0.25): continue        # DK5
        sc,pts=canslim_score(f, I['rs'][i,j], I['mom3'][i,j],
                float(AC[i,j]/I['hi52'][i,j]-1) if I['hi52'][i,j]>0 else None,
                float(I['volr'][i,j]), float(I['tvma20'][i,j]))
        if sc<C['score_floor']: continue
        bm=1.2 if base_rng[i,j]<=0.10 else 1.0
        rows.append(dict(sc=float(sc),j=int(j),sym=sym,rmul=rmul,bm=bm,pts=pts,
                         base=float(base_rng[i,j]),oi=float(_OI[i,j]),oi_ok=oi_ok,
                         volr=float(I['volr'][i,j]),rs=float(I['rs'][i,j]) if not np.isnan(I['rs'][i,j]) else 0.0,
                         mom=float(I['mom3'][i,j]) if not np.isnan(I['mom3'][i,j]) else 0.0,
                         pct=float(I['pct'][i,j]),sector=sect.get(sym,'Khác'),
                         fund=float(sum(pts.get(k,0) for k in ('C1','C2','C3','A1','A2'))),
                         liq=float(I['tvma20'][i,j]) if not np.isnan(I['tvma20'][i,j]) else 0.0,
                         _day=str(day)))
    return rows

def _trig_thr(d, thr, C):
    """Condition-1 threshold per symbol. trig_hose / trig_hnx override the fa_ind
    defaults (research); PROD sets them EQUAL to fa_ind.THR_* so live/spec/lookup,
    which read I['thr'], stay identical to the backtest."""
    if C.get('hard_ceiling') or C.get('trig_pct') is not None:
        return thr
    import san_ngay as SG
    hnx = SG.ma_tran(d)         # 28/12/2026 HNX sang HOSE: moc theo tung phien, khong theo nhan san hien tai
    if C.get('trig_hose') is not None:
        thr = np.where(~hnx, np.float32(C['trig_hose']), thr).astype(np.float32)
    if C.get('trig_hnx') is not None:
        thr = np.where(hnx, np.float32(C['trig_hnx']), thr).astype(np.float32)
    return thr

_OIC = {}
def _oi_arr(d, I, C):
    """Condition-9 array. Default = exact OrdImb (needs order COUNTS, published after the
    close). Research proxies that only need data observable DURING the session:
      'qty'      : BuyQuantity/SellQuantity of today (order quantities, no counts)
      'qty_cr1'  : today's quantity ratio x YESTERDAY's count ratio SellCount/BuyCount
      'qty_cr5'  : today's quantity ratio x mean count ratio of the previous 5 sessions"""
    k = C.get('oi_proxy')
    if not k:
        return I['ordimb']
    if k not in _OIC:
        BQ, SQ, BC, SC = d['BuyQuantity'], d['SellQuantity'], d['BuyCount'], d['SellCount']
        qr = BQ / np.where(SQ > 0, SQ, np.nan)
        cr = SC / np.where(BC > 0, BC, np.nan)
        if k == 'qty':
            a = qr
        elif k == 'qty_cr1':
            a = qr * np.vstack([np.full((1, cr.shape[1]), np.nan), cr[:-1]])
        elif k == 'lag1':
            a = np.vstack([np.full((1, I['ordimb'].shape[1]), np.nan), I['ordimb'][:-1]])
        elif k == 'lag5':
            from fa_ind import sma, shift
            a = shift(sma(I['ordimb'], 5), 1)
        elif k == 'qty_cr5':
            from fa_ind import sma, shift
            a = qr * shift(sma(cr, 5), 1)
        else:
            raise ValueError(k)
        _OIC[k] = a.astype(np.float32)
    return _OIC[k]

_BRL = {}
def _base_rng_len(d, n):
    if n not in _BRL:
        from fa_ind import rmax, rmin, shift
        AC = d['AdjClose']; hi = shift(rmax(AC, n), 1); lo = shift(rmin(AC, n), 1)
        _BRL[n] = (hi - lo) / np.where(lo > 0, lo, np.nan)
    return _BRL[n]

def prep_masks(d, I, C):
    """Arrays screen() needs, built exactly as run() builds them."""
    base_rng=(I['base_hi']-I['base_lo'])/np.where(I['base_lo']>0,I['base_lo'],np.nan)
    if int(C.get('base_len',30))!=30:          # research knob: indicators are built with 30
        base_rng=_base_rng_len(d, int(C['base_len']))
    shelf_rng=(I['sh_hi']-I['sh_lo'])/np.where(I['sh_lo']>0,I['sh_lo'],np.nan)
    TOPN=None
    if C.get('use_top_liquid'):
        from vn300 import build_topn
        TOPN=build_topn(I, int(C.get('top_n',300)))
    base_ok=(base_rng<=C['base_range'])
    if C['use_shelf']: base_ok=base_ok|(shelf_rng<=C['shelf_range'])
    _thr=(I['thr_hard'] if C['hard_ceiling'] else I['thr_ls'])
    if C.get('trig_pct') is not None: _thr=np.full_like(_thr, float(C['trig_pct']))
    _thr=_trig_thr(d, _thr, C)
    trig=I['pct']>=_thr
    return base_rng, base_ok, TOPN, trig

_RESEARCH_DEFAULTS = dict(re_cfo_warn=False, icr_cfo_rescue=False, cfo_icr_min=3.0,
                          cfo_mode='hard', cfo_warn_mul=0.5, cfo_growth_min=0.30)

def reset_research_state():
    """engine.CFG la bien toan cuc: run() ghi cac nut nghien cuu CFO/ICR vao do. Sau moi lan
    chay (ke ca khi loi) dua ve gia tri PROD, de chuong / trang / lop quan sat goi risk_gate
    sau mot lan chay nghien cuu KHONG bao gio thua huong cfo_mode khac 'hard' (R29, 28/09/2026)."""
    import engine as _eng
    _eng.CFG.update(_RESEARCH_DEFAULTS)

def run(cfg=None, log=True):
    try:
        return _run_core(cfg, log)
    finally:
        reset_research_state()

def _run_core(cfg=None, log=True):
    C=dict(CFG); C.update(cfg or {})
    import engine as _eng
    _eng.CFG['re_cfo_warn']=C.get('re_cfo_warn',False)
    _eng.CFG['icr_cfo_rescue']=C.get('icr_cfo_rescue',False)
    _eng.CFG['cfo_icr_min']=C.get('cfo_icr_min',3.0)   # dong bo co sang risk_gate
    _eng.CFG['cfo_mode']=C.get('cfo_mode','hard')
    _eng.CFG['cfo_warn_mul']=C.get('cfo_warn_mul',0.5)
    _eng.CFG['cfo_growth_min']=C.get('cfo_growth_min',0.30)
    import allocator as AL
    _rng=np.random.default_rng(int(C.get('miss_seed',1)))
    _fm=set(tuple(x) for x in (C.get('force_miss') or []))
    cands_log=[]; pend=[]   # pend: two-stage partial positions waiting for Cond9
    d,I,tls,sect = load()
    # Truot gia hai chieu. Khong khai bao rieng thi ca hai bang 'slip' — y het ban cu.
    SB = C['slip'] if C.get('slip_buy')  is None else float(C['slip_buy'])
    SS = C['slip'] if C.get('slip_sell') is None else float(C['slip_sell'])
    R=build_regime(d,I,C)
    cal=d['cal']; S=d['sym']; N=len(cal)
    PX=d['PriceClose']; AC=d['AdjClose']; AH=d['AdjHigh']; AL_=d['AdjLow']; AO=d['AdjOpen']
    def _expo(pos, sym, sec, i, nav, extra=0.0):
        # (vi the, nganh, tong) / NAV sau khi khop — chi de GHI NHAN (x0 luc vao, xp luc nhoi)
        _v = lambda q: (AV[i,q.j] if AV[i,q.j]==AV[i,q.j] else q.epx)*q.sh
        me = extra + sum(_v(q) for s_, q in pos.items() if s_ == sym)
        se = extra + sum(_v(q) for q in pos.values() if q.sector == sec)
        to = extra + sum(_v(q) for q in pos.values())
        return (round(float(me/nav),4), round(float(se/nav),4), round(float(to/nav),4)) if nav > 0 else None
    # ---------- LENH HARD: gom theo phien (hard.py) ----------
    # Lenh co ngay khong phai phien giao dich (vd ngay le) -> phien giao dich KE TIEP. Lenh cua
    # phien chua co du lieu (ngay > phien cuoi) -> cho (pending), chua ap, van huy duoc tren trang.
    _HB={}; _HLOG=[]; _HPEND=[]
    _S_idx={str(x):k for k,x in enumerate(S)}
    _N_end=(min(N,int(np.searchsorted(cal,C['end'],side='right'))) if C.get('end') else N)
    for _o in (C.get('hard_orders') or []):
        _ii=int(np.searchsorted(cal,_o['ngay']))
        if _ii>=len(cal):
            _HPEND.append(dict(_o, ly_do='phiên chưa có dữ liệu — chờ bản dựng sau phiên này')); continue
        if _ii<int(np.searchsorted(cal,C['start'])) or _ii>=_N_end: continue
        _HB.setdefault(_ii,[]).append(_o)
    def _buoc(px, ex):
        e=str(ex or 'HOSE').upper()
        if e not in ('HOSE','HSX'): return 100.0
        return 10.0 if px<10000 else (50.0 if px<50000 else 100.0)
    def _bien(i, j):
        """(tran, san, tham chieu) THO cua phien i — PriceBasic (co tinh quyen), lui ve dong cua phien truoc."""
        ref=float(d['PriceBasic'][i,j]) if 'PriceBasic' in d else float('nan')
        if not (ref==ref and ref>0): ref=float(PX[i-1,j]) if i>0 else float('nan')
        if not (ref==ref and ref>0): return None
        import san_ngay as SG
        ex=SG.san_phien(d['sym'][j], d['exch'][j], cal[i]) if 'exch' in d else 'HOSE'
        b={'HNX':0.10,'UPCOM':0.15}.get(ex.upper(),0.07)
        hi=ref*(1+b); lo=ref*(1-b)
        hi=np.floor(round(hi/_buoc(hi,ex),6))*_buoc(hi,ex); lo=np.ceil(round(lo/_buoc(lo,ex),6))*_buoc(lo,ex)
        return float(hi), float(lo), ref, ex
    def _ghi(o, i, ok, ly_do, **kw):
        _HLOG.append(dict(id=o['id'], loai=o['loai'], sym=o['sym'], ngay=o['ngay'], phien=str(cal[i]),
                          gia=o['gia'], pct_nav=o.get('pct_nav'), phan=o.get('phan'), ok=bool(ok), ly_do=ly_do, **kw))
    def _hard_phien(i, orders, pos, cash):
        for o in orders:
            j=_S_idx.get(o['sym'])
            if j is None: _ghi(o,i,False,'không có dữ liệu mã này'); continue
            ac=AC[i,j]; ar=d['AdjRatio'][i,j]
            if np.isnan(ac) or not (ar==ar and ar>0): _ghi(o,i,False,'mã không giao dịch phiên này'); continue
            raw=float(o['gia'])*1000.0
            bd=_bien(i,j)
            if bd is None: _ghi(o,i,False,'không có giá tham chiếu phiên này'); continue
            tran,san,ref,ex=bd; tol=_buoc(raw,ex)+raw*0.001
            if not (san-tol<=raw<=tran+tol):
                _ghi(o,i,False,'giá %.2f ngoài biên độ phiên (sàn %.2f – trần %.2f)'%(raw/1000,san/1000,tran/1000)); continue
            if o.get('tran') is not None and o.get('san') is not None and not (o['san']*1000-1e-6<=raw<=o['tran']*1000+1e-6):
                _ghi(o,i,False,'giá ngoài biên độ trang đã kiểm lúc bấm'); continue
            fill=raw/float(ar)                         # gia DIEU CHINH tuong ung gia tho anh dien
            _dg=lambda q:(AV[i,q.j] if AV[i,q.j]==AV[i,q.j] else q.epx)*q.sh
            p=pos.get(o['sym'])
            if o['loai']=='ban':
                if p is None:
                    _ban_nay=any(t['sym']==o['sym'] and t['exit']==str(cal[i]) for t in trades[-50:])
                    _ghi(o,i,False,'bot đã bán hết mã này trong phiên (luật thoát)' if _ban_nay else 'hệ thống không cầm mã này'); continue
                held=i-p.ei; sf=int(C.get('sell_from',2) or 2)
                if held<sf: _ghi(o,i,False,'hàng chưa về (mua phiên %s, bán được từ T+%d)'%(str(cal[p.ei]),sf)); continue
                if getattr(p,'stage',0)==1: _ghi(o,i,False,'lệnh dò chưa xác nhận ĐK9'); continue
                want=p.sh if o['phan']>=1 else int(p.sh*o['phan']//100*100)
                if p.sh-want<100: want=p.sh
                if want<100: _ghi(o,i,False,'không đủ 1 lô 100 cp để bán'); continue
                chua_ve=sum(a for (ia,a) in (getattr(p,'adds',None) or []) if i-ia<sf)
                if want>p.sh-chua_ve: _ghi(o,i,False,'%d cp mua thêm chưa về tài khoản'%chua_ve); continue
                frac=1.0 if want>=p.sh else want/p.sh
                got=want*fill*(1-C['fee_sell']-SS); cash+=got
                trades.append(dict(sym=str(o['sym']),sector=p.sector,entry=str(cal[p.ei]),exit=str(cal[i]),
                    entry_px=round(float(p.epx),2),exit_px=round(float(fill),2),held=int(held),
                    entry_raw=round(float(getattr(p,'eraw',np.nan)),2),exit_raw=round(raw,2),
                    x0=getattr(p,'x0',None),xp=getattr(p,'xp',None),
                    pyr_date=getattr(p,'pyr_d',None),pyr_raw=getattr(p,'pyr_raw',None),pyr_adj=getattr(p,'pyr_adj',None),
                    pnl_pct=round(float(fill*(1-C['fee_sell']-SS)/p.epx-1)*100,2),
                    pnl_vnd=round(float(got-want*p.epx)),reason=_HD.LY_DO_BAN,
                    sh=int(want),frac=round(float(frac),4),light=R['light'][p.ei],peak=round(float(p.peak)*100,1),
                    hard='ban',hard_id=o['id']))
                _ghi(o,i,True,'đã bán',sh=int(want),frac=round(float(frac),4),gia_tri=round(float(want*fill)),
                     con_lai=int(p.sh-want))
                p.sh-=want
                if frac<1: p.part=True
                if p.sh<=0: del pos[o['sym']]
                continue
            # ---- mua ----
            if p is not None and getattr(p,'stage',0) in (1,3):
                _ghi(o,i,False,'mã đang là lệnh dò chờ xác nhận / chờ bán'); continue
            mv=sum(_dg(q) for q in pos.values()); nav=cash+mv
            if nav<=0: _ghi(o,i,False,'NAV không dương'); continue
            secn=p.sector if p is not None else sect.get(str(o['sym']),'Khác')
            if p is None and len(pos)>=int(C['max_pos_n']):
                _ghi(o,i,False,'đủ số mã tối đa (%d)'%int(C['max_pos_n'])); continue
            muon=nav*float(o['pct_nav'])/100.0
            room,why=AL.addon_capacity(nav,cash,mv,sum(_dg(q) for q in pos.values() if q.sector==secn),
                                       (_dg(p) if p is not None else 0.0),cfg=C)
            tien=min(muon,room); binding=('muon' if muon<=room else why)
            px=fill*(1+SB)*(1+C['fee_buy'])
            sh=AL.lots(tien,px)
            if sh<100:
                _ghi(o,i,False,'không đủ 1 lô sau khi áp %s'%AL.REASON_VI.get(binding,binding)); continue
            cash-=sh*px
            if p is None:
                pos[o['sym']]=Pos(sym=str(o['sym']),j=int(j),ei=i,epx=float(px),sh=int(sh),peak=0.0,b20=0,b10=0,
                                  part=False,pyr=False,sector=secn,bo_low=float(AL_[i,j]),stage=0,oi_ok=True,
                                  tgt=float(muon),eraw=raw,pyr_d=None,pyr_raw=None,pyr_adj=None,
                                  x0=_expo(pos,str(o['sym']),secn,i,nav,sh*px),xp=None,hard='mua',adds=[])
            else:
                p.epx=(p.epx*p.sh+px*sh)/(p.sh+sh); p.sh+=int(sh); p.adds.append((i,int(sh)))
                if getattr(p,'hard',None) is None: p.hard='them'
                p.xp=_expo(pos,str(o['sym']),secn,i,nav)
            _ghi(o,i,True,'đã mua' if p is None else 'đã mua thêm',sh=int(sh),gia_tri=round(float(sh*px)),
                 pct_thuc=round(float(sh*px/nav*100),2),sector=secn,
                 rang_buoc=(None if binding=='muon' else AL.REASON_VI.get(binding,binding)))
        return cash
    TV=d['TotalValue']; MC=mc_hieu_luc(d); V=d['Volume']
    # DINH GIA ma dang cam trong nhung phien NGHI GIAO DICH (chuyen san, dinh chi): gia dong cua GAN NHAT, khong phai gia von.
    # Truoc 01/01/2027 lay gia von -> NAV tut gia tao, co lenh va tran sai (VTP 01-11/03/2024 dang lai hon 40%). AC giu nguyen cho tin hieu / khop lenh.
    AV=lap_gia(AC)
    base_rng=(I['base_hi']-I['base_lo'])/np.where(I['base_lo']>0,I['base_lo'],np.nan)
    _MCE=mc_gan_nhat(d) if C.get('chot_phut') else None          # R48 chot 14:25 (spec_export.sp_ma)
    _RNG=((AH-AL_)/np.where(AC>0,AC,np.nan)) if C.get('chot_phut') else None
    if int(C.get('base_len',30))!=30:          # research knob: indicators are built with 30
        base_rng=_base_rng_len(d, int(C['base_len']))
    shelf_rng=(I['sh_hi']-I['sh_lo'])/np.where(I['sh_lo']>0,I['sh_lo'],np.nan)
    # VU TRU GIAO DICH: chi TOP N ma thanh khoan nhat, tinh lai theo TUNG PHIEN
    # (khong dung danh sach chi so cua hom nay ap nguoc lai qua khu -> khong nhin truoc)
    TOPN=None
    if C.get('use_top_liquid'):
        from vn300 import build_topn
        TOPN=build_topn(I, int(C.get('top_n',300)))
    base_ok = (base_rng<=C['base_range'])
    if C['use_shelf']: base_ok = base_ok | (shelf_rng<=C['shelf_range'])
    # R30 K3 (nghien cuu, mac dinh TAT): nen toi da wave_base khi nganh/theme dang co song (T-1).
    _WV = EXTRA.get('wave_on') if (C.get('wave_base') or C.get('wave_cap')) else None
    if C.get('wave_base') and _WV is not None:
        base_ok = base_ok | ((base_rng<=float(C['wave_base'])) & _WV)
    _LQ = EXTRA.get('liq') if C.get('liq_thr') else None
    _thr = (I['thr_hard'] if C['hard_ceiling'] else I['thr_ls'])
    if C.get('trig_pct') is not None:
        _thr = np.full_like(_thr, float(C['trig_pct']))
    _thr = _trig_thr(d, _thr, C)
    trig=I['pct']>=_thr
    i0=int(np.searchsorted(cal,C['start']))
    # Cat duoi de chay walk-forward: mot lat cat thoi gian that su, khong phai loc sau.
    if C.get('end'): N=min(N,int(np.searchsorted(cal,C['end'],side='right')))
    # trang thai ngat mach
    cb_peak=C['nav0']; cb_streak=0; cb_until=-1; cb_log=[]
    nav=C['nav0']; cash=nav; pos={}; trades=[]; eq=[]; sigs=[]; blocked={}
    _V = v_signals(d, I, C, base_rng, TOPN) if C.get('v_door') else None      # CUA V (R50)
    _isV = lambda q: getattr(q,'door',None)=='V'
    for i in range(i0,N):
        day=dt.date.fromisoformat(str(cal[i]))
        mv=0.0
        for p in pos.values():
            px=AV[i,p.j]
            mv += (px if not np.isnan(px) else p.epx)*p.sh
        nav=cash+mv
        # MA DANG CAM KHONG MUA THEM (ca PAN 15/12/2026): lenh mua chot 14:10 / truoc ATC, lenh ban khop ATC -> luc mua, lo cu VAN CON
        # trong tai khoan. Bo may xu ly ban truoc nen neu chi nhin `pos` thi tuong het hang -> om 2 lo cung ma. Chup tap ma tu dau phien.
        _dau=set(pos) if C.get('cam_dau_phien') else set()
        eq.append((str(cal[i]),nav,R['light'][i],int(R['dcount'][i])))
        # ---------- TWO-STAGE ENTRY: confirm or abort yesterday's probe at today's open ----------
        for sym in [s_ for s_,p_ in pos.items() if getattr(p_,'stage',0)==1 and p_.ei==i-1]:
            p=pos[sym]; op=AO[i,p.j]
            if np.isnan(op) or op<=0: op=AC[i-1,p.j]
            if p.oi_ok:
                c2=op*(1+SB)*(1+C['fee_buy'])
                _v=lambda q:(AV[i-1,q.j] if AV[i-1,q.j]==AV[i-1,q.j] else q.epx)*q.sh
                room,_=AL.addon_capacity(nav,cash,sum(_v(q) for q in pos.values()),
                                         sum(_v(q) for q in pos.values() if q.sector==p.sector),
                                         _v(p),cfg=C)
                add=AL.lots(min(max(0.0,p.tgt-p.sh*p.epx),room),c2)
                if add>=100:
                    p.epx=(p.epx*p.sh+c2*add)/(p.sh+add); cash-=add*c2; p.sh+=add
                    p.adds.append((i, int(add)))
                p.stage=2
            else:
                # Cond9 failed -> sell the probe at the open. T+2 settlement does not
                # allow this in reality before session ei+2; we model the exit at the
                # ei+2 open instead (conservative) by deferring when held<2.
                p.stage=3
        for sym in [s_ for s_,p_ in pos.items() if getattr(p_,'stage',0)==3 and i-p_.ei>=C.get('sell_from',2)]:
            # VN: hang mua phien T ve tai khoan CHIEU T+2 (T+2,5) -> ban som nhat la phien
            # chieu/ATC cua T+2. probe_exit='close' ban o gia dong cua T+2 (thuc te).
            p=pos[sym]; op=(AC[i,p.j] if C.get('probe_exit','open')=='close' else AO[i,p.j])
            if np.isnan(op) or op<=0: continue
            # R30 K7 (nghien cuu, mac dinh TAT): lenh do truot DK9 nhung tai phien duoc ban
            # dau tien da lai >= probe_keep (gia dong cua, da gom phi mua) -> giu, chay cua ra thuong.
            # probe_keep_mode: 'gain' = lai hien tai; 'peak' = dinh lai tu luc mua.
            _pk = C.get('probe_keep')
            if _pk is not None:
                _g = AC[i,p.j]/p.epx-1
                _ref = max(float(p.peak), _g) if C.get('probe_keep_mode','gain')=='peak' else _g
                if not np.isnan(_g) and _ref >= _pk:
                    p.stage=2; continue
            got=p.sh*op*(1-C['fee_sell']-SS); cash+=got
            trades.append(dict(sym=str(sym),sector=p.sector,entry=str(cal[p.ei]),exit=str(cal[i]),
                  entry_px=round(float(p.epx),2),exit_px=round(float(op),2),held=int(i-p.ei),
                  # gia THO cho dau mua/ban tren bieu do nen (03/10/2026: lenh do truot DK9 truoc day thieu)
                  entry_raw=round(float(getattr(p,'eraw',np.nan)),2),
                  exit_raw=round(float((d['PriceClose'] if C.get('probe_exit','open')=='close' else d['PriceOpen'])[i,p.j]),2),
                  x0=getattr(p,'x0',None),
                  pnl_pct=round(float(op*(1-C['fee_sell']-SS)/p.epx-1)*100,2),
                  pnl_vnd=round(float(got-p.sh*p.epx)),reason='Cond9 không xác nhận — bán lệnh thăm dò',
                  sh=int(p.sh),frac=1.0,
                  light=R['light'][p.ei],peak=round(float(p.peak)*100,1),
                  **({'hard':p.hard} if getattr(p,'hard',None) else {})))
            del pos[sym]
        # ---------- LENH HARD SELL TRUOC CUA RA CUA BOT (30/10/2026) ----------
        # Anh Son: Hard Sell ORS 29/10 gia 15,15 bi lenh thoat ATC cua bot (14,75, cung phien) "ghi de" —
        # bot ban truoc nen lenh tay bi tu choi. Nay: lenh Hard SELL cua phien chay TRUOC bo thoat; phan
        # vi the con lai (neu chi ban 25/50%) van di qua bo thoat nhu thuong. Hard BUY giu cho cu (sau thoat).
        _HS_i=[o for o in (_HB.get(i) or []) if o.get('loai')=='ban']
        if _HS_i:
            cash = _hard_phien(i, _HS_i, pos, cash)
        # ---------- LOP 8: BO THOAT ----------
        for sym in list(pos):
            p=pos[sym]; j=p.j; px=AC[i,j]
            if np.isnan(px): continue
            if getattr(p,'stage',0)==3: continue
            held=i-p.ei; gain=px/p.epx-1
            p.peak=max(p.peak,gain)
            mT=I['ma%d'%C['trail_ma']][i,j]; mF=I['ma%d'%C['trail_fast']][i,j]
            p.b20 = p.b20+1 if (not np.isnan(mT) and px<mT) else 0
            p.b10 = p.b10+1 if (not np.isnan(mF) and px<mF) else 0
            # T+2 settlement: shares bought at the close of session ei can first be
            # sold in session ei+2. `hs_from` < 2 is a counterfactual research switch
            # only (it would assume a sale the market does not allow).
            _hs = C['use_hard_stop'] and gain<=C['hard_stop'] and held>=C.get('hs_from',2)
            if held<C.get('sell_from',2) and not _hs: continue
            r=None; frac=1.0
            # CUA V giu theo luat RIENG (v_exit='hold'): hard stop, thung day chu V, khoa lai (neu bat), het v_hold phien.
            # v_exit='main' -> di chung bo thoat cua cua chinh.
            _vd = _isV(p) and C.get('v_exit','hold')=='hold'
            if _vd:
                _vl=C.get('v_lock')
                if _hs: r='Hard stop −10%'
                elif C.get('v_stop') is not None and gain<=float(C['v_stop']): r='Cửa V: cắt lỗ %.0f%%'%(float(C['v_stop'])*100)
                elif C.get('v_low_stop') and px<float(p.v_low): r='Cửa V: thủng đáy chữ V'
                elif _vl and _pl(p.peak,_vl)[1] is not None and gain<=_pl(p.peak,_vl)[1]: r='Cửa V: '+_plr(*_pl(p.peak,_vl))
                elif C.get('v_trail') and p.peak>=float(C.get('v_trail_from',0.0)) and p.b20>=C['conf']: r='Cửa V: Trailing MA%d'%C['trail_ma']
                elif held>=int(C.get('v_hold',40)): r='Cửa V: hết %d phiên'%int(C.get('v_hold',40))
            elif _hs: r='Hard stop −10%'
            elif C['use_protective_candle'] and not np.isnan(p.bo_low) and px<p.bo_low: r='Cây nến bảo vệ'
            # ---- research knobs (default off = PROD): momentum after breakout ----
            elif (C.get('mo_stop') is not None and held<=C.get('mo_stop_until',99)
                  and gain<=C['mo_stop']): r='Momentum: cắt sớm %.1f%%'%(C['mo_stop']*100)
            elif (C.get('mo_by') and C['mo_by']<=held<=C.get('mo_window',99)
                  and p.peak<C.get('mo_need',0.0) and not (_isV(p) and C.get('v_no_mo'))): r='Momentum: không chạy (T+%d chưa lên %.0f%%)'%(C['mo_by'],C['mo_need']*100)
            elif held>=3 and gain<=C['stop']: r='Cắt lỗ −7%'
            elif C['use_giveback'] and p.peak>=C['gb_trigger'] and gain<=p.peak*C['gb_keep']: r='Chốt bảo vệ (trả lại %d%% đỉnh)'%int((1-C['gb_keep'])*100)
            elif C['use_be'] and p.peak>=C['be_trigger'] and gain<=C['be_level']: r='Về bờ (đã lãi %d%%)'%int(C['be_trigger']*100)
            # S1 PROFIT LOCK (PROD 26/09/2026, anh Son; siet 29/09): tiers cfg['profit_lock'] (S1: 8%->+2%, 12%->+5%).
            # Same function as portfolio.py / live_scan / website (exit_rules.py). Close-based, from T+3.
            elif C.get('profit_lock') and _pl(p.peak, C['profit_lock'])[1] is not None and gain<=_pl(p.peak, C['profit_lock'])[1]:
                r=_plr(*_pl(p.peak, C['profit_lock']))
            elif held>=C['t_valve'] and gain<=C.get('valve_min',0.0) and not (_isV(p) and C.get('v_no_valve')): r='Van thời gian T+%d'%C['t_valve']
            # CUA V di chung bo thoat cua chinh (v_exit='main') nhung co tran thoi gian rieng (v_hold_cap phien)
            elif _isV(p) and C.get('v_hold_cap') and held>=int(C['v_hold_cap']): r='Cửa V: hết %d phiên'%int(C['v_hold_cap'])
            elif C['use_big_sell'] and I['pct'][i,j]<-0.04 and V[i,j]>1.2*I['vma20'][i,j]: r='Big sell khẩn'; frac=0.5
            elif p.peak>=C['big_win'] and p.b10>=C['conf']: r='Trailing MA%d (lãi lớn)'%C['trail_fast']
            elif p.b20>=C['conf']: r='Trailing MA%d'%C['trail_ma']
            elif C['use_partial_take'] and gain>=0.20 and V[i,j]>C['vol_ceil']*I['vma20'][i,j]: r='Chốt 1/3 (vol > 4,5×)'; frac=1/3
            elif (C['use_orange_cut'] and R['light'][i]=='CAM' and not p.part
                  and (not C.get('orange_cut_only_if_worse')
                       or R['light'][p.ei] in ('XANH','VANG'))): r='Đèn Cam — hạ 1/3'; frac=1/3
            # R34 (nghien cuu, mac dinh TAT = PROD): chot 1/3 khi lai >= tp_part (1 lan / vi the).
            # tp_part_mode 'close' = gia dong cua; 'touch' = lenh ban dat san o muc lai, khop khi gia cao trong phien cham.
            if r is None and C.get('tp_part') is not None and not p.part and not _vd:
                _thr=float(C['tp_part']); _fr=float(C.get('tp_frac',1/3))
                if C.get('tp_part_mode','close')=='touch':
                    _h=AH[i,j]/p.epx-1
                    if not np.isnan(_h) and _h>=_thr:
                        _lv=p.epx*(1+_thr); _o=AO[i,j]
                        px=min(AH[i,j], max(_lv, _o) if not np.isnan(_o) else _lv)
                        r='Chốt 1/3 lãi %d%%'%round(_thr*100); frac=_fr
                elif gain>=_thr: r='Chốt 1/3 lãi %d%%'%round(_thr*100); frac=_fr
            if r:
                sh=int(p.sh*frac//100*100) if frac<1 else p.sh
                if sh<=0: continue
                got=sh*px*(1-C['fee_sell']-SS); cash+=got
                trades.append(dict(sym=str(sym),sector=sect.get(str(sym),'Khác'),
                  entry=str(cal[p.ei]),exit=str(cal[i]),entry_px=round(float(p.epx),2),
                  exit_px=round(float(px),2),held=int(held),
                  # RAW traded prices for chart markers (candles are raw). entry_px /
                  # exit_px above stay ADJUSTED (+fees) because P&L is computed on them.
                  entry_raw=round(float(getattr(p,'eraw',np.nan)),2),exit_raw=round(float(PX[i,j] if px==AC[i,j] else PX[i,j]*px/AC[i,j]),2),
                  # TY TRONG LUC VAO / LUC NHOI (chi ghi nhan, khong doi luat — 26/09/2026):
                  # vi the / nganh / tong von tren NAV ngay hom do, sau khi khop.
                  x0=getattr(p,'x0',None), xp=getattr(p,'xp',None),
                  pyr_date=getattr(p,'pyr_d',None),pyr_raw=getattr(p,'pyr_raw',None),pyr_adj=getattr(p,'pyr_adj',None),
                  pnl_pct=round(float(px*(1-C['fee_sell']-SS)/p.epx-1)*100,2),
                  pnl_vnd=round(float(got-sh*p.epx)),reason=r,
                  # so co ban lan nay + phan cua vi the (1/3 = den Cam; 1.0 = ban het) — hien thi "ban bao nhieu"
                  sh=int(sh),frac=round(float(frac),4),
                  light=R['light'][p.ei],peak=round(float(p.peak)*100,1),
                  # vi the mo / them bang lenh Hard: ban theo luat bot nhung van mang nhan Hard (28/10/2026)
                  **({'hard':p.hard} if getattr(p,'hard',None) else {}),
                  **({'door':'V'} if _isV(p) else {})))
                if C.get('cb_enable'):
                    cb_streak = cb_streak+1 if trades[-1]['pnl_pct']<=0 else 0
                p.sh-=sh
                if frac<1: p.part=True
                if p.sh<=0: del pos[sym]
        # ---------- LENH HARD (anh Son chu dong, 28/10/2026) ----------
        # Sau cua ra cua bot (dung gia dong cua cung phien), truoc lenh mua theo tin hieu: lenh tay
        # duoc dung tien truoc, va bot khong mua trung ma vua Hard Buy (screen bo ma dang cam).
        _HM_i=[o for o in (_HB.get(i) or []) if o.get('loai')!='ban']
        if _HM_i:
            cash = _hard_phien(i, _HM_i, pos, cash)
        # ---------- LOP 0-7: MO LENH ----------
        smul=R['size'][i] if C['use_market_gate'] else 1.0
        # ---------- NGAT MACH BAO VE VON ----------
        # Kich hoat khi NAV thung nguong tu dinh HOAC dinh chuoi thua lien tiep.
        # Hieu luc cb_days phien, trong do co vi the bi nhan cb_cut (0 = ngung han).
        if C.get('cb_enable'):
            if nav>cb_peak: cb_peak=nav; cb_streak=0
            hit_dd  = (nav/cb_peak-1) <= -abs(C['cb_dd'])
            hit_str = cb_streak >= int(C['cb_losses'])
            if (hit_dd or hit_str) and i>cb_until:
                cb_until=i+int(C['cb_days'])
                cb_log.append(dict(date=str(cal[i]),
                                   ly_do=('NAV -%.0f%% tu dinh'%(100*abs(nav/cb_peak-1))) if hit_dd
                                         else ('%d lenh thua lien tiep'%cb_streak),
                                   den=str(cal[min(cb_until,N-1)])))
                cb_streak=0
            if i<=cb_until: smul*=float(C['cb_cut'])
        _mpn=C['max_pos_n']; _mtot=C['max_total']
        if _LQ is not None and _LQ[i] < float(C['liq_thr']):
            if C.get('liq_maxn') is not None: _mpn=int(C['liq_maxn'])
            if C.get('liq_total') is not None: _mtot=float(C['liq_total'])
        _camp=_dau|set(pos)          # moi duong mua cua bot (dong cua, chot, du phong, bao ngay, cua V) deu loai tap nay
        if smul>0 and len(pos)<_mpn:
            two = C.get('stage1') is not None
            rows=screen(i, d, I, tls, sect, C, TOPN, base_rng, base_ok, trig, day,
                        held=_camp, blocked=blocked, ignore_ordimb=two)
            _rmode=C.get('rank_mode','score')
            if _rmode=='score_wave' or C.get('wave_when_short'):
                _wv2=EXTRA.get('wave_on')
                for _r in rows: _r['wv']=bool(_wv2[i,_r['j']]) if _wv2 is not None else False
            # R31-B (nghien cuu, mac dinh TAT): chi uu tien ma co song KHI tien khong du cho moi ung vien.
            if C.get('wave_when_short') and len(rows)>1:
                _need=0.0
                for _r in rows:
                    _A0=AL.entry_target(nav, 1e30, 0.0, 0.0, 0, None, risk_mul=_r['rmul'], base_rng=_r['base'],
                                        cfg=dict(C, max_pos_n=10**9), light_mul=smul)
                    _need+=_A0['actual']
                _inv=sum((AV[i,q.j] if AV[i,q.j]==AV[i,q.j] else q.epx)*q.sh for q in pos.values())
                if _need > min(cash, nav*C['max_total']-_inv): _rmode='score_wave'
            _RANK_SEED[0]=int(C.get('rank_seed',0) or 0); _VW[0]=C.get('rank_w')
            rank_rows(rows, _rmode, {q.sector for q in pos.values()})
            # R48 CHOT 14:25: ung vien du DK1-8 truoc gio chot (nen phut) dung TRUOC, xep cung cong thuc;
            # ung vien chi du luc dong cua xep sau (= mua do ATC nhu cu khi khong ai du truoc gio chot).
            if C.get('chot_phut'):
                _rc=chot_rows(i, d, I, tls, sect, C, rows, _camp, day, base_rng, _MCE, _RNG)
                if _rc:
                    rank_rows(_rc, _rmode, {q.sector for q in pos.values()})
                    _cs={r['sym'] for r in _rc}
                    # phan con lai xep RIENG trong nhom cua no (= live_scan.danh_dau_max_unconf)
                    _rest=[r for r in rows if r['sym'] not in _cs]
                    rank_rows(_rest, _rmode, {q.sector for q in pos.values()})
                    # 30/12/2026: ma chot co the bi tran nganh / tran von chan, khi do chuong bao mua ma NGOAI nhom chot -> co ban
                    # ghi thi bo may phai xet ma do, dung SAU ma chot (ma chot vao duoc thi ma nay tu het luot).
                    _dpr=[]
                    if C.get('dp_vao') and C.get('dp_ghi_tu') and str(cal[i])>=str(C['dp_ghi_tu']):
                        _dpr=dp_rows_ghi(i, d, I, tls, sect, C, rows, _camp, day, base_rng, _MCE, _RNG)
                        # R63: chuong BAO NGAY da keu truoc gio chot -> khach da mua ma do, o gia luc bao: dung TRUOC moi ma chot 14:10
                        if _dpr and _dpr[0].get('ngay'): _rc=[r for r in _rc if r['sym']!=_dpr[0]['sym']]
                        else: _dpr=[r for r in _dpr if r['sym'] not in _cs]
                    _rest=[r for r in _rest if r['sym'] not in {x['sym'] for x in _dpr}]
                    rows=(_dpr+_rc+_rest) if (_dpr and _dpr[0].get('ngay')) else (_rc+_dpr+_rest)
                elif C.get('dp_vao'):
                    # R57 (nghien cuu): khong ai chot 14:25 -> chuong bao du phong ATC; ma bao ma dong cua hut KL
                    # van vao (xep chung voi ung vien dong cua, cung cong thuc)
                    _dp=dp_rows(i, d, I, tls, sect, C, rows, _camp, day, base_rng, _MCE, _RNG)
                    if _dp:
                        _ds={r['sym'] for r in _dp}
                        rows=[r for r in rows if r['sym'] not in _ds]
                        if _dp[0].get('dp_ghi'):
                            rows=_dp+rows      # lenh chuong da bao that -> dung truoc (khach da mua ma nay)
                        else:
                            rows=rows+_dp; rank_rows(rows, _rmode, {q.sector for q in pos.values()})
            if C.get('chi_vao_khi_bao_tu'): rows=loc_khong_bao(i, d, rows, C)
            day_log=[] if C.get('log_cands') and rows else None
            _rot_n=[0]
            for _uu, rw in enumerate(rows, 1):
                j=rw['j']; sym=rw['sym']; sc=rw['sc']; rmul=rw['rmul']; bm=rw['bm']; pts=rw['pts']
                secn=rw['sector']
                if day_log is not None: day_log.append(dict(sym=sym,sc=sc,base=rw['base'],oi=rw['oi'],
                        volr=rw['volr'],rs=rw['rs'],mom=rw['mom'],pct=rw['pct'],sector=secn,fund=rw['fund'],
                        taken=False,why=None))
                # R31-A (nghien cuu, mac dinh TAT): dang co >= max_unconf lenh do CHUA xac nhan / da truot
                # Cond9 nhung chua ban duoc (stage 1 hoac 3) thi chua mo lenh do moi. Khong doi co lenh.
                if C.get('max_unconf') is not None:
                    _st=(1,3) if C.get('unconf_count','both')=='both' else (1,)
                    if sum(1 for q in pos.values() if getattr(q,'stage',0) in _st) >= int(C['max_unconf']):
                        if day_log is not None: day_log[-1]['why']='max_unconf'
                        continue
                if C.get('max_n_in_loop') and len(pos)>=_mpn:
                    if day_log is not None: day_log[-1]['why']='max_pos_n'
                    continue
                # LOI `tot = NaN` (so 16/09, sua 18/09) -------------------------
                # Ma bi treo / khong co du lieu phien nay thi AC = NaN. Mot NaN lam
                # ca tong thanh NaN, va tu do HAI tran ngung ap dung AM THAM.
                # Mot ma bi treo KHONG co nghia la no dang co gia 0: thieu gia thi lay gia von.
                _dg = lambda q: (AV[i,q.j] if AV[i,q.j]==AV[i,q.j] else q.epx)*q.sh
                if C.get('nan_tot_fix', True):
                    tot=sum(_dg(q) for q in pos.values())
                    sec=sum(_dg(q) for q in pos.values() if q.sector==secn)
                else:                                   # ban CU, giu lai de chay A/B
                    tot=sum(AC[i,q.j]*q.sh for q in pos.values())
                    sec=sum(AC[i,q.j]*q.sh for q in pos.values() if q.sector==secn)
                # LENH THU 3 x0,5 (PROD tu 10/11/2026, anh Son chot 08/11, R49): dang cam >= nth_mul[0] ma
                # thi lenh moi x nth_mul[1]. nth_tu = ngay hieu luc (phien truoc do giu luat cu).
                _nm=C.get('nth_mul')
                _npos=len(pos) if (_V is None or C.get('v_count_nth')) else sum(1 for q in pos.values() if not _isV(q))
                _lm=smul*(float(_nm[1]) if (_nm and _npos>=int(_nm[0])
                                            and (not C.get('nth_tu') or str(cal[i])>=str(C['nth_tu']))) else 1.0)
                # DOI NGUA (PROD tu 10/11/2026, anh Son chot 08/11, R49b 'A_duoi5'): tin hieu moi bi kep vi
                # day von (tran tong / tien mat) chi vao duoc < rot_short x co ly thuyet -> ban HET ma lai
                # thap nhat dang cam (lai < 5% neu rot_mode='duoi5'; dang lo neu 'lo'; bat ky neu 'bat_ky'),
                # da ve tai khoan (T+sell_from), khong phai lenh do chua xac nhan / da truot, khong phai Hard.
                # Toi da rot_per_day lan/phien. Chi doi khi tien giai phong du de lenh moi qua cong.
                # Backtest ban o gia dong cua; chay that: chuong bao ban cung luc chot 14:25 (anh Son chon).
                _doi=None
                if (C.get('rot_mode') and _rot_n[0] < int(C.get('rot_per_day',1))
                        and (not C.get('rot_tu') or str(cal[i])>=str(C['rot_tu']))):
                    _cfgR=dict(C, max_pos_n=10**9, max_total=_mtot)
                    _A0=AL.entry_target(nav, cash, tot, sec, 0, None, risk_mul=rmul,
                                        base_rng=rw['base'], cfg=_cfgR, light_mul=_lm)
                    if AL.can_doi_ngua(_A0, tot, nav, _cfgR):
                        _g=lambda q: AC[i,q.j]*(1-C['fee_sell']-SS)/q.epx-1
                        _ch=AL.chon_doi_ngua([dict(sym=s_, gain=float(_g(q)), held=int(i-q.ei),
                                                   stage=getattr(q,'stage',0), hard=(getattr(q,'hard',None) or ('V' if _isV(q) else None)))
                                              for s_,q in pos.items() if not np.isnan(AC[i,q.j])], _cfgR, bo=(sym,))
                        if _ch:     # ban xong ma ma moi VAN khong vao duoc (tran nganh, duoi co toi thieu) thi dung ban
                            q=pos[_ch['sym']]
                            _A2=AL.entry_target(nav, cash+q.sh*AC[i,q.j]*(1-C['fee_sell']-SS), sum(_dg(x) for x in pos.values() if x is not q),
                                                sum(_dg(x) for x in pos.values() if x is not q and x.sector==secn), 0, None, risk_mul=rmul,
                                                base_rng=rw['base'], cfg=_cfgR, light_mul=_lm)
                            if not _A2['ok']: _ch=None
                        if _ch:
                            s_=_ch['sym']; q=pos[s_]; op=AC[i,q.j]
                            got=q.sh*op*(1-C['fee_sell']-SS); cash+=got
                            _doi=dict(sym=str(s_), px=float(d['PriceClose'][i,q.j]), pnl_pct=round(float(_g(q))*100,2))
                            trades.append(dict(sym=str(s_),sector=q.sector,entry=str(cal[q.ei]),exit=str(cal[i]),
                                  entry_px=round(float(q.epx),2),exit_px=round(float(op),2),held=int(i-q.ei),
                                  entry_raw=round(float(getattr(q,'eraw',np.nan)),2),
                                  exit_raw=round(float(d['PriceClose'][i,q.j]),2),x0=getattr(q,'x0',None),
                                  pnl_pct=round(float(op*(1-C['fee_sell']-SS)/q.epx-1)*100,2),
                                  pnl_vnd=round(float(got-q.sh*q.epx)),reason='Đổi ngựa — nhường vốn cho '+str(sym),
                                  sh=int(q.sh),frac=1.0,light=R['light'][q.ei],peak=round(float(q.peak)*100,1)))
                            del pos[s_]; _rot_n[0]+=1
                            tot=sum(_dg(q) for q in pos.values())
                            sec=sum(_dg(q) for q in pos.values() if q.sector==secn)
                            # (co lenh moi giu he so x0,5 tinh TRUOC khi ban — dung nhu R49b da kiem)
                if tot/nav>=_mtot:
                    if day_log is not None: day_log[-1]['why']='max_total'
                    break
                _cfgA=dict(C, max_pos_n=10**9, max_total=_mtot)
                if C.get('wave_cap') and _WV is not None and _WV[i,j]: _cfgA['sector_cap']=float(C['wave_cap'])
                A=AL.entry_target(nav, cash, tot, sec, 0, None, risk_mul=rmul,
                                  base_rng=rw['base'], cfg=_cfgA, light_mul=_lm)
                tgt=A['actual']
                if not A['ok']:
                    if day_log is not None: day_log[-1]['why']=A['binding']
                    continue
                # --- missed-fill stress (research only) ---
                if (sym,str(cal[i])) in _fm or (C.get('miss_prob',0)>0 and _rng.random()<C['miss_prob']):
                    if day_log is not None: day_log[-1]['why']='missed'
                    continue
                # gia khop: mac dinh dong cua phien tin hieu.
                ei=i; fill=AC[i,j]
                if rw.get('fill_adj') is not None: fill=float(rw['fill_adj'])   # R48: gia luc chot 14:25
                mode=C.get('entry_mode','close')      # close | next_open | next_vwap | signal_high | same_vwap
                if C.get('entry_next_open'): mode='next_open'
                if mode=='signal_high': fill=AH[i,j]
                elif mode=='same_vwap':
                    v=d['Volume'][i,j]; tv=d['TotalValue'][i,j]; ar=d['AdjRatio'][i,j]
                    fill=(tv/v/ar) if (v and v>0 and ar and ar>0) else AC[i,j]
                elif mode!='close':
                    if i+1>=N: continue
                    if mode=='next_open': fo=AO[i+1,j]
                    else:
                        v=d['Volume'][i+1,j]; tv=d['TotalValue'][i+1,j]; ar=d['AdjRatio'][i+1,j]
                        fo=(tv/v/ar) if (v and v>0 and ar and ar>0) else AO[i+1,j]
                    if fo is None or np.isnan(fo) or fo<=0: continue
                    ei=i+1; fill=float(fo)
                px=fill*(1+SB)*(1+C['fee_buy'])
                sh=AL.lots(tgt, px)
                if two: sh=int(sh*float(C['stage1'])//100*100)
                fr=float(C.get('fill_ratio',1.0))
                if fr<1.0: sh=int(sh*fr//100*100)
                if sh<100:
                    if day_log is not None: day_log[-1]['why']='lot'
                    continue
                cash-=sh*px
                # raw price actually paid, same bar as `fill` (FireAnt AdjRatio = PriceClose/AdjClose)
                _ar=d['AdjRatio'][ei,j]
                if mode in ('close','next_open','signal_high'):
                    _raw={'close':d['PriceClose'],'next_open':d['PriceOpen'],'signal_high':d['PriceHigh']}[mode][ei,j]
                    _raw=float(_raw) if _raw==_raw else float(fill*_ar)
                else:
                    _raw=round(float(fill*_ar)/10)*10 if (_ar==_ar and _ar>0) else float(PX[ei,j])
                if rw.get('fill_raw') is not None: _raw=float(rw['fill_raw'])
                pos[sym]=Pos(sym=sym,j=int(j),ei=ei,epx=float(px),sh=sh,peak=0.0,b20=0,b10=0,
                             part=False,pyr=False,sector=secn,bo_low=float(AL_[i,j]),
                             stage=(1 if two else 0), oi_ok=rw['oi_ok'], tgt=float(tgt),
                             eraw=_raw, pyr_d=None, pyr_raw=None, pyr_adj=None,
                             x0=_expo(pos, sym, secn, i, nav, sh*px), xp=None, hard=None, adds=[])
                if day_log is not None: day_log[-1].update(taken=True,why=None,size=round(sh*px/nav,4))
                if log: sigs.append(dict(date=str(cal[i]),sym=sym,score=round(float(sc),1),
                    px=round(float(rw.get('fill_raw') or PX[i,j])/1000,2),light=R['light'][i],sector=secn,pts=pts,
                    size_pct=round(sh*px/nav*100,2),theo_pct=round(A['theoretical']/nav*100,2),
                    binding=A['binding'],ordimb=(round(rw['oi'],3) if rw['oi']==rw['oi'] else None),rmul=float(rmul),
                    base=round(float(rw['base']),4),raw_px=float(rw.get('fill_raw') or PX[i,j]),mode=('chot' if rw.get('chot') else ('ngay' if rw.get('ngay') else ('du_phong' if rw.get('dp') else mode))),
                    uu_tien=_uu,n_ung_vien=len(rows),volr=round(float(rw['volr']),2),
                    chot=rw.get('chot'), dat_dk18_dong_cua=rw.get('dat_dk18_dong_cua'), ban_doi=_doi))
            if day_log is not None: cands_log.append(dict(date=str(cal[i]),i=i,light=R['light'][i],cands=day_log))
        # ---------- CUA V (R50): pha nen roi giat nguoc chu V — cua vao THU HAI, sau cua chinh ----------
        # Cua chinh luon duoc dung tien truoc. Cua V mua THANG (khong qua lenh do / DK9), co rieng v_size x NAV,
        # van qua allocator (tran moi ma, tran nganh, tran tong, tien mat). Khong nhoi, khong bi doi ngua.
        if _V is not None and len(pos)<C['max_pos_n'] and (not C.get('v_tu') or str(cal[i])>=str(C['v_tu'])) \
                and (not C.get('v_lights') or R['light'][i] in C['v_lights']):
            _vr=[]
            for j in np.where(_V['sig'][i])[0]:
                sym=str(S[j])
                if sym in _dau or sym in pos or np.isnan(AC[i,j]): continue
                # vua ban ma nay trong CHINH phien nay (luat thoat) thi khong mua lai cung phien
                if any(t['sym']==sym and t['exit']==str(cal[i]) for t in trades[-40:]): continue
                rmul=1.0; sc=None
                _fa=C.get('v_fa','gate')
                if _fa!='off':
                    tl=tls.get(sym); f=as_of(tl,day) if tl else None
                    if f is None: continue
                    blk,_why,rmul=risk_gate(sym,f)
                    if blk: continue
                    if _fa=='score':
                        sc,_=canslim_score(f, I['rs'][i,j], I['mom3'][i,j],
                                float(AC[i,j]/I['hi52'][i,j]-1) if I['hi52'][i,j]>0 else None,
                                float(I['volr'][i,j]), float(I['tvma20'][i,j]))
                        if sc<float(C.get('v_score_floor',C['score_floor'])): continue
                if C.get('v_volr') is not None and not (I['volr'][i,j]>=float(C['v_volr'])): continue
                if C.get('v_oi') is not None and not (I['ordimb'][i,j]>=float(C['v_oi'])): continue
                if C.get('v_ma') and not (AC[i,j]>=I['ma%d'%int(C['v_ma'])][i,j]): continue
                _vr.append(dict(sym=sym,j=int(j),up=float(AC[i,j]/_V['low'][i,j]-1),low=float(_V['low'][i,j]),
                                volr=float(I['volr'][i,j]) if I['volr'][i,j]==I['volr'][i,j] else 0.0,
                                rmul=float(rmul),sector=sect.get(sym,'Khác'),sc=sc))
            _vk=C.get('v_rank','volr')
            _vr.sort(key=lambda r:(-r.get(_vk,0.0), r['sym']))
            _vn=0
            for rw in _vr:
                if _vn>=int(C.get('v_per_day',1)): break
                if len(pos)>=C['max_pos_n']: break
                if sum(1 for q in pos.values() if _isV(q))>=int(C.get('v_max_n',3)): break
                _dg = lambda q: (AV[i,q.j] if AV[i,q.j]==AV[i,q.j] else q.epx)*q.sh
                tot=sum(_dg(q) for q in pos.values()); sec=sum(_dg(q) for q in pos.values() if q.sector==rw['sector'])
                _cfgV=dict(C, max_pos_n=10**9, base_size=float(C.get('v_size',0.20)), nth_mul=None)
                A=AL.entry_target(nav, cash, tot, sec, 0, None, risk_mul=rw['rmul'], base_rng=None, cfg=_cfgV,
                                  light_mul=(smul if C.get('v_use_light') else 1.0))
                if not A['ok']: continue
                j=rw['j']; sym=rw['sym']; fill=AC[i,j]; _ei=i
                # kiem dinh (mac dinh TAT): lo lenh ngau nhien / mua gia mo cua phien sau
                if (sym,str(cal[i])) in _fm or (C.get('miss_prob',0)>0 and _rng.random()<C['miss_prob']): continue
                if C.get('v_entry')=='next_open':
                    if i+1>=N or not (AO[i+1,j]>0): continue
                    fill=float(AO[i+1,j]); _ei=i+1
                px=fill*(1+SB)*(1+C['fee_buy']); sh=AL.lots(A['actual'], px)
                if sh<100: continue
                cash-=sh*px; _vn+=1
                _raw=(float(PX[i,j]) if PX[i,j]==PX[i,j] else float(fill*d['AdjRatio'][i,j])) if _ei==i else float(d['PriceOpen'][_ei,j])
                pos[sym]=Pos(sym=sym,j=int(j),ei=_ei,epx=float(px),sh=sh,peak=0.0,b20=0,b10=0,part=False,pyr=True,
                             sector=rw['sector'],bo_low=float(AL_[i,j]),stage=0,oi_ok=True,tgt=float(A['actual']),
                             eraw=_raw,pyr_d=None,pyr_raw=None,pyr_adj=None,
                             x0=_expo(pos, sym, rw['sector'], i, nav, sh*px),xp=None,hard=None,adds=[],
                             door='V',v_low=rw['low'])
                if log: sigs.append(dict(date=str(cal[i]),sym=sym,score=(round(float(rw['sc']),1) if rw['sc'] is not None else None),
                    px=round(_raw/1000,2),light=R['light'][i],sector=rw['sector'],pts={},
                    size_pct=round(sh*px/nav*100,2),theo_pct=round(A['theoretical']/nav*100,2),binding=A['binding'],
                    ordimb=None,rmul=float(rw['rmul']),base=None,raw_px=_raw,mode='v',door='V',
                    v_up=round(rw['up'],4),v_low=round(float(rw['low']*d['AdjRatio'][i,j])/1000,2),
                    uu_tien=None,n_ung_vien=len(_vr),volr=round(rw['volr'],2)))
        # ---------- LOP 9: PYRAMID ----------
        # Nut nghien cuu R54 (mac dinh = PROD, KHONG khai bao trong CFG -> prod_config_hash khong doi):
        #   pyr_lights ('XANH',) · pyr_gain 0.10 · pyr_win (4,7) · pyr_frac 0.5 · pyr_max 1 lan
        #   pyr_step: lan nhoi thu 2+ can gia >= gia nhoi truoc x (1+pyr_step)
        _PL=tuple(C.get('pyr_lights') or ('XANH',)); _PG=C.get('pyr_gain',0.10); _PW=C.get('pyr_win') or (4,7)
        _PF=C.get('pyr_frac',0.5); _PM=int(C.get('pyr_max',1)); _PS=C.get('pyr_step',0.05)
        for sym,p in list(pos.items()):
            if not C['use_pyramid'] or R['light'][i] not in _PL: continue
            if p.pyr and (not p.adds or len(p.adds)>=_PM): continue      # cua V (pyr=True, khong adds) khong nhoi
            if C.get('tp_part') is not None and p.part and C.get('tp_block_pyr',True): continue
            if getattr(p,'stage',0) in (1,3): continue
            held=i-p.ei
            if not (_PW[0]<=held<=_PW[1]): continue
            px=AC[i,p.j]
            if np.isnan(px) or px/p.epx-1<_PG or px<0.999*I['hi10'][i,p.j]: continue
            if p.adds and p.pyr_adj and px < float(p.pyr_adj)*(1+_PS): continue
            add=int(p.sh*_PF//100*100)
            c2=px*(1+SB)*(1+C['fee_buy'])
            if C.get('pyr_caps'):
                # Shared allocator: an add-on must respect max_pos, max_total,
                # sector_cap and cash — not only max_pos and cash (audit 23/09/2026).
                _v = lambda q: (AV[i,q.j] if AV[i,q.j]==AV[i,q.j] else q.epx)*q.sh
                room,_why=AL.addon_capacity(nav, cash, sum(_v(q) for q in pos.values()),
                                            sum(_v(q) for q in pos.values() if q.sector==p.sector),
                                            px*p.sh, cfg=C)
                add=min(add, AL.lots(room, c2))
                if add<100: continue
            elif add<100 or (px*p.sh+add*px)>nav*C['max_pos'] or add*c2>cash: continue
            p.epx=(p.epx*p.sh+c2*add)/(p.sh+add); cash-=add*c2; p.sh+=add; p.pyr=True
            p.adds.append((i, int(add)))
            p.pyr_d=str(cal[i]); p.pyr_raw=round(float(PX[i,p.j]),2); p.pyr_adj=round(float(px),2)
            p.xp=_expo(pos, sym, p.sector, i, nav)
    return dict(cam_dau=sorted(map(str,_dau)) if N>i0 else [],eq=eq,trades=trades,signals=sigs,R=R,blocked=blocked,pos=pos,
                nav=nav,cash=cash,cal=cal,d=d,I=I,cfg=C,cb_log=cb_log,cands=cands_log,
                hard=dict(fills=_HLOG, pending=_HPEND))

def metrics(r):
    eq=np.array([x[1] for x in r['eq']]); tr=r['trades']
    yrs=max(len(eq)/250,1e-9); dd=1-eq/np.maximum.accumulate(eq)
    p=[t['pnl_pct'] for t in tr]; w=[x for x in p if x>0]; l=[x for x in p if x<=0]
    gp=sum(t['pnl_vnd'] for t in tr if t['pnl_vnd']>0); gl=abs(sum(t['pnl_vnd'] for t in tr if t['pnl_vnd']<0))
    rets=np.diff(eq)/eq[:-1]
    return dict(trades=len(tr),per_year=round(len(tr)/yrs,1),
      total_return=round(float(eq[-1]/eq[0]-1),4),cagr=round(float((eq[-1]/eq[0])**(1/yrs)-1),4),
      maxdd=round(float(dd.max()),4),winrate=round(len(w)/len(p),4) if p else 0,
      avg_win=round(float(np.mean(w)),2) if w else 0,avg_loss=round(float(np.mean(l)),2) if l else 0,
      rr=round(abs(np.mean(w)/np.mean(l)),2) if (w and l) else None,
      pf=round(gp/gl,2) if gl>0 else None,expectancy=round(float(np.mean(p)),2) if p else 0,
      sharpe=round(float(np.mean(rets)/np.std(rets)*np.sqrt(250)),2) if np.std(rets)>0 else None,
      final_nav=round(float(eq[-1])))
