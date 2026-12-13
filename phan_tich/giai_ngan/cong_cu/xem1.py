"""Một dòng/mã: python xem1.py MÃ..."""
import json, sys, os
G = os.path.join(os.path.dirname(__file__), '..', '..')
for m in sys.argv[1:]:
    R = json.load(open(f'{G}/bao_cao/{m}.json', encoding='utf-8'))
    S = json.load(open(f'{G}/mo_hinh/so_lieu/{m}.json', encoding='utf-8'))
    ln = [x or 0 for x in S.get('lnm', [])[-4:]]; cf = [x or 0 for x in S.get('cfo', [])[-4:]]
    r = f"{sum(cf)/sum(ln):.1f}" if sum(ln) > 0 and cf else '-'
    t = R.get('tom_tat', '').replace('LN cổ đông ', '').replace('Cơ sở ', '')[:150]
    print(f"{m}|{t}|ln4={ln}|cf/ln={r}|{(R.get('luan_diem') or [{}])[0].get('tieu_de','')[:50]}")
