import sys,os,warnings;warnings.filterwarnings('ignore')
sys.path.insert(0,'/tmp/w2');os.chdir('/tmp/w2')
import engine2 as E, produce2 as P
C=dict(P.PROD);g=E.du_phong_ghi();E._CACHE['_dpg']=dict(g,**{'2026-12-18':dict(sym='ORS',luc='14:20',gia=13000,volr=2.1)})
def sg():
    r=E.run(C,log=True);return [(s['date'],s['sym'],s['mode'],s.get('uu_tien'),s['raw_px']) for s in r['signals'] if s['date']>='2026-12-10']
print('chot vao duoc:',sg())
o=E.chot_rows
def cr(i,d,*a,**k):
    x=o(i,d,*a,**k)
    if str(d['cal'][i])=='2026-12-18':
        for q in x: q['rmul']=0.0
    return x
E.chot_rows=cr;print('chot bi chan  :',sg())
