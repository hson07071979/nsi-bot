"""Ghi kết quả Tầm soát tay một đợt: python ghi.py dot.py
dot.py định nghĩa D = {'MÃ': dict(md='...', ket=('THEO DÕI'|'LOẠI','lý do'), ts=(A,B,C,D,E,F))}
mỗi mục ts là tuple (so, nhan, tieu_de, noi_dung)."""
import sys, os, re, runpy
P = os.path.join(os.path.dirname(__file__), '..', '..')
D = runpy.run_path(sys.argv[1])['D']
for m, x in D.items():
    open(f'{P}/giai_ngan/{m}.md', 'w', encoding='utf-8').write(x['md'].strip() + '\n')
p = f'{P}/mo_hinh/tam_soat/ts_giai_ngan.py'; s = open(p, encoding='utf-8').read()
s = '\n'.join(l for l in s.split('\n') if not any(l.startswith(f"    {m!r}: {{'A'") for m in D))
add = ''.join(f"    {m!r}: {dict(zip('ABCDEF', x['ts']))!r},\n" for m, x in D.items())
s = s.replace("    'MWG': dict(", add + "    'MWG': dict(", 1); open(p, 'w', encoding='utf-8').write(s)
p = f'{P}/mo_hinh/tam_soat_150.py'; s = open(p, encoding='utf-8').read()
i = s.index('KET_TAY = {'); j = s.index('}', i)
s = s[:j] + ''.join(f",\n           {m!r}: {x['ket']!r}" for m, x in D.items() if f"{m!r}: (" not in s[i:j]) + s[j:]
open(p, 'w', encoding='utf-8').write(s)
p = f'{P}/giai_ngan/TIEN_DO.md'; s = open(p, encoding='utf-8').read()
def sua(s, nhan, bo=(), them=()):
    mm = re.search(rf'^{nhan} \((\d+)\): ?(.*)$', s, re.M)
    ds = [t.strip() for t in mm.group(2).split(',') if t.strip() and t.strip() not in bo]; ds += [t for t in them if t not in ds]
    return s[:mm.start()] + f"{nhan} ({len(ds)}): {', '.join(ds)}" + s[mm.end():]
s = sua(s, 'Xong', them=list(D)); s = sua(s, 'Hàng chờ THEO DÕI', bo=D); s = sua(s, 'Hàng chờ LOẠI', bo=D)
open(p, 'w', encoding='utf-8').write(s)
print('ghi', len(D), 'mã;', re.search(r'Xong \((\d+)\)', s).group(0), re.search(r'THEO DÕI \((\d+)\)', s).group(0), re.search(r'LOẠI \((\d+)\)', s).group(0))
