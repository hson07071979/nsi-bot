exec(open('/tmp/k0.py').read().split("if __name__")[0])
k=int(sys.argv[1])
for n in(125,175): CM[n]=(A/ma(A,n)-1).astype('f4')
QK=('med','nmax','nmin','ma','tol')
H=dict(med=10,nmin=.5,nmax=2)
L={'DANG CHAY':({},H),'truoc do nong':({},dict(med=10)),'+MA200':({},dict(H,ma=200)),'+MA200 -5%':({},dict(H,ma=200,tol=-.05)),'nong .5-1.8':({},dict(H,nmax=1.8)),'nong .5-1.6':({},dict(H,nmax=1.6)),'nong .3-2':({},dict(H,nmin=.3)),'nong <=1.8':({},dict(med=10,nmax=1.8)),
'MA30->50':(dict(trail_ma=50),H),'diem 42.5':(dict(score_floor=42.5),H),'nen 27':(dict(base_range=.27),H),'gia 6':(dict(trig=.06),H),'gia 6.5':(dict(trig=.065),H),'KL 2.2':(dict(vol_floor=2.2),H),'TOP110':(dict(top_n=110),H),'bigwin 15':(dict(big_win=.15),H),'mo .5%':(dict(mo_need=.005),H),
'MA200-5%+1.8+42.5':(dict(score_floor=42.5),dict(H,nmax=1.8,ma=200,tol=-.05)),'gia6+MA200-5%':(dict(trig=.06),dict(H,ma=200,tol=-.05))}
for i,c in enumerate(json.load(open('/tmp/pick.json')),1): L[f'MAY {i}']=({a:v for a,v in c.items() if a not in QK},{a:c[a] for a in QK})
if __name__=='__main__':
    ten=json.load(open(sys.argv[4])) if len(sys.argv)>4 else list(L);a,b=int(sys.argv[2]),int(sys.argv[3]);o=open(f'/tmp/k3_{k}.jsonl','a');m=0
    da=set()
    import glob
    for fn in glob.glob('/tmp/k3_*.jsonl'):
        for l in open(fn):
            try:x=json.loads(l);da.add((x[0],x[1],x[2]))
            except Exception:pass
    for sl in((0.,.002) if len(sys.argv)>4 else (0.,)):
        for s_ in range(a,b):
            for t in ten:
                m+=1
                if m%2!=k or (t,s_,sl) in da: continue
                o.write(json.dumps([t,s_,sl,chay(*L[t],miss_prob=.1,miss_seed=s_,slip=sl)])+'\n');o.flush()
    if k==0 and len(sys.argv)<5:
        for t in L: print(t,s(chay(*L[t])),'| truot',s(chay(*L[t],slip=.002))[:20],flush=True)
    print('XONG',flush=True)
