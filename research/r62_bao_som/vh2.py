exec(open('/tmp/vh.py').read().split("ph=E.phut_chot()")[0])
ph=E.phut_chot()
def tran(ref,ex):
    x=ref*(1.10 if ex=='HNX' else 1.07);b=100 if ex=='HNX' else 10 if x<10000 else 50 if x<50000 else 100;return np.floor(round(x/b,6))*b
R=[]
for s in SG:
    if s['date']<'2023': continue
    i,j=cal.index(s['date']),J[s['sym']];ref=float(d['PriceBasic'][i,j]);c=tran(ref,str(d['exch'][j]));cl=float(d['PriceClose'][i,j]);px=float(s.get('raw_px') or cl);lo=float(d['PriceLow'][i,j]);V=float(d['Volume'][i,j]);BQ=float(np.nan_to_num(d['BuyQuantity'][i,j]));SQ=float(np.nan_to_num(d['SellQuantity'][i,j]))
    st=(ph.get(s['sym']) or {}).get(s['date']);sau=(1-float(st[4])/V) if st else None
    R.append(dict(d=s['date'],s=s['sym'],m=s['mode'],mua_tran=px>=c-1,dong_tran=cl>=c-1,sau=sau,sau_ty=(sau*V*cl/1e9 if sau is not None else None),du_mua=(BQ-V)/V if V else 0))
tr=[x for x in R if x['mua_tran']];print('lenh cua chinh tu 2023',len(R),'| gia mua DUNG gia tran',len(tr),collections.Counter(x['m'] for x in tr))
c1=[x for x in tr if x['m'] in('chot','du_phong') and x['sau'] is not None]
print('co nen phut, mua o tran:',len(c1),'| dong cua khong con tran (mo tran, chac khop):',sum(not x['dong_tran'] for x in c1),'| GTGD khop SAU 14:10 (ty) phan vi',np.percentile([x['sau_ty'] for x in c1],[10,25,50,75]).round(1),'| ty le KL sau 14:10',np.percentile([x['sau'] for x in c1],[10,50,90]).round(2))
khoa=[x for x in c1 if x['dong_tran'] and x['sau_ty']<3];print('khoa cung (tran, sau 14:10 khop <3 ty):',[(x['d'],x['s'],round(x['sau_ty'],1)) for x in khoa])
def m(rr):
    e=[(str(x[0]),float(x[1])) for x in rr['eq']];return (e[-1][1]/[x for x in e if x[0]<'2023'][-1][1]-1)*100
al=[(x['s'],x['d']) for x in tr];rng=np.random.default_rng(5)
print('tat ca khop',round(m(r)));
print('bo cac lenh khoa cung',round(m(E.run(dict(C,force_miss=[(x['s'],x['d']) for x in khoa]),log=False))))
for p in(.25,.5):
    z=[]
    for k in range(12):
        q=[a for a in al if rng.random()<p];z.append(m(E.run(dict(C,force_miss=q),log=False)))
    print('mua hut %d%% lenh gia tran: giua %+.0f thap %+.0f cao %+.0f'%(p*100,np.median(z),min(z),max(z)),flush=True)
