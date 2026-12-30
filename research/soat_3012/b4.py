import pickle,json,collections,re
import numpy as np
F=pickle.load(open('/tmp/run_full.pkl','rb'));z=np.load('/tmp/w2/data/fa.npz',allow_pickle=True)
S=[str(x) for x in z['sym']];J={s:j for j,s in enumerate(S)};cal=[str(x) for x in z['cal']];I={c:i for i,c in enumerate(cal)}
PC,PB,V,TV,AC,AH,AL,BC,SC,BQ,SQ=[z[k] for k in('PriceClose','PriceBasic','Volume','TotalValue','AdjClose','AdjHigh','AdjLow','BuyCount','SellCount','BuyQuantity','SellQuantity')]
def tk(ten,loi,n): print(('DAT  ' if not loi else 'LECH ')+ten,n,'ca',len(loi),'lech',loi[:5])
T,SG=F['T'],F['S'];V_={(s['date'],s['sym']) for s in SG if s.get('door')=='V'}
print(collections.Counter(re.sub(r'\d.*|[A-Z]{3}$','',t['reason'])[:34] for t in T).most_common())
L=collections.defaultdict(list);n9=0
for s in SG:
    i,j=I[s['date']],J[s['sym']]
    if s.get('door')=='V':
        w=AC[i-20:i+1,j];lo=min(np.nanmin(AC[i-q,j]) for q in range(0,11))
        if AC[i,j]/lo-1<.1795: L['v18'].append((s['date'],s['sym'],round(float(AC[i,j]/lo-1),3),s.get('v_up')))
        if abs(float(s['size_pct']))>30.2: L['v30'].append((s['date'],s['sym'],float(s['size_pct'])))
        if TV[i,j]<14.99e9: L['vg'].append((s['date'],s['sym']))
    elif s.get('ordimb') is not None:
        n9+=1;a=(BQ[i,j]/BC[i,j])/(SQ[i,j]/SC[i,j])
        if abs(a-s['ordimb'])>.02 and abs(1/a-s['ordimb'])>.02: L['dk9'].append((s['date'],s['sym'],round(float(a),3),s['ordimb']))
nv=len(V_);tk('33 cua V bat lai >=18%',L['v18'],nv);tk('34 cua V <=30% NAV',L['v30'],nv);tk('35 cua V GTGD>=15 ty',L['vg'],nv);tk('36 DK9 tinh lai trung',L['dk9'],n9)
d=collections.Counter(a for a,_ in V_);tk('37 cua V toi da 1 lenh/phien',[x for x in d.items() if x[1]>1],nv)
ma=lambda i,j,n:np.nanmean(AC[i-n+1:i+1,j])
for t in T:
    i0,i1,j=I[t['entry']],I[t['exit']],J[t['sym']];g=AC[i1,j]/t['entry_px']-1;r=t['reason'];x=(t['sym'],t['entry'],t['exit'],round(float(g),3),r[:30]);pk=max(AC[q,j]/t['entry_px']-1 for q in range(i0,i1+1))
    if 'MA10' in r and not(AC[i1,j]<ma(i1,j,10) and pk>=.2): L['ma10'].append(x+(round(float(pk),3),))
    if 'MA30' in r and not AC[i1,j]<ma(i1,j,30): L['ma30'].append(x)
    if 'Đổi ngựa' in r and g>=.05: L['dn'].append(x)
    if 'Khoá lãi' in r:
        fl=.08 if pk>=.15 else .06 if pk>=.12 else .02
        if pk<.0795 or g>fl+.012: L['kl'].append(x+(round(float(pk),3),))
    if 'an thoi' in r or 'Van' in r:
        if i1-i0<4 or g>0.002: L['van'].append(x)
    if (t['entry'],t['sym']) in V_ and i1-i0>40: L['v40'].append(x)
    if not t.get('pyr_date') and i1-i0>=4:   # lo cham -10% ma khong ban
        q=[q for q in range(i0+3,i1) if AC[q,j]/t['entry_px']-1<-.1015]
        if q: L['hs'].append(x+(cal[q[0]],round(float(AC[q[0],j]/t['entry_px']-1),3)))
for k,n in(('ma10','38 thoat MA10 dung luc'),('ma30','39 thoat MA30 dung luc'),('dn','40 doi ngua chi ban ma lai <5%'),('kl','41 khoa lai ban dung nac'),('van','42 van T+4'),('v40','43 cua V toi da 40 phien'),('hs','44 cat lo cung khong bi bo sot')): tk(n,L[k],len(T))
P=json.load(open('/home/claude/nguyensoninvest/portfolio.json'));bad=[]
for c in P['closed']:
    a=c['exit_px'] if 'exit_px' in c else None
print(list(P['closed'][0].keys()));s=sum(c.get('pnl') or c.get('pnl_vnd') or 0 for c in P['closed']);print('45 so thuc te: von+lai',1e9+s,'NAV',P['nav'],'tien',P['cash'])
