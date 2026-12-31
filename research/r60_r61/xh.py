import json,glob,collections,sys,numpy as np
R=collections.defaultdict(dict)
for f in glob.glob('/tmp/k3_*.jsonl'):
    for l in open(f): x=json.loads(l);R[x[2],x[0]][x[1]]=x[3]
P=lambda z:(np.exp(z)-1)*100
for sl in sorted({k[0] for k in R}):
    B=R[sl,'DANG CHAY'];o=[]
    for (a,t),z in R.items():
        if a!=sl: continue
        s=[i for i in z if i in B];g=lambda f:np.array([f(z[i]) for i in s]);r=g(lambda o:P(sum(o['y'][4:])));b=np.array([P(sum(B[i]['y'][4:])) for i in s]);e=g(lambda o:P(sum(o['y'][:4])))
        o.append((r.mean(),f"{t:20} n{len(s):3d} | 23+ p10 {np.percentile(r,10):4.0f} giua {np.median(r):4.0f} tb {r.mean():4.0f} ±{r.std()/len(s)**.5:3.0f} hon {(r>b).mean()*100:3.0f}% | 19-22 {np.median(e):4.0f} | DD {np.median(g(lambda o:o['dd'])):5.1f} DD23 {np.median(g(lambda o:o['dd23'])):5.1f} | PF {np.median(g(lambda o:o['pf'])):.2f} n {np.median(g(lambda o:o['n23'])):.0f}"))
    print('TRUOT',sl);print('\n'.join(x[1] for x in sorted(o,reverse=True)))
