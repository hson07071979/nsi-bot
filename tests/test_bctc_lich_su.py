# -*- coding: utf-8 -*-
"""Nguồn cắt năm cũ thì lịch sử vẫn đủ; số nguồn đang trả không bị đụng."""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bctc_lich_su as L

r = lambda y, q, v: dict(yearReport=y, lengthReport=q, isa22=v)
goc = {'AAA': {'is': [r(2018, 1, 1), r(2018, 2, 2)]}}
truoc = {'AAA': {'is': [r(2018, 2, 22), r(2018, 3, 33), r(2019, 1, 999), r(2019, 3, 777)]}}
raw = {'AAA': {'is': [r(2019, 1, 10), r(2019, 2, 20), r(2019, 4, 40)], 'cf': [], 'ratio': []}, 'BBB': {'is': [], 'cf': [], 'ratio': []}}
assert L.bu(raw, truoc, goc) == 3
k = {(x['yearReport'], x['lengthReport']): x['isa22'] for x in raw['AAA']['is']}
assert k == {(2018, 1): 1, (2018, 2): 22, (2018, 3): 33, (2019, 1): 10, (2019, 2): 20, (2019, 4): 40}, k
sau = copy.deepcopy(raw)
assert L.bu(raw, truoc, goc) == 0 and raw == sau, 'chạy lần hai phải không đổi gì'
assert raw['BBB']['is'] == [], 'mã hỏng không được dựng chuỗi chỉ có số cũ'
g = {s: {'is': [r(2019, 1, 1)]} for s in ('VCB', 'HPG', 'FPT', 'ACB', 'STB', 'KBC', 'SHB', 'BSR')}
L.bu(g)
assert L.du_lich_su(g) == 8, 'bản cất cứng thiếu năm 2018'
n = {'AAA': {'vs': {'2018Q1': 'a'}, 'cf': {'2024Q1': 'x', '2024Q3': 'y'}}, 'BBB': {'vs': {}, 'cf': {}}}
t = {'AAA': {'vs': {'2018Q1': 'cũ'}, 'cf': {'2023Q4': 'c', '2024Q1': 'cũ', '2024Q2': 'lỗ'}}, 'BBB': {'cf': {'2023Q1': 'z'}}}
assert L.bu_ngay(n, t) == 1 and n['AAA'] == {'vs': {'2018Q1': 'a'}, 'cf': {'2024Q1': 'x', '2024Q3': 'y', '2023Q4': 'c'}} and not n['BBB']['cf']
assert L.thieu_nam(g, 2019, toi_thieu=8) == {} and L.thieu_nam({}, 2018) == {2018: 0}
print('bctc_lich_su OK')
