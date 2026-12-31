exec(open('/tmp/ev2.py').read().split(chr(10)+'if __name__')[0])
g0=E.v_signals;br=(I['base_hi']-I['base_lo'])/I['base_lo'];VV=g0(d,I,C0,br,T0);_r=E.run
def gan(m):
    if m is None: E.v_signals=g0;return
    z,kieu=m;E.v_signals=lambda *a,**k: dict(sig=(VV['sig']|z) if kieu=='them' else z,cond=VV['cond'],low=np.where(VV['sig'],VV['low'],rmin(A,20)) if kieu=='them' else rmin(A,20))
LAST={}
def run2(*a,**k): r=_r(*a,**k);LAST['r']=r;return r
E.run=run2
H=dict(med=10,nmin=.5,nmax=2);W=json.load(open('/tmp/wyL.json'));vib=wy(tr=60,w=.2,win=20,bmin=.0,bmax=.08,cho=3,bat=.05,vao=0,kl=1.5,ngay=.0)['sig']
L={'dang chay':None,'kieu VIB thay V':(vib,'thay'),'kieu VIB them vao V':(vib,'them')}
sau=wy(tr=60,w=.25,win=20,bmin=.05,bmax=.2,cho=3,bat=.10,vao=.03,kl=1.5,ngay=.02)['sig'];L['ru sau 5-20% them']=(sau,'them')
for i in(0,1,2,4): L[f'tot {i+1} them']=(loc(*W[i]),'them')
L['tot 1 thay']=(loc(*W[0]),'thay')
def vst():
    T=[t for t in LAST['r']['trades'] if t.get('door')=='V'];return [len(T),sum(t['pnl_pct']>0 for t in T),round(sum(t['pnl_pct'] for t in T),1)]
if __name__=='__main__':
    k=int(sys.argv[1]);o=open(f'/tmp/wm_{k}.jsonl','w')
    if k==0:
        for t,m in L.items():
            gan(m);x=chay({},H);T=[u for u in LAST['r']['trades'] if u.get('door')=='V' and u['entry']>='2023'];print(f'{t:22}',s(x),'| cua V 23+:',len(T),'lenh thang',round(100*np.mean([u['pnl_pct']>0 for u in T])) if T else '-','%% tb %+.1f'%(np.mean([u['pnl_pct'] for u in T]) if T else 0),flush=True)
    m_=0
    for s_ in range(1,61):
        for t,m in L.items():
            m_+=1
            if m_%2!=k: continue
            gan(m);o.write(json.dumps([t,s_,chay({},H,miss_prob=.1,miss_seed=s_),vst()])+'\n');o.flush()
    print('XONG')
