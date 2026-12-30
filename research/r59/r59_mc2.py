import sys,json,os,time,warnings;warnings.filterwarnings('ignore')
from r59_grid import *
k=int(sys.argv[1]);G=[45,40,42.5,47.5,50,55,35,30,60,43,44,46,37.5,32.5,52.5,65,70,75,80,85,90]
J=[(f,s,0.0) for s in range(1,101) for f in G]+[(f,s,.002) for s in range(1,41) for f in(40,42.5,44,45,46,47.5,50,55)]
out=open(f'/tmp/mc_{k}.jsonl','a');E.load()
for n,(f,s,sl) in enumerate(J):
    if n%2!=k: continue
    m=met(E.run(dict(C0,score_floor=f,slip=sl,miss_prob=.10,miss_seed=s),log=False))
    out.write(json.dumps([f,s,sl,m])+'\n');out.flush()
