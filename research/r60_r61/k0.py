import sys,os,warnings,json,time,random;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w5');os.chdir('/tmp/w5')
import numpy as np,engine2 as E,produce2 as P
from numpy.lib.stride_tricks import sliding_window_view as sw
C0=dict(E.CFG);C0.update(P.PROD);d,I,tls,sect=E.load()
A=d['AdjClose'].astype('f8');V=np.nan_to_num(d['TotalValue']).astype('f8');N,K=A.shape;cal=[str(x)[:10] for x in d['cal']]
def ma(x,n):
    c=np.vstack([np.zeros((1,K)),np.cumsum(np.nan_to_num(x),0)]);k=np.vstack([np.zeros((1,K)),np.cumsum((~np.isnan(x)).astype(float),0)]);r=np.full(x.shape,np.nan);r[n-1:]=(c[n:]-c[:-n])/np.maximum(k[n:]-k[:-n],1);return r
v20=ma(V,20);b=np.full(A.shape,np.nan);b[20:]=ma(V,120)[:-20];NG=(v20/np.maximum(b,1)).astype('f4');del b
MED=np.zeros(A.shape,'f4');MED[19:]=np.median(sw(V.astype('f4'),20,axis=0),axis=-1)
CM={n:(A/ma(A,n)-1).astype('f4') for n in range(100,201,10)};del v20
THR0=I['thr_ls'].copy();HN=THR0>.07
class Mk:
    __slots__=('b',)
    def __init__(s,b): s.b=b
    def __contains__(s,j): return bool(s.b[j])
    def get(s,j,x=None): return 'chan' if s.b[j] else x
def mat(C):
    B=np.zeros((N,K),bool);q=C.get('_q') or {}
    if q.get('med'): B|=MED<q['med']*1e9
    if q.get('nmax'): B|=NG>q['nmax']
    if q.get('nmin'): B|=NG<q['nmin']
    if q.get('ma'): B|=CM[q['ma']]<q.get('tol',0)
    if q.get('duoi',1): B|=(I['pct']>=I['thr_ls'])&(I['volr']>=C['vol_floor'])&(d['TotalValue']>=C['gtgd_min'])
    return B
def chan(d_,I_,C,i): return Mk(E._B[i]) if i>=0 else Mk(np.zeros(K,bool))
E.chan_vao=chan
Y0=range(2019,2027)
def chay(k,q,**x):
    tr=k.get('trig',.056);I['thr_ls']=np.where(HN,THR0,np.float32(tr)).astype('f4')
    C=dict(C0,trig_hose=tr,**{a:b for a,b in k.items() if a!='trig'},**x);C['_q']=q;E._B=mat(C)
    r=E.run(C,log=False);e=r['eq'];D=np.array([v[0] for v in e]);L=np.log([float(v[1]) for v in e]);at=lambda y:L[np.searchsorted(D,str(y))-1] if np.searchsorted(D,str(y)) else L[0]
    j=np.searchsorted(D,'2023');Z=L[j-1:];w=1-np.exp(Z-np.maximum.accumulate(Z));W=1-np.exp(L-np.maximum.accumulate(L))
    u={(t['sym'],t['entry']) for t in r['trades']};g=sum(t['pnl_vnd'] for t in r['trades'] if t['entry']>='2023' and t['pnl_vnd']>0);l=-sum(t['pnl_vnd'] for t in r['trades'] if t['entry']>='2023' and t['pnl_vnd']<0)
    return dict(y=[round(float(at(y+1)-at(y)),4) for y in Y0],dd=round(float(W.max())*100,2),dd23=round(float(w.max())*100,2),pf=round(float(g/max(l,1)),2),n23=sum(z[1]>='2023' for z in u),n=len(u))
pc=lambda x:(np.exp(x)-1)*100
def s(o): return '23+ %4.0f ca %5.0f dd %.2f dd23 %.2f pf %.2f n23 %d n %d'%(pc(sum(o['y'][4:])),pc(sum(o['y'])),o['dd'],o['dd23'],o['pf'],o['n23'],o['n'])
if __name__=='__main__':
    for q in(dict(med=10),dict(med=10,nmin=.5,nmax=2),dict(med=10,ma=150)):
        t=time.time();o=chay({},q);print(q,s(o),'%.1fs'%(time.time()-t))
    t=time.time();print(s(chay(dict(trig=.05,vol_floor=1.8,base_range=.3,score_floor=40),dict(med=1))),'%.1fs'%(time.time()-t))
