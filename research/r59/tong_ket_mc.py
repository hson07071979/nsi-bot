import json,collections,numpy as np
R={}
for f in('/tmp/mc_all.jsonl','/tmp/mc_0.jsonl','/tmp/mc_1.jsonl'):
    for l in open(f):
        try:x=json.loads(l);R[(x[0],x[1],x[2])]=x[3]
        except Exception:pass
fs=sorted({k[0] for k in R});q=lambda a,p:float(np.percentile(a,p))
for sl,N in((0.0,100),(.002,40)):
    print('TRUOT',sl);out=[]
    B=[R[(45,s,sl)] for s in range(1,N+1)]
    for f in fs:
        A=[R.get((f,s,sl)) for s in range(1,N+1)]
        if None in A: continue
        g=lambda k:[a[k] for a in A];h=[a['2023-2027']-b['2023-2027'] for a,b in zip(A,B)]
        o=dict(f=f,p10=q(g('2023-2027'),10),p50=q(g('2023-2027'),50),dd50=q(g('dd'),50),dd90=q(g('dd'),90),pf=q(g('pf'),50),ca=q(g('ca'),50),a=q(g('2019-2023'),50),b=q(g('2025-2027'),50),thang=100*np.mean([x<0 for x in h]),n=q(g('n'),50));out.append(o)
        print(f"{f:5} tu23 p10 {o['p10']:5.0f} tv {o['p50']:5.0f} | ca {o['ca']:6.0f} | 19-22 {o['a']:5.0f} 25+ {o['b']:5.0f} | DD tv {o['dd50']:5.1f} p90 {o['dd90']:5.1f} PF {o['pf']:.2f} n {o['n']:.0f} | 45 hon {o['thang']:.0f}%")
    if sl==0: json.dump(out,open('/tmp/mc_kq.json','w'))
print(len(R))
