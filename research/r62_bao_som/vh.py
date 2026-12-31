import sys,os,warnings,datetime as dt,collections;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w6');os.chdir('/tmp/w6')
import numpy as np,engine2 as E,produce2 as P,spec_export as SX,signal_spec as SP
C=dict(E.CFG);C.update(P.PROD);d,I,tls,sect=E.load();cal=[str(x)[:10] for x in d['cal']];N=len(cal);S=[str(x) for x in d['sym']];J={s:j for j,s in enumerate(S)}
r=E.run(C,log=True);T=r['trades'];SG=[s for s in r['signals'] if s.get('door')!='V']
def cut(i):   # du lieu nhu toi phien i: KHONG co dong nao cua phien sau
    return {k:(v[:i+1] if hasattr(v,'shape') and v.shape[:1]==(N,) else v) for k,v in d.items()},{k:(v[:i+1] if hasattr(v,'shape') and v.shape[:1]==(N,) else v) for k,v in I.items()}
ph=E.phut_chot();loi=[];n=kq=0;K=collections.Counter()
for s in SG:
    i,j=cal.index(s['date']),J[s['sym']];E._CHAN.clear();d2,I2=cut(i-1);v=E.chan_vao(d2,I2,C,i-1);n+=1
    if j in v: loi.append((s['date'],s['sym'],v[j]))
    if s['date']>='2025':
        E._CHAN.clear();sp=SX.sp_ma(d,I,tls,sect,C,i-1,j,dt.date.fromisoformat(s['date']));st=(ph.get(s['sym']) or {}).get(s['date'])
        if st:
            q=SP.chot_du(sp,st,float(d['PriceBasic'][i,j]),C,ar=float(d['PriceClose'][i,j]/d['AdjClose'][i,j]));K[(s['mode'],'14:10 du' if q.get('ok') else 'chua du 14:10')]+=1
        else: K[(s['mode'],'khong co nen phut')]+=1
print('1) LUAT TINH DUOC TOI HOM TRUOC (xoa sach du lieu ngay mua):',n,'lenh, bi chan',loi)
print('2) TU 2025 dung dac ta toi truoc + nen phut 14:10:',dict(K))
# 3) luat co bop het hang khong
w=[]
for i in range(cal.index('2025-01-02'),N):
    E._CHAN.clear();b=E.chan_vao(d,I,C,i);w.append((sum(bool(x) for x in []),len(b)))
top=np.argsort(-np.nan_to_num(I['tvma20'][N-1]))[:120];c=collections.Counter()
for i in range(N-120,N):
    E._CHAN.clear();b=E.chan_vao(d,I,C,i);t=np.argsort(-np.nan_to_num(I['tvma20'][i]))[:120]
    for j in t:
        x=b.get(int(j));c['qua' if x is None else x.split(':')[0].split(' phiên')[0][:26]]+=1
print('3) TOP120, 120 phien gan nhat, TB ma/phien:',{k:round(v/120,1) for k,v in c.items()})
# 4) mua o gia tran?
tr=[s for s in SG if s['date']>='2023'];a=0;b=[]
for s in tr:
    i,j=cal.index(s['date']),J[s['sym']];px=float(s.get('raw_px') or d['PriceClose'][i,j]);p=px/float(d['PriceBasic'][i,j])-1
    if p>=.066: a+=1;b.append((s['date'],s['sym'],s['mode'],round(p*100,2)))
print('4) mua sat tran (>=6,6%%): %d/%d lenh tu 2023'%(a,len(tr)),collections.Counter(x[2] for x in b))
M=lambda r:(lambda e:'23+ %.0f%% ca %.0f%% DD %.2f n %d'%((e[-1][1]/[x for x in e if x[0]<'2023'][-1][1]-1)*100,(e[-1][1]/C['nav0']-1)*100,E.metrics(r)['maxdd']*100,E.metrics(r)['trades']))([(str(x[0]),float(x[1])) for x in r['eq']])
y25=lambda r:(lambda e:(e[-1][1]/[x for x in e if x[0]<'2025'][-1][1]-1)*100)([(str(x[0]),float(x[1])) for x in r['eq']])
print('nhu web:',M(r),'tu 2025 %.0f'%y25(r))
r2=E.run(dict(C,chi_vao_khi_bao_tu='2025-01-02'),log=True);print('5) CHI LENH CHUONG KIP BAO tu 2025:',M(r2),'tu 2025 %.0f'%y25(r2))
fm=[(x[1],x[0]) for x in b];r3=E.run(dict(C,force_miss=fm),log=False);print('6) bo het lenh sat tran tu 2023:',M(r3))
A={(t['sym'],t['entry']):t['pnl_pct'] for t in T};B={(t['sym'],t['entry']):t['pnl_pct'] for t in r2['trades']};z=sorted(((A[k],)+k for k in A.keys()-B.keys()),reverse=True);print('mat:',z[:6],z[-4:],len(z))
