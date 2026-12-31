exec(open('/tmp/ev.py').read().split(chr(10)+'if __name__')[0])
import datetime as dt
from engine import as_of,canslim_score
v5=ma(VO,5);v60=ma(VO,60);kho=rmin(v5/np.maximum(v60,1),20)           # can cung: KL 5 phien thap nhat / TB60 trong 20 phien
M50=ma(A,50);TT=np.nanmean(np.where(uni,pct,np.nan),1);TI=np.cumsum(np.nan_to_num(TT));tt20=np.r_[np.zeros(20),TI[20:]-TI[:-20]];rs=np.nan_to_num(I['rs'])
F40=np.full(A.shape,np.nan);F40[:-40]=A[40:]/A[:-40]-1;F20=np.full(A.shape,np.nan);F20[:-20]=A[20:]/A[:-20]-1
i23=next(i for i,x in enumerate(cal) if x>='2023');i19=next(i for i,x in enumerate(cal) if x>='2019')
G=dict(tr=[30,40,60,90],w=[.15,.2,.25,.35],win=[10,15,20,30,40],bmin=[0,.01,.03,.05,.07],bmax=[.07,.12,.2,.3],cho=[0,3,5,10],bat=[.03,.05,.08,.12,.15],vao=[0,.03,.06,.10,.15],kl=[1,1.5,2,2.5],ngay=[0,.02,.04])
X=dict(kho=[9,.7,.5,.4],m50=[0,1],rs=[0,30,50,70],tt=[-9,0,.02],dinhnen=[0,1])
R=random.Random(3);o=[]
def loc(k,x):
    z=wy(**k);s_=z['sig']&(kho<=x['kho'])&(rs>=x['rs'])&(tt20[:,None]>=x['tt'])
    if x['m50']: s_=s_&(A>M50)
    if x['dinhnen']: s_=s_&(A>=sh((nen(k['tr'])[0]+nen(k['tr'])[1])/2,k['win']))      # vuot giua nen = dau hieu manh (pha D)
    return s_
if __name__=='__main__':
    t0=time.time()
    while time.time()-t0<100:
        k={a:R.choice(b) for a,b in G.items()};x={a:R.choice(b) for a,b in X.items()}
        if k['bmin']>=k['bmax']: continue
        s_=loc(k,x);a=F40[i19:i23][s_[i19:i23]];b=F40[i23:][s_[i23:]];a=a[~np.isnan(a)];b=b[~np.isnan(b)]
        if len(a)<25 or len(b)<25: continue
        o.append((a.mean(),b.mean(),(a>0).mean(),(b>0).mean(),len(a),len(b),k,x))
    y_=np.array([z[:6] for z in o],float);print(len(o),'mau; TB 19-22 %.3f 23+ %.3f thang %.2f %.2f'%tuple(y_[:,:4].mean(0)),'tuong quan 2 giai doan %.2f'%np.corrcoef(y_[:,0],y_[:,1])[0,1])
    q=np.argsort(-y_[:,0])[:20];print('top20 theo 19-22 -> 23+: %.3f thang %.2f'%(y_[q,1].mean(),y_[q,3].mean()))
    q=np.argsort(-np.minimum(y_[:,0],y_[:,1]))[:12];L=[]
    for i in q: print([round(float(v),3) for v in y_[i]],o[i][6],o[i][7]);L.append([o[i][6],o[i][7]])
    json.dump(L,open('/tmp/wyL.json','w'))
