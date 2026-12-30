import pickle,json,collections,sys
import numpy as np
F=pickle.load(open('/tmp/run_full.pkl','rb'));z=np.load('/tmp/w2/data/fa.npz',allow_pickle=True)
S=[str(x) for x in z['sym']];J={s:j for j,s in enumerate(S)};cal=[str(x) for x in z['cal']];I={c:i for i,c in enumerate(cal)}
PC,PB,V,TV,MC,AC,AH,AL=[z[k] for k in('PriceClose','PriceBasic','Volume','TotalValue','MarketCap','AdjClose','AdjHigh','AdjLow')];ex=[str(x) for x in z['exch']]
def tk(ten,loi,n): print(('DAT  ' if not loi else 'LECH ')+ten,n,'ca',len(loi),'lech',loi[:6])
T=F['T'];SG=F['S'];print(collections.Counter((s.get('mode'),s.get('door')) for s in SG))
G=collections.defaultdict(list)
# thanh khoan 20 phien
tvm=lambda i:np.nanmean(TV[max(0,i-19):i+1],0)
for s in SG:
    i,j=I[s['date']],J[s['sym']]; m=(s.get('mode'),s.get('door'))
    if s.get('door')=='V': continue
    close=m[0]=='close'; k='dong cua' if close else m[0]
    pct=PC[i,j]/PB[i,j]-1; vr=V[i,j]/np.nanmean(V[i-19:i+1,j]);vr2=V[i,j]/np.nanmean(V[i-20:i,j])
    hi=np.nanmax(AH[i-30:i,j]);lo=np.nanmin(AL[i-30:i,j]);hc=np.nanmax(AC[i-30:i,j]);lc=np.nanmin(AC[i-30:i,j])
    G['n'].append(1)
    x=(s['date'],s['sym'],k)
    if close or s.get('dat_dk18_dong_cua'):
        if pct<(.0555 if ex[j]!='HNX' else .0875): G['gia'].append(x+(round(float(pct),4),ex[j]))
        if min(abs(vr-(s.get('volr') or 0)),abs(vr2-(s.get('volr') or 0)))>.06 and close: G['volr khac'].append(x+(round(float(vr),2),round(float(vr2),2),s.get('volr')))
        if max(vr,vr2)<1.99: G['kl'].append(x+(round(float(vr),2),round(float(vr2),2)))
        if TV[i,j]<14.99e9: G['gtgd'].append(x+(float(TV[i,j])/1e9,))
    b=[(hc/lc-1),(hi/lo-1)]
    if min(abs(b[0]-s['base']),abs(b[1]-s['base']))>.004: G['nen khac'].append(x+tuple(round(float(q),3) for q in b)+(s['base'],))
    if s['base']>.24: G['nen>24'].append(x)
    if (s['score'] or 0)<45: G['diem'].append(x+(s['score'],))
    if s.get('uu_tien') not in (1,None): G['uu tien'].append(x+(s['uu_tien'],))
    r=tvm(i-1);rk=(np.nan_to_num(r)>np.nan_to_num(r)[j]).sum()+1;r0=tvm(i);rk0=(np.nan_to_num(r0)>np.nan_to_num(r0)[j]).sum()+1
    if min(rk,rk0)>123: G['top'].append(x+(int(rk),int(rk0)))
    if MC[max(0,i-5):i+1,j].max()<1e12: G['von hoa'].append(x)
n=len(G['n'])
for k,t in(('gia','16 gia tang du'),('kl','17 KL >=2x'),('volr khac','17b KL tinh lai trung'),('gtgd','18 GTGD >=15 ty'),('nen khac','19 nen tinh lai trung'),('nen>24','19b nen <=24%'),('diem','20 diem >=45'),('top','21 trong TOP120'),('uu tien','22 dung ma so 1'),('von hoa','23 von hoa')): tk(t,G[k],n)
# ban
L=collections.defaultdict(list)
for t in T:
    i0,i1,j=I[t['entry']],I[t['exit']],J[t['sym']]
    if i1-i0<3: L['T3'].append((t['sym'],t['entry'],t['exit']))
    f=(t['exit_px']*(1-.0025))/(t['entry_px']*(1.0015))-1; f2=t['exit_px']/ (t['entry_px'])-1
    if min(abs(f*100-t['pnl_pct']),abs((t['exit_px']*(1-.0025)/t['entry_px']-1)*100-t['pnl_pct']))>.06 and not t.get('pyr_date') and t['frac']==1: L['pnl'].append((t['sym'],t['entry'],round(f*100,2),t['pnl_pct']))
    if t['frac']==1 and abs(t['exit_raw']-PC[i1,j])>1 : L['giaban'].append((t['sym'],t['exit'],t['exit_raw'],float(PC[i1,j]),t['reason'][:25]))
    if 'Momentum' in t['reason']:
        pk=max(AC[q,j]/t['entry_px']-1 for q in range(i0+1,i0+4))
        if pk>=.0102 or i1-i0!=3: L['mom'].append((t['sym'],t['entry'],round(float(pk),4),i1-i0))
    if 'Cond9' in t['reason'] and i1-i0!=3: L['c9'].append((t['sym'],t['entry'],i1-i0))
    if t['frac']==1 and i1-i0>=3 and not t.get('hard') and 'Khoá lãi' not in t['reason'] and 'Đổi ngựa' not in t['reason'] and not t.get('pyr_date'):
        for q in range(i0+3,i1):
            pk=max(AC[w,j]/t['entry_px']-1 for w in range(i0,q+1));g=AC[q,j]/t['entry_px']-1
            fl=.08 if pk>=.151 else .06 if pk>=.121 else .02 if pk>=.081 else None
            if fl is not None and pk<.2 and g<fl-.002: L['khoa'].append((t['sym'],t['entry'],cal[q],round(float(pk),3),round(float(g),3),t['reason'][:30]));break
for k,t in(('T3','24 ban som nhat T+3'),('pnl','25 lai lo sau phi'),('giaban','26 gia ban = dong cua'),('mom','27 momentum T+3'),('c9','28 truot DK9 ban T+3'),('khoa','29 khoa lai khong bi bo sot')): tk(t,L[k],len(T))
# chong cheo
ov=[];by=collections.defaultdict(list)
for t in T: by[t['sym']].append((t['entry'],t['exit']))
for s,a in by.items():
    a=sorted(set(a))
    for x,y in zip(a,a[1:]):
        if y[0]<x[1] and x[0]!=y[0]: ov.append((s,x,y))
tk('30 khong om 2 lenh cung ma',ov,len(T))
# 1 lenh do treo
pr=[(s['date'],s['sym'],(s.get('ordimb') or 0)>=1.4 and s.get('dat_dk18_dong_cua') is not False) for s in SG if s.get('door')!='V'];ex_={(t['sym'],t['entry']):t['exit'] for t in T};bad=[]
c=collections.Counter(d for d,_,_ in pr);bad+=[(d,k) for d,k in c.items() if k>1]
for d,s,ok in pr:
    if ok: continue
    e=ex_.get((s,d))
    bad+=[(s,d,e,s2,d2) for d2,s2,_ in pr if e and d<d2<e]
tk('31 toi da 1 lenh do treo',bad,len(pr))
tk('32 tran nganh/tong luc vao',[(t['sym'],t['entry'],t['x0']) for t in T if t.get('x0') and (t['x0'][1]>.505 and t['x0'][0]<.49 or t['x0'][2]>1.001 or t['x0'][0]>.505)],len(T))
