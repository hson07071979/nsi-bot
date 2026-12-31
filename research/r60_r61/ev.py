exec(open('/tmp/k0.py').read().split("if __name__")[0])
import engine2 as E
from vn300 import build_topn
AL=d['AdjLow'].astype('f8');VO=np.nan_to_num(d['Volume']).astype('f8');T0=build_topn(I,120);uni=T0&(E.mc_hieu_luc(d)>C0['min_mktcap'])&(I['nbars']>=C0['min_history'])
def rmin(x,n): r=np.full(x.shape,np.nan);r[n-1:]=np.nanmin(sw(x,n,axis=0),-1);return r
def rmax(x,n): r=np.full(x.shape,np.nan);r[n-1:]=np.nanmax(sw(x,n,axis=0),-1);return r
def sh(x,k): r=np.full(x.shape,np.nan);r[k:]=x[:-k];return r
vr=I['volr'];pct=A/sh(A,1)-1
_c={}
def nen(tr):
    if tr not in _c: _c[tr]=(rmin(A,tr),rmax(A,tr))
    return _c[tr]
def wy(tr=60,w=.25,win=20,bmin=.01,bmax=.12,cho=3,bat=.05,vao=0.,kl=1.5,ngay=.02,can=None):
    """nen tr phien ket thuc truoc cua so win; day cua so thung day nen bmin..bmax; day cach it nhat cho phien; dong cua quay lai >= day nen*(1+vao); bat >= bat tu day; phien tang ngay, KL>=kl"""
    lo,hi=nen(tr);lo=sh(lo,win);hi=sh(hi,win);L=rmin(A,win);Lg=rmin(A,cho) if cho>0 else None
    c=(hi/lo-1<=w)&(L<lo*(1-bmin))&(L>=lo*(1-bmax))&(A>=lo*(1+vao))&(A>=L*(1+bat))
    if cho>0: c&=Lg>L*1.0001           # day khong nam trong cho phien cuoi = da tai tich luy
    c&=uni; trig=(vr>=kl)&(pct>=ngay)
    s_=c&trig; r=s_.copy()
    for q in range(1,11): r[q:]&=~s_[:-q]    # lan dau trong 10 phien
    return dict(sig=r,cond=c,low=L)
def fw(sig,tu='2019'):
    i0=next(i for i,x in enumerate(cal) if x>=tu);o=[]
    for i,j in zip(*np.where(sig)):
        if i<i0 or i+40>=N: continue
        p=A[i:i+41,j]
        if np.isnan(p).any(): continue
        o.append((p[20]/p[0]-1,p[40]/p[0]-1,p.max()/p[0]-1,p.min()/p[0]-1))
    o=np.array(o);return None if len(o)<8 else 'n%4d | T+20 %+5.1f%% thang %2.0f%% | T+40 %+5.1f%% giua %+5.1f%% thang %2.0f%% | dinh %+5.1f day %+5.1f'%(len(o),o[:,0].mean()*100,(o[:,0]>0).mean()*100,o[:,1].mean()*100,np.median(o[:,1])*100,(o[:,1]>0).mean()*100,o[:,2].mean()*100,o[:,3].mean()*100)
if __name__=='__main__':
    br=(I['base_hi']-I['base_lo'])/I['base_lo'];V0=E.v_signals(d,I,C0,br,T0)
    print('cua V hien tai',fw(V0['sig']),'\n   tu 23',fw(V0['sig'],'2023'));print('moi phien moi ma',fw(uni&(np.random.default_rng(1).random(uni.shape)<.01)))
    for k in [dict(),dict(tr=30),dict(tr=40),dict(tr=90),dict(tr=120),dict(w=.18),dict(w=.35),dict(win=10),dict(win=30),dict(win=40),dict(bmin=0),dict(bmin=.03),dict(bmin=.05),dict(bmax=.07),dict(bmax=.2),dict(cho=0),dict(cho=5),dict(cho=10),dict(bat=.08),dict(bat=.12),dict(vao=.03),dict(vao=.06),dict(kl=1),dict(kl=2),dict(kl=2.5),dict(ngay=.0),dict(ngay=.04),dict(ngay=.056)]:
        z=wy(**k);print(k,fw(z['sig']),'\n   tu 23',fw(z['sig'],'2023'))
    j=[str(x) for x in d['sym']].index('VIB');z=wy(kl=1,ngay=0,bat=.02,bmin=0);print('VIB',[(cal[i],round(float(A[i,j]))) for i in np.where(z['cond'][:,j])[0][-6:]],cal[-1],[round(float(x)) for x in A[-12:,j]])
