import sys,time,json,pickle,warnings;warnings.filterwarnings('ignore')
from run_b import *
F=[30,32.5,35,37.5,40,42.5,45,47.5,50,55,60,65,70,75,80,85,90]
def duoi():   # (ngay, ma) KHONG phai mua duoi: phien truoc chua bung no gia + KL
    d,I,tls,sect=E.load();S=[str(x) for x in d['sym']];cal=[str(x) for x in d['cal']];s=set()
    for i in range(cal.index('2019-01-02'),len(cal)):
        for j in np.where(~((I['pct'][i-1]>=.056)&(I['volr'][i-1]>=2)))[0]: s.add((cal[i],S[j]))
    return s
def met(r):
    m=E.metrics(r);e=r['eq'];o=dict(ca=m['total_return']*100,dd=m['maxdd']*100,pf=float(m['pf']),n=m['trades'],wr=m['winrate']*100)
    for a,b in(('2019','2023'),('2023','2027'),('2025','2027')):
        x=[v for v in e if v[0]<b];z=[v for v in x if v[0]<a];p=(z[-1][1] if z else x[0][1]);o[f'{a}-{b}']=(float(x[-1][1])/float(p)-1)*100
    for y in range(2019,2027):
        x=[v for v in e if v[0]<str(y+1)];z=[v for v in x if v[0]<str(y)];p=(z[-1][1] if z else x[0][1]);o[str(y)]=(float(x[-1][1])/float(p)-1)*100
    return o
if __name__=='__main__':
    K=duoi();pickle.dump(K,open('/tmp/kd.pkl','wb'));R={}
    for f in F:
        for t,k in(('goc',{}),('truot0.2',dict(slip=.002)),('camduoi',dict(wl_set=K))):
            a=time.time();r=E.run(dict(C0,score_floor=f,**k),log=False);o=R[f'{f}|{t}']=met(r)
            print(f"{f:5} {t:9} ca {o['ca']:6.0f} DD {o['dd']:5.2f} PF {o['pf']:.2f} n {o['n']:3d} wr {o['wr']:.1f} | 19-22 {o['2019-2023']:5.0f} 23+ {o['2023-2027']:5.0f} 25+ {o['2025-2027']:5.0f} | {time.time()-a:.1f}s",flush=True)
    json.dump(R,open('/tmp/r59_grid.json','w'))
