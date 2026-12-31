import json,glob,sys,numpy as np,itertools,collections
def doc(loai):
    R=[]
    for f in glob.glob('/tmp/k1a.jl')+glob.glob('/tmp/k2_*.jsonl'):
        for l in open(f):
            try:x=json.loads(l)
            except Exception: continue
            if x[0]==loai: R.append((x[1],x[3]))
    return R
P=lambda z:(np.exp(z)-1)*100
R=doc(sys.argv[1]);print(sys.argv[1],len(R))
K=list(R[0][0]);X=[[json.dumps(c[k]) for k in K] for c,_ in R]
g23=np.array([sum(o['y'][4:]) for _,o in R]);g19=np.array([sum(o['y'][:4]) for _,o in R]);dd=np.array([o['dd'] for _,o in R]);n23=np.array([o['n23'] for _,o in R])
# diem on dinh: binh quan % NAV nam ca 2 giai doan, tru phat sut giam
y=np.array([o['y'] for _,o in R]);U=.5*g23/4+.5*g19/4
print('g23 phan vi',P(np.percentile(g23,[10,50,90,99])).round(),'DD',np.percentile(dd,[10,50,90]).round(1))
A=np.array(X)
ma=K.index('ma') if 'ma' in K else None
if ma is not None: A[A[:,ma]=='0',K.index('tol')]='-'
print('== TAC DONG RIENG (binh quan tren moi to hop khac): lai/nam 23+ | lai/nam 19-22 | DD | so lenh')
for i,k in enumerate(K):
    L=sorted(set(A[:,i]),key=lambda v:(len(v)>6,v if v[0] in '[n"-' and len(v)>5 else float(v) if v not in('null','-') else -9))
    print(k,' ; '.join(f"{v}: {P(g23[A[:,i]==v].mean()/4):.1f}|{P(g19[A[:,i]==v].mean()/4):.1f}|{dd[A[:,i]==v].mean():.1f}|{n23[A[:,i]==v].mean():.0f}" for v in L), '±%.1f'%(100*g23.std()/4/np.sqrt((A[:,i]==L[0]).sum())))
# do vung: cho moi dieu kien khac doi, muc tot nhat cua k co con dung dau?
print('== MUC TOT NHAT CO CON DUNG DAU KHI DIEU KIEN KHAC DOI')
for i,k in enumerate(K):
    L=sorted(set(A[:,i]));T=lambda m:max(L,key=lambda v:U[m&(A[:,i]==v)].mean() if (m&(A[:,i]==v)).sum()>5 else -9)
    b=T(np.ones(len(A),bool));t=w=0;doi=[]
    for j,k2 in enumerate(K):
        if j==i: continue
        for v in set(A[:,j]):
            m=A[:,j]==v
            if m.sum()<40: continue
            t+=1;h=T(m);w+=h==b
            if h!=b: doi.append(f'{k2}={v}->{h}')
    print(f'{k}: tot nhat {b}, giu hang 1 o {w}/{t}',doi[:4])
# tuong tac cap: phan phuong sai
print('== CAP ANH HUONG NHAU MANH NHAT (F)')
r=U-U.mean()
for i in range(len(K)):
    for v in set(A[:,i]): r=np.where(A[:,i]==v,r-r[A[:,i]==v].mean(),r)
tot=((U-U.mean())**2).sum();print('phan giai thich boi tung dieu kien rieng le %.0f%%'%(100*(1-(r**2).sum()/tot)))
Z=[]
for i,j in itertools.combinations(range(len(K)),2):
    ss=0;c=0
    for a in set(A[:,i]):
        for b in set(A[:,j]):
            m=(A[:,i]==a)&(A[:,j]==b)
            if m.sum()>3: ss+=m.sum()*r[m].mean()**2;c+=1
    df=max(1,(len(set(A[:,i]))-1)*(len(set(A[:,j]))-1));F=(ss/df)/(((r**2).sum()-ss)/(len(r)-c));Z.append((F,ss/tot*100,K[i],K[j]))
for z in sorted(Z,reverse=True)[:8]: print('F %.1f  %.1f%%  %s x %s'%z)
