# -*- coding: utf-8 -*-
"""R51 (12/11/2026) — CUA V theo WYCKOFF (anh Son): Spring / Shakeout pha C -> Test -> SOS.
  PHA NEN  : phien k dong cua < day nen 30 phien (ho tro S, DONG BANG tai k), phien truoc con trong nen, nen <= v_base
  SPRING   : trong <= M phien, dong cua lay lai >= S (phien dau tien); do sau day so voi S trong [dmin, dmax];
             KL phien lay lai >= rvol x TB20
  TEST     : trong <= T phien sau phien lay lai: phien dieu chinh (dong cua <= hom truoc), KL <= tvol x TB20,
             dong cua van >= S x (1 - tslack) va > day spring  -> mua (phien dau tien)
Chay: python research/r51_spring.py ev      (event study, khong dung bo may)"""
import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import engine2 as E, produce2 as P

def spring_signals(d, I, C, base_rng, TOPN, M=8, dmin=0.02, dmax=0.20, rvol=1.0, vbase=0.24, brk0=0.0,
                   T=10, tvol=0.8, tslack=0.0, need_down=True):
    AC = d['AdjClose']; N, K = AC.shape
    blo = I['base_lo']; volr = I['volr']
    with np.errstate(invalid='ignore'):
        under = AC < blo * (1 - brk0)
        prev_in = np.vstack([np.zeros((1, K), bool), ~under[:-1]])
        brk = under & prev_in & (base_rng <= vbase)          # phien pha nen dau tien
        uni = (E.mc_hieu_luc(d) > C['min_mktcap']) & (I['nbars'] >= C['min_history'])
        if TOPN is not None: uni = uni & TOPN
    S = np.full((N, K), np.nan); low = np.full((N, K), np.nan); rec = np.zeros((N, K), bool); dur = np.zeros((N, K), int)
    for m in range(1, M + 1):                                  # phien lay lai = k + m
        k_brk = np.vstack([np.zeros((m, K), bool), brk[:-m]])
        Sk = np.vstack([np.full((m, K), np.nan), blo[:-m]])
        # tu k .. i-1 deu duoi S ; day = min dong cua k..i-1
        ok = k_brk.copy(); mn = np.full((N, K), np.inf)
        for q in range(1, m + 1):
            Aq = np.vstack([np.full((q, K), np.nan), AC[:-q]])
            with np.errstate(invalid='ignore'):
                ok &= (Aq < Sk); mn = np.fmin(mn, Aq)
        with np.errstate(invalid='ignore'):
            dep = 1 - mn / Sk
            c = ok & (AC >= Sk) & (dep >= dmin) & (dep <= dmax) & (volr >= rvol) & ~rec
        S[c] = Sk[c]; low[c] = mn[c]; rec |= c; dur[c] = m
    spring = rec & uni
    # TEST
    test = np.zeros((N, K), bool); tS = np.full((N, K), np.nan); tlow = np.full((N, K), np.nan)
    prevC = np.vstack([np.full((1, K), np.nan), AC[:-1]])
    done = np.zeros((N, K), bool)
    for t in range(1, T + 1):
        r = np.vstack([np.zeros((t, K), bool), rec[:-t]])
        Sr = np.vstack([np.full((t, K), np.nan), S[:-t]]); Lr = np.vstack([np.full((t, K), np.nan), low[:-t]])
        with np.errstate(invalid='ignore'):
            c = r & (volr <= tvol) & (AC >= Sr * (1 - tslack)) & (AC > Lr) & ((AC <= prevC) if need_down else True)
        # chi phien test DAU TIEN sau moi spring
        seen = np.zeros((N, K), bool)
        for q in range(1, t):
            seen |= np.vstack([np.zeros((q, K), bool), test[:-q]]) & np.vstack([np.zeros((t, K), bool), rec[:-t]])
        c &= ~seen & ~test
        test |= c; tS[c] = Sr[c]; tlow[c] = Lr[c]
    return dict(spring=spring, test=test & uni, S=S, low=low, tS=tS, tlow=tlow, dur=dur)

def study(name, Sg, d, i0, H=40):
    AC = d['AdjClose']; cal = d['cal']; N = len(cal); out = []; yrs = {}
    for i, j in zip(*np.where(Sg)):
        if i < i0 or i + 1 >= N: continue
        k = min(i + H, N - 1); e = AC[i, j]; x = AC[k, j]
        if not (e > 0 and x > 0): continue
        r = x / e - 1; out.append(r); yrs.setdefault(str(cal[i])[:4], []).append(r)
    r = np.array(out)
    if not len(r): print(name, 'n=0'); return
    print(f"{name:46s} n={len(r):4d} TB={r.mean()*100:6.2f}% giua={np.median(r)*100:6.2f}% thang={np.mean(r>0)*100:5.1f}% p10={np.percentile(r,10)*100:6.1f}% | "
          + ' '.join(f"{y[2:]}:{len(v)}/{np.mean(v)*100:.0f}" for y, v in sorted(yrs.items())), flush=True)

if __name__ == '__main__':
    vong = sys.argv[1] if len(sys.argv) > 1 else 'ev'
    d, I, tls, sect = E.load(); C = dict(E.CFG); C.update(P.PROD)
    br, _, TOPN, _ = E.prep_masks(d, I, C); i0 = int(np.searchsorted(d['cal'], '2019-01-02'))
    if vong == 'ev':
        uni = TOPN & (E.mc_hieu_luc(d) > C['min_mktcap']); idx = np.argwhere(uni); N = len(d['cal'])
        idx = idx[(idx[:, 0] >= i0) & (idx[:, 0] < N - 40)]; pk = idx[np.random.default_rng(1).choice(len(idx), 20000, replace=False)]
        b = d['AdjClose'][pk[:, 0] + 40, pk[:, 1]] / d['AdjClose'][pk[:, 0], pk[:, 1]] - 1
        print('DOI CHUNG ngau nhien 40 phien: TB %.2f%% giua %.2f%% thang %.1f%%' % (np.nanmean(b)*100, np.nanmedian(b)*100, np.nanmean(b > 0)*100))
        V = E.v_signals(d, I, C, br, TOPN); study('R50 dang chay (bat 20%, thung 7%)', V['sig'], d, i0)
        print('--- SPRING: mua ngay phien lay lai ho tro')
        for kw in (dict(), dict(M=3), dict(M=5), dict(M=12), dict(rvol=0.0), dict(rvol=1.5), dict(rvol=2.0), dict(dmin=0.0), dict(dmin=0.04),
                   dict(dmin=0.07), dict(dmax=0.10), dict(vbase=0.15), dict(vbase=0.35), dict(M=5, rvol=1.5), dict(M=5, rvol=1.5, dmin=0.04)):
            G = spring_signals(d, I, C, br, TOPN, **kw); study('spring ' + str(kw), G['spring'], d, i0)
        print('--- TEST: mua o nhip test KL thap sau spring')
        for kw in (dict(), dict(tvol=0.6), dict(tvol=1.0), dict(T=5), dict(T=15), dict(need_down=False), dict(tslack=0.03), dict(rvol=1.5),
                   dict(rvol=1.5, tvol=0.6), dict(M=5, rvol=1.5), dict(dmin=0.04), dict(rvol=0.0)):
            G = spring_signals(d, I, C, br, TOPN, **kw); study('test ' + str(kw), G['test'], d, i0)
        for H in (10, 20, 60):
            G = spring_signals(d, I, C, br, TOPN); study(f'spring mac dinh H={H}', G['spring'], d, i0, H); study(f'test mac dinh H={H}', G['test'], d, i0, H)
