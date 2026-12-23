// Trang Bắt đầu + phần che tên mã với khách (24/12/2026): chỉ là lớp hiển thị, không được đụng luật hay chuông.
import { readFileSync } from 'node:fs'; import assert from 'node:assert';
const p = f => readFileSync(new URL('../site/' + f, import.meta.url), 'utf8'), s = p('p28.js');
assert(!/LIVE\.data\s*=(?!=)|D\.\w+\s*=(?!=)|RTV\./.test(s), 'p28 không được ghi vào dữ liệu tín hiệu hay cài đặt chuông');
assert(/laQuanTri\(\)/.test(s), 'trang quản trị không bao giờ bị che');
assert(/\['batdau','Bắt đầu', pageBatDau\]/.test(p('p3.js')) && /const HOME = 'hieusuat'/.test(p('p3.js')));
const g = readFileSync(new URL('../site_ghep.py', import.meta.url), 'utf8');
assert(g.indexOf("'p28.js'") > g.indexOf("'p27.js'") && g.indexOf("'p28.js'") < g.indexOf("'p7.js'"), 'p28 phải nạp trước p7');
assert(/_khachXem\(\)\) return MA_QUEN/.test(p('p27.js')), 'dải mã cạnh ô tìm không lộ mã đang chờ mua cho khách');
console.log('OK trang khách');
