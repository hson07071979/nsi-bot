import sys,io,contextlib;sys.argv=['x','ALL']
with contextlib.redirect_stdout(io.StringIO()): exec(open('/tmp/an.py').read())
import glob
B=[];
for f in glob.glob('/tmp/k3_*.jsonl'):
    for l in open(f):
        x=json.loads(l)
        if x[0]=='DANG CHAY' and x[2]==0: B.append(x[3]['y'])
B=np.mean(B,0);print('nam        ',list(range(2019,2027)));print('dang chay  ',P(B).round().tolist())
print('TB mau     ',P(y.mean(0)).round().tolist())
tot=[]
for t in range(3,8):
    q=y[:,:t].sum(1)-0*dd;o=np.argsort(-q);r=[P(y[o[:m],t].mean()) for m in(1,20,100)];pct=(y[:,t]<B[t]).mean()*100
    print(2019+t,'chon bo tot nhat tren cac nam truoc -> nam sau: top1 %+.0f top20 %+.0f top100 %+.0f | dang chay %+.0f (hon %.0f%% so bo) | tuong quan qua khu-tuong lai %.2f'%(*r,P(B[t]),pct,np.corrcoef(q,y[:,t])[0,1]));tot.append((y[o[:20],t].mean(),B[t]))
print('gop 2022-26: chon top20 qua khu %+.0f%%, dang chay %+.0f%%'%tuple(P(np.sum(tot,0))))
g=y[:,4:].sum(1);print('dang chay xep hang tu 23: hon %.1f%% cua %d bo; ca ky hon %.1f%%'%((g<B[4:].sum()).mean()*100,len(g),(y.sum(1)<B.sum()).mean()*100))
