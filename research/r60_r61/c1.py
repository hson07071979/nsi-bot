import sys,os,json,warnings,pickle;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w6');os.chdir('/tmp/w6')
import numpy as np, engine2 as E, produce2 as P
C=dict(P.PROD);cut=sys.argv[1] if len(sys.argv)>1 else None
if cut:
    f0=E.fa_build
    def fb(*a,**k):
        d=f0(*a,**k);n=int(np.searchsorted(np.array([str(x) for x in d['cal']]),cut,side='right'));T=len(d['cal'])
        return {k_:(v[:n] if hasattr(v,'shape') and v.shape and v.shape[0]==T else v) for k_,v in d.items()}
    E.fa_build=fb
r=E.run(C,log=True)
T=[{k:(v if isinstance(v,(int,float,str,type(None),dict,list,tuple)) else (v.item() if hasattr(v,'item') else str(v))) for k,v in t.items()} for t in r['trades']]
pickle.dump(dict(T=T,S=r['signals'],eq=r['eq'],cut=cut),open(f'/tmp/run_{cut or "full"}.pkl','wb'))
print(cut,len(T),len(r['signals']),r['eq'][-1],T[5],r['signals'][-1])
