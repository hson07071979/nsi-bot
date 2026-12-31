import sys;sys.argv=['x','ALL'];import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/tmp/an.py').read())
V=[sorted(set(A[:,i])) for i in range(len(K))]
prs=[(i,j) for i in range(len(K)) for j in range(i+1,len(K)) if {K[i],K[j]}&{'vol_floor','score_floor','trig','base_range','med','top_n','nmax','nmin'}]
def ft(M):
    c=[np.ones(len(M))];
    for i in range(len(K)):
        for v in V[i][1:]: c.append((M[:,i]==v)*1.)
    for i,j in prs:
        for a in V[i][1:]:
            for b in V[j][1:]: c.append(((M[:,i]==a)&(M[:,j]==b))*.35)
    return np.array(c).T
Xf=ft(A);G=Xf.T@Xf+np.eye(Xf.shape[1])*12
ys=dict(g23=g23,g19=g19,dd=dd,n=n23.astype(float));W={k:np.linalg.solve(G,Xf.T@v) for k,v in ys.items()}
idx=np.arange(len(A))%5==0;Gt=Xf[~idx].T@Xf[~idx]+np.eye(Xf.shape[1])*12
for k,v in ys.items(): p=Xf[idx]@np.linalg.solve(Gt,Xf[~idx].T@v[~idx]);print(k,'tuong quan ngoai mau %.2f'%np.corrcoef(p,v[idx])[0,1])
rng=np.random.default_rng(0);n=250000;M=np.array([rng.choice(v,n) for v in V]).T
im,it=K.index('ma'),K.index('tol');M[M[:,im]=='0',it]='-';M=M[~((M[:,im]!='0')&(M[:,it]=='-'))]
S=[]
for a in range(0,len(M),20000):
    X_=ft(M[a:a+20000]);S.append(np.array([X_@W[k] for k in('g23','g19','dd','n')]).T)
S=np.vstack(S);ok=(S[:,3]>=135)&(S[:,2]<=13);score=S[:,0]/4+.5*S[:,1]/4;o=[i for i in np.argsort(-np.where(ok,score,-9))][:400]
import collections as cc
print('TOP 400 tren 250 nghin bo mo phong: ty le tung muc');
for i in range(len(K)): print(K[i],dict(cc.Counter(M[o,i]).most_common(4)))
pick=[];
for q in o:
    if all((M[q]!=M[p]).sum()>=6 for p in pick): pick.append(q)
    if len(pick)>=14: break
json.dump([dict(zip(K,[json.loads(v) if v!='-' else 0 for v in M[q]])) for q in pick],open('/tmp/pick.json','w'))
for q in pick: print([round(float(x),2) for x in S[q]],M[q].tolist())
