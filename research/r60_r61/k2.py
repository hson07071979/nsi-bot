exec(open('/tmp/k0.py').read().split("if __name__")[0])
k=int(sys.argv[1])
for n in(125,175): CM[n]=(A/ma(A,n)-1).astype('f4')
F=dict(score_floor=[40,42.5,45,47.5,50,55],vol_floor=[1.8,2.,2.2,2.5],trig=[.05,.053,.056,.06,.065],base_range=[.18,.21,.24,.27,.30],ordimb_min=[1.3,1.4,1.5],top_n=[100,110,120],
 profit_lock=[None,[[.08,.02],[.12,.06],[.15,.08]],[[.08,.02],[.12,.05]],[[.10,.03],[.15,.08]],[[.06,.01],[.10,.05],[.15,.08]]],t_valve=[4,6,8],mo_need=[.005,.01,.02],big_win=[.15,.2,.25],trail_ma=[20,30,50],conf=[1,2,3],v_up=[.16,.18,.20],v_size=[.2,.3],
 med=[1,5,10,15,20],nmax=[0,2.5,2,1.8,1.6,1.4],nmin=[0,.3,.5,.6],ma=[0,100,125,150,175,200],tol=[0,-.05])
QK=('med','nmax','nmin','ma','tol')
if __name__=='__main__':
    o=open(f'/tmp/k2_{k}.jsonl','a');R=random.Random(int(time.time())*2+k);lo=0
    if len(sys.argv)>2:
        for a in F:
            if a in QK: continue
            print(a,[s(chay({a:v},dict(med=10,nmin=.5,nmax=2)))[:34] for v in F[a]],flush=True)
        sys.exit()
    while not os.path.exists('/tmp/DUNG'):
        c={a:R.choice(b) for a,b in F.items()};sd=R.randrange(10**9)
        try: r=chay({a:v for a,v in c.items() if a not in QK},{a:c[a] for a in QK},miss_prob=.1,miss_seed=sd,slip=.001)
        except Exception as e:
            lo+=1;print(repr(e)[:200],flush=True)
            if lo>5: break
            continue
        o.write(json.dumps(['ALL',c,sd,r])+'\n');o.flush()
