import json,glob,collections,numpy as np
R=collections.defaultdict(dict)
for f in glob.glob('/tmp/wm_*.jsonl'):
    for l in open(f): x=json.loads(l);R[x[0]][x[1]]=(x[2],x[3])
P=lambda z:(np.exp(z)-1)*100;B=R['dang chay']
for t,z in R.items():
    s=[i for i in z if i in B];r=np.array([P(sum(z[i][0]['y'][4:])) for i in s]);b=np.array([P(sum(B[i][0]['y'][4:])) for i in s]);v=np.array([z[i][1] for i in s])
    print(f"{t:22} n{len(s)} | 23+ p10 {np.percentile(r,10):4.0f} giua {np.median(r):4.0f} hon {(r>b).mean()*100:3.0f}% | 19-22 {np.median([P(sum(z[i][0]['y'][:4])) for i in s]):4.0f} | DD {np.median([z[i][0]['dd'] for i in s]):.1f} PF {np.median([z[i][0]['pf'] for i in s]):.2f} | cua V {v[:,0].mean():.0f} lenh thang {v[:,1].sum()/v[:,0].sum()*100:.0f}% tb {v[:,2].sum()/v[:,0].sum():+.1f}%")
