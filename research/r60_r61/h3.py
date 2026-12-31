import json,sys
exec(open('/tmp/h2.py').read().split("if __name__=='__main__'")[0])
k=int(sys.argv[1]);T=np.nan_to_num(I['tvma20'])
c2=E.chan_vao
def cw(d_,I_,C,i):
    r=c2(d_,I_,C,i);g=C.get('_tb')
    if g and i>=0:
        for j in np.where(T[i]<g*1e9)[0]: r.setdefault(int(j),'tb')
    return r
E.chan_vao=cw
L=[('goc',{})]+[('giua %g'%g,dict(gtgd_giua_min=g*1e9 or None)) for g in(0,1,3,5,7.5,12.5,15,20,30)]+[('tb %g'%g,dict(gtgd_giua_min=None,_tb=g)) for g in(15,20,25,30,40,50)]
L+=[('nong %g'%x,dict(_r=dict(ngmax=x))) for x in(1.2,1.4,1.6,1.8,2,2.2,2.5)]+[('nong .5-%g'%x,dict(_r=dict(ngmin=.5,ngmax=x))) for x in(1.6,1.8,2)]+[('nong>=.5',dict(_r=dict(ngmin=.5))),('MA150',dict(_r=dict(ca=0))),('MA150 len',dict(_r=dict(do=0)))]
out=open(f'/tmp/h3_{k}.jsonl','a');da=set()
import glob
for fn in glob.glob('/tmp/h3_*.jsonl'):
    for l in open(fn):
        try:x=json.loads(l);da.add((x[0],x[1],x[2]))
        except Exception:pass
n=0
for lo,hi,sl in((1,61,0.0),(1,21,.002)):
  for s in range(lo,hi):
    for t,q in L:
        n+=1
        if n%2!=k or (t,s,sl) in da: continue
        E._CHAN.clear();m=met(E.run(dict(C0,miss_prob=.10,miss_seed=s,slip=sl,**q),log=False));out.write(json.dumps([t,s,sl,m])+'\n');out.flush()
print('XONG')
