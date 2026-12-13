"""In gọn dữ liệu cho Tầm soát tay: python xem.py MÃ1 MÃ2 ..."""
import json, sys, os
G = os.path.join(os.path.dirname(__file__), '..', '..')
for m in sys.argv[1:]:
    R = json.load(open(f'{G}/bao_cao/{m}.json', encoding='utf-8'))
    S = json.load(open(f'{G}/mo_hinh/so_lieu/{m}.json', encoding='utf-8'))
    ln = S.get('lnm', [])[-8:]; cf = S.get('cfo', [])[-8:]
    r = f"CFO/LN4q={sum(cf[-4:])/sum(ln[-4:]):.2f}" if ln and cf and sum(ln[-4:]) > 0 else ''
    print(f"## {m} | {R.get('tom_tat','')[:200]} | {r}")
    print('  lnm', ln, '| cfo', cf, ('| dp ' + str(S['dp'][-4:])) if 'dp' in S else '')
    print('  LD:', ' / '.join((x.get('tieu_de') or '')[:70] for x in R.get('luan_diem', [])[:3]))
