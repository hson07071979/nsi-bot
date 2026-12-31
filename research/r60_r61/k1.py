exec(open('/tmp/k0.py').read().split("if __name__")[0])
k=int(sys.argv[1])
if __name__=='__main__':
    o=open(f'/tmp/k1_{k}.jsonl','a')
    # A. MA100-200 mot chieu, 40 hat
    m=0
    for s_ in range(1,41):
        for t in ['']+[f'{n}|{tol}' for n in range(100,201,10) for tol in((0,-.05) if n%50==0 else (0,))]:
            m+=1
            if m%2!=k: continue
            q=dict(med=10)
            if t: n,tol=t.split('|');q.update(ma=int(n),tol=float(tol))
            o.write(json.dumps(['MA',t,s_,chay({},q,miss_prob=.1,miss_seed=s_)])+'\n');o.flush()
    # B. ngau nhien moi dieu kien cung doi
    F=dict(score_floor=[40,42.5,45,47.5,50,55],vol_floor=[1.8,2.,2.2,2.5],trig=[.05,.053,.056,.06,.065],base_range=[.18,.21,.24,.27,.30],med=[1,5,10,15,20],nmax=[0,2.5,2,1.8,1.6,1.4],nmin=[0,.3,.5,.6],ma=[0,100,125,150,175,200],tol=[0,-.05])
    for n in(125,175): CM[n]=(A/ma(A,n)-1).astype('f4')
    R=random.Random(1000+k);n=0
    while n<3000 and not os.path.exists('/tmp/DUNG'):
        n+=1;c={a:R.choice(b) for a,b in F.items()};ky={a:c[a] for a in('score_floor','vol_floor','trig','base_range')};q={a:c[a] for a in('med','nmax','nmin','ma','tol')}
        o.write(json.dumps(['LH',c,n*2+k,chay(ky,q,miss_prob=.1,miss_seed=n*2+k,slip=.001)])+'\n');o.flush()
