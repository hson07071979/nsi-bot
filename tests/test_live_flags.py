# -*- coding: utf-8 -*-
"""Lop real-time trinh duyet phai giu co cua may chu (28/09/2026): mua_do -> MUA_DO (Du diem mua,
khong liet DK9 la 'con thieu'), dang_cam -> DANG_CAM (khong bao gio SAP_DU / MUA).
Run: python3 tests/test_live_flags.py"""
import os, re, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
src = open('site/p11.js', encoding='utf-8').read()
a = src.index('const ODK9'); b = src.index('const BAC_TH')
helper = src[a:src.index('\n', b)]
_p12 = open('site/p12.js', encoding='utf-8').read()      # 23/12/2026: apCoMayChu hoi daChotSo (so toi da ban xong ma do chua)
_i = _p12.index('function daChotSo'); chotso = _p12[_i:_p12.index('\n}\n', _i) + 3]
JS = helper + chotso + r'''
var LIVE = {server: {hits: []}};
var SO = null; function pfData() { return SO; }
const K = 'Cỡ lệnh mua ≥ 1.40× cỡ lệnh bán';
const out = {};
const mk = (lvl, miss) => ({level: lvl, miss: miss, realtime_mapped: true});
out.muaDo   = apCoMayChu(mk('SAP_DU', [K]), {mua_do: true}, {});
out.muaDoPx = apCoMayChu(mk('SAP_DU', ['Biên độ tăng giá', K]), {mua_do: true}, {});
out.cam     = apCoMayChu(mk('SAP_DU', [K]), {dang_cam: true, mua_do: false}, {});
out.camLk   = apCoMayChu(mk('THEO_DOI', [K]), null, {dang_cam: true});
out.camMua  = apCoMayChu(mk('MUA', []), {dang_cam: true}, {});
out.plain   = apCoMayChu(mk('SAP_DU', ['Biên độ tăng giá', K]), null, {});
out.srvOnly = apCoMayChu({level: 'SAP_DU', miss: [K], mua_do: true}, {mua_do: true}, {});
// so toi chot 23/12 da ban het PVT, ban quet 20:45 cung phien van ghi dang cam / phai ban
const soBan = {session_done: '2026-12-23', open: [], closed: [{sym: 'PVT', exit: '2026-12-23'}]};
const thu = (so, phien, sym) => { SO = so; LIVE.server = {hits: [], session: phien}; return daChotSo(sym); };
out.chot = {
  daBan:       thu(soBan, '2026-12-23', 'PVT'),
  maKhac:      thu(soBan, '2026-12-23', 'CTG'),
  phienMoi:    thu(soBan, '2026-12-24', 'PVT'),                                     // phien sau da quet: KHONG duoc giau lenh ban
  soChuaChot:  thu({...soBan, session_done: '2026-12-22'}, '2026-12-23', 'PVT'),    // so chua chot phien nay: van phai nhac ban
  banMotPhan:  thu({...soBan, open: [{sym: 'PVT'}]}, '2026-12-23', 'PVT'),          // con cam mot phan
  banDotTruoc: thu({...soBan, closed: [{sym: 'PVT', exit: '2026-10-02'}]}, '2026-12-23', 'PVT'),
  khongSo:     thu(null, '2026-12-23', 'PVT')};
SO = soBan; LIVE.server = {hits: [], session: '2026-12-23'};
out.camDaBan = apCoMayChu({sym: 'PVT', level: 'THEO_DOI', miss: []}, {dang_cam: true}, {});
LIVE.server.session = '2026-12-24';
out.camPhienMoi = apCoMayChu({sym: 'PVT', level: 'THEO_DOI', miss: []}, {dang_cam: true}, {});
// ve lan 1 truoc khi so ve (DANG_CAM), ve lan 2 sau khi so bao da ban -> tra muc goc
SO = null; LIVE.server.session = '2026-12-23';
const hh = {sym: 'PVT', level: 'SAP_DU', miss: [], dang_cam: true};
apCoMayChu(hh, hh, {}); out.ve1 = hh.level; SO = soBan; apCoMayChu(hh, hh, {}); out.ve2 = hh.level;
out.vbb = apCoMayChu({level: 'SAP_DU', miss: [K], realtime_mapped: true, fa: true, score: 41.4}, {mua_do: true, score: 52.9}, {});
out.tre = apCoMayChu({level: 'SAP_DU', miss: [K], realtime_mapped: true, fa: true, score: 41.4}, {tre: true, score: 52.9, level: 'DE_MAT', miss: ['Không có chuông']}, {});
out.faThuong = apCoMayChu({level: 'DE_MAT', miss: [K], realtime_mapped: true, fa: true, score: 41.4}, {level: 'DE_MAT', score: 42}, {});
console.log(JSON.stringify(out));
'''
r = json.loads(subprocess.check_output(['node', '-e', JS]).decode())
ok = 0; T = [
  ('mua do -> MUA_DO, DK9 khong con la thieu', r['muaDo']['level'] == 'MUA_DO' and r['muaDo']['miss'] == []),
  ('gia tut khoi nguong sau lan quet -> khong mua do', r['muaDoPx']['level'] == 'SAP_DU' and not r['muaDoPx']['mua_do']),
  ('dang cam (may chu) -> DANG_CAM', r['cam']['level'] == 'DANG_CAM' and r['cam']['dang_cam']),
  ('dang cam (o tra cuu) -> DANG_CAM', r['camLk']['level'] == 'DANG_CAM'),
  ('MUA ma dang cam -> DANG_CAM', r['camMua']['level'] == 'DANG_CAM'),
  ('VBB: dang bao mua thi khong con nhan chua dat co ban, diem = may chu', r['vbb']['level'] == 'MUA_DO' and not r['vbb']['fa'] and r['vbb']['score'] == 52.9),
  ('chi du sau gio chuong -> De mat, khong phai mua', r['tre']['level'] == 'DE_MAT' and not r['tre']['mua_do'] and r['tre']['miss'] == ['Không có chuông']),
  ('nhom chua dat co ban that su van giu nhan', r['faThuong']['fa'] is True),
  ('ma thuong khong doi', r['plain']['level'] == 'SAP_DU' and len(r['plain']['miss']) == 2),
  ('ban ghi live.json khong real-time van mua do', r['srvOnly']['level'] == 'MUA_DO'),
  ('so da ban xong phien nay -> thoi nhac ban', r['chot'].pop('daBan') is True),
  ('moi truong hop con lai (phien moi, so chua chot, ban mot phan, ban dot truoc, khong co so) -> VAN nhac', not any(r['chot'].values())),
  ('da ban xong -> khong con DANG_CAM', r['camDaBan']['level'] == 'THEO_DOI' and not r['camDaBan']['dang_cam']),
  ('so ve muon: DANG_CAM -> tra lai muc goc', r['ve1'] == 'DANG_CAM' and r['ve2'] == 'SAP_DU'),
  ('sang phien moi, may chu ghi dang cam -> tin may chu', r['camPhienMoi']['level'] == 'DANG_CAM'),
]
for n, c in T:
    print('PASS' if c else 'FAIL', n); ok += bool(c)
for f in ('site/p11.js', 'site/p13.js'):
    s = open(f, encoding='utf-8').read()
    c = 'apCoMayChu(' in s and "h.level === 'MUA_DO'" in s
    print('PASS' if c else 'FAIL', f, 'goi apCoMayChu + chuong MUA_DO'); ok += bool(c)
print(f'{ok}/{len(T) + 2} passed'); sys.exit(0 if ok == len(T) + 2 else 1)
