import sys,os,json,time,datetime as dt,numpy as np,warnings;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w6');os.chdir('/tmp/w6')
from concurrent.futures import ThreadPoolExecutor
import phut_chot as PC
z=np.load('/tmp/w6/data/fa.npz',allow_pickle=True);cal={str(x)[:10]:i for i,x in enumerate(z['cal'])};SJ={str(s):j for j,s in enumerate(z['sym'])};CL=z['PriceClose'];PB=z['PriceBasic']
PH=json.load(open('/tmp/w6/data/phut_chot.json'))
def job(s):
    f=f'/tmp/ph/{s}.npz'
    if os.path.exists(f): return 'co'
    m=PC._goi(s,'ONE_MINUTE',130000);g=PC._goi(s,'ONE_DAY',800)
    if not m or not g or not m.get('t'): return 'loi '+s
    t=np.array(m['t'],'i8')+7*3600;day=t//86400;hm=((t%86400)//3600*100+(t%3600)//60).astype('i4');a={k:np.array(m[k],'f8') for k in 'hlcv'};del m
    gd={int((int(x)+7*3600)//86400):float(c) for x,c in zip(g['t'],g['c'])};R=[];D=[];n=0
    for ng in PH[s]:
        dn=(dt.date.fromisoformat(ng)-dt.date(1970,1,1)).days
        if ng not in cal or dn not in gd: continue
        k=float(CL[cal[ng],SJ[s]])/gd[dn];q=np.where(day==dn)[0]
        if not len(q) or not k>0: continue
        q=q[np.argsort(hm[q],kind='stable')];v=np.nan_to_num(a['v'][q]);c=a['c'][q]*k
        R.append(np.c_[hm[q],c,np.maximum.accumulate(a['h'][q]*k),np.minimum.accumulate(a['l'][q]*k),np.cumsum(v),np.cumsum(v*c),a['l'][q]*k,v]);D+= [ng]*len(q);n+=1
    np.savez_compressed(f,r=np.vstack(R) if R else np.zeros((0,8)),d=np.array(D));return n
if __name__=='__main__':
    L=[s for s in PH if s in SJ]
    with ThreadPoolExecutor(4) as ex:
        for i,(s,o) in enumerate(zip(L,ex.map(job,L))):
            if i%20==0 or isinstance(o,str) and o!='co': print(i,s,o,time.strftime('%H:%M:%S'),flush=True)
    print('XONG',len(os.listdir('/tmp/ph')),'/',len(L))
