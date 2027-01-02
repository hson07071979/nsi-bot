# -*- coding: utf-8 -*-
"""Trang "Có hợp với bạn?" (02/01/2027): gói lệnh đúng, chạy lại từ đầu phải khớp đường vốn, và không đụng chuông / PROD."""
import json, os, re, subprocess, sys
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, G)
import hanh_trinh as HT

ngay = ['2022-12-30'] + [f'2023-01-{d:02d}' for d in range(2, 12)]
A = [10., 10., 11., 12., 12., 12., 12., 12., 12., 12., 12.]
B = [20.] * 6 + [20., 19., 18., 18., 18.]
# hệ thống: mua A 50% cuối phiên 1, bán phiên 3 lãi 20%; mua B 30% phiên 6, bán phiên 8 lỗ 10%
nav = [1., 1., 1.05, 1.1, 1.1, 1.1, 1.1, 1.0835, 1.067, 1.067, 1.067]
curve = [[d, v, 'DO'] for d, v in zip(ngay, nav)]
T = [dict(sym='CU', entry='2022-12-30', exit='2023-01-03', pnl_pct=5., pnl_vnd=1e6, f={}),
     dict(sym='A', entry=ngay[1], exit=ngay[3], pnl_pct=20., pnl_vnd=1e8, f={'ngay': 6.9}),
     dict(sym='B', entry=ngay[6], exit=ngay[8], pnl_pct=-10., pnl_vnd=-3.3e7, f={'ngay': 5.8})]
gia = {'A': A, 'B': B}
H = HT.khoi(T, curve, lambda m, i: gia[m][i])
assert [x[4] for x in H['lenh']] == ['A', 'B'], 'lệnh mua trước 2023 không được vào trang khách'
assert [x[2] for x in H['lenh']] == [.5, .3] and [x[3] for x in H['lenh']] == [1, 0]
assert H['lenh'][0][5] == [1., 1.1, 1.2]
assert HT.khoi(T, curve, lambda m, i: None)['lenh'][0][5] == [1., 1., 1.2], 'thiếu giá thì vẫn đúng lãi lỗ lúc bán'

js = open(os.path.join(G, 'site/p31.js'), encoding='utf-8').read()
assert not re.search(r'LIVE\.\w+\s*=(?!=)|\bD\.\w+\s*=(?!=)|RTV\.', js), 'p31 không được ghi vào dữ liệu tín hiệu hay chuông'
assert re.search(r"\['hopkhong',[^\n]*'qt'\]", open(os.path.join(G, 'site/p3.js'), encoding='utf-8').read()), 'chưa duyệt: chỉ trang quản trị'
g = open(os.path.join(G, 'site_ghep.py'), encoding='utf-8').read()
assert g.index("'p30.js'") < g.index("'p31.js'") < g.index("'p7.js'")
thu = '''const D=%s, dates=%s, benchCurve=dates.map(()=>1);
const CP={base_size:.42,sector_cap:.3,max_pos:.5,size_map:{XANH:1,VANG:.6,CAM:.35,DO:.2},v_size:.3}, cpV=(k,m)=>CP[k]??m;
%s
const a=htChay(0,10,null,true), b=htChay(1,9,null), N=htNav();
CP.size_map.CAM=.6; const LIGHTNAME={XANH:'Xanh',VANG:'Vàng',CAM:'Cam',DO:'Đỏ'}, N6=htNav();
console.log(JSON.stringify({N6,cau:[htCauDen(N),htCauDen(N6)],dau:a.duong,sau:b.cuoi,N,S:[htS(12345),htT(1500),htT(8.4),htT(100),htP(-.059),htT(100000)]}));'''
ra = subprocess.run(['node', '-e', thu % (json.dumps({'hanh_trinh': H}), json.dumps(ngay), js)], capture_output=True, text=True)
assert ra.returncode == 0, ra.stderr
o = json.loads(ra.stdout)
assert all(abs(x - y) < 1e-9 for x, y in zip(o['dau'], nav)), o['dau']            # vào từ đầu = đúng đường vốn
assert abs(o['sau'] - (-.03)) < 1e-9, o['sau']                                    # vào sau ngày mua A: không được hưởng lãi của A
assert o['N']['prod'] and [round(o['N'][k], 1) for k in ('XANH', 'VANG', 'CAM', 'DO', 'V')] == [30, 25.2, 14.7, 8.4, 30]
assert round(o['N6']['CAM'], 1) == round(o['N6']['VANG'], 1) == 25.2, 'PROD đổi cỡ đèn Cam thì trang phải tự theo'
assert 'càng nhỏ' in o['cau'][0] and 'Đèn Vàng và Cam vào cùng cỡ' in o['cau'][1], o['cau']
assert o['S'] == ['12.345', '1,5 tỷ', '8,4 triệu', '100 triệu', '−5,9%', '100 tỷ'], o['S']
print('OK hành trình khách')
