import sys,json,time,collections,datetime as dt,numpy as np,warnings,pickle,os
warnings.filterwarnings('ignore')
import produce2 as P, engine2 as E
from screener import _rmax,_rmin
from vn300 import build_topn
from fa_ind import *
import inspect
import lookup as L
as_of=L.as_of; risk_gate=L.risk_gate; sc_=L.canslim_score
C0=dict(P.PROD)
def wl(floor=45,nen=.24):
    d,I,tls,sect=E.load(); S=[str(x) for x in d['sym']];cal=[str(x) for x in d['cal']]
    AC=d['AdjClose'];MC=E.mc_hieu_luc(d);h=_rmax(AC,30);l=_rmin(AC,30);br=(h-l)/np.where(l>0,l,np.nan)
    T=build_topn(I,120);out={};st=[k for k in range(len(cal)) if cal[k]>='2018-12-20']
    for i in st[:-1]:
        nx=dt.date.fromisoformat(cal[i+1]);g=T[i]&(MC[i]>=1e12)&(I['tvma20'][i]>=15e9)&(I['volat20'][i]>=.015)&(br[i]<=nen)&(I['nbars'][i]>=249)
        for j in np.where(g)[0]:
            f=as_of(tls.get(S[j]),nx) if tls.get(S[j]) else None
            if f is None: continue
            b,w,r=risk_gate(S[j],f)
            if b: continue
            nh=float(AC[i,j]/I['hi52'][i,j]-1) if I['hi52'][i,j]>0 else None
            s,_=sc_(f,I['rs'][i,j],I['mom3'][i,j],nh,float(I['volr'][i,j]),float(I['tvma20'][i,j]))
            if s==s: out[(cal[i+1],S[j])]=float(s)
    return out
def nam(r,y0):
    e=r['eq'];a=[x for x in e if x[0]<y0][-1][1];pk=a;dd=0
    for x in e:
        if x[0]>=y0:
            pk=max(pk,x[1]);dd=max(dd,1-x[1]/pk)
    return (e[-1][1]/a-1)*100,dd*100
def chay(ten,**k):
    r=E.run(dict(C0,**k),log=True);m=E.metrics(r);t=r['trades'];o=[]
    for y in('2023','2025'):
        tr=[x for x in t if x['entry']>=y];a,b=nam(r,y);gl=-sum(x['pnl_vnd'] for x in tr if x['pnl_vnd']<0) or 1
        o.append(f"{y}+: {a:+.1f}% DD {b:.1f} n {len(tr)} PF {sum(x['pnl_vnd'] for x in tr if x['pnl_vnd']>0)/gl:.2f}")
    print(f"{ten:34s} ca ky {m['total_return']*100:+.0f}% DD {m['maxdd']*100:.2f} PF {m['pf']} n {m['trades']} thang {m['winrate']*100:.1f} | "+' | '.join(o),flush=True);return r
if __name__=='__main__':
    W=wl();pickle.dump(W,open('/tmp/wl.pkl','wb'));print('wl',len(W))
    c=[s for (d_,s),v in W.items() if d_=='2026-12-29' and v>=45];print('watchlist cho phien 29/12',len(c),sorted(c))
    st={k for k,v in json.load(open('/home/claude/nguyensoninvest/thresholds.json'))['syms'].items() if v['state']=='cho'}
    A=chay('PROD');cho={k for k,v in W.items() if v>=45};fa={k for k,v in W.items() if v>=40}
    B=chay('B: chi watchlist (>=45)',wl_set=cho);B2=chay('B2: watchlist + nhom 40-45',wl_set=fa)
    X=chay('A: khong vao ma chi du luc dong cua (2025+)',no_close_tu='2025-01-02');AB=chay('A+B',wl_set=cho,no_close_tu='2025-01-02')
    for n,r in(('A PROD',A),('B',B)):
        chay(n+' truot 0,2%',slip=.002,**({} if n[0]=='A' else dict(wl_set=cho)))
    kA={(t['sym'],t['entry']):t for t in A['trades']};kB={(t['sym'],t['entry']) for t in B['trades']}
    sg={(s['sym'],s['date']):s for s in A['signals']}
    ng=[(k,t) for k,t in kA.items() if t.get('door')!='V' and (k[1],k[0]) not in cho];print('lenh PROD ngoai watchlist',len(ng),'thang',sum(t['pnl_pct']>0 for _,t in ng),'TB',np.mean([t['pnl_pct'] for _,t in ng]),'tong tr',sum(t['pnl_vnd'] for _,t in ng)/1e6)
    for k,t in sorted(ng,key=lambda z:-z[1]['pnl_vnd'])[:12]:print('  ',k,round(t['pnl_pct'],1),'diem toi truoc',W.get((k[1],k[0])),'luc vao',sg.get(k,{}).get('score'))
    cl=[(k,t) for k,t in kA.items() if k[1]>='2025' and sg.get(k,{}).get('mode')=='close'];print('chi du luc dong cua 2025+',[(k,round(t['pnl_pct'],1)) for k,t in cl])
