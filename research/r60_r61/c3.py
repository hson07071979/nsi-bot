import pickle,numpy as np
F=pickle.load(open('/tmp/run_full.pkl','rb'));z=np.load('/tmp/w6/data/fa.npz',allow_pickle=True);S={str(s):j for j,s in enumerate(z['sym'])};c={str(x):i for i,x in enumerate(z['cal'])};TV=np.nan_to_num(z['TotalValue']);V=np.nan_to_num(z['Volume']);PC,PB=z['PriceClose'],z['PriceBasic'];ex=[str(x) for x in z['exch']]
bad=[[],[],[]];n=0;mn=[]
for s in F['S']:
    if s.get('door')=='V': continue
    i,j=c[s['date']]-1,S[s['sym']];n+=1;w=sorted(TV[i-19:i+1,j]);me=(w[9]+w[10])/2;h=(sum(TV[i-19:i+1,j])/20)/(sum(TV[i-139:i-19,j])/120);mn.append((me/1e9,h))
    if me<10e9-1: bad[0].append((s['date'],s['sym'],me/1e9))
    if not .4999<=h<=2.0001: bad[1].append((s['date'],s['sym'],round(h,3)))
    p=PC[i,j]/PB[i,j]-1;vr=V[i,j]/(V[i-19:i+1,j].mean() or 1)
    if p>=.0561 and vr>=2.01 and TV[i,j]>=15e9 and ex[j]!='HNX': bad[2].append((s['date'],s['sym'],round(float(p),3),round(float(vr),2)))
print('VONG 3 cua chinh',n,'lenh | thanh khoan giua <10 ty:',bad[0],'| do nong ngoai 0,5-2:',bad[1],'| mua duoi:',bad[2]);a=np.array(mn);print('giua nho nhat %.1f ty, nong %.2f..%.2f'%(a[:,0].min(),a[:,1].min(),a[:,1].max()))
