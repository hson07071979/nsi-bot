exec(open('/tmp/g1.py').read().replace('/tmp/w2','/tmp/w5').split("if __name__")[0])
import warnings;warnings.filterwarnings('ignore')
d,I=E.load()[:2];A=d['AdjClose'].astype('f8');V=np.nan_to_num(d['TotalValue']).astype('f8');N=len(A)
cs=lambda x:np.vstack([np.zeros((1,x.shape[1])),np.cumsum(x,0)])
def ma(x,n):
    c=cs(np.nan_to_num(x));k=cs((~np.isnan(x)).astype(float));r=np.full(x.shape,np.nan);r[n-1:]=(c[n:]-c[:-n])/np.maximum(k[n:]-k[:-n],1);return r
M=ma(A,150);v20=ma(V,20);v120=ma(V,120);base=np.full(A.shape,np.nan);base[20:]=v120[:-20];NG=v20/np.maximum(base,1);CA=A/M-1
DO=np.full(A.shape,np.nan);DO[20:]=M[20:]/M[:-20]-1
o=E.chan_vao
def cv(d_,I_,C,i):
    r=dict(o(d_,I_,C,i));q=C.get('_r')
    if q and i>=0:
        b=np.zeros(A.shape[1],bool)
        if 'ngmax' in q: b|=NG[i]>q['ngmax']
        if 'ngmin' in q: b|=NG[i]<q['ngmin']
        if 'ca' in q: b|=CA[i]<q['ca']
        if 'cax' in q: b|=CA[i]>q['cax']
        if 'do' in q: b|=DO[i]<q['do']
        if 'v20x' in q: b|=v20[i]>q['v20x']*1e9
        for j in np.where(b)[0]: r.setdefault(int(j),'gd')
    return r
E.chan_vao=cv
Q=[('dang chay',{}),('nong<=1.4',dict(ngmax=1.4)),('nong<=1.6',dict(ngmax=1.6)),('nong<=1.8',dict(ngmax=1.8)),('nong<=2',dict(ngmax=2)),('nong<=2.5',dict(ngmax=2.5)),('nong 0.5-1.6',dict(ngmin=.5,ngmax=1.6)),('nong>=0.5',dict(ngmin=.5)),('GTGD<=200ty',dict(v20x=200)),('GTGD<=400ty',dict(v20x=400)),('tren MA150',dict(ca=0)),('tren MA150 -5%',dict(ca=-.05)),('khong xa MA150 >25%',dict(cax=.25)),('khong xa >40%',dict(cax=.40)),('MA150 khong giam',dict(do=0)),('GD2: tren+len',dict(ca=0,do=0)),('tren MA150 + nong<=1.6',dict(ca=0,ngmax=1.6)),('tren -5% + nong 0.5-1.6',dict(ca=-.05,ngmin=.5,ngmax=1.6))]
if __name__=='__main__':
    for t,q in Q:
        a=[]
        for sl in(0,.002): E._CHAN.clear();a.append(met(E.run(dict(C0,slip=sl,_r=q),log=False)))
        print('%-26s'%t,f(a[0]),'| truot 23+ %.0f ca %.0f'%(a[1]['r23'],a[1]['ca']),flush=True)
